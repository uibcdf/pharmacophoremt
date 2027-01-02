"""Synthetic mask, boundary, and calibration controls for FKBP local relaxation."""

import numpy as np
import pytest

from devtools.fkbp_local_calibration import _crossing, _masks, _outcome, _seams, _select
from devtools.tests.scientific._cookbook import replay
from devtools.verify_fkbp_local_calibration import _boundary_change, _count


def test_masks_follow_peptide_bonds_across_nonconsecutive_residue_ids():
    keys = [
        (3, "GLY", "C"),
        (8, "TYR", "N"),
        (8, "TYR", "CA"),
        (8, "TYR", "OH"),
        (9, "ALA", "C"),
        (11, "ASP", "N"),
        (11, "ASP", "CG"),
        (12, "SER", "N"),
    ]
    edges = np.array([[0, 1], [1, 2], [2, 3], [4, 5], [5, 6]])
    fixed = (list(range(3)) + list(range(4, 8)), list(range(6)) + [7])
    groups = [dict(atoms=[1, 2, 3]), dict(atoms=[5, 6])]
    masks = _masks(keys, edges, fixed, groups, [3, 4])
    np.testing.assert_array_equal(masks["distal"], [3, 6])
    np.testing.assert_array_equal(masks["segments"], [0, 1, 2, 3, 4, 5, 6])
    np.testing.assert_array_equal(masks["protected"], [0, 1, 2, 5, 6])


def test_signed_seam_change_and_all_mobility_control():
    keys = [(5, "TYR", "C"), (6, "ALA", "N"), (7, "GLU", "CA")]
    before = np.array([[0.0, 0.0, 0.0], [0.15, 0.0, 0.0], [0.15, 0.15, 0.0]])
    after = before.copy()
    after[1] += [0.02, 0.0, 0.0]
    bonds = np.array([[0, 1], [1, 2]])
    crossing = _crossing(bonds, [1, 2], len(keys))
    np.testing.assert_array_equal(crossing, [[0, 1]])
    result = _seams(before, after, crossing, keys)
    assert result["signed_delta_nm"] == pytest.approx(0.02)
    count, magnitude = _boundary_change(before, after, [1, 2], dict(edges=bonds))
    assert count == 1 and magnitude == pytest.approx(0.02)
    assert (
        _seams(before, after, _crossing(bonds, [0, 1, 2], len(keys)), keys)[
            "max_delta_nm"
        ]
        is None
    )


def test_positive_and_negative_gate_share_the_structural_checks():
    r = dict(
        geometry=dict(
            status="measured",
            structural=True,
            clearance_nm=0.007,
            target_error_nm=0.005,
            hits=[True] * 3,
        ),
        anchor_max_shift_nm=0.02,
    )
    assert _count(r, "open") and not _outcome(r, "open")
    assert _outcome(r, "blocked") == ["unexpected_opening"]
    r["geometry"].update(clearance_nm=-0.001, hits=[False] * 3)
    assert _count(r, "blocked") and not _outcome(r, "blocked")
    r["anchor_max_shift_nm"] = 0.02001
    assert not _count(r, "blocked") and _outcome(r, "blocked") == ["anchors"]
    assert _outcome({}, "open") == ["unmeasured"]


def test_clear_pair_limits_and_seam_mobility_determine_selection():
    # Distal cannot fix two peptide seams even if both geometry controls are preserved.
    tally = dict(
        distal=dict(blocked=6, open=6),
        segments=dict(blocked=5, open=6),
        protected=dict(blocked=6, open=6),
        all=dict(blocked=6, open=6),
    )
    assert _select(tally, 6) == "protected"
    tally["segments"]["blocked"] = 6
    assert _select(tally, 6) == "segments"
    tally["segments"]["open"] = 5
    tally["protected"]["open"] = 5
    assert _select(tally, 6) is None


def test_cookbook_counts_preserved_controls_and_repaired_placements():
    scope = replay("fkbp_local_calibration.ipynb")
    result = scope["data"]
    assert result["independently_checked"] == 66
    assert result["summary"]["distal"]["open"]["converged"] == 6
    assert result["summary"]["distal"]["open"]["gate_pass"] == 0
    assert all(r["gate_pass"] == 6 for r in result["stability"].values())
    assert result["candidate_summary"]["admissible"] == 6
    assert result["candidate_summary"]["matches"] == 1
    assert scope["peak_boundary"](scope["bonds"], "after_nm") < 0.003
    scope["plt"].close(scope["fig"])
