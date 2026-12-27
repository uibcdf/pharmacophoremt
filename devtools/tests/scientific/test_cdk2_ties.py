"""Offline checks for the paired CDK2 inspection tie breaks."""

from hashlib import sha256
from itertools import permutations, product

import numpy as np
import pytest

from devtools import compare_cdk2_ties as study
from pharmacophoremt import pyunitwizard as puw


def _sample():
    contacts = {
        "1HCK": [[1], [2], None, [2], [], [4], [1], []] + [None] * 88,
        "1HCL": [[1], None, [1], [3], [], [4], [1], [4]] + [None] * 88,
    }
    orders = study.placement._all_orders(contacts)
    return {
        "contacts": contacts,
        "orders": orders,
        "choices": study.placement._choices(orders),
        "measurements": {
            key: {"minimum": study.cdk._record(np.array(row + [0.8] * 88), "minimum")}
            for key, row in {
                "1HCK": [3.0, 4.0, 0.9, 3.5, 5.0, 2.5, 2.0, 3.6],
                "1HCL": [2.0, 0.8, 6.0, 3.2, 5.2, 3.0, 2.6, 3.3],
            }.items()
        },
    }


def test_smaller_minimum_breaks_only_contact_ties_under_alternate_units():
    with puw.context(standard_units=["pm", "fs"]):
        case = study._select_file(_sample())
        minimum = study.prior._read_length(case["minimum"], "minimum")
        np.testing.assert_allclose(
            minimum[:8], [2.0, 0.8, 0.9, 3.2, 5.0, 2.5, 2.0, 3.3]
        )
    shared = case["methods"]["shared"]
    either = case["methods"]["either"]
    # The secondary veto at 1 still contributes its smaller distance.
    # Index 2 is excluded, 0 and 6 tie, and the largest distance belongs to a fallback.
    assert shared["orders"]["file"] == [0, 5, 6, 1, 3, 7, 4]
    assert shared["orders"]["separation"] == [5, 0, 6, 7, 3, 1, 4]
    assert either["orders"]["separation"] == [7, 3, 5, 0, 6, 1, 4]
    assert [g["slots"] for g in shared["groups"]] == [
        {"1": 1, "5": 3},
        {"1": 0, "5": 2},
        {"1": 0, "5": 0},
    ]


def test_range_and_first_rank_match_every_permutation_within_groups():
    groups = [("common", [0, 1]), ("other", [2, 3, 4, 5]), ("fallback", [6, 7])]
    case = study._rank(groups, np.ones(8))
    orders = [
        a + b + c for a, b, c in product(*(permutations(ids) for _, ids in groups))
    ]
    for pattern in product([False, True], repeat=8):
        hits = {i for i, yes in enumerate(pattern) if yes}
        bounds = study._bounds(case["groups"], hits)
        for n in (1, 5):
            counts = [len(hits.intersection(order[:n])) for order in orders]
            assert bounds["counts"][str(n)] == [min(counts), max(counts)]
        ranks = (
            [min(order.index(i) + 1 for i in hits) for order in orders] if hits else []
        )
        assert bounds["first_recovery_rank"] == (
            [min(ranks), max(ranks)] if ranks else None
        )


def test_empty_groups_short_pool_and_unreachable_recovery():
    empty = study._rank([("common", []), ("other", [])], [])
    assert study._bounds(empty["groups"], {0}) == {
        "counts": {"1": [0, 0], "5": [0, 0]},
        "first_recovery_rank": None,
    }
    short = study._rank([("common", []), ("other", [2, 5])], np.ones(6))
    assert short["choices"]["separation"]["5"] == [2, 5]
    assert study._bounds(short["groups"], {5, 6})["counts"] == {
        "1": [0, 1],
        "5": [1, 1],
    }
    blocked = study._rank([("common", list(range(5))), ("other", [5, 6])], np.ones(7))
    assert study._bounds(blocked["groups"], {5}) == {
        "counts": {"1": [0, 0], "5": [0, 0]},
        "first_recovery_rank": [6, 7],
    }


def test_report_substitutions_even_when_counts_tie():
    case = study._select_file(_sample())["methods"]["either"]
    errors = np.full(96, 3.0)
    errors[[1, 7]] = 2.0
    errors[0] = 2.00001
    baseline = study.prior._recovery(case, errors)["file"]
    result = study._evaluate(case, errors, baseline)
    assert result["changes"]["5"] == {"gained": [7], "lost": [1]}
    assert result["changes"]["1"] == {"gained": [7], "lost": []}
    assert result["bounds"]["counts"]["5"] == [1, 2]
    assert result["separation"]["first_recovery_rank"] == 1
    with pytest.raises(ValueError, match="file-order"):
        study._evaluate(case, errors, result["separation"])


def test_minima_and_archived_prefixes_must_be_complete():
    for data in (np.ones(95), np.full(96, -1.0)):
        sample = _sample()
        sample["measurements"]["1HCL"]["minimum"] = study.cdk._record(data, "minimum")
        with pytest.raises(ValueError, match="heavy-atom minima"):
            study._select_file(sample)
    sample = _sample()
    sample["choices"]["shared"]["1"] = []
    with pytest.raises(ValueError, match="historical shared"):
        study._select_file(sample)


def test_selection_is_checked_before_error_access(tmp_path, monkeypatch):
    path = tmp_path / "changed.json"
    path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._readback(tmp_path / "missing", path, "0" * 64)
    monkeypatch.setattr(study, "_select", lambda root: {"files": {}})
    with pytest.raises(ValueError, match="group allocation"):
        study._readback(
            tmp_path / "missing", path, sha256(path.read_bytes()).hexdigest()
        )
