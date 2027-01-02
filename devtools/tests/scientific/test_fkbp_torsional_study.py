import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from devtools.fkbp_torsional_study import _boundary, _plan
from devtools.receive_fkbp_elastic_nomination import _expected
from devtools.receive_fkbp_torsional_study import _recipe, _steric


@pytest.mark.parametrize("rank", [4, 5])
def test_modal_grid_has_a_common_budget_and_is_invariant_to_raw_mode_signs(rank):
    basis = np.eye(rank) + 0.2 * np.triu(np.ones((rank, rank)), k=1)
    paired, offsets = _plan(basis)
    signs = np.ones(rank)
    signs[::2] = -1
    altered, same = _plan(basis * signs)
    assert offsets.shape == (24, rank)
    np.testing.assert_allclose(altered, paired * signs)
    np.testing.assert_allclose(same, offsets)
    np.testing.assert_allclose(offsets[::2], -offsets[1::2])
    peak = np.rad2deg(np.max(abs(offsets), axis=1))
    np.testing.assert_allclose(peak, np.repeat([15, 45], 12))
    _recipe(basis, offsets, "fixed_oh" if rank == 4 else "modal")


def test_zero_mode_is_rejected_before_normalizing_amplitudes():
    basis = np.eye(5)
    basis[:, -1] = 0
    with pytest.raises(ValueError, match="nonzero peak"):
        _plan(basis)


def test_covalent_boundary_audit_ignores_rigid_alignment_and_detects_local_distortion():
    parent = np.array(
        [[0.0, 0.0, 0.0], [0.1, 0.0, 0.0], [0.1, 0.1, 0.0], [0.2, 0.1, 0.1]]
    )
    atoms = [0, 1, 2]
    whole = (
        Rotation.from_euler("xyz", [12.0, 30.0, 10.0], degrees=True).apply(parent) + 0.3
    )
    strained = whole.copy()
    strained[3] += [0.01, 0.01, -0.01]
    measures = _boundary(
        np.stack((whole, strained)),
        parent,
        {"anchors": atoms},
        atoms,
        np.array([[0, 1], [1, 2], [2, 3]]),
        np.array([[1, 2, 3]]),
    )
    np.testing.assert_allclose(measures[0], 0, atol=1e-12)
    assert measures[1, 0] < 1e-12
    assert np.all(measures[1, 1:] > 1e-3)


def test_library_rankings_share_clearance_and_diversity_gates():
    def row(name, tip, clearance, structural=True):
        return dict(
            name=name,
            geometry=dict(
                tip_nm=[tip, 0.0, 0.0],
                clearance_nm=clearance,
                structural=structural,
            ),
        )

    rows = [
        row("rejected", 0, 0.100, structural=False),
        row("blocked", 0.1, 0.004),
        row("first", 0.10, 0.005),
        row("nearby", 0.12, 0.07),
        row("farther", 0.19, 0.01),
        row("far", 0.30, 0.02),
    ]
    assert [r["candidate"] for r in _steric(rows)] == ["first", "farther", "far"]
    assert [r["candidate"] for r in _expected(rows, None)] == [
        "nearby",
        "far",
        "farther",
    ]
