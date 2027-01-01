"""Forward prediction on a single FKBP pair of trajectories (#218).

All row numbers are zero-based and refer to positive 10 ps observations.
Time ranges are half-open. Every candidate gets the same past and future
allowance, including candidates that only use the present observation.
"""

import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from devtools.fkbp_cores import _boundary
from devtools.fkbp_partition import _MIN, _vector

_PAST = (1, 5, 10)
_GRID = (0.001, 0.1, 10.0)
_MODELS = (
    "class",
    "boundary",
    "continuous",
    "radial",
    "present",
    "history",
    "permuted",
)
_LAGS = (1, 5, 10, 50)


def _rival(x, centers):
    """Identify the face by projecting onto normals, checking the distance formula."""
    labels, _, depth = _boundary(x, centers)
    if np.any(labels < 0):
        raise ValueError("Tied assignment")
    a = centers[labels]
    faces = np.full((len(x), len(centers)), np.inf)
    for j, b in enumerate(centers):
        take = labels != j
        v = a[take] - b
        normals = v / np.linalg.norm(v, axis=1, keepdims=True)
        faces[take, j] = np.sum((x[take] - (a[take] + b) / 2) * normals, axis=1)
    np.testing.assert_allclose(faces.min(axis=1), depth, rtol=0, atol=1e-10)
    if np.any(
        (abs(faces - faces.min(axis=1, keepdims=True)) <= 1e-10).sum(axis=1) != 1
    ):
        raise ValueError("Tied nearest faces")
    return labels, faces.argmin(axis=1), depth


def _features(trace, reference, centers):
    x = _vector(trace)
    if x.shape[1] != 21 or centers.shape != (4, 21) or not np.isfinite(reference).all():
        raise ValueError("Check the original directional model")
    labels, rival, depth = _rival(x, centers)
    radius = np.linalg.norm(trace["targets"][:, 2] - reference, axis=1)
    margin = trace["margins"][:, 2]
    event = ((radius <= 0.10) & (margin > 0)).astype(int)
    return dict(
        continuous=x,
        label=labels,
        rival=rival,
        depth=depth,
        event=event,
        radial=np.column_stack((radius, margin, event)),
        present=np.column_stack((x, radius, event)),
    )


def _origins(begin, end, lag):
    if lag < 1 or begin < 0 or end - begin <= lag + max(_PAST):
        raise ValueError("Insufficient observations for this time window")
    return np.arange(begin + max(_PAST), end - lag)


def _folds(lag):
    for cut in (4000, 6000, 8000):
        yield _origins(0, cut, lag), _origins(cut, cut + 2000, lag)


def _design(row, ids, name, training=False):
    if ids.min() < max(_PAST):
        raise ValueError("Incomplete past")
    if name in ("continuous", "radial", "present"):
        return row[name][ids]
    if name in ("history", "permuted"):
        past = ids
        if name == "permuted" and training:
            past = np.random.default_rng(218).permutation(ids)
        return np.column_stack(
            [row["present"][ids], *(row["present"][past - k] for k in _PAST)]
        )
    y = row["label"][ids]
    one = np.eye(4)[y]
    if name == "class":
        return one
    if name != "boundary":
        raise ValueError("Unknown feature set")
    # The four impossible diagonal pairs are constant zero and omitted.
    other = row["rival"][ids]
    pair = 3 * y + other - (other > y)
    return np.column_stack((np.eye(12)[pair], one * row["depth"][ids, None]))


def _support(train, ids, lag):
    y = train["event"][ids + lag]
    counts = dict(
        label=np.bincount(train["label"][ids], minlength=4),
        event=np.bincount(train["event"][ids], minlength=2),
        endpoint=np.bincount(y, minlength=2),
    )
    if min(v.min() for v in counts.values()) < _MIN:
        raise ValueError("Insufficient class or event support")
    pair = 4 * train["label"][ids] + train["rival"][ids]
    counts["pairs"] = np.bincount(pair, minlength=16).reshape(4, 4)
    return {k: v.tolist() for k, v in counts.items()}


def _controls(train, ids, test, origins, lag):
    y = train["event"][ids + lag]
    controls = dict(
        frequency=np.full(len(origins), y.mean()),
        persistence=test["event"][origins].astype(float),
    )
    for k, name in (("label", "raw"), ("event", "current")):
        groups = train[k][ids]
        rate = np.bincount(groups, weights=y) / np.bincount(groups)
        controls[name] = rate[test[k][origins]]
    return controls


def _fit(x, y, c):
    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(C=c, solver="newton-cholesky", tol=1e-10, max_iter=100),
    )
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        model.fit(x, y)
    return model


def _choose_c(scores):
    return next(
        c for c, s in zip(_GRID, scores, strict=True) if s <= min(scores) + 1e-12
    )


def _tune(train, folds, lag, name):
    sums = np.zeros(len(_GRID))
    n = 0
    for ids, valid in folds:
        x = _design(train, ids, name, training=True)
        v = _design(train, valid, name)
        for i, c in enumerate(_GRID):
            model = _fit(x, train["event"][ids + lag], c)
            errors = model.predict_proba(v)[:, 1] - train["event"][valid + lag]
            sums[i] += errors @ errors
        n += len(valid)
    scores = (sums / n).tolist()
    return {"validation_brier": scores, "C": _choose_c(scores)}


def _forecast(train, test, lag):
    """Tune within one replica and apply to a separate replica without its endpoints."""
    folds = list(_folds(lag))
    ids = _origins(0, len(train["event"]), lag)
    origins = _origins(0, len(test["event"]), lag)
    support = [_support(train, f, lag) for f in [*(a for a, _ in folds), ids]]
    prediction = _controls(train, ids, test, origins, lag)
    tuning = {}
    coefficients = {}
    for name in _MODELS:
        tuning[name] = _tune(train, folds, lag, name)
        model = _fit(
            _design(train, ids, name, training=True),
            train["event"][ids + lag],
            tuning[name]["C"],
        )
        x = _design(test, origins, name)
        prediction[name] = model.predict_proba(x)[:, 1]
        # Save parameters in input units for a second implementation to replay.
        scale, logistic = model.steps[0][1], model.steps[1][1]
        coef = logistic.coef_[0] / scale.scale_
        coefficients[name] = np.r_[logistic.intercept_[0] - coef @ scale.mean_, coef]
    return prediction, coefficients, dict(support=support, tuning=tuning)
