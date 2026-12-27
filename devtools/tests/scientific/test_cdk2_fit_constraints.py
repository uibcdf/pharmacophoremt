"""Offline controls for evaluating the CDK2 crystal-guided fits."""

from hashlib import sha256

import molsysmt as msm
import numpy as np
import pytest

from devtools import compare_cdk2_fit_constraints as study
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.modeler import from_ligand
from tests.test_reference_ligand import benzene


def test_non_self_inverse_mapping_moves_hydrogens_without_fitting_them():
    xyz = np.random.default_rng(194).normal(size=(4, 8, 3))
    xyz[:, :5] = xyz[0, :5]
    order = [1, 2, 0, 4, 3]
    moved = xyz[:, :, [1, 2, 0]] + np.array([10.0, -7.0, 2.0])
    target = moved[0, order]
    before = xyz.copy()
    with puw.context(standard_units=["pm", "fs"]):
        fitted = study._reconstruct(xyz, target, [order])
    np.testing.assert_allclose(fitted, moved, atol=1e-10, rtol=0)
    np.testing.assert_array_equal(xyz, before)
    with pytest.raises(ValueError, match="correspondence"):
        study._reconstruct(xyz, target, [[0, 1, 2, 3, 3]])


def test_mapping_and_symmetry_are_distinct_without_a_second_fit():
    target = np.array([[0.0, 0.0, 0.0], [3.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    maps = [[0, 1, 2], [1, 0, 2]]
    xyz = np.tile(target, (8, 1, 1)) + [0.0, 0.0, 2.0]
    expected = np.tile([2.0, np.sqrt(10.0)], (4, 1))
    mapped, symmetry, best = study._errors(xyz, target, maps, expected)
    np.testing.assert_allclose(mapped, expected.ravel())
    np.testing.assert_allclose(symmetry, 2.0)
    assert best.tolist() == [0] * 8
    expected[2, 1] += 0.01
    with pytest.raises(ValueError, match="Changed mapped"):
        study._errors(xyz, target, maps, expected)
    with pytest.raises(ValueError, match="Incomplete panel"):
        study._errors(xyz[:-1], target, maps, expected)


def test_disk_screen_repeats_topology_but_tests_each_new_position():
    ligand = benzene()
    evaluator = study.PoseEvaluator(
        from_ligand(ligand, features=["aromatic ring"], radius="4 angstrom")
    )
    four = msm.extract(ligand, structure_indices=[0] * 4)
    base = study.cdk._values(msm.get(four, coordinates=True))
    xyz = np.repeat(base, 2, axis=0)
    xyz[1::2, :, 0] += 4.01
    xyz[2::4] = xyz[2::4][:, :, [0, 2, 1]]
    _, assignments = study._screen(four, xyz, 2, evaluator)
    assert [bool(a) for a in assignments] == [True, False, False, False] * 2
    assert sorted(assignments[0]["atom_indices"]) == list(range(6))
    np.testing.assert_array_equal(
        study.cdk._values(msm.get(four, coordinates=True)), base
    )


def test_receptor_clearance_is_inclusive_and_independent_of_the_other_checks(
    monkeypatch,
):
    distances = np.full((4, 2, 3), 9.0)
    distances[:, 1, 2] = [1.2, 1.199999, 2.8, 3.0]
    monkeypatch.setattr(study.cdk, "_distances", lambda *args: distances)
    args = (
        np.zeros((4, 2, 3)),
        np.zeros((3, 3)),
        np.array([True, True, False, True]),
        np.array([True, True, True, False]),
    )
    record = study._protein(*args)
    assert record["clear"] == [True, False, True, True]
    assert record["accepted"] == [True, False, False, False]
    assert record["ligand_atom_indices"] == [1] * 4
    assert record["protein_atom_indices"] == [2] * 4
    distances[3, 0, 0] = np.nan
    with pytest.raises(ValueError, match="Incomplete protein"):
        study._protein(*args)


def test_secondary_clash_does_not_veto_primary_fit_or_change_cutoff():
    ligand = benzene()
    query = from_ligand(ligand, features=["aromatic ring"], radius="4 angstrom")
    series = msm.extract(ligand, structure_indices=[0] * 96)
    msm.set(series, structure_id=list(map(str, range(96))))
    target = study.cdk._values(msm.get(ligand, coordinates=True))[0]
    expected = {
        "permutations": [list(range(6))],
        "reference": "test",
        "fit_errors": study.cdk._record(np.zeros((4, 1)), "rmsd"),
    }
    proteins = {"1HCK": np.array([[0.0, 0.0, 3.0]]), "1HCL": target[[1]]}
    with puw.context(standard_units=["pm", "fs"]):
        saved = study._compound(
            series, target, expected, proteins, study.PoseEvaluator(query)
        )
    assert saved["close"] == [True] * 4
    assert saved["proteins"]["1HCK"]["accepted"] == [True] * 4
    assert saved["proteins"]["1HCL"]["accepted"] == [False] * 4
    np.testing.assert_allclose(
        study.prior._read_length(saved["proteins"]["1HCL"]["minimum"], "minimum"),
        0.0,
        atol=1e-10,
    )


def test_archives_are_checked_before_opening_molecular_files(tmp_path, monkeypatch):
    (tmp_path / "SHA256SUMS").write_bytes(b"")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._diagnose(tmp_path, tmp_path / "absent")
    monkeypatch.setattr(study.conformers, "_MANIFEST", sha256(b"").hexdigest())
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._diagnose(tmp_path, tmp_path)
