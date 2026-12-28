"""Small offline checks for the shared 187L receptor comparison."""

import csv

import numpy as np
import pytest

from devtools import compare_187l_receptors as pilot


@pytest.mark.parametrize(
    "field",
    [
        "protein_to_trajectory_atom_indices",
        "protein_to_carrier_atom_indices",
        "structure_id",
        "time_ps",
        "chemical_state_index",
    ],
)
def test_changed_correspondence_is_never_accepted_as_a_geometric_miss(field):
    mapping = dict(
        protein_sha256=pilot._PROTEIN,
        protein_to_carrier_atom_indices=list(range(2637)),
        protein_to_trajectory_atom_indices=list(range(2637)),
        structure_id=["0", "10", "20"],
        time_ps=[0, 0.01, 0.02],
        chemical_state_index=[0, 0, 0],
    )
    pilot._check_axis(mapping)
    if field == "chemical_state_index":
        mapping[field][-1] = 1
    else:
        mapping[field].reverse()
    with pytest.raises(ValueError, match="mapping"):
        pilot._check_axis(mapping)


def test_split_bond_is_rejected_before_fitting():
    bonds = np.array([[0, 1]])
    xyz = np.array([[[0.02, 0, 0], [0.92, 0, 0]]])
    with pytest.raises(ValueError, match="periodic"):
        pilot._check_bonds(xyz, bonds, np.eye(3)[None])
    xyz[0, 1, 0] = 0.12
    np.testing.assert_allclose(pilot._check_bonds(xyz, bonds, np.eye(3)[None]), [[0.1]])


def test_transform_checks_nonanchors_and_refuses_reflections():
    xyz = np.array([[[1.0, 0, 0], [0, 1, 0], [0, 0, 0], [0, 0, 1]]])
    rotation = np.array([[0, -1.0, 0], [1, 0, 0], [0, 0, 1]])
    moved = xyz @ rotation.T + 1
    record = dict(
        structure_index=0,
        reference_structure_index=0,
        length_unit="nm",
        rotation=rotation,
        translation=[1, 1, 1],
        rotation_center=[0, 0, 0],
        rmsd=0,
    )
    pilot._check_fit(xyz, moved, moved[0], [0, 1, 2], [record])
    bad = moved.copy()
    bad[0, 3, 2] += 0.01
    with pytest.raises(AssertionError):
        pilot._check_fit(xyz, bad, moved[0], [0, 1, 2], [record])
    with pytest.raises(ValueError, match="transform"):
        pilot._check_fit(
            xyz, moved, moved[0], [0, 1, 2], [record | dict(rotation=-rotation)]
        )


def test_same_member_must_clear_the_probe_and_the_exclusions():
    ref = np.array([[0.0, 0, 0], [1, 0, 0]])
    shifts, first = pilot._support(
        ref, ref + [[0, 0, 0], [0.06, 0, 0]], np.array([[0, 0.1, 0]])
    )
    np.testing.assert_allclose(shifts, [0, 0.06])
    assert first.tolist() == [False, False]
    _, second = pilot._support(ref, ref[::-1], np.array([[0, 1, 0]]))
    assert not second.any()
    _, third = pilot._support(ref, ref, np.array([[0, 0.1, 0]]))
    assert third.tolist() == [False, True]
    with pytest.raises(ValueError, match="boundary"):
        pilot._support(ref, ref, np.array([[0.12, 0, 0]]))


def test_published_comparison_counts_the_root_once_and_recovers_manual_geometry():
    with pilot._PILOT.with_name("187l_common_receptor_20261227.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert [r["member"] for r in rows] == ["static-0", "md-1", "md-2", "anm-1", "anm-2"]
    assert [r["step"] for r in rows] == ["0", "10", "20", "", ""]
    assert [r["time_ps"] for r in rows] == ["0.0", "0.01", "0.02", "", ""]
    old = pilot._previous()
    for row in rows:
        assert row["supported"] == "5" and row["blocked_centers"] == "0"
        if row["step"]:
            assert all(
                row[k] == old[row["step"]][k]
                for k in [
                    "rms_change_nm",
                    "max_change_nm",
                    "probe",
                    "exclusion",
                    "signed_change_nm",
                ]
            )
    assert [
        max(float(v) for k, v in r.items() if k.endswith("_shift_nm")) for r in rows
    ] == pytest.approx(
        [0, 0.001003389, 0.002521670, 0.005830248, 0.009285351], abs=1e-9, rel=0
    )
