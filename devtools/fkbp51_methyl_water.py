"""Measure two deposited FKBP51 methyl pairs and original water sites (PHMT #209)."""

import argparse
import json
from importlib.metadata import version
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from molsysmt.native import Structures

import pharmacophoremt as phmt
from devtools.fkbp51_crystal_inputs import _PARENTS, _SITE, _check, _prepare
from devtools.hsp90_crystal_inputs import _molecule
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Sphere
from pharmacophoremt.screening import PoseEvaluator

_RADII = (0.8, 1.2, 1.6)


_SHORT = (2.6, 3.0, 3.2)
_ROLES = ("hydrophobicity", "hb acceptor", "hb donor")


def _dist(a, b):
    return round(float(np.linalg.norm(np.asarray(a) - b)), 6)


def _pick(points, alt):
    # For 7APS chain A residue 28 the second deposited Cα is C.
    _check(set(points) in ({""}, {"A", "B"}, {"A", "C"}), "Check alternate labels")
    return points[sorted(points)[-1 if alt == "B" else 0]]


def _align(p, m, scope):
    region, a, b = scope.split("_")
    keys = (
        [str(i) for i in _SITE]
        if region == "local"
        else sorted(p["ca"].keys() & m["ca"].keys(), key=int)
    )
    _check(all(p["ca"][i]["name"] == m["ca"][i]["name"] for i in keys), "Cα identity")
    extra = {**m["ligand"], **{k: w["xyz"] for k, w in m["waters"].items()}}
    _check(len(extra) == len(m["ligand"]) + len(m["waters"]), "Point labels")
    n = len(keys)
    # Padding does not enter selection_fit.
    xyz = np.array(
        [
            [*[_pick(row["ca"][i]["positions"], alt) for i in keys], *extra.values()]
            for row, alt in ((p, a), (m, b))
        ]
    )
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
    rms = np.linalg.norm(moved[:n] - xyz[0, :n]) / np.sqrt(n)
    return n, round(float(rms), 6), dict(zip(extra, moved[n:], strict=True))


def _probe(graph, xyz, atom, role, target, radius):
    order = graph["names"]
    mol = _molecule(graph, order, [xyz[i] for i in order])
    idx = order.index(atom)
    system = msm.convert(mol, to_form="molsysmt.MolSys")
    model = phmt.Pharmacophore()
    model.add_interaction_site(
        InteractionSite(
            Sphere(puw.quantity(target, "angstrom"), puw.quantity(radius, "angstrom")),
            role,
            essential=True,
        )
    )
    ids = [idx]
    result = PoseEvaluator(model).evaluate(system, selection=ids, structure_index=0)
    _check(result["status"] in ("matched", "not_matched"), "Unassessed query")
    if result["status"] == "matched":
        _check(result["assignments"][0]["atom_indices"] == ids, "Unexpected match")
    return result


def _approaches(row, k, alt):
    xyz = row["waters"][k]["xyz"]
    return {
        i: _dist(xyz, _pick(positions, alt)) for i, positions in row["partners"].items()
    }


def _control(d):
    return max(d["83.N"], d["84.N"], d["85.N"], min(d["91.OD1"], d["91.OD2"])) <= 3.5


def _carbons(graph, xyz, center):
    return min(
        [_dist(xyz[k], center), k]
        for k, e in graph["elements"].items()
        if e == "C" and k != graph["methyl"]
    )


def _evidence(waters, tip, old, parent, cutoff):
    if waters:
        return "water_present"
    if parent <= cutoff:
        return "parent_conflict"
    if old <= cutoff:
        return "other_carbon"
    if tip <= cutoff:
        return "short_methyl"
    return "unresolved"


def _compare(d, ref, mobile, scope, details):
    p, m = (d["copies"][k] for k in (ref, mobile))
    g, h = (d["graphs"][k[:4]] for k in (ref, mobile))
    n, rms, moved = _align(p, m, scope)
    offsets = [
        np.sum((p["ligand"][i] - moved[j]) ** 2)
        for i, j in zip(g["names"][:10], h["names"][:10], strict=True)
    ]
    out = dict(
        n_ca=n, ca_rmsd=rms, core_rmsd=round(float(np.sqrt(np.mean(offsets))), 6)
    )
    for label, water in zip(("target", "control"), _PARENTS[ref[:4]], strict=True):
        center = p["waters"][water]["xyz"]
        distances = sorted([_dist(moved[k], center), k] for k in m["waters"])
        out[label] = dict(
            nearest=distances[:2],
            inside={str(r): [k for x, k in distances if x <= r] for r in _RADII},
        )
        if label == "control":
            out[label]["contacts"] = _approaches(m, distances[0][1], scope[-1])
            out[label]["preserved"] = _control(out[label]["contacts"])
            continue
        out["parent"] = _carbons(g, p["ligand"], center)
        out["inherited"] = _carbons(h, moved, center)
        if not h["methyl"]:
            continue
        name = h["methyl"]
        tip = _dist(moved[name], center)
        out["methyl"] = tip
        out["methyl_xyz"] = np.round(moved[name], 6).tolist()
        out["tests"] = {}
        for r in _RADII:
            roles = {}
            for role in _ROLES if r == 1.2 else _ROLES[:1]:
                result = _probe(h, moved, name, role, center, r)
                details[f"{ref}/{mobile}/{scope}/{role}/{r}"] = result
                roles[role] = result["status"]
            inside = out["target"]["inside"][str(r)]
            out["tests"][str(r)] = dict(
                roles=roles,
                center_hit=tip <= r,
                checks={
                    str(c): _evidence(
                        inside, tip, out["inherited"][0], out["parent"][0], c
                    )
                    for c in _SHORT
                },
            )
    return out


def _measure(data):
    _check(data["length_unit"] == "angstrom", "Check units")
    details = {}
    for k, row in data["copies"].items():
        graph = data["graphs"][k[:4]]
        _check(row["signs"] == graph["ideal_signs"], "Review crystallographic stereo")
        xyz = row["ligand"]
        tip = graph["tip"]
        row["near_tip"] = sorted(
            [_dist(xyz[tip], w["xyz"]), i] for i, w in row["waters"].items()
        )[:2]
        row["gln85"] = {}
        for alt in ("A", "B"):
            candidates = {i: _approaches(row, i, alt)["85.O"] for i in row["waters"]}
            row["gln85"][alt] = {i: v for i, v in candidates.items() if v <= 3.5}
        if k.startswith(("7APT", "7APS")):
            left, right = graph["names"][12:14]
            row["branch_bond"] = _dist(xyz[left], xyz[right])
        if graph["methyl"] is None:
            anchor, control = _PARENTS[k[:4]]
            _check(
                row["near_tip"][0][1] == anchor
                and _control(_approaches(row, control, "A")),
                "Parent sites",
            )
        else:
            row["controls"] = {}
            # Post hoc positive control for the separate SMARTS role query.
            aromatic = "CAV" if graph["id"] == "RR5" else "CBG"
            for name, role in [(tip, t) for t in _ROLES] + [
                (graph["carbonyl"], "hb acceptor"),
                (aromatic, "hydrophobicity"),
            ]:
                query = _probe(graph, xyz, name, role, xyz[name], 1.2)
                row["controls"][name + "/" + role] = query["status"]
                details[f"{k}/{name}/{role}"] = query
    data["fits"] = {}
    for ref, targets in {
        "7APTA": ["7APSA", "7APSB", "7APQAA", "7APQAB"],
        "7APQAA": ["7APWA", "7APTA"],
        "7APQAB": ["7APWA", "7APTA"],
    }.items():
        for mobile in targets:
            # A/B are independent perturbations on each side of the fit.
            fits = data["fits"][ref + "/" + mobile] = {}
            for region in ("local", "all"):
                options = []
                for key in (ref, mobile):
                    ca = data["copies"][key]["ca"]
                    alt = any(
                        len(item["positions"]) > 1
                        for i, item in ca.items()
                        if region == "all" or int(i) in _SITE
                    )
                    options.append("AB" if alt else "A")
                for a in options[0]:
                    for b in options[1]:
                        scope = f"{region}_{a}_{b}"
                        fits[scope] = _compare(data, ref, mobile, scope, details)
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
        ackredit.session("FKBP51 water"),
        ackredit.capture("Methyl comparison") as capture,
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
            "scipy",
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
    for name, fits in data["fits"].items():
        f = fits["local_A_A"]
        print(
            name,
            f.get("methyl"),
            f["target"]["nearest"][0],
            f["control"]["nearest"][0],
            f["core_rmsd"],
        )


if __name__ == "__main__":
    main()
