"""Replay the geometry of #208 with a separate mmCIF reader, grid and fit."""

import argparse
import json
import struct
from importlib.metadata import version
from pathlib import Path

import numpy as np
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from scipy.ndimage import map_coordinates
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation


def _equal(a, b, tol=1e-6):
    np.testing.assert_allclose(a, b, rtol=0, atol=tol)


def _cell_map(path):
    # These complete P 1 21 1 grids have the same XYZ order, different beta.
    with path.open("rb") as f:
        h = struct.unpack("<10i6f3i3f2i", f.read(96))
        shape = h[:3]
        if (
            h[3:10] != (2, 0, 0, 0, *shape)
            or h[13] != 90
            or h[15:19] != (90, 1, 2, 3)
            or h[22:] != (4, 160)
        ):
            raise ValueError("Unexpected CCP4 header")
        f.seek(1024)
        if [f.read(80).strip() for _ in range(2)] != [b"x,y,z", b"-x,y+1/2,-z"]:
            raise ValueError("Check symmetry")
        rho = np.fromfile(f, dtype="<f4").reshape(shape, order="F").astype(float)
    a, b, c = h[10:13]
    beta = np.deg2rad(h[14])
    cell = np.array([[a, 0, 0], [0, b, 0], [c * np.cos(beta), 0, c * np.sin(beta)]])
    return cell, (rho - rho.mean()) / rho.std()


def _source(root, code, entry):
    cell, rho = _cell_map(root / (code + ".ccp4"))
    inv = np.linalg.inv(cell)
    cif = MMCIF2Dict(str(root / (code + ".cif")))
    tags = "auth_asym_id auth_seq_id auth_atom_id auth_comp_id occupancy Cartn_x Cartn_y Cartn_z"
    observed, waters, protein = {}, {}, {}
    for chain, i, name, res, occ, *pos in zip(
        *(cif["_atom_site." + k] for k in tags.split()), strict=True
    ):
        if not float(occ):
            continue
        point = np.array(pos, float)
        observed[chain, i + "." + name] = point
        if res == "HOH":
            waters[chain + i] = point
        elif chain in "ABCD" and int(i) <= 237 and name == "CA":
            protein.setdefault(chain, {})[i] = point
    if set(waters) != set(entry["waters"]):
        raise ValueError("Water axis mismatch")
    points = np.array(list(waters.values()))
    # For any hit within 10 Å, every fractional difference is below 1/2.
    # Rounding locates all relevant translations even in these oblique cells.
    if np.max(np.linalg.norm(inv, axis=0)) * 10 >= 0.5:
        raise ValueError("Expand translation search")
    fr = points @ inv
    mates = np.vstack((fr, fr * [-1, 1, -1] + [0, 0.5, 0]))

    def images(center):
        delta = mates - center @ inv
        return (delta - np.rint(delta)) @ cell + center

    def check_map(records):
        loc = np.array([v for v, _ in records])
        _equal(loc, [q["xyz"] for _, q in records])
        vals = map_coordinates(
            rho, ((loc @ inv) * rho.shape).T, order=1, mode="grid-wrap"
        )
        _equal(vals, [q["map_sigma"] for _, q in records], 0.0006)

    check_map([(p, entry["waters"][k]) for k, p in waters.items()])
    return observed, waters, protein, images, check_map


def _contacts(copy, chain, source, tip):
    xyz, waters, protein, images, check_map = source
    sugar = copy["chain"]
    for k, point in copy["ligand"].items():
        if k not in copy["zero_occupancy"]:
            _equal(xyz[sugar, k], point)
    if set(copy["ca"]) != set(protein[chain]):
        raise ValueError("Check occupied Cα")
    checks = [(xyz[chain, k], v) for k, v in copy["protein"].items()]
    checks.extend(
        (xyz[chain, str(v["id"]) + "." + v["atom"]], v) for v in copy["metals"].values()
    )
    end = xyz[sugar, tip]
    check_map([*checks, (end, copy["tip"])])
    keys = ["14.ND2", "16.OD1", "16.OD2", "228.NH1", "228.NH2"]
    aa = np.array([xyz[chain, k] for k in keys])
    built = copy["contacts"]
    _equal(cdist([end], aa)[0], [built["direct"][k] for k in keys])
    _equal(
        cdist(aa[3:], aa[1:3]),
        [[built["salt"][n + "-" + o] for o in keys[1:3]] for n in keys[3:]],
    )
    all_water = images(end)
    distances = cdist(all_water, [end, *aa])
    furthest = np.maximum.reduce(
        [
            distances[:, 0],
            distances[:, 1],
            distances[:, 2:4].min(axis=1),
            distances[:, 4:].min(axis=1),
        ]
    )
    for cutoff in (3.2, 3.5, 3.8):
        actual = all_water[furthest <= cutoff]
        expected = built["bridges"][str(cutoff)]
        if len(actual) != len(expected):
            raise ValueError("Check symmetry and network")
        for pos, w in zip(actual, expected, strict=True):
            _equal(pos, waters[w], 1e-5)
    for k, row in built["near"].items():
        _equal(cdist([waters[k]], [end, *aa])[0], [row[a] for a in ["ligand", *keys]])


def _fit(pair, scope, ref, row, sources, fit):
    first, last = pair.split("/")
    p, m = first[-1], last[-1]
    _, water, ca, _, _ = sources["1CVN"]
    xyz, _, mobile_ca, images, _ = sources[last[:4]]
    common = set(ca[p]) & set(mobile_ca[m])
    indices = sorted(
        common
        if scope == "all"
        else {
            str(i)
            for i in [12, 13, 14, 15, 16, 97, 98, 99, 100, 207, 208, 226, 227, 228]
        }
    )
    _equal(len(indices), fit["n_ca"])
    a = np.array([ca[p][k] for k in indices])
    b = np.array([mobile_ca[m][k] for k in indices])
    x, y = a.mean(axis=0), b.mean(axis=0)
    rot, rssd = Rotation.align_vectors(a - x, b - y)
    _equal(rssd / np.sqrt(len(a)), fit["ca_rmsd"])

    def transform(points):
        return rot.apply(points - y) + x

    ring = [f"{i}.{k}" for i in (1, 2, 3) for k in ("C1", "C2", "C3", "C4", "C5", "O5")]
    old = np.array([sources["1CVN"][0][ref["chain"], k] for k in ring])
    new = np.array([xyz[row["chain"], k] for k in ring])
    _equal(
        np.sqrt(np.mean(np.sum((transform(new) - old) ** 2, axis=1))), fit["ring_rmsd"]
    )
    (w,) = ref["contacts"]["bridges"]["3.5"]
    center = water[w]
    local = rot.inv().apply(center - x) + y
    nearest = np.sort(np.linalg.norm(images(local) - local, axis=1))[:2]
    if nearest[1] >= 10:
        raise ValueError("Extend symmetry search")
    _equal(nearest, [d for d, k in fit["nearest"]], 1e-5)
    for d, k in fit["nearest"]:
        _equal(d, np.linalg.norm(sources[last[:4]][1][k] - local))
    for k, d in fit["bridge_offsets"].items():
        _equal(d, np.linalg.norm(sources[last[:4]][1][k] - local))
    tip = transform(xyz[row["chain"], "1.O2" if last.startswith("1CVN") else "1.O8"])
    _equal(tip, fit["tip_xyz"])
    offset = np.linalg.norm(tip - center)
    _equal(offset, fit["offset"])
    for r, test in fit["tests"].items():
        if test["match"] != (offset <= float(r)) or len(
            test["inside"]
        ) != np.count_nonzero(nearest <= float(r)):
            raise ValueError("Site assignment")
    for k, shift in fit["arg_move"].items():
        orig = "228.NH2" if k == "near_N" else k
        alt = "228.NH1" if k == "near_N" and last.startswith("3D4K") else orig
        _equal(
            np.linalg.norm(sources["1CVN"][0][p, orig] - transform(xyz[m, alt])), shift
        )
    return float(nearest[1])


def _audit(root, out):
    data = json.loads((out / "series.json").read_text())
    sources = {k: _source(root, k, v) for k, v in data["entries"].items()}
    copies = data["copies"]
    for k, c in copies.items():
        _contacts(c, k[-1], sources[k[:4]], "1.O2" if k.startswith("1CVN") else "1.O8")
    distances = []
    for pair, fits in data["fits"].items():
        ref, row = (copies[k] for k in pair.split("/"))
        for scope, fit in fits.items():
            distances.append(_fit(pair, scope, ref, row, sources, fit))
    if len(distances) != 56 or len(copies) != 8:
        raise ValueError("Incomplete Con A comparison")
    result = dict(
        versions={k: version(k) for k in ("biopython", "numpy", "scipy")},
        copies=len(copies),
        fits=len(distances),
        waters=sum(len(v[1]) for v in sources.values()),
        checked_map_values=sum(len(v[1]) for v in sources.values())
        + sum(1 + len(c["metals"]) + len(c["protein"]) for c in copies.values()),
        second_nearest_min_angstrom=round(min(distances), 6),
        symmetry=["x,y,z", "-x,y+1/2,-z"],
    )
    (out / "verified.json").write_text(
        json.dumps(result, sort_keys=True, allow_nan=False) + "\n"
    )
    print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    _audit(args.inputs, args.output)
