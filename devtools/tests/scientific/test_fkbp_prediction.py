"""Forward validation tests for #218. No molecule or MD archive required."""

from copy import deepcopy

import numpy as np
import pytest

from devtools.fkbp_prediction import (
    _GRID,
    _LAGS,
    _PAST,
    _choose_c,
    _controls,
    _design,
    _features,
    _fit,
    _folds,
    _origins,
    _rival,
    _support,
    _tune,
)
from devtools.fkbp_prediction_study import _ENTRIES, _PAIRS, _decisions, _score


def test_winning_face_is_not_always_the_second_center():
    x = np.array([[0.1, 0.75]])
    centers = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 2.0]])
    assert np.linalg.norm(x - centers[1]) < np.linalg.norm(x - centers[2])
    for order in (np.arange(3), np.array([2, 0, 1])):
        y, rival, d = _rival(x, centers[order])
        assert (order[y][0], order[rival][0], d[0]) == pytest.approx((0, 2, 0.25))


@pytest.mark.parametrize(
    "x,message",
    [([0.5, 0.0], "assignment"), ([0.25, 0.75], "faces"), ([np.nan, 0.0], "Missing")],
)
def test_ambiguous_inputs_stop(x, message):
    with pytest.raises(ValueError, match=message):
        _rival(np.array([x]), np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 2.0]]))


def test_event_limits_and_present_coordinates():
    targets = np.zeros((3, 3, 3))
    targets[:, 2, 0] = [0.1, np.nextafter(0.1, 1), 0.0]
    margins = np.ones((3, 3))
    margins[2, 2] = 0
    trace = dict(targets=targets, margins=margins, directions=np.ones_like(targets))
    data = _features(trace, np.zeros(3), np.repeat(np.arange(4)[:, None], 21, axis=1))
    np.testing.assert_array_equal(data["event"], [1, 0, 0])
    np.testing.assert_array_equal(data["present"][:, :21], data["continuous"])
    np.testing.assert_array_equal(data["present"][:, [21, 11, 22]], data["radial"])


@pytest.mark.parametrize("lag", _LAGS)
def test_every_window_stays_inside_its_own_block(lag):
    for cut, (fit, valid) in zip((4000, 6000, 8000), _folds(lag), strict=True):
        assert fit[0] - max(_PAST) == 0
        assert fit[-1] + lag == cut - 1
        assert valid[0] - max(_PAST) == cut
        assert valid[-1] + lag == cut + 1999
    with pytest.raises(ValueError):
        _origins(0, lag + 10, lag)


def test_history_and_permutation_do_not_cross_or_touch_the_future():
    ids = np.arange(50, 101)
    row = {"present": np.arange(120)[:, None]}
    actual = _design(row, ids, "history")
    np.testing.assert_array_equal(actual, ids[:, None] - [0, 1, 5, 10])
    random = _design(row, ids, "permuted", training=True)
    np.testing.assert_array_equal(random[:, 0], ids)
    assert not np.array_equal(random, actual)
    np.testing.assert_array_equal(random[1:, 1] - random[1:, 3], 9)
    np.testing.assert_array_equal(np.sort(random[:, 1]), ids - 1)
    row["present"][101:] = -1000
    np.testing.assert_array_equal(_design(row, ids, "permuted"), actual)
    with pytest.raises(ValueError, match="Incomplete"):
        _design(row, np.arange(9), "history")


def test_ordered_face_pairs_are_distinct_and_depth_is_class_specific():
    y, r = np.where(~np.eye(4, dtype=bool))
    row = dict(label=np.tile(y, 2), rival=np.tile(r, 2), depth=np.arange(24) * 0.1)
    ids = np.arange(12, 24)
    x = _design(row, ids, "boundary")
    np.testing.assert_array_equal(x[:, :12], np.eye(12))
    np.testing.assert_allclose(x[:, 12:], np.eye(4)[y] * row["depth"][ids, None])


def test_frequency_event_and_label_rates_use_only_training_endpoints():
    ids = np.arange(10, 410)
    y = np.arange(420) % 4
    row = dict(label=y, event=(y < 2).astype(int), rival=(y + 1) % 4)
    assert _support(row, ids, 1)["event"] == [200, 200]
    pred = _controls(row, ids, row, ids, 1)
    np.testing.assert_array_equal(pred["frequency"], 0.5)
    np.testing.assert_array_equal(pred["current"], 0.5)
    np.testing.assert_array_equal(pred["raw"], row["event"][ids + 1])
    np.testing.assert_array_equal(pred["persistence"], row["event"][ids])
    with pytest.raises(ValueError, match="support"):
        _support(row, ids[:199], 1)


def test_scaling_and_smallest_c_tie_use_training_only():
    assert _choose_c([0.5 + 9e-13, 0.5, 0.8]) == _GRID[0]
    x = np.arange(100)[:, None]
    fit = _fit(x, x.ravel() % 2, 0.1)
    fit.predict_proba(np.array([[1e8]]))
    assert fit.steps[0][1].mean_[0] == 49.5


@pytest.mark.parametrize("delay", [0, 2])
def test_lagged_signal_and_independent_negative_control(delay):
    def sample(seed):
        z = np.random.default_rng(seed).integers(2, size=10002)
        event = z[2 - delay : 10002 - delay]
        return dict(event=event, present=np.column_stack((z[2:], event)))

    train, test = sample(701), sample(703)
    ids = _origins(0, 10000, 1)
    scores = {}
    for name in ("present", "history", "permuted"):
        c = _tune(train, list(_folds(1)), 1, name)["C"]
        model = _fit(_design(train, ids, name, True), train["event"][ids + 1], c)
        pred = model.predict_proba(_design(test, ids, name))[:, 1]
        scores[name] = np.mean((test["event"][ids + 1] - pred) ** 2)
    assert min(scores["present"], scores["permuted"]) > 0.24
    if delay:
        assert scores["history"] < 0.001
    else:
        assert 0.24 < scores["history"] < 0.26


def test_block_crossings_and_reversal_veto():
    events = np.zeros(10000, int)
    p = {name: np.full(9980, 0.5) for pair in _PAIRS for name in pair}
    p["boundary"][:] = 0.4
    score = _score(events, 10, p)
    assert score["origins"] == 9980 and score["block_n"] == 980
    contrast = score["contrasts"]["boundary-raw"]
    assert contrast["improved"] == 10
    assert contrast["omit_range"] == pytest.approx([-0.09] * 2)
    results = {
        key: {role: {"100": deepcopy(score)} for role in ("forward", "reverse")}
        for key in _ENTRIES
    }
    assert _decisions(results)["boundary"]["advance"]
    results[_ENTRIES[1]]["reverse"]["100"]["contrasts"]["boundary-raw"]["delta"] = 0
    assert not _decisions(results)["boundary"]["advance"]
    p["boundary"][0] = np.nan
    with pytest.raises(ValueError, match="probability"):
        _score(events, 10, p)
