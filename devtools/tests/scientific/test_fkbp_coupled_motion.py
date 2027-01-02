"""Controls for paired coordinate interventions and observed-state comparisons."""

import numpy as np
import pytest

from devtools.fkbp_coupled_motion import _effect, _match_background, _placement, _seams
from devtools.tests.scientific._cookbook import replay
from devtools.verify_fkbp_coupled_motion import _coordinates_match_direct


def test_interaction_is_the_difference_of_conditional_clearance_gains():
    values = {"00": -0.04, "10": -0.02, "01": -0.03, "11": 0.06}
    rows = {"blocked_" + key: dict(clearance_nm=val) for key, val in values.items()}
    result = _effect(rows, "blocked")
    assert result == pytest.approx(
        dict(tyr_nm=0.02, asp_nm=0.01, joint_nm=0.10, interaction_nm=0.07)
    )
    rows["blocked_10"].clear()
    assert _effect(rows, "blocked") is None


def test_local_placement_preserves_other_atoms_and_exposes_seam():
    region = dict(atoms=[0, 1, 2, 3], anchors=[0, 1, 2])
    parent = np.array(
        [
            [0.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
            [0.0, 0.0, -1.0],
        ]
    )
    goal = parent.copy()
    goal[:4] += [0.0, 0.0, 0.5]
    placed, rms = _placement(parent, goal, [region])
    np.testing.assert_allclose(placed, goal, atol=1e-12, rtol=0)
    assert rms[0] == pytest.approx(0, abs=1e-12)
    m = dict(edges=np.array([[0, 1], [0, 4]]), keys=[(i, "ASP", "C") for i in range(5)])
    [seam] = _seams(placed, parent, m, [region])
    assert seam["atoms"] == [[0, "ASP", "C"], [4, "ASP", "C"]]
    assert seam["change_nm"] == pytest.approx(0.5)


def test_degenerate_triad_is_refused():
    x = np.c_[np.arange(3), np.zeros((3, 2))]
    with pytest.raises(ValueError, match="collinear"):
        _placement(x, x, [dict(atoms=[0, 1, 2], anchors=[0, 1, 2])])


def test_registration_of_rigidly_different_backgrounds():
    x = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    rotation = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    y = x @ rotation + [1.0, 2.0, 3.0]
    np.testing.assert_allclose(
        _match_background(np.stack([x, y]), x, [0, 1, 2]), x, atol=1e-12, rtol=0
    )


def test_repeat_requires_every_endpoint_and_compare_numeric_coordinates():
    with pytest.raises(ValueError, match="preserve"):
        _coordinates_match_direct({"placed_00": np.zeros((3, 3))}, {})
    x = np.ones((3, 3))
    assert _coordinates_match_direct(
        {"open_11": x}, {"open_11": x + 1e-12}
    ) == pytest.approx(1e-12)


def test_cookbook_preserves_positive_control_and_relaxation_loss():
    data = replay("fkbp_coupled_motion.ipynb")
    report = data["data"]
    assert report["checks"]["endpoints"] == 90
    assert report["direct"]["blocked_11"]["target_hits"] == [0, 0, 1]
    assert report["direct"]["open_10"]["target_hits"] == [6, 6, 6]
    assert report["direct"]["placed_11"]["target_hits"] == [0, 1, 1]
    assert report["relaxed"]["open_11"]["clear"] == 0
    data["plt"].close(data["fig"])
