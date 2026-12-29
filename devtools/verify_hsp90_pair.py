"""Independent check of the #207 Hsp90 measurements against mmCIF and CCP4.

Read the orthorhombic map files in their original axis order. Only the
three deposited grids specified in this study are supported.
"""

import argparse
import json
import struct
from importlib.metadata import version
from pathlib import Path

import gemmi
import numpy as np
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from scipy.ndimage import map_coordinates
from scipy.spatial.transform import Rotation


def _equal(a, b, tol=1e-6):
    np.testing.assert_allclose(a, b, rtol=0, atol=tol)


def _read(path):
    cif = MMCIF2Dict(str(path))
    cols = "auth_asym_id auth_seq_id auth_atom_id label_alt_id Cartn_x Cartn_y Cartn_z auth_comp_id"
    xyz = {}
    for chain, i, atom, alt, x, y, z, name in zip(
        *(cif["_atom_site." + k] for k in cols.split()), strict=True
    ):
        xyz.setdefault(chain, {})[i, atom, alt] = np.array(
            [float(x), float(y), float(z)]
        )
    return xyz


def _map_file(path):
    with path.open("rb") as f:
        header = struct.unpack("<10i6f3i3f2i", f.read(96))
        f.seek(1024)
        symmetry = [
            gemmi.Op(f.read(80).decode("ascii").strip())
            for _ in range(header[23] // 80)
        ]
        shape = header[:3]
        if header[3:10] != (2, 0, 0, 0, *shape) or header[13:19] != (
            90,
            90,
            90,
            1,
            2,
            3,
        ):
            raise ValueError("Review grid or symmetry")
        cell = np.array(header[10:13])
        values = np.fromfile(f, dtype="<f4").reshape(shape, order="F").astype(float)
        return cell, symmetry, (values - values.mean()) / values.std()


def _crystal_nearby(center, oxygen, cell, operations):
    # Include waters of both chains and all crystallographic equivalents.
    hits = []
    for op in operations:
        fractional = (oxygen / cell) @ np.array(op.rot).T / op.DEN + np.array(
            op.tran
        ) / op.DEN
        delta = fractional - center / cell
        hits.extend(np.linalg.norm((delta - np.rint(delta)) * cell, axis=1))
    return np.sort(hits)[:2]


def _observed(source, copy, graph, cell, grid):
    for a, p in zip(copy["order"], copy["ligand"], strict=True):
        _equal(source["301", a, "."], p)
    probes = [copy["tip"], *copy["protein"].values(), *copy["waters"].values()]
    points = np.array([source[str(item["id"]), item["atom"], "."] for item in probes])
    _equal(points, [p["xyz"] for p in probes])
    rho = map_coordinates(
        grid, (points / cell * grid.shape).T, order=1, mode="grid-wrap"
    )
    _equal(rho, [p["map_sigma"] for p in probes], 0.0006)
    tip = points[0]
    nd = source["51", "ND2", "."]
    measure = copy["contacts"]
    _equal(np.linalg.norm(nd - tip), measure["tip_nd2"])
    _equal(np.linalg.norm(source["51", "OD1", "."] - tip), measure["tip_od1"])
    if graph["stem"]:
        u = source["301", graph["stem"], "."] - tip
        v = nd - tip
        angle = np.degrees(np.arccos((u @ v) / np.linalg.norm(u) / np.linalg.norm(v)))
        _equal(angle, measure["approach"], 1e-5)
    ring = source["301", graph["ring"][3], "."]
    for key, partners in [
        ("target", [tip, nd]),
        ("control", [ring, source["93", "OD1", "."], source["97", "N", "."]]),
    ]:
        seen = set()
        for (i, atom, _), x in source.items():
            if int(i) < 400 or atom != "O":
                continue
            d = np.linalg.norm(partners - x, axis=1)
            if np.all(d <= 3.5):
                seen.add(i)
                _equal(d, measure[key][i])
        if seen != set(measure[key]):
            raise ValueError("Different bridge")
    return len(points)


def _ca(source, alternative):
    return {
        i: p
        for (i, atom, alt), p in source.items()
        if atom == "CA" and alt in (".", alternative)
    }


def _plane(x, copy, graph, cell, grid, axes):
    # Use a different three-atom plane in each structure. No rotation
    # chosen for this illustration participates in the Cα comparisons.
    donor = x["51", "ND2", "."]
    if graph["stem"]:
        center = x["301", graph["tip"], "."]
        lower = x["301", graph["stem"], "."]
    else:
        (water,) = copy["contacts"]["target"]
        center = x[water, "O", "."]
        lower = x["301", "N7", "."]
    u = (donor - center) / np.linalg.norm(donor - center)
    v = center - lower
    v -= u * (v @ u)
    v /= np.linalg.norm(v)
    xx, yy = np.meshgrid(axes["x"], axes["y"])
    p = center + xx[..., None] * u + yy[..., None] * v
    raw = (p / cell) * grid.shape
    return map_coordinates(
        grid, np.moveaxis(raw, -1, 0), order=1, mode="grid-wrap"
    ).astype(np.float32)


def _audit(root, out):
    series = json.loads((out / "series.json").read_text())
    atoms = {}
    crystal = {}
    probes = 0
    planes = {"x": np.arange(-40, 95) / 20, "y": np.arange(-80, 33) / 20}
    for name, graph in series["graphs"].items():
        coords = _read(root / f"{name}.cif")
        cell, symmetry, grid = _map_file(root / f"{name}.ccp4")
        water = np.array(
            [
                p
                for chain in coords.values()
                for (i, a, _), p in chain.items()
                if int(i) >= 400 and a == "O"
            ]
        )
        crystal[name] = (water, cell, symmetry)
        for chain, x in coords.items():
            key = name + chain
            atoms[key] = x
            probes += _observed(x, series["copies"][key], graph, cell, grid)
            planes[key] = _plane(x, series["copies"][key], graph, cell, grid, planes)
    np.savez_compressed(out / "planes.npz", **planes)
    checks = {}
    for pair, scopes in series["fits"].items():
        parent, name = pair.split("/")
        p = atoms[parent]
        x = atoms[name]
        graph = series["graphs"][name[:4]]
        target = series["copies"][parent]["contacts"]
        for scope, fit in scopes.items():
            a, b = _ca(p, "A"), _ca(x, "B" if scope == "all_B" else "A")
            keys = (
                list(map(str, series["local_ca"]))
                if scope == "local"
                else sorted(a.keys() & b.keys())
            )
            _equal(len(keys), fit["n_ca"])
            fixed, mobile = (np.array([r[k] for k in keys]) for r in [a, b])
            u, v = fixed.mean(axis=0), mobile.mean(axis=0)
            rotation, rssd = Rotation.align_vectors(fixed - u, mobile - v)
            _equal(rssd / np.sqrt(len(keys)), fit["ca_rmsd"])
            ring = np.stack([x["301", k, "."] for k in graph["ring"]])
            common = np.stack(
                [p["301", k, "."] for k in series["graphs"]["4FCP"]["ring"]]
            )
            _equal(
                np.linalg.norm(rotation.apply(ring - v) + u - common) / 3,
                fit["ring_rmsd"],
            )
            row = {}
            for label in ("target", "control"):
                (key,) = target[label]
                center = rotation.inv().apply(p[key, "O", "."] - u) + v
                first, second = _crystal_nearby(center, *crystal[name[:4]])
                _equal(first, fit[label]["distance"])
                _equal(first, np.linalg.norm(center - x[fit[label]["water"], "O", "."]))
                if second <= 1.6:
                    raise ValueError("Competing water after crystal expansion")
                row[label] = [round(float(d), 5) for d in (first, second)]
                if label == "target":
                    _equal(
                        np.linalg.norm(x["301", graph["tip"], "."] - center),
                        fit["offset"],
                    )
            checks[pair + "/" + scope] = row
    result = dict(
        all_crystal_distances=checks,
        n_map_samples=probes,
        versions={n: version(n) for n in ("scipy", "biopython", "gemmi")},
    )
    (out / "verified.json").write_text(
        json.dumps(result, allow_nan=False, sort_keys=True) + "\n"
    )
    print(len(checks), "fits verified,", probes, "map positions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    _audit(args.inputs, args.output)
