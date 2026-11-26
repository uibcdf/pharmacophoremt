"""Portable evidence for retrospective and leave-one-out placed-pose cohorts."""

import json
from base64 import b64decode, b64encode
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from argdigest import arg_digest

from pharmacophoremt import io
from pharmacophoremt._private.arg_digestion.validation_results import EVIDENCE_CONFIG
from pharmacophoremt._private.molsysmt import detached
from pharmacophoremt_results import canonical_json

FORMAT = "pharmacophoremt.validation-evidence@1"
MAX_BYTES = 4 * 1024**2
_MAX_SNAPSHOT_BYTES = 256 * 1024
_FIELDS = {
    "method",
    "structure_index",
    "chemical_state",
    "ligand_atom_indices",
    "active_count",
    "modeler_kwargs",
    "report",
    "query",
    "prepared",
}


def _digest(raw):
    return sha256(raw).hexdigest()


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _fraction(value):
    return type(value) in (int, float) and 0 <= value <= 1


def _indices(values, minimum, maximum):
    return (
        isinstance(values, list)
        and minimum <= len(values) <= maximum
        and all(type(value) is int and value >= 0 for value in values)
        and len(values) == len(set(values))
    )


def _admit_cohort(record):
    _require(
        isinstance(record, dict) and record.keys() == _FIELDS,
        "Choose a complete validation evidence record.",
    )
    method, groups, active = (
        record["method"],
        record["ligand_atom_indices"],
        record["active_count"],
    )
    index = record["structure_index"]
    _require(
        method in ("retrospective", "loo")
        and type(index) is int
        and index >= 0
        and record["chemical_state"] == "reference"
        and isinstance(record["modeler_kwargs"], dict)
        and isinstance(groups, list)
        and 2 <= len(groups) <= 8
        and all(_indices(group, 1, 64) for group in groups)
        and isinstance(record["prepared"], list)
        and len(record["prepared"]) == len(groups)
        and type(active) is int
        and (
            0 < active < len(groups)
            if method == "retrospective"
            else 3 <= active == len(groups) <= 5
        )
        and (
            record["query"] is not None
            if method == "retrospective"
            else record["query"] is None
        ),
        "The evidence does not describe a supported placed-pose cohort.",
    )
    atoms = [index for group in groups for index in group]
    _require(
        len(atoms) == len(set(atoms)),
        "The original ligand atom groups must be disjoint.",
    )
    return method, groups, active


def _admit_evaluation(result, index, atom_count):
    _require(
        isinstance(result, dict)
        and type(result.get("input_index")) is int
        and result["input_index"] == index,
        "An evaluation has a different input identity.",
    )
    state = result.get("status")
    if state == "failed":
        error = result.get("error")
        _require(
            isinstance(error, dict) and isinstance(error.get("message"), str),
            "A failed evaluation requires its diagnostic.",
        )
    else:
        _require(
            state in ("matched", "not_matched")
            and _fraction(result.get("fit_value"))
            and type(result.get("structure_index")) is int
            and result["structure_index"] == 0
            and result.get("selected_atom_indices") == list(range(atom_count))
            and all(
                isinstance(result.get(key), list)
                for key in (
                    "assignments",
                    "missing_essential_sites",
                    "excluded_volume_clashes",
                )
            ),
            "An evaluation differs from its prepared ligand or placed-pose report.",
        )
    return state


def _admit_report(report, method, groups, active):
    _require(isinstance(report, dict), "Choose a native validation report.")
    if method == "loo":
        rounds = report.get("rounds")
        _require(
            isinstance(rounds, list) and len(rounds) == len(groups),
            "The report requires one round per input.",
        )
        hits = 0
        for index, (row, group) in enumerate(zip(rounds, groups, strict=True)):
            _require(
                isinstance(row, dict)
                and type(row.get("held_out_idx")) is int
                and row["held_out_idx"] == index
                and type(row.get("hit")) is bool
                and {"fit_value", "pharmacophore"} <= row.keys(),
                "A leave-one-out round has a different input identity.",
            )
            if row["pharmacophore"] is None:
                _require(
                    row.get("evaluation") is None
                    and row["fit_value"] is None
                    and not row["hit"],
                    "A round without a hypothesis has no evaluated pose.",
                )
            else:
                evaluation = row.get("evaluation")
                state = _admit_evaluation(evaluation, 0, len(group))
                _require(
                    state != "failed"
                    and row["hit"] == (state == "matched")
                    and row["fit_value"] == evaluation["fit_value"],
                    "The round differs from its evaluated pose.",
                )
            hits += row["hit"]
        _require(
            report.get("n_molecules") == len(groups)
            and report.get("n_retrieved") == hits
            and report.get("loo_recall") == hits / len(groups),
            "Leave-one-out totals differ from the retained rounds.",
        )
        return

    evaluations = report.get("evaluations")
    _require(
        isinstance(evaluations, list) and len(evaluations) == len(groups),
        "The report requires one evaluation per input.",
    )
    valid, failures = [], []
    for index, (row, group) in enumerate(zip(evaluations, groups, strict=True)):
        state = _admit_evaluation(row, index, len(group))
        if state == "failed":
            failures.append(row)
        else:
            valid.append(index)
    labels = [int(index < active) for index in valid]
    _require(
        bool(valid)
        and report.get("score_method") == "checked_pose_coverage@1"
        and report.get("evaluated_indices") == valid
        and report.get("labels") == labels
        and report.get("scores") == [evaluations[index]["fit_value"] for index in valid]
        and all(_fraction(score) for score in report["scores"])
        and report.get("failures") == failures
        and report.get("n_failed") == len(failures)
        and report.get("n_actives") == active
        and report.get("n_decoys") == len(groups) - active
        and report.get("n_evaluated") == len(valid)
        and report.get("n_actives_evaluated") == sum(labels)
        and report.get("n_decoys_evaluated") == len(valid) - sum(labels)
        and all(
            key in report
            and (
                _fraction(report[key])
                if 0 < sum(labels) < len(labels)
                else report[key] is None
            )
            for key in ("AUC", "BEDROC")
        ),
        "The retrospective scores or denominators differ from the retained evaluations.",
    )


def _model_json(model):
    return None if model is None else json.loads(io.as_json(model))


def _write_snapshot(system, path, atom_count):
    import molsysmt as msm

    atoms, structures = msm.get(system, n_atoms=True, n_structures=True)
    _require(
        atoms == atom_count and structures == 1,
        "A prepared ligand must retain its original atoms and one structure.",
    )
    msm.h5msm.write(system, str(path), format_version="1.0")
    with path.open("rb") as stream:
        raw = stream.read(_MAX_SNAPSHOT_BYTES + 1)
    _require(
        0 < len(raw) <= _MAX_SNAPSHOT_BYTES,
        "A prepared ligand exceeds the validation evidence snapshot limit.",
    )
    return {"sha256": _digest(raw), "h5msm": b64encode(raw).decode("ascii")}


def _read_snapshot(document, path, atom_count):
    import molsysmt as msm

    _require(
        isinstance(document, dict)
        and document.keys() == {"h5msm", "sha256"}
        and isinstance(document["h5msm"], str),
        "Choose a prepared ligand snapshot.",
    )
    raw = b64decode(document["h5msm"], validate=True)
    _require(
        0 < len(raw) <= _MAX_SNAPSHOT_BYTES and _digest(raw) == document["sha256"],
        "Prepared ligand bytes differ from their recorded identity.",
    )
    path.write_bytes(raw)
    sizes = msm.h5msm.read_axis_sizes(str(path))
    _require(
        sizes.get(("structures", None, "atom")) == atom_count
        and sizes.get(("structures", None, "structure")) == 1,
        "A prepared ligand differs from its recorded atoms or structure.",
    )
    return msm.h5msm.read(str(path))


@arg_digest(config=EVIDENCE_CONFIG)
def as_evidence_json(record, *, skip_digestion=False):
    """Serialize a placed-pose validation cohort, its native report and snapshots.

    Supply the fields documented in the validation evidence contract.
    The result preserves ordered active/decoy identities and the exact H5MSM
    snapshots. The bounded interchange profile supports up to eight ligands.
    """
    method, groups, active = _admit_cohort(record)
    report = record["report"]
    _require(isinstance(report, dict), "Choose a native validation report.")
    if method == "loo":
        report = {
            **report,
            "rounds": [
                dict(row, pharmacophore=_model_json(row["pharmacophore"]))
                for row in report["rounds"]
            ],
        }
    else:
        report = dict(report)
        for key in ("AUC", "BEDROC"):
            if np.isnan(report[key]):
                report[key] = None
    report = detached(report)
    _admit_report(report, method, groups, active)
    with TemporaryDirectory(prefix="phmt-validation-") as directory:
        prepared = [
            _write_snapshot(system, Path(directory) / f"{index}.h5msm", len(group))
            for index, (system, group) in enumerate(
                zip(record["prepared"], groups, strict=True)
            )
        ]
    body = detached(
        {
            **record,
            "query": _model_json(record["query"]),
            "report": report,
            "prepared": prepared,
        }
    )
    receipt = canonical_json(
        dict(
            format=FORMAT,
            sha256=_digest(canonical_json(body).encode("utf-8")),
            body=body,
        )
    )
    _require(
        len(receipt.encode("utf-8")) <= MAX_BYTES,
        "Validation evidence exceeds the 4 MiB limit.",
    )
    return receipt


@arg_digest(config=EVIDENCE_CONFIG)
def from_evidence_json(text, *, skip_digestion=False):
    """Verify and open detached validation evidence as native models and molecules.

    The body and snapshot digests are integrity checks. Original atom indices
    identify records inside the captured source, and remain descriptive in any
    separate receiving scene.
    """
    _require(
        isinstance(text, str) and len(text.encode("utf-8")) <= MAX_BYTES,
        "Choose validation evidence JSON up to 4 MiB.",
    )
    document = json.loads(text)
    _require(
        isinstance(document, dict)
        and document.keys() == {"format", "sha256", "body"}
        and document["format"] == FORMAT,
        "Choose a supported validation evidence document.",
    )
    body = document["body"]
    _require(
        _digest(canonical_json(body).encode("utf-8")) == document["sha256"],
        "Validation evidence differs from its recorded identity.",
    )
    method, groups, active = _admit_cohort(body)
    report = body["report"]
    _admit_report(report, method, groups, active)
    if method == "loo":
        for row in report["rounds"]:
            if row["pharmacophore"] is not None:
                row["pharmacophore"] = io.from_json(
                    canonical_json(row["pharmacophore"])
                )
    else:
        body["query"] = io.from_json(canonical_json(body["query"]))
        for key in ("labels", "evaluated_indices", "scores"):
            report[key] = np.asarray(
                report[key], dtype=float if key == "scores" else int
            )
        for key in ("AUC", "BEDROC"):
            if report[key] is None:
                report[key] = float("nan")
    with TemporaryDirectory(prefix="phmt-validation-") as directory:
        body["prepared"] = [
            _read_snapshot(snapshot, Path(directory) / f"{index}.h5msm", len(group))
            for index, (snapshot, group) in enumerate(
                zip(body["prepared"], groups, strict=True)
            )
        ]
    return body
