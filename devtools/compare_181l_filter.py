"""Compare the first returned and first matched benzene pose in each 181L job."""

import argparse
import csv
import json
from collections import Counter
from itertools import groupby
from math import isfinite
from pathlib import Path

from devtools.annotate_181l_poses import _summary
from devtools.check_181l_pose_geometry import _replay
from devtools.export_181l_annotations import _project
from devtools.receive_181l_site_pilot import _require, _sha256

_ORIGINAL = "c1f3df08c259044bbd49659162bc2d810690b68f17ab6f237aa94c51bbcc5468"


def _compare_job(rows):
    """Choose in native order before reading the independent recovery label."""
    first = rows[0]
    selected = None
    missing = False
    for rank, row in enumerate(rows, 1):
        _require(
            row["job_id"] == first["job_id"]
            and row["ligand"] == "benzene"
            and row["native_rank"] == rank,
            "Expected one ordered benzene job",
        )
        status = row["status"]
        _require(status in {"matched", "not_matched", "unassessed"}, "Unknown status")
        if status == "unassessed":
            _require(bool(row["reason"]), "Missing reason for unassessed pose")
            missing = True
        elif status == "matched" and selected is None:
            selected = row
    if missing:
        return "unresolved", None
    before = first["recovered"]
    after = selected is not None and selected["recovered"]
    outcome = {
        (True, True): "retained",
        (True, False): "lost",
        (False, True): "gained",
        (False, False): "neither",
    }[before, after]
    return outcome, selected["native_rank"] if selected is not None else None


def _benzene_rows(original, cases):
    _summary(cases)
    rows = []
    for old, new in zip(original, cases, strict=True):
        if old["job"]["ligand"] != "benzene":
            _require(new == old, "Non-benzene record changed")
            continue
        # Only the source entry and an absent annotation may change.
        expected = old.copy()
        if new["entry"] == old["job"]["id"]:
            expected["entry"] = new["entry"]
            if old["annotation"] is None:
                expected.update(annotation=new["annotation"], reason=None)
        _require(new == expected, "Native pose, recovery or prior decision changed")
        row = _project(new)
        rmsd = row["benzene_symmetry_rmsd_angstrom"]
        recovered = new["benzene_recovery"]["recovered"]
        _require(
            isfinite(rmsd) and rmsd >= 0 and recovered is (rmsd <= 2.5),
            "Inconsistent symmetry-aware recovery",
        )
        rows.append(dict(row, recovered=recovered))
    return rows


def _compare(rows):
    outcomes, selected, poses = Counter(), Counter(), Counter()
    for _, group in groupby(rows, key=lambda r: r["job_id"]):
        job = list(group)
        outcome, rank = _compare_job(job)
        outcomes[outcome] += 1
        if outcome != "unresolved":
            selected[str(rank) if rank is not None else "abstained"] += 1
        for row in job:
            row.update(first_match_rank=rank, job_outcome=outcome)
            label = "recovered" if row["recovered"] else "missed"
            poses[f"{row['status']}_{label}"] += 1
    return dict(
        jobs=outcomes.total(),
        native_first_recovered=sum(
            r["recovered"] for r in rows if r["native_rank"] == 1
        ),
        complete_jobs=selected.total(),
        filtered_recovered=(
            outcomes["retained"] + outcomes["gained"] if selected else None
        ),
        paired_outcomes={
            name: outcomes[name]
            for name in ("retained", "lost", "gained", "neither", "unresolved")
        },
        first_match=dict(selected),
        poses=dict(poses),
    )


def _read(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def _run(original, nm, angstrom, output):
    _require(_sha256(original) == _ORIGINAL, "Expected the original 70-pose ledger")
    _replay(nm, angstrom)
    rows = _benzene_rows(_read(original), _read(nm / "ledger.jsonl"))
    report = _compare(rows)
    _require(len(rows) == 29 and report["jobs"] == 14, "Incomplete comparison")
    with output.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="Original annotation ledger.jsonl")
    parser.add_argument("nm", type=Path, help="Nanometer run directory")
    parser.add_argument("angstrom", type=Path, help="Angstrom run directory")
    parser.add_argument("output", type=Path, help="New benzene CSV")
    args = parser.parse_args()
    _run(args.original, args.nm, args.angstrom, args.output)
