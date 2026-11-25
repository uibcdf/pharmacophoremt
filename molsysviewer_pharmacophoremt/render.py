"""Project cached native geometries through public MolSysViewer shapes."""

from contextlib import nullcontext
from math import isfinite
from uuid import uuid4

from argdigest import DigestConfig, FunctionContract, arg_digest

from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion.argument import _contracts
from pharmacophoremt.viewer.color_palettes import get_color_from_palette_for_feature

from .payloads import pharmacophore_payload
from .runtime import ensure_runtime

DEFAULT_SITE_ALPHA = 0.45
POINT_MARKER_RADIUS = "0.05 nm"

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


def _projection(view, pharmacophore, alpha, color_palette="pharmacophoremt"):
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)):
        raise TypeError("Alpha must be a number between 0 and 1.")
    if not isfinite(alpha) or not 0 <= alpha <= 1:
        raise ValueError("Alpha must be a number between 0 and 1.")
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
            commands.append(
                (
                    index,
                    features,
                    "disk outline",
                    view.shapes.add_rings,
                    {
                        "centers": puw.quantity(
                            [puw.get_value(center, to_unit="nm")], "nm"
                        ),
                        "normals": [normal.tolist()],
                        "radii": puw.quantity(
                            [puw.get_value(radius, to_unit="nm")], "nm"
                        ),
                        "colors": [color],
                        "alpha": alpha,
                    },
                )
            )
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


def _live_tag(view, record):
    layer = record["layer"]
    tag = layer.tag if layer is not None else record["tag"]
    if layer is None or not hasattr(view, "attributed_to"):
        return tag
    current = view.shapes.get(tag)
    if current is layer:
        return tag
    return None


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
                    "layer": layer,
                    "features": features,
                    "profile": profile,
                }
            )


def _draw_overlay(view, model, alpha, layer_tag, color_palette="pharmacophoremt"):
    commands, omitted = _projection(view, model, alpha, color_palette)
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
    if not model.interaction_sites:
        return
    if all(site.shape_name == "sphere" for site in model.interaction_sites):
        commands, _ = _projection(view, model, DEFAULT_SITE_ALPHA)
        view.shapes.add_interaction_sites(
            centers=puw.quantity(
                [puw.get_value(row[4]["center"], to_unit="nm") for row in commands],
                "nm",
            ),
            radii=puw.quantity(
                [puw.get_value(row[4]["radius"], to_unit="nm") for row in commands],
                "nm",
            ),
            kinds=[row[1][0] for row in commands],
            directions=[[0, 0, 0] for _ in commands],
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
