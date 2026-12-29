"""Independent source checks for the galectin-3 #203 sample only.

Use MDAnalysis to read AMBER/DCD coordinates in angstrom and RDKit to
compare each observed stereochemical assignment against the original SDF.
This numerical control has no dependency on the primary driver.
"""

import argparse
import csv
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import MDAnalysis as mda
import numpy as np
from MDAnalysis.lib.distances import calc_angles, calc_bonds, distance_array
from rdkit import Chem


def _check(test, message):
    if not test:
        raise ValueError(message)


def _stereo(ref, x):
    copy = Chem.Mol(ref)
    for j, r in enumerate(x[2230:2275]):
        copy.GetConformer().SetAtomPosition(j, r.tolist())
    Chem.AssignStereochemistryFrom3D(copy, replaceExistingTags=True)
    return Chem.FindMolChiralCenters(
        copy, includeUnassigned=True, useLegacyImplementation=False
    )


def _measure(x, legs, box=None):
    d, h, a = np.array(legs).T
    return np.column_stack(
        [
            calc_bonds(x[h], x[a], box=box),
            np.rad2deg(calc_angles(x[d], x[h], x[a], box=box)),
        ]
    )


def _compare_one_water(x, elements, dh, actual, box=None):
    # Inspect all waters for a first leg. For the second leg only these same
    # oxygen indices can complete a bridge. No provider atom map or site filter.
    water = np.arange(2275, len(x), 3)
    ligand = np.arange(2230, 2275)
    protein = np.arange(2230)

    def contacts(solute, oxygen):
        outgoing = dh[np.isin(dh[:, 0], solute)]
        incoming = dh[np.isin(dh[:, 0], oxygen)]
        solute_no = solute[np.isin(elements[solute], ["N", "O"])]
        hits = {}
        for donors, acceptors in ((outgoing, oxygen), (incoming, solute_no)):
            i, j = np.nonzero(
                distance_array(x[donors[:, 1]], x[acceptors], box=box) < 2.5
            )
            if not len(i):
                continue
            candidates = np.column_stack((donors[i], acceptors[j]))
            passing = _measure(x, candidates, box=box)[:, 1] > 120
            for d, h, a in candidates[passing]:
                hits.setdefault(max(d, a), []).append((int(d), int(h), int(a)))
        return hits

    first = contacts(ligand, water)
    second = contacts(protein, np.array(list(first), dtype=int))
    reference = sorted(
        (one, two) for o in first for one in first[o] for two in second.get(o, [])
    )
    listed = sorted(tuple(map(tuple, p)) for p in actual if len(p) == 2)
    _check(listed == reference, "Single-water oracle mismatch")
    return len(reference)


def _verify(root, output):
    record = json.loads((output / "observations.json").read_text())
    run = json.loads((output / "run.json").read_text())
    for name, digest in run["input_sha256"].items():
        _check(
            hashlib.sha256((root / name).read_bytes()).hexdigest() == digest,
            "Different input",
        )
    u = mda.Universe(
        str(root / "solvated_system.prmtop"),
        str(root / "rest_thiolactose_combined_10frames.dcd"),
    )
    ref = Chem.SDMolSupplier(str(root / "thiolactose.sdf"), removeHs=False)[0]
    stereo = Chem.FindMolChiralCenters(
        ref, includeUnassigned=True, useLegacyImplementation=False
    )
    _check(
        len(stereo) == 10 and all(tag != "?" for _, tag in stereo),
        "Incomplete SDF reference",
    )
    elements = u.atoms.elements
    pairs = u.bonds.indices
    both = np.concatenate((pairs, pairs[:, ::-1]))
    dh = both[np.isin(elements[both[:, 0]], ["O", "N"]) & (elements[both[:, 1]] == "H")]
    allowed = set(map(tuple, dh))
    rows = record["structures"]
    _check(len(u.trajectory) == len(rows) == 10, "Partial sample")
    site = record["site"]
    center = np.array(site["center_nm"]) * 10
    measured = []
    path_counts = []
    site_checks = []
    for i, (ts, row) in enumerate(zip(u.trajectory, rows, strict=True)):
        x = ts.positions
        _check(
            row["structure_index"] == i and ts.frame == i, "Structure correspondence"
        )
        _check(_stereo(ref, x) == stereo, "Check ligand stereochemistry")
        path_counts.append(_compare_one_water(x, elements, dh, row["paths"]))
        for path in row["paths"] + row["ligand_only"]:
            for (d, h, a), (distance, angle) in zip(
                path, _measure(x, path), strict=True
            ):
                _check(
                    (d, h) in allowed and elements[a] in ("O", "N"),
                    "Inconsistent atom role",
                )
                _check(distance < 2.5 and angle > 120, "Failed leg geometry")
                measured.append([i, d, h, a, float(distance), float(angle)])

        # Compare all three radii against the independently read DCD.
        oxygen = np.arange(2275, len(x), 3)
        dists = np.linalg.norm(x[oxygen] - center, axis=1)
        for radius in (1.0, 1.2, 1.4):
            found = [o for o, d in row["oxygen_nm"] if d * 10 < radius]
            _check(found == oxygen[dists < radius].tolist(), "Different site occupancy")
        for o, d in row["oxygen_nm"]:
            _check(
                abs(float(np.linalg.norm(x[o] - center)) - d * 10) < 1e-4,
                "Site distance differs",
            )
            # Test both water hydrogens to the exact Glu165 oxygen, including failures.
            legs = [(2248, 2274, o), (o, o + 1, 841), (o, o + 2, 841)]
            site_checks.append([i, o, _measure(x, legs).tolist()])
    return {
        "reader": {p: version(p) for p in ("MDAnalysis", "rdkit", "numpy")},
        "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "one_water_counts": path_counts,
        "ligand_stereo": stereo,
        "leg_columns": [
            "structure_index",
            "donor",
            "hydrogen",
            "acceptor",
            "HA_angstrom",
            "DHA_degrees",
        ],
        "legs": measured,
        "site_checks": site_checks,
    }


def _site_table(data, stream):
    """Export both water hydrogens at the trial site and its shared Arg contact."""
    rows = csv.writer(stream, lineterminator="\n")
    rows.writerow(
        (
            "structure_index",
            "oxygen",
            "donor",
            "hydrogen",
            "acceptor",
            "HA_angstrom",
            "DHA_degrees",
        )
    )
    for i, o, geometry in data["site_checks"]:
        for leg, (d, a) in zip(
            [(2248, 2274, o), (o, o + 1, 841), (o, o + 2, 841)], geometry, strict=True
        ):
            rows.writerow([i, o, *leg, f"{d:.5f}", f"{a:.4f}"])
    for i, d, h, a, r, theta in sorted(set(map(tuple, data["legs"]))):
        if i == 2 and d == 1191 and a == 10951:
            rows.writerow([i, a, d, h, a, f"{r:.5f}", f"{theta:.4f}"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--site-table", type=Path, required=True)
    args = parser.parse_args()
    report = _verify(args.inputs, args.run)
    with args.report.open("x") as file:
        json.dump(report, file, indent=2)
        file.write("\n")
    with args.site_table.open("x", newline="") as stream:
        _site_table(report, stream)
    print("Independent one-water counts", report["one_water_counts"])
    print("Checked legs including ligand-only paths", len(report["legs"]))


if __name__ == "__main__":
    main()
