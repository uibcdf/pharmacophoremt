"""Inspect saved L99A matches and test a receptor envelope on development poses."""

import argparse
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from scipy.spatial import ConvexHull

import pharmacophoremt as phmt
from devtools import receive_181l_site_pilot as archive
from devtools.analyze_l99a_screen import (
    _binary_rates,
    _check_cohort_plan,
    _read,
    _read_ledger,
    _summaries,
    load_protocol,
)
from devtools.l99a_pose_dispatch import dispatch_poses
from devtools.l99a_site_placement import place_site_relative
from devtools.run_l99a_screen import (
    _evaluate,
    _load_evaluators,
    _load_poses,
    _placement_settings,
    _write_atomic,
)
from pharmacophoremt._ackredit import credit_software

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide/evidence"
_FREEZE = _EVIDENCE / "receptor_ensemble_l99a_frozen_inputs_20261201.json"
_PAIRED = _EVIDENCE / "receptor_ensemble_l99a_paired_result_20261201.json"
_ARMS = ("static", "ensemble")
_TOLERANCE_NM = 1e-13


def _face_offsets_nm(coordinates_nm, planes):
    """Return the maximum signed face offset for each heavy atom."""
    return (coordinates_nm @ planes[:, :3].T + planes[:, 3]).max(axis=-1)


def _inside_envelope(max_offset_nm):
    return max_offset_nm <= _TOLERANCE_NM


def _hulls(evaluators):
    credit_software("scipy", "L99A receptor envelope")
    return [
        ConvexHull(
            [
                archive._nm(site.center)
                for site in model.sites
                if site.features == ["excluded volume"]
            ]
        ).equations
        for model in evaluators
    ]


def _inputs(frozen):
    protocol, protocol_digest = load_protocol()
    receipt = archive._json(_FREEZE)
    cohort, cohort_digest = _read(frozen / "cohort.json")
    plan, plan_digest = _read(frozen / "plan.json")
    _check_cohort_plan(cohort, plan_digest, protocol_digest)
    if (
        cohort_digest != receipt["cohort_sha256"]
        or plan_digest != receipt["plan_sha256"]
    ):
        raise ValueError("The geometry review requires the frozen L99A comparison")
    evaluators = _load_evaluators(cohort, plan, frozen / "queries")
    return protocol, cohort, cohort_digest, plan, evaluators


def _placed(cohort, plan, schedule, pose_directory):
    source = _load_poses(
        pose_directory,
        schedule,
        cohort["pose_sha256"],
        plan["evaluations_per_compound_per_arm"],
    )
    placed, _ = place_site_relative(source, **_placement_settings(cohort))
    coordinates = archive._nm(msm.get(placed, element="atom", coordinates=True))
    elements = msm.get(placed, element="atom", atom_type=True)
    heavy = np.array(elements) != "H"
    return placed, coordinates[:, heavy, :]


def diagnose(frozen, pose_directory, ledger, output):
    """Recover the assigned ring and describe the geometry of original matches."""
    with (
        ackredit.session("L99A saved match diagnostics"),
        ackredit.capture("L99A saved match diagnostics") as capture,
        phmt.attribution(),
    ):
        protocol, cohort, digest, plan, evaluators = _inputs(frozen)
        decisions, ledger_digest = _read_ledger(ledger, digest)
        expected = archive._json(_PAIRED)
        if ledger_digest != expected["decisions_sha256"]:
            raise ValueError(
                "The geometry review requires the original native decisions"
            )
        hulls = _hulls(evaluators)
        schedules = {row["identity"]: row for row in plan["compounds"]}
        labels = {row["identity"]: row["label"] for row in protocol["compounds"]}
        rows = []
        for identity, arms in decisions.items():
            placed, coordinates = _placed(
                cohort, plan, schedules[identity], pose_directory
            )
            for arm, slots in arms.items():
                for decision in slots:
                    if decision["status"] != "matched":
                        continue
                    slot = decision["query_slot"]
                    index = decision["pose_structure_index"]
                    pose = msm.extract(placed, structure_indices=[index])
                    measured = evaluators[slot].evaluate(pose, pose_id=index)
                    summary = archive._summary(measured)
                    if summary != {key: decision[key] for key in summary}:
                        raise ValueError(
                            f"Saved native match changed for {identity} pose {index}"
                        )
                    (ring,) = measured["assignments"]
                    distance = archive._length_record(ring["distance"], "distance")
                    offsets = _face_offsets_nm(coordinates[index], hulls[slot])
                    rows.append(
                        {
                            "compound_id": identity,
                            "assay_label": labels[identity],
                            "arm": arm,
                            "query_slot": slot,
                            "pose_structure_index": index,
                            "matched_ring_atom_indices": ring["atom_indices"],
                            "ring_center_offset_nm": float(archive._nm(distance)),
                            "heavy_atom_count": len(offsets),
                            "heavy_atoms_outside_envelope": int(
                                np.count_nonzero(offsets > _TOLERANCE_NM)
                            ),
                            "max_face_offset_nm": float(offsets.max()),
                        }
                    )
    _write_atomic(
        output,
        {
            "source_ledger_sha256": ledger_digest,
            "matches": rows,
            "attribution": capture.attribution.to_dict(),
        },
    )


def _development_result(members, plan, paired):
    modes = {
        mode: _summaries(
            members,
            plan,
            {
                identity: {
                    arm: [row | {"status": row[mode]} for row in rows]
                    for arm, rows in arms.items()
                }
                for identity, arms in paired.items()
            },
        )
        for mode in ("status", "envelope_status")
    }
    baseline, envelope = modes["status"], modes["envelope_status"]
    rates = {key: _binary_rates(rows)["arms"] for key, rows in modes.items()}
    lost_binders = {
        arm: [
            old["identity"]
            for old, new in zip(baseline, envelope, strict=True)
            if old["label"] == "binder"
            and old["arms"][arm]["hit_status"] == "matched"
            and new["arms"][arm]["hit_status"] != "matched"
        ]
        for arm in _ARMS
    }
    complete = all(
        all(
            measurement["ranking_score"] is not None
            for measurement in row["arms"].values()
        )
        for row in envelope
    )
    improved = any(
        rates["envelope_status"][arm]["false_positive_rate"]["hits"]
        < rates["status"][arm]["false_positive_rate"]["hits"]
        for arm in _ARMS
    )
    return {
        "complete": complete,
        "lost_baseline_binders": lost_binders,
        "passes_development_gate": complete
        and not any(lost_binders.values())
        and improved,
        "by_mode": rates,
    }


def _dispatch_envelope(
    placed, coordinates, plan, schedule, evaluators, hulls, *, wall_seconds
):
    budget = plan["evaluations_per_compound_per_arm"]
    poses = [msm.extract(placed, structure_indices=[index]) for index in range(budget)]

    def evaluate(_arm, slot, pose, index):
        result = _evaluate(evaluators[slot], pose, index)
        result["envelope_status"] = result["status"]
        if result["status"] == "matched":
            offset = float(_face_offsets_nm(coordinates[index], hulls[slot]).max())
            result["max_face_offset_nm"] = offset
            if not _inside_envelope(offset):
                result["envelope_status"] = "not_matched"
        return result

    return dispatch_poses(
        poses,
        {
            "static": [plan["static_query_slot"]] * budget,
            "ensemble": schedule["ensemble_query_slots"],
        },
        evaluate,
        wall_seconds=wall_seconds,
    )


def develop(frozen, pose_directory, output):
    """Keep the frozen schedule and gate native matches by mapped confinement."""
    output.mkdir()
    rows, timing = {}, {}
    with (
        ackredit.session("L99A development receptor envelope"),
        ackredit.capture("L99A development receptor envelope") as capture,
        phmt.attribution(),
    ):
        protocol, cohort, digest, plan, evaluators = _inputs(frozen)
        hulls = _hulls(evaluators)
        schedules = {row["identity"]: row for row in plan["compounds"]}
        members = [
            row for row in protocol["compounds"] if row["partition"] == "development"
        ]
        if {row["identity"] for row in members} & set(cohort["compound_ids"]):
            raise ValueError("Held-out compounds cannot enter the development trial")
        for member in members:
            identity = member["identity"]
            schedule = schedules[identity]
            placed, coordinates = _placed(cohort, plan, schedule, pose_directory)
            rows[identity], timing[identity] = _dispatch_envelope(
                placed,
                coordinates,
                plan,
                schedule,
                evaluators,
                hulls,
                wall_seconds=protocol["evaluation"][
                    "wall_seconds_per_compound_per_arm_before_dispatch"
                ],
            )
            _write_atomic(output / "paired.json", rows)
    _write_atomic(
        output / "report.json",
        {
            "frozen_source_cohort_sha256": digest,
            "source_plan_sha256": cohort["plan_sha256"],
            "members": members,
            "tolerance_nm": _TOLERANCE_NM,
            "wall_seconds_by_compound_and_arm": timing,
            "result": _development_result(members, plan, rows),
            "attribution": capture.attribution.to_dict(),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    diagnosis = modes.add_parser("diagnose")
    development = modes.add_parser("develop")
    for command in (diagnosis, development):
        command.add_argument("frozen", type=Path)
        command.add_argument("pose_directory", type=Path)
        command.add_argument("output", type=Path)
    diagnosis.add_argument("--ledger", type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "diagnose":
        diagnose(args.frozen, args.pose_directory, args.ledger, args.output)
    else:
        develop(args.frozen, args.pose_directory, args.output)


if __name__ == "__main__":
    main()
