"""Execute a reviewed L99A cohort with its bound native poses and queries."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import ackredit
import molsysmt as msm
import numpy as np
from bindingmt import BindingSite

import pharmacophoremt as phmt
from devtools import receive_181l_site_pilot as archive
from devtools.analyze_l99a_screen import (
    _candidate_members,
    _check_cohort_plan,
    _read,
    load_protocol,
)
from devtools.l99a_pose_dispatch import dispatch_poses
from devtools.l99a_site_placement import place_site_relative, pose_coordinate_digest
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.pose_batch import failure_record
from pharmacophoremt._private.smonitor.exceptions import PoseEvaluationError
from pharmacophoremt.screening import PoseEvaluator

_LEDGER = "native-decisions.json"


def _verified_asset(directory, name, digest):
    path = directory / name
    if Path(name).name != name or path.resolve().parent != directory.resolve():
        raise ValueError(f"Asset must be inside the input directory: {name}")
    if archive._sha256(path) != digest:
        raise ValueError(f"Checksum mismatch for {path}")
    return path


def _load_evaluators(cohort, plan, directory):
    rows = cohort["query_slots"]
    if [row["query_slot"] for row in rows] != list(range(plan["ensemble_size"])):
        raise ValueError("Bound queries must follow the plan's slot order")
    if (
        rows[plan["static_query_slot"]]["structure_index"]
        != cohort["reference_structure_index"]
    ):
        raise ValueError("The static query slot must bind the reference structure")
    if len({row["structure_index"] for row in rows}) != len(rows):
        raise ValueError("Each query slot must use a distinct receptor structure")
    evaluators = []
    for row in rows:
        structure, state = row["structure_index"], row["chemical_state_index"]
        region_path = _verified_asset(
            directory, row["region_file"], row["region_sha256"]
        )
        region = BindingSite.region_from_dict(
            archive._json(region_path), experimental=True
        )
        projection = region["projection"]
        axes = projection["axes"]
        if (
            region["definition_ref"]["content_sha256"] != cohort["site_content_sha256"]
            or projection["coverage"] != "complete"
            or (axes["target_structure_index"], axes["chemical_state_index"])
            != (structure, state)
        ):
            raise ValueError(f"Unexpected site, structure or state for {region_path}")
        query_path = _verified_asset(directory, row["query_file"], row["query_sha256"])
        query = phmt.io.load_json(query_path)
        volumes = query.metadata.get("excluded_volumes", {})
        expected_region = {
            "uri": region_path.name,
            "sha256": row["region_sha256"],
        }
        if query.metadata.get("receptor_region") != expected_region or (
            volumes.get("structure_index"),
            volumes.get("chemical_state"),
        ) != (structure, state):
            raise ValueError(f"Unexpected region, structure or state for {query_path}")
        evaluators.append(PoseEvaluator(query))
    return evaluators


def _load_poses(directory, schedule, pose_hashes, budget):
    name = schedule["source_file"]
    if Path(name).suffix != ".h5msm":
        raise ValueError(f"Expected a native pose series for {schedule['identity']}")
    path = _verified_asset(directory, name, pose_hashes[name])
    system = msm.h5msm.read(str(path))
    if list(msm.get(system, structure_id=True)) != [
        str(index) for index in range(budget)
    ]:
        raise ValueError(f"Unexpected pose structure IDs for {path}")
    coordinates = msm.get(system, element="atom", coordinates=True)
    angstrom = puw.get_value(coordinates, to_unit="angstrom")
    if (
        not np.isfinite(angstrom).all()
        or pose_coordinate_digest(angstrom) != schedule["coordinates_sha256"]
    ):
        raise ValueError(f"Unexpected ordered pose coordinates for {path}")
    return system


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


def _write_atomic(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    temporary.replace(path)


def _execute_bound_cohort(
    cohort,
    cohort_digest,
    plan,
    pose_directory,
    query_directory,
    output,
    *,
    wall_seconds,
    clock=perf_counter,
):
    budget = plan["evaluations_per_compound_per_arm"]
    schedules = {row["identity"]: row for row in plan["compounds"]}
    transform = cohort["site_transform"]
    placement = {
        "rotation": transform["rotation"],
        "tolerance_nm": transform["tolerance_nm"],
        **{
            field: archive._length_record(
                transform[field], f"l99a_site_transform.{field}"
            )
            for field in ("translation", "relative_landmarks", "receptor_landmarks")
        },
    }
    ledger = {"cohort_sha256": cohort_digest, "compounds": {}}
    timings = {}
    with (
        ackredit.session("L99A native cohort"),
        ackredit.capture("L99A native cohort") as capture,
        phmt.attribution(),
    ):
        evaluators = _load_evaluators(cohort, plan, query_directory)
        prepared = {
            identity: _load_poses(
                pose_directory, schedules[identity], cohort["pose_sha256"], budget
            )
            for identity in cohort["compound_ids"]
        }
        output.mkdir()
        ledger_path = output / _LEDGER
        _write_atomic(ledger_path, ledger)
        for identity, system in prepared.items():
            started = perf_counter()
            placed, landmark_error = place_site_relative(system, **placement)
            poses = [
                msm.extract(placed, structure_indices=[index])
                for index in range(budget)
            ]
            placement_seconds = perf_counter() - started
            decisions, elapsed = dispatch_poses(
                poses,
                {
                    "static": [plan["static_query_slot"]] * budget,
                    "ensemble": schedules[identity]["ensemble_query_slots"],
                },
                lambda arm, slot, pose, index: _evaluate(evaluators[slot], pose, index),
                wall_seconds=wall_seconds,
                clock=clock,
            )
            ledger["compounds"][identity] = decisions
            _write_atomic(ledger_path, ledger)
            timings[identity] = {
                "native_seconds_by_arm": elapsed,
                "shared_preparation_seconds": placement_seconds,
                "max_landmark_error_nm": landmark_error,
            }
            _write_atomic(output / "timing.json", timings)
    (output / "attribution.json").write_text(
        capture.attribution.to_json() + "\n", encoding="utf-8"
    )
    return ledger_path


def run_cohort(cohort_path, plan_path, pose_directory, query_directory, output):
    protocol, protocol_digest = load_protocol()
    cohort, cohort_digest = _read(cohort_path)
    plan, plan_digest = _read(plan_path)
    _check_cohort_plan(cohort, plan_digest, protocol_digest)
    _candidate_members(cohort, plan, protocol)
    return _execute_bound_cohort(
        cohort,
        cohort_digest,
        plan,
        pose_directory,
        query_directory,
        output,
        wall_seconds=protocol["evaluation"][
            "wall_seconds_per_compound_per_arm_before_dispatch"
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", type=Path)
    parser.add_argument("placement_plan", type=Path)
    parser.add_argument("pose_directory", type=Path)
    parser.add_argument("query_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    print(
        run_cohort(
            args.cohort,
            args.placement_plan,
            args.pose_directory,
            args.query_directory,
            args.output_directory,
        )
    )


if __name__ == "__main__":
    main()
