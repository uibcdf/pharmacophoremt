"""Freeze and reopen the FKBP target openings used by #219."""

import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from devtools.fkbp12_ensemble import _PAIRS, _SITE, _coordinates, _sha, _source
from devtools.fkbp_directions import _INPUTS, _SECOND, _vectors
from devtools.fkbp_partition import _nearest, _vector
from devtools.fkbp_recurrence import _check_inputs
from devtools.fkbp_transfer import _load

_ENTRIES = ("2ppp_A", "3kz7_A")
_LAG = 10
_TYR = 2


def _pairs(trace, labels):
    tip = trace["targets"][:, _TYR]
    margin = trace["margins"][:, _TYR]
    tip_delta = tip[_LAG:] - tip[:-_LAG]
    opening = (
        (margin[:-_LAG] <= -0.005)
        & (margin[_LAG:] >= 0.005)
        & (np.linalg.norm(tip_delta, axis=1) >= 0.02)
        & (labels[:-_LAG] >= 0)
        & (labels[_LAG:] >= 0)
        & (labels[:-_LAG] != labels[_LAG:])
    )
    origins = np.flatnonzero(opening)
    return origins, np.c_[tip_delta[opening], margin[origins + _LAG] - margin[origins]]


def _select(traces, labels):
    origins, vectors = _pairs(traces[0], labels[0])
    if not len(origins):
        return None
    middle = np.median(vectors, axis=0)
    idx = int(np.argmin(np.linalg.norm(vectors - middle, axis=1)))
    start = int(origins[idx])
    stop = start + _LAG
    direction = vectors[idx, :3] / np.linalg.norm(vectors[idx, :3])
    initial, destination = map(int, labels[0][[start, stop]])
    reps = []
    for trace, path in zip(traces, labels, strict=True):
        candidates, displacements = _pairs(trace, path)
        match = (path[candidates] == initial) & (path[candidates + _LAG] == destination)
        signed = displacements[match, :3] @ direction
        reps.append(
            dict(
                qualifying=len(candidates),
                same_pair=len(signed),
                median_signed_nm=float(np.median(signed)) if len(signed) else None,
            )
        )
    t = traces[0]
    return dict(
        structures=[start + 1, stop + 1],
        time_ps=t["ps"][[start, stop]].astype(int).tolist(),
        classes=[initial, destination],
        tip_nm=t["targets"][[start, stop], _TYR].tolist(),
        clearance_nm=t["margins"][[start, stop], _TYR].tolist(),
        nearest=t["nearest"][[start, stop], _TYR].tolist(),
        change_nm=vectors[idx].tolist(),
        median_nm=middle.tolist(),
        replica_support=reps,
    )


def _paths(root, unit, entry):
    return root / unit / entry, root / f"{unit}-kin" / entry


def _freeze(root, unit):
    result = {}
    for entry in _ENTRIES:
        base, kin = _paths(root, unit, entry)
        labels = _load(kin / "labels.npz")["directional"]
        traces = [_load(base / f"R{i}.npz") for i in (1, 2, 3)]
        for trace in traces:
            np.testing.assert_array_equal(trace["ps"], np.arange(1, 10001) * 10)
        result[entry] = _select(traces, labels)
    return result


def _materialize(transfer, original, scratch, entry, target):
    import mdtraj
    import molsysmt as msm

    from pharmacophoremt import pyunitwizard as puw

    scratch.mkdir()
    folder = original / "input" if entry == "2ppp_A" else transfer / "input"
    archive = folder / f"{entry}.zip"
    if _sha(archive) != _INPUTS[entry][0]:
        raise ValueError("Changed ATLAS archive")
    xtc = f"{entry}_prod_R1_fit.xtc"
    with ZipFile(archive) as z:
        for name in (f"{entry}.pdb", xtc):
            z.extract(name, scratch)
    site = _SITE if entry == "2ppp_A" else _SECOND
    donors = [(site[_SITE.index(r)], *atoms) for r, *atoms in _PAIRS]
    system, mapping = _source(scratch, entry=entry, site=site, donors=donors)
    base, kin = _paths(transfer, "nm", entry)
    frozen_map = json.loads((base / "mapping.json").read_text())
    if {key: np.asarray(v).tolist() for key, v in mapping.items()} != frozen_map:
        raise ValueError("Changed atom map")
    reference = _coordinates(system)[0]
    coords = []
    with mdtraj.formats.XTCTrajectoryFile(str(scratch / xtc)) as reader:
        for i in (0, *target["structures"]):
            reader.seek(i)
            x, time, step, _ = reader.read(1)
            if len(x) != 1 or time[0] != 10 * i or step[0] != 5000 * i:
                raise ValueError("Changed ATLAS structure location")
            coords.append(x[0].astype(float))
    np.testing.assert_allclose(coords[0], reference, atol=1e-4, rtol=0)
    observed = np.stack(coords[1:])
    trace = _vectors(observed, reference, mapping)
    prior = _load(base / "R1.npz")
    rows = np.array(target["structures"]) - 1
    for key in ("targets", "margins", "directions"):
        np.testing.assert_allclose(trace[key], prior[key][rows], atol=1e-6, rtol=0)
    np.testing.assert_array_equal(trace["nearest"], prior["nearest"][rows])
    centers = _load(kin / "models.npz")["directional"]
    np.testing.assert_array_equal(
        _nearest(_vector(trace), centers)[0], target["classes"]
    )
    msm.set(system, coordinates=puw.quantity(observed[:1], "nm"))
    np.testing.assert_allclose(_coordinates(system)[0], observed[0], atol=1e-12, rtol=0)
    return system, reference, mapping, centers, observed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transfer", type=Path)
    parser.add_argument("unit", choices=("nm", "ang"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    _check_inputs(args.transfer)
    with args.output.open("x") as stream:
        print(json.dumps(_freeze(args.transfer, args.unit), indent=2), file=stream)
