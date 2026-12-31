"""Independent geometry, temporal and forecast checks for #217."""

import itertools

import numpy as np
import pytest

from devtools.fkbp_commitment import (
    _control,
    _diagnose,
    _horizon,
    _simulation,
    _transition,
)
from devtools.fkbp_cores import (
    _boundary,
    _boundary_table,
    _confirm,
    _excursions,
    _inner,
    _intervals,
    _medoid,
    _occupancy,
    _rules,
    _sampling,
    _thresholds,
)
from devtools.fkbp_recurrence import _projected_depth, _representatives


def test_closest_competitor_is_not_necessarily_the_second_center():
    # Distances to the two planes are 0.4 and 0.25 respectively.
    c = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 2.0]])
    x = np.array([[0.1, 0.75]])
    assert np.linalg.norm(x - c[1]) < np.linalg.norm(x - c[2])
    y, d, h = _boundary(x, c)
    assert (y[0], h[0]) == pytest.approx((0, 0.25))
    np.testing.assert_allclose(h, _projected_depth(x, c, y))
    np.testing.assert_allclose(d, np.linalg.norm(x, axis=1))


def test_depth_invariant_under_rigid_motion_and_permutation():
    rng = np.random.default_rng(217)
    x = rng.normal(size=(100, 21))
    c = x[:4]
    y, d, h = _boundary(x, c)
    order = np.array([2, 3, 1, 0])
    q, _ = np.linalg.qr(rng.normal(size=(21, 21)))
    z, r, s = _boundary(x @ q + 4, c[order] @ q + 4)
    np.testing.assert_array_equal(order[z], y)
    np.testing.assert_allclose(h, s, atol=1e-12)
    np.testing.assert_allclose(r, d, atol=1e-12)


def test_tie_is_a_break_and_limits_are_inclusive():
    y, d, h = _boundary(np.array([[0.0], [1.0], [1.5]]), np.array([[0.0], [2.0]]))
    assert y.tolist() == [0, -2, 1]
    np.testing.assert_array_equal(
        _inner(y, d, h, np.array([0.0, 0.5]), np.array([0.0, 0.5])), [True, False, True]
    )
    assert _confirm(y, y >= 0, 1).tolist() == [0, -1, 1]


@pytest.mark.parametrize("c", [[[0.0]], [[0.0], [0.0]], [[np.nan], [1.0]]])
def test_undefined_plane_is_rejected(c):
    with pytest.raises(ValueError):
        _boundary(np.array([[1.0]]), np.array(c))


def test_thresholds_use_only_training_labels_and_require_all_classes():
    y = np.array([0, 0, 1, 1, -1])
    d = np.array([1, 1, 2, 2, 100])
    h = np.array([0, 4, 5, 9, 100])
    np.testing.assert_array_equal(_thresholds(y, d, h, [1, 2]), [[1, 6], [2, 7]])
    with pytest.raises(ValueError, match="training"):
        _thresholds(y, d, h, [1, 2, 3])


def test_confirmation_requires_consecutive_core_hits():
    y = np.array([0, 0, 1, 1, 1, 1, -1, 1, 0, 0, 1])
    hit = np.array([1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1], bool)
    a = _rules(y, hit)
    assert a["last"].tolist() == [0, 0, 1, 1, 1, 1, -1, 1, 0, 0, 1]
    assert a["consecutive"].tolist() == [-1, 0, 0, 1, 1, 1, -1, -1, -1, 0, 0]
    assert a["double"].tolist() == [-1, 0, 0, 0, 0, 1, -1, -1, -1, 0, 0]
    assert _occupancy(a["double"], y, hit) == dict(
        labeled=7, carried=4, disagrees=4, max_age_ps=30
    )
    for k in range(len(y) + 1):
        for name, z in _rules(y[:k], hit[:k]).items():
            np.testing.assert_array_equal(z, a[name][:k])


def test_no_carried_or_invented_class_with_no_confirmation():
    y = np.tile([0, 1], 50)
    assert np.all(_confirm(y, y >= 0, 2) == -1)
    assert np.all(_confirm(y, y < 0, 1) == -1)
    assert _control(y, y < 0)["last"]["exit_rate"] is None


def test_excursions_exclude_gaps_and_partial_neighbors():
    y = np.array([1, 0, 1, 1, 0, 2, -1, 2, 1, 2])
    hits = y == 1
    r = _excursions(y, hits)
    assert r["total"] == 8 and r["censored"] == 4
    assert r["returns"] == 3
    assert r["one"] == dict(total=2, reached_core=1)
    assert r["two"] == dict(total=1, reached_core=1)


def test_all_three_sample_sequences_distinguish_survival_return_and_gap():
    for row in itertools.product((-1, 0, 1), repeat=3):
        r = _intervals(np.array(row), 2)
        assert r["assessed"] == (min(row) >= 0)
        assert r["stayed"] == (min(row) >= 0 and len(set(row)) == 1)
        assert r["returned"] == (min(row) >= 0 and row[0] == row[2] != row[1])
        assert r["different"] + r["stayed"] + r["returned"] == r["assessed"]


def test_boundary_table_uses_actual_at_risk_denominators():
    y = np.array([0, 1, -1] + [0] * 11)
    h = np.ones(len(y))
    h[0] = 0
    rows = _boundary_table(y, h, np.array([0.25, 0.25]))
    assert rows[0] == dict(near=[1, 1], far=[0, 10], before_exit_nm=0, stable_nm=1)
    assert rows[1]["stable_nm"] is None and rows[1]["far"] == [0, 0]


def test_strides_preserve_endpoints_and_all_gaps():
    y = np.tile([0, 1], 32)
    y[11] = -1
    out = _sampling(y, y >= 0)
    base = _intervals(y)
    for s in (2, 5, 10):
        row = out[str(s)]
        assert sum(n for _, n in row["phases"]) == base["assessed"]
        assert sum(n for n, _ in row["phases"]) == row["hidden"]
        assert row["stayed"] == row["hidden"] + base["stayed"]
    assert out["10"]["hidden"] == base["returned"]
    assert out["5"]["hidden"] == 0
    assert out["2"]["confirm"]["coarse_only"] > 0


def test_sparse_hits_manufacture_persistence_on_independent_labels():
    c = _simulation(2171, 0.25, 20000)
    assert c["expected_stay"] == 0.25**10
    assert c["expected_return"] == 0.25 - 0.25**10
    assert abs(c["error_return"]) < 0.015
    assert c["sparse"]["double"]["exit_rate"] < 0.02 < c["half"]["raw"]["exit_rate"]


def test_observed_medoid_uses_sum_of_distances_and_earliest_tie():
    points = np.array([[0.0], [2.0], [3.0], [12.0]])
    assert _medoid(points, [3, 2, 0, 1]) == 1
    assert _medoid(points, [3, 0]) == 0
    with pytest.raises(ValueError):
        _medoid(points, [])


def test_representatives_preserve_training_structure_and_event():
    x = np.array([[[0.0], [2.0], [3.0], [12.0]], [[0.0]] * 4, [[12.0]] * 4])
    y = np.zeros((3, 4), int)
    core = y == 0
    core[0, 2] = False
    (r,) = _representatives(x, y, core, np.array([[3.0]]), x[:, :, 0] == 2)
    assert r["original_index"] == 3 and not r["original_core"]
    assert r["structure_index"] == 2 and r["time_ps"] == 20 and r["event"]
    assert r["test_mean_nm"] == 10 and r["original_mean_nm"] == 9


def test_forecast_origin_does_not_require_future_core_membership():
    y = np.tile(np.arange(4), (3, 200))
    visits = y.copy()
    visits[2, 1::2] = -1
    event = y == 2
    rows = {"raw": y, "visits": visits, "double": y}
    p, values = _horizon(rows, event, {}, 2)
    assert p["paired"]["visits"]["n"] == 399
    assert np.isfinite(values["visits"][0])
    assert p["paired"]["visits"]["first"] == 0
    assert p["common"] == 798


def test_propagated_event_uses_calibration_and_tracks_known_chain():
    y = np.tile(np.arange(4), (3, 200))
    event = y == 0
    p = np.roll(np.eye(4, dtype=int), 1, axis=1)
    report, values = _horizon(
        {"raw": y, "double": y}, event, {"raw": [{}, {1: p}, {}]}, 10
    )
    np.testing.assert_array_equal(values["raw_propagated"], event[2, 10:])
    assert report["paired"]["raw_propagated"]["first"] == 0
    assert report["passes"] is False
    assert _transition(np.zeros((4, 4))) is None


def test_molecular_counts_exclude_intervening_gaps_and_separate_replicas():
    pytest.importorskip("metabasis")
    rows = np.tile(np.arange(4), (3, 40))
    rows[1, 80] = -1
    rows[2, :] = -1
    report, counts = _diagnose(rows)
    for j, y in enumerate(rows):
        for k, c in counts[j].items():
            manual = np.zeros((4, 4), int)
            for i in range(len(y) - k):
                if min(y[i : i + k + 1]) >= 0:
                    manual[y[i], y[i + k]] += 1
            np.testing.assert_array_equal(c, manual)
    assert report["cross"]["10"] == [None] * 4
    assert not any(report["gates"].values())
