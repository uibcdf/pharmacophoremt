"""Test positional overlap and water contacts in the two Con A crystals (PHMT #208)."""

import argparse
import json
from importlib.metadata import version
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from molsysmt.native import Structures

import pharmacophoremt as phmt
from devtools.cona_crystal_inputs import _RING, _SITE, _check, _molecule, _prepare
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Sphere
from pharmacophoremt.screening import PoseEvaluator

_RADII = (0.8, 1.2, 1.6)


def _dist(a, b):
    return round(float(np.linalg.norm(np.asarray(a) - b)), 6)


_CUTOFFS = (3.2, 3.5, 3.8)
_PARTNERS = ("14.ND2", "16.OD1", "16.OD2", "228.NH1", "228.NH2")


def _connects(d, cutoff):
    return (
        d["14.ND2"] <= cutoff
        and min(d["16.OD1"], d["16.OD2"]) <= cutoff
        and min(d["228.NH1"], d["228.NH2"]) <= cutoff
    )


def _bridges(near, cutoff):
    # All four contacts must refer to one and the same water oxygen.
    return sorted(
        k for k, d in near.items() if d["ligand"] <= cutoff and _connects(d, cutoff)
    )


def _contacts(row, waters):
    aa = {k: a["xyz"] for k, a in row["protein"].items()}
    tip = row["tip"]["xyz"]

    def distances(pt):
        return {k: _dist(pt, aa[k]) for k in _PARTNERS}

    salt = {
        n + "-" + o: _dist(aa[n], aa[o]) for n in _PARTNERS[3:] for o in _PARTNERS[1:3]
    }
    near = {}
    for k, w in waters.items():
        pt = w["xyz"]
        ligand = _dist(pt, tip)
        if ligand <= max(_CUTOFFS) or _dist(pt, aa["14.ND2"]) <= max(_CUTOFFS):
            near[k] = dict(ligand=ligand, **distances(pt))
    return dict(
        direct=distances(tip),
        salt=salt,
        near=near,
        bridges={str(c): _bridges(near, c) for c in _CUTOFFS},
    )


def _align(p, row, waters, scope):
    keys = (
        [str(i) for i in _SITE]
        if scope == "local"
        else sorted(p["ca"].keys() & row["ca"].keys(), key=int)
    )
    _check(all(p["ca"][k][0] == row["ca"][k][0] for k in keys), "Cα mapping")
    extra = {
        **row["ligand"],
        **{k: s["xyz"] for k, s in row["protein"].items()},
        **{k: w["xyz"] for k, w in waters.items()},
    }
    n = len(keys)
    xyz = np.array(
        [[*[c["ca"][k][1:] for k in keys], *extra.values()] for c in (p, row)]
    )
    # Only Cα positions enter the fit. The extra points move with the mobile chain.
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


def _probe(graph, xyz, target, radius, *, carbon=False):
    mol, idx = _molecule(graph, xyz, carbon=carbon)
    system = msm.convert(mol, to_form="molsysmt.MolSys")
    model = phmt.Pharmacophore()
    model.add_interaction_site(
        InteractionSite(
            Sphere(puw.quantity(target, "angstrom"), puw.quantity(radius, "angstrom")),
            "hb acceptor",
            essential=True,
        )
    )
    ids = [idx]
    result = PoseEvaluator(model).evaluate(system, selection=ids, structure_index=0)
    _check(result["status"] in ("matched", "not_matched"), "Unassessed query")
    if result["status"] == "matched":
        _check(result["assignments"][0]["atom_indices"] == ids, "Unexpected match")
    return result


def _outcome(inside, bridges, match, direct):
    if len(inside) > 1 or len(bridges) > 1 or (inside and match):
        return "ambiguous"
    if bridges:
        if inside and inside != bridges:
            return "ambiguous"
        return "bridge_inside" if inside else "bridge_outside"
    if inside:
        return "incomplete"
    if match:
        return "possible_direct" if direct else "position_only"
    return "unresolved"


def _compare(data, ref, name, scope, details):
    p, row = (data["copies"][k] for k in (ref, name))
    contacts = row["contacts"]
    graph = data["graphs"][name[:4]]
    waters = data["entries"][name[:4]]["waters"]
    (anchor,) = p["contacts"]["bridges"]["3.5"]
    center = data["entries"]["1CVN"]["waters"][anchor]["xyz"]
    n, rms, moved = _align(p, row, waters, scope)
    ring_rms = np.sqrt(
        np.mean([np.sum((moved[k] - p["ligand"][k]) ** 2) for k in _RING])
    )

    def shift(a, b):
        return _dist(p["protein"][a]["xyz"], moved[b])

    arg_move = {a: shift(a, a) for a in ("228.CZ", "228.NH1", "228.NH2")}
    arg_move["near_N"] = shift(
        min(_PARTNERS[3:], key=p["contacts"]["near"][anchor].get),
        min(_PARTNERS[3:], key=lambda k: _dist(moved[k], center)),
    )
    order = sorted([(_dist(moved[k], center), k) for k in waters])
    offset = _dist(moved[graph["tip"]], center)
    observed = set().union(*contacts["bridges"].values())
    out = dict(
        n_ca=n,
        ca_rmsd=rms,
        ring_rmsd=round(float(ring_rms), 6),
        arg_move=arg_move,
        offset=offset,
        tip_xyz=np.round(moved[graph["tip"]], 6).tolist(),
        nearest=order[:2],
        bridge_offsets={k: _dist(moved[k], center) for k in sorted(observed)},
        tests={},
    )
    for r in _RADII:
        inside = sorted(k for d, k in order if d <= r)
        query = _probe(graph, moved, center, r)
        match = query["status"] == "matched"
        _check(match == (offset <= r), "Positional match")
        states = {
            str(c): _outcome(
                inside,
                contacts["bridges"][str(c)],
                match,
                _connects(contacts["direct"], c),
            )
            for c in _CUTOFFS
        }
        out["tests"][str(r)] = dict(inside=inside, match=match, states=states)
        details[f"{ref}/{name}/{scope}/{r}"] = query
    return out


def _measure(data):
    _check(data["length_unit"] == "angstrom", "Check units")
    details = {}
    for name, row in data["copies"].items():
        graph = data["graphs"][name[:4]]
        row["contacts"] = _contacts(row, data["entries"][name[:4]]["waters"])
        row["controls"] = {}
        for carbon, label in ((False, "OH"), (True, "carbon")):
            query = _probe(graph, row["ligand"], row["tip"]["xyz"], 1.2, carbon=carbon)
            _check(
                query["status"] == ("not_matched" if carbon else "matched"),
                "Role control",
            )
            row["controls"][label] = query["status"]
            details[f"{name}/{label}"] = query
    data["fits"] = {}
    for chain, w in zip("ABCD", ["A268", "B257", "C256", "D249"], strict=True):
        ref = "1CVN" + chain
        _check(data["copies"][ref]["contacts"]["bridges"]["3.5"] == [w], "Parent water")
        for name in data["copies"]:
            if name != ref:
                data["fits"][f"{ref}/{name}"] = {
                    s: _compare(data, ref, name, s, details) for s in ("local", "all")
                }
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
        ackredit.session("Con A water"),
        ackredit.capture("Trimannoside comparison") as capture,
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
    for key, fits in data["fits"].items():
        f = fits["local"]
        print(key, f["offset"], f["bridge_offsets"], f["tests"]["1.2"]["states"]["3.5"])


if __name__ == "__main__":
    main()
