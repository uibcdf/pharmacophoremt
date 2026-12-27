"""Offline controls for removing CDK2 donor priority."""

from hashlib import sha256

import numpy as np
import pytest

from devtools import compare_cdk2_contact_priority as study
from pharmacophoremt import pyunitwizard as puw


def _row(common=(3, 7), other=(0, 5, 6), fallback=(1, 4)):
    common, other, fallback = map(list, (common, other, fallback))
    distances = np.ones(96)
    # A vetoed primary at 2 is farthest away. 4 and 6 tie exactly.
    distances[:8] = [3.0, 3.000001, 9.0, 1.8, 4.0, 2.5, 4.0, 2.8]
    return {
        "minimum": study.cdk._record(distances, "minimum"),
        "methods": {
            "shared": study.ties._rank(
                [("common", common), ("other", other), ("fallback", fallback)],
                distances,
            ),
            "either": study.ties._rank(
                [("contact", sorted(common + other)), ("fallback", fallback)],
                distances,
            ),
        },
    }


def test_removing_priority_preserves_eligibility_and_unrounded_separation():
    with puw.context(standard_units=["pm", "fs"]):
        row = study._select_file(_row())
    assert row["groups"] == {"common": [3, 7], "other": [0, 5, 6], "fallback": [1, 4]}
    assert row["cases"]["file"]["orders"]["none"] == [0, 1, 3, 4, 5, 6, 7]
    case = row["cases"]["separation"]
    assert case["orders"] == {
        "none": [4, 6, 1, 0, 7, 5, 3],
        "shared": [7, 3, 6, 0, 5, 4, 1],
        "either": [6, 0, 7, 5, 3, 4, 1],
    }
    assert case["choices"]["none"] == {"1": [4], "5": [4, 6, 1, 0, 7]}


def test_count_and_coverage_can_stay_fixed_while_recovered_indices_change():
    row = _row()
    case = study._select_file(row)["cases"]["file"]
    errors = np.full(96, 2.000001)
    errors[[1, 3, 6]] = 2.0
    saved = {
        name: study.prior._recovery(method, errors)
        for name, method in row["methods"].items()
    }
    result = study._evaluate(case, errors, saved, "file")
    assert result["changes"]["shared"]["5"] == {
        "gained": [1],
        "lost": [6],
        "coverage_delta": 0,
        "incoming": [1, 4],
        "outgoing": [7, 6],
    }
    assert result["changes"]["shared"]["1"]["coverage_delta"] == -1
    assert result["changes"]["either"]["1"]["coverage_delta"] == 0
    assert result["methods"]["none"]["first_recovery_rank"] == 2
    saved["either"]["file"]["first_recovery_rank"] = 42
    with pytest.raises(ValueError, match="Changed either recovery"):
        study._evaluate(case, errors, saved, "file")


def test_fallback_can_restore_coverage_without_changing_the_pool():
    row = _row()
    case = study._select_file(row)["cases"]["separation"]
    errors = np.full(96, 2.000001)
    errors[[2, 4]] = 1.75
    saved = {
        name: study.prior._recovery(method, errors)
        for name, method in row["methods"].items()
    }
    result = study._evaluate(case, errors, saved, "separation")
    for changes in result["changes"].values():
        for comparison in changes.values():
            assert comparison["coverage_delta"] == 1
            assert comparison["gained"] == [4]
            assert comparison["lost"] == []


def test_short_and_empty_lists_keep_all_available_choices():
    for fallbacks in ([], [1, 4]):
        cases = study._select_file(_row((), (), fallbacks))["cases"]
        for case in cases.values():
            for name, order in case["orders"].items():
                assert case["choices"][name]["5"] == order
            assert all(set(ids) == set(fallbacks) for ids in case["orders"].values())


def test_overlapping_groups_order_tails_and_prefix_drift_are_rejected():
    with pytest.raises(ValueError, match="Overlapping"):
        study._select_file(_row(fallback=(1, 3)))
    row = _row()
    ids = row["methods"]["either"]["orders"]["file"]
    ids[-2:] = reversed(ids[-2:])
    with pytest.raises(ValueError, match="either order"):
        study._select_file(row)
    row = _row()
    row["methods"]["shared"]["choices"]["separation"]["1"] = [3]
    with pytest.raises(ValueError, match="shared choices"):
        study._select_file(row)


def test_changed_selections_stop_before_crystal_access(tmp_path, monkeypatch):
    path = tmp_path / "orders.json"
    path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._readback(tmp_path / "missing", path, "0" * 64)
    monkeypatch.setattr(study, "_select", lambda root: {"files": {}})
    with pytest.raises(ValueError, match="Changed contact priorities"):
        study._readback(
            tmp_path / "missing", path, sha256(path.read_bytes()).hexdigest()
        )
