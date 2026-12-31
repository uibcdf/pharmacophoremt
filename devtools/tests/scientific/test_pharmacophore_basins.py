"""Check recovery independently of node IDs and compare like forecasts (#211)."""

import json
from importlib.util import find_spec
from itertools import permutations
from pathlib import Path

import numpy as np
import pytest

from devtools.pharmacophore_basins import (
    _benchmark,
    _pairing,
    _partition,
    _sample,
    _vocabulary,
)
from devtools.tests.scientific._cookbook import replay

_EVIDENCE = Path(__file__).resolve().parents[3] / "devguide/evidence"

_RECORD = json.loads((_EVIDENCE / "pharmacophore_basins_20261231.json").read_text())


def test_all_model_orders_and_negative_controls():
    exact = np.array(
        [[999, 1, 1, 999], [1, 999, 999, 1], [1, 999, 999, 1], [999, 1, 1, 999]]
    )
    for perm in permutations(range(4)):
        matrix = exact[np.ix_(perm, perm)]
        groups = _pairing(matrix, analytical=True)
        assert groups["fractions"] == [0.001, 0.5, 0.5]
        assert {frozenset(perm[i] for i in group) for group in groups["groups"]} == {
            frozenset([0, 3]),
            frozenset([1, 2]),
        }
        assert _pairing(matrix * 20)["groups"] == groups["groups"]
    assert _RECORD["exact"] == _pairing(exact, analytical=True)
    assert _RECORD["independent"]["status"] == "no slow split"
    assert _RECORD["short"]["status"] == "insufficient"
    for key in ("independent", "short"):
        assert _RECORD[key]["groups"] is None
    assert _pairing(np.zeros((4, 4), int))["status"] == "insufficient"


def test_resolution_costs_and_hidden_labels():
    models, emission, ids = _vocabulary()
    assert ids == _RECORD["order"]
    observed = _partition(models)
    results = _RECORD["partitions"]
    for name, result in observed.items():
        assert result["labels"] == results[name]["labels"]
    medoids = [p for k, p in results.items() if "medoids" in k]
    assert sorted(x["loss"] for x in medoids) == pytest.approx([1 / 3] * 4 + [1] * 2)
    assert all(
        x["profile"] == results["steric/epsilon"]["profile"]
        for x in medoids
        if x["loss"] < 1
    )
    for name, trial in results.items():
        if "kmeans" in name and name[-1].isdigit():
            assert trial["ties"] == 2 and sorted(
                trial["labels"].count(i) for i in (0, 1)
            ) == [1, 3]
    assert results["joint/grid400"]["profile"] == results["chemical/epsilon"]["profile"]
    for name in ("joint/epsilon", "joint/grid100", "joint/kmeans"):
        assert len(set(results[name]["labels"])) == 4
        fit = _RECORD["training"][results[name]["profile"]]
        assert fit["pairwise_correct"] == 6 and fit["status"] == "supported"
        assert sorted(
            sorted(emission.tolist().index(i) for i in block) for block in fit["groups"]
        ) == [[0, 3], [1, 2]]


def test_independent_lag_counts_support_and_mixing():
    fit = _RECORD["training"]["0123"]
    _, emission, _ = _vocabulary()

    def counts(x, k):
        return np.bincount((4 * x[:, :-k] + x[:, k:]).ravel(), minlength=16).reshape(
            4, 4
        )

    train = counts(emission[_sample(1100)], 1)
    np.testing.assert_array_equal(train, fit["counts"])
    np.testing.assert_array_equal(
        [[train[np.ix_(i, j)].sum() for j in fit["groups"]] for i in fit["groups"]],
        fit["grouped_counts"],
    )
    test = fit["test"]
    np.testing.assert_allclose(test["mixing"], 0.5, atol=0.02)
    assert test["exit_rate"]["mean"] == pytest.approx(0.001, rel=0.2)
    draws = _sample(3100)
    truth = np.isin(draws, [0, 3])
    for lag in (1, 100, 1000):
        result = test["windows"][str(lag)]
        np.testing.assert_array_equal(
            counts(emission[draws], lag), result["direct_counts"]
        )
        assert result["same"]["mean"] == pytest.approx((1 + 0.998**lag) / 2, abs=0.08)
        assert result["survival"]["mean"] == pytest.approx(0.999**lag, abs=0.08)
        # Count wholly contained windows in constant runs, including terminal runs.
        eligible = sum(
            np.maximum(
                0, np.diff(np.r_[0, np.flatnonzero(np.diff(row)) + 1, len(row)]) - lag
            ).sum()
            for row in truth
        )
        assert result["survival"]["mean"] == pytest.approx(
            eligible / (8 * (50000 - lag))
        )


def test_forecast_coverage_and_paired_uncertainty():
    for key, profile in _RECORD["forecasts"].items():
        assert "unsupported" not in profile
        for k, trial in profile["scores"].items():
            assert (
                trial["eligible"] == 8 * (50000 - int(k)) and trial["coverage"] == 1.0
            )
            for name in ("direct", "propagated"):
                gain = trial["gain"][name]
                difference = trial["paired"][name]
                assert len(difference) == 8
                assert gain["se"] == pytest.approx(
                    np.std(difference, ddof=1) / np.sqrt(8)
                )
                assert gain["mean"] == pytest.approx(
                    trial["brier"]["frequency"]["mean"] - trial["brier"][name]["mean"]
                )
                if key == "0123" and k == "100":
                    assert gain["mean"] > 0.10
                if len(set(key)) == 1:
                    # Direct uses the eligible future times. Propagation uses
                    # the full contemporaneous sample, including both ends.
                    future = np.isin(_sample(3100)[:, int(k) :], [0, 3]).astype(float)
                    calibration = np.isin(_sample(2100), [0, 3])
                    p = (
                        calibration[:, int(k) :].mean()
                        if name == "direct"
                        else calibration.mean()
                    )
                    assert trial["brier"][name]["mean"] == pytest.approx(
                        ((future - p) ** 2).mean()
                    )
    if find_spec("metabasis") is not None:
        assert _benchmark() == _RECORD


def test_worked_example():
    replay("pharmacophore_basins.ipynb")
