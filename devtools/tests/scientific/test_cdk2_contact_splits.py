"""Offline controls for sharing the CDK2 inspection budget."""

from hashlib import sha256
from itertools import product

import numpy as np
import pytest

from devtools import compare_cdk2_contact_splits as study
from pharmacophoremt import pyunitwizard as puw


def test_every_group_size_through_seven_uses_the_closest_feasible_split():
    for n, m in product(range(8), repeat=2):
        contacts = list(range(2 * n, 0, -2))
        rest = list(range(1, 2 * m, 2))
        order = contacts + rest
        if n + m < 5:
            with pytest.raises(ValueError, match="at least five"):
                study._splits(order, rest)
            continue
        choices = study._splits(order, rest[::-1])
        feasible = [k for k in range(6) if k <= n and 5 - k <= m]
        assert set(choices) == set("012345")
        for q in range(6):
            k = min(feasible, key=lambda x: abs(x - q))
            entry = choices[str(q)]
            assert (entry["contacts"], entry["fallback"]) == (k, 5 - k)
            indices = entry["indices"]
            assert len(set(indices)) == 5
            assert indices == contacts[:k] + rest[: 5 - k]
            assert set(entry["incoming"]) == set(indices) - set(order[:5])
            assert set(entry["outgoing"]) == set(order[:5]) - set(indices)
        assert choices["5"]["indices"] == order[:5]


def test_preserve_contact_priority_and_the_same_fallback_order():
    rest = [5, 1, 7, 4, 9]
    case = {
        "orders": {"shared": [8, 0, 3] + rest, "either": [3, 8, 0] + rest},
        "choices": {"shared": {"5": [8, 0, 3, 5, 1]}, "either": {"5": [3, 8, 0, 5, 1]}},
    }
    row = {"groups": {"fallback": sorted(rest)}, "cases": {"separation": case}}
    paired = study._select_file(row)["separation"]
    assert paired["either"]["0"]["indices"] == paired["shared"]["0"]["indices"] == rest
    assert paired["shared"]["1"]["indices"] == [8, 5, 1, 7, 4]
    assert paired["either"]["1"]["indices"] == [3, 5, 1, 7, 4]
    assert paired["shared"]["3"] == paired["shared"]["5"]
    case["choices"]["either"]["5"] = []
    with pytest.raises(ValueError, match="Changed either choices"):
        study._select_file(row)


def test_reject_repeated_indices_and_contact_after_fallback():
    with pytest.raises(ValueError, match="distinct"):
        study._splits([1, 2, 3, 3, 4, 5], [4, 5])
    with pytest.raises(ValueError, match="at the end"):
        study._splits([0, 1, 4, 2, 3], [4, 3])


def test_hits_exchanged_at_equal_coverage_and_unit_policy():
    choices = study._splits(list(range(10)), list(range(5, 10)))
    errors = np.full(96, 2.000001)
    errors[[4, 5, 9]] = [2.0, 1.8, 1.5]
    with puw.context(standard_units=["pm", "fs"]):
        baseline = study.cdk._prefix(list(range(5)), errors.tolist())
        result = study._evaluate(choices, errors, baseline)
        assert result["4"]["gained"] == [5]
        assert result["4"]["lost"] == [4]
        assert result["4"]["coverage_delta"] == 0
        assert result["0"]["recovered"] == [5, 9]
        assert study.prior._read_length(result["0"]["best"], "rmsd") == 1.5
        assert result["5"]["recovered"] == [4]


def test_coverage_changes_and_mismatched_references():
    choices = study._splits(list(range(10)), list(range(5, 10)))
    for hit, delta in ((0, -1), (9, 1)):
        errors = np.full(96, 3.0)
        errors[hit] = 1.0
        baseline = study.cdk._prefix(list(range(5)), errors.tolist())
        result = study._evaluate(choices, errors, baseline)
        assert result["0"]["coverage_delta"] == delta
        assert result["5"]["coverage_delta"] == 0
    with pytest.raises(ValueError, match="contact-first"):
        study._evaluate(choices, errors, {})
    choices["1"]["incoming"] = []
    with pytest.raises(ValueError, match="substitutions"):
        study._evaluate(choices, errors, baseline)
    with pytest.raises(ValueError, match="reference errors"):
        study._evaluate(choices, errors[:-1], baseline)


def test_changed_allocations_stop_before_error_access(tmp_path, monkeypatch):
    path = tmp_path / "orders.json"
    path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._readback(tmp_path / "missing", path, "0" * 64)
    monkeypatch.setattr(study, "_select", lambda root: {"files": {}})
    with pytest.raises(ValueError, match="Changed contact allocations"):
        study._readback(
            tmp_path / "missing", path, sha256(path.read_bytes()).hexdigest()
        )
