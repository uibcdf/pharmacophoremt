"""Reopen #218 probabilities from saved coefficients and original #216 arrays."""

import argparse
import json
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import expit

from devtools.fkbp_partition import _predictions, _rates
from devtools.fkbp_prediction_study import _ENTRIES, _ROLES
from devtools.fkbp_transfer import _load
from devtools.verify_fkbp_transfer import _compare


def _rebuild(base, entry, replica):
    labels = _load(base / "nm-kin" / entry / "labels.npz")
    centers = _load(base / "nm-kin" / entry / "models.npz")["directional"]
    trace = _load(base / "nm" / entry / f"R{replica}.npz")
    ref = _load(base / "nm" / entry / "reference.npz")["targets"][0, 2]
    y = labels["directional"][replica - 1]
    event = labels["events"][replica - 1].astype(int)
    x = np.concatenate(
        (
            trace["targets"].reshape(-1, 9),
            trace["margins"],
            trace["directions"].reshape(-1, 9) / 10,
        ),
        axis=1,
    )
    d2 = cdist(x, centers) ** 2
    np.testing.assert_array_equal(d2.argmin(axis=1), y)
    den = 2 * cdist(centers, centers)
    np.fill_diagonal(den, np.nan)
    distance = (d2 - d2.min(axis=1)[:, None]) / den[y]
    competitor = np.nanargmin(distance, axis=1)
    pairs = list(permutations(range(4), 2))
    code = np.column_stack([(y == a) & (competitor == b) for a, b in pairs])
    one = np.eye(4)[y]
    depth = np.nanmin(distance, axis=1)
    radius = cdist(trace["targets"][:, 2], ref[None])[:, 0]
    present = np.c_[x, radius, event]
    features = dict(
        continuous=x,
        boundary=np.c_[code, one * depth[:, None]],
        radial=np.c_[radius, x[:, 11], event],
        present=present,
    )
    features["class"] = one
    return y, event, features


def _verify_predictions(train, test, lag, arrays):
    _, event, features = test
    ids = np.arange(10, 10000 - lag)
    np.testing.assert_array_equal(arrays["origins"], ids)
    truth = event[ids + lag]
    predictions = {
        "persistence": event[ids],
        "frequency": np.full(len(ids), train[1][10 + lag :].mean()),
    }
    for j, name in enumerate(("raw", "current")):
        rates, _ = _rates(train[j][10:], train[1][10:], 4 if j == 0 else 2, lag)
        predictions[name] = _predictions(test[j][10:], rates, lag)
    history = np.hstack([features["present"][ids - k] for k in (0, 1, 5, 10)])
    for name in (*features, "history", "permuted"):
        x = history if name in ("history", "permuted") else features[name][ids]
        weights = arrays["coef_" + name]
        predictions[name] = expit(x @ weights[1:] + weights[0])
    errors = {}
    for name, p in predictions.items():
        np.testing.assert_allclose(p, arrays[name], atol=1e-9, rtol=0)
        errors[name] = (p - truth) ** 2
    return errors


def _scores(errors, lag, record):
    expected = {name: float(e.mean()) for name, e in errors.items()}
    _compare(expected, record["brier"])
    for pair, result in record["contrasts"].items():
        a, b = pair.split("-")
        diff = errors[a] - errors[b]
        # Prediction row zero is origin 10. Retain whole histories and endpoints.
        groups = [
            diff[start : start + 1000 - 10 - lag] for start in range(0, 10000, 1000)
        ]
        leave = [
            float(np.concatenate(groups[:i] + groups[i + 1 :]).mean())
            for i in range(10)
        ]
        means = [float(group.mean()) for group in groups]
        _compare(
            dict(
                delta=float(diff.mean()),
                blocks=means,
                improved=sum(x < 0 for x in means),
                omit_range=[min(leave), max(leave)],
            ),
            result,
        )


def _bias(p, y):
    """Exploratory split of Brier error, never used to correct predictions."""
    residual = p - y
    shift = float(residual.mean())
    centered = float(residual.var())
    np.testing.assert_allclose(
        shift**2 + centered, np.mean(residual**2), atol=1e-14, rtol=0
    )
    return dict(mean_error=shift, centered_error=centered)


def _projection(report, checks, diagnostic):
    primary, curves = {}, {}
    for entry, results in report["results"].items():
        primary[entry] = {}
        curves[entry] = {}
        for role, scores in results.items():
            primary[entry][role] = {
                k: v for k, v in scores["100"].items() if k not in ("support", "brier")
            }
            primary[entry][role]["support"] = scores["100"]["support"][-1]
            curves[entry][role] = {h: s["brier"] for h, s in scores.items()}
    return dict(
        checks=checks,
        decisions=report["decisions"],
        primary=primary,
        brier=curves,
        exploratory_bias_100ps=diagnostic,
    )


def _verify(root, work):
    def read(unit):
        return json.loads((work / unit / "report.json").read_text())

    report = read("nm")
    report_error = _compare(report, read("ang"))
    diagnostic = {}
    n, forecasts, max_error = 0, 0, 0.0
    for entry in _ENTRIES:
        replicas = {i: _rebuild(root, entry, i) for i in (2, 3)}
        for role, (train, test) in _ROLES.items():
            for horizon in (10, 50, 100, 500):
                path = f"{entry}-{role}-{horizon}.npz"
                a, b = (_load(work / unit / path) for unit in ("nm", "ang"))
                if a.keys() != b.keys():
                    raise ValueError("Different stored models")
                for key, x in a.items():
                    if (
                        x.shape != b[key].shape
                        or not np.isfinite(x).all()
                        or not np.isfinite(b[key]).all()
                    ):
                        raise ValueError("Invalid stored predictions")
                    diff = float(np.max(abs(x - b[key])))
                    if diff >= 1e-9:
                        raise ValueError(f"Unit sensitivity in {path} {key} {diff}")
                    max_error = max(diff, max_error)
                    n += 1
                lag = horizon // 10
                errors = _verify_predictions(replicas[train], replicas[test], lag, a)
                if horizon == 100:
                    event = replicas[test][1][20:]
                    diagnostic.setdefault(entry, {})[role] = {
                        k: _bias(a[k], event) for k in errors
                    }
                forecasts += len(errors)
                _scores(errors, lag, report["results"][entry][role][str(horizon)])
    checks = dict(
        unit_arrays=n,
        max_array_error=max_error,
        max_report_error=report_error,
        reconstructed_forecasts=forecasts,
    )
    print(checks)
    return _projection(report, checks, diagnostic)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transfer", type=Path)
    parser.add_argument("runs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = _verify(args.transfer, args.runs)
    with args.output.open("x") as f:
        print(json.dumps(result, indent=2, allow_nan=False), file=f)
