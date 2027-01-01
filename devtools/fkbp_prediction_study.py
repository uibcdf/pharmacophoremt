"""Replay #218 on one unit branch of the retained #216 collection."""

import argparse
import json
from pathlib import Path

import numpy as np

from devtools.fkbp_partition import _paired
from devtools.fkbp_prediction import _LAGS, _features, _forecast, _origins, _rival
from devtools.fkbp_recurrence import _check_inputs
from devtools.fkbp_transfer import _load

_ENTRIES = ("2ppp_A", "3kz7_A")
_ROLES = {"forward": (2, 3), "reverse": (3, 2)}
_PAIRS = (
    ("class", "raw"),
    ("boundary", "raw"),
    ("boundary", "class"),
    ("continuous", "raw"),
    ("radial", "current"),
    ("present", "raw"),
    ("present", "current"),
    ("present", "radial"),
    ("history", "present"),
    ("history", "permuted"),
)
_CRITERIA = dict(
    boundary=["boundary-raw"],
    continuous=["continuous-raw"],
    present=["present-raw", "present-current"],
    history=["history-present", "history-permuted"],
)


def _source(root, unit, entry):
    base = root / unit / entry
    kin = root / f"{unit}-kin" / entry
    centers = _load(kin / "models.npz")["directional"]
    source = _load(kin / "labels.npz")
    ref = _load(base / "reference.npz")["targets"][0, 2]
    rows = {}
    for i in (1, 2, 3):
        trace = _load(base / f"R{i}.npz")
        np.testing.assert_array_equal(trace["ps"], np.arange(1, 10001) * 10)
        np.testing.assert_allclose(
            np.linalg.norm(trace["directions"], axis=2), 1, atol=1e-9, rtol=0
        )
        row = _features(trace, ref, centers)
        np.testing.assert_array_equal(row["label"], source["directional"][i - 1])
        np.testing.assert_array_equal(row["event"], source["events"][i - 1])
        order = np.array([2, 3, 1, 0])
        y, r, h = _rival(row["continuous"], centers[order])
        np.testing.assert_array_equal(order[y], row["label"])
        np.testing.assert_array_equal(order[r], row["rival"])
        np.testing.assert_allclose(h, row["depth"], rtol=0, atol=1e-10)
        rows[i] = row
    return rows


def _score(events, lag, prediction):
    origins = _origins(0, len(events), lag)
    y = events[origins + lag]
    scores = {}
    for name, p in prediction.items():
        if p.shape != y.shape or not np.all((0 <= p) & (p <= 1)):
            raise ValueError("Missing or invalid probability")
        scores[name] = float(np.mean((p - y) ** 2))
    # All ten blocks have the same number of complete windows.
    ids = (
        np.stack([_origins(j, j + 1000, lag) for j in range(0, len(events), 1000)])
        - origins[0]
    )
    contrasts = {}
    for a, b in _PAIRS:
        pair = _paired(y, prediction[a], prediction[b])
        diff = (prediction[a] - y) ** 2 - (prediction[b] - y) ** 2
        blocks = diff[ids].mean(axis=1)
        left = (blocks.sum() - blocks) / (len(blocks) - 1)
        contrasts[f"{a}-{b}"] = dict(
            delta=pair["delta"],
            blocks=blocks.tolist(),
            improved=int((blocks < 0).sum()),
            omit_range=[float(left.min()), float(left.max())],
        )
    return dict(
        origins=len(y),
        possible=len(events) - lag,
        coverage=len(y) / (len(events) - lag),
        positives=int(y.sum()),
        block_n=ids.shape[1],
        brier=scores,
        contrasts=contrasts,
    )


def _decisions(results):
    decision = {}
    for name, keys in _CRITERIA.items():
        checks = {}
        for entry in _ENTRIES:
            a, b = (results[entry][role]["100"] for role in _ROLES)
            for k in keys:
                primary = a["contrasts"][k]
                checks[f"{entry}/{k}"] = dict(
                    coverage=min(a["coverage"], b["coverage"]) >= 0.95,
                    effect=primary["delta"] <= -0.002,
                    blocks=primary["improved"] >= 7,
                    reversal=b["contrasts"][k]["delta"] < 0,
                )
        decision[name] = {
            "advance": all(all(row.values()) for row in checks.values()),
            "checks": checks,
        }
    return decision


def _study(root, unit, dest):
    _check_inputs(root)
    dest.mkdir()
    results = {}
    for entry in _ENTRIES:
        rows = _source(root, unit, entry)
        results[entry] = {}
        for role, (fit, evaluate) in _ROLES.items():
            print(entry, role, flush=True)
            scores = results[entry][role] = {}
            for lag in _LAGS:
                p, coefficients, fit_info = _forecast(rows[fit], rows[evaluate], lag)
                scores[str(10 * lag)] = {
                    **_score(rows[evaluate]["event"], lag, p),
                    **fit_info,
                }
                np.savez_compressed(
                    dest / f"{entry}-{role}-{10 * lag}.npz",
                    origins=_origins(0, 10000, lag),
                    **p,
                    **{"coef_" + k: v for k, v in coefficients.items()},
                )
    report = dict(results=results, decisions=_decisions(results))
    with (dest / "report.json").open("x") as stream:
        print(json.dumps(report, indent=2, allow_nan=False), file=stream)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transfer", type=Path)
    parser.add_argument("unit", choices=("nm", "ang"))
    parser.add_argument("new_output", type=Path)
    args = parser.parse_args()
    _study(args.transfer, args.unit, args.new_output)
