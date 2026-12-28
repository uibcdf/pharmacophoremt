"""Controls for the frozen 181L benzene endpoint and its denominators."""

import csv
from copy import deepcopy
from pathlib import Path

import pytest

from devtools import annotate_181l_poses as annotation
from devtools import check_181l_pose_geometry as control
from devtools import compare_181l_filter as study
from pharmacophoremt import pyunitwizard as puw


def _pose(rank, status, recovered, job="one"):
    return dict(
        job_id=job,
        ligand="benzene",
        native_rank=rank,
        status=status,
        recovered=recovered,
        reason="no_saved_geometry_binding" if status == "unassessed" else None,
    )


@pytest.mark.parametrize(
    "first,second,expected",
    [
        (True, True, "retained"),
        (False, True, "gained"),
        (True, False, "lost"),
        (False, False, "neither"),
    ],
)
def test_first_passing_pose_wins_regardless_of_later_recovery(first, second, expected):
    job = [
        _pose(1, "not_matched", first),
        _pose(2, "matched", second),
        _pose(3, "matched", True),
    ]
    assert study._compare_job(job) == (expected, 2)


def test_unresolved_job_keeps_native_baseline_and_is_not_an_abstention():
    rows = [
        _pose(1, "matched", True),
        _pose(2, "unassessed", False),
        _pose(1, "not_matched", True, "two"),
        _pose(1, "not_matched", False, "three"),
    ]
    result = study._compare(rows)
    assert result["jobs"] == 3
    assert result["native_first_recovered"] == 2
    assert result["complete_jobs"] == 2
    assert result["filtered_recovered"] == 0
    assert result["paired_outcomes"] == {
        "retained": 0,
        "gained": 0,
        "unresolved": 1,
        "lost": 1,
        "neither": 1,
    }
    assert result["first_match"] == {"abstained": 2}
    assert all(r["first_match_rank"] is None for r in rows)
    assert rows[0]["job_outcome"] == "unresolved"
    assert rows[1]["reason"] == "no_saved_geometry_binding"
    assert study._compare(rows[:2])["filtered_recovered"] is None


def test_never_skip_unknown_status_unexplained_gap_or_changed_identity():
    first = _pose(1, "matched", True)
    second = _pose(2, "unassessed", False)
    for change in (
        {"native_rank": 1},
        {"job_id": "other"},
        {"ligand": "p-xylene"},
        {"status": "failed"},
        {"reason": ""},
    ):
        with pytest.raises(ValueError):
            study._compare_job([first, dict(second, **change)])


def _unmapped():
    return dict(
        job=dict(
            id="one",
            ligand="benzene",
            occurrence_id="A",
            block="B",
            arms=["ensemble"],
            seed=1,
        ),
        original_pose=dict(
            pose_id="pose_1",
            rank=1,
            scores={"vina": -5},
            metadata={"score_definitions": {"vina": {"unit": "kilocalorie / mole"}}},
        ),
        benzene_recovery={"unit": "angstrom", "rmsd": 2.5, "recovered": True},
        entry=None,
        annotation=None,
        reason="outside_named_entries",
    )


def test_inclusive_recovery_and_immutable_native_scores_and_order():
    original = _unmapped()
    assert study._benzene_rows([original], [original])[0]["recovered"]
    modified = deepcopy(original)
    modified["original_pose"]["scores"]["vina"] = -6
    with pytest.raises(ValueError, match="Native pose"):
        study._benzene_rows([original], [modified])
    with pytest.raises(ValueError):
        study._benzene_rows([original], [])
    original["benzene_recovery"]["rmsd"] = 2.50001
    with pytest.raises(ValueError, match="symmetry"):
        study._benzene_rows([original], [original])


def test_previously_mapped_decisions_must_be_reproduced():
    old = dict(
        _unmapped(),
        entry="named",
        reason=None,
        annotation={"decision": {"status": "matched"}},
    )
    changed = dict(old, entry="one", annotation={"decision": {"status": "not_matched"}})
    with pytest.raises(ValueError, match="prior decision"):
        study._benzene_rows([old], [changed])


def test_ensemble_reader_receives_the_application_length(monkeypatch, tmp_path):
    class ReaderReached(Exception):
        pass

    def reader(*args, **kwargs):
        assert puw.configure.report()["standard_units"] == units
        raise ReaderReached

    monkeypatch.setattr(
        annotation, "_verified_asset", lambda *args: annotation._RECEIPT
    )
    monkeypatch.setattr(annotation.bmt, "read_site_ensemble", reader)
    with puw.context(standard_units=["angstrom", "fs"]):
        units = puw.configure.report()["standard_units"]
        with pytest.raises(ReaderReached):
            annotation._queries(tmp_path, {})


def test_detached_report_must_agree_with_binding_and_decision():
    decision = dict(
        status="matched",
        fit_value=1.0,
        missing_essential_sites=[],
        excluded_volume_clashes=[],
    )
    binding = dict(
        pose_index=1,
        pose_id="p2",
        receptor_state_id="r",
        partner_state_id="l",
        atom_indices=[10, 11],
        chemical_state_index=0,
        structure_index=1,
    )
    case = dict(
        job={"occurrence_id": "r"},
        original_pose={"partner_state_id": "l"},
        annotation=dict(binding=binding, decision=decision),
        pose_index=1,
    )
    report = dict(
        decision,
        pose_id="p2",
        selected_atom_indices=[10, 11],
        chemical_state=0,
        structure_index=1,
    )
    control._check_report(case, report)
    for change in (
        {"status": "not_matched"},
        {"structure_index": 0},
        {"selected_atom_indices": [11, 10]},
    ):
        with pytest.raises(ValueError, match="native report"):
            control._check_report(case, dict(report, **change))


def test_published_filter_table_preserves_order_geometry_and_paired_counts():
    evidence = Path(__file__).resolve().parents[3] / "devguide/evidence"
    with (evidence / "181l_annotations_20261227.csv").open() as stream:
        baseline = [r for r in csv.DictReader(stream) if r["ligand"] == "benzene"]
    with (evidence / "181l_benzene_filter_20261227.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 29
    jobs = {}
    for old, row in zip(baseline, rows, strict=True):
        for key in (
            "job_id",
            "pose_id",
            "native_rank",
            "ligand",
            "occurrence_id",
            "block",
            "arms",
            "seed",
            "vina_kcal_mol",
            "benzene_symmetry_rmsd_angstrom",
        ):
            assert old[key] == row[key]
        assert row["entry"] == row["job_id"] and not row["reason"]
        assert int(row["structure_index"]) == int(row["native_rank"]) - 1
        recovered = float(row["benzene_symmetry_rmsd_angstrom"]) <= 2.5
        centered = float(row["center_distance_nm"]) <= 0.40
        assert row["recovered"] == str(recovered)
        assert row["exclusion_clashes"] == "0"
        assert (row["status"] == "matched") == (
            centered and float(row["axis_angle_deg"]) <= 30
        )
        assert centered == recovered == (row["status"] == "matched")
        jobs.setdefault(row["job_id"], []).append(row)
    assert len(jobs) == 14
    assert sum(row["status"] == "matched" for row in rows) == 24
    for job_id, poses in jobs.items():
        first = next((r["native_rank"] for r in poses if r["status"] == "matched"), "")
        assert first == ("" if job_id == "benzene-r2-s17" else "1")
        for row in poses:
            assert row["first_match_rank"] == first
            assert row["job_outcome"] == ("retained" if first else "neither")
