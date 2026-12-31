"""Contrast geometric forecasts and elastic coverage on the frozen FKBP pair."""

import argparse
import json
from pathlib import Path

import numpy as np

from devtools.ensemble_kinetics import _summarize
from devtools.fkbp12_ensemble import _fit
from devtools.fkbp_partition import (
    _frozen,
    _kinetic,
    _nearest,
    _paired,
    _predict,
    _predictions,
    _prototypes,
    _rates,
    _vector,
    _voxels,
)


def _load(path):
    with np.load(path) as file:
        return dict(file)


def _elastic(folder, centers, limits):
    result = {}
    for tag in ("1", "2", "4"):
        root = folder / f"elastic{tag}"
        rows = json.loads((root / "history.json").read_text())
        labels, d = _nearest(_vector(_load(root / "proposals.npz")), centers)
        for r, j, distance in zip(rows, labels, d, strict=True):
            r.update(
                label=int(j),
                inside=bool(j >= 0 and distance <= limits[j]),
                distance=float(distance),
            )
        accepted = [r for r in rows[1:] if r["accepted"]]
        support = sorted({r["label"] for r in accepted if r["inside"]})
        result[tag] = dict(
            passed=len(accepted),
            inside=sum(r["inside"] for r in accepted),
            observed=support,
            extra=sorted(set(support) - {rows[0]["label"]}),
            proposals=rows,
        )
    return result


def _experiment(folder, out):
    reference = _load(folder / "reference.npz")
    start = reference["targets"][0]
    traces = [_load(folder / f"R{i}.npz") for i in (1, 2, 3)]
    for t in traces:
        np.testing.assert_array_equal(t["ps"], np.arange(1, 10001) * 10)
        np.testing.assert_allclose(
            np.linalg.norm(t["directions"], axis=-1), 1.0, atol=1e-9
        )
    events = np.stack(
        [
            (np.linalg.norm(t["targets"][:, 2] - start[2], axis=1) <= 0.1)
            & (t["margins"][:, 2] > 0)
            for t in traces
        ]
    )
    inputs = {
        "local": [_vector(t, directional=False) for t in traces],
        "whole": [_vector(t, whole=True, directional=False) for t in traces],
        "directional": [_vector(t) for t in traces],
        "whole_directional": [_vector(t, whole=True) for t in traces],
        "protein": [t["protein"].reshape(len(t["ps"]), -1) for t in traces],
    }
    inputs["eight"] = inputs["directional"]
    labels = {}
    models = {}
    novelty = {}
    for method, x in inputs.items():
        y, c, limits, d = _frozen(x, 8 if method == "eight" else 4)
        labels[method] = y
        models[method] = c
        models[method + "_limits"] = limits
        novelty[method] = [
            int(((r >= 0) & (s > limits[r])).sum()) for s, r in zip(d, y, strict=True)
        ]
    models["radius"] = _prototypes(inputs["directional"][0])
    labels["radius"] = np.stack(
        [_nearest(x, models["radius"], 0.35)[0] for x in inputs["directional"]]
    )
    for offset in (0.2, 0.1):
        k = f"grid{round(100 * offset)}"
        labels[k], models[k] = _voxels(traces, start, offset)
    forecast, predictions = _predict(labels, events)
    y = labels["directional"]
    kinetic = _kinetic(y, events)
    reps = []
    for j, x in enumerate(models["directional"]):
        ids = np.flatnonzero(y[0] == j)
        rep = int(
            ids[np.linalg.norm(inputs["directional"][0][ids] - x, axis=1).argmin()]
        )
        reps.append(
            dict(label=j, structure_index=rep + 1, time_ps=int(traces[0]["ps"][rep]))
        )
    overlap = np.zeros((4, 4), int)
    valid = (y[2] >= 0) & (labels["protein"][2] >= 0)
    np.add.at(overlap, (y[2, valid], labels["protein"][2, valid]), 1)
    out.mkdir()
    rates, support = _rates(y[1], events[1], 4)
    np.savez_compressed(out / "models.npz", **models, rates=rates, calibration=support)
    np.savez_compressed(out / "labels.npz", **labels, events=events)
    np.savez_compressed(out / "forecasts.npz", **predictions)
    return dict(
        groups=kinetic,
        novelty=novelty,
        forecast=forecast,
        overlap=overlap.tolist(),
        representatives=reps,
        observations=[_summarize(t, start) for t in traces],
        elastic=_elastic(folder, models["directional"], models["directional_limits"]),
    )


def _transfer(source, out):
    # Compare donor positions AND orientations in the FKBP12 pocket axes.
    a, b = [_load(source / name / "reference.npz") for name in ("2ppp_A", "3kz7_A")]
    rotation, origin, offset = _fit(b["protein"], a["protein"][0])
    anchors = (b["protein"] - origin) @ rotation + offset
    rms = np.sqrt(((anchors - a["protein"]) ** 2).sum(axis=-1).mean())
    model = _load(out / "2ppp_A" / "models.npz")
    incoming = _load(out / "3kz7_A" / "labels.npz")
    base = _load(out / "2ppp_A" / "labels.npz")["events"][1, 10:].mean()
    limit = model["directional_limits"]
    rows = []
    transfer = []
    for i, y in enumerate(incoming["events"], 1):
        t = _load(source / "3kz7_A" / f"R{i}.npz")
        t["targets"] = (t["targets"] - origin) @ rotation + offset
        t["directions"] = t["directions"] @ rotation
        labels, distance = _nearest(_vector(t), model["directional"])
        transfer.append(labels)
        predicted = _predictions(labels, model["rates"])
        freq = np.full(len(predicted), base)
        inside = (labels >= 0) & (distance <= limit[labels])
        rows.append(
            dict(
                events=int(y[10:].sum()),
                outside=int(((labels >= 0) & ~inside).sum()),
                tied=int((labels < 0).sum()),
                occupancy=np.bincount(labels[labels >= 0], minlength=4).tolist(),
                comparison=_paired(y[10:], predicted, freq),
                inside_only=_paired(
                    y[10:], predicted, freq, inside[:-10] & np.isfinite(predicted)
                ),
            )
        )
    np.savez_compressed(
        out / "transfer.npz",
        rotation=rotation,
        origin=origin,
        offset=offset,
        labels=np.stack(transfer),
    )
    return dict(anchor_rms_nm=float(rms), baseline=float(base), replicas=rows)


def _run(source, dest, prior):
    dest.mkdir()
    result = {
        entry: _experiment(source / entry, dest / entry)
        for entry in ("2ppp_A", "3kz7_A")
    }
    if prior:
        first = _load(dest / "2ppp_A" / "labels.npz")
        original = _load(prior / "k2" / "assignments.npz")
        for key, old in (
            ("local", "pharmacophore"),
            ("events", "events"),
            ("protein", "protein"),
        ):
            np.testing.assert_array_equal(first[key], original[old])
    result["transfer"] = _transfer(source, dest)
    return result


if __name__ == "__main__":
    import ackredit
    import metabasis

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--previous", type=Path)
    args = p.parse_args()
    with (
        ackredit.session("FKBP transfer"),
        ackredit.capture("Kinetics") as capture,
        metabasis.attribution(),
    ):
        result = _run(args.source, args.dest, args.previous)
    (args.dest / "attribution.json").write_text(capture.attribution.to_json())
    (args.dest / "results.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
