"""Prepare and verify the fixed PubChem3D participant exercise."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide/evidence"
_CASE = (
    (1983, "000007BF00000001", "not_matched", 0),
    (2244, "000008C400000001", "matched", 1),
    (2519, "000009D700000001", "matched", 1),
)
_QUERY = "query.json"
_MANIFEST = "snapshot-manifest.json"
_FILES = (_QUERY, _MANIFEST, *(f"cid-{cid}/prepared.h5msm" for cid, *_ in _CASE))
_WORK_KEYS = tuple(
    f"pubchem:{cid}:conformer:{conformer}:structure:0" for cid, conformer, *_ in _CASE
)


def _json(path):
    return json.loads(path.read_bytes())


def _identity(raw):
    return {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def _verify_capsule(capsule, rehearsal):
    if rehearsal:
        evidence = _json(_EVIDENCE / "pubchem3d_source_recovery_20261201.json")
        records = evidence["prepared_capsule"]["regenerated_file_identities"]
        expected = {name: records[name]["reproduction"] for name in _FILES}
        label = "December reproduction"
    else:
        evidence = _json(
            _EVIDENCE / "pubchem3d_pilot_quantity_postcheck_plan_20261107.json"
        )
        records = evidence["input_artifacts"]
        expected = {name: records[f"attempt3/{name}"] for name in _FILES}
        label = "original attempt3"
    for name, identity in expected.items():
        path = capsule / name
        if not path.is_file():
            raise ValueError(f"Missing {label} file: {name}")
        with path.open("rb") as stream:
            received = _identity(stream.read(identity["bytes"] + 1))
        if received != identity:
            raise ValueError(f"{label} file identity differs: {name}")
    return expected


def _check_binding(description, query, expected, route):
    if query != expected[_QUERY]:
        raise ValueError(f"{route} captured a different query")
    prepared = description["context"]["compatibility"].get("prepared_snapshot")
    if (
        not isinstance(prepared, dict)
        or prepared.get("manifest_sha256") != expected[_MANIFEST]["sha256"]
    ):
        raise ValueError(f"{route} captured a different source manifest")


def _capture(capsule, destination, expected, *, local_execution=False):
    from pharmacophoremt.screening import LocalPreparedScreeningRun

    run = LocalPreparedScreeningRun.from_pubchem3d_pilot(
        destination,
        capsule / _MANIFEST,
        capsule / _QUERY,
        local_execution=local_execution,
    )
    review = run.review()
    _check_binding(review, review["query"], expected, destination.name)
    return run


def _wait(run, phase, committed):
    deadline = monotonic() + run.review()["limits"]["wall_seconds"] + 10
    while (state := run.progress())["active"]:
        if monotonic() >= deadline:
            run.stop()
            raise TimeoutError("Reference worker exceeded its declared wall time")
        sleep(0.1)
    counts = state["confirmed"] or {}
    if state["phase"] != phase or counts.get("committed_work") != committed:
        raise RuntimeError(
            f"Expected {phase} with {committed} confirmations, got "
            f"{state['phase']} with {counts.get('committed_work')}: {state.get('message', '')}"
        )


def _run_reference(capsule, destination, expected):
    from pharmacophoremt.screening import LocalPreparedScreeningRun

    run = _capture(capsule, destination, expected, local_execution=True)
    run.start(max_confirmations=1)
    _wait(run, "stopped", 1)
    run = LocalPreparedScreeningRun(destination, local_execution=True)
    with run.open_results() as reader:
        pending = [row["work_key"] for row in reader.work_items(status="pending")]
    if pending != list(_WORK_KEYS[1:]):
        raise ValueError(
            "The reference did not reopen with the two expected pending items"
        )
    run.start()
    _wait(run, "complete", len(_CASE))
    return {"run_id": run.id, "pending_before_resume": pending}


def _inspect_route(run, native_export, expected, route):
    with run.open_results() as reader:
        configuration = reader.configuration
        _check_binding(configuration, _identity(reader.query_bytes), expected, route)
        progress = reader.progress()
        attempts = {step: len(_CASE) for step in ("started", "staged", "committed")}
        if not progress["manifest_work_complete"] or progress["attempts"] != attempts:
            raise ValueError(
                f"{route} did not complete exactly one attempt per conformer"
            )
        rows = [
            (
                row["work_key"],
                row["source_key"],
                row["occurrence_key"],
                row["native_result"]["status"],
                row["ranking_score"],
                row["score_method"],
            )
            for row in reader.results()
        ]
        target = [
            (
                key,
                f"PubChemCID:{cid}",
                f"selected:{index}",
                status,
                score,
                "seeded_hit@1",
            )
            for index, (key, (cid, _, status, score)) in enumerate(
                zip(_WORK_KEYS, _CASE)
            )
        ]
        if rows != target:
            raise ValueError(f"{route} saved work order, identities or outcomes differ")
        receipt = reader.to_jsonl(native_export)
    return configuration, receipt


def _compare(exercise, expected):
    from pharmacophoremt.screening import LocalPreparedScreeningRun
    from pharmacophoremt_results import canonical_json

    with TemporaryDirectory() as temporary:
        folder = Path(temporary)
        panel, panel_receipt = _inspect_route(
            LocalPreparedScreeningRun(exercise / "panel"),
            folder / "panel.jsonl",
            expected,
            "panel",
        )
        reference, _ = _inspect_route(
            LocalPreparedScreeningRun(exercise / "python"),
            folder / "python.jsonl",
            expected,
            "python",
        )
        native_bytes = (folder / "panel.jsonl").read_bytes()
        with (exercise / "panel.jsonl").open("rb") as stream:
            received = stream.read(panel_receipt["bytes"] + 1)
        if received != native_bytes:
            raise ValueError("The panel JSONL differs from its native saved export")
        downloaded = _json(exercise / "panel-receipt.json")
        if (
            not isinstance(downloaded, dict)
            or not isinstance(downloaded.get("path"), str)
            or not downloaded["path"]
        ):
            raise ValueError("The panel receipt lacks an export path")
        if canonical_json(
            dict(downloaded, path=panel_receipt["path"])
        ) != canonical_json(panel_receipt):
            raise ValueError("The panel receipt differs from its native saved receipt")
        if native_bytes != (folder / "python.jsonl").read_bytes():
            raise ValueError("The panel and Python native JSONL exports differ")

    if panel["run_id"] == reference["run_id"]:
        raise ValueError("The panel and Python must have distinct run IDs")
    for key in ("query_sha256", "manifest_sha256", "context"):
        if canonical_json(panel[key]) != canonical_json(reference[key]):
            raise ValueError(f"The panel and Python differ in {key}")
    return {
        "panel_run_id": panel["run_id"],
        "python_run_id": reference["run_id"],
        "query_sha256": panel["query_sha256"],
        "source_manifest_sha256": expected[_MANIFEST]["sha256"],
        "ordered_work_sha256": panel["manifest_sha256"],
        "export_sha256": panel_receipt["sha256"],
        "export_bytes": panel_receipt["bytes"],
        "scores": [score for _, _, _, score in _CASE],
        "committed_attempts_per_run": len(_CASE),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "reference", "compare"))
    parser.add_argument(
        "capsule", type=Path, help="folder with all five prepared files"
    )
    parser.add_argument("exercise", type=Path, help="existing private exercise folder")
    parser.add_argument(
        "--rehearsal",
        action="store_true",
        help="verify the frozen December reproduction",
    )
    args = parser.parse_args(argv)
    try:
        identities = _verify_capsule(args.capsule, args.rehearsal)
        if not args.exercise.is_dir():
            raise ValueError("Choose an existing private exercise folder")
        if args.action == "prepare":
            run = _capture(args.capsule, args.exercise / "panel", identities)
            result = {"panel_run_id": run.id, "panel_directory": str(run.directory)}
        elif args.action == "reference":
            result = _run_reference(args.capsule, args.exercise / "python", identities)
        else:
            result = _compare(args.exercise, identities)
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(
        json.dumps(
            dict(result, capsule="reproduction" if args.rehearsal else "attempt3")
        )
    )


if __name__ == "__main__":
    main()
