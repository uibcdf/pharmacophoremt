"""Regression controls for the FKBP time series and the elastic projection."""

import json
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from devtools.fkbp_directions import _check_names, _vectors
from devtools.fkbp_partition import (
    _history,
    _nearest,
    _paired,
    _predictions,
    _prototypes,
    _rates,
    _survival,
    _vector,
    _voxels,
    _windows,
)
from devtools.tests.scientific._cookbook import replay
from devtools.verify_fkbp_transfer import _compare

_DATA = Path(__file__).resolve().parents[3] / "devguide/evidence"
_RESULT = json.loads((_DATA / "fkbp_transfer_20261231.json").read_text())


def test_atom_mapping_only_allows_explicit_digit_relocation():
    typed = [(7, "THR", "1HG2"), (8, "VAL", "CA")]
    assert _check_names(typed, [(7, "THR", "HG21"), typed[1]]) == [0]
    for name in ("HG22", "1HG1", "CG21"):
        with pytest.raises(ValueError):
            _check_names(typed, [(7, "THR", name), typed[1]])
    with pytest.raises(ValueError):
        _check_names(typed, typed[::-1])
    with pytest.raises(ValueError):
        _check_names([(8, "VAL", "1CG2")], [(8, "VAL", "CG21")])


def test_signed_donors_rotate_without_translation_and_do_not_flip():
    x = np.array([[0.0, 0, 0], [0, 0.1, 0], [0, 0, 1], [1, 0, 0], [0, 0.3, 0.05]])
    r = Rotation.from_euler("xyz", [0.7, -1.0, 0.5])
    new = x.copy()
    new[1, 1] *= -1
    mapping = dict(
        pairs=np.array([[0, 1]]),
        heavy=np.array([0, 2, 3, 4]),
        ca=[0, 2, 3],
        anchors=[0, 2, 3],
    )
    obs = _vectors(np.stack([x, r.apply(x) + [3, 4, 5], new]), x, mapping)
    for key in ("directions", "whole_directions"):
        np.testing.assert_allclose(
            obs[key][:, 0], [[0, 1, 0], [0, 1, 0], [0, -1, 0]], atol=1e-11
        )
    assert obs["margins"][0, 0] < 0 < obs["margins"][2, 0]


def test_radius_ties_and_cap():
    x = np.array([[0.0], [0.35], [0.36], [0.6], [2.0]])
    centers = _prototypes(x, cap=2)
    np.testing.assert_equal(centers, x[[0, 2]])
    labels, _ = _nearest(np.array([[0.18], [0.36], [2.0]]), centers, 0.35)
    np.testing.assert_array_equal(labels, [-2, 1, -1])


def test_grid_fits_only_training_and_withholds_ambiguous_axes():
    x = dict(
        targets=np.zeros((3, 3, 3)),
        directions=np.tile([1.0, 0.0, 0.0], (3, 3, 1)),
        margins=np.ones((3, 3)),
    )
    novel = {k: v.copy() for k, v in x.items()}
    novel["directions"][0, 1] = [-1, 0, 0]
    novel["directions"][1, 1] = [0.5, -0.5, 0]
    novel["margins"][2, 0] = -1
    y, v = _voxels([x, novel], np.zeros((3, 3)), 0.2)
    assert len(v) == 1
    np.testing.assert_array_equal(y, [[0, 0, 0], [-1, -2, -1]])
    assert _vector(x).shape == (3, 21)
    assert _vector(x, directional=False).shape == (3, 12)


def test_count_gaps_at_every_offset_and_keep_unsupported_predictions_missing():
    labels = np.array([0, 0, -1, 1, 1, 1, 0, 0])
    events = np.array([0, 1, 0, 1, 0, 1, 0, 1])
    np.testing.assert_array_equal(_windows(labels, 2), [False] * 3 + [True] * 3)
    rates, support = _rates(labels, events, 2, k=2, minimum=3)
    np.testing.assert_array_equal(support, [0, 3])
    assert np.isnan(rates[0]) and rates[1] == pytest.approx(2 / 3)
    np.testing.assert_allclose(
        _predictions(labels, rates, k=2), [np.nan] * 3 + [2 / 3] * 3
    )
    assert _paired(events, np.full(8, np.nan), events)["delta"] is None


def test_a_return_is_not_uninterrupted():
    y = np.array([0, 1, 0, 0, 0, 1])
    assert _survival(y, 2) == dict(
        windows=4, same_endpoints=2, uninterrupted=1, returned=1
    )
    assert _survival(y, 1)["returned"] == 0


def test_history_uses_predecessor_and_forecasts_the_future():
    y = np.repeat(np.tile([0, 0, 1, 1], 40), 10)
    score = _history([y] * 3, [y] * 3)
    assert score["n"] == len(y) - 20 and score["first"] == 0
    assert score["second"] > 0.24


def test_units_compare_discrete_calls_exactly():
    assert _compare([0.4, True], [0.4 + 1e-13, True]) < 1e-9
    with pytest.raises(ValueError):
        _compare({"kept": True}, {"kept": 1})
    with pytest.raises(ValueError):
        _compare({"kept": True}, {"kept": False})


@pytest.mark.parametrize(
    "key,atoms,bonds,H,new",
    [("2ppp_A", 1665, 1684, 0, [12, 12, 3]), ("3kz7_A", 1904, 1926, 178, [12, 11, 0])],
)
def test_mapped_inventory_and_elastic_acceptance(key, atoms, bonds, H, new):
    inventory = json.loads((_DATA / "fkbp_inventory_20261231.json").read_text())[key]
    assert len(inventory["rows"]) == 3
    for row in inventory["rows"]:
        t = row["tpr"]
        assert (t["protein_atoms"], t["bonds"], t["renamed_h"]) == (atoms, bonds, H)
        assert not t["msm_native_names"] and "unverified" in t["mapping_status"]
        assert row["xtc"]["initial_max_delta_nm"] < 1e-6
    case = _RESULT[key]
    assert case["native"]["count"] == 4 and case["native"]["max_error_nm"] < 2e-6
    assert [r["passed"] for r in case["elastic"].values()] == new
    assert all(not r["extra"] for r in case["elastic"].values())
    assert _RESULT["checks"]["arrays"] == 220
    assert _RESULT["checks"]["max_array_difference"] < 1e-9


@pytest.mark.parametrize(
    "key,common,held", [("2ppp_A", 3484, 327), ("3kz7_A", 4910, 1729)]
)
def test_replicated_decisions_and_coverage(key, common, held):
    r = _RESULT[key]
    f = r["forecast"]
    assert f["primary"]["n"] == 9990 and not f["primary"]["passes"]
    assert -0.002 < f["primary"]["delta"] < 0
    assert f["common_n"] == common
    assert sum(sum(row) for row in r["overlap"]) == 10000
    for method, metrics in f["models"].items():
        assert f["paired"][method]["n"] == metrics["scored"]
        assert common <= metrics["scored"] <= metrics["eligible_windows"] <= 9990
    g = r["groups"]
    assert {x["status"] for x in g["groups"]} == {"fast"}
    assert max(g["cross_row_tv"]["10"]) > 0.10
    assert g["survival"]["10"]["uninterrupted"] == held
    assert all(
        m["returned"] + m["uninterrupted"] == m["same_endpoints"]
        for m in g["survival"].values()
    )


def test_transfer_is_a_different_test_from_refitting():
    external = _RESULT["transfer"]["replicas"]
    assert [x["outside"] for x in external] == [4045, 3443, 2311]
    assert [x["comparison"]["delta"] < 0 for x in external] == [True, True, False]
    assert all(x["comparison"]["n"] == 9990 for x in external)


def test_trajectory_lesson():
    replay("fkbp_transfer.ipynb")
