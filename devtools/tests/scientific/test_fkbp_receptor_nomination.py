import json

import numpy as np
import pytest

from devtools.fkbp12_ensemble import _sha
from devtools.fkbp_receptor_nomination import _isolated, _select_slots
from devtools.fkbp_receptor_nomination_inputs import _grid
from devtools.receive_fkbp_receptor_nomination import _open_run, _score, _verify_score


def test_window_grid_excludes_previous_trajectories_by_time_on_both_sides():
    schedule = _grid([6500, 19500])
    assert 5000 in schedule[5000]
    assert set(range(5500, 7500, 500)).isdisjoint(schedule[5000])
    assert 7500 in schedule[5000]
    assert 20000 not in schedule[20000]
    assert 20500 in schedule[20000]


def test_nomination_policies_leave_empty_slots_after_spatial_deduplication():
    def point(x, gap=0.012, admissible=True):
        return dict(tip_nm=[x, 0, 0], clearance_nm=gap, structural=admissible)

    population = dict(
        blocked=point(0.30, gap=0),
        geometry=point(0.32, admissible=False),
        near=point(0.0),
        copy=point(0.02),
        far=point(0.30),
    )
    assert _select_slots(population) == ["near", "far"]
    assert _select_slots(population, [0.30, 0, 0]) == ["far", "copy"]


def test_open_run_ignores_isolated_positive_frames():
    margins = np.array([0.01, 0, 0.005, 0.006, 0, 0.007, 0.006, 0.005, 0, 0.009])
    np.testing.assert_array_equal(
        _open_run(margins),
        [False, False, True, True, False, True, True, True, False, False],
    )


def test_class_hit_requires_the_same_frame_and_a_qualifying_open_run():
    times = np.arange(10, 70, 10)
    tips = np.array(
        [[0, 0, 0], [0.25, 0, 0], [0.06, 0, 0], [0, 0, 0], [0.04, 0, 0], [0, 0, 0]]
    )
    labels = np.array([2, -2, 2, 3, 2, 2])
    margins = np.array([0.01, 0, 0.006, 0.005, 0.008, 0])
    positive = _open_run(margins)
    slots = [dict(tip_nm=[0, 0, 0], label=2)]
    row = _score(slots, tips[positive], labels[positive], times[positive])
    assert row["first_hit_ps"] == [40, 40, 30]
    assert row["first_class_hit_ps"] == [None, 50, 30]
    _verify_score(row, slots, tips, labels, margins, times)
    closed = _score(slots, tips[:0], labels[:0], times[:0])
    assert closed["alerts"] and closed["first_hit_ps"] == [None] * 3


def test_parent_package_rejects_changed_coordinates(tmp_path):
    artifact = tmp_path / "coordinates.npz"
    artifact.write_bytes(b"fixed package")
    receipt = tmp_path / "parents.json"
    payload = dict(input_hashes={artifact.name: _sha(artifact)})
    receipt.write_text(json.dumps(payload))
    assert _isolated(tmp_path, receipt) == payload
    artifact.write_bytes(b"changed")
    with pytest.raises(ValueError, match="Altered isolated input"):
        _isolated(tmp_path, receipt)
