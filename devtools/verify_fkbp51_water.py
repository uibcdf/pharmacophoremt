"""Check PHMT #209 against the original atom rows and raw CCP4 map grids."""

import argparse
import json
import struct
from importlib.metadata import version
from pathlib import Path

import numpy as np
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from scipy.ndimage import map_coordinates
from scipy.spatial.transform import Rotation


def _equal(a, b, tol=1e-6):
    np.testing.assert_allclose(a, b, rtol=0, atol=tol)


def _grid(path):
    with path.open("rb") as f:
        h = struct.unpack("<10i6f3i3f2i", f.read(96))
        shape = h[:3]
        if h[3:10] != (2, 0, 0, 0, *shape) or h[16:19] != (1, 2, 3):
            raise ValueError("Unexpected map format")
        f.seek(1024)
        operators = [f.read(80).strip() for i in range(h[23] // 80)]
        rho = np.fromfile(f, dtype="<f4").reshape(shape, order="F").astype(float)
    if h[22] not in (1, 19) or operators != [b"x,y,z"] + (
        [b"-x+1/2,-y,z+1/2", b"x+1/2,-y+1/2,-z", b"-x,y+1/2,-z+1/2"]
        if h[22] == 19
        else []
    ):
        raise ValueError("Unknown symmetry")
    a, b, c = h[10:13]
    ca, cb, cg = np.cos(np.deg2rad(h[13:16]))
    gram = [
        [a * a, a * b * cg, a * c * cb],
        [a * b * cg, b * b, b * c * ca],
        [a * c * cb, b * c * ca, c * c],
    ]
    return np.linalg.cholesky(gram), (rho - rho.mean()) / rho.std(), len(operators)


def _source(root, code):
    cell, rho, nops = _grid(root / (code + ".ccp4"))
    inv = np.linalg.inv(cell)
    if np.linalg.norm(inv, axis=0).max() * 14 >= 0.5:
        raise ValueError("Extend translation search")
    cif = MMCIF2Dict(str(root / (code + ".cif")))
    tags = "auth_asym_id auth_seq_id auth_atom_id auth_comp_id label_alt_id occupancy type_symbol Cartn_x Cartn_y Cartn_z"
    waters, lig, ca = {}, {}, {}
    for ch, i, a, res, alt, occ, e, *p in zip(
        *(cif["_atom_site." + t] for t in tags.split()), strict=True
    ):
        if not float(occ) or e == "H":
            continue
        pos = np.array(p, float)
        loc = alt.strip(".")
        if res == "HOH":
            waters[ch + i + loc] = pos
        elif int(i) > 140:
            lig.setdefault(code + ch + loc, {})[a] = pos
        elif a == "CA":
            ca.setdefault(ch, {}).setdefault(i, {})[loc] = pos
    fr = np.array(list(waters.values())) @ inv
    images = np.vstack(
        [
            fr,
            fr * [-1, -1, 1] + [0.5, 0, 0.5],
            fr * [1, -1, -1] + [0.5, 0.5, 0],
            fr * [-1, 1, -1] + [0, 0.5, 0.5],
        ][:nops]
    )

    def distances(pt):
        delta = images - pt @ inv
        return np.sort(np.linalg.norm((delta - np.rint(delta)) @ cell, axis=1))[:2]

    def samples(xyz):
        return map_coordinates(
            rho, ((xyz @ inv) * rho.shape).T, order=1, mode="grid-wrap"
        )

    return dict(waters=waters, ca=ca, lig=lig, distances=distances, samples=samples)


def _pocket(key, row, graph, s):
    ligand = s["lig"][key]
    for k, p in ligand.items():
        _equal(p, row["ligand"][k])
    for atom, names in graph["neighbors"].items():
        a, b, c = [ligand[i] - ligand[atom] for i in names]
        _equal(np.sign(np.dot(a, np.cross(b, c))), row["signs"][atom])
    checks = [(ligand[k], p) for k, p in row["atoms"].items()]
    checks.extend((s["waters"][w["source"]], w) for w in row["waters"].values())
    _equal(
        s["samples"](np.array([p for p, w in checks])),
        [w["map_sigma"] for p, w in checks],
        0.0006,
    )
    _equal(s["distances"](ligand[graph["tip"]]), [d for d, k in row["near_tip"]], 1e-5)
    return len(checks)


def _fit(pair, scope, graphs, raw, result):
    first, last = pair.split("/")
    a, b = raw[first[:4]], raw[last[:4]]
    x, y = a["ca"][first[4]], b["ca"][last[4]]
    region, one, two = scope.split("_")
    positions = (
        sorted(x.keys() & y.keys(), key=int)
        if region == "all"
        else list(
            map(str, [57, 67, 68, 77, 85, 86, 87, 90, 113, 118, 121, 122, 128, 130])
        )
    )

    def axis(c, label):
        return np.array(
            [c[i][min(c[i]) if label == "A" else max(c[i])] for i in positions]
        )

    p, m = axis(x, one), axis(y, two)
    pc, mc = p.mean(axis=0), m.mean(axis=0)
    rot, rssd = Rotation.align_vectors(m - mc, p - pc)
    _equal(len(p), result["n_ca"])
    _equal(rssd / np.sqrt(len(p)), result["ca_rmsd"])

    def mobile(point):
        return rot.apply(point - pc) + mc

    g, h = graphs[first[:4]], graphs[last[:4]]
    lig, other = a["lig"][first], b["lig"][last]
    old = np.array([lig[k] for k in g["names"][:10]])
    new = np.array([other[k] for k in h["names"][:10]])
    _equal(
        np.sqrt(np.mean(np.sum((mobile(old) - new) ** 2, axis=1))), result["core_rmsd"]
    )
    ids = ("A440", "A317") if first == "7APTA" else ("A372", "A313")
    for label, key in zip(("target", "control"), ids, strict=True):
        origin = a["waters"][key]
        center = mobile(origin)
        nearest = b["distances"](center)
        if nearest[-1] > 10:
            raise ValueError("Check second shell")
        record = result[label]
        _equal(nearest, [d for d, k in record["nearest"]], 1e-5)
        for radius, hits in record["inside"].items():
            if len(hits) != np.count_nonzero(nearest <= float(radius)) or nearest[
                1
            ] <= float(radius):
                raise ValueError("Check water competition")
        if label == "control":
            continue
        for tag, coords, graph, point in [
            ("parent", lig, g, origin),
            ("inherited", other, h, center),
        ]:
            nearest_c = min(
                np.linalg.norm(pt - point)
                for k, pt in coords.items()
                if k != graph["methyl"] and graph["elements"][k] == "C"
            )
            _equal(nearest_c, result[tag][0])
        if h["methyl"]:
            tip = other[h["methyl"]]
            d = np.linalg.norm(tip - center)
            _equal(d, result["methyl"])
            _equal(rot.inv().apply(tip - mc) + pc, result["methyl_xyz"])
            for r, test in result["tests"].items():
                if (d <= float(r)) != test["center_hit"]:
                    raise ValueError("Methyl center classification")


def _audit(root, out):
    data = json.loads((out / "series.json").read_text())
    raw = {code: _source(root, code) for code in data["entries"]}
    graphs = data["graphs"]
    nmap = 0
    for key, row in data["copies"].items():
        src = raw[key[:4]]
        _equal(len(src["waters"]), data["entries"][key[:4]]["n_water_positions"])
        nmap += _pocket(key, row, graphs[key[:4]], src)
    count = 0
    for pair, fits in data["fits"].items():
        for scope, fit in fits.items():
            _fit(pair, scope, graphs, raw, fit)
            count += 1
    if count != 48 or len(data["copies"]) != 6:
        raise ValueError("Incomplete comparison")
    checks = dict(
        versions={p: version(p) for p in ("biopython", "numpy", "scipy")},
        fits=count,
        map_samples=nmap,
        water_positions=sum(len(s["waters"]) for s in raw.values()),
        sites_per_fit=2,
    )
    (out / "verified.json").write_text(
        json.dumps(checks, sort_keys=True, allow_nan=False) + "\n"
    )
    print(checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    _audit(args.inputs, args.output)
