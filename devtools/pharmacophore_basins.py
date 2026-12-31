"""Four exact pharmacophores with a hidden slow process (PHMT #211).

Fit only balanced pairs in this control. Metabasis constructs and groups
the networks. No molecular trajectory or general basin estimator is used.
"""

import json
from itertools import combinations

import numpy as np
from scipy.cluster.vq import kmeans2

from devtools.pharmacophore_state_trajectory import (
    _DATA,
    _REVISION,
    _VIEWS,
    _distance,
    _pattern,
    _read_model,
)

_LENGTH = 50000
_N = 8
_HORIZONS = (1, 100, 1000)
_SEEDS = dict(discovery=1100, calibration=2100, test=3100, independent=4100)


def _sample(start, independent=False):
    rows = []
    for seed in range(start, start + _N):
        rng = np.random.Generator(np.random.PCG64(seed))
        if independent:
            rows.append(rng.integers(4, size=_LENGTH))
            continue
        flips = rng.random(_LENGTH) < 0.001
        flips[0] = rng.integers(2)
        different = np.cumsum(flips) % 2
        charge = rng.integers(2, size=_LENGTH)
        rows.append(2 * charge + (charge ^ different))
    return np.stack(rows)


def _vocabulary():
    # Recover the generator emission key from the independent fixture.
    # The assignment functions receive neither this key nor generation order.
    inventory = json.loads(_DATA.read_text())["models"]
    order = np.random.default_rng(575).permutation(sorted(inventory))
    models = [frozenset([_read_model(inventory[k])]) for k in order]
    symbols = []
    for obs in models:
        roles, exclusion = next(iter(obs))
        role = next(kind for kind, _ in roles if kind.endswith("charge"))
        symbols.append(2 * int(role == "negative charge") + int(exclusion[0] == 225))
    if sorted(symbols) != list(range(4)):
        raise ValueError("Four unique emissions required")
    return models, np.argsort(symbols), [str(k) for k in order]


def _canonical(labels):
    numbers = {}
    return [numbers.setdefault(x, len(numbers)) for x in labels]


def _partition(models):
    trials = {}

    def save(name, labels, **extra):
        trials[name] = dict(labels=_canonical(labels), **extra)

    for view in _VIEWS:
        costs = np.array([[_distance(x, y, view) for y in models] for x in models])
        labels = []
        for row in costs:
            within = np.flatnonzero(row <= 1 / 12)
            if np.any(costs[np.ix_(within, within)]):
                raise ValueError("Overlapping reference neighborhoods")
            labels.append(int(within[0]))
        save(view + "/epsilon", labels)
        for width in (100, 400):
            save(f"{view}/grid{width}", [_pattern(x, view, width) for x in models])
        features = [_pattern(x, view) for x in models]
        keys = list(dict.fromkeys(features))
        indicators = np.array([[float(x == y) for y in keys] for x in features])
        _, groups = kmeans2(
            indicators, np.eye(len(keys)), minit="matrix", missing="raise"
        )
        save(view + "/kmeans", groups)
        if view != "joint":
            continue
        for i, j in combinations(range(4), 2):
            near = costs[:, [i, j]]
            save(
                f"joint/medoids{i}{j}",
                near.argmin(axis=1),
                loss=float(near.min(axis=1).sum()),
                ties=int((near[:, 0] == near[:, 1]).sum()),
            )
            initial = indicators[[i, j]]
            residual = np.linalg.norm(indicators[:, None] - initial, axis=-1)
            _, groups = kmeans2(
                indicators, initial.copy(), minit="matrix", missing="raise"
            )
            save(
                f"joint/kmeans{i}{j}",
                groups,
                ties=int((residual[:, 0] == residual[:, 1]).sum()),
            )
    return trials


def _network(rows, lag=1):
    from metabasis import TransitionNetwork

    # Every row is a complete replica. These lengths are multiples of lag.
    offsets = (
        rows.reshape(len(rows), -1, lag)
        .transpose(0, 2, 1)
        .reshape(-1, rows.shape[1] // lag)
    )
    graph = TransitionNetwork(offsets, dt=lag)
    if graph.n_transitions != len(rows) * (rows.shape[1] - lag):
        raise ValueError("Lost lagged observations")
    return graph


def _matrix(graph, n):
    counts = np.zeros((n, n), dtype=np.int64)
    for (a, b), count in graph.edge_weights.items():
        counts[a, b] = count
    return counts


def _pairing(counts, *, analytical=False):
    # Evaluate only the three partitions allowed by the frozen problem.
    # The first node fixes label symmetry and conveys no physical identity.
    results = []
    for partner in (1, 2, 3):
        left = [0, partner]
        right = sorted(set(range(4)) - set(left))
        flows = [
            int(counts[np.ix_(a, b)].sum()) for a, b in ((left, right), (right, left))
        ]
        results.append((sum(flows) / max(1, int(counts.sum())), flows, [left, right]))
    results.sort()
    flux, flows, groups = results[0]
    if analytical:
        return dict(fractions=[v[0] for v in results], groups=groups)
    if not counts.sum(axis=1).all() or min(flows) < 50:
        status = "insufficient"
    elif flux >= 0.01 or results[1][0] <= 0.4:
        status = "no slow split"
    else:
        status = "supported"
    return dict(
        status=status,
        fractions=[v[0] for v in results],
        exchanges=flows,
        groups=groups if status == "supported" else None,
    )


def _discover(rows):
    graph = _network(rows)
    counts = _matrix(graph, 4)
    decision = _pairing(counts)
    if decision["groups"]:
        groups = decision["groups"]
        collapsed = graph.group_nodes(groups, in_place=False)
        decision["grouped_counts"] = [
            [collapsed.edge_weights.get((i[0], j[0]), 0) for j in groups]
            for i in groups
        ]
    return dict(counts=counts.tolist(), **decision)


def _average(x):
    return dict(mean=float(np.mean(x)), se=float(np.std(x, ddof=1) / np.sqrt(len(x))))


def _kinetics(projected, groups):
    membership = np.zeros(4, dtype=int)
    membership[groups[1]] = 1
    states = membership[projected]
    changes = np.diff(states, axis=1) != 0
    cumulative = np.pad(np.cumsum(changes, axis=1), ((0, 0), (1, 0)))
    counts = _matrix(_network(projected), 4)
    mixing = []
    for start, row in enumerate(counts):
        pair = groups[membership[start]]
        mixing.append(float(row[pair[0]] / row[pair].sum()))
    windows = {}
    for k in _HORIZONS:
        windows[str(k)] = dict(
            survival=_average((cumulative[:, k:] == cumulative[:, :-k]).mean(axis=1)),
            same=_average((states[:, k:] == states[:, :-k]).mean(axis=1)),
            direct_counts=_matrix(_network(projected, k), 4).tolist(),
        )
    exits = changes.mean(axis=1)
    return dict(
        mixing=mixing,
        exit_rate=_average(exits),
        exits_per_replica=changes.sum(axis=1).tolist(),
        windows=windows,
    )


def _risks(labels, calibration, test, y_cal, y_test):
    # Outcome calibration and propagation stay separate. Condition both
    # on the same current label and evaluate on the same future event.
    train = np.asarray(labels)[calibration]
    hold = np.asarray(labels)[test]
    n = max(labels) + 1
    counts = _matrix(_network(train), n)
    missing = np.flatnonzero(counts.sum(axis=1) == 0)
    if len(missing):
        return dict(unsupported=missing.tolist())
    transition = counts / counts.sum(axis=1, keepdims=True)

    def rates(z, y):
        return np.bincount(z.ravel(), weights=y.ravel(), minlength=n) / np.bincount(
            z.ravel(), minlength=n
        )

    g = rates(train, y_cal)
    scores = {}
    for k in _HORIZONS:
        future = y_test[:, k:].astype(float)
        observed = hold[:, :-k]
        direct = rates(train[:, :-k], y_cal[:, k:])
        predicted = np.linalg.matrix_power(transition, k) @ g
        frequency = y_cal[:, k:].mean()
        forecasts = dict(
            direct=direct[observed],
            propagated=predicted[observed],
            frequency=frequency,
            persistence=y_test[:, :-k],
        )
        risks = {
            name: ((p - future) ** 2).mean(axis=1) for name, p in forecasts.items()
        }
        gains = {
            name: risks["frequency"] - risks[name] for name in ("direct", "propagated")
        }
        scores[str(k)] = dict(
            eligible=future.size,
            coverage=float(np.isfinite(predicted[observed]).mean()),
            brier={name: _average(risk) for name, risk in risks.items()},
            gain={name: _average(gain) for name, gain in gains.items()},
            paired={name: gain.tolist() for name, gain in gains.items()},
        )
    return dict(
        labels=labels, counts=counts.tolist(), contemporaneous=g.tolist(), scores=scores
    )


def _benchmark():
    models, emission, order = _vocabulary()
    trials = _partition(models)
    # Equal assignments up to renaming share one graph and forecast.
    profiles = {}
    for record in trials.values():
        key = "".join(map(str, record["labels"]))
        profiles[key] = record["labels"]
        record["profile"] = key
    discovery = emission[_sample(_SEEDS["discovery"])]
    training = {}
    for key, labels in profiles.items():
        if len(set(labels)) == 4:
            training[key] = _discover(np.asarray(labels)[discovery])
    negative = _discover(emission[_sample(_SEEDS["independent"], True)])
    short = _discover(discovery[:, :100])
    # The evaluation key and exact transition matrix appear only after fitting.
    reference = np.array([0, 1, 1, 0])
    exact = np.where(reference[:, None] == reference[None, :], 999, 1)
    calibration = _sample(_SEEDS["calibration"])
    test = _sample(_SEEDS["test"])
    for key, fit in training.items():
        if fit["groups"] is None:
            continue
        truth = np.asarray(profiles[key])[emission]
        recovered = np.isin(truth, fit["groups"][0])
        fit["pairwise_correct"] = int(
            sum(
                (recovered[i] == recovered[j]) == (reference[i] == reference[j])
                for i, j in combinations(range(4), 2)
            )
        )
        fit["test"] = _kinetics(truth[test], fit["groups"])
    results = {
        key: _risks(
            labels,
            emission[calibration],
            emission[test],
            reference[calibration] == 0,
            reference[test] == 0,
        )
        for key, labels in profiles.items()
    }
    return dict(
        seeds=_SEEDS,
        length=_LENGTH,
        replicas=_N,
        order=order,
        provider=_REVISION,
        exact=_pairing(exact, analytical=True),
        training=training,
        independent=negative,
        short=short,
        partitions=trials,
        forecasts=results,
    )


if __name__ == "__main__":
    print(json.dumps(_benchmark(), sort_keys=True, indent=1))
