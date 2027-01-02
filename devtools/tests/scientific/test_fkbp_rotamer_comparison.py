"""Controls for clearance decomposition, angle wrapping and the worked example."""

import json
from pathlib import Path

import numpy as np
import pytest

from devtools.fkbp_rotamer_comparison import _angular_distance, _summarize
from devtools.fkbp_rotamer_targets import _choose, _contributions, _opening
from devtools.tests.scientific._cookbook import replay
from devtools.verify_fkbp_rotamer_comparison import _dihedrals, _partition

_ROOT = Path(__file__).resolve().parents[3]


def test_direction_and_clearance_edges():
    m = np.array([[-0.005], [0.005], [0.006], [-0.00499], [0.008], [-0.006], [0.00499]])
    np.testing.assert_array_equal(_opening(m), [0])
    np.testing.assert_allclose(
        np.rad2deg(
            _angular_distance(np.deg2rad([1.0, 179.0]), np.deg2rad([359.0, -179.0]))
        ),
        [2.0, -2.0],
    )


def test_one_factor_decomposition_and_rigid_transform():
    start = np.array([[1.0, 0.0, 0.0]])
    pieces = np.array([[[0.2, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]])
    np.testing.assert_allclose(_contributions(start, pieces), [[0.2, 0.0, 0.0]])
    rotation = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    pieces[0, 1] = [0.0, 0.3, 0.0]
    pieces[0, 2] = [0.0, 0.0, 0.1]
    normal = _contributions(start, pieces)[0]
    np.testing.assert_allclose(normal, _partition(start[0], pieces[0]))
    np.testing.assert_allclose(
        normal, _contributions(start @ rotation, pieces @ rotation)[0]
    )
    np.testing.assert_allclose(
        normal.sum(), np.linalg.norm(start + pieces.sum(axis=1)) - 1
    )


def test_signed_torsion_invariant_under_translation():
    q = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 1.0]])
    angle = _dihedrals(q, [[0, 1, 2, 3]])
    assert angle[0] == pytest.approx(np.pi / 2)
    np.testing.assert_allclose(
        _dihedrals(q + np.array([2.0, 3.0, 4.0]), [[0, 1, 2, 3]]), angle
    )


def test_selection_preserves_detail_when_candidates_share_a_structure():
    origins = np.array([2, 3, 4, 10])
    values = np.array([[0.1, 0, 0], [0, 0.1, 0], [0, 0.3, 0], [0, 0, 0.2]])
    assert _choose(origins, values) == {
        "donor": (1, 0),
        "axis": (2, 2),
        "blocker": (1, 3),
    }


def test_unavailable_and_invalid_slots_remain_in_denominator():
    a = dict(
        status="measured", clearance_nm=0.1, structural=True, hits=[False, True, True]
    )
    b = dict(
        status="measured",
        clearance_nm=0.1,
        structural=False,
        hits=[False, False, False],
    )
    report = _summarize(
        [a, b, dict(status="invalid_donor_geometry"), dict(status="unavailable")]
    )
    assert report == dict(
        slots=4, available=3, measured=2, clear=2, structural=1, hit=[0, 1, 1]
    )


def test_cookbook_distinguishes_clearance_and_recapture():
    result = json.loads(
        (_ROOT / "devguide/evidence/fkbp_rotamer_comparison_20270101.json").read_text()
    )
    assert result["verified_endpoints"] == 114
    assert result["totals"]["local"]["clear"] == 14
    assert result["totals"]["combined"]["clear"] == 17
    assert all(r["hit"] == [0, 0, 0] for r in result["totals"].values())
    case = replay("fkbp_rotamer_comparison.ipynb")
    assert case["total"]["local"]["slots"] == 24
    case["plt"].close(case["fig"])
