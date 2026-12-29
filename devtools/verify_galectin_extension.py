"""Recheck PHMT #206 from the original AMBER/DCD and explicit analogue coordinates.

Use MDAnalysis distances in angstroms and reconstruct carbonyl directions from
the local plane. The grids, chemical graphs and radii are inputs to this check.
"""

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import MDAnalysis as mda
import numpy as np
from MDAnalysis.lib.distances import (
    calc_angles,
    calc_bonds,
    calc_dihedrals,
    distance_array,
)
from rdkit import Chem

from devtools.verify_galectin_paths import _check, _measure

_CORE = list(range(2230, 2273)) + [2274]
_NAMES = ("methyl", "amide", "isobutyl")


def _unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def _directions(xyz, pos):
    # Build the in-plane transverse vector with two cross products.
    axis = _unit(xyz[:, 46] - xyz[:, 45])
    normal = np.cross(axis, xyz[:, 44] - xyz[:, 45])
    side = _unit(np.cross(normal, axis))
    pair = np.stack([axis + sign * np.sqrt(3) * side for sign in (1, -1)], axis=1) / 2
    toward = _unit(pos[[507, 509]] - xyz[:, 46, None])
    dots = pair @ toward.transpose(0, 2, 1)

    def mismatch(sign):
        # For either ordering, the worse direction has the smaller cosine.
        forward = np.diagonal(sign * dots, axis1=1, axis2=2).min(axis=1)
        swapped = np.diagonal(sign * dots[:, ::-1], axis1=1, axis2=2).min(axis=1)
        return np.rad2deg(np.arccos(np.clip(np.maximum(forward, swapped), -1, 1)))

    return mismatch(1), mismatch(-1)


def _clashes(xyz, graph, pos, box, radii, env, retain):
    indices = np.arange(44, xyz.shape[1])
    n = len(xyz)
    added = xyz[:, 44:].reshape(-1, 3)
    is_h = np.array([a.GetAtomicNum() == 1 for a in graph.GetAtoms()])
    # The source cell is cubic. Include every atom within 12 A of the pivot.
    _check(
        np.max(np.linalg.norm(added - pos[2249], axis=-1)) < 7
        and max(env[0].max(), radii.max()) < 2.5,
        "Enlarge neighbor set",
    )
    ids = np.flatnonzero(distance_array(pos[2249], pos, box=box)[0] <= 12)
    keep = (ids < 2230) | ((8926 <= ids) & (ids <= 8931))
    bridge = (19261 <= ids) & (ids <= 19263)
    water = (ids >= 2275) & ~keep & ~bridge
    if retain:
        keep |= bridge
    env_r, env_h = env
    ext = ids[keep]
    distances = distance_array(added, pos[ext], box=box).reshape(n, len(indices), -1)
    pair_h = is_h[indices, None] | env_h[ext]
    ratios = distances / (radii[indices, None] + env_r[ext])
    heavy = ratios[:, ~pair_h].min(axis=1)
    h_min = distances[:, pair_h].min(axis=1)
    i, j = np.where(np.tril(Chem.GetDistanceMatrix(graph) > 3))
    index = i >= 44
    i, j = i[index], j[index]
    internal = calc_bonds(xyz[:, i].reshape(-1, 3), xyz[:, j].reshape(-1, 3)).reshape(
        n, -1
    )
    mask = is_h[i] | is_h[j]
    if (~mask).any():
        heavy = np.minimum(
            heavy, (internal / (radii[i] + radii[j]))[:, ~mask].min(axis=1)
        )
    h_min = np.minimum(h_min, internal[:, mask].min(axis=1))
    other = ids[water]
    d = distance_array(added, pos[other], box=box).reshape(n, len(indices), -1)
    cut = np.where(
        is_h[indices, None] | env_h[other],
        1.3,
        0.8 * (radii[indices, None] + env_r[other]),
    )
    oxygen = 2275 + 3 * ((other - 2275) // 3)
    overlaps = [np.unique(oxygen[m]).tolist() for m in np.any(d < cut, axis=1)]
    return heavy, h_min, overlaps


def _test_geometry(xyz, pos):
    acceptor = xyz[:, 46]

    def repeat(atom):
        return np.broadcast_to(pos[atom], acceptor.shape)

    ha, dha = [], []
    for d, h in [(496, 507), (497, 509)]:
        ha.append(calc_bonds(repeat(h), acceptor))
        dha.append(np.rad2deg(calc_angles(repeat(d), repeat(h), acceptor)))
    near = calc_bonds(repeat(19261), acceptor)
    return near, np.stack(ha, axis=1), np.stack(dha, axis=1)


def _read_graph(path):
    mol = Chem.SDMolSupplier(str(path), removeHs=False)[0]
    _check(Chem.GetFormalCharge(mol) == 0, "Charge")
    Chem.AssignStereochemistryFrom3D(mol, replaceExistingTags=True)
    return mol, dict(
        Chem.FindMolChiralCenters(
            mol, includeUnassigned=True, useLegacyImplementation=False
        )
    )


def _structure_check(name, xyz, geometry, heavy, h_min, water_counts, pos, box):
    def compare(key, values, tolerance=1e-5):
        np.testing.assert_allclose(
            geometry[name + "_" + key], values, atol=tolerance, rtol=0
        )

    compare("arm", xyz[:, 44:] / 10)
    compare("other_waters", water_counts, 0)
    for key, values in [("heavy", heavy), ("hydrogen", h_min / 10)]:
        saved = geometry[name + "_" + key]
        np.testing.assert_allclose(values, saved[:, 0], atol=1e-5, rtol=0)
        neighbors = np.stack(
            [
                pos[int(j)] if j >= 0 else xyz[i, int(-j)]
                for i, j in enumerate(saved[:, 2])
            ]
        )
        lengths = calc_bonds(
            xyz[np.arange(len(xyz)), saved[:, 1].astype(int)], neighbors, box=box
        )
        np.testing.assert_allclose(lengths / 10, saved[:, 3], atol=1e-5, rtol=0)
    quartets = [(1, 2, 19, 44)]
    if name != "methyl":
        quartets += [(2, 19, 44, 45), (19, 44, 45, 46)]
    angles = np.stack(
        [np.rad2deg(calc_dihedrals(*(xyz[:, i] for i in q))) for q in quartets], axis=1
    )
    error = (angles - geometry[name + "_angles"] + 180) % 360 - 180
    np.testing.assert_allclose(error, 0, atol=1e-3, rtol=0)


def _audit(root, sample, out):
    u = mda.Universe(str(root / "solvated_system.prmtop"), str(sample / "sample.dcd"))
    record = json.loads((out / "results.json").read_text())
    _, parent = _read_graph(root / "thiolactose.sdf")
    analogues = {}
    for name in _NAMES:
        graph, labels = _read_graph(out / (name + ".sdf"))
        _check(
            len(parent) == 10 and parent[3] == "R" and labels == {**parent, 3: "S"},
            "Check CIP priorities",
        )
        _check(
            [a.GetSymbol() for a in graph.GetAtoms()]
            == record["arms"][name]["elements"],
            "Atom order",
        )
        analogues[name] = graph
    verified = {}
    with np.load(out / "conformations.npz") as bank, np.load(out / "geometry.npz") as g:
        np.testing.assert_array_equal(bank["frame_indices"], np.arange(21, 33))
        env = (bank["env_radii"] * 10, u.atoms.elements == "H")
        np.testing.assert_array_equal(env[1], bank["env_hydrogens"])
        coords = {name: bank[name] * 10 for name in _NAMES}
        for index, ts in enumerate(u.trajectory[21:33]):
            frame = str(ts.frame)
            row = record["parent"][frame]
            pos, box = ts.positions, ts.dimensions
            _check(abs(ts.time - row["time_ps"]) < 1e-6, "Time mapping")
            triples = (
                row["direct"]
                + row["water"]
                + [[1104, 1115, 8929], [8929, 8930, 8926], [8926, 8927, 2249]]
            )
            legs = _measure(pos, triples, box)
            _check(np.all((legs[:, 0] < 2.5) & (legs[:, 1] > 120)), "Parent contacts")
            bridge = _measure(
                pos, [[496, 507, 19261], [497, 509, 19261], [19261, 19262, 2249]], box
            )
            present = (bridge[:, 0] < 2.5) & (bridge[:, 1] > 120)
            _check(
                present[:2].all() and present.all() == row["retained"], "Arg144 control"
            )
            passes = {}
            for name, graph in analogues.items():
                xyz = coords[name][index]
                table = record["arms"][name]["frames"][frame]
                np.testing.assert_allclose(
                    xyz[:, :44] - pos[_CORE], 0, rtol=0, atol=1e-5
                )
                heavy, h_min, overlaps = _clashes(
                    xyz, graph, pos, box, g[name + "_radii"] * 10, env, name == "methyl"
                )
                water_counts = np.array([len(x) for x in overlaps])
                _check(
                    overlaps[table["example"]] == table["other_water_conflicts"],
                    "Incidental waters",
                )
                anchor = ts.frame == 29
                if anchor:
                    _structure_check(name, xyz, g, heavy, h_min, water_counts, pos, box)
                if name != "methyl":
                    near, ha, dha = _test_geometry(xyz, pos)
                    donors = ((ha < 2.5) & (dha > 120)).all(axis=1)
                    reached = near <= 1.2
                    _check(reached.sum() == table["counts"]["near"], "Reach")
                    if anchor:
                        for key, value in (
                            ("to_water", near / 10),
                            ("ha", ha / 10),
                            ("dha", dha),
                        ):
                            np.testing.assert_allclose(
                                value,
                                g[name + "_" + key],
                                atol=0.002 if key == "dha" else 1e-5,
                                rtol=0,
                            )
                if name == "amide":
                    error, rev = _directions(xyz, pos)
                    if anchor:
                        for key, v in [("error", error), ("reversed_error", rev)]:
                            np.testing.assert_allclose(
                                v, g["amide_" + key], atol=0.002, rtol=0
                            )
                    good = donors & reached
                    _check(
                        good.sum() == table["counts"]["both_donors"]
                        and (good & (error <= 45)).sum()
                        == table["counts"]["two_directions"]
                        and (good & (rev <= 45)).sum()
                        == table["reversed"]["two_directions"],
                        "Direction counts",
                    )
                    passes["directed"] = np.flatnonzero(good & (error <= 45)).tolist()
                for label, expected in table["sensitivity"].items():
                    radius, tolerance = map(float, label.split("/"))
                    ok = (heavy >= radius) & (h_min >= 1.3)
                    if name == "methyl":
                        ok &= present.all()
                    elif name == "amide":
                        ok &= good & (error <= tolerance)
                    else:
                        ok[:] = False
                    clean = ok & (water_counts == 0)
                    _check(
                        [ok.sum(), clean.sum()] == expected,
                        f"{frame} {name} {label} sensitivity",
                    )
                    if label == "0.8/45":
                        passes[name] = np.flatnonzero(clean).tolist()
                        _check(
                            clean.sum() == table["counts"]["no_extra_water"],
                            "Pass count",
                        )
                    if name == "amide" and label == "0.75/60":
                        passes["relaxed"] = [
                            dict(
                                index=int(j),
                                torsions=g["amide_angles"][j].tolist(),
                                error_deg=round(float(error[j]), 3),
                                heavy_ratio=round(float(heavy[j]), 5),
                                nearest_H_A=round(float(h_min[j]), 5),
                            )
                            for j in np.flatnonzero(clean)
                        ]
            verified[frame] = passes
    result = dict(
        verified=verified,
        mdanalysis=version("MDAnalysis"),
        dcd_sha256=hashlib.sha256((sample / "sample.dcd").read_bytes()).hexdigest(),
    )
    (out / "verified.json").write_text(
        json.dumps(result, sort_keys=True, allow_nan=False) + "\n"
    )
    print(
        out.name,
        len(verified),
        "frames",
        sum(len(r["methyl"]) for r in verified.values()),
        "retention passes",
        [r["relaxed"] for r in verified.values() if r["relaxed"]],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("inputs", "sample", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    _audit(args.inputs, args.sample, args.output)


if __name__ == "__main__":
    main()
