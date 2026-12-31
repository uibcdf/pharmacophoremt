"""Kinetic diagnostics for the registered #212 controls and FKBP12 E60Q.

Metabasis counts the original trajectories. The four-label comparison
is specific to this dataset and does not certify a molecular MSM.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.cluster.vq import kmeans2, vq
from scipy.spatial.distance import pdist

from devtools.pharmacophore_basins import _matrix


def _counts(replicas, n, lag=1):
    """Count every offset of contiguous labels. A negative breaks a window."""
    from metabasis import TransitionNetwork

    if lag < 1:
        raise ValueError("Require a positive lag")
    strands = []
    direct = np.zeros((n, n), dtype=int)
    for row in replicas:
        row = np.asarray(row, dtype=np.int64)
        if len(row) <= lag:
            continue
        gaps = np.flatnonzero(row < 0)
        for left, right in zip(np.r_[-1, gaps], np.r_[gaps, len(row)], strict=True):
            piece = row[left + 1 : right]
            if len(piece) > lag:
                strands.extend(piece[i::lag] for i in range(lag))
        windows = np.lib.stride_tricks.sliding_window_view(row, lag + 1)
        valid = windows[(windows >= 0).all(axis=1)]
        np.add.at(direct, (valid[:, 0], valid[:, -1]), 1)
    graph = TransitionNetwork(strands, dt=lag) if strands else TransitionNetwork(dt=lag)
    matrix = _matrix(graph, n)
    np.testing.assert_array_equal(matrix, direct)
    return matrix


def _blind(counts):
    """Complete-linkage control on TV distances, without a supplied partition."""
    support = counts.sum(axis=1)
    if support.min() < 100:
        return {"status": "insufficient rows"}
    distances = pdist(counts / support[:, None], "cityblock") / 2
    labels = (
        fcluster(linkage(distances, method="complete"), t=0.25, criterion="distance")
        - 1
    )
    group = np.eye(labels.max() + 1, dtype=int)[labels]
    grouped = group.T @ counts @ group
    exits = grouped.sum(axis=1) - grouped.diagonal()
    entries = grouped.sum(axis=0) - grouped.diagonal()
    if len(grouped) < 2:
        status = "one group"
    elif min(entries.min(), exits.min()) < 50:
        status = "insufficient exchanges"
    elif (exits / grouped.sum(axis=1)).max() >= 0.02:
        status = "fast"
    else:
        status = "candidate"
    return dict(status=status, labels=labels.tolist(), grouped=grouped.tolist())


def _tv(a, b):
    return float(np.abs(a - b).sum() / 2)


def _direct(rows, k=1):
    return _counts([rows], 4, k)


def _timescale(p, k):
    magnitude = np.sort(np.abs(np.linalg.eigvals(p)))[-2]
    return float(-10 * k / np.log(magnitude)) if 0 < magnitude < 1 else None


def _lags(row):
    if (row < 0).any():
        raise ValueError("Predecessor diagnostics require a complete replica")
    estimates = {}
    base = None
    for k in (1, 5, 10, 50):
        c = _direct(row, k)
        if c.sum(axis=1).min() == 0:
            estimates[str(k)] = {"status": "unsupported", "counts": c.tolist()}
            continue
        p = c / c.sum(axis=1, keepdims=True)
        if k == 1:
            base = p
        predicted = np.linalg.matrix_power(base, k) if base is not None else None
        error = (
            [_tv(a, b) for a, b in zip(predicted, p, strict=True)]
            if predicted is not None
            else None
        )
        # Compare futures at the same lag with and without the predecessor.
        triples = np.zeros((4, 4, 4), int)
        np.add.at(triples, (row[: -2 * k], row[k:-k], row[2 * k :]), 1)
        conditional = [
            _tv(v / v.sum(), p[i])
            for block in triples
            for i, v in enumerate(block)
            if v.sum() >= 100
        ]
        estimates[str(k)] = dict(
            counts=c.tolist(),
            tau_ps=_timescale(p, k),
            row_tv=error,
            predecessor_max_tv=max(conditional, default=None),
            supported_histories=len(conditional),
        )
    return estimates


def _forecast(cal, test, y_cal, y_test, k=10):
    if (cal < 0).any() or (test < 0).any():
        raise ValueError("Paired prediction requires complete replicas")
    target = y_test[k:].astype(float)
    support = np.bincount(cal[:-k], minlength=4)
    totals = np.bincount(cal[:-k], weights=y_cal[k:], minlength=4)
    rates = np.divide(totals, support, out=np.full(4, np.nan), where=support > 0)
    predicted = rates[test[:-k]]
    mask = np.isfinite(predicted)

    def risk(a):
        return float(np.mean((a[mask] - target[mask]) ** 2)) if mask.any() else None

    return dict(
        support=support.tolist(),
        n=int(mask.sum()),
        requested=len(target),
        probabilities=[float(x) if np.isfinite(x) else None for x in rates],
        brier=risk(predicted),
        persistence=risk(y_test[:-k]),
        frequency=risk(np.full_like(target, y_cal[k:].mean())),
    )


def _features(trace):
    return np.column_stack(
        (trace["targets"].reshape(len(trace["targets"]), 9), trace["margins"])
    )


def _summarize(trace, ref):
    clear = trace["margins"] > 0
    local = np.linalg.norm(trace["targets"] - ref, axis=-1) <= 0.1
    whole = np.linalg.norm(trace["whole"] - ref, axis=-1) <= 0.1
    support = local & clear
    return dict(
        total=len(clear),
        clear=clear.sum(axis=0).tolist(),
        within_and_clear=support.sum(axis=0).tolist(),
        joint=int(support.all(axis=1).sum()),
        fit_changes=((local ^ whole) & clear).sum(axis=0).tolist(),
        limiting_atoms=[int(np.bincount(i).argmax()) for i in trace["nearest"].T],
    )


def _kinetics(source, save):
    with np.load(source / "ensemble.npz") as f:
        ensemble = dict(f)
    meta = json.loads((source / "lineage.json").read_text())
    indices = [x["index"] for x in meta if x["accepted"]]
    ref = ensemble["targets"][0]
    traces = []
    for i in (1, 2, 3):
        with np.load(source / f"R{i}.npz") as z:
            traces.append(dict(z))
    observations = [
        (np.linalg.norm(t["targets"][:, 2] - ref[2], axis=1) <= 0.10)
        & (t["margins"][:, 2] > 0)
        for t in traces
    ]
    summary = [_summarize(x, ref) for x in traces]
    vectors = {
        "pharmacophore": [_features(t) for t in traces],
        "protein": [t["protein"].reshape(len(t["protein"]), -1) for t in traces],
    }
    result = {}
    records = {}
    for name, x in vectors.items():
        centers, _ = kmeans2(x[0], 4, minit="++", seed=592, iter=60, missing="raise")
        train, cal, test = [vq(row, centers)[0] for row in x]
        records[name] = np.stack([train, cal, test])
        records[name + "_centers"] = centers
        scores = _forecast(cal, test, observations[1], observations[2])
        result[name] = dict(
            occupancy=[
                np.bincount(y, minlength=4).tolist() for y in (train, cal, test)
            ],
            discovery=[_blind(_direct(y)) for y in (train, cal, test)],
            lags=[_lags(y) for y in (train, cal, test)],
            forecast=scores,
        )
        if name == "pharmacophore":
            # Select actual R1 occurrences nearest to the fitted means.
            representatives = []
            for j in range(4):
                ids = np.flatnonzero(train == j)
                d = np.linalg.norm(x[0][ids] - centers[j], axis=1)
                i = int(ids[d.argmin()])
                representatives.append(
                    dict(
                        label=j,
                        structure_index=i + 1,
                        time_ps=float(traces[0]["time_ps"][i]),
                        distance=float(d.min()),
                        limit=float(np.quantile(d, 0.95)),
                    )
                )
            proposal_labels, distances = vq(_features(ensemble), centers)
            result[name].update(
                representatives=representatives,
                elastic=[
                    dict(
                        **row,
                        nearest_class=int(j),
                        distance=float(d),
                        inside_R1_p95=bool(d <= representatives[j]["limit"]),
                        clear=(ensemble["margins"][i] > 0).tolist(),
                        limiting=ensemble["nearest"][i].tolist(),
                        margins_nm=ensemble["margins"][i].tolist(),
                        max_target_shift_nm=float(
                            np.linalg.norm(ensemble["targets"][i] - ref, axis=1).max()
                        ),
                    )
                    for i, (row, j, d) in enumerate(
                        zip(meta, proposal_labels, distances, strict=True)
                    )
                ],
            )
    # Descriptive sensitivity after scoring. Keep the calibration fixed and
    # omit targets crossing block boundaries. Blocks are not new replicas.
    blocks = []
    for lo in range(0, len(observations[2]), 1000):
        end = lo + 1000
        risks = {}
        for name in vectors:
            _, cal, test = records[name]
            scores = _forecast(
                cal, test[lo:end], observations[1], observations[2][lo:end]
            )
            risks[name] = scores["brier"]
            if scores["n"] != 990:
                raise ValueError("Incomplete paired block")
        blocks.append(
            dict(
                **risks,
                frequency=scores["frequency"],
                persistence=scores["persistence"],
            )
        )
    result["test_blocks"] = blocks
    overlap = np.zeros((4, 4), int)
    np.add.at(overlap, (records["pharmacophore"][2], records["protein"][2]), 1)
    np.savez_compressed(
        save / "assignments.npz", **records, events=np.stack(observations)
    )
    return dict(
        accepted=indices, summary=summary, contingency=overlap.tolist(), **result
    )


def main():
    import ackredit
    import metabasis

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        ackredit.session("FKBP12 E60Q"),
        ackredit.capture("transition counts") as capture,
        metabasis.attribution(),
    ):
        result = _kinetics(args.source, args.output)
    (args.output / "attribution.json").write_text(capture.attribution.to_json())
    (args.output / "kinetics.json").write_text(
        json.dumps(result, allow_nan=False, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
