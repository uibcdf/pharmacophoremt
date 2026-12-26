"""Case controls for the independent CDK2 inspection plan."""

from itertools import permutations

import numpy as np
import pytest

from devtools import run_cdk2_pose_inspection as study


def test_same_donor_priority_keeps_the_same_primary_pool():
    # The seven distinct cases in devguide/pose_inspection_plan.md.
    a = [set(), None, set(), {4}, {4}, {4}, {6}]
    b = [set(), {4}, {4}, {4}, None, {6}, {6}]
    priority = [2, None, 1, 0, 1, 1, 0]
    for order in permutations(range(7)):
        lists = study._orders([a[i] for i in order], [b[i] for i in order])
        pool = [i for i in order if i != 1]
        assert [order[i] for i in lists["shared"]] == sorted(
            pool, key=priority.__getitem__
        )
        assert [order[i] for i in lists["either"]] == sorted(pool, key=lambda i: i == 0)


def test_inclusive_window_and_missing_work():
    distance = np.array([[2.5, 3.5], [2.49999, 3.50001], [2.9, 3.3]])
    assert study._contacts([True, True, False], [3, 5], distance) == [
        {3, 5},
        set(),
        None,
    ]
    with pytest.raises(ValueError):
        study._orders([None, set()], [set()])
    with pytest.raises(ValueError, match="Incomplete"):
        study._contacts([True], [3], np.array([[np.nan]]))


def test_empty_short_and_cutoff():
    assert study._orders([None], [{3}]) == {"shared": [], "either": []}
    assert study._orders([set(), set()], [set(), None]) == {
        "shared": [0, 1],
        "either": [0, 1],
    }
    empty = study._prefix([], [])
    assert empty["count"] == 0 and empty["first_recovery_rank"] is None
    assert empty["best"] is None
    short = study._prefix([2, 1], [0.9, 2.0, 2.00001])
    assert short["recovered"] == [1]
    assert short["count"] == 1 and short["first_recovery_rank"] == 2


def test_readback_rejects_changed_orders_before_accessing_structures(tmp_path):
    (tmp_path / "orders.json").write_text("{}")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._readback(tmp_path / "absent", tmp_path, "0" * 64, tmp_path)
