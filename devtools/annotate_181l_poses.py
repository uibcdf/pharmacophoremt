"""Annotate the frozen BindingMT 181L comparison in place, without a docking backend.

Use the comparison directory from BindingMT and the received 0.1 cohort
directory from PharmacophoreMT. See devguide/receptor_ensemble_screening.md.
"""

import argparse
import json
from collections import Counter
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import ackredit
import bindingmt as bmt
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools.check_181l_pose_geometry import _verify
from devtools.receive_181l_site_pilot import _json, _nm, _require, _sha256
from devtools.run_l99a_screen import _load_evaluators, _verified_asset
from pharmacophoremt import pyunitwizard as puw

_RECEIPT = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/receptor_ensemble_bindingmt_01_receiving_20261130.json"
)
_ARCHIVE = "dca79ba19939147e63fd2bd8f455429d0f1ce1a7bb49a37639e6dec90d16c42b"
_STUDY = "44b295ff8915f9b89f3464017fb16a0decc2917b59be01cdd155db21a3bf50b2"
_ADMISSION = "d0662d7f801ac76230653c60b287c06cd3cfbc4e6cc69dcb0f4eea50fac66403"
_READBACK = "6273aed281520deed241978e59531a3e59a987df54cfd3bd22de3e3bc15086b5"


def _queries(folder, admission):
    receipt = _json(_RECEIPT)
    cohort = _json(_verified_asset(folder, "cohort.json", receipt["cohort_sha256"]))
    root = folder / "181l-site-ensemble-0.1"
    data = bmt.read_site_ensemble(
        root / "ensemble.json",
        manifest_sha256=receipt["manifest_sha256"],
        experimental=True,
    )
    members = {item["id"]: item for item in data["members"]}
    _require(
        set(members) == set(admission["occurrence_admission"])
        and data["reference_occurrence_id"] == cohort["reference_occurrence_id"],
        "Different 181L receptor ensemble",
    )
    evaluators = _load_evaluators(
        cohort, {"ensemble_size": 4, "static_query_slot": 0}, root
    )
    queries = {}
    for row, evaluator in zip(cohort["query_slots"], evaluators, strict=True):
        member = row["receptor_occurrence"]
        key = member["id"]
        occurrence = data["occurrences"][key]
        mapping = admission["occurrence_admission"][key]
        _require(
            member == members[key]
            and mapping["occurrence_id"] == key
            and mapping["carrier_sha256"] == occurrence["files"]["receptor.h5msm"]
            and mapping["archive_structure_index"] == row["structure_index"]
            and occurrence["ordered_site_atom_indices"]
            == [pair[0] for pair in mapping["site_source_and_written_indices"]],
            "Query does not belong to the registered receptor occurrence",
        )
        queries[key] = row, _json(root / row["query_file"]), evaluator
    return queries


def _check_site(pairs, retained, xyz, query):
    source, written = zip(*pairs, strict=True)
    _require(
        len(set(written)) == len(set(source)) == len(pairs) == 35
        and min(written) >= 0
        and max(written) < len(retained)
        and [retained[i] for i in written] == list(source),
        "Receptor site atom map changed",
    )
    centers = [sphere["shape"]["center"] for sphere in query["interaction_sites"][1:]]
    np.testing.assert_allclose(xyz[list(written)], centers, rtol=0, atol=1e-13)


def _chemistry(system, indices, state, ligand):
    # These two frozen preparations have exactly one ring, and only
    # para-xylene has two additional carbons at C1 and C4.
    expected = [f"C{i}" for i in range(1, 7)]
    if ligand == "p-xylene":
        expected.extend(["C1'", "C4'"])
    names, elements, charges, aromatic, neighbors = msm.get(
        system,
        element="atom",
        selection=indices,
        chemical_state=state,
        get_missing_bonds=False,
        atom_name=True,
        atom_type=True,
        formal_charge=True,
        atom_is_aromatic=True,
        bonded_atoms=True,
    )
    _require(
        list(names) == expected
        and list(elements) == ["C"] * len(expected)
        and list(charges) == [0] * len(expected)
        and list(aromatic) == [i < 6 for i in range(len(expected))],
        "Bound ligand atom identity, charge or aromaticity changed",
    )
    graph = [{indices[(i - 1) % 6], indices[(i + 1) % 6]} for i in range(6)]
    if ligand == "p-xylene":
        graph[0].add(indices[6])
        graph[3].add(indices[7])
        graph.extend([{indices[0]}, {indices[3]}])
    _require(
        [set(row) for row in neighbors] == graph, "Bound ligand connectivity changed"
    )


def _evaluate(job, result, system, binding, admission, query_info):
    key = job["occurrence_id"]
    pose = result["poses"][binding["pose_index"]]
    indices = binding["atom_indices"]
    structure, state = binding["structure_index"], binding["chemical_state_index"]
    row, query, evaluator = query_info
    receptor = result["problem_info"]["receptor"]["value"]["metadata"]
    mapping = admission["occurrence_admission"][key]
    _require(
        binding["verified_scope"] == "ligand"
        and binding["pose_id"] == pose["pose_id"]
        and binding["receptor_state_id"] == key == row["receptor_occurrence"]["id"]
        and binding["partner_state_id"] == pose["partner_state_id"]
        and state == mapping["chemical_state_index"]
        and structure == binding["pose_index"]
        and indices
        == [
            mapping["prepared_receptor_atoms"] + i
            for i in pose["metadata"]["prepared_atom_indices"]
        ]
        and len(set(indices)) == len(indices) == len(pose["coordinates"]["value"]),
        "Unexpected pose binding",
    )

    def coordinates():
        return _nm(msm.get(system, structure_indices=[structure], coordinates=True))[
            0
        ].copy()

    before = coordinates()
    _check_site(
        mapping["site_source_and_written_indices"],
        receptor["retained_atom_indices"],
        before,
        query,
    )
    _chemistry(system, indices, state, job["ligand"])
    point = pose["coordinates"]
    np.testing.assert_allclose(
        before[indices],
        _nm(puw.quantity(point["value"], point["unit"])),
        rtol=0,
        atol=1e-13,
    )
    native = evaluator.evaluate(
        system,
        selection=indices,
        structure_index=structure,
        chemical_state=state,
        pose_id=pose["pose_id"],
    )
    np.testing.assert_array_equal(before, coordinates())
    _require(
        native["pose_id"] == binding["pose_id"]
        and native["structure_index"] == structure
        and native["chemical_state"] == state
        and native["selected_atom_indices"] == indices,
        "Evaluator used a different pose",
    )
    decision = _verify(query, pose, binding, native)
    return dict(
        binding=binding, query_sha256=row["query_sha256"], decision=decision
    ), native


def _row(job, index, pose, assessment, ligand, entry):
    identity = pose["pose_id"]
    meta = pose["metadata"]
    _require(
        pose["partner_state_id"] == ligand["state_id"]
        and pose["receptor_state_id"] == job["occurrence_id"]
        and meta["prepared_atom_indices"] == ligand["written_atom_indices"]
        and assessment["scores"][index]
        == {"pose_id": identity, "rank": pose["rank"], "native_scores": pose["scores"]},
        "Original state, mapped order, rank or score changed",
    )
    recovery = None
    if job["ligand"] == "benzene":
        evaluation = assessment["evaluation"]
        corrected = evaluation["symmetry_evaluation"]["poses"][index]
        _require(
            corrected["pose_id"] == identity
            and corrected["rank"] == pose["rank"]
            and evaluation["criterion"]["unit"] == "angstrom",
            "Unexpected recovery record",
        )
        recovery = dict(corrected, unit="angstrom")
    else:
        _require(assessment["recovery"] is None, "Unexpected para-xylene endpoint")
    return dict(
        job=job,
        pose_index=index,
        entry=entry,
        original_pose=pose,
        source_atom_indices=ligand["source_atom_indices"],
        benzene_recovery=recovery,
        annotation=None,
        reason="outside_named_entries"
        if entry is None
        else "no_saved_geometry_binding",
    )


def _annotate(study, entry, expected, job, result, admission, query, rows, reports):
    saved = study.read_docking_result(entry=entry)
    _require(saved.to_dict() == result, "Named result differs from native job")
    bindings = study.verify_pose_bindings(entry=entry)
    _require(
        len(bindings) == expected["mapped_poses"]
        and len(rows) == expected["original_poses"],
        "Unexpected number of geometry bindings or poses",
    )
    system = study.read_molecular_system(entry=entry)
    for binding in bindings:
        index = binding["pose_index"]
        _require(
            0 <= index < len(rows) and rows[index]["annotation"] is None,
            "Repeated or invalid binding",
        )
        annotation, native = _evaluate(job, result, system, binding, admission, query)
        rows[index].update(annotation=annotation, reason=None)
        reports.append(dict(job_id=job["id"], native_result=native))


def _native_jobs(study, work, admission, entries):
    for role in ("prescription", "ledger", "native_runs"):
        study.extract_asset(role, work / role)
    plan, ledger = _json(work / "prescription"), _json(work / "ledger")
    jobs = plan["jobs_in_execution_order"]
    by_job = {item["job_id"]: name for name, item in entries.items()}
    _require(
        _sha256(work / "prescription")
        == admission["prescription_sha256"]
        == ledger["prescription_sha256"]
        and entries == ledger["named_entries"]
        and set(study.entry_names) == set(entries)
        and len(by_job) == len(entries) == 4
        and len({j["id"] for j in jobs}) == len(jobs) == 28,
        "Different registered study or incomplete inventory",
    )
    with ZipFile(work / "native_runs") as archive:
        for job, declared in zip(jobs, ledger["jobs"], strict=True):
            key, occurrence = job["id"], job["occurrence_id"]
            raw = archive.read(f"jobs/{key}.json")
            record = json.loads(raw)
            result = record["result"]
            captured = result["provenance"]["backend_artifacts"]
            ligand = admission["ligands"][job["ligand"]]
            receptor = admission["occurrence_admission"][occurrence]
            _require(
                sha256(raw).hexdigest() == declared["source_sha256"]
                and job
                == declared["job"]
                == record["job"]
                == result["problem_info"]["metadata"]["registered_job"]
                and captured["receptor"]["sha256"] == receptor["pdbqt_sha256"]
                and captured["partner"]["sha256"] == ligand["pdbqt_sha256"],
                "Different native job or submitted files",
            )
            bmt.verify_captured_inputs(captured)
            yield job, result, ledger["evaluations"][key], by_job.get(key)


def _inventory(study, work, admission, entries, queries, benzene):
    all_rows, reports = [], []
    requested = []
    for job, result, assessment, entry in _native_jobs(study, work, admission, entries):
        source = study
        expected = entries.get(entry)
        if benzene is not None and job["ligand"] == "benzene":
            source, entry = benzene, job["id"]
            requested.append(entry)
            count = len(result["poses"])
            expected = {"original_poses": count, "mapped_poses": count}
        ligand = admission["ligands"][job["ligand"]]
        rows = [
            _row(job, i, pose, assessment, ligand, entry)
            for i, pose in enumerate(result["poses"])
        ]
        if entry is not None:
            _annotate(
                source,
                entry,
                expected,
                job,
                result,
                admission,
                queries[job["occurrence_id"]],
                rows,
                reports,
            )
        all_rows.extend(rows)
    if benzene is not None:
        _require(
            len(requested) == 14 and list(benzene.entry_names) == requested,
            "Expected every original benzene job in order",
        )
    return all_rows, reports


def _summary(rows):
    seen = set()
    counts = Counter()
    for row in rows:
        key = row["job"]["id"], row["original_pose"]["pose_id"]
        _require(key not in seen, "Duplicate job and pose identity")
        seen.add(key)
        annotation = row["annotation"]
        if annotation is None:
            reason = (
                "outside_named_entries"
                if row["entry"] is None
                else "no_saved_geometry_binding"
            )
            _require(row["reason"] == reason, "Missing an explicit unassessed reason")
            counts[reason] += 1
        else:
            _require(
                row["entry"] is not None and row["reason"] is None,
                "Unexpected annotation",
            )
            counts[annotation["decision"]["status"]] += 1
    return dict(counts)


def _original(source, work):
    packed = _verified_asset(source, "comparison-study.zip", _ARCHIVE)
    admission = _json(_verified_asset(source, "preflight-receipt.json", _ADMISSION))
    entries = _json(_verified_asset(source, "readback.json", _READBACK))[
        "verified_named_entries"
    ]
    path = work / "study.h5bdm"
    with ZipFile(packed) as archive, path.open("xb") as target:
        with archive.open("study.h5bdm") as stream:
            copyfileobj(stream, target)
    _require(_sha256(path) == _STUDY, "Study checksum changed")
    return path, admission, entries


def _run(source, cohort, output, unit, benzene_study=None):
    extended = benzene_study is not None
    digest = _sha256(benzene_study) if extended else None
    with (
        TemporaryDirectory() as directory,
        ackredit.session("181L pose annotation"),
        ackredit.capture("Saved poses") as credits,
    ):
        work = Path(directory)
        path, admission, entries = _original(source, work)
        queries = _queries(cohort, admission)
        with (
            bmt.h5bdm.read(path) as study,
            bmt.h5bdm.read(benzene_study) if extended else nullcontext() as benzene,
            phmt.attribution(),
        ):
            rows, reports = _inventory(
                study, work, admission, entries, queries, benzene
            )
        _require(
            _sha256(path) == _STUDY
            and (not extended or _sha256(benzene_study) == digest),
            "Study changed during annotation",
        )
    counts = _summary(rows)
    _require(
        len(rows) == 70
        and len(reports) == (36 if extended else 9)
        and counts["outside_named_entries"] == (34 if extended else 57)
        and counts.get("no_saved_geometry_binding", 0) == (0 if extended else 4),
        "Unexpected coverage",
    )
    summary = dict(
        study_sha256=_STUDY,
        application_length=unit,
        counts=counts,
        software=dict(
            bindingmt=bmt.__version__,
            molsysmt=msm.__version__,
            pharmacophoremt=phmt.__version__,
        ),
    )
    if extended:
        summary["benzene_study_sha256"] = digest
    output.mkdir()
    for name, records in [("ledger", rows), ("native", reports)]:
        with (output / f"{name}.jsonl").open("x", encoding="utf-8") as stream:
            for record in records:
                stream.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")
    (output / "attribution.json").write_text(credits.attribution.to_json() + "\n")
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", type=Path, help="BindingMT docking_comparison_2026-12-03"
    )
    parser.add_argument("cohort", type=Path, help="Received 181L 0.1 cohort directory")
    parser.add_argument("output", type=Path, help="New evidence directory")
    parser.add_argument("--unit", choices=["nm", "angstrom"], default="nm")
    parser.add_argument("--benzene-study", type=Path, help="Verified 14-job companion")
    args = parser.parse_args()
    with puw.context(standard_units=[args.unit, "ps"]):
        _run(args.source, args.cohort, args.output, args.unit, args.benzene_study)


if __name__ == "__main__":
    main()
