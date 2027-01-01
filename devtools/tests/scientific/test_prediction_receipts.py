"""Review the aggregate #218 evidence without opening the licensed trajectories."""

import json
from pathlib import Path

import numpy as np
import pytest

from devtools.fkbp_prediction_study import _decisions
from devtools.tests.scientific._cookbook import replay


def test_primary_against_raw_scores_and_variance_decomposition():
    case = json.loads(
        (
            Path(__file__).resolve().parents[3]
            / "devguide/evidence/fkbp_prediction_20261231.json"
        ).read_bytes()
    )
    assert case["checks"]["unit_arrays"] == 304
    assert case["checks"]["reconstructed_forecasts"] == 176
    assert case["checks"]["max_array_error"] < 1e-9
    inputs = {}
    for entry, roles in case["primary"].items():
        inputs[entry] = {}
        for role, record in roles.items():
            inputs[entry][role] = {"100": record}
            assert (record["origins"], record["possible"], record["block_n"]) == (
                9980,
                9990,
                980,
            )
            assert sum(record["support"]["label"]) == 9980
            scores = case["brier"][entry][role]["100"]
            for method, parts in case["exploratory_bias_100ps"][entry][role].items():
                expected = parts["mean_error"] ** 2 + parts["centered_error"]
                assert scores[method] == pytest.approx(expected, abs=1e-12)
            for pair, contrast in record["contrasts"].items():
                a, b = pair.split("-")
                assert contrast["delta"] == pytest.approx(
                    scores[a] - scores[b], abs=1e-12
                )
                blocks = np.asarray(contrast["blocks"])
                assert contrast["improved"] == np.count_nonzero(blocks < 0)
                omitted = [np.delete(blocks, i).mean() for i in range(10)]
                assert contrast["omit_range"] == pytest.approx(
                    [min(omitted), max(omitted)]
                )
    assert case["decisions"] == _decisions(inputs)
    assert not any(item["advance"] for item in case["decisions"].values())
    assert (
        inputs["3kz7_A"]["forward"]["100"]["contrasts"]["history-present"]["improved"]
        == 9
    )


def test_prediction_lesson():
    example = replay("fkbp_prediction.ipynb")
    assert example["train"].max() < example["valid"].min()
    assert example["example"](2)[1] < 0.001
    example["plt"].close(example["fig"])


def test_pose_lesson():
    example = replay("panel_choices.ipynb")
    assert example["limits"]([s[1] for s in example["returned"]]) == (-3, 0)
