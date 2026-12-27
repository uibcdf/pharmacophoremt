"""Small analytic controls for the reference-guided parallel CDK2 comparison."""

import molsysmt as msm
import numpy as np
import pytest

from devtools import compare_cdk2_parallel as study
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.modeler import from_ligand
from tests.test_reference_ligand import benzene

_NORMAL = np.array([0.0, 0.0, 1.0])
_BASE = np.array(
    [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [-1.0, -1.0, 0.0],
        [0.0, 0.0, 2.5],
        [0.0, 0.0, -11.0],
    ]
)
_ORDER = [[0, 1, 2, 3]]


def test_center_bounds_and_hydrogen_motion_under_other_units():
    center = np.array([17.0, 20.0, 12.0])
    target = _BASE[:4] + center + [0, 0, 3.5]
    with puw.context(standard_units=["pm", "fs"]):
        turns = study._turns(_NORMAL, 8)
        grid, _, lower, winners, poses = study._scan(
            _BASE[None], target, _ORDER, center, turns
        )
    np.testing.assert_allclose(grid.min(axis=(0, 1, 2)), [2.0, 0.0], atol=1e-12)
    assert np.all(lower <= [2.0, 0.0])
    assert winners == [[0, 0, 0, 0]] * 2
    for pose, z in zip(poses, [1.5 - study._INSET, 3.5], strict=True):
        np.testing.assert_allclose(pose, _BASE + center + [0, 0, z], atol=1e-12, rtol=0)


def test_inverted_plane_is_a_proper_rotation_and_keeps_probe_order():
    turns = study._turns(_NORMAL, 4)
    np.testing.assert_allclose(np.linalg.det(turns), 1.0)
    # A half turn about y then a quarter turn about z.
    moved = _BASE[:, [1, 0, 2]] * -1
    order = [1, 2, 0, 3]
    grid, _, _, winners, poses = study._scan(
        _BASE[None], moved[order], [*_ORDER, order], np.zeros(3), turns
    )
    assert grid.min() < 1e-12
    assert winners == [[0, 1, 1, 1]] * 2
    np.testing.assert_allclose(poses, [moved, moved], atol=1e-12)
    with pytest.raises(ValueError, match="correspondence"):
        study._scan(_BASE[None], moved[:4], [[0, 0, 1, 3]], np.zeros(3), turns)


def test_off_grid_optimum_is_bracketed_across_the_full_turn_boundary():
    t = -np.pi / 8
    matrix = np.array(
        [[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]]
    )
    target = _BASE[:4] @ matrix.T + [0, 0, 3.49]
    grid, _, lower, _, _ = study._scan(
        _BASE[None], target, _ORDER, np.zeros(3), study._turns(_NORMAL, 8)
    )
    upper = grid.min(axis=(0, 1, 2))
    assert np.all(lower <= [1.99, 0.0])
    assert np.all(upper > [2.0, 0.0])
    assert study._classify(lower[0], upper[0]) == "unresolved"
    assert study._classify(2.0, 2.0) == "reachable"
    assert study._classify(2.0, 2.1) == "unresolved"
    assert study._classify(2.01, 2.1) == "excluded"


def test_displacement_can_change_the_best_ring():
    bases = np.stack([_BASE, _BASE + [2, 0, 0]])
    grid, _, _, winners, poses = study._scan(
        bases, _BASE[:4] + [3, 0, 0], _ORDER, np.zeros(3), study._turns(_NORMAL, 4)
    )
    assert grid[0, 0, 0, 0] > 1
    assert winners[0][0] == 1 and winners[1][0] == 0
    np.testing.assert_allclose(poses[0], poses[1], atol=1e-12)


def _saved(free, observed):
    return {
        "reference": "fixture",
        "lower_bounds": study.cdk._record(np.full(4, free), "rmsd"),
        "observations": {
            arm: {"best": study.cdk._record(np.full(4, observed), "rmsd")}
            for arm in study.placement._ARMS
        },
    }


def test_consistency_with_free_fit_previous_generation_and_radius_ordering():
    fit = _saved(1.0, 2.4)
    grid = np.tile([2.1, 1.8], (4, 1))
    study._check_bounds(fit, grid, grid - 0.01, grid + study._INSET)
    for other in [_saved(1.9, 2.4), _saved(1.0, 1.8)]:
        with pytest.raises(ValueError, match="Inconsistent"):
            study._check_bounds(other, grid, grid - 0.01, grid)
    for wrong in (grid[:, ::-1], grid * float("nan")):
        with pytest.raises(ValueError, match="Inconsistent"):
            study._check_bounds(fit, wrong, wrong - 0.01, wrong)
    with pytest.raises(ValueError, match="Inconsistent"):
        study._check_bounds(fit, grid, grid - 0.01, grid + 0.05)


def test_disk_screen_and_two_proteins_use_each_actual_witness():
    ligand = benzene()
    query = from_ligand(ligand, features=["aromatic ring"], radius="4 angstrom")
    series = msm.extract(ligand, structure_indices=[0] * 96)
    msm.set(series, structure_id=list(map(str, range(96))))
    xyz = study.cdk._values(msm.get(ligand, coordinates=True))[0]
    center = xyz[:6].mean(0)
    normal = np.linalg.svd(xyz[:6] - center)[2][-1]
    fit = dict(_saved(0.0, 4.0), permutations=[list(range(6))])
    schedule = {"ring_atom_indices": [list(range(6))], "ring_index_by_pose": [0] * 96}
    target = xyz[:6] + normal * 3.0
    proteins = {"1HCK": target[:1], "1HCL": np.array([[80.0, 0.0, 0.0]])}
    data = study._compound(
        series,
        schedule,
        fit,
        target,
        proteins,
        study.PoseEvaluator(query),
        center,
        normal,
        study._turns(normal, 8),
    )
    assert data["status"] == ["reachable"] * 8
    assert data["proteins"]["1HCK"]["accepted"] == [True, False] * 4
    assert data["proteins"]["1HCL"]["accepted"] == [True] * 8
    with pytest.raises(ValueError, match="parallel"):
        study._bases(series, schedule, np.linalg.svd(xyz[:6] - center)[2][0])
    with pytest.raises(ValueError, match="ring schedule"):
        study._bases(series, dict(schedule, ring_index_by_pose=[0]), normal)


def test_original_oriented_poses_must_match_prepared_copy(tmp_path, monkeypatch):
    from hashlib import sha256

    name = "freeze/original/DTQ.h5msm"
    path = tmp_path / name
    path.parent.mkdir(parents=True)
    path.write_bytes(b"oriented")
    pin = sha256(path.read_bytes()).hexdigest()
    pins = {name: pin, "prepared/DTQ.h5msm": pin}
    monkeypatch.setattr(msm.h5msm, "read", lambda file: file)
    assert study._oriented(tmp_path, pins, "DTQ") == path
    pins[name] = "changed"
    with pytest.raises(ValueError, match="oriented"):
        study._oriented(tmp_path, pins, "DTQ")


def test_reject_unverified_panel(tmp_path):
    (tmp_path / "SHA256SUMS").write_text("changed\n")
    with pytest.raises(ValueError, match="digest|SHA|checksum"):
        study._diagnose(tmp_path, tmp_path)
