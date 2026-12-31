"""Replay #217 from the two retained FKBP archives. Write into a new directory."""

import argparse
import json
from pathlib import Path

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _sha
from devtools.fkbp_commitment import _LAGS, _control, _diagnose, _horizon, _simulation
from devtools.fkbp_cores import (
    _boundary,
    _boundary_table,
    _excursions,
    _inner,
    _intervals,
    _medoid,
    _occupancy,
    _rules,
    _sampling,
    _thresholds,
)
from devtools.fkbp_directions import _vectors
from devtools.fkbp_partition import _vector
from devtools.fkbp_transfer import _load
from devtools.verify_fkbp_transfer import _export

_MANIFEST = "cb7da5aa2ca66f6211c65c1f286e55d173303af372156851b998a636282fb56b"


def _check_inputs(root):
    manifest = root / "SHA256SUMS"
    if _sha(manifest) != _MANIFEST:
        raise ValueError("Unregistered input inventory")
    for line in manifest.read_text().splitlines():
        digest, name = line.split("  ", 1)
        if _sha(root / name) != digest:
            raise ValueError(f"Input changed at {name}")


def _projected_depth(points, centers, y):
    """Independent projection onto the oriented plane normals."""
    result = np.full(len(y), np.inf)
    for i, a in enumerate(centers):
        match = y == i
        for j, b in enumerate(centers):
            if i == j:
                continue
            normal = (a - b) / np.linalg.norm(a - b)
            d = (points[match] - (a + b) / 2) @ normal
            result[match] = np.minimum(result[match], d)
    result[y < 0] = 0
    return result


def _representatives(x, labels, hits, centers, events):
    rows = []
    for i, c in enumerate(centers):
        members = np.flatnonzero(labels[0] == i)
        ids = members[hits[0][members]]
        medoid = _medoid(x[0], ids)
        original = int(members[np.linalg.norm(x[0][members] - c, axis=1).argmin()])
        test = x[2][labels[2] == i]

        def distance(j):
            return (
                float(np.linalg.norm(test - x[0][j], axis=1).mean())
                if len(test)
                else None
            )

        rows.append(
            dict(
                label=i,
                structure_index=medoid + 1,
                time_ps=(medoid + 1) * 10,
                core_visits=len(ids),
                event=bool(events[0, medoid]),
                original_index=original + 1,
                original_core=bool(hits[0, original]),
                original_event=bool(events[0, original]),
                test_count=len(test),
                test_mean_nm=distance(medoid),
                original_mean_nm=distance(original),
            )
        )
    return rows


def _elastic(data, centers, cut, limits):
    import elastnetmt as enm

    result = {}
    mapping = {
        k: np.asarray(a)
        for k, a in json.loads((data / "mapping.json").read_text()).items()
    }
    for tag in ("1", "2", "4"):
        path = data / f"elastic{tag}"
        history = json.loads((path / "history.json").read_text())
        archive = enm.SampledConformations.load(path / "elastic.zip")
        np.testing.assert_array_equal(archive.parents, [-1] + [0] * 12)
        coords = _coordinates(archive.molecular_system)
        np.testing.assert_array_equal(archive.atom_indices, np.arange(coords.shape[1]))
        x = _vector(_vectors(coords, coords[0], mapping))
        np.testing.assert_allclose(
            x, _vector(_load(path / "proposals.npz")), rtol=0, atol=1e-9
        )
        y, d, h = _boundary(x, centers)
        inside = _inner(y, d, h, cut, limits)
        if [r["index"] for r in history] != list(range(13)):
            raise ValueError("Proposal order changed")
        good = np.array([r["accepted"] for r in history])
        good[0] = False
        result[tag] = dict(
            reference=int(y[0]),
            reference_depth_nm=float(h[0]),
            reference_inside=bool(inside[0]),
            accepted=int(good.sum()),
            in_core=int((inside & good).sum()),
            deeper=int((good & (h > h[0])).sum()),
            other_core=int((good & inside & (y != y[0])).sum()),
            min_depth_nm=float(h[good].min()) if good.any() else None,
            max_depth_nm=float(h[good].max()) if good.any() else None,
            history=[
                dict(
                    index=i,
                    accepted=r["accepted"],
                    inside=bool(inside[i]),
                    label=int(y[i]),
                    depth_nm=float(h[i]),
                    distance_nm=float(d[i]),
                )
                for i, r in enumerate(history)
            ],
        )
    return result


def _one_replica(y, hits, depth, band, paths, rng):
    perm = rng.permutation(len(y))
    return dict(
        boundaries=_boundary_table(y, depth, band),
        runs=_excursions(y, hits),
        raw=_intervals(y),
        sampled=_sampling(y, hits),
        shuffle=_control(y[perm], hits[perm]),
        labels={
            key: dict(
                **_occupancy(
                    z, y, hits if key in ("last", "double", "visits") else y >= 0
                ),
                **_intervals(z),
            )
            for key, z in paths.items()
        },
    )


def _study(root, original, out, unit, entry):
    data = root / unit / entry
    fit = root / (unit + "-kin") / entry
    models = _load(fit / "models.npz")
    centers, limits = models["directional"], models["directional_limits"]
    labels = _load(fit / "labels.npz")
    events = labels["events"]
    start = _load(data / "reference.npz")["targets"][0, 2]
    traces = [_load(data / f"R{i}.npz") for i in (1, 2, 3)]
    for t, e in zip(traces, events, strict=True):
        np.testing.assert_array_equal(t["ps"], 10 * np.arange(1, 10001))
        np.testing.assert_array_equal(
            e,
            (np.linalg.norm(t["targets"][:, 2] - start, axis=1) <= 0.10)
            & (t["margins"][:, 2] > 0),
        )
    x = np.stack([_vector(t) for t in traces])
    y, dist, h = [
        np.stack(a) for a in zip(*(_boundary(row, centers) for row in x), strict=True)
    ]
    np.testing.assert_array_equal(y, labels["directional"])
    for points, z, depth in zip(x, y, h, strict=True):
        np.testing.assert_allclose(
            depth, _projected_depth(points, centers, z), rtol=0, atol=1e-10
        )
    band, cut = _thresholds(y[0], dist[0], h[0], limits)
    hits = _inner(y, dist, h, cut, limits)
    paths = [_rules(z, mask) for z, mask in zip(y, hits, strict=True)]
    series = {k: np.stack([p[k] for p in paths]) for k in paths[0]}
    np.savez_compressed(
        out / (entry + ".npz"), **series, depth_nm=h, distance_nm=dist, core=hits
    )
    rng = np.random.default_rng(217)
    observed = [
        _one_replica(y[i], hits[i], h[i], band, paths[i], rng) for i in range(3)
    ]
    kinetics = {}
    matrices = {}
    for key, rows in series.items():
        if key != "visits":
            kinetics[key], matrices[key] = _diagnose(rows)
    forecast = {}
    predictions = {}
    for k in _LAGS:
        forecast[str(k)], rates = _horizon(series, events, matrices, k)
        predictions.update({f"{name}_{k}": p for name, p in rates.items()})
    np.savez_compressed(out / (entry + "-predictions.npz"), **predictions)
    reps = _representatives(x, y, hits, centers, events)
    inputs = original if entry == "2ppp_A" else root / "input"
    native = _export(
        inputs / (entry + ".zip"), entry, data, dict(representatives=reps), out
    )
    return dict(
        band_nm=band.tolist(),
        cut_nm=cut.tolist(),
        radius_nm=limits.tolist(),
        observed=observed,
        kinetics=kinetics,
        forecast=forecast,
        elastic=_elastic(data, centers, cut, limits),
        representatives=reps,
        native=native,
    )


def main():
    import ackredit
    import elastnetmt as enm
    import metabasis

    import pharmacophoremt as phmt
    from pharmacophoremt import pyunitwizard as puw

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("transfer", "fkbp12", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--unit", choices=("nm", "angstrom"), required=True)
    args = parser.parse_args()
    unit = "nm" if args.unit == "nm" else "ang"
    _check_inputs(args.transfer)
    args.out.mkdir()
    with (
        puw.context(
            standard_units=[
                args.unit,
                "ps",
                "radians",
                "K",
                "kJ/mol",
                "kJ/mol/nm",
                "1/ps",
            ]
        ),
        ackredit.session("FKBP recrossings"),
        ackredit.capture("Observed core members") as credits,
        phmt.attribution(),
        enm.attribution(),
        metabasis.attribution(),
    ):
        result = {
            "controls": [
                _simulation(i, p) for i, p in enumerate((0.25, 0.50, 0.99), 2171)
            ]
        }
        for entry in ("2ppp_A", "3kz7_A"):
            result[entry] = _study(args.transfer, args.fkbp12, args.out, unit, entry)
            print(entry, "complete", flush=True)
    (args.out / "attribution.json").write_text(credits.attribution.to_json())
    (args.out / "results.json").write_text(
        json.dumps(result, sort_keys=True, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
