"""Freeze replica-reserve opening pairs for the FKBP protection study."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from devtools.fkbp12_ensemble import _coordinates
from devtools.fkbp_elastic_targets import _ENTRIES, _paths
from devtools.fkbp_recurrence import _check_inputs
from devtools.fkbp_rotamer_targets import (
    _archive,
    _opening,
    _source_pairs,
    _verify_projection,
)
from devtools.fkbp_transfer import _load


def _choose_pairs(margins, tips, labels, nearest, keys, *, excluded=()):
    origins = _opening(margins)
    initial = np.array([keys[i][1] == "ASP" for i in nearest[origins, 0]])
    matched = (labels[origins] >= 0) & (labels[origins + 1] >= 0) & initial
    candidates = origins[matched]
    if len(excluded):
        outside = np.all(abs(candidates[:, None] - np.asarray(excluded)) >= 100, axis=1)
        candidates = candidates[outside]
    if not len(candidates):
        return origins, candidates, []
    vector = np.c_[
        margins[candidates, 0],
        margins[candidates + 1, 0],
        np.linalg.norm(tips[candidates + 1, 0] - tips[candidates, 0], axis=1),
    ]
    dist = np.linalg.norm(vector - np.median(vector, axis=0), axis=1)
    ranking = candidates[np.lexsort((candidates, dist))]
    picked = [int(ranking[0])]
    alternate = next((int(i) for i in ranking[1:] if abs(i - picked[0]) >= 100), None)
    if alternate is not None:
        picked.append(alternate)
    return origins, candidates, picked


def _draw(root, original, entry, replica, out, *, excluded=()):
    results = {}
    base, kin = _paths(root, "nm", entry)
    ang, ang_kin = _paths(root, "ang", entry)
    labels = _load(kin / "labels.npz")["directional"][replica - 1]
    np.testing.assert_array_equal(
        labels, _load(ang_kin / "labels.npz")["directional"][replica - 1]
    )
    x, y = (_load(k / f"R{replica}.npz") for k in (base, ang))
    for key in ("margins", "targets", "nearest", "ps", "directions"):
        np.testing.assert_allclose(x[key], y[key], rtol=0, atol=1e-10)
    with TemporaryDirectory() as scratch:
        template, mapping, xtc = _archive(
            root, original, Path(scratch), entry, replica=replica
        )
        outcomes = [
            _choose_pairs(
                t["margins"],
                t["targets"],
                labels,
                t["nearest"],
                mapping["keys"],
                excluded=excluded,
            )
            for t in (x, y)
        ]
        for a, b in zip(*outcomes, strict=True):
            np.testing.assert_array_equal(a, b)
        origins, eligible, selected = outcomes[0]
        ref = _coordinates(template)[0]
        idx = np.unique([i for t in selected for i in (t, t + 1)]).astype(int)
        raw = _source_pairs(xtc, idx + 1, ref)
        if len(idx):
            _verify_projection(
                np.stack([raw[i + 1] for i in idx]), idx, x, ref, mapping
            )
        arrays = dict(reference=ref)
        for count, t in enumerate(selected):
            case = f"{entry}-R{replica}-{count + 1}"
            rows = [t, t + 1]
            arrays[case] = np.stack([raw[i + 1] for i in rows])
            results[case] = dict(
                indices=[t + 1, t + 2],
                times_ps=x["ps"][rows].astype(int).tolist(),
                tip_nm=x["targets"][rows, 0].tolist(),
                clearance_nm=x["margins"][rows, 0].tolist(),
                nearest=x["nearest"][rows, 0].tolist(),
                nearest_keys=[mapping["keys"][i] for i in x["nearest"][rows, 0]],
                classes=labels[rows].tolist(),
            )
    np.savez_compressed(out / f"{entry}-R{replica}.npz", **arrays)
    return dict(observed=len(origins), eligible=len(eligible), cases=results)


def _freeze(transfer, original, out):
    _check_inputs(transfer)
    out.mkdir()
    results = {}
    for entry in _ENTRIES:
        for replica in (2, 3):
            results[f"{entry}-R{replica}"] = _draw(
                transfer, original, entry, replica, out
            )
            print(
                entry, replica, results[f"{entry}-R{replica}"]["eligible"], flush=True
            )
    with (out / "reserve.json").open("x") as stream:
        print(json.dumps(results, indent=2, allow_nan=False), file=stream)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "original", "output"):
        p.add_argument(field, type=Path)
    a = p.parse_args()
    _freeze(a.transfer, a.original, a.output)
