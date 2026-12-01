import json
from contextlib import nullcontext

import pytest

from devtools import run_l99a_confirmation as confirmation


def test_interrupted_confirmation_reuses_the_saved_compound(tmp_path, monkeypatch):
    identities = ["first", "interrupted", "last"]
    protocol = {"evaluation": {"wall_seconds_per_compound_per_arm_before_dispatch": 1}}
    cohort = {"compound_ids": identities}
    plan = {"compounds": [{"identity": identity} for identity in identities]}
    monkeypatch.setattr(
        confirmation, "_inputs", lambda _: (protocol, {}, "frozen", {}, [])
    )
    monkeypatch.setattr(
        confirmation,
        "_load",
        lambda *_: {
            "frozen_cohort_sha256": "frozen",
            "tolerance_nm": confirmation._TOLERANCE_NM,
            "development_endpoints": {"passes_development_gate": True},
        },
    )
    monkeypatch.setattr(confirmation, "load_confirmatory_panel", lambda *_: [])
    monkeypatch.setattr(confirmation, "_bind_panel", lambda *_: (cohort.copy(), plan))
    monkeypatch.setattr(confirmation, "_hulls", lambda _: [])
    monkeypatch.setattr(confirmation, "_placed", lambda *_: (None, None))
    monkeypatch.setattr(
        confirmation, "_execution_identity", lambda: {"version": "test"}
    )
    monkeypatch.setattr(confirmation.phmt, "attribution", nullcontext)
    monkeypatch.setattr(
        confirmation,
        "_development_result",
        lambda *args: {"passes_development_gate": list(args[-1]) == identities},
    )

    dispatched = []

    def dispatch(
        _placed, _coordinates, _plan, schedule, _evaluators, _hulls, **options
    ):
        assert options["wall_seconds"] == 1
        identity = schedule["identity"]
        dispatched.append(identity)
        if dispatched == identities[:2]:
            raise KeyboardInterrupt
        return {"static": [identity], "ensemble": [identity]}, {
            "static": len(dispatched) / 10,
            "ensemble": 0.1,
        }

    monkeypatch.setattr(confirmation, "_dispatch_envelope", dispatch)

    output = tmp_path / "run"
    arguments = (None, None, None, None, None, output)
    with pytest.raises(KeyboardInterrupt):
        confirmation.run_confirmation(*arguments)
    ledger = output / "paired.json"
    paused = json.loads(ledger.read_text())
    assert list(paused["compounds"]) == ["first"]
    assert not (output / "report.json").exists()

    report_path = confirmation.run_confirmation(*arguments, resume=True)
    assert dispatched == ["first", "interrupted", "interrupted", "last"]
    finished = json.loads(ledger.read_text())
    assert list(finished["compounds"]) == identities
    assert (
        finished["compound_receipts"]["first"] == paused["compound_receipts"]["first"]
    )
    report = json.loads(report_path.read_text())
    assert report["result"]["passes_confirmation_gate"]
    assert report["wall_seconds_by_compound_and_arm"]["first"]["static"] == 0.1
    attributions = report["attribution_bundle"]["attributions"]
    assert [row["name"] for row in attributions[1:]] == identities
    assert confirmation.run_confirmation(*arguments, resume=True) == report_path
    assert dispatched == ["first", "interrupted", "interrupted", "last"]


def test_resume_refuses_checkpoint_edits_wrong_runtime_and_nonprefix(tmp_path):
    ledger = tmp_path / "paired.json"
    state = {
        "schema": confirmation._CHECKPOINT,
        "cohort_sha256": "frozen",
        "execution": {"version": "original"},
        "compounds": {"second": {"static": [], "ensemble": []}},
        "compound_receipts": {"second": {}},
    }
    confirmation._save_checkpoint(ledger, state)
    with pytest.raises(ValueError, match="different runtime"):
        confirmation._load_checkpoint(
            ledger, "frozen", {"version": "other"}, ["second"]
        )
    with pytest.raises(ValueError, match="ordered prefix"):
        confirmation._load_checkpoint(
            ledger, "frozen", state["execution"], ["first", "second"]
        )
    edited = json.loads(ledger.read_text())
    edited["compounds"]["second"]["static"].append({"status": "matched"})
    ledger.write_text(json.dumps(edited))
    with pytest.raises(ValueError, match="checkpoint checksum differs"):
        confirmation._load_checkpoint(ledger, "frozen", state["execution"], ["second"])


def test_simultaneous_writers_cannot_own_the_same_directory(tmp_path):
    output = tmp_path / "run"
    with confirmation._own_output(output, resume=False):
        with pytest.raises(ValueError, match="already has a writer"):
            with confirmation._own_output(output, resume=True):
                pytest.fail("Acquired a second writer")
    with confirmation._own_output(output, resume=True):
        assert output.is_dir()
