"""Conditional diagnostics for the fixed FKBP comparison, at 10 ps per sample."""

import numpy as np

from devtools.ensemble_kinetics import _blind, _counts, _timescale, _tv
from devtools.fkbp_cores import _intervals, _rules
from devtools.fkbp_partition import _brier, _paired, _windows

_LAGS = (1, 5, 10, 50)


def _control(y, hits):
    result = {}
    for key, z in _rules(y, hits).items():
        pairs = _windows(z, 1)
        exits = (z[1:] != z[:-1]) & pairs
        n = int(pairs.sum())
        result[key] = dict(
            pairs=n,
            exit_rate=float(exits.sum() / n) if n else None,
            **_intervals(z),
        )
    return result


def _simulation(seed, p, size=100000):
    rng = np.random.default_rng(seed)
    # A uniform initial label followed by nonzero offsets on switches.
    inc = np.where(rng.random(size) < p, 0, rng.integers(1, 4, size))
    y = (rng.integers(4) + inc.cumsum()) % 4
    u = rng.random(size)
    expected = 0.25 + 0.75 * ((4 * p - 1) / 3) ** 10
    half = _control(y, u < 0.5)
    raw = half["raw"]
    stay = raw["stayed"] / raw["assessed"]
    back = raw["returned"] / raw["assessed"]
    return dict(
        seed=seed,
        p=p,
        size=size,
        expected_stay=p**10,
        expected_return=expected - p**10,
        error_stay=stay - p**10,
        error_return=back - (expected - p**10),
        half=half,
        sparse=_control(y, u < 0.05),
    )


def _history_tv(y, k, transition):
    valid = _windows(y, 2 * k)
    triples = np.zeros((4, 4, 4), int)
    np.add.at(triples, (y[: -2 * k][valid], y[k:-k][valid], y[2 * k :][valid]), 1)
    # Compare within the same set of origins with measured predecessors.
    pooled = triples.sum(axis=0)
    values = []
    for a, b in np.argwhere(triples.sum(axis=2) >= 100):
        row = triples[a, b]
        reference = pooled[b]
        values.append(
            dict(
                previous=int(a),
                state=int(b),
                n=int(row.sum()),
                tv=_tv(row / row.sum(), reference / reference.sum()),
                all_origins_tv=_tv(row / row.sum(), transition[b]),
            )
        )
    return values


def _transition(counts):
    totals = counts.sum(axis=1, keepdims=True)
    if not totals.all():
        return None
    return counts / totals


def _diagnose(rows):
    from scipy.sparse.csgraph import connected_components

    records = []
    matrices = []
    fitted = []
    for y in rows:
        estimates = {}
        counts = {k: _counts([y], 4, k) for k in _LAGS}
        matrices.append(counts)
        fitted.append(_blind(counts[1]))
        base = _transition(counts[1])
        for k, c in counts.items():
            support = c.sum(axis=1)
            p = _transition(c)
            connected = (
                connected_components(
                    c, directed=True, connection="strong", return_labels=False
                )
                == 1
            )
            histories = _history_tv(y, k, p) if p is not None else []
            tau = _timescale(p, k) if connected and support.min() >= 100 else None
            estimates[str(k)] = dict(
                requested=len(y) - k,
                counts=c.tolist(),
                origins=support.tolist(),
                connected=connected,
                tau_ps=tau,
                histories=histories,
                predecessor_max_tv=max((r["tv"] for r in histories), default=None),
                all_origins_max_tv=max(
                    (r["all_origins_tv"] for r in histories), default=None
                ),
                row_tv=_errors(base, c, k),
                survival=_intervals(y, k),
            )
        records.append(estimates)
    calibration = _transition(matrices[1][1])
    cross = {str(k): _errors(calibration, c, k) for k, c in matrices[2].items()}
    times = [[row["tau_ps"] for row in rep.values()] for rep in records]
    stable = all(
        None not in series and max(series) <= 1.25 * min(series) for series in times
    )
    same = all(r["status"] == "candidate" for r in fitted)
    if same:
        groups = [np.equal.outer(r["labels"], r["labels"]) for r in fitted]
        same = all(np.array_equal(a, groups[0]) for a in groups[1:])
    items = [r for rep in records for r in rep.values()]
    errors = list(cross.values()) + [r["row_tv"] for r in items]
    gates = dict(
        slow_and_repeated=same,
        supported=all(min(r["origins"]) >= 100 and r["connected"] for r in items),
        stable=stable,
        propagated=all(v is not None and v <= 0.10 for row in errors for v in row),
        memory=all(
            r["predecessor_max_tv"] is not None
            and max(r["predecessor_max_tv"], r["all_origins_max_tv"]) <= 0.10
            for r in items
        ),
    )
    return dict(replicas=records, groups=fitted, cross=cross, gates=gates), matrices


def _errors(base, c, k):
    if base is None:
        return [None] * 4
    predicted = np.linalg.matrix_power(base, k)
    return [
        _tv(row / row.sum(), forecast) if row.sum() >= 100 else None
        for row, forecast in zip(c, predicted, strict=True)
    ]


def _calibrate(origins, target, eligible):
    mask = (origins >= 0) & eligible
    counts = np.bincount(origins[mask], minlength=4)
    wins = np.bincount(origins[mask], weights=target[mask], minlength=4)
    return np.divide(wins, counts, out=np.full(4, np.nan), where=counts >= 50), counts


def _at_origin(labels, rates, eligible):
    mask = eligible & (labels >= 0)
    pred = np.full(len(labels), np.nan)
    pred[mask] = rates[labels[mask]]
    return pred


def _horizon(series, events, matrices, k):
    # Restrict only for observation gaps. A future unassigned core must
    # never decide whether to score a prediction made at an earlier time.
    cal, test = events[1:]
    fit = _windows(series["raw"][1], k)
    valid = _windows(series["raw"][2], k)
    target = test[k:].astype(float)
    result = {}
    details = {}
    for name, rows in series.items():
        z, w = rows[1:]
        rates, support = _calibrate(z[:-k], cal[k:], fit)
        result[name] = _at_origin(w[:-k], rates, valid)
        record = dict(support=support.tolist())
        if name in matrices:
            g, _ = _calibrate(z, cal, series["raw"][1] >= 0)
            p = _transition(matrices[name][1][1])
            projected = np.full(4, np.nan)
            if p is not None and np.isfinite(g).all():
                projected = np.linalg.matrix_power(p, k) @ g
            result[name + "_propagated"] = _at_origin(w[:-k], projected, valid)
        details[name] = record
    result["persistence"] = np.where(valid, test[:-k], np.nan)
    result["frequency"] = np.where(
        valid, cal[k:][fit].mean() if fit.any() else np.nan, np.nan
    )
    common = np.logical_and.reduce(
        [np.isfinite(pred) for name, pred in result.items() if name != "visits"]
    )
    summary = dict(
        requested=len(target),
        observable=int(valid.sum()),
        common=int(common.sum()),
        support=details,
        paired={
            name: _paired(target, pred, result["raw"]) for name, pred in result.items()
        },
        shared={
            name: _brier(target, pred, common)
            for name, pred in result.items()
            if name != "visits"
        },
    )
    if k == 10:
        primary = summary["paired"]["double"]
        summary["passes"] = (
            primary["n"] >= 0.95 * len(target) and primary["delta"] <= -0.002
        )
        blocks = []
        for start in range(0, len(test), 1000):
            section = slice(start, min(len(test), start + 1000) - k)
            blocks.append(
                _paired(
                    target[section], result["double"][section], result["raw"][section]
                )
            )
        summary["blocks"] = blocks
    return summary, result
