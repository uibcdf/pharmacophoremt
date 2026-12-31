"""Regression tests for the ten decisions on receptor ensembles."""

import json
from importlib.util import find_spec
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from devtools.ensemble_decisions import _controls, _paired, _pose_panels, _sensitivity
from devtools.ensemble_kinetics import _blind, _counts, _forecast, _lags, _summarize
from devtools.fkbp12_ensemble import _project, _targets
from devtools.fkbp51_starting_waters import _run
from devtools.perturbed_pharmacophores import _kinetic_controls, _noise
from devtools.tests.scientific._cookbook import replay

_DATA = Path(__file__).resolve().parents[3] / "devguide/evidence"


def _get(name):
    return json.loads((_DATA / f"{name}_20261231.json").read_text())


def test_two_experimental_comparisons_both_fits():
    rows = _get("zinc_coordination")["results"]
    assert {(r["code"], r["fit"]) for r in rows} == {
        (c, f) for c in ["2CBA", "1CA2", "3KS3"] for f in ["local", "chain"]
    }
    for r in rows:
        assert r["eligible"] and all(1.8 <= d <= 2.4 for d in r["coordinating_A"])
        assert r["probe_shift_A"] < 0.106 and r["metal_shift_A"] < 0.095
        assert r["clearance_preserved"] and r["margin_A"] > 0
        assert all(r["matched"].values()) and r["nearest"] == [199, "OG1"]


def test_rigid_placement_and_clearance_use_same_structure():
    x = np.array([[0, 0, 0], [0.1, 0, 0], [0, 1, 0], [0, 0, 1], [0.3, 0, 0.02]], float)
    rot = Rotation.from_rotvec([0.4, -1, 0.5])
    y = x.copy()
    y[4, 2] = 0.2
    inputs = np.stack([x, rot.apply(y) + 2])
    mapping = dict(
        anchors=[0, 2, 3],
        ca=[0, 2, 3],
        pairs=np.array([[0, 1]]),
        heavy=np.array([0, 2, 3, 4]),
    )
    result = _project(inputs, x, mapping)
    np.testing.assert_allclose(result["targets"][:, 0], [[0.30, 0, 0]] * 2, atol=1e-12)
    np.testing.assert_allclose(result["margins"][:, 0], [-0.1, 0.08], atol=1e-12)
    np.testing.assert_array_equal(result["nearest"][:, 0], [4, 4])
    assert _summarize(result, result["targets"][0])["joint"] == 1
    inputs[1, 1] = inputs[1, 0]
    with pytest.raises(ValueError, match="X-H"):
        _targets(inputs, mapping["pairs"])


def test_lineage_and_joint_occupancy():
    x = _get("fkbp12_kinetics")
    elastic = x["pharmacophore"]["elastic"]
    assert len(elastic) == 13
    assert x["accepted"] == [0, 1, 2, 10]
    for r in elastic:
        assert r["accepted"] == (
            r["max_bond_delta_nm"] <= 0.03 and r["new_close_pairs"] == 0
        )
        if r["accepted"]:
            assert r["nearest_class"] == 2 and r["inside_R1_p95"]
            assert r["clear"] == [False, True, True]
        if r["index"]:
            assert r["rms_nm"] == pytest.approx(0.04, abs=1e-6)
    assert [r["joint"] for r in x["summary"]] == [4, 1, 3]
    check = _get("fkbp12_crosscheck")
    assert check["n_probes"] == 10 and check["native_representatives"] == 4
    assert (
        max(check["unit_max_delta"].values()) < 1e-9
        and check["max_target_error_nm"] < 2e-6
    )


def test_partition_noise_and_charge_abstention():
    measurements = _noise()
    assert measurements == _get("perturbed_pharmacophores")["noise"]
    assert all(r["missing"] == 800 for r in measurements["lost"].values())
    assert measurements["midpoint"]["epsilon"]["tie"] == 4000
    assert measurements["jitter60"]["kmeans"]["false_switches"] == 411
    assert (
        measurements["jitter15"]["grid0"]["assigned"]
        > measurements["jitter15"]["grid25"]["assigned"]
    )


def test_exchange_threshold_and_missing_history():
    for exits, status in [
        (49, "insufficient exchanges"),
        (50, "candidate"),
        (100, "fast"),
    ]:
        c = np.array([[5000 - exits, exits], [exits, 5000 - exits]])
        assert _blind(c)["status"] == status
    with pytest.raises(ValueError, match="complete"):
        _lags(np.array([1, -1, 2]))


@pytest.mark.skipif(
    find_spec("metabasis") is None,
    reason="requires the separately verified Metabasis wheel",
)
def test_provider_at_all_offsets_and_no_crossings_over_gaps():
    assert _kinetic_controls() == _get("perturbed_pharmacophores")["kinetics"]
    np.testing.assert_array_equal(
        _counts([[0], [1, 0, 0, 1, -1, 1, 1, 0], [0, 0]], 2, 2), [[0, 1], [2, 0]]
    )
    np.testing.assert_array_equal(_counts([[0], [1, -1, 1]], 2, 2), np.zeros((2, 2)))


def test_blind_controls_and_selective_losses():
    x = _get("perturbed_pharmacophores")["kinetics"]
    for key, n in [("four", 2), ("unequal", 3)]:
        fit = x[key]["fit"]
        assert fit["same_partition"] and fit["status"] == "candidate"
        assert len(set(fit["labels"])) == n
    assert x["short"]["fit"]["status"] == "insufficient rows"
    assert x["fast"]["fit"]["status"] == "one group"
    c = x["censoring"]
    assert c["random"]["1"]["eligible"] == c["selective"]["1"]["eligible"]
    assert [c[k]["1"]["crossings"] for k in ("complete", "random", "selective")] == [
        407,
        406,
        0,
    ]


def test_real_lags_and_support_do_not_qualify_a_markov_model():
    x = _get("fkbp12_kinetics")
    for name in ("pharmacophore", "protein"):
        space = x[name]
        for i, rows in enumerate(space["lags"]):
            assert sum(space["occupancy"][i]) == 10000
            for lag, row in rows.items():
                counts = np.array(row["counts"])
                assert counts.sum() == 10000 - int(lag)
                assert all(counts.sum(axis=1) > 0)
                if lag == "1":
                    assert _blind(counts) == space["discovery"][i]
    p = x["pharmacophore"]
    assert {r["status"] for r in p["discovery"]} == {"fast"}
    test = p["lags"][2]
    assert max(test["10"]["row_tv"]) > 0.1
    assert test["5"]["predecessor_max_tv"] > 0.15
    assert test["50"]["tau_ps"] > 2 * test["1"]["tau_ps"]
    table = np.array(x["contingency"])
    np.testing.assert_array_equal(table.sum(axis=0), x["protein"]["occupancy"][2])
    np.testing.assert_array_equal(table.sum(axis=1), p["occupancy"][2])
    assert p["forecast"]["n"] == x["protein"]["forecast"]["n"] == 9990
    assert p["forecast"]["brier"] < x["protein"]["forecast"]["brier"]
    assert len(x["test_blocks"]) == 10


def test_replay_with_only_observations_and_physical_times():
    from devtools.verify_pharmacophore_partition import _replay

    clusters = np.arange(10000) % 4
    targets = np.zeros((10000, 3, 3))
    targets[:, 1, 1] = clusters * 0.1
    margins = np.full((10000, 3), 0.04)
    ps = np.arange(1, 10001) * 10
    y, details = _replay([(targets, margins, ps)])
    assert len(set(y[0, :4])) == 4
    np.testing.assert_array_equal(y[0], y[0, :4][clusters])
    assert details[0]["outside_training_p95"] == 0
    assert details[0]["counts"]["10"].sum() == 9990
    result = _get("fkbp12_partition")
    assert result["verified_labels"] == 30000 and result["verified_matrices"] == 12
    assert [r["outside_training_p95"] for r in result["replicas"]] == [502, 401, 1344]
    with pytest.raises(AssertionError):
        _replay([(targets, margins, ps + 10)])


def test_forecast_honors_time_direction_and_empty_rows():
    y = np.array([True, False, True, True])
    known = np.array([0, 1, 1, 2])
    test = np.array([0, 3, 1, 2])
    f = _forecast(known, test, y, y, 1)
    assert f["probabilities"] == [0.0, 1.0, None, None]
    assert f["n"] == 2 and f["requested"] == 3 and f["brier"] == 0
    assert f["persistence"] == 0.5
    with pytest.raises(ValueError, match="complete"):
        _forecast(known, -test, y, y, 1)


def test_paired_water_inventories():
    records = _get("fkbp51_starting_waters")
    for name, observed in _run().items():
        saved = records[name]
        a, b = saved["wet"].pop("inventory"), saved["depleted"].pop("inventory")
        assert a["waters"] == b["waters"] + 1 and a["atoms"] == b["atoms"] + 1
        assert (
            a["unresolved_protein_positions"] == b["unresolved_protein_positions"] > 0
        )
        assert observed == saved
        assert saved["wet"]["short_contact"] == (name == "7APQAB")
        assert bool(saved["wet"]["path_via"]) == name.startswith("7APQ")
        assert not saved["depleted"]["path_via"]


def test_numerical_policy_preserves_bounds_but_changes_members():
    x = _get("ensemble_decisions")
    assert x["panels"] == _pose_panels() and x["cdk2"] == _sensitivity()
    strict, zero = (x["cdk2"][k] for k in ("independent", "zero"))
    assert strict["lists"] == zero["lists"] == 288
    assert strict["membership_changed"] == 0 and zero["membership_changed"] == 2
    assert strict["uncertain_boundary"] == zero["uncertain_boundary"] == 17
    assert sum(r["poses"] for r in x["provider"].values()) == 91
    for row in {**x["provider"], **x["panels"]}.values():
        assert row.get("first", 0) * row.get("later", 0) == 0


def test_paired_admission_and_unknown_outcomes():
    x = _controls()
    assert x == _get("ensemble_decisions")["l99a"]
    assert set(x["duplicate"]["expected_binders"].values()) == {0}
    assert x["original"]["expected_fp"] == 1.5
    assert x["bootstrap"]["intervals"]["binder_recovery_at_matched_rate"][0] == 0.0
    rows = json.loads(
        (_DATA / "receptor_ensemble_l99a_paired_result_20261201.json").read_text()
    )["compounds"]
    with pytest.raises(ValueError, match="Repeated"):
        _paired(rows + rows[:1])
    with pytest.raises(ValueError, match="both assay"):
        _paired(rows[:1])
    with pytest.raises(ValueError, match="overlap"):
        _paired(rows, used_series={rows[0]["series"]})
    entry = rows[0]["arms"]["static"]
    entry["attempted"] -= 1
    with pytest.raises(ValueError, match="budget"):
        _paired(rows)
    entry["missing_poses"] = 1
    assert _paired(rows) == dict(
        paired=None, unresolved=[[rows[0]["identity"], "static"]]
    )


def test_prepared_context_explains_recovery():
    from devtools.edited_caffeine import _require_context

    _require_context({"runtime": 1}, {"runtime": 1})
    with pytest.raises(ValueError, match="differs in runtime.*empty directory"):
        _require_context({"runtime": 1}, {"runtime": 2})


@pytest.mark.parametrize("name", ["fkbp12_ensemble", "ensemble_decisions"])
def test_both_lessons(name):
    replay(name + ".ipynb")
