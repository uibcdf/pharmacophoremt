"""Generate fixed-budget FKBP torsional proposals without trajectory outcomes."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _fit, _sha
from devtools.fkbp_coupled_motion import _regions
from devtools.fkbp_elastic_nomination import _PARENT_SHA, _slots
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_receptor_nomination import _isolated, _read, _template
from devtools.fkbp_rotamer_comparison import (
    _angular_distance,
    _Measure,
    _rotate,
    _system,
    _torsions,
)
from devtools.fkbp_torsional_capability import _network
from devtools.fkbp_transfer import _load

_ARMS = ("direct", "modal", "fixed_oh")
_ANGLES = (15, 45)
_FIXED_OH = (0, 1, 3, 4)
_TOLERANCE = 1e-8


def _directions(rank):
    if rank == 5:
        return np.vstack((np.eye(rank), [1, -1, 1, 1, -1]))
    if rank == 4:
        return np.vstack((np.eye(rank), [1, 1, 1, 1], [1, -1, 1, -1]))
    raise ValueError("The benchmark requires all four or five internal modes")


def _plan(basis):
    basis = np.asarray(basis, dtype=float)
    top = basis[np.argmax(abs(basis), axis=0), np.arange(basis.shape[1])]
    if not np.isfinite(top).all() or np.any(top == 0):
        raise ValueError("Each angle mode must have a finite nonzero peak")
    combination = _directions(len(top)) / top
    peaks = abs(combination @ basis.T).max(axis=1)
    if np.any(peaks <= 1e-12):
        raise ValueError("The registered modal mixture has no angular displacement")
    positive = combination / peaks[:, None]
    signed = np.stack((positive, -positive), axis=1).reshape(-1, len(top))
    weights = np.vstack([np.deg2rad(amplitude) * signed for amplitude in _ANGLES])
    return weights, weights @ basis.T


def _topology(system, fixed, size):
    import molsysmt as msm

    bonds = np.asarray(
        msm.get(system, element="bond", bonded_atom_pairs=True), dtype=int
    )
    neighbors = [[] for _ in range(size)]
    for a, b in bonds:
        neighbors[a].append(b)
        neighbors[b].append(a)
    held = np.zeros(size, dtype=bool)
    held[fixed] = True
    triplets = [
        (a, center, b)
        for center, adjacent in enumerate(neighbors)
        for a, b in combinations(sorted(adjacent), 2)
        if 0 < sum(held[[a, center, b]]) < 3
    ]
    return bonds, np.asarray(triplets, dtype=int).reshape(-1, 3)


def _lengths(x, edges):
    return np.linalg.norm(x[:, edges[:, 0]] - x[:, edges[:, 1]], axis=-1)


def _angles(x, triplets):
    a, b, c = x[:, triplets].transpose(2, 0, 1, 3)
    u, v = a - b, c - b
    return np.arctan2(np.linalg.norm(np.cross(u, v), axis=-1), (u * v).sum(axis=-1))


def _boundary(positions, parent, mapping, fixed, bonds, triplets):
    anchors = mapping["anchors"]
    fit, origin, offset = _fit(positions[:, anchors], parent[anchors])
    aligned = (positions[:, fixed] - origin) @ fit + offset
    drift = np.linalg.norm(aligned - parent[fixed], axis=-1).max(axis=1)
    length = abs(_lengths(positions, bonds) - _lengths(parent[None], bonds)).max(axis=1)
    bend = abs(_angles(positions, triplets) - _angles(parent[None], triplets)).max(
        axis=1
    )
    return np.column_stack((drift, length, bend))


def _finite(network, quartets, folder, name):
    import elastnetmt as enm

    from pharmacophoremt import pyunitwizard as puw

    modes = enm.torsional_modes(network, quartets)
    if len(modes.eigenvalues) != len(quartets):
        return None
    weights, offsets = _plan(modes.angular_modes_rad_per_nm)
    samples = enm.sample_torsional_modes(network, modes, puw.quantity(weights, "nm"))
    np.testing.assert_allclose(
        _angular_distance(
            samples.requested_angles_rad, modes.reference_angles_rad + offsets
        ),
        0,
        atol=_TOLERANCE,
        rtol=0,
    )
    modes.save(folder / f"{name}-modes.npz")
    samples.save(folder / f"{name}-samples.npz")
    return _coordinates(samples.molecular_system), offsets


def _case(template, parent, ref, mapping, centers, start, folder):
    source = _system(template, parent)
    groups, fixed_groups, _, _ = _regions(
        source, mapping, {"nearest": [start["nearest"]]}
    )
    complete = np.asarray([q for group in groups for q in group], dtype=int)
    fixed = np.intersect1d(*fixed_groups)
    bonds, triplets = _topology(source, fixed, len(parent))
    start_angles = _torsions(source, complete)
    measure = _Measure(parent, ref, mapping, centers)
    baseline = measure(parent)
    if (baseline["nearest"], baseline["label"]) != (start["nearest"], start["label"]):
        raise ValueError("Changed isolated receptor identity")
    np.testing.assert_allclose(
        baseline["clearance_nm"], start["clearance_nm"], atol=1e-10, rtol=0
    )

    network = _network(source, mapping, start["nearest"])
    _, offsets = _plan(np.eye(len(complete)))
    candidates = {
        "direct": (
            np.stack(
                [
                    _coordinates(_rotate(source, complete, start_angles + a, fixed))[0]
                    for a in offsets
                ]
            ),
            offsets,
        ),
        "modal": _finite(network, complete, folder, "modal"),
        "fixed_oh": _finite(network, complete[list(_FIXED_OH)], folder, "fixed_oh"),
    }
    results, coordinates, selected = {}, {}, {}
    for arm, outcome in candidates.items():
        if outcome is None:
            results[arm] = dict(status="rank_deficient", slots=24, rows=[])
            selected[arm] = []
            continue
        x, angles = outcome
        if len(x) != 24:
            raise ValueError("A torsional arm supplied a different proposal count")
        if arm == "fixed_oh":
            expanded = np.zeros((len(x), len(complete)))
            expanded[:, _FIXED_OH] = angles
            angles = expanded
        geometry = _boundary(x, parent, mapping, fixed, bonds, triplets)
        rows = []
        for i, (xyz, increment, deviations) in enumerate(
            zip(x, angles, geometry, strict=True)
        ):
            record = measure(xyz)
            accepted = bool(np.all(deviations <= _TOLERANCE))
            key = f"{arm}-{i:02d}"
            rows.append(
                dict(
                    name=key,
                    peak_deg=_ANGLES[i // 12],
                    offsets_rad=increment.tolist(),
                    geometry=record,
                    covalent=accepted,
                    max_fixed_shift_nm=float(deviations[0]),
                    max_bond_change_nm=float(deviations[1]),
                    max_boundary_angle_change_rad=float(deviations[2]),
                )
            )
            coordinates[key] = xyz
        results[arm] = dict(status="complete", slots=len(rows), rows=rows)
        selected[arm] = _slots([r for r in rows if r["covalent"]])
    np.savez_compressed(folder / "coordinates.npz", **coordinates)
    _write(
        folder,
        "populations.json",
        dict(
            baseline=baseline,
            quartets=complete.tolist(),
            exterior=fixed.tolist(),
            n_bonds=len(bonds),
            n_boundary_angles=len(triplets),
            arms=results,
        ),
    )
    return dict(
        selected=selected, artifacts={p.name: _sha(p) for p in sorted(folder.iterdir())}
    )


def _receipt(path):
    source = _read(path)
    return dict(
        forecast_sha256=_sha(path),
        parents_sha256=source["parents_sha256"],
        cases={
            name: dict(
                artifacts=row["artifacts"],
                slots={
                    arm: [
                        {k: slot[k] for k in ("candidate", "tip_nm", "label")}
                        for slot in values
                    ]
                    for arm, values in row["selected"].items()
                },
            )
            for name, row in source["cases"].items()
        },
    )


def _forecast(parents, receipt, out):
    if _sha(receipt) != _PARENT_SHA:
        raise ValueError("Changed FKBP parent receipt")
    schema = _isolated(parents, receipt)
    result = {}
    out.mkdir()
    for division, group in schema["divisions"].items():
        entry, _ = division.split("-R")
        template, mapping = _template(parents, entry)
        data = _load(parents / f"{division}.npz")
        for name, start in group["cases"].items():
            if start["status"] != "available":
                continue
            print("forecast", name, flush=True)
            folder = out / name
            folder.mkdir()
            result[name] = _case(
                template,
                data[name],
                data["reference"],
                mapping,
                data["centers"],
                start,
                folder,
            )
    _write(out, "forecast.json", dict(parents_sha256=_sha(receipt), cases=result))
    _write(out, "receipt.json", _receipt(out / "forecast.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parents", "receipt", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    _forecast(args.parents, args.receipt, args.output)
