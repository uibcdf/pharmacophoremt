"""Reopen four native models and replay the finite controls of PHMT #202.

These exact, integer-pm geometries have three unique roles and one exclusion.
The projection rules below are specific to this vocabulary.
"""

import hashlib
import json
from itertools import groupby
from pathlib import Path

import numpy as np
from scipy.cluster.vq import kmeans2, vq

import pharmacophoremt as phmt
from pharmacophoremt import pyunitwizard as puw

_DATA = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/pharmacophore_observations_20261231.json"
)
_VIEWS = ("chemical", "steric", "joint")
_METHODS = ("epsilon", "kmeans", "grid")
_REVISION = "887cfe53baa06b8d127bdf4a4bbaeb79837ad20b"


def _read_model(record, alignment=None):
    model = phmt.io.from_json(json.dumps(record))
    roles = set()
    volumes = []
    for site in model.interaction_sites:
        raw = puw.get_value(site.center, to_unit="pm")
        if alignment is not None:
            rotation, shift_pm = alignment
            raw = rotation.T @ (raw - shift_pm)
        center = tuple(int(round(n)) for n in raw)
        np.testing.assert_allclose(raw, center, rtol=0, atol=1e-8)
        np.testing.assert_allclose(puw.get_value(site.radius, to_unit="pm"), 40)
        if not site.essential or site.weight != 1 or len(site.features) != 1:
            raise ValueError("Outside the four-model control")
        if site.feature_name == "hb donor":
            axis = puw.get_value(site.direction, to_unit="dimensionless")
            if alignment is not None:
                axis = rotation.T @ axis
            np.testing.assert_allclose(axis, [1, 0, 0])
        elif site.shape_name != "sphere":
            raise ValueError("Unexpected shape")
        if site.feature_name == "excluded volume":
            volumes.append(center)
        else:
            roles.add((site.feature_name, center))
    if not roles and not volumes:
        return None
    if len(roles) != 3 or len(volumes) != 1 or model.n_interaction_sites != 4:
        raise ValueError("Expected three roles and one exclusion")
    return frozenset(roles), volumes[0]


def _distance(a, b, view):
    # Hausdorff distance between complete alternatives, in this fixture only.
    def cost(x, y):
        chemistry = len(x[0] ^ y[0]) / 6
        d = np.linalg.norm(np.subtract(x[1], y[1]))
        if 0 < d <= 80:
            raise ValueError("Exclusions must coincide or be disjoint")
        sterics = float(d > 0)
        return {
            "chemical": chemistry,
            "steric": sterics,
            "joint": (chemistry + sterics) / 2,
        }[view]

    matrix = np.array([[cost(x, y) for y in b] for x in a])
    return float(max(matrix.min(axis=0).max(), matrix.min(axis=1).max()))


def _pattern(obs, view, width=1):
    def voxel(point):
        return tuple(x // width for x in point)

    patterns = set()
    for roles, center in obs:
        positive = frozenset((role, voxel(p)) for role, p in roles)
        exclusion = voxel(center)
        patterns.add(
            {"chemical": positive, "steric": exclusion, "joint": (positive, exclusion)}[
                view
            ]
        )
    return frozenset(patterns)


def _assign(obs, refs, view, method, radius):
    if obs is None:
        return "failed"
    if not obs:
        return "empty"
    if method == "epsilon":
        costs = [_distance(obs, r, view) for r in refs]
        if min(costs) > radius:
            return "unseen"
        if costs[0] == costs[1]:
            return "indistinguishable" if _distance(*refs, view) == 0 else "tie"
        return int(costs[1] < costs[0])
    width = 100 if method == "grid" else 1
    anchors = [_pattern(r, view, width) for r in refs]
    new = _pattern(obs, view, width)
    if new not in anchors:
        return "unseen"
    if anchors[0] == anchors[1]:
        return "indistinguishable"
    if method == "grid":
        return anchors.index(new)
    # The small fixed vocabulary is built from the references alone.
    dictionary = list(anchors[0] | anchors[1])
    rows = np.array(
        [[float(key in entry) for key in dictionary] for entry in [*anchors, new]]
    )
    centers, _ = kmeans2(rows[:2], rows[:2].copy(), minit="matrix", missing="raise")
    return int(vq(rows[2:], centers)[0][0])


def _ordered(records):
    rows = sorted(records, key=lambda r: (r["replica"], r["time"]))
    for _, group in groupby(rows, lambda r: r["replica"]):
        block = list(group)
        if [r["time"] for r in block] != list(range(len(block))):
            raise ValueError("Require one record per step, including failures")
        yield block


def _segments(replicas):
    return [
        list(block)
        for replica in replicas
        for known, block in groupby(replica, lambda x: x >= 0)
        if known
    ]


def _counts(network, n):
    edges = network.edge_weights
    origins = network.node_weights
    matrix = [[edges.get((a, b), 0) for b in range(n)] for a in range(n)]
    weights = [origins.get(a, 0) for a in range(n)]
    if weights != list(map(sum, matrix)) or sum(weights) != network.n_transitions:
        raise ValueError("Check graph orientation")
    for (i, j), p in network.transition_probabilities.items():
        np.testing.assert_allclose(p, matrix[i][j] / weights[i])
    return dict(counts=matrix, origins=weights)


def _measure_graph(replicas, n, continuation=None):
    from metabasis import TransitionNetwork

    # Use a native gap and an actual block extension at lag one.
    if continuation is None:
        adjacent = TransitionNetwork(replicas, dt=1)
    else:
        first, *rest = replicas
        adjacent = TransitionNetwork(first[:2], dt=1)
        if continuation:
            adjacent.extend_trajectory(first[2:])
        else:
            adjacent.add_trajectories([first[2:]])
            replicas = [first[:2], first[2:], *rest]
        adjacent.add_trajectories(rest)
    pieces = _segments(replicas)
    offsets = [p[offset::2] for p in pieces for offset in range(min(2, len(p)))]
    lagged = TransitionNetwork(offsets, dt=2)
    return dict(
        observations=[sum(p.count(i) for p in pieces) for i in range(n)],
        one=_counts(adjacent, n),
        two=_counts(lagged, n),
    )


def _labels(data, alignment=None):
    vocab = {
        name: _read_model(record, alignment) for name, record in data["models"].items()
    }

    # References and the rule are frozen before any timed observations.
    def resolve(names):
        return frozenset(vocab[name] for name in names if vocab[name] is not None)

    series = {}
    for case, prototypes in data["prototypes"].items():
        refs = [resolve(ids) for ids in prototypes]
        for name in ("birch", "elm", "oak"):
            selected = [
                r
                for r in data["observations"]
                if (r["case"], r["series"]) == (case, name)
            ]
            ordered = list(_ordered(selected))
            ids = [[r["id"] for r in group] for group in ordered]
            for group in ordered:
                for i, r in enumerate(group):
                    if i and r["segment"] != group[i - 1]["segment"] + int(
                        not group[i - 1]["valid"]
                    ):
                        raise ValueError("Unexpected segment boundary")
            trials = {}
            for view in _VIEWS:
                for method in _METHODS:
                    # Cache repeated complete patterns, preserving every time point.
                    cache = {}
                    labels = []
                    for group in ordered:
                        block = []
                        for row in group:
                            obs = resolve(row["models"]) if row["valid"] else None
                            if obs not in cache:
                                cache[obs] = _assign(
                                    obs, refs, view, method, data["radius"]
                                )
                            block.append(cache[obs])
                        labels.append(block)
                    trials[view + "/" + method] = labels
            series[case + "/" + name] = dict(ids=ids, labels=trials)
    return series


def _replay():
    contents = _DATA.read_bytes()
    data = json.loads(contents)
    if (data["dt"], data["time_unit"]) != (1, "step"):
        raise ValueError("Expected unit steps")
    traces = _labels(data)
    graphs = {}
    for key, item in traces.items():
        series = key.split("/")[1]
        for labels in item["labels"].values():
            if any("indistinguishable" in block for block in labels):
                continue
            replicas = [
                [x if isinstance(x, int) else -1 for x in block] for block in labels
            ]
            record = _measure_graph(replicas, 2)
            if graphs.setdefault(series, record) != record:
                raise ValueError("Different distinguishing partitions")
    oak = traces["crossed/oak"]["labels"]["joint/epsilon"]
    groups = [[v if isinstance(v, int) else -1 for v in row] for row in oak]
    controls = {
        name: _measure_graph(groups, 2, flag)
        for name, flag in (("continued", True), ("restart", False))
    }
    for key, row in {
        "complete": [0, 0, 2, 1, 1],
        "masked": [0, 0, -1, 1, 1],
        "singleton": [1],
    }.items():
        controls[key] = _measure_graph([row], 3)
    return dict(
        input_sha256=hashlib.sha256(contents).hexdigest(),
        traces=traces,
        graphs=graphs,
        controls=controls,
        mask_reason="C outside vocabulary",
        provider=_REVISION,
    )


if __name__ == "__main__":
    print(json.dumps(_replay(), sort_keys=True, indent=1))
