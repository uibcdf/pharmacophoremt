import json

import numpy as np
import yaml
from argdigest import arg_digest
from smonitor import signal

from pharmacophoremt import interaction_site as interaction_sites
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion.native_io import CONFIG
from pharmacophoremt._private.smonitor.exceptions import NativeFormatError

_NATIVE_SCHEMA = "pharmacophoremt.native@1"
_MODEL_FIELDS = {
    "schema",
    "software",
    "version",
    "name",
    "description",
    "score",
    "ref_mol",
    "ref_struct",
    "metadata",
    "units",
    "interaction_sites",
}
_SITE_FIELDS = {"features", "essential", "weight", "shape", "metadata"}
_SHAPE_FIELDS = {
    "point": {"type", "position"},
    "sphere": {"type", "center", "radius"},
    "sphere and vector": {"type", "center", "radius", "direction"},
    "disk": {"type", "center", "radius", "normal"},
    "gaussian kernel": {"type", "center", "sigma"},
    "cylinder": {"type", "start", "end", "radius"},
}


def _require_fields(record, fields, label):
    if not isinstance(record, dict) or set(record) != fields:
        raise NativeFormatError(field=label, reason="missing or unknown fields")


def _validate_schema(data):
    """Admit the versioned native envelope or the historical untagged format."""
    if not isinstance(data, dict):
        raise NativeFormatError(field="record", reason="expected a mapping")
    if "schema" not in data:
        return
    if data["schema"] != _NATIVE_SCHEMA:
        raise NativeFormatError(field="schema", reason="unsupported schema")
    _require_fields(data, _MODEL_FIELDS, "model")
    try:
        json.dumps(data, allow_nan=False)
    except ValueError as error:
        raise NativeFormatError(
            field="record", reason="expected finite JSON-encodable values"
        ) from error
    if not isinstance(data["version"], str):
        raise NativeFormatError(field="version", reason="expected a string")
    if not isinstance(data["interaction_sites"], list):
        raise NativeFormatError(field="interaction_sites", reason="expected a list")
    for site in data["interaction_sites"]:
        _require_fields(site, _SITE_FIELDS, "site")
        shape = site["shape"]
        if not isinstance(shape, dict) or not isinstance(shape.get("type"), str):
            raise NativeFormatError(
                field="shape", reason="expected a mapping with a string type"
            )
        fields = _SHAPE_FIELDS.get(shape["type"])
        if fields is None:
            raise NativeFormatError(field="shape", reason="unsupported shape type")
        _require_fields(shape, fields, "shape")


def _export_record(pharmacophore):
    # Keep _to_dict's historical payload stable for the separate SDF @1 format.
    data = {"schema": _NATIVE_SCHEMA, **_to_dict(pharmacophore)}
    _from_dict(data)
    return data


def _to_dict(pharmacophore):
    """Internal helper to convert a Pharmacophore to a serializable dictionary."""
    from pharmacophoremt._version import __version__

    data = {
        "software": "pharmacophoremt",
        "version": __version__,
        "name": pharmacophore.name,
        "description": pharmacophore.description,
        "score": pharmacophore.score,
        "ref_mol": pharmacophore.ref_mol,
        "ref_struct": pharmacophore.ref_struct,
        "metadata": pharmacophore.metadata,
        "units": {"length": "nm", "direction": "dimensionless"},
        "interaction_sites": [],
    }

    for site in pharmacophore.interaction_sites:
        shape = site.shape
        stype = shape.shape_name

        if stype == "point":
            shape_dict = {
                "type": "point",
                "position": puw.get_value(shape.position, to_unit="nm").tolist(),
            }
        elif stype == "sphere":
            shape_dict = {
                "type": "sphere",
                "center": puw.get_value(shape.center, to_unit="nm").tolist(),
                "radius": float(puw.get_value(shape.radius, to_unit="nm")),
            }
        elif stype == "sphere and vector":
            shape_dict = {
                "type": "sphere and vector",
                "center": puw.get_value(shape.center, to_unit="nm").tolist(),
                "radius": float(puw.get_value(shape.radius, to_unit="nm")),
                "direction": puw.get_value(shape.direction).tolist(),
            }
        elif stype == "gaussian kernel":
            shape_dict = {
                "type": "gaussian kernel",
                "center": puw.get_value(shape.center, to_unit="nm").tolist(),
                "sigma": float(puw.get_value(shape.sigma, to_unit="nm")),
            }
        elif stype == "disk":
            shape_dict = {
                "type": "disk",
                "center": puw.get_value(shape.center, to_unit="nm").tolist(),
                "radius": float(puw.get_value(shape.radius, to_unit="nm")),
                "normal": puw.get_value(shape.normal).tolist(),
            }
        elif stype == "cylinder":
            shape_dict = {
                "type": "cylinder",
                "start": puw.get_value(shape.start, to_unit="nm").tolist(),
                "end": puw.get_value(shape.end, to_unit="nm").tolist(),
                "radius": float(puw.get_value(shape.radius, to_unit="nm")),
            }
        elif stype == "shapelet":
            shape_dict = {"type": "shapelet"}
        else:
            raise NotImplementedError(
                f"Serialization not implemented for shape '{stype}'"
            )

        site_dict = {
            "features": site.features,
            "essential": site.essential,
            "weight": site.weight,
            "shape": shape_dict,
            "metadata": site.metadata,
        }
        data["interaction_sites"].append(site_dict)

    from pharmacophoremt._private.molsysmt import detached

    return detached(data)


def _from_dict(data):
    """Reconstruct external native data through public shape/site validation.

    File contents are untrusted scientific inputs; only the resulting validated
    site is eligible for an internal digestion bypass. No molecular data is read.
    """
    from pharmacophoremt._private.arg_digestion.argument._contracts import (
        digest_metadata,
    )
    from pharmacophoremt.interaction_site.shape import (
        Cylinder,
        Disk,
        GaussianKernel,
        Point,
        Sphere,
        SphereAndVector,
    )
    from pharmacophoremt.pharmacophore import Pharmacophore

    _validate_schema(data)
    if data.get("software") != "pharmacophoremt":
        raise NativeFormatError(field="software", reason="expected 'pharmacophoremt'")
    if data.get("units", {"length": "nm", "direction": "dimensionless"}) != {
        "length": "nm",
        "direction": "dimensionless",
    }:
        raise NativeFormatError(
            field="units", reason="expected nm lengths and dimensionless directions"
        )

    ph = Pharmacophore(
        name=data.get("name"),
        description=data.get("description"),
        score=data.get("score"),
        ref_mol=data.get("ref_mol"),
        ref_struct=data.get("ref_struct"),
    )

    ph.metadata = digest_metadata(data.get("metadata", {}))

    for s_data in data.get("interaction_sites", []):
        features = s_data["features"]
        essential = s_data.get("essential", True)
        weight = s_data.get("weight", 1.0)
        metadata = s_data.get("metadata", {})
        shape_data = s_data["shape"]
        stype = shape_data["type"]

        if stype == "point":
            position = puw.quantity(shape_data["position"], "nm")
            shape = Point(position)

        elif stype == "sphere":
            center = puw.quantity(shape_data["center"], "nm")
            radius = puw.quantity(shape_data["radius"], "nm")
            shape = Sphere(center, radius)

        elif stype == "sphere and vector":
            center = puw.quantity(shape_data["center"], "nm")
            radius = puw.quantity(shape_data["radius"], "nm")
            direction = np.array(shape_data["direction"])
            shape = SphereAndVector(center, radius, direction)

        elif stype == "gaussian kernel":
            center = puw.quantity(shape_data["center"], "nm")
            sigma = puw.quantity(shape_data["sigma"], "nm")
            shape = GaussianKernel(center, sigma)

        elif stype == "disk":
            center = puw.quantity(shape_data["center"], "nm")
            radius = puw.quantity(shape_data["radius"], "nm")
            normal = np.array(shape_data["normal"])
            shape = Disk(center, normal, radius)

        elif stype == "cylinder":
            start = puw.quantity(shape_data["start"], "nm")
            end = puw.quantity(shape_data["end"], "nm")
            radius = puw.quantity(shape_data["radius"], "nm")
            shape = Cylinder(start, end, radius)

        elif stype == "shapelet":
            from pharmacophoremt.interaction_site.shape import Shapelet

            shape = Shapelet()

        else:
            raise NotImplementedError(
                f"Shape type '{stype}' is not supported for loading"
            )

        site = interaction_sites.InteractionSite(
            shape,
            features,
            essential=essential,
            weight=weight,
            metadata=metadata,
        )
        ph.add_interaction_site(site, skip_digestion=True)

    return ph


@signal(tags=["io", "native", "write"])
@arg_digest(config=CONFIG)
def to_json(pharmacophore, file_name):
    """Export a Pharmacophore to a JSON file.

    Parameters
    ----------
    pharmacophore : Pharmacophore
        The pharmacophore to export.
    file_name : str
        Path to the output JSON file.
    """
    text = as_json(pharmacophore)
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(text)


@signal(tags=["io", "native", "read"])
@arg_digest(config=CONFIG)
def load_json(file_name):
    """Load a Pharmacophore from a JSON file.

    Parameters
    ----------
    file_name : str
        Path to the JSON file.

    Returns
    -------
    Pharmacophore
    """
    with open(file_name, "r", encoding="utf-8") as f:
        return from_json(f.read())


@signal(tags=["io", "native", "write"])
@arg_digest(config=CONFIG)
def as_json(pharmacophore, *, skip_digestion=False):
    """Encode a native pharmacophore as JSON text."""
    return json.dumps(_export_record(pharmacophore), indent=4, allow_nan=False)


@signal(tags=["io", "native", "read"])
@arg_digest(config=CONFIG)
def from_json(text, *, skip_digestion=False):
    """Decode JSON text through the native schema and geometry validators."""
    return _from_dict(json.loads(text))


@signal(tags=["io", "native", "write"])
@arg_digest(config=CONFIG)
def to_yaml(pharmacophore, file_name):
    """Export a Pharmacophore to a YAML file.

    Parameters
    ----------
    pharmacophore : Pharmacophore
        The pharmacophore to export.
    file_name : str
        Path to the output YAML file.
    """
    data = _export_record(pharmacophore)
    text = yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(text)


@signal(tags=["io", "native", "read"])
@arg_digest(config=CONFIG)
def load_yaml(file_name):
    """Load a Pharmacophore from a YAML file.

    Parameters
    ----------
    file_name : str
        Path to the YAML file.

    Returns
    -------
    Pharmacophore
    """
    with open(file_name, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return _from_dict(data)
