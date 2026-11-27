"""Project cached native geometries through public MolSysViewer shapes."""

import json
from contextlib import nullcontext
from hashlib import sha256
from math import isfinite
from uuid import uuid4

from argdigest import DigestConfig, FunctionContract, arg_digest

from pharmacophoremt import io
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion.argument import _contracts
from pharmacophoremt.viewer.color_palettes import get_color_from_palette_for_feature

from .payloads import pharmacophore_payload
from .runtime import ensure_runtime

DEFAULT_SITE_ALPHA = 0.45
POINT_MARKER_RADIUS = "0.05 nm"
_FILLED_AROMATIC_DISK = "filled aromatic disk"

CONTRACTS = [
    FunctionContract(caller=f"{__name__}.{name}", admits="signature")
    for name in ("clear_pharmacophore_elements", "render_pharmacophore_elements")
]
_CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)


def _projection(
    view,
    pharmacophore,
    alpha,
    color_palette="pharmacophoremt",
    *,
    fill_aromatic_disks=False,
):
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)):
        raise TypeError("Alpha must be a number between 0 and 1.")
    if not isfinite(alpha) or not 0 <= alpha <= 1:
        raise ValueError("Alpha must be a number between 0 and 1.")
    if not isinstance(fill_aromatic_disks, bool):
        raise TypeError("Fill aromatic disks must be True or False.")
    commands = []
    omitted = []
    for index, site in enumerate(pharmacophore.interaction_sites):
        shape = site.shape
        kind = shape.shape_name
        if kind not in {
            "point",
            "sphere",
            "sphere and vector",
            "disk",
            "gaussian kernel",
            "cylinder",
        }:
            omitted.append({"index": index, "shape": kind})
            continue

        features = list(site.features)
        color = get_color_from_palette_for_feature(
            features[0] if features else "", color_palette
        )
        if kind == "cylinder":
            start = _contracts.digest_start(shape.start)
            end = _contracts.digest_end(shape.end)
            radius = _contracts.digest_radius(shape.radius)
            coordinates = [puw.get_value(point, to_unit="nm") for point in (start, end)]
            commands.append(
                (
                    index,
                    features,
                    "cylinder",
                    view.shapes.add_links,
                    {
                        "coordinate_pairs": puw.quantity([coordinates], "nm"),
                        "radius": radius,
                        "color": color,
                        "alpha": alpha,
                    },
                )
            )
            continue
        center = _contracts.digest_center(shape.center)
        if kind == "disk":
            normal = _contracts.digest_normal(shape.normal)
            radius = _contracts.digest_radius(shape.radius)
            geometry = {
                "centers": puw.quantity([puw.get_value(center, to_unit="nm")], "nm"),
                "radii": puw.quantity([puw.get_value(radius, to_unit="nm")], "nm"),
            }
            if fill_aromatic_disks and "aromatic ring" in features:
                profile = _FILLED_AROMATIC_DISK
                operation = view.shapes.add_interaction_sites
                geometry.update(
                    kinds=["aromatic"],
                    directions=[normal.tolist()],
                    colors=[view.colors.normalize_color(color)],
                    alphas=[alpha],
                )
            else:
                profile = "disk outline"
                operation = view.shapes.add_rings
                geometry.update(normals=[normal.tolist()], colors=[color], alpha=alpha)
            commands.append((index, features, profile, operation, geometry))
            continue

        if kind == "point":
            radius, profile = POINT_MARKER_RADIUS, "point marker"
        elif kind == "gaussian kernel":
            radius, profile = _contracts.digest_sigma(shape.sigma), "one-sigma contour"
        else:
            radius, profile = _contracts.digest_radius(shape.radius), "sphere"
        commands.append(
            (
                index,
                features,
                profile,
                view.shapes.add_sphere,
                {
                    "center": center,
                    "radius": radius,
                    "color": color,
                    "alpha": alpha,
                },
            )
        )
        if kind == "sphere and vector":
            vector = _contracts.digest_direction(shape.direction)
            commands.append(
                (
                    index,
                    features,
                    "direction marker",
                    view.shapes.add_displacement_vectors,
                    {
                        "origins": puw.quantity(
                            [puw.get_value(center, to_unit="nm")], "nm"
                        ),
                        "vectors": puw.quantity(
                            [vector * puw.get_value(radius, to_unit="nm")], "nm"
                        ),
                        "color_map": [view.colors.normalize_color(color)] * 2,
                    },
                )
            )
    return commands, omitted


def _live_shape(view, record):
    reference = record.get("shape_reference")
    if reference is not None:
        return view.shapes.resolve(reference)
    layer = record["layer"]
    if layer is None or not hasattr(view, "attributed_to"):
        return layer
    return layer if view.shapes.get(layer.tag) is layer else None


def _live_tag(view, record):
    if record["layer"] is None:
        return record["tag"]
    layer = _live_shape(view, record)
    return None if layer is None else layer.tag


def _require_unambiguous_overlay(view, records, *, site_index=None):
    if all(record.get("shape_reference") is not None for record in records):
        return
    live_tags = set()
    retired_tags = set()
    retired_groups = set()
    for record in records:
        tag = _live_tag(view, record)
        if tag is not None:
            live_tags.add(tag)
        elif record.get("shape_reference") is None and (
            site_index is None or record["index"] == site_index
        ):
            layer = record["layer"]
            retired_tags.update((record["tag"], layer.tag))
            retired_groups.update((record.get("layer_tag"), layer.layer_tag))
    if not retired_tags:
        return
    # Tags, groups and attribution can flag a conflict. They do not establish
    # that a new object is the previously registered glyph.
    for tag, shape in view.shapes.items():
        if (
            tag not in live_tags
            and shape.owner == "pharmacophoremt"
            and (tag in retired_tags or shape.layer_tag in retired_groups)
        ):
            raise ValueError(
                f"Studio restored or replaced graphics for this overlay ({tag!r}). "
                "Remove the affected graphics in Studio before showing this model again."
            )


def _native_model_digest(model):
    return _json_digest(json.loads(io.as_json(model)))


def _json_digest(record):
    encoded = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(encoded.encode("utf-8")).hexdigest()


def _owned_shapes(view):
    return {
        record["tag"]: record
        for record in view.export_state()["shapes"]
        if record.get("owner") == "pharmacophoremt"
    }


def _overlay_receipt(view, overlay, query_sha256):
    actual = _owned_shapes(view)
    shapes = []
    for row in overlay["records"]:
        tag = _live_tag(view, row)
        if tag not in actual:
            raise ValueError("Show the complete query overlay before linking it.")
        shapes.append(
            {
                "tag": tag,
                "site_index": row["index"],
                "profile": row["profile"],
                "sha256": _json_digest(actual[tag]),
            }
        )
    if not shapes:
        raise ValueError("The selected query has no graphics to link.")
    return {"name": overlay["name"], "query_sha256": query_sha256, "shapes": shapes}


def _receive_overlay(view, model, receipt):
    claimed = {(row["site_index"], row["profile"]) for row in receipt["shapes"]}
    commands, omitted = _projection(
        view,
        model,
        DEFAULT_SITE_ALPHA,
        fill_aromatic_disks=any(
            profile == _FILLED_AROMATIC_DISK for _, profile in claimed
        ),
    )
    expected = {
        (index, profile): features for index, features, profile, _, _ in commands
    }
    actual = _owned_shapes(view)
    if claimed != set(expected):
        raise ValueError(
            "The archived projection does not describe every drawable query site."
        )
    disk_operations = {
        "disk outline": "add_rings",
        _FILLED_AROMATIC_DISK: "add_pharmacophore_features",
    }
    records = []
    for row in receipt["shapes"]:
        tag = row["tag"]
        archived_shape = actual.get(tag)
        if archived_shape is None or _json_digest(archived_shape) != row["sha256"]:
            raise ValueError(
                f"The saved scene is missing the exact query shape {tag!r}."
            )
        site = row["site_index"], row["profile"]
        expected_op = disk_operations.get(site[1])
        if expected_op is not None and archived_shape["op"] != expected_op:
            raise ValueError(
                f"The saved query shape {tag!r} has a different display profile."
            )
        layer = view.shapes.get(tag)
        records.append(
            {
                "index": site[0],
                "tag": tag,
                "layer_tag": archived_shape["layer_tag"],
                "layer": layer,
                "shape_reference": getattr(layer, "reference", None),
                "features": expected[site],
                "profile": site[1],
            }
        )
    return {"name": receipt["name"], "records": records, "omitted": omitted}


def _remove_records(view, records):
    cleared = 0
    handled = 0
    try:
        for record in records:
            tag = _live_tag(view, record)
            if tag is not None:
                view.shapes.clear(tag=tag)
                cleared += 1
            handled += 1
    finally:
        del records[:handled]
    return cleared


def _draw(view, commands, records, *, prefix, layer_tag=None):
    owner = (
        view.attributed_to("pharmacophoremt")
        if hasattr(view, "attributed_to")
        else nullcontext()
    )
    with owner:
        for index, features, profile, operation, args in commands:
            suffix = ":direction" if profile == "direction marker" else ""
            tag = f"{prefix}:{index}{suffix}"
            if view.shapes.contains(tag):
                raise ValueError(f"Shape tag {tag!r} is already in use.")
            layer = operation(tag=tag, layer_tag=layer_tag, **args)
            records.append(
                {
                    "index": index,
                    "tag": tag,
                    "layer_tag": layer_tag,
                    "layer": layer,
                    "shape_reference": getattr(layer, "reference", None),
                    "features": features,
                    "profile": profile,
                }
            )


def _draw_overlay(
    view,
    model,
    alpha,
    layer_tag,
    color_palette="pharmacophoremt",
    *,
    fill_aromatic_disks=False,
):
    commands, omitted = _projection(
        view, model, alpha, color_palette, fill_aromatic_disks=fill_aromatic_disks
    )
    runtime = ensure_runtime(view)
    records = []
    try:
        _draw(
            view, commands, records, prefix=f"phmt-{uuid4().hex}", layer_tag=layer_tag
        )
    except Exception as exc:
        try:
            _remove_records(view, records)
        except Exception as cleanup_error:
            runtime.pending_cleanup.extend(records)
            exc.add_note(f"Overlay rollback was incomplete: {cleanup_error}")
        raise
    return records, omitted


def _add_cached_overlay(view, model, tag):
    sites = model.interaction_sites
    if not sites:
        return
    if all(site.shape_name in {"sphere", "sphere and vector"} for site in sites):
        centers, radii, directions, kinds = [], [], [], []
        for site in sites:
            centers.append(
                puw.get_value(_contracts.digest_center(site.center), to_unit="nm")
            )
            radii.append(
                puw.get_value(_contracts.digest_radius(site.radius), to_unit="nm")
            )
            directions.append(
                _contracts.digest_direction(site.direction).tolist()
                if site.shape_name == "sphere and vector"
                else [0, 0, 0]
            )
            kinds.append(site.features[0])
        view.shapes.add_interaction_sites(
            centers=puw.quantity(centers, "nm"),
            radii=puw.quantity(radii, "nm"),
            kinds=kinds,
            directions=directions,
            tag=tag,
            name=model.name,
        )
        return
    _draw_overlay(view, model, DEFAULT_SITE_ALPHA, tag)


@arg_digest(config=_CONFIG)
def clear_pharmacophore_elements(view, *, skip_digestion: bool = False) -> int:
    """Remove the shapes belonging to the compatibility render operation."""
    runtime = ensure_runtime(view)
    try:
        return _remove_records(view, runtime.compatibility_records)
    finally:
        runtime.rendered_tags[:] = [row["tag"] for row in runtime.compatibility_records]


@arg_digest(config=_CONFIG)
def render_pharmacophore_elements(
    view,
    pharmacophore,
    *,
    tag_prefix="pharmt-site",
    alpha=DEFAULT_SITE_ALPHA,
    skip_digestion=False,
):
    """Replace the compatibility overlay and return its rendered site details."""
    payload = pharmacophore_payload(pharmacophore)
    commands, omitted = _projection(view, pharmacophore, alpha)
    runtime = ensure_runtime(view)
    clear_pharmacophore_elements(view)
    try:
        _draw(view, commands, runtime.compatibility_records, prefix=tag_prefix)
    finally:
        runtime.rendered_tags[:] = [row["tag"] for row in runtime.compatibility_records]
    return {
        "n_rendered": len({row["index"] for row in runtime.compatibility_records}),
        "rendered": runtime.compatibility_records.copy(),
        "feature_counts": payload["feature_counts"],
        "omitted": omitted,
    }
