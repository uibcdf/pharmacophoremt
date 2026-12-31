"""Perturbed native emissions, unequal populations and censoring controls (#212)."""

import json

import numpy as np
from scipy.cluster.vq import kmeans2, vq
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation

from devtools.ensemble_kinetics import _blind, _counts
from devtools.pharmacophore_basins import _sample, _vocabulary


def _prototypes():
    models, order, _ = _vocabulary()
    points = []
    for i in order:
        roles, center = next(iter(models[i]))
        keyed = {kind if "charge" not in kind else "charge": xyz for kind, xyz in roles}
        points.append(
            [keyed[key] for key in ("hb donor", "hydrophobicity", "charge")] + [center]
        )
    return np.array(points, dtype=float)


def _descriptors(x, charge, axis, radius):
    # Lengths in pm. Scale a charge-bit change like a 200 pm translation.
    return np.column_stack([x.reshape(len(x), -1), 200 * charge, 40 * axis, radius])


def _grid(x, charge, axis, radius, origin):
    return np.column_stack(
        [
            np.floor((x.reshape(len(x), -1) - origin) / 100),
            charge,
            np.rint(axis * 2),
            np.floor(radius / 25),
        ]
    )


def _evaluate(labels, truth):
    assigned = labels >= 0
    eligible = assigned[1:] & assigned[:-1] & (truth[1:] == truth[:-1])
    return dict(
        total=len(labels),
        assigned=int(assigned.sum()),
        wrong=int((assigned & (truth != labels)).sum()),
        tie=int((labels == -2).sum()),
        missing=int((labels == -3).sum()),
        novel=int((labels == -1).sum()),
        stable_pairs=int(eligible.sum()),
        false_switches=int(((labels[1:] != labels[:-1]) & eligible).sum()),
    )


def _noise():
    prototypes = _prototypes()
    truth = np.repeat(np.arange(4), 1000)
    rng = np.random.default_rng(405)
    delta = rng.normal(size=(len(truth), 4, 3))
    axes = np.tile([1.0, 0.0, 0.0], (4, 1))
    radii = np.full(4, 40.0)
    charges = np.arange(4) // 2
    reference = _descriptors(prototypes, charges, axes, radii)
    centers, _ = kmeans2(reference, reference.copy(), minit="matrix", missing="raise")
    results = {}
    for case, sigma in [
        ("clean", 0),
        ("jitter15", 15),
        ("jitter60", 60),
        ("shape", 0),
        ("lost", 0),
        ("midpoint", 0),
    ]:
        x = prototypes[truth] + sigma * delta
        axis = axes[truth]
        radius = radii[truth]
        charge = charges[truth]
        if case == "shape":
            axis = Rotation.from_euler("z", 45, degrees=True).apply(axis)
            radius = radius + 20
        if case == "midpoint":
            x[:, -1, 0] = 125
        vectors = _descriptors(x, charge, axis, radius)
        distance = cdist(vectors, reference)

        def closest(d):
            labels = d.argmin(axis=1)
            labels[(d == d.min(axis=1, keepdims=True)).sum(axis=1) > 1] = -2
            return labels

        eps = closest(distance)
        # Test a 100 pm joint radius, retaining boundary ties.
        eps[distance.min(axis=1) > 100] = -1
        cluster = closest(cdist(vectors, centers))
        winners, _ = vq(vectors, centers)
        np.testing.assert_array_equal(cluster[cluster >= 0], winners[cluster >= 0])
        assignments = {"epsilon": eps, "kmeans": cluster}
        for origin in (0, 25):
            keys = _grid(x, charge, axis, radius, origin)
            baseline = _grid(prototypes, charges, axes, radii, origin)
            matches = (keys[:, None] == baseline).all(axis=-1)
            labels = matches.argmax(axis=1)
            labels[~matches.any(axis=1)] = -1
            assignments[f"grid{origin}"] = labels
        # Withhold the entire observation when the required charge cannot be assessed.
        if case == "lost":
            for labels in assignments.values():
                labels[::5] = -3
        results[case] = {k: _evaluate(v, truth) for k, v in assignments.items()}
    return results


def _unequal(seed):
    # Symmetric transitions among groups give each group 1/3 of the mass.
    # Uniform emission within each group gives unequal microstate populations.
    rng = np.random.default_rng(seed)
    sizes = np.array([2, 3, 4])
    offsets = np.array([0, 2, 5])
    basin = np.cumsum((rng.random(50000) < 0.003) * rng.integers(1, 3, size=50000)) % 3
    basin = (basin + rng.integers(3)) % 3
    return offsets[basin] + rng.integers(sizes[basin])


def _censor(rows):
    rng = np.random.default_rng(271)
    selected, random = rows.copy(), rows.copy()
    totals = []
    for a, b, c in zip(rows, selected, random, strict=True):
        switches = np.flatnonzero(a[:-1] != a[1:]) + 1
        eligible = switches[(switches > 1) & (switches < len(a) - 1)]
        isolated = eligible[np.r_[True, np.diff(eligible) > 1]]
        # Slots are drawn without replacement with a one-index separation.
        indices = (
            np.sort(
                rng.choice(len(a) - 3 - len(isolated) + 1, len(isolated), replace=False)
            )
            + np.arange(len(isolated))
            + 2
        )
        if len(indices) and indices[-1] >= len(a) - 1:
            raise ValueError("Gap touches a boundary")
        b[isolated] = c[indices] = -1
        totals.append(len(isolated))
    result = {"gaps_per_replica": totals}
    for tag, series in (
        ("complete", rows),
        ("selective", selected),
        ("random", random),
    ):
        result[tag] = {}
        for lag in (1, 2, 10):
            matrix = _counts(series, 2, lag)
            result[tag][str(lag)] = dict(
                eligible=int(matrix.sum()),
                crossings=int(matrix.sum() - np.trace(matrix)),
                counts=matrix.tolist(),
            )
    return result


def _kinetic_controls():
    four = _sample(1100)
    unequal = np.array([_unequal(i) for i in range(920, 928)])
    result = {}
    for key, rows, truth in [
        ("four", four, [0, 1, 1, 0]),
        ("unequal", unequal, [0, 0, 1, 1, 1, 2, 2, 2, 2]),
        ("fast", _sample(4100, True), None),
        ("short", four[:, :100], None),
    ]:
        n = int(rows.max()) + 1
        permutation = np.random.default_rng(789).permutation(n)
        counts = _counts(permutation[rows], n)
        fit = _blind(counts)
        if truth is not None and fit["status"] == "candidate":
            known = np.array(truth)
            assigned = np.array(fit["labels"])[permutation]
            fit["same_partition"] = bool(
                np.array_equal(known[:, None] == known, assigned[:, None] == assigned)
            )
        result[key] = dict(counts=counts.tolist(), fit=fit)
    result["censoring"] = _censor(np.array([0, 1, 1, 0])[four])
    return result


if __name__ == "__main__":
    import ackredit
    import metabasis

    with (
        ackredit.session("Perturbed synthetic states"),
        ackredit.capture("Missing windows") as credits,
        metabasis.attribution(),
    ):
        result = dict(noise=_noise(), kinetics=_kinetic_controls())
    print(
        json.dumps(
            dict(**result, attribution=json.loads(credits.attribution.to_json())),
            sort_keys=True,
            indent=2,
        )
    )
