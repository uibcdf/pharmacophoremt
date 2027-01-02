"""Controls for the blocked-to-clear target and signs of the fitted motion."""

import json
from pathlib import Path

import numpy as np
import pytest

from devtools.fkbp_elastic_opening import _TARGETS, _draws, _geometry, _guide
from devtools.fkbp_elastic_targets import _pairs, _select, _sha
from devtools.tests.scientific._cookbook import replay
from devtools.verify_fkbp_elastic_opening import _probe


def test_only_ordered_clearance_crossing_and_new_label_qualify():
    tip = np.zeros((22, 3, 3))
    tip[10:, 2, 0] = 0.02
    clearance = np.zeros((22, 3))
    clearance[[0, 1, 2], 2] = -0.005
    clearance[[10, 11, 12], 2] = 0.005
    labels = np.zeros(22, dtype=int)
    labels[11:13] = [1, -2]
    tip[12, 2, 0] = 0.03
    trace = dict(
        targets=tip,
        margins=clearance,
        ps=(np.arange(22) + 1) * 10,
        nearest=np.ones((22, 3), int),
    )
    idx, delta = _pairs(trace, labels)
    np.testing.assert_array_equal(idx, [1])
    np.testing.assert_allclose(delta, [[0.02, 0, 0, 0.01]])
    target = _select([trace, trace, trace], [labels, labels * 0, labels])
    assert target["structures"] == [2, 12]
    assert [row["same_pair"] for row in target["replica_support"]] == [1, 0, 1]
    assert _select([trace] * 3, [labels * 0] * 3) is None


def test_signed_progress_and_lateral_error():
    parent = np.array([5, 4, 8, 4])
    goal = np.array([3, 0, 0, 3])
    np.testing.assert_allclose(_geometry(np.array([4, 9, 8, 4]), parent, goal), [-1, 5])
    np.testing.assert_allclose(_geometry(np.array([8, 4, 8, -4]), parent, goal), [3, 0])


def test_least_squares_preserves_direction_and_reports_unreachable_component():
    jac = np.eye(4, 3)
    desired = np.array([-1.0, 0.0, 1.0, 2.0])
    fitted, report = _guide(jac, desired)
    np.testing.assert_allclose(fitted, np.array([-1, 0, 1]) / np.sqrt(2))
    assert report["rank"] == 3 and report["residual_nm"] == pytest.approx(2)
    with pytest.raises(ValueError, match="supported response"):
        _guide(jac, np.array([0, 0, 0, 1.0]))
    draws = _draws(fitted)
    assert draws.shape == (13, 3)
    np.testing.assert_array_equal(draws[0], fitted)
    np.testing.assert_allclose(np.linalg.norm(draws, axis=1), 1)
    np.testing.assert_array_equal(draws, _draws(fitted))


def test_selection_is_bound_to_committed_bytes():
    path = (
        Path(__file__).resolve().parents[3]
        / "devguide/evidence/fkbp_elastic_targets_20270101.json"
    )
    assert _sha(path) == _TARGETS
    frozen = json.loads(path.read_text())
    assert frozen["2ppp_A"]["structures"] == [606, 616]
    assert frozen["3kz7_A"] is None


def test_rigid_motion_preserves_tip_clearance_and_limiting_atom():
    ref = np.array(
        [
            [0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
            [0.1, 0.0, 0.0],
            [0.43, 0.0, 0.0],
        ]
    )
    mapping = dict(
        anchors=[0, 1, 2], pairs=np.tile([0, 3], (3, 1)), heavy=np.array([0, 1, 2, 4])
    )
    rotation = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    moved = ref @ rotation + np.array([2.0, 3.0, 4.0])
    point, clearance, atom = _probe(moved, ref, mapping)
    np.testing.assert_allclose(point, [0.3, 0.0, 0.0], rtol=0, atol=1e-12)
    assert clearance == pytest.approx(0.01)
    assert atom == 4


def test_cookbook_replays_the_measurement():
    scope = replay("fkbp_elastic_opening.ipynb")
    assert scope["primary"]["proposal"]["requested"] == 13
    assert scope["primary"]["final"]["clear"] == 3
    assert scope["primary"]["final"]["destination"] == 0
    assert scope["case"]["readback"]["endpoints"] == 117
    scope["plt"].close(scope["fig"])
