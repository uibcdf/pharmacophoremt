"""Saved Pharmer field import with explicit scientific projection decisions."""

import json
from copy import deepcopy

import molsysmt as msm
from argdigest import arg_digest
from smonitor import signal

from pharmacophoremt import interaction_site as interaction_sites
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion.pharmer_io import CONFIG

from ._pharmer_profile import DIRECTED, _plan
from ._projection import _loss_policy, _options, _sphere_export, _write_export


@signal(tags=["io", "pharmer", "read"])
@arg_digest(config=CONFIG)
def from_pharmer(pharmacophore, *, return_report=False, on_loss="warn"):
    """Read supported fields with a warn/raise/ignore scientific loss policy.

    Disabled points are omitted before parsing; missing enabled means True.
    Source units are angstroms. A false/zero vector_on disables direction;
    otherwise one declared vector is preserved for supported directional roles.
    Optional/negated requirements, nonneutral size bounds, unknown fields and
    unapplied engine settings are reported instead of silently claimed preserved.

    Strict loss refusal and promoted warnings precede model/site/molecule
    construction. Reports retain field paths, not original molecular payloads.
    Lossy imports also retain a detached metadata['pharmer']['import_report'].
    With return_report=True return (model, report); otherwise return the model.
    No external engine or equivalent screening/angle policy is inferred.
    """
    _options(return_report, on_loss)
    if isinstance(pharmacophore, str):
        if not pharmacophore.endswith(".json"):
            raise NotImplementedError
        print(f"Reading file: {pharmacophore}")
        with open(pharmacophore) as stream:
            pharmacophore = json.load(stream)
    rows, report = _plan(pharmacophore)
    _loss_policy(report, on_loss)

    from pharmacophoremt.pharmacophore import Pharmacophore

    model = Pharmacophore()
    print(f"Number of points in JSON: {len(pharmacophore['points'])}")
    spherical = {
        "Aromatic": interaction_sites.AromaticRingSphere,
        "Hydrophobic": interaction_sites.HydrophobicSphere,
        "HydrogenAcceptor": interaction_sites.HBAcceptorSphere,
        "HydrogenDonor": interaction_sites.HBDonorSphere,
        "PositiveIon": interaction_sites.PositiveChargeSphere,
        "NegativeIon": interaction_sites.NegativeChargeSphere,
        "ExclusionSphere": interaction_sites.ExcludedVolumeSphere,
        "InclusionSphere": interaction_sites.IncludedVolumeSphere,
    }
    directional = {
        "Aromatic": interaction_sites.AromaticRingSphereAndVector,
        "HydrogenAcceptor": interaction_sites.HBAcceptorSphereAndVector,
        "HydrogenDonor": interaction_sites.HBDonorSphereAndVector,
    }
    for _, point, direction in rows:
        center = puw.quantity([point[key] for key in ("x", "y", "z")], "angstroms")
        radius = puw.quantity(point["radius"], "angstroms")
        site = (
            spherical[point["name"]](center, radius)
            if direction is None
            else directional[point["name"]](center, radius, direction)
        )
        model.add_interaction_site(site)
    if report["disabled_point_indices"]:
        model.metadata["pharmer"] = {
            "source_point_indices": [index for index, _, _ in rows],
            "disabled_point_indices": list(report["disabled_point_indices"]),
        }
    if report["losses"] or report["unapplied_settings"]:
        model.metadata.setdefault(
            "pharmer",
            {
                "source_point_indices": [index for index, _, _ in rows],
                "disabled_point_indices": [],
            },
        )["import_report"] = deepcopy(report)
    if "ligand" in pharmacophore:
        model.molecular_system = msm.convert(
            pharmacophore["ligand"], to_form="molsysmt.MolSys"
        )
    return (model, deepcopy(report)) if return_report else model


@signal(tags=["io", "pharmer", "write"])
@arg_digest(config=CONFIG)
def to_pharmer(
    pharmacophore,
    file_name,
    *,
    on_loss="raise",
    return_report=False,
    skip_digestion=False,
):
    """Write the supported spherical Pharmer profile in angstroms.

    Directed spheres use dimensionless unit vectors. By default a loss of
    feature alternatives, essential status or weight raises ProjectionLossError.
    Opt into those projections with on_loss="warn" or "ignore". Unsupported
    families and shapes always raise. Return the field report on request.
    """
    _options(return_report, on_loss)
    types = {
        "aromatic ring": "Aromatic",
        "hydrophobicity": "Hydrophobic",
        "hb acceptor": "HydrogenAcceptor",
        "hb donor": "HydrogenDonor",
        "included volume": "InclusionSphere",
        "excluded volume": "ExclusionSphere",
        "positive charge": "PositiveIon",
        "negative charge": "NegativeIon",
    }
    rows, report = _sphere_export(
        pharmacophore, "pharmer_export", types, DIRECTED, on_loss
    )
    points = []
    for name, (x, y, z), radius, direction in rows:
        point = dict(
            name=name,
            x=x,
            y=y,
            z=z,
            radius=radius,
            enabled=True,
            vector_on=int(direction is not None),
            hasvec=direction is not None,
            minsize="",
            maxsize="",
            selected=False,
        )
        if direction is not None:
            point["svector"] = dict(zip("xyz", direction, strict=True))
        points.append(point)
    _write_export(
        file_name, json.dumps({"points": points}, allow_nan=False).encode("utf-8")
    )
    return report if return_report else None
