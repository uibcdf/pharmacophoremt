"""Offline checks for whole-protein clearance and the signed 187L paths."""

import csv

import numpy as np
import pytest

from devtools import measure_187l_modes as study


def test_new_blocker_and_clear_point_follow_atoms_through_a_rigid_fit_and_reordering():
    atoms = np.array([8, 3, 20])
    xyz = np.array([[0.3, 0, 0], [0, -0.08, 0], [0, 0, 0.3]])
    rotation = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]])
    translation = np.array([1, 1, -2])
    for probe, clear in [(np.zeros(3), False), (np.array([0, 0.2, 0]), True)]:
        for order, moved in [([0, 1, 2], False), ([2, 0, 1], True)]:
            points, center = xyz[order], probe
            if moved:
                points = points @ rotation + translation
                center = probe @ rotation + translation
            ids = atoms[order]
            masks = study._masks(ids, [8, 20], [8])
            distances = np.linalg.norm(points - center, axis=1)
            result = study._nearest(distances, ids, masks)
            assert result["site"][0] == [8, 20]
            assert result["site"][2] > 0
            assert result["outside"][0] == result["whole"][0] == [3]
            assert (result["whole"][2] > 0) == clear


def test_tie_across_partitions_preserves_all_limiting_identities():
    atoms = np.array([7, 5, 3, 10])
    result = study._nearest(
        np.array([0.1, 0.1 + 5e-13, 0.1, 0.2]), atoms, study._masks(atoms, [7, 10], [7])
    )
    assert result["whole"][0] == [3, 5, 7]
    assert result["outside"][0] == [3, 5]
    assert result["whole"][2] == pytest.approx(-0.02)


@pytest.mark.parametrize(
    "atoms,site,donors",
    [
        ([0, 1, 1], [0], [0]),
        ([0, 1], [0, 0], [0]),
        ([0, 1], [0, 2], [0]),
        ([0, 1], [0], [1]),
        ([0, 1], [0, 1], [0]),
        ([-1, 0], [0], [0]),
        ([0, 1], [], []),
    ],
)
def test_broken_partition_stops_measurement(atoms, site, donors):
    with pytest.raises(ValueError, match="partition"):
        study._masks(np.asarray(atoms), site, donors)


@pytest.mark.parametrize(
    "bad", [np.nan, np.inf, -0.1, 0.12, 0.12 - 5e-13, 0.12 + 5e-13]
)
def test_invalid_or_ambiguous_distance_does_not_become_a_verdict(bad):
    atoms = np.array([0, 1])
    with pytest.raises(ValueError, match="distances|boundary"):
        study._nearest(np.array([0.2, bad]), atoms, study._masks(atoms, [0], [0]))


def test_center_and_sphere_have_different_thresholds():
    assert study._sphere_relation(-0.06) == "inside_one"
    assert study._sphere_relation(-0.049985802) == "intersects"
    assert study._sphere_relation(0.01) == "intersects"
    assert study._sphere_relation(0.06) == "outside_all"
    for gap in (-0.05, 0.05, 0.05 + 5e-13, -0.05 + 5e-13):
        with pytest.raises(ValueError, match="sphere boundary"):
            study._sphere_relation(gap)


def _rows(name):
    path = study.pilot._PILOT.with_name(f"187l_{name}_20261228.csv")
    with path.open() as stream:
        return list(csv.DictReader(stream))


def test_whole_protein_decisions_and_obstructions_by_identity():
    rows, modes = _rows("clearance"), _rows("modes")
    assert len(rows) == 25 and len(modes) == 60
    assert list(dict.fromkeys(r["member"] for r in rows)) == [
        "static-0",
        "md-1",
        "md-2",
        "anm-1",
        "anm-2",
    ]
    expected = {
        "LEU84": ("ASN81-OD1", "1", "intersects"),
        "VAL87": ("LYS83-O", "1", "outside_all"),
        "ALA99": ("ARG95-O", "0", "inside_one"),
        "VAL111": ("GLY107-O", "0", "inside_one"),
        "LEU118": ("PHE114-O", "0", "inside_one"),
    }
    for i, row in enumerate(rows + modes):
        assert row["probe"] == list(expected)[i % 5]
        atom, clear, sphere = expected[row["probe"]]
        if row["member"] == "mode-5-0" and row["probe"] == "ALA99":
            sphere = "intersects"
        assert row["moving_sphere"] == sphere
        assert row["within_sphere"] == row["fixed_site_supported"] == "1"
        assert row["fixed_whole_supported"] == clear
        for kind in ("fixed", "moving"):
            assert row[f"{kind}_site_clear"] == "1"
            assert row[f"{kind}_whole_atoms"] == row[f"{kind}_outside_atoms"] == atom
            assert row[f"{kind}_whole_clear"] == clear
            if row["member"] == "static-0":
                assert row["fixed_whole_distance_nm"] == row["moving_whole_distance_nm"]


def test_signed_paths_preserve_the_shared_reference_and_duplicate_proposal():
    modes = _rows("modes")
    assert [(r["member"], float(r["coefficient_nm"])) for r in modes[::5]] == [
        (f"mode-{mode}-{i}", delta)
        for mode in (0, 2, 5)
        for i, delta in [(0, -0.04), (1, -0.02), (3, 0.02), (4, 0.04)]
    ]
    for original, repeated in zip(_rows("clearance")[15:20], modes[:5], strict=True):
        for key in original.keys() - {"member", "structure_index"}:
            assert original[key] == repeated[key]
    peak = max(modes, key=lambda r: float(r["shift_nm"]))
    assert (peak["member"], peak["probe"]) == ("mode-2-0", "LEU84")
    assert float(peak["shift_nm"]) == pytest.approx(0.0101, abs=1e-5)
