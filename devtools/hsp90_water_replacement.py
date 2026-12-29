"""Replay the Hsp90 Asn51 positional hypothesis of PHMT #207.

Only the three identified crystals are supported. Positions and distances
use angstroms. The approach angle at a nitrile is in degrees.
"""

import argparse
import json
from importlib.metadata import version
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from molsysmt.native import Structures

import pharmacophoremt as phmt
from devtools.hsp90_crystal_inputs import _SITE, _check, _molecule, _prepare
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Sphere
from pharmacophoremt.screening import PoseEvaluator

_RADII = (0.8, 1.2, 1.6)


def _dist(a, b):
    return round(float(np.linalg.norm(np.asarray(a) - b)), 6)


def _xyz(row, names):
    return np.array([row["ligand"][row["order"].index(n)] for n in names])


def _partners(row, graph):
    # The same ring positions have different PDB names across the series.
    active, control, asp = _xyz(row, [graph["tip"], graph["ring"][3], graph["ring"][8]])
    aa = {k: v["xyz"] for k, v in row["protein"].items()}
    checks = dict(
        tip_nd2=_dist(active, aa["51.ND2"]),
        tip_od1=_dist(active, aa["51.OD1"]),
        ring_asp93=_dist(asp, aa["93.OD2"]),
    )
    if graph["stem"]:
        (stem,) = _xyz(row, [graph["stem"]])
        u, v = stem - active, aa["51.ND2"] - active
        angle = float(np.rad2deg(np.arctan2(np.linalg.norm(np.cross(u, v)), u @ v)))
        checks.update(
            approach=round(angle, 5),
            distance_ok=2.4 <= checks["tip_nd2"] <= 3.5,
            angle120=angle >= 120,
            angle135=angle >= 135,
        )
    for name, partners in [
        ("target", [active, aa["51.ND2"]]),
        ("control", [control, aa["93.OD1"], aa["97.N"]]),
    ]:
        contacts = {}
        for k, w in row["waters"].items():
            distances = [_dist(w["xyz"], x) for x in partners]
            if max(distances) <= 3.5:
                contacts[k] = distances
        checks[name] = contacts
    return checks


def _ca_rows(row, keys, use_b):
    return np.array(
        [
            row["alternate_ca"].get(i, row["ca"][i][1:]) if use_b else row["ca"][i][1:]
            for i in keys
        ]
    )


def _align(parent, row, scope):
    keys = (
        [str(i) for i in _SITE]
        if scope == "local"
        else sorted(parent["ca"].keys() & row["ca"].keys(), key=int)
    )
    _check(all(row["ca"][i][0] == parent["ca"][i][0] for i in keys), "Cα mapping")
    n = len(keys)
    water_ids = sorted(row["waters"], key=int)
    extras = np.vstack([row["ligand"], [row["waters"][k]["xyz"] for k in water_ids]])
    x = _ca_rows(parent, keys, False)
    y = _ca_rows(row, keys, scope == "all_B")
    # Padding the reference to the same size does not enter selection_fit.
    xyz = np.stack([np.vstack([p, extras]) for p in (x, y)])
    fitted = msm.structure.least_rmsd_fit(
        Structures(coordinates=puw.quantity(xyz, "angstrom")),
        selection_fit=list(range(n)),
        reference_structure_index=0,
        parallel=False,
        num_threads=1,
        use_gpu=False,
        precision="double",
    )
    moved = puw.get_value(msm.get(fitted, coordinates=True), to_unit="angstrom")[1]
    _check(np.isfinite(moved).all(), "Nonfinite fit")
    cut = n + len(row["ligand"])
    rms = np.linalg.norm(moved[:n] - x) / np.sqrt(n)
    return (
        n,
        round(float(rms), 6),
        moved[n:cut],
        dict(zip(water_ids, moved[cut:], strict=True)),
    )


def _probe(graph, row, xyz, target, radius, control=None):
    mol = _molecule(graph, row["order"], xyz, control)
    system = msm.convert(mol, to_form="molsysmt.MolSys")
    model = phmt.Pharmacophore()
    model.add_interaction_site(
        InteractionSite(
            Sphere(puw.quantity(target, "angstrom"), puw.quantity(radius, "angstrom")),
            "hb acceptor",
            essential=True,
        )
    )
    # In the parent test any accepted atom. In the analogues ask specifically
    # for the terminal atom so no other part of the molecule can rescue it.
    ids = (
        list(range(len(xyz)))
        if graph["id"] == "42C"
        else [row["order"].index(graph["tip"])]
    )
    result = PoseEvaluator(model).evaluate(system, selection=ids, structure_index=0)
    _check(result["status"] in ("matched", "not_matched"), "Unassessed query")
    if result["status"] == "matched":
        _check(result["assignments"][0]["atom_indices"] == ids, "Unexpected match")
    return result


def _occupancy(distance, role, contact, waters, radius):
    hits = [k for k, d in waters if d <= radius]
    occupied = distance <= radius
    if len(hits) > 1 or (hits and occupied):
        return "ambiguous"
    if hits:
        return "water"
    if not occupied:
        return "unresolved"
    # Heavy-atom evidence only. Report the direction test independently.
    return "site_replacement" if role and contact else "occupation_only"


def _compare(data, ref, mobile, scope, details):
    p, row = (data["copies"][i] for i in (ref, mobile))
    graph = data["graphs"][mobile[:4]]
    parent = graph["id"] == "42C"
    n, rms, xyz, waters = _align(p, row, scope)
    mapped = xyz[[row["order"].index(a) for a in graph["ring"]]]
    ring_rms = np.linalg.norm(mapped - _xyz(p, data["graphs"]["4FCP"]["ring"])) / 3
    out = dict(n_ca=n, ca_rmsd=rms, ring_rmsd=round(float(ring_rms), 6))
    for label in ("target", "control"):
        (key,) = p["contacts"][label]
        center = p["waters"][key]["xyz"]
        ordered = sorted(
            ((k, _dist(pos, center)) for k, pos in waters.items()), key=lambda z: z[1]
        )
        water = ordered[0][0]
        out[label] = dict(
            water=water,
            distance=ordered[0][1],
            second=ordered[1][1],
            partners=water in row["contacts"][label],
        )
        if label == "control":
            continue
        tip = xyz[row["order"].index(graph["tip"])]
        distance = _dist(tip, center)
        out["offset"] = distance
        out["tip_xyz"] = np.round(tip, 6).tolist()
        out["tests"] = {}
        for radius in _RADII:
            probe = _probe(graph, row, xyz, center, radius)
            match = probe["status"] == "matched"
            _check(
                match == (not parent and distance <= radius),
                "Check positional assignment",
            )
            state = _occupancy(
                distance,
                match,
                row["contacts"].get("distance_ok", False),
                ordered,
                radius,
            )
            out["tests"][str(radius)] = [match, state]
            if radius == 1.2:
                control = "9H" if parent else "ethynyl"
                negative = _probe(graph, row, xyz, center, radius, control)
                _check(negative["status"] == "not_matched", "Unexpected negative match")
                out["negative"] = control
                details[f"{ref}/{mobile}/{scope}"] = dict(
                    query=probe, negative=negative
                )
    return out


def _measure(data):
    details = {}
    _check(
        data["length_unit"] == "angstrom" and data["angle_unit"] == "degree",
        "Check units",
    )
    for name, row in data["copies"].items():
        row["contacts"] = _partners(row, data["graphs"][name[:4]])
        if name.startswith("4FCP"):
            _check(
                len(row["contacts"]["target"]) == len(row["contacts"]["control"]) == 1,
                "Parent waters not unique",
            )
    comparisons = {}
    for ref in ("4FCPA", "4FCPB"):
        for name, row in data["copies"].items():
            if name == ref:
                continue
            scopes = ["local", "all_A"] + (["all_B"] if row["alternate_ca"] else [])
            comparisons[f"{ref}/{name}"] = {
                s: _compare(data, ref, name, s, details) for s in scopes
            }
    data["fits"] = comparisons
    return details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--unit", choices=["nm", "angstrom"], required=True)
    args = parser.parse_args()
    data = _prepare(args.inputs)
    units = [args.unit, "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    with (
        puw.context(standard_units=units),
        ackredit.session("Hsp90 water"),
        ackredit.capture("Asn51 comparison") as capture,
        phmt.attribution(),
    ):
        details = _measure(data)
    versions = {
        n: version(n)
        for n in (
            "pharmacophoremt",
            "molsysmt",
            "rdkit",
            "numpy",
            "pyunitwizard",
            "gemmi",
            "ackredit",
        )
    }
    record = dict(
        unit=args.unit,
        versions=versions,
        queries=details,
        attribution=json.loads(capture.attribution.to_json()),
    )
    args.output.mkdir(parents=True, exist_ok=False)
    for name, content in (("series", data), ("run", record)):
        (args.output / (name + ".json")).write_text(
            json.dumps(content, sort_keys=True, allow_nan=False) + "\n"
        )
    for key, fits in data["fits"].items():
        print(
            key,
            fits["local"]["offset"],
            fits["local"]["tests"]["1.2"],
            fits["local"]["control"],
        )


if __name__ == "__main__":
    main()
