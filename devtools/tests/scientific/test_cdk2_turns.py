"""Offline controls for full-circle turns about the selected CDK2 ring."""

from hashlib import sha256

import molsysmt as msm
import numpy as np
import pytest

from devtools import compare_cdk2_turns as turns
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.modeler import from_ligand
from tests.test_reference_ligand import benzene


def test_mapping_can_change_after_a_turn_and_hydrogens_follow_it():
    center = np.array([7.0, -3.0, 1.0])
    normal = np.array([1.0, -2.0, 3.0]) / np.sqrt(14)
    u = np.array([2.0, 1.0, 0.0]) / np.sqrt(5)
    v = np.cross(normal, u)
    a = np.array([0.03, 2.0, 4.2, 5.1])

    def ring(offset):
        return (
            center + np.cos(a + offset)[:, None] * u + np.sin(a + offset)[:, None] * v
        )

    xyz = np.stack([ring(0), ring(0)])
    angle = -2.01437
    maps = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
    target = ring(angle)[maps[1]] + 0.75 * normal
    errors = np.linalg.norm(xyz[0, maps] - target, axis=(1, 2)) / np.sqrt(3)
    assert errors.argmin() == 0
    with puw.context(standard_units=["pm", "fs"]):
        best, angles, winners, moved = turns._minimum(
            xyz,
            np.tile(center, (2, 1, 1)),
            np.stack([normal, -normal]),
            target,
            maps,
            np.full(2, errors.min()),
        )
    np.testing.assert_allclose(best, 0.75, atol=1e-12, rtol=0)
    np.testing.assert_allclose(angles, [angle, -angle], atol=1e-12, rtol=0)
    assert winners.tolist() == [1, 1]
    np.testing.assert_allclose(moved, np.stack([ring(angle)] * 2), atol=1e-12)
    np.testing.assert_array_equal(xyz[0], ring(0))


def test_constant_error_keeps_the_zero_turn_and_the_first_mapping():
    xyz = np.array([[[0, 0, 1.0], [0, 0, -1.0], [2.0, 0, 0]]])
    best, angles, winners, moved = turns._minimum(
        xyz,
        np.zeros((1, 1, 3)),
        np.array([[0, 0, 1.0]]),
        np.zeros((2, 3)),
        [[0, 1], [1, 0]],
        np.ones(1),
    )
    assert (best.tolist(), angles.tolist(), winners.tolist()) == ([1], [0], [0])
    np.testing.assert_array_equal(moved, xyz)


def test_bad_mapping_and_changed_zero_turn_are_rejected():
    args = (
        np.zeros((1, 3, 3)),
        np.zeros((1, 1, 3)),
        np.array([[0, 0, 1.0]]),
        np.zeros((3, 3)),
    )
    for maps in ([], [[2, 1, 2]]):
        with pytest.raises(ValueError, match="correspondence"):
            turns._minimum(*args, maps, np.ones(1))
    with pytest.raises(ValueError, match="Zero turn"):
        turns._minimum(*args, [[0, 1, 2]], np.ones(1))
    with pytest.raises(ValueError, match="Incomplete"):
        turns._minimum(*args, [[0, 1, 2]], np.array([np.nan]))


def test_groups_partition_the_starting_indices_at_the_inclusive_cutoff():
    errors = np.array([2.01, 4.0, 2.0, 5.0, 5.0])
    spin = np.array([2.0, 3.0, 2.0, 3.0, 1.0])
    shift = np.array([2.01, 2.0, 1.0, 4.0, 1.5])
    floor = np.ones(5)
    assert turns._compare(errors, spin, shift, floor) == {
        "turn_only": [0],
        "translation_only": [1],
        "both": [2, 4],
        "neither": [3],
    }
    for bad in (spin[:-1], spin * np.nan, -spin, spin - 0.2, spin + 0.1):
        with pytest.raises(ValueError, match="placement bounds"):
            turns._compare(errors, bad, shift, floor)


def test_selected_ring_plane_follows_the_four_conformer_schedule():
    xyz = np.vstack([np.eye(3), np.eye(3) * [1, 1, 2] + [7, 1, 0]])
    series = np.tile(xyz, (96, 1, 1)) + np.arange(96)[:, None, None]
    ids = np.arange(96) // 4 % 2
    schedule = {
        "ring_atom_indices": [[0, 1, 2], [3, 4, 5]],
        "ring_index_by_pose": ids.tolist(),
    }
    with puw.context(standard_units=["pm", "fs"]):
        centers, axes = turns._planes(puw.quantity(series / 10, "nm"), schedule)
    for i, j in enumerate(ids):
        group = series[i, schedule["ring_atom_indices"][j]]
        np.testing.assert_allclose(centers[i, 0], group.mean(0))
        np.testing.assert_allclose((group - centers[i, 0]) @ axes[i], 0, atol=1e-12)
    np.testing.assert_allclose(np.linalg.norm(axes, axis=1), 1.0)
    schedule["ring_index_by_pose"][4] = 0
    with pytest.raises(ValueError, match="ring schedule"):
        turns._planes(None, schedule)


def test_screen_keeps_source_indices_disk_failures_and_both_proteins():
    system = benzene()
    query = from_ligand(system, features=["aromatic ring"], radius="4 angstrom")
    evaluator = turns.PoseEvaluator(query)
    series = msm.extract(system, structure_indices=[0] * 6)
    xyz = turns.cdk._values(msm.get(series, coordinates=True)).copy()
    xyz[4, :, 0] += 4.1
    proteins = {"1HCK": np.array([[0, 0, 5.0]]), "1HCL": xyz[2, [0]]}
    assert turns._screen(series, xyz, [], 6, proteins, evaluator) is None
    record = turns._screen(series, xyz, [2, 4], 6, proteins, evaluator)
    assert record["indices"] == [2, 4]
    assert [bool(a) for a in record["assignments"]] == [True, False]
    assert record["proteins"]["1HCK"]["clear"] == [True, True]
    assert record["proteins"]["1HCK"]["accepted"] == [True, False]
    assert record["proteins"]["1HCL"]["clear"] == [False, True]
    assert record["proteins"]["1HCL"]["accepted"] == [False, False]
    with pytest.raises(ValueError, match="one fitted position"):
        turns.fixed._screen_indices(series, xyz, [3], evaluator)


def test_saved_angles_and_lengths_are_explicit_under_a_different_unit_policy():
    source = benzene()
    query = from_ligand(source, features=["aromatic ring"], radius="4 angstrom")
    series = msm.extract(source, structure_indices=[0] * 96)
    xyz = turns.cdk._values(msm.get(source, coordinates=True))[0]
    schedule = {"ring_atom_indices": [list(range(6))], "ring_index_by_pose": [0] * 96}
    target = xyz[:, [1, 0, 2]] * [-1, 1, 1] + [0, 0, 2.25]
    errors = np.full(96, np.linalg.norm(xyz - target) / np.sqrt(6))
    row = {
        "aligned_coordinates": turns.cdk._record(target, "coordinates"),
        "rmsds": turns.cdk._record(errors, "rmsd"),
    }
    fit = {
        "reference": "test",
        "permutations": [list(range(6))],
        "lower_bounds": turns.cdk._record(np.zeros(4), "rmsd"),
    }
    with puw.context(standard_units=["pm", "fs"]):
        report = turns._compound(
            series, schedule, row, fit, row["rmsds"], {}, turns.PoseEvaluator(query)
        )
        q = puw.QuantityRecord.from_dict(report["angle"]).to_quantity(
            field="angle", unit="radian"
        )
        np.testing.assert_allclose(puw.get_value(q, to_unit="degree"), 90)
        np.testing.assert_allclose(
            turns.prior._read_length(report["minimum"], "rmsd"), 2.25
        )
    assert report["screen"] is None
    assert report["groups"]["neither"] == list(range(96))


def test_check_all_three_archive_identities_before_opening_the_panel(
    tmp_path, monkeypatch
):
    (tmp_path / "SHA256SUMS").write_bytes(b"")
    for owner, name in (
        (turns.conformers, "_MANIFEST"),
        (turns.fixed, "_FITS"),
        (turns, "_TILT"),
    ):
        with pytest.raises(ValueError, match="Digest mismatch"):
            turns._diagnose(tmp_path, tmp_path, tmp_path)
        monkeypatch.setattr(owner, name, sha256(b"").hexdigest())
