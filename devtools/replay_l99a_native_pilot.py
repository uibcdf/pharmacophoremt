"""Run the equal-budget schedule with native queries on archived 181L benzene."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import ackredit
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools import receive_181l_site_pilot as archive
from devtools.analyze_l99a_screen import load_protocol
from devtools.l99a_pose_dispatch import dispatch_poses
from devtools.plan_l99a_pose_queries import _ensemble_slots, summarize_decisions
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.pose_batch import failure_record
from pharmacophoremt._private.smonitor.exceptions import PoseEvaluationError
from pharmacophoremt.screening import PoseEvaluator

_BUDGET = 96
_IDENTITY = "181L:benzene:archived"


def _write_json(path, value):
    path.write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def _evaluate(evaluator, pose, index):
    try:
        result = evaluator.evaluate(pose, pose_id=index)
    except PoseEvaluationError as error:
        failure = failure_record(error, index)
        return {"status": failure["status"], "error": failure["error"]}
    archive._require(
        result["pose_id"] == index, "Native evaluation changed the pose ID"
    )
    return archive._summary(result)


def _run_pair(benzene, ligand, geometry, evaluators, assignments, wall_seconds, clock):
    offsets = geometry["offsets_nm"][:_BUDGET]
    started = perf_counter()
    poses = [
        msm.structure.translate(benzene, translation=puw.quantity(offset, "nm"))
        for offset in offsets
    ]
    shared_placement_seconds = perf_counter() - started
    decisions, native_seconds = _dispatch_against_geometry(
        poses, geometry, evaluators, assignments, wall_seconds, clock
    )
    for pose, offset in zip(poses, offsets, strict=True):
        np.testing.assert_allclose(
            archive._nm(msm.get(pose, coordinates=True))[0],
            ligand + offset,
            rtol=0,
            atol=archive._GEOMETRY_TOLERANCE,
        )
    np.testing.assert_allclose(
        archive._nm(msm.get(benzene, coordinates=True))[0],
        ligand,
        rtol=0,
        atol=archive._GEOMETRY_TOLERANCE,
    )
    return decisions, {
        "shared_placement_seconds": shared_placement_seconds,
        "native_seconds_by_arm": native_seconds,
    }


def _dispatch_against_geometry(
    poses, geometry, evaluators, assignments, wall_seconds, clock=perf_counter
):
    decisions, native_seconds = dispatch_poses(
        poses,
        assignments,
        lambda arm, slot, pose, index: _evaluate(evaluators[slot], pose, index),
        wall_seconds=wall_seconds,
        clock=clock,
    )
    for rows in decisions.values():
        for row in rows:
            index = row["pose_structure_index"]
            slot = row["query_slot"]
            fit = bool(geometry["fit"][index])
            expected = {
                "status": "matched"
                if geometry["matches"][slot, index]
                else "not_matched",
                "fit_value": float(fit),
                "missing_essential_sites": [] if fit else [0],
                "clash_count": int(geometry["clash_counts"][slot, index]),
            }
            row["agrees_with_geometry"] = all(
                row.get(key) == value for key, value in expected.items()
            )
    return decisions, native_seconds


def replay(
    pilot_directory,
    screen_directory,
    output_directory,
    *,
    clock=perf_counter,
    allow_partial=False,
):
    protocol, _ = load_protocol()
    wall_seconds = protocol["evaluation"][
        "wall_seconds_per_compound_per_arm_before_dispatch"
    ]
    pilot, screen, pilot_digest, screen_digest = archive._screen_archives(
        pilot_directory, screen_directory
    )
    with (
        ackredit.session("181L matched native pilot"),
        ackredit.capture("181L matched native pilot") as capture,
        phmt.attribution(),
    ):
        benzene, ligand, queries, centers, structures = archive._pilot_geometry(
            pilot_directory, pilot
        )
        geometry, _ = archive._check_screen(
            screen_directory, screen, pilot, ligand, centers
        )
        archive._require(
            len(geometry["offsets_nm"]) >= _BUDGET,
            "Archived placement budget too small",
        )
        assignments = {
            "static": [0] * _BUDGET,
            "ensemble": _ensemble_slots(_IDENTITY, _BUDGET, 1, 0, len(queries)),
        }
        decisions, timing = _run_pair(
            benzene,
            ligand,
            geometry,
            [PoseEvaluator(query) for query in queries],
            assignments,
            wall_seconds,
            clock,
        )

    decision_path = output_directory / "decisions.json"
    _write_json(decision_path, decisions)
    _write_json(output_directory / "timing.json", timing)
    (output_directory / "attribution.json").write_text(
        capture.attribution.to_json() + "\n", encoding="utf-8"
    )
    arms = {}
    for arm, slots in assignments.items():
        arms[arm] = summarize_decisions(slots, decisions[arm]) | {
            "planned_counts_by_query_slot": [
                slots.count(slot) for slot in range(len(queries))
            ],
            "geometry_disagreement_pose_indices": [
                row["pose_structure_index"]
                for row in decisions[arm]
                if not row["agrees_with_geometry"]
            ],
        }
    matches = {
        arm: geometry["matches"][slots, np.arange(_BUDGET)]
        for arm, slots in assignments.items()
    }
    report = {
        "schema": "pharmacophoremt.dev.181l_matched_native_pilot@1",
        "pose_identity": _IDENTITY,
        "archived_translation_indices": list(range(_BUDGET)),
        "pilot_report_sha256": pilot_digest,
        "screen_report_sha256": screen_digest,
        "ligand_sha256": pilot["files"][pilot["benzene"]],
        "query_slots": [
            structure | {"query_sha256": pilot["files"][row["query"]]}
            for structure, row in zip(structures, pilot["structures"], strict=True)
        ],
        "arms": arms,
        "geometry_comparison": archive._comparison(
            matches["static"], matches["ensemble"]
        ),
        "decisions_sha256": archive._sha256(decision_path),
    }
    _write_json(output_directory / "receipt.json", report)
    for arm in arms.values():
        archive._require(
            not arm["geometry_disagreement_pose_indices"],
            "Native pilot disagrees with geometry. See receipt.json",
        )
        archive._require(
            allow_partial or not arm["missing_pose_structure_indices"],
            "Native pilot is incomplete. See receipt.json",
        )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pilot_directory", type=Path)
    parser.add_argument("screen_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Accept a time-limited prefix of the archived poses.",
    )
    args = parser.parse_args()
    args.output_directory.mkdir(parents=True, exist_ok=True)
    replay(
        args.pilot_directory,
        args.screen_directory,
        args.output_directory,
        allow_partial=args.allow_partial,
    )


if __name__ == "__main__":
    main()
