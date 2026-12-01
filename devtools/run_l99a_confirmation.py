"""Run the frozen baseline and confinement comparison on a reviewed L99A panel."""

import argparse
import os
from contextlib import contextmanager
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

import ackredit

import pharmacophoremt as phmt
from devtools.analyze_l99a_screen import _read
from devtools.evaluate_l99a_development_geometry import (
    _EVIDENCE,
    _TOLERANCE_NM,
    _development_result,
    _dispatch_envelope,
    _hulls,
    _inputs,
    _placed,
)
from devtools.plan_l99a_held_out import _load, load_confirmatory_panel
from devtools.plan_l99a_pose_queries import _RECEIPT, make_plan
from devtools.run_l99a_screen import _verified_asset, _write_atomic
from pharmacophoremt.screening.prepared_runs import _runtime_identity
from pharmacophoremt_results import canonical_json

_DEVELOPMENT = (
    _EVIDENCE / "receptor_ensemble_l99a_confinement_development_20261201.json"
)
_DEVELOPMENT_SHA256 = "98ef825ffb5700853a808f9d553a6ef839edfe651422360d6afca9335c842649"
_CHECKPOINT = "pharmacophoremt.dev.l99a_confirmatory_checkpoint@1"
_TITLE = "L99A confirmatory receptor envelope"
_PREPARATION_SETTINGS = (
    "coordinate_system",
    "coordinate_units",
    "placement_seed",
    "placement_radius_angstrom",
    "planned_placements_per_compound",
    "requested_conformers_per_compound",
    "embedding_method",
    "embedding_iterations_per_conformer",
    "schedule_sha256",
    "coordinate_digest_decimal_places",
    "pose_assignment",
)


def _bind_panel(
    members, panel_digest, source, source_digest, source_plan, plan_path, poses
):
    plan, plan_digest = _read(plan_path)
    receipt_path = poses / "receipt.json"
    files, files_digest = _read(poses / "files.json")
    receipt_digest = plan["pose_receipt_sha256"]
    if files.get("receipt.json") != receipt_digest:
        raise ValueError("The plan must bind the pose bundle's exact receipt")
    if plan != make_plan(
        source_plan["ensemble_size"],
        pose_receipt=receipt_path,
        pose_receipt_sha256=receipt_digest,
    ):
        raise ValueError("The plan must match the six frozen receptor assignments")

    receipt = _load(receipt_path, receipt_digest)
    expected_inputs = {
        "confirmatory_panel": panel_digest,
        "prior_protocol": source["protocol_sha256"],
    }
    prepared = receipt["compounds"]
    if receipt["evidence_inputs_sha256"] != expected_inputs or len(members) != len(
        prepared
    ):
        raise ValueError("The pose receipt must bind the exact reviewed panel")
    for row, member in zip(prepared, members, strict=True):
        if any(row.get(key) != value for key, value in member.items()):
            raise ValueError(
                f"Prepared evidence or identity changed for {member['identity']}"
            )

    original = _load(_RECEIPT, source_plan["pose_receipt_sha256"])
    if any(receipt.get(key) != original[key] for key in _PREPARATION_SETTINGS):
        raise ValueError("The preparation must preserve the frozen placement settings")
    if files.get("schedule.json") != receipt["schedule_sha256"]:
        raise ValueError("The pose file index must bind the frozen placement schedule")
    _verified_asset(poses, "schedule.json", files["schedule.json"])
    for row in plan["compounds"]:
        name = row["source_file"]
        if name not in files:
            raise ValueError(f"Missing prepared pose file for {row['identity']}")
        _verified_asset(poses, name, files[name])

    cohort = {
        **source,
        "schema": "pharmacophoremt.dev.l99a_confirmatory_comparison@1",
        "frozen_source_cohort_sha256": source_digest,
        "source_development_receipt_sha256": _DEVELOPMENT_SHA256,
        "confirmatory_panel_sha256": panel_digest,
        "pose_receipt_sha256": receipt_digest,
        "pose_file_index_sha256": files_digest,
        "plan_sha256": plan_digest,
        "compound_ids": [member["identity"] for member in members],
        "members": members,
        "pose_sha256": files,
        "confinement": {
            "method": "convex hull of mapped exclusion centers",
            "participants": "all ligand heavy-atom centers",
            "tolerance_nm": _TOLERANCE_NM,
        },
    }
    return cohort, plan


@contextmanager
def _own_output(output, resume):
    import fcntl

    if not resume:
        output.mkdir()
    descriptor = os.open(output, os.O_RDONLY | os.O_DIRECTORY)
    try:
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError(
                "The confirmation directory already has a writer"
            ) from error
        yield
    finally:
        os.close(descriptor)


def _execution_identity():
    names = (
        "run_l99a_confirmation.py",
        "run_l99a_screen.py",
        "evaluate_l99a_development_geometry.py",
        "l99a_pose_dispatch.py",
        "l99a_site_placement.py",
    )
    root = Path(__file__).resolve().parent
    return dict(
        _runtime_identity(),
        driver_sha256={
            name: sha256((root / name).read_bytes()).hexdigest() for name in names
        },
        bindingmt_version=version("bindingmt"),
        ackredit_version=version("ackredit"),
    )


def _checkpoint_hash(ledger):
    return sha256(canonical_json(ledger).encode("utf-8")).hexdigest()


def _save_checkpoint(path, ledger):
    _write_atomic(path, dict(ledger, checkpoint_sha256=_checkpoint_hash(ledger)))


def _load_checkpoint(path, cohort_digest, execution, identities):
    ledger, _ = _read(path)
    if not isinstance(ledger, dict) or ledger.get("schema") != _CHECKPOINT:
        raise ValueError("This paired ledger has no resumable confirmation checkpoint")
    digest = ledger.pop("checkpoint_sha256", None)
    if digest != _checkpoint_hash(ledger):
        raise ValueError("The saved confirmation checkpoint checksum differs")
    if ledger["cohort_sha256"] != cohort_digest:
        raise ValueError("The confirmation checkpoint belongs to a different cohort")
    if canonical_json(ledger["execution"]) != canonical_json(execution):
        raise ValueError("The confirmation checkpoint belongs to a different runtime")
    prefix = list(ledger["compounds"])
    if prefix != identities[: len(prefix)] or prefix != list(
        ledger["compound_receipts"]
    ):
        raise ValueError(
            "The confirmation checkpoint does not contain an ordered prefix"
        )
    return ledger


def run_confirmation(
    frozen,
    panel,
    panel_digest,
    poses,
    plan_path,
    output,
    *,
    resume=False,
    max_compounds=None,
):
    """Checkpoint each completed compound and preserve its original decisions on resume."""
    if max_compounds is not None and (
        type(max_compounds) is not int or max_compounds < 1
    ):
        raise ValueError("The compound limit must be a positive integer")
    with (
        ackredit.session(_TITLE),
        ackredit.capture(_TITLE) as capture,
        phmt.attribution(),
    ):
        with ackredit.capture("Confirmatory input binding") as input_capture:
            protocol, source, source_digest, source_plan, evaluators = _inputs(frozen)
            development = _load(_DEVELOPMENT, _DEVELOPMENT_SHA256)
            if (
                development["frozen_cohort_sha256"] != source_digest
                or development["tolerance_nm"] != _TOLERANCE_NM
                or not development["development_endpoints"]["passes_development_gate"]
            ):
                raise ValueError(
                    "The receptor envelope must match the accepted development trial"
                )
            members = load_confirmatory_panel(panel, panel_digest, protocol)
            cohort, plan = _bind_panel(
                members,
                panel_digest,
                source,
                source_digest,
                source_plan,
                plan_path,
                poses,
            )
            wall_seconds = protocol["evaluation"][
                "wall_seconds_per_compound_per_arm_before_dispatch"
            ]
            cohort["wall_seconds_per_compound_per_arm"] = wall_seconds
            cohort["criterion"] = {
                "complete": True,
                "preserve_each_baseline_binder_hit_in_its_arm": True,
                "reduce_positive_nondetections_in_at_least_one_arm": True,
            }
            hulls = _hulls(evaluators)

        execution = _execution_identity()
        with _own_output(output, resume):
            cohort_path = output / "cohort.json"
            ledger_path = output / "paired.json"
            report = output / "report.json"
            if not resume:
                _write_atomic(cohort_path, cohort)
            saved_cohort, cohort_digest = _read(cohort_path)
            if canonical_json(saved_cohort) != canonical_json(cohort):
                raise ValueError(
                    "The saved cohort differs from the verified confirmation inputs"
                )
            if resume:
                ledger = _load_checkpoint(
                    ledger_path, cohort_digest, execution, cohort["compound_ids"]
                )
            else:
                ledger = {
                    "schema": _CHECKPOINT,
                    "cohort_sha256": cohort_digest,
                    "execution": execution,
                    "input_attribution": input_capture.attribution.to_dict(),
                    "compounds": {},
                    "compound_receipts": {},
                }
                _save_checkpoint(ledger_path, ledger)
            pending = plan["compounds"][len(ledger["compounds"]) :]
            if report.exists():
                saved_report, _ = _read(report)
                _, decisions_digest = _read(ledger_path)
                if pending or saved_report.get("decisions_sha256") != decisions_digest:
                    raise ValueError(
                        "The final report does not match the confirmation checkpoint"
                    )
                return report
            for schedule in pending[:max_compounds]:
                identity = schedule["identity"]
                with ackredit.capture(identity) as compound_capture:
                    placed, coordinates = _placed(cohort, plan, schedule, poses)
                    rows, timing = _dispatch_envelope(
                        placed,
                        coordinates,
                        plan,
                        schedule,
                        evaluators,
                        hulls,
                        wall_seconds=wall_seconds,
                    )
                ledger["compounds"][identity] = rows
                ledger["compound_receipts"][identity] = {
                    "wall_seconds_by_arm": timing,
                    "attribution": compound_capture.attribution.to_dict(),
                }
                _save_checkpoint(ledger_path, ledger)
            if len(ledger["compounds"]) != len(plan["compounds"]):
                return ledger_path
            _, decisions_digest = _read(ledger_path)
            result = _development_result(members, plan, ledger["compounds"])
            result["passes_confirmation_gate"] = result.pop("passes_development_gate")
            receipts = ledger["compound_receipts"]
            summary = {
                "schema": "pharmacophoremt.dev.l99a_confirmatory_result@1",
                "cohort_sha256": cohort_digest,
                "decisions_sha256": decisions_digest,
                "wall_seconds_by_compound_and_arm": {
                    identity: row["wall_seconds_by_arm"]
                    for identity, row in receipts.items()
                },
                "result": result,
            }
            if resume:
                attributions = (
                    ledger["input_attribution"],
                    *(row["attribution"] for row in receipts.values()),
                )
                bundle = ackredit.compose_attributions(
                    (ackredit.Attribution.from_dict(record) for record in attributions),
                    name=_TITLE,
                )
                summary["schema"] = "pharmacophoremt.dev.l99a_confirmatory_result@2"
                summary["attribution_bundle"] = bundle.to_dict()
            else:
                summary["attribution"] = capture.attribution.to_dict()
            _write_atomic(report, summary)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "frozen", type=Path, help="original six-receptor comparison bundle"
    )
    parser.add_argument("panel", type=Path, help="reviewed confirmatory manifest")
    parser.add_argument("poses", type=Path, help="prepared native pose bundle")
    parser.add_argument("plan", type=Path, help="assigned pose plan")
    parser.add_argument("output", type=Path, help="comparison directory")
    parser.add_argument(
        "--panel-sha256", required=True, help="expected reviewed manifest SHA-256"
    )
    parser.add_argument(
        "--resume", action="store_true", help="continue a saved checkpoint"
    )
    parser.add_argument(
        "--max-compounds", type=int, help="stop after this many new compounds"
    )
    args = parser.parse_args()
    try:
        report = run_confirmation(
            args.frozen,
            args.panel,
            args.panel_sha256,
            args.poses,
            args.plan,
            args.output,
            resume=args.resume,
            max_compounds=args.max_compounds,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(report)


if __name__ == "__main__":
    main()
