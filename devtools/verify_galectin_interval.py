"""Re-read all 41 saved Gal3 frames with MDAnalysis and audit the highlighted change."""

import argparse
import csv
import hashlib
import json
import struct
from importlib.metadata import version
from pathlib import Path

import MDAnalysis as mda
import numpy as np
from MDAnalysis.lib.distances import calc_bonds
from rdkit import Chem

from devtools.verify_galectin_paths import _check, _compare_one_water, _measure, _stereo


def _verify(root, sample, output):
    record = json.loads((output / "observations.json").read_text())
    run = json.loads((output / "run.json").read_text())
    for directory, names in [
        (root, run["input_sha256"]),
        (sample, run["sample_sha256"]),
    ]:
        for name, digest in names.items():
            _check(
                hashlib.sha256((directory / name).read_bytes()).hexdigest() == digest,
                "Different input",
            )
    dcd = sample / "sample.dcd"
    with dcd.open("rb") as stream:
        header = stream.read(24)
    _check(
        struct.unpack("<4i", header[8:]) == (41, 1000, 50, 3000),
        "Different DCD sampling",
    )
    u = mda.Universe(str(root / "solvated_system.prmtop"), str(dcd))
    with np.load(sample / "trace.npz") as raw:
        xyz, box, time = raw["nm"], raw["box_nm"], raw["time_ps"]
    ref = Chem.SDMolSupplier(str(root / "thiolactose.sdf"), removeHs=False)[0]
    stereo = Chem.FindMolChiralCenters(
        ref, includeUnassigned=True, useLegacyImplementation=False
    )
    _check(
        len(stereo) == 10 and all(tag != "?" for _, tag in stereo),
        "Incomplete stereochemistry",
    )
    elements = u.atoms.elements
    bonds = u.bonds.indices
    both = np.concatenate((bonds, bonds[:, ::-1]))
    dh = both[np.isin(elements[both[:, 0]], ["O", "N"]) & (elements[both[:, 1]] == "H")]
    allowed = set(map(tuple, dh))
    rows = record["frames"]
    _check(len(u.trajectory) == len(rows) == 41, "Incomplete time axis")
    event = record["first"]
    counts, measured, tracked = [], [], []
    errors = []
    for i, (ts, row) in enumerate(zip(u.trajectory, rows, strict=True)):
        _check(
            i == ts.frame == row["structure_index"] and row["step"] == 1000 + 50 * i,
            "Frame mapping",
        )
        offsets = [
            np.max(abs(ts.positions.astype(float) / 10 - xyz[i])),
            np.max(abs(ts.triclinic_dimensions.astype(float) / 10 - box[i])),
            max(abs(t - row["time_ps"]) for t in (ts.time, time[i], 1 + i / 20)),
        ]
        _check(
            np.isfinite(offsets).all() and max(offsets) < 1e-6,
            "Check positions, box or time",
        )
        errors.append(offsets)
        x = ts.positions
        _check(_stereo(ref, x) == stereo, "SDF stereochemistry changed")
        counts.append(
            _compare_one_water(x, elements, dh, row["paths"], box=ts.dimensions)
        )
        for path in row["paths"] + row["ligand_only"]:
            for (d, h, a), (length, angle) in zip(
                path, _measure(x, path, ts.dimensions), strict=True
            ):
                _check(
                    (d, h) in allowed and elements[a] in ("O", "N"),
                    "Invalid chemical role",
                )
                _check(length < 2.5 and angle > 120, "Failed leg geometry")
                measured.append([i, d, h, a, float(length), float(angle)])
        if event:
            geometry = _measure(x, event["path"], ts.dimensions)
            _check(np.isfinite(geometry).all(), "Unassessed probe")
            active = bool(np.all((geometry[:, 0] < 2.5) & (geometry[:, 1] > 120)))
            _check(
                active == (event["path"] in row["paths"]),
                "Incorrect highlighted contact",
            )
            donors, _, acceptors = np.array(event["path"]).T
            heavy = calc_bonds(x[donors], x[acceptors], box=ts.dimensions)
            tracked.append(
                [
                    i,
                    row["time_ps"],
                    *geometry.ravel().tolist(),
                    *heavy.tolist(),
                    int(active),
                ]
            )
    if event:
        i = event["index"]
        _check(
            21 <= i < 40 and tracked[i][-1] == 1 and tracked[i + 1][-1] == 0,
            "No held-out change",
        )
    return {
        "reader": {p: version(p) for p in ("MDAnalysis", "rdkit", "numpy")},
        "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "max_errors_xyz_nm_box_nm_time_ps": np.max(errors, axis=0).tolist(),
        "one_water_counts": counts,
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
        "target": tracked,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("inputs", "sample", "run"):
        parser.add_argument(f"--{key}", type=Path, required=True)
    args = parser.parse_args()
    report = _verify(args.inputs, args.sample, args.run)
    with (args.run / "check.json").open("x") as stream:
        json.dump(report, stream, allow_nan=False)
        stream.write("\n")
    with (args.run / "target.csv").open("x", newline="") as stream:
        table = csv.writer(stream, lineterminator="\n")
        table.writerow(
            [
                "structure_index",
                "time_ps",
                "ligand_HA_A",
                "ligand_DHA_deg",
                "protein_HA_A",
                "protein_DHA_deg",
                "ligand_DA_A",
                "protein_DA_A",
                "both",
            ]
        )
        table.writerows(report["target"])
    print(
        "One-water occurrences",
        sum(report["one_water_counts"]),
        "legs",
        len(report["legs"]),
    )
    print(
        "Largest coordinate, box and time errors",
        report["max_errors_xyz_nm_box_nm_time_ps"],
    )


if __name__ == "__main__":
    main()
