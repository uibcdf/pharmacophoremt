"""Local controls for the fixed placement budget. No archived inputs required."""

from hashlib import sha256

import numpy as np
import pytest

from devtools import compare_cdk2_placement as study
from pharmacophoremt import pyunitwizard as puw


def test_midpoints_cover_each_ring_and_conformer_uniformly():
    schedule = study._plan({})["angles"]
    q = puw.QuantityRecord.from_dict(schedule).to_quantity(field="angle", unit="degree")
    angles = np.asarray(puw.get_value(q, to_unit="degree"))
    np.testing.assert_array_equal(angles[:4], [1.875, 140.625, 279.375, 58.125])
    np.testing.assert_array_equal(np.sort(angles), np.arange(96) * 3.75 + 1.875)
    for period in (4, 8, 12):
        for first in range(period):
            row = np.sort(angles[first::period])
            steps = np.diff(np.append(row, row[0] + 360))
            np.testing.assert_array_equal(steps, 3.75 * period)


def test_separate_turn_and_shift_with_nondefault_units():
    # Nonzero query center and axial offsets. The second structure rotates backwards.
    xyz = np.array(
        [[[13.0, 0.0, 1.0], [11.0, 0.0, 1.0]], [[13.0, 0.0, 1.0], [11.0, 0.0, 1.0]]]
    )
    with puw.context(standard_units=["pm", "fs"]):
        source = puw.quantity(xyz.copy(), "angstrom")
        query = puw.quantity(np.array([1.0, 0.0, 0.0]), "nm")
        centers = puw.quantity(np.array([[[1200.0, 0.0, 100.0]]] * 2), "pm")
        rotations = study._rotations(
            np.array([0.0, 0.0, 1.0]), puw.quantity([90.0, -90.0], "degree")
        )
        variants = study._variants(source, centers, query, rotations)
        np.testing.assert_array_equal(puw.get_value(source, to_unit="angstrom"), xyz)
        for key, expected in {
            "turn": [[12.0, 1.0, 1.0], [12.0, -1.0, 1.0]],
            "shift": [[11.0, 2.0, 1.0], [9.0, 2.0, 1.0]],
            "combined": [[10.0, 3.0, 1.0], [10.0, 1.0, 1.0]],
        }.items():
            actual = puw.get_value(variants[key], to_unit="angstrom")
            np.testing.assert_allclose(actual[0], expected, atol=1e-12, rtol=0)
            np.testing.assert_allclose(
                actual[1], np.asarray(expected) * [1.0, -1.0, 1.0], atol=1e-12, rtol=0
            )


def test_centers_follow_four_conformer_blocks():
    xyz = np.zeros((96, 6, 3))
    xyz[:, :, 0] = np.arange(6)
    xyz[:, :, 1] = np.arange(96)[:, None]
    source = puw.quantity(xyz, "angstrom")
    placement = {
        "ring_atom_indices": [[0, 1, 2], [3, 4, 5]],
        "ring_index_by_pose": [0] * 4 + [1] * 4,
    }
    placement["ring_index_by_pose"] *= 12
    centers = study._centers(source, placement)
    values = puw.get_value(centers, to_unit="angstrom")
    assert values.shape == (96, 1, 3)
    np.testing.assert_allclose(values[:, 0, 0], ([1] * 4 + [4] * 4) * 12)
    np.testing.assert_allclose(values[:, 0, 1], np.arange(96))
    placement["ring_index_by_pose"][4] = 0
    with pytest.raises(ValueError, match="ring schedule"):
        study._centers(source, placement)


def test_four_rules_start_from_identical_primary_pool():
    contacts = {
        "1HCK": [[], [0], [3], [], [7], [4, 6]] + [None] * 90,
        "1HCL": [[], None, [0], [6], [7], [6]] + [[4]] * 90,
    }
    orders = study._all_orders(contacts)
    assert orders == {
        "shared": [4, 5, 1, 2, 3, 0],
        "either": [1, 2, 3, 4, 5, 0],
        "each": [2, 4, 5, 1, 3, 0],
        "same": [4, 5, 2, 1, 3, 0],
    }
    assert study._choices(orders)["each"] == {"1": [2], "5": [2, 4, 5, 1, 3]}
    assert study._choices(study._all_orders({"1HCK": [None] * 96, "1HCL": [[]] * 96}))[
        "same"
    ] == {"1": [], "5": []}
    contacts["1HCK"].pop()
    with pytest.raises(ValueError, match="complete"):
        study._all_orders(contacts)


def test_changed_plan_and_missing_arm_block_readback(tmp_path):
    path = tmp_path / "plan.json"
    study.cdk._write(path, study._plan({"original": "abc"}))
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._readback(tmp_path / "missing", tmp_path, "0" * 64, tmp_path)
    with pytest.raises(ValueError, match="placement files"):
        study._preflight(tmp_path, sha256(path.read_bytes()).hexdigest())
    plan = study._plan(dict.fromkeys(study._ARMS, "a" * 64))
    plan["angles"]["values"][0] = 0.0
    study.cdk._write(path, plan)
    with pytest.raises(ValueError, match="angles"):
        study._preflight(tmp_path, sha256(path.read_bytes()).hexdigest())


def test_altered_prefix_is_rejected_before_loading_molecules(tmp_path):
    contacts = {"1HCK": [[]] * 96, "1HCL": [[]] * 96}
    orders = study._all_orders(contacts)
    row = {"contacts": contacts, "orders": orders, "choices": study._choices(orders)}
    row["choices"]["each"]["5"].reverse()
    folder = tmp_path / "combined"
    folder.mkdir()
    study.cdk._write(
        folder / "orders.json", {"panel": dict.fromkeys(study.cdk._PANEL, row)}
    )
    pin = sha256((folder / "orders.json").read_bytes()).hexdigest()
    path = tmp_path / "plan.json"
    study.cdk._write(path, study._plan(dict.fromkeys(study._ARMS, pin)))
    with pytest.raises(ValueError, match="order or prefix"):
        study._preflight(tmp_path, sha256(path.read_bytes()).hexdigest())
