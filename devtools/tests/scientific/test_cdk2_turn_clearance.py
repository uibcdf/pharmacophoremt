"""Controls for resolving angular intervals left by the CDK2 minimum test."""

import molsysmt as msm
import numpy as np
import pytest

from devtools import compare_cdk2_turn_clearance as alternate
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.modeler import from_ligand
from pharmacophoremt.screening import PoseEvaluator
from tests.test_reference_ligand import benzene


def _orbit(radius, protein, **options):
    xyz = np.array([[radius, 0.0, 0.0]])
    return alternate._search(
        xyz,
        np.zeros(3),
        np.array([0.0, 0.0, 1.0]),
        xyz,
        [[0]],
        np.asarray(protein),
        **options,
    )


def test_a_narrow_feasible_arc_needs_more_than_the_initial_midpoints():
    protein = [[12.0, 0.0, 0.0]]
    first, _ = _orbit(12.0, protein, levels=1)
    assert first == {"status": "unresolved", "tested": 16}
    with puw.context(standard_units=["pm", "fs"]):
        row, witness = _orbit(12.0, protein)
        angle = puw.QuantityRecord.from_dict(row["angle"]).to_quantity(
            field="angle", unit="radian"
        )
        actual = puw.get_value(angle, to_unit="radian")
        rmsd = alternate.prior._read_length(row["rmsd"], "rmsd")
    assert row["status"] == "witness" and row["tested"] > 16
    assert 1.2 <= rmsd <= 2.0
    np.testing.assert_allclose(rmsd, np.linalg.norm(witness - protein))
    np.testing.assert_allclose(
        witness[0], 12 * np.array([np.cos(actual), np.sin(actual), 0.0])
    )


def test_separate_clearances_do_not_imply_a_common_turn():
    a, b = [0.8, 0, 0], [-0.8, 0, 0]
    for point in (a, b):
        row, _ = _orbit(0.8, [point])
        assert row["status"] == "witness"
    # Even the angle equidistant from both gives only sqrt(2) * 0.8.
    row, witness = _orbit(0.8, [a, b])
    assert row["status"] == "excluded" and witness is None


def test_tangency_cannot_be_discarded_and_distant_atoms_do_not_veto():
    row, witness = _orbit(0.6, [[0.6, 0, 0]])
    assert row["status"] == "unresolved" and witness is None
    row, _ = _orbit(0.6, [[100.0, 0, 0]])
    assert row["status"] == "witness"
    with pytest.raises(ValueError, match="Nonfinite"):
        _orbit(0.6, [[np.nan, 0, 0]])


def test_witness_is_checked_again_with_the_full_disk_and_both_proteins():
    ligand = benzene()
    series = msm.extract(ligand, structure_indices=[0] * 96)
    query = from_ligand(ligand, features=["aromatic ring"], radius="4 angstrom")
    xyz = alternate.cdk._values(msm.get(ligand, coordinates=True))[0]
    proteins = {"1HCK": np.array([[2.5, 0, 0]]), "1HCL": np.array([[0.0, 0, 7.0]])}
    assert np.linalg.norm(xyz[0] - proteins["1HCK"]) < 1.2
    schedule = {"ring_atom_indices": [list(range(6))], "ring_index_by_pose": [0] * 96}
    data = alternate._revisit(
        series,
        schedule,
        [47],
        xyz,
        [list(range(6))],
        proteins,
        PoseEvaluator(query),
    )
    assert set(data) == {"47"}
    row = data["47"]
    assert row["status"] == "witness" and row["assignment"]
    assert all(x["accepted"] == [True] for x in row["proteins"].values())
    check = alternate.prior._read_length(row["coordinates"], "coordinates")
    assert 0 < np.linalg.norm(check - xyz) / np.sqrt(6) <= 2.0
    np.testing.assert_allclose(
        alternate.cdk._values(msm.get(series, coordinates=True))[47], xyz
    )


def test_reject_an_unpaired_minimum_file_before_opening_the_panel(tmp_path):
    path = tmp_path / "results.json"
    path.write_text("{}")
    with pytest.raises(ValueError, match="Digest mismatch"):
        alternate._diagnose(tmp_path, tmp_path, tmp_path, path)


def test_combined_vetoes_preserve_absolute_indices_and_skip_distant_positions():
    hit = ["excluded"] * 96
    for i in (2, 17, 48, 95):
        hit[i] = "reachable"
    hit[53] = "unresolved"
    screen = {
        "status": hit,
        "proteins": {
            "1HCK": {"clear": [i in {2, 17} for i in range(96)]},
            "1HCL": {"clear": [i in {17, 48} for i in range(96)]},
        },
    }
    assert alternate._vetoes(screen, combined=True) == [2, 48, 95]
    screen["proteins"]["1HCL"]["clear"].pop()
    with pytest.raises(ValueError):
        alternate._vetoes(screen, combined=True)


def test_alternate_turns_start_at_fitted_centers_without_moving_the_original_series():
    original = msm.extract(benzene(), structure_indices=[0] * 96)
    xyz = alternate.cdk._values(msm.get(original, coordinates=True)).copy()
    moved = xyz + np.linspace(-1.5, 1.5, 96)[:, None, None] * np.array([1, 0, 0])
    with puw.context(standard_units=["pm", "fs"]):
        record = {"coordinates": alternate.cdk._record(moved, "coordinates")}
        fitted = alternate._at_combined_positions(original, record)
        np.testing.assert_allclose(
            alternate.cdk._values(msm.get(fitted, coordinates=True)), moved, atol=1e-10
        )
        np.testing.assert_allclose(
            alternate.cdk._values(msm.get(original, coordinates=True)), xyz, atol=1e-10
        )
        record["coordinates"] = alternate.cdk._record(moved[:-1], "coordinates")
        with pytest.raises(ValueError, match="Invalid combined coordinates"):
            alternate._at_combined_positions(original, record)


def test_combined_input_cannot_be_swapped_for_a_turn_only_run(tmp_path, monkeypatch):
    from hashlib import sha256

    path = tmp_path / "results.json"
    path.write_bytes(b"{}")
    monkeypatch.setattr(alternate, "_RESULTS", sha256(path.read_bytes()).hexdigest())
    with pytest.raises(ValueError, match="Digest mismatch"):
        alternate._diagnose(tmp_path, tmp_path, tmp_path, path, combined=True)
