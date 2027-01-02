"""Reopen the FKBP comparison and recompute its coordinate-level decisions."""

import argparse
import json
from pathlib import Path

import numpy as np

from devtools.fkbp_coupled_motion import _regions
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_rotamer_comparison import _system
from devtools.fkbp_target_guidance import _load_cases
from devtools.verify_fkbp_local_calibration import _read_row
from devtools.verify_fkbp_rotamer_comparison import (
    _angle_check,
    _check,
    _contacts,
    _dihedrals,
)


def _read(path):
    return json.loads(path.read_text())


def _compact(row):
    return {
        key: row[key]
        for key in (
            "status",
            "tip_nm",
            "clearance_nm",
            "target_error_nm",
            "structural",
            "hits",
            "label",
            "destination_class",
        )
        if key in row
    }


def _order(rows, goal):
    def score(item):
        index, (_, row) = item
        if row["status"] != "measured":
            return 4, 0.0, index
        tier = 2 * (not row["structural"]) + (row["clearance_nm"] <= 0)
        error = sum((a - b) ** 2 for a, b in zip(row["tip_nm"], goal, strict=True))
        return tier, error**0.5, index

    names = [name for _, (name, _) in sorted(enumerate(rows.items()), key=score)[:3]]
    return names + [None] * (3 - len(names))


def _support(rows):
    measured = [row for row in rows.values() if row["status"] == "measured"]
    clear = [row for row in measured if row["structural"] and row["clearance_nm"] > 0]
    return dict(
        evaluated=len(rows),
        measured=len(measured),
        admissible=sum(row["structural"] for row in measured),
        clear=len(clear),
        distinct_tips=len({tuple(np.round(row["tip_nm"], 6)) for row in measured}),
        distinct_clear_tips=len({tuple(np.round(row["tip_nm"], 6)) for row in clear}),
        hits=[sum(row["hits"][i] for row in clear) for i in range(3)],
    )


def _lesson(record):
    library, guided = (record["populations"][key] for key in ("library", "guided"))
    rows = {**library, **guided}
    selected = {
        arm: [dict(candidate=k, **rows[k]) if k else None for k in rank]
        for arm, rank in record["ranks"].items()
    }

    def compact_endpoint(row):
        if row is None:
            return None
        keys = (
            "start",
            "status",
            "clearance_nm",
            "target_error_nm",
            "structural",
            "hits",
            "gate_pass",
            "converged",
            "iterations",
            "force_rms",
            "anchor_shift_nm",
            "seam",
            "error",
        )
        return {key: row[key] for key in keys if key in row}

    return dict(
        times_ps=record["times_ps"],
        target_nm=record["target_nm"],
        displaced_nm=record["displaced_nm"],
        baseline=record["baseline"],
        controls={k: compact_endpoint(row) for k, row in record["controls"].items()},
        eligible=record["eligible"],
        support=dict(library=_support(library), guided=_support(guided)),
        selected=selected,
        refined={k: compact_endpoint(row) for k, row in record["refined"].items()},
    )


def _verify(transfer, original, frozen, selection, inputs, run, out):
    cases = _load_cases(transfer, original, frozen, selection, inputs)
    controls = _read(run / "controls" / "observations.json")
    proposals = _read(run / "proposals" / "comparison.json")
    summary = {}
    n_endpoints = 0
    for name, case in cases.items():
        source = case.points["blocked"]
        ref = case.measure.ref
        centers = case.measure.centers
        mapping = case.mapping
        cfg = dict(masks=case.masks, target=case.target)
        path = run / "proposals" / name
        record = proposals[name]
        assert record == _read(path / "comparison.json")
        target = case.target["tip_nm"][1]
        displaced = [target[0] + 0.30, *target[1:]]
        assert record["target_nm"] == target and record["displaced_nm"] == displaced
        contacts = _contacts(source, mapping["heavy"])
        _check(
            source,
            ref,
            centers,
            mapping,
            case.target,
            record["baseline"],
            source,
            contacts,
        )
        paired = {}
        for state in ("blocked", "open"):
            paired[state], error = _read_row(
                run / "controls" / name / f"ABD-{state}.npy",
                case.points[state],
                controls[name]["ABD"][state],
                ref,
                centers,
                mapping,
                cfg,
                "ABD",
                state,
                source,
            )
            n_endpoints += error is not None
        eligible = all(row["converged"] and row["gate_pass"] for row in paired.values())
        groups, fixed, _, _ = _regions(
            _system(case.template, source), mapping, case.target
        )
        quartets = [q for group in groups for q in group]
        fixed = np.intersect1d(*fixed)
        parent_angles = _dihedrals(source, quartets)
        compact = {}
        for population, entries in record["populations"].items():
            compact[population] = {}
            for key, candidate in entries.items():
                xyz = np.load(path / f"{key}.npy", allow_pickle=False)
                row = candidate["geometry"]
                _check(xyz, ref, centers, mapping, case.target, row, source, contacts)
                _angle_check(xyz, quartets, candidate["torsions_rad"])
                np.testing.assert_allclose(
                    xyz[fixed], source[fixed], atol=1e-10, rtol=0
                )
                if population == "guided":
                    offsets = np.asarray(candidate["provider"]["offsets_rad"])
                    assert np.all(abs(offsets) <= np.pi / 3 + 1e-12)
                    _angle_check(xyz, quartets, parent_angles + offsets)
                n_endpoints += 1
                compact[population][key] = _compact(row)
        search = record["search"]
        attempts = [
            row["provider"]["attempt"]
            for row in record["populations"]["library"].values()
        ]
        assert len(attempts) == len(set(attempts)) <= search["attempts"] <= 24
        assert all(1 <= i <= search["attempts"] for i in attempts)
        assert len(compact["guided"]) == 24
        library = compact["library"]
        steric = list(library)[:3]
        expected = dict(
            steric=steric + [None] * (3 - len(steric)),
            ranked=_order(library, target),
            guided=_order(compact["guided"], target),
            displaced=_order(library, displaced),
        )
        assert record["ranks"] == expected
        all_rows = {**library, **compact["guided"]}
        refined = {}
        seen = set()
        for arm, receipt in record["refinement"].items():
            key = expected[arm][0]
            if key is None or not eligible:
                assert receipt is None
                refined[arm] = None
                continue
            start = receipt["start"]
            xyz = np.load(path / f"{key}.npy", allow_pickle=False)
            np.testing.assert_array_equal(
                xyz, np.load(path / f"{start}.npy", allow_pickle=False)
            )
            endpoint_path = path / f"refined-{start}.npy"
            row, error = _read_row(
                endpoint_path,
                xyz,
                receipt["endpoint"],
                ref,
                centers,
                mapping,
                cfg,
                "ABD",
                "open",
                source,
            )
            if all_rows[key]["status"] == "measured" and row["status"] == "measured":
                np.testing.assert_allclose(
                    receipt["endpoint"]["geometry"]["tip_nm"],
                    all_rows[key]["tip_nm"],
                    atol=1e-10,
                    rtol=0,
                )
            n_endpoints += error is not None and start not in seen
            seen.add(start)
            refined[arm] = dict(start=start, **row)
        summary[name] = dict(
            times_ps=case.target["times_ps"],
            controls=paired,
            eligible=eligible,
            target_nm=target,
            displaced_nm=displaced,
            baseline=_compact(record["baseline"]),
            search=search,
            populations=compact,
            ranks=expected,
            refined=refined,
        )
    out.mkdir()
    _write(
        out,
        "verified.json",
        dict(cases=summary, checked_coordinate_endpoints=n_endpoints),
    )
    _write(
        out,
        "lesson.json",
        dict(
            radii_nm=[0.025, 0.05, 0.10],
            attempts_per_arm=24,
            slots_per_arm=3,
            checked_coordinate_endpoints=n_endpoints,
            cases={key: _lesson(record) for key, record in summary.items()},
        ),
    )
    print("Verified coordinate endpoints:", n_endpoints)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (
        "transfer",
        "original",
        "frozen",
        "selection",
        "inputs",
        "run",
        "output",
    ):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    _verify(
        args.transfer,
        args.original,
        args.frozen,
        args.selection,
        args.inputs,
        args.run,
        args.output,
    )
