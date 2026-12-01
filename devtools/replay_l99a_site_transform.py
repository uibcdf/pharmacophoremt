"""Place site-relative 181L control poses and replay the bound native queries."""

import argparse
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools import receive_181l_site_pilot as archive
from devtools.analyze_l99a_screen import load_protocol
from devtools.l99a_site_placement import place_site_relative
from devtools.plan_l99a_pose_queries import _ensemble_slots, summarize_decisions
from devtools.replay_l99a_native_pilot import (
    _BUDGET,
    _IDENTITY,
    _dispatch_against_geometry,
    _write_json,
)
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.screening import PoseEvaluator

_FULL_REPLAY = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/receptor_ensemble_l99a_native_pilot_20261130.json"
)
_ROTATION = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]])


def _length(values, field):
    return puw.QuantityRecord.from_quantity(
        puw.quantity(values, "nm"), field=field, unit="nm"
    ).to_dict()


def _prepare_relative_series(benzene, expected, origin, path):
    relative = (expected - origin) @ _ROTATION
    series = msm.extract(benzene, structure_indices=[0] * _BUDGET)
    msm.set(series, coordinates=puw.quantity(relative, "nm"))
    msm.set(series, structure_id=[str(index) for index in range(_BUDGET)])
    msm.convert(series, to_form=str(path))
    return msm.h5msm.read(str(path)), relative


def replay(pilot_directory, screen_directory, output_directory):
    pilot, screen, pilot_digest, screen_digest = archive._screen_archives(
        pilot_directory, screen_directory
    )
    previous = archive._json(_FULL_REPLAY)
    archive._require(
        (pilot_digest, screen_digest)
        == (previous["pilot_report_sha256"], previous["screen_report_sha256"]),
        "The common-transform control requires the original 181L archives",
    )
    protocol, protocol_digest = load_protocol()
    wall_seconds = protocol["evaluation"][
        "wall_seconds_per_compound_per_arm_before_dispatch"
    ]
    with (
        ackredit.session("181L site-relative pose receiving"),
        ackredit.capture("181L site-relative pose receiving") as capture,
        phmt.attribution(),
    ):
        benzene, ligand, queries, centers, structures = archive._pilot_geometry(
            pilot_directory, pilot
        )
        geometry, _ = archive._check_screen(
            screen_directory, screen, pilot, ligand, centers
        )
        expected = ligand[None, :, :] + geometry["offsets_nm"][:_BUDGET, None, :]
        landmarks = centers[0]
        origin = landmarks.mean(axis=0)
        relative_landmarks = (landmarks - origin) @ _ROTATION
        reference_query = queries[0]
        exclusion_indices = reference_query.metadata["excluded_volumes"][
            "global_site_indices"
        ]
        landmark_indices = [
            reference_query.interaction_sites[index].metadata["atom_indices"][0]
            for index in exclusion_indices
        ]
        relative_path = output_directory / "relative-benzene.h5msm"
        series, expected_relative = _prepare_relative_series(
            benzene, expected, origin, relative_path
        )
        structure_ids = [str(index) for index in range(_BUDGET)]
        archive._require(
            list(msm.get(series, structure_id=True)) == structure_ids,
            "Relative pose structure IDs changed on reopening",
        )
        placed, landmark_error = place_site_relative(
            series,
            rotation=_ROTATION,
            translation=puw.quantity(origin, "nm"),
            relative_landmarks=puw.quantity(relative_landmarks, "nm"),
            receptor_landmarks=puw.quantity(landmarks, "nm"),
            tolerance_nm=archive._GEOMETRY_TOLERANCE,
        )
        actual_relative = archive._nm(msm.get(series, coordinates=True))
        actual = archive._nm(msm.get(placed, coordinates=True))
        np.testing.assert_allclose(
            actual_relative, expected_relative, rtol=0, atol=archive._GEOMETRY_TOLERANCE
        )
        np.testing.assert_allclose(
            actual, expected, rtol=0, atol=archive._GEOMETRY_TOLERANCE
        )
        archive._require(
            list(msm.get(placed, structure_id=True)) == structure_ids,
            "Placement changed pose structure IDs",
        )
        poses = [
            msm.extract(placed, structure_indices=[index]) for index in range(_BUDGET)
        ]
        slots = _ensemble_slots(_IDENTITY, _BUDGET, 1, 0, len(queries))
        assignments = {"static": [0] * _BUDGET, "ensemble": slots}
        decisions, native_seconds = _dispatch_against_geometry(
            poses,
            geometry,
            [PoseEvaluator(query) for query in queries],
            assignments,
            wall_seconds,
        )

    decision_path = output_directory / "decisions.json"
    _write_json(decision_path, decisions)
    digest = archive._sha256(decision_path)
    archive._require(
        digest == previous["decisions_sha256"],
        "Placed native decisions differ from the archived full replay",
    )
    (output_directory / "attribution.json").write_text(
        capture.attribution.to_json() + "\n", encoding="utf-8"
    )
    _write_json(
        output_directory / "timing.json", {"native_seconds_by_arm": native_seconds}
    )
    _write_json(
        output_directory / "receipt.json",
        {
            "schema": "pharmacophoremt.dev.181l_site_transform_control@1",
            "protocol_sha256": protocol_digest,
            "pilot_report_sha256": pilot_digest,
            "screen_report_sha256": screen_digest,
            "prepared_receptor_ensemble_sha256": pilot["files"][pilot["ensemble"]],
            "site_sha256": pilot["files"][pilot["site"]],
            "reference_structure_index": 0,
            "ordered_reference_target_atom_indices": landmark_indices,
            "rotation": _ROTATION.tolist(),
            "coordinate_convention": "active rotation, row coordinates multiplied by R transpose then translated",
            "translation": _length(origin, "181l_site_transform.translation"),
            "max_landmark_error": _length(
                landmark_error, "181l_site_transform.landmark_error"
            ),
            "max_coordinate_error": _length(
                np.max(np.abs(actual - expected)),
                "181l_site_transform.coordinate_error",
            ),
            "source_pose_file_sha256": archive._sha256(relative_path),
            "pose_structure_count": _BUDGET,
            "query_slots": [
                row
                | {
                    "query_slot": slot,
                    "query_sha256": pilot["files"][source["query"]],
                    "region_sha256": pilot["files"][source["region"]],
                }
                for slot, (row, source) in enumerate(
                    zip(structures, pilot["structures"], strict=True)
                )
            ],
            "static_query_slot": 0,
            "arms": {
                arm: summarize_decisions(assignment, decisions[arm])
                for arm, assignment in assignments.items()
            },
            "decisions_sha256": digest,
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pilot_directory", type=Path)
    parser.add_argument("screen_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    args.output_directory.mkdir(parents=True, exist_ok=True)
    replay(args.pilot_directory, args.screen_directory, args.output_directory)


if __name__ == "__main__":
    main()
