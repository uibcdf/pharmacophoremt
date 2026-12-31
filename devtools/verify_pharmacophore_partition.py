"""Reconstruct #212 using only ordered model observations and their times.

The verification path takes no coordinates of the protein, receptor state
labels or source atom identifiers. Only the comparison reads the saved fit.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.vq import kmeans2
from scipy.spatial.distance import cdist

from devtools.ensemble_kinetics import _blind


def _replay(observations):
    labels = []
    summaries = []
    for i, (targets, margins, ps) in enumerate(observations):
        if targets.shape != (10000, 3, 3) or margins.shape != (10000, 3):
            raise ValueError("Incomplete pharmacophore time series")
        np.testing.assert_array_equal(ps, np.arange(1, 10001) * 10)
        x = np.hstack([targets.reshape(len(targets), 9), margins])
        if i == 0:
            centers, _ = kmeans2(x, 4, minit="++", seed=592, iter=60, missing="raise")
        distances = cdist(x, centers)
        gaps = np.diff(np.sort(distances, axis=1)[:, :2], axis=1)
        if gaps.min() <= 1e-10:
            raise ValueError("Resolve ambiguous assignments before counting")
        y = distances.argmin(axis=1)
        labels.append(y)
        d = distances.min(axis=1)
        if i == 0:
            limits = np.array([np.quantile(d[y == j], 0.95) for j in range(4)])
        counts = {}
        for k in (1, 5, 10, 50):
            pairs = 4 * y[:-k] + y[k:]
            counts[str(k)] = np.bincount(pairs, minlength=16).reshape(4, 4)
        summaries.append(
            dict(
                min_separation_nm=float(gaps.min()),
                outside_training_p95=int((d > limits[y]).sum()),
                fit=_blind(counts["1"]),
                counts=counts,
            )
        )
    return np.stack(labels), summaries


def _verify(source, result):
    observations = []
    for n in (1, 2, 3):
        with np.load(source / f"R{n}.npz") as saved:
            observations.append(
                tuple(saved[k] for k in ["targets", "margins", "time_ps"])
            )
    labels, rows = _replay(observations)
    expected = json.loads((result / "kinetics.json").read_text())["pharmacophore"]
    with np.load(result / "assignments.npz") as fit:
        np.testing.assert_array_equal(labels, fit["pharmacophore"])
    for i, row in enumerate(rows):
        for lag, counts in row.pop("counts").items():
            np.testing.assert_array_equal(counts, expected["lags"][i][lag]["counts"])
        if row.pop("fit") != expected["discovery"][i]:
            raise ValueError("Different grouping")
    return dict(replicas=rows, verified_labels=int(labels.size), verified_matrices=12)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("kinetics", type=Path)
    args = p.parse_args()
    print(json.dumps(_verify(args.source, args.kinetics), indent=2, sort_keys=True))
