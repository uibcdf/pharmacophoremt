"""Rehearse the L99A cohort executor using the archived 181L benzene control."""

import argparse
from itertools import accumulate, chain
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile

import molsysmt as msm
import numpy as np

from devtools import receive_181l_site_pilot as archive
from devtools.analyze_l99a_screen import (
    _check_cohort_plan,
    _read,
    _read_ledger,
    analyze,
    load_protocol,
)
from devtools.l99a_site_placement import pose_coordinate_digest
from devtools.plan_l99a_pose_queries import _ensemble_slots
from devtools.replay_l99a_native_pilot import _BUDGET, _IDENTITY, _write_json
from devtools.replay_l99a_site_transform import _length
from devtools.run_l99a_screen import _execute_bound_cohort, _verified_asset
from pharmacophoremt import pyunitwizard as puw

_TRANSFORM_RECEIPT = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/receptor_ensemble_l99a_site_transform_20261130.json"
)
_TRANSFORM_SHA256 = "43c4bfca836ed50badf7b1c171c7c76275765bc5ac9fa3a69f1cfb49227af536"
_MAPPED_ZIP_SHA256 = "3749d5acafd7c6b86248686283d6f9ed1eb8752202b4d57f31fe839d0d18f1a4"
_MAPPED_MANIFEST_SHA256 = (
    "baf7081d32dcaad8ece04c0da434b1e42bd15aeb0e8147fe5aecb63e0b456217"
)


def _inputs(pilot_directory, transform_directory, output, protocol_digest):
    receipt, digest = _read(_TRANSFORM_RECEIPT)
    archive._require(digest == _TRANSFORM_SHA256, "Unexpected transform receipt")
    pilot, pilot_digest = _read(pilot_directory / "report.json")
    archive._require(
        pilot_digest == receipt["pilot_report_sha256"],
        "The cohort control requires the original 181L pilot",
    )
    for file, checksum in pilot["files"].items():
        _verified_asset(pilot_directory, file, checksum)
    _, _, _, centers, _ = archive._pilot_geometry(pilot_directory, pilot)
    pose_file = "relative-benzene.h5msm"
    pose_hash = receipt["source_pose_file_sha256"]
    series_path = _verified_asset(transform_directory, pose_file, pose_hash)
    coordinates = msm.get(msm.h5msm.read(str(series_path)), coordinates=True)
    rotation = np.asarray(receipt["rotation"])
    translation = archive._length_record(
        receipt["translation"], "181l_site_transform.translation"
    )
    relative = (centers[0] - archive._nm(translation)) @ rotation
    transform = {
        "rotation": receipt["rotation"],
        "tolerance_nm": archive._GEOMETRY_TOLERANCE,
        "translation": _length(
            archive._nm(translation), "l99a_site_transform.translation"
        ),
        "relative_landmarks": _length(
            relative, "l99a_site_transform.relative_landmarks"
        ),
        "receptor_landmarks": _length(
            centers[0], "l99a_site_transform.receptor_landmarks"
        ),
    }
    site = archive._json(pilot_directory / pilot["site"])
    slots = [
        {
            "query_slot": saved["query_slot"],
            "structure_index": saved["structure_index"],
            "chemical_state_index": saved["chemical_state_index"],
            "query_file": record["query"],
            "region_file": record["region"],
            "query_sha256": saved["query_sha256"],
            "region_sha256": saved["region_sha256"],
        }
        for record, saved in zip(
            pilot["structures"], receipt["query_slots"], strict=True
        )
    ]
    plan_path = output / "plan.json"
    _write_json(
        plan_path,
        {
            "ensemble_size": len(slots),
            "static_query_slot": receipt["static_query_slot"],
            "evaluations_per_compound_per_arm": _BUDGET,
            "compounds": [
                {
                    "identity": _IDENTITY,
                    "source_file": pose_file,
                    "coordinates_sha256": pose_coordinate_digest(
                        puw.get_value(coordinates, to_unit="angstrom")
                    ),
                    "ensemble_query_slots": _ensemble_slots(
                        _IDENTITY, _BUDGET, 1, 0, len(slots)
                    ),
                }
            ],
        },
    )
    cohort_path = output / "cohort.json"
    _write_json(
        cohort_path,
        {
            "protocol_sha256": protocol_digest,
            "plan_sha256": archive._sha256(plan_path),
            "compound_ids": [_IDENTITY],
            "pose_sha256": {pose_file: pose_hash},
            "site_content_sha256": site["content_sha256"],
            "site_transform": transform,
            "reference_structure_index": receipt["reference_structure_index"],
            "query_slots": slots,
        },
    )
    return cohort_path, plan_path, receipt["decisions_sha256"]


def _mapped_inputs(zip_path, pilot, source, output, cohort, plan):
    archive._require(
        archive._sha256(zip_path) == _MAPPED_ZIP_SHA256,
        "The mapped control requires the verified BindingMT 181L ZIP",
    )
    with ZipFile(zip_path) as bundle:
        bundle.extractall(output)
    query_directory = output / "181l-binding-site-ensemble"
    manifest = archive._json(
        _verified_asset(query_directory, "ensemble.json", _MAPPED_MANIFEST_SHA256)
    )
    for row, member in zip(cohort["query_slots"], manifest["members"], strict=True):
        occurrence_directory = query_directory / member["directory"]
        occurrence = archive._json(
            _verified_asset(
                occurrence_directory, "occurrence.json", member["occurrence_sha256"]
            )
        )
        row["receptor_occurrence"] = {
            "id": occurrence["occurrence_id"],
            "directory": member["directory"],
            "sha256": member["occurrence_sha256"],
        }
        for role in ("region", "query"):
            name = row[f"{role}_file"]
            archived = _verified_asset(pilot, name, row[f"{role}_sha256"])
            copyfile(archived, query_directory / name)

    shipped = manifest["site_to_receptor"]
    reference = manifest["members"][manifest["sampling"]["reference_slot"]]
    reference_record = archive._json(
        _verified_asset(
            query_directory / reference["directory"],
            "occurrence.json",
            reference["occurrence_sha256"],
        )
    )
    origin = archive._nm(
        puw.quantity(shipped["translation"]["value"], shipped["translation"]["unit"])
    )
    relative_landmarks = archive._nm(
        puw.quantity(
            shipped["relative_landmarks"]["value"],
            shipped["relative_landmarks"]["unit"],
        )
    )
    old = cohort["site_transform"]
    old_origin = archive._length_record(
        old["translation"], "l99a_site_transform.translation"
    )
    schedule = plan["compounds"][0]
    name = schedule["source_file"]
    original = _verified_asset(source, name, cohort["pose_sha256"][name])
    series = msm.h5msm.read(str(original))
    coordinates = archive._nm(msm.get(series, coordinates=True))
    placed = coordinates @ np.asarray(old["rotation"]).T + archive._nm(old_origin)
    relative = (placed - origin) @ np.asarray(shipped["rotation"])
    msm.set(series, coordinates=puw.quantity(relative, "nm"))
    pose_path = output / name
    msm.convert(series, to_form=str(pose_path))
    reopened = msm.h5msm.read(str(pose_path))
    schedule["coordinates_sha256"] = pose_coordinate_digest(
        puw.get_value(msm.get(reopened, coordinates=True), to_unit="angstrom")
    )
    cohort["pose_sha256"][name] = archive._sha256(pose_path)
    cohort["site_transform"] = {
        "rotation": shipped["rotation"],
        "tolerance_nm": old["tolerance_nm"],
        "translation": _length(origin, "l99a_site_transform.translation"),
        "relative_landmarks": _length(
            relative_landmarks, "l99a_site_transform.relative_landmarks"
        ),
        "receptor_landmarks": _length(
            np.asarray(reference_record["site_coordinates_nm"]),
            "l99a_site_transform.receptor_landmarks",
        ),
    }
    del cohort["reference_structure_index"]
    cohort["reference_occurrence_id"] = shipped["reference_occurrence_id"]
    return query_directory


def replay(pilot, source, output, *, bindingmt_zip=None):
    protocol, protocol_digest = load_protocol()
    output.mkdir()
    cohort_path, plan_path, expected_digest = _inputs(
        pilot, source, output, protocol_digest
    )
    cohort, cohort_digest = _read(cohort_path)
    plan, plan_digest = _read(plan_path)
    pose_directory, query_directory = source, pilot
    if bindingmt_zip is not None:
        query_directory = _mapped_inputs(
            bindingmt_zip, pilot, source, output, cohort, plan
        )
        pose_directory = output
        _write_json(plan_path, plan)
        plan_digest = archive._sha256(plan_path)
        cohort["plan_sha256"] = plan_digest
        _write_json(cohort_path, cohort)
        cohort_digest = archive._sha256(cohort_path)
    _check_cohort_plan(cohort, plan_digest, protocol_digest)
    expected_path = _verified_asset(source, "decisions.json", expected_digest)
    expected = {
        arm: [
            {key: value for key, value in row.items() if key != "agrees_with_geometry"}
            for row in rows
        ]
        for arm, rows in archive._json(expected_path).items()
    }
    members = [{"identity": _IDENTITY, "label": "binder", "series": "benzene"}]
    points = list(accumulate([1.5, 0.5] * 15 + [8, 0.5] + [0.5] * 44, initial=0))
    clock = chain.from_iterable(zip(points[:-1], points[1:], strict=True)).__next__
    for name, options, counts in (
        ("full", {}, {"static": 96, "ensemble": 96}),
        ("partial", {"clock": clock}, {"static": 16, "ensemble": 60}),
    ):
        ledger_path = _execute_bound_cohort(
            cohort,
            cohort_digest,
            plan,
            pose_directory,
            query_directory,
            output / name,
            wall_seconds=protocol["evaluation"][
                "wall_seconds_per_compound_per_arm_before_dispatch"
            ],
            **options,
        )
        decisions, digest = _read_ledger(ledger_path, cohort_digest)
        archived_prefix = {arm: expected[arm][:count] for arm, count in counts.items()}
        archive._require(
            decisions == {_IDENTITY: archived_prefix},
            f"The {name} ledger must reproduce each archived decision in order",
        )
        report = analyze(members, plan, decisions, protocol["analysis"])
        for arm, result in report["compounds"][0]["arms"].items():
            archive._require(
                result["missing_pose_structure_indices"]
                == list(range(counts[arm], _BUDGET))
                and result["hit_status"] == "matched"
                and (result["ranking_score"] is None) == (name == "partial"),
                f"The analyzer miscounted the {name} {arm} decisions",
            )
        _write_json(ledger_path.parent / "analysis.json", report)
        print(f"{name}: {counts}, native ledger SHA-256 {digest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pilot_directory", type=Path)
    parser.add_argument("transform_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("--bindingmt-zip", type=Path)
    args = parser.parse_args()
    replay(
        args.pilot_directory,
        args.transform_directory,
        args.output_directory,
        bindingmt_zip=args.bindingmt_zip,
    )


if __name__ == "__main__":
    main()
