"""Independently check FKBP trajectories and reduce #217 to noncoordinate evidence."""

import argparse
import json
from pathlib import Path

import numpy as np

from devtools.fkbp_transfer import _load
from devtools.verify_fkbp_transfer import _compare


def _runs(y, k):
    # Use contiguous segment lengths rather than overlapping masks.
    change = np.flatnonzero(y[:-1] != y[1:]) + 1
    starts = np.r_[0, change]
    lengths = np.diff(np.r_[starts, len(y)])
    return int(np.maximum(0, lengths[y[starts] >= 0] - k).sum())


def _check_series(series, record):
    n = 0
    for name, method in record["kinetics"].items():
        for y, stats in zip(series[name], method["replicas"], strict=True):
            prefix = np.r_[0, (y < 0).cumsum()]
            for tag, r in stats.items():
                lag = int(tag)
                good = prefix[lag + 1 :] == prefix[: -(lag + 1)]
                counts = np.bincount(
                    4 * y[:-lag][good] + y[lag:][good], minlength=16
                ).reshape(4, 4)
                np.testing.assert_array_equal(counts, r["counts"])
                stayed = _runs(y, lag)
                expected = [int(counts.sum()), stayed, int(counts.trace()) - stayed]
                observed = [
                    r["survival"][k] for k in ("assessed", "stayed", "returned")
                ]
                if observed != expected:
                    raise ValueError("Visit and transition counts disagree")
                n += 1
    return n


def _verify_forecast(series, events, predictions):
    # Both original trajectories are fully observed. Verify per-state rates
    # and the matrix forecast using repeated multiplication instead of powers.
    if (series["raw"] < 0).any():
        raise ValueError("The frozen experiment requires full raw observations")
    count = 0
    for method in ("raw", "last", "double", "consecutive", "visits"):
        cal, test = series[method][1:]
        target = events[1]
        for k in (1, 5, 10, 50):
            direct = predictions[f"{method}_{k}"]
            for j in range(4):
                section = target[k:][cal[:-k] == j]
                expected = section.mean() if len(section) >= 50 else np.nan
                np.testing.assert_allclose(
                    direct[test[:-k] == j], expected, rtol=0, atol=1e-12
                )
            if not np.isnan(direct[test[:-k] < 0]).all():
                raise ValueError("Prediction before first observation")
            count += 1
            if method == "visits":
                continue
            current = np.array([target[cal == i].mean() for i in range(4)])
            # Use the actual output at each state after k conditional expectations.
            neighbors = [cal[1:][(cal[:-1] == i) & (cal[1:] >= 0)] for i in range(4)]
            for _ in range(k):
                current = np.array([current[idx].mean() for idx in neighbors])
            projected = predictions[f"{method}_propagated_{k}"]
            np.testing.assert_allclose(
                projected, np.r_[current, np.nan][test[:-k]], rtol=0, atol=1e-12
            )
            count += 1
    return count


def _tables(work, name):
    a, b = [_load(work / u / name) for u in ("nm", "angstrom")]
    if set(a) != set(b):
        raise ValueError("Mismatched unit replays")
    for key, x in a.items():
        if x.dtype.kind == "f":
            np.testing.assert_allclose(x, b[key], rtol=0, atol=1e-9)
        else:
            np.testing.assert_array_equal(x, b[key])
    return a


def _reduce(record):
    # Keep the joint denominators, available histories and all failed gates.
    for src in record["elastic"].values():
        del src["history"]
    for method in record["kinetics"].values():
        for row in method["replicas"]:
            for stat in row.values():
                stat["supported_histories"] = len(stat.pop("histories"))
                del stat["counts"]
    for replica in record["observed"]:
        for name in ("visits", "last", "consecutive"):
            del replica["shuffle"][name]


def _verify(transfer, work):
    a, b = [
        json.loads((work / u / "results.json").read_text()) for u in ("nm", "angstrom")
    ]
    checks = dict(unit_difference=_compare(a, b), arrays=0, matrices=0, forecasts=0)
    prior = json.loads((transfer / "nm-kin" / "results.json").read_text())
    for name in ("2ppp_A", "3kz7_A"):
        record = a[name]
        series = _tables(work, name + ".npz")
        predictions = _tables(work, name + "-predictions.npz")
        checks["arrays"] += len(series) + len(predictions)
        labels = _load(transfer / "nm-kin" / name / "labels.npz")
        np.testing.assert_array_equal(series["raw"], labels["directional"])
        np.testing.assert_array_equal(
            record["observed"][2]["raw"]["returned"],
            prior[name]["groups"]["survival"]["10"]["returned"],
        )
        for old, new in zip(
            prior[name]["representatives"], record["representatives"], strict=True
        ):
            if new["original_index"] != old["structure_index"]:
                raise ValueError("Original representative changed")
        checks["matrices"] += _check_series(series, record)
        checks["forecasts"] += _verify_forecast(series, labels["events"], predictions)
        _reduce(record)
    return dict(**a, checks=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("transfer", "work"):
        parser.add_argument(name, type=Path)
    print(
        json.dumps(
            _verify(**vars(parser.parse_args())),
            indent=2,
            sort_keys=True,
            allow_nan=False,
        )
    )
