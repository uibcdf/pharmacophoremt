"""The readback must keep the full denominators and the uncertainty of ties."""

from itertools import combinations

import numpy as np
import pytest

from devtools import compare_cdk2_fixed_sites as study
from devtools import read_cdk2_fixed_sites as readback
from devtools import verify_cdk2_fixed_sites as verify


@pytest.mark.parametrize("start,end", [(0, 8), (1, 5), (2, 7), (4, 7), (5, 8)])
def test_cutoff_bounds_match_all_tied_prefixes(start, end):
    order = list(range(8))
    group = order[start:end]
    for size in range(len(group) + 1):
        for fixed in (False, True):
            close = set(group[:size])
            if fixed and start:
                close.add(0)
            possibilities = []
            for choice in combinations(group, max(0, min(5 - start, len(group)))):
                selected = order[: min(5, start)] + list(choice)
                possibilities.append(int(bool(set(selected) & close)))
            assert readback._at_cutoff(order, [group], close) == (
                len(group) if start < 5 < end else 0,
                min(possibilities),
                max(possibilities),
            )


def _record():
    poses = [
        {
            "structure_index": i,
            "support": {"directed": [], "position": []},
            "ring_error": i / 100,
        }
        for i in range(6)
    ]
    return {
        "orders": study._orders(list(reversed(range(6))), poses),
        "ties": {m: ([list(range(6))] if m == "disk" else []) for m in study._METHODS},
        "evidence": poses,
    }


def test_first_close_rank_is_one_based_and_separate_from_coverage():
    errors = np.full(96, 3.0)
    errors[[5, 6]] = 2.0
    rows = {
        r["method"]: r
        for r in readback._outcomes("original", "test", _record(), errors)
    }
    assert rows["contacts"]["first_close_rank"] == 1
    assert rows["contacts"]["close_indices"] == "5"
    disk = rows["disk"]
    assert (
        disk["generated_close"],
        disk["eligible_close"],
        disk["selected_close"],
    ) == (2, 1, 0)
    assert (disk["first_close_rank"], disk["cutoff_tie_size"]) == (6, 6)
    assert (disk["min_recovered"], disk["max_recovered"]) == (0, 1)
    assert rows["file"]["max_recovered"] == 0
    assert rows["directed"]["donor_supported"] == 0


@pytest.mark.parametrize("bad", [np.ones(95), np.full(96, np.nan), np.full(96, -1)])
def test_invalid_reference_errors_do_not_become_misses(bad):
    with pytest.raises(ValueError, match="reference"):
        list(readback._outcomes("original", "test", _record(), bad))


def test_a_dropped_eligible_pose_is_an_incomplete_comparison():
    record = _record()
    record["orders"]["directed"].pop()
    with pytest.raises(ValueError, match="eligible"):
        list(readback._outcomes("original", "test", record, np.ones(96)))


def test_omitting_a_compound_removes_every_placement_for_every_method():
    rows = [
        r
        for compound, error in [("A", 1.0), ("B", 3.0)]
        for arm in readback.placement._ARMS
        for r in readback._outcomes(arm, compound, _record(), np.full(96, error))
    ]
    summary = list(readback._summaries(rows))
    for item in summary:
        if item["scope"] == "omit":
            assert item["files"] == 4
            assert item["recovered"] == (4 if item["member"] == "B" else 0)
        if item["scope"] == "all":
            assert item["files"] == 8
            assert item["recoverable"] == item["recovered"] == 4


def test_sensitivity_requires_both_limits_and_leaves_raw_scores_intact():
    assert verify._score(1e-9, 1e-5) > 0
    assert verify._score(1e-9, 1e-5, zero=True) == 0
    for distance, angle in [(2e-9, 0), (0, 2e-5)]:
        assert (
            verify._score(distance, angle, zero=True)
            == verify._score(distance, angle)
            > 0
        )


def test_sensitivity_separates_rank_change_from_membership_and_rejects_bad_replay():
    scores = {0: 1e-8, 1: 0.0, 2: 0.2, 3: 0.3, 4: 0.4, 5: 0.5}
    grades = {i: [v, False, False, v, v, v] for i, v in scores.items()}
    grades[0][3:] = [0.0, 0.0, 0.0]
    grades[1][3:] = [1e-8, 0.0, 0.0]
    frozen = {"orders": {"geometry": list(range(6))}, "ties": {"geometry": []}}
    args = (
        "turn",
        "test",
        "geometry",
        scores,
        grades,
        frozen,
        np.array([2, 3, 3, 3, 3, 3]),
    )
    saved, tied, (raw, zero) = verify._sensitivity(*args)
    assert saved == list(range(6)) and not tied
    assert raw["first_close_rank"] == 2 and raw["order_changed"]
    assert not raw["membership_changed"]
    assert zero["first_close_rank"] == 1 and zero["ties_changed"]
    assert zero["tied_indices"] == "0 1"
    grades[0][5] = 1e-8
    with pytest.raises(AssertionError, match="numerical limit"):
        verify._sensitivity(*args)
