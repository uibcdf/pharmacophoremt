"""Frozen FKBP assignment and forecast diagnostics for the #216 experiment."""

import numpy as np
from scipy.cluster.vq import kmeans2
from scipy.spatial.distance import cdist

from devtools.ensemble_kinetics import _blind, _counts, _lags, _tv

_K = 10
_MIN = 50


def _vector(trace, whole=False, directional=True):
    key = "whole" if whole else "targets"
    parts = [trace[key].reshape(-1, 9), trace["margins"]]
    if directional:
        parts.append(
            0.10 * trace["whole_directions" if whole else "directions"].reshape(-1, 9)
        )
    x = np.column_stack(parts)
    if not np.isfinite(x).all():
        raise ValueError("Nonfinite observation")
    return x


def _nearest(x, centers, radius=None):
    distances = cdist(x, centers)
    labels = distances.argmin(axis=1)
    best = distances.min(axis=1)
    ties = (abs(distances - best[:, None]) <= 1e-10).sum(axis=1) > 1
    labels[ties] = -2
    if radius is not None:
        labels[best > radius] = -1
    return labels, best


def _frozen(x, n):
    centers, _ = kmeans2(x[0], n, minit="++", seed=592, iter=60, missing="raise")
    y, d = zip(*(_nearest(r, centers) for r in x), strict=True)
    limits = np.array([np.quantile(d[0][y[0] == j], 0.95) for j in range(n)])
    return np.stack(y), centers, limits, np.stack(d)


def _prototypes(train, radius=0.35, cap=64):
    # Visit the first uncovered observation in order. Each pass eliminates
    # all training observations covered by this prototype.
    remaining = np.arange(len(train))
    selected = []
    while remaining.size and len(selected) < cap:
        i = remaining[0]
        selected.append(i)
        d = np.linalg.norm(train[remaining] - train[i], axis=1)
        remaining = remaining[d > radius]
    return train[selected]


def _grid(row, initial, offset):
    x = np.floor((row["targets"] - initial + offset) / 0.4)
    d = row["directions"]
    axis = np.abs(d).argmax(axis=2)
    major = np.take_along_axis(d, axis[..., None], axis=2)[..., 0]
    signs = (axis + 1) * np.sign(major)
    key = np.column_stack([x.reshape(-1, 9), row["margins"] > 0, signs])
    tied = (abs(abs(d) - abs(major[..., None])) <= 1e-10).sum(axis=2).max(axis=1) > 1
    return key.astype(int), tied


def _voxels(traces, initial, offset):
    vocab = {}
    result = []
    for i, trace in enumerate(traces):
        keys, tied = _grid(trace, initial, offset)
        labels = []
        for key, tie in zip(keys, tied, strict=True):
            if tie:
                labels.append(-2)
            else:
                code = tuple(key)
                if i == 0:
                    vocab.setdefault(code, len(vocab))
                labels.append(vocab.get(code, -1))
        result.append(labels)
    return np.array(result), np.array(list(vocab))


def _windows(y, k):
    return (np.lib.stride_tricks.sliding_window_view(y, k + 1) >= 0).all(axis=1)


def _rates(labels, event, n, k=_K, minimum=_MIN):
    eligible = _windows(labels, k)
    origin = labels[:-k][eligible]
    totals = np.bincount(origin, minlength=n)
    successes = np.bincount(origin, weights=event[k:][eligible], minlength=n)
    return np.divide(
        successes, totals, out=np.full(n, np.nan), where=totals >= minimum
    ), totals


def _predictions(labels, rates, k=_K):
    eligible = _windows(labels, k)
    out = np.full(len(eligible), np.nan)
    out[eligible] = rates[labels[:-k][eligible]]
    return out


def _brier(y, p, mask):
    return float(np.mean((y[mask] - p[mask]) ** 2)) if mask.any() else None


def _paired(y, p, q, mask=None):
    if mask is None:
        mask = np.isfinite(p) & np.isfinite(q)
    n = int(mask.sum())
    if n == 0:
        return dict(n=0, first=None, second=None, delta=None)
    a = _brier(y, p, mask)
    b = _brier(y, q, mask)
    return dict(n=n, first=a, second=b, delta=a - b)


def _predict(labels, events):
    # No fitting or calibration uses the third replica.
    _, cal, test = events
    target = test[_K:].astype(float)
    predictions = {}
    details = {}
    for method, series in labels.items():
        n = int(series[0].max() + 1)
        rates, support = _rates(series[1], cal, n)
        p = _predictions(series[2], rates)
        predictions[method] = p
        good = np.isfinite(p)
        details[method] = dict(
            states=n,
            assigned=(series >= 0).sum(axis=1).tolist(),
            ties=(series == -2).sum(axis=1).tolist(),
            novel=(series == -1).sum(axis=1).tolist(),
            supported_labels=int((support >= _MIN).sum()),
            eligible_windows=int(_windows(series[2], _K).sum()),
            scored=int(good.sum()),
            brier=_brier(target, p, good),
        )
    p = predictions["directional"]
    baseline = predictions["local"]
    joint = np.isfinite(p) & np.isfinite(baseline)
    delta = _paired(target, p, baseline, joint)
    delta["passes"] = bool(
        delta["n"] >= 0.95 * len(target) and delta["delta"] <= -0.002
    )
    # Each comparator meets exactly the same test times as directional.
    rng = np.random.default_rng(216)
    predictions.update(
        frequency=np.full(len(target), cal[_K:].mean()),
        persistence=test[:-_K].astype(float),
        shuffled=rng.permutation(p),
    )
    comparisons = {k: _paired(target, p, q) for k, q in predictions.items()}
    common = np.logical_and.reduce([np.isfinite(q) for q in predictions.values()])
    common_risk = {k: _brier(target, q, common) for k, q in predictions.items()}
    blocks = []
    for j in range(0, len(test), 1000):
        section = slice(j, j + 1000 - _K)
        blocks.append(_paired(target[section], p[section], baseline[section]))
    return dict(
        requested=len(target),
        events=int(target.sum()),
        models=details,
        primary=delta,
        paired=comparisons,
        common_n=int(common.sum()),
        common=common_risk,
        blocks=blocks,
    ), predictions


def _history(labels, events):
    # X(t-k), X(t) predict Y(t+k). Exclude the first k origins.
    _, cal, test = labels
    _, fit, truth = events

    def pair(y):
        return 4 * y[: -2 * _K] + y[_K:-_K]

    support = np.bincount(pair(cal), minlength=16)
    outcomes = np.bincount(pair(cal), weights=fit[2 * _K :], minlength=16)
    rates = np.divide(outcomes, support, out=np.full(16, np.nan), where=support >= _MIN)
    previous = rates[pair(test)]
    ordinary = _predictions(test, _rates(cal, fit, 4)[0])[_K:]
    return _paired(truth[2 * _K :].astype(float), previous, ordinary)


def _survival(labels, k):
    windows = np.lib.stride_tricks.sliding_window_view(labels, k + 1)
    retained = windows[:, 0] == windows[:, -1]
    stayed = (windows == windows[:, 0, None]).all(axis=1)
    return dict(
        windows=len(retained),
        same_endpoints=int(retained.sum()),
        uninterrupted=int(stayed.sum()),
        returned=int((retained & ~stayed).sum()),
    )


def _kinetic(labels, events):
    if (labels < 0).any():
        return dict(status="incomplete")
    reports = [_lags(row) for row in labels]
    groups = [_blind(np.array(r["1"]["counts"])) for r in reports]
    # Propagate R2 directly for comparison with R3. Never pool replicas.
    c = np.array(reports[1]["1"]["counts"])
    if not c.sum(axis=1).all():
        return dict(status="unsupported", reports=reports, groups=groups)
    transition = c / c.sum(axis=1)[:, None]
    cross = {}
    for lag in (1, 5, 10, 50):
        counts = np.array(reports[2][str(lag)]["counts"])
        fitted = np.linalg.matrix_power(transition, lag)
        cross[str(lag)] = [
            _tv(row / row.sum(), p) if row.sum() >= 100 else None
            for row, p in zip(counts, fitted, strict=True)
        ]
    rng = np.random.default_rng(216)
    observed = labels[2]
    shuffled = rng.permutation(observed)
    durations = np.diff(
        np.r_[0, np.flatnonzero(observed[1:] != observed[:-1]) + 1, len(observed)]
    )
    return dict(
        status="diagnostic",
        reports=reports,
        groups=groups,
        cross_row_tv=cross,
        history=_history(labels, events),
        run_count=len(durations),
        interior_median_steps=float(np.median(durations[1:-1]))
        if len(durations) > 2
        else None,
        survival={str(k): _survival(observed, k) for k in (1, 5, 10, 50)},
        shuffled_survival=_survival(shuffled, 10),
        shuffled_counts=_counts([shuffled], 4).tolist(),
        shuffled_fit=_blind(_counts([shuffled], 4)),
    )
