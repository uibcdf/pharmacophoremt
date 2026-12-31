"""Geometry and time-order controls for the four-label FKBP study (#217).

Coordinates and bisector depths use the directional descriptor in nm.
An unobserved label breaks continuity. A valid point outside every core
is an observation, even when a path rule carries the previous label.
"""

import numpy as np
from scipy.spatial.distance import cdist

from devtools.fkbp_partition import _nearest, _windows


def _boundary(x, centers):
    """Distance to the nearest face of the winning Voronoi cell."""
    if not np.isfinite(x).all() or not np.isfinite(centers).all():
        raise ValueError("Missing geometry must break the input trajectory")
    edges = cdist(centers, centers)
    if len(edges) < 2 or np.count_nonzero(edges == 0) != len(edges):
        raise ValueError("Require distinct centers")
    labels, distances = _nearest(x, centers)
    # A tie has no owner. Use either nearest center to compute the zero depth.
    dsq = cdist(x, centers, "sqeuclidean")
    winners = dsq.argmin(axis=1)
    denom = 2 * edges[winners]
    gap = dsq - dsq.min(axis=1, keepdims=True)
    faces = np.divide(gap, denom, out=np.full_like(dsq, np.inf), where=denom > 0)
    depth = faces.min(axis=1)
    depth[labels < 0] = 0
    return labels, distances, depth


def _thresholds(labels, distances, depth, limits):
    rows = []
    for i, expected in enumerate(limits):
        mask = labels == i
        if not mask.any():
            raise ValueError("No training observations for a class")
        np.testing.assert_allclose(
            np.quantile(distances[mask], 0.95), expected, atol=1e-10, rtol=0
        )
        rows.append(np.quantile(depth[mask], [0.25, 0.50]))
    return np.array(rows).T


def _inner(labels, distances, depth, cut, limits):
    return (labels >= 0) & (depth >= cut[labels]) & (distances <= limits[labels])


def _confirm(labels, inside, required):
    """Keep the last confirmed state within one replica, never backfill a visit."""
    if required not in (1, 2) or len(labels) != len(inside):
        raise ValueError("Check the confirmation rule")
    result = np.full(len(labels), -1, dtype=int)
    last = previous = -1
    for j, (label, hit) in enumerate(zip(labels, inside, strict=True)):
        if label < 0:
            last = previous = -1
            continue
        if hit and (required == 1 or label == previous):
            last = label
        previous = label if hit else -1
        result[j] = last
    return result


def _rules(labels, inside):
    return dict(
        raw=labels,
        visits=np.where(inside, labels, -1),
        last=_confirm(labels, inside, 1),
        double=_confirm(labels, inside, 2),
        consecutive=_confirm(labels, labels >= 0, 2),
    )


def _median(values):
    return float(np.median(values)) if len(values) else None


def _runs(y):
    return np.r_[0, np.flatnonzero(y[1:] != y[:-1]) + 1, len(y)]


def _excursions(y, inside):
    # An excursion is one complete competing run with the same state
    # immediately on either side. Count each middle run at most once.
    bounds = _runs(y)
    starts, stops = bounds[:-1], bounds[1:]
    left = y[np.maximum(starts - 1, 0)]
    right = y[np.minimum(stops, len(y) - 1)]
    observed = y[starts] >= 0
    closed = observed & (starts > 0) & (stops < len(y)) & (left >= 0) & (right >= 0)
    duration = stops - starts
    returns = closed & (left == right)
    reached = np.logical_or.reduceat(inside, starts)
    result = dict(
        total=int(observed.sum()),
        censored=int((observed & ~closed).sum()),
        complete_median_ps=_median(duration[closed] * 10),
        returns=int(returns.sum()),
    )
    for name, mask in (
        ("one", duration == 1),
        ("two", duration == 2),
        ("longer", duration > 2),
    ):
        hit = returns & mask
        result[name] = dict(
            total=int(hit.sum()), reached_core=int((hit & reached).sum())
        )
    return result


def _boundary_table(labels, depth, band):
    exits = _windows(labels, 1) & (labels[:-1] != labels[1:])
    stable = np.lib.stride_tricks.sliding_window_view(labels, 11)
    stays = (stable == stable[:, :1]).all(axis=1) & (stable[:, 0] >= 0)
    near = depth[:-1] <= band[labels[:-1]]
    result = []
    for i in range(len(band)):
        origins = (labels[:-1] == i) & _windows(labels, 1)
        result.append(
            dict(
                near=[int((origins & near & exits).sum()), int((origins & near).sum())],
                far=[
                    int((origins & ~near & exits).sum()),
                    int((origins & ~near).sum()),
                ],
                before_exit_nm=_median(depth[:-1][origins & exits]),
                stable_nm=_median(depth[:-10][(labels[:-10] == i) & stays]),
            )
        )
    return result


def _occupancy(y, raw, inside):
    # Count every carried observation and the subset contradicting raw geometry.
    observed = y >= 0
    carried = observed & ~(inside & (y == raw))
    # A new run can begin with a carry in a subsampled trace. Measure
    # the actual age since last matching evidence in the original trace.
    t = np.arange(len(y))
    last = np.maximum.accumulate(np.where(observed & ~carried, t, -1))
    ages = t[carried] - last[carried]
    return dict(
        labeled=int(observed.sum()),
        carried=int(carried.sum()),
        disagrees=int((observed & (y != raw)).sum()),
        max_age_ps=int(ages.max(initial=0) * 10),
    )


def _intervals(y, k=10):
    times = np.lib.stride_tricks.sliding_window_view(y, k + 1)
    eligible = (times >= 0).all(axis=1)
    same = times[:, 0] == times[:, -1]
    stayed = (times == times[:, :1]).all(axis=1)
    return dict(
        requested=len(eligible),
        assessed=int(eligible.sum()),
        stayed=int((eligible & stayed).sum()),
        returned=int((eligible & same & ~stayed).sum()),
        different=int((eligible & ~same).sum()),
    )


def _thin(labels, inside, stride):
    """Downsample before confirmation at every phase without bridging a gap."""
    full = _confirm(labels, inside, 2)
    sparse = np.full(len(labels), -1, int)
    gaps = np.flatnonzero(labels < 0)
    for a, b in zip(np.r_[-1, gaps], np.r_[gaps, len(labels)], strict=True):
        for offset in range(min(stride, b - a - 1)):
            key = slice(a + 1 + offset, b, stride)
            sparse[key] = _confirm(labels[key], inside[key], 2)
    valid = (full >= 0) & (sparse >= 0)
    return dict(
        eligible=int(valid.sum()),
        different=int((valid & (sparse != full)).sum()),
        coarse_only=int(((sparse >= 0) & (full < 0)).sum()),
        fine_only=int(((sparse < 0) & (full >= 0)).sum()),
    )


def _sampling(labels, inside):
    t = np.lib.stride_tricks.sliding_window_view(labels, 11)
    valid = _windows(labels, 10)
    stayed = (t == t[:, :1]).all(axis=1)
    result = {}
    for stride in (2, 5, 10):
        apparent = (t[:, ::stride] == t[:, :1]).all(axis=1)
        missed = valid & apparent & ~stayed
        result[str(stride)] = dict(
            stayed=int((valid & apparent).sum()),
            hidden=int(missed.sum()),
            phases=[
                [int(missed[p::stride].sum()), int(valid[p::stride].sum())]
                for p in range(stride)
            ],
            confirm=_thin(labels, inside, stride),
        )
    return result


def _medoid(x, indices):
    """Sum unsquared distances in bounded chunks. Keep an observed member."""
    if not len(indices):
        raise ValueError("Empty core")
    ids = np.sort(indices)
    costs = np.empty(len(ids))
    points = x[ids]
    for start in range(0, len(ids), 128):
        block = slice(start, start + 128)
        costs[block] = cdist(points[block], points).sum(axis=1)
    return int(ids[np.flatnonzero(costs <= costs.min() + 1e-10)[0]])
