import json
from collections import Counter

import pytest

from devtools import feature_reuse_campaign as campaign
from devtools import feature_reuse_pilot as pilot


@pytest.fixture
def fixed(tmp_path):
    raw = pilot._PLAN.read_bytes()
    plan = json.loads(raw)
    verified = [
        {"cid": row["cid"], **row["snapshot"]} for row in plan["source_records"]
    ]
    (tmp_path / "arms").mkdir()
    return tmp_path, plan, raw, verified


def _duration(value):
    return {"wall_ns": value, "cpu_ns": value}


def _native(plan, raw, verified, case, arm, pid):
    fresh = arm == "fresh"
    return {
        "schema": pilot._ARM_SCHEMA,
        "binding": pilot._binding(plan, raw, verified, pair=case),
        "arm": arm,
        "pid": pid,
        "runtime": {"test": "fixed"},
        "outer_source_extractions": len(case["queries"]) if fresh else 1,
        "references": {},
        "queries": [
            {
                **request,
                "native": {
                    "proposals": {"complete": True, "correspondences": []},
                    "placement_report": {
                        "complete": True,
                        "n_fits": 0,
                        "accepted_placements": [],
                    },
                    "native_evaluations": [],
                },
            }
            for request in case["queries"]
        ],
        "timing": {
            "preparation": {key: _duration(100) for key in pilot._PREPARATION},
            "inventory_build": None if fresh else _duration(3),
            "queries": [
                {
                    "key": row["key"],
                    "native": _duration(10),
                    "extraction": _duration(3) if fresh else None,
                }
                for row in case["queries"]
            ],
        },
    }


def _run(fixed, verification=True, *, outcomes=None, admit=lambda: None):
    output, plan, raw, verified = fixed
    cases = campaign._cases(plan, verification)
    manifest = {
        "schema": campaign._MANIFEST_SCHEMA,
        "scope": "verification" if verification else "schedule",
        "plan_sha256": campaign._sha(raw),
        "cases": cases,
        "runtime": {"source": "a" * 40},
        "inputs": verified,
    }
    (output / "campaign.lock").touch()
    campaign._save(output / "manifest.json", manifest)
    by_key = {case["pair_key"]: case for case in cases}
    launched = []

    def launch(slot, path):
        launched.append((slot["pair_key"], slot["arm"]))
        status = (outcomes or {}).get(int(path.name), "completed")
        if status in ("completed", "different"):
            record = _native(
                plan,
                raw,
                verified,
                by_key[slot["pair_key"]],
                slot["arm"],
                int(path.name) + 1,
            )
            if status == "different":
                record["queries"][0]["native"]["proposals"]["complete"] = False
                status = "completed"
            campaign._save(path / f"{slot['arm']}.json", record)
        return {"status": status, "exit": 0 if status == "completed" else 2}, False

    def execute(limit=None):
        report, suspended = campaign._execute(
            output, manifest, cases, plan, raw, verified, launch, limit, admit=admit
        )
        assert suspended is False
        return report

    return execute, launched, cases


def test_resume_skips_saved_arm_and_preserves_declared_order(fixed):
    execute, launched, cases = _run(fixed)
    output = fixed[0]
    partial = execute(1)
    assert partial["arm_outcomes"] == {"completed": 1, "pending": 3}
    assert partial["pair_outcomes"] == {"incomplete": 1, "pending": 1}
    first_dir = output / "arms/000"
    saved = {path.name: path.read_bytes() for path in first_dir.iterdir()}
    report = execute()
    assert report["pair_outcomes"] == {"equivalent": 2}
    assert launched == [
        (case["pair_key"], arm) for case in cases for arm in case["arm_order"]
    ]
    assert [arm for _, arm in launched] == ["fresh", "reused", "reused", "fresh"]
    assert {path.name: path.read_bytes() for path in first_dir.iterdir()} == saved
    assert all(
        row["comparison"]["timing"]["included_in_schedule"] is False
        for row in report["pairs"]
    )
    prior_report = (output / "report.json").read_bytes()
    execute()
    assert len(launched) == 4 and (output / "report.json").read_bytes() == prior_report


def test_offline_full_denominators_and_balanced_strata(fixed):
    execute, launched, cases = _run(fixed, verification=False)
    report = execute()
    assert (
        report["planned_pairs"],
        report["planned_arms"],
        report["started_arms"],
    ) == (
        48,
        96,
        96,
    )
    assert report["pair_outcomes"] == {"equivalent": 48}
    assert launched == [
        (case["pair_key"], arm) for case in cases for arm in case["arm_order"]
    ]
    assert len(report["strata"]) == 12
    for row in report["strata"]:
        assert row["planned_pairs"] == 4 and row["outcomes"] == {"equivalent": 4}
        assert Counter(
            tuple(sample["arm_order"]) for sample in row["equivalent_samples"]
        ) == {
            ("fresh", "reused"): 2,
            ("reused", "fresh"): 2,
        }
    empty = report["pairs"][0]["comparison"]
    assert empty["queries"][0]["checked_poses"] == []
    assert empty["timing"]["included_in_schedule"] is True


@pytest.mark.parametrize("filename", ["fresh.json", "terminal.json"])
def test_resume_refuses_changed_saved_arm_before_starting_more_work(fixed, filename):
    execute, launched, _ = _run(fixed)
    execute(1)
    path = fixed[0] / "arms/000" / filename
    edited = campaign._read(path)
    edited["changed"] = True
    campaign._save(path, edited)
    with pytest.raises(ValueError, match="changed"):
        execute()
    assert len(launched) == 1


def test_abandoned_and_failed_arms_keep_the_pair_denominator(fixed):
    execute, launched, cases = _run(fixed, outcomes={1: "timed_out"})
    first = fixed[0] / "arms/000"
    first.mkdir()
    campaign._save(first / "started.json", {"slot": campaign._slots(cases)[0]})
    (first / "process.log").write_text("partial output")
    report = execute()
    assert launched[0] == (cases[0]["pair_key"], "reused") and len(launched) == 3
    assert report["arm_outcomes"] == {
        "interrupted": 1,
        "timed_out": 1,
        "completed": 2,
        "pending": 0,
    }
    assert report["pair_outcomes"] == {"incomplete": 1, "equivalent": 1}
    assert report["strata"][0]["planned_pairs"] == 2
    assert len(report["strata"][0]["equivalent_samples"]) == 1
    assert (first / "process.log").read_text() == "partial output"


def test_admission_failure_leaves_all_arms_pending(fixed):
    def unavailable():
        raise RuntimeError("deferred")

    execute, launched, _ = _run(fixed, admit=unavailable)
    with pytest.raises(RuntimeError, match="deferred"):
        execute()
    report = campaign._read(fixed[0] / "report.json")
    assert report["pair_outcomes"] == {"pending": 2}
    assert report["arm_outcomes"] == {"pending": 4} and not launched


def test_different_native_evidence_excludes_pair_from_timing(fixed):
    execute, _, cases = _run(fixed, outcomes={0: "different"})
    report = execute()
    assert report["pair_outcomes"] == {"ineligible": 1, "equivalent": 1}
    assert "comparison" not in report["pairs"][0]
    samples = report["strata"][0]["equivalent_samples"]
    assert [row["pair_key"] for row in samples] == [cases[1]["pair_key"]]


def test_second_writer_is_refused(tmp_path):
    with campaign._campaign_lock(tmp_path, writable=True):
        with pytest.raises(ValueError, match="already has a writer"):
            with campaign._campaign_lock(tmp_path, writable=True):
                pytest.fail("a second writer acquired the campaign lock")


@pytest.mark.parametrize("saved_state", ["current", "outdated", "missing"])
def test_inspect_reconstructs_report_without_execution_or_writes(
    fixed, monkeypatch, capsys, saved_state
):
    execute, _, _ = _run(fixed)
    output = fixed[0]
    saved = output / "report.json"
    execute(1)
    partial = saved.read_bytes()
    execute()
    if saved_state == "outdated":
        saved.write_bytes(partial)
    elif saved_state == "missing":
        saved.unlink()
    before = {
        path.relative_to(output): path.read_bytes()
        for path in output.rglob("*")
        if path.is_file()
    }

    def refuse_execution(*args, **kwargs):
        pytest.fail("Read-only review should not enter scientific or execution setup")

    for name in ("verify_inputs", "_managed_scope", "_runtime", "_launch", "_save"):
        monkeypatch.setattr(campaign, name, refuse_execution)
    capsys.readouterr()
    assert campaign.main(["--inspect", str(output)]) == 0
    review = json.loads(capsys.readouterr().out)
    assert review["saved_report"] == saved_state
    assert review["pair_outcomes"] == {"equivalent": 2}
    assert review["arm_outcomes"] == {"completed": 4, "pending": 0}
    assert review["strata"][0]["work_totals_ns"]["fresh_minus_reused"]["wall_ns"] == {
        "min": 3,
        "median": 3,
        "max": 3,
    }
    after = {
        path.relative_to(output): path.read_bytes()
        for path in output.rglob("*")
        if path.is_file()
    }
    assert after == before


def test_inspect_rejects_changed_arm_and_active_writer(fixed):
    execute, _, _ = _run(fixed)
    execute(1)
    output = fixed[0]
    with campaign._campaign_lock(output, writable=True):
        with pytest.raises(ValueError, match="already has a writer"):
            campaign._inspect(output)
    raw = output / "arms/000/fresh.json"
    raw.write_bytes(raw.read_bytes() + b" ")
    with pytest.raises(ValueError, match="Saved native arm changed"):
        campaign._inspect(output)
