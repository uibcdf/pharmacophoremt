"""Prepare receptor-only FKBP inputs without reading future MD observations."""

import argparse
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _sha
from devtools.fkbp_directions import _vectors
from devtools.fkbp_elastic_targets import _ENTRIES, _paths
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_partition import _nearest, _vector
from devtools.fkbp_recurrence import _check_inputs
from devtools.fkbp_rotamer_targets import _archive, _source_pairs
from devtools.fkbp_transfer import _load

_HORIZON_PS = 500
_STARTS_PS = range(5000, 80001, 15000)
_STRATUM_PS = 15000
_GRID_PS = 500
_GUARD_PS = 1000
_SELECTIONS = (
    "fkbp_protection_reserve_20270101.json",
    "fkbp_target_guidance_reserve_20270101.json",
)


def _grid(excluded):
    return {
        start: [
            t
            for t in range(start, start + _STRATUM_PS, _GRID_PS)
            if not any(
                t - _GUARD_PS < old < t + _HORIZON_PS + _GUARD_PS for old in excluded
            )
        ]
        for start in _STARTS_PS
    }


def _excluded(earlier, division):
    return sorted(
        row["times_ps"][0] for old in earlier for row in old[division]["cases"].values()
    )


def _select(transfer, original, entry, replica, excluded, out):
    division = f"{entry}-R{replica}"
    grid = _grid(excluded)
    times = np.concatenate(list(grid.values())).astype(int)
    physical = times // 10
    nm, kinetics = _paths(transfer, "nm", entry)
    ang, ang_kinetics = _paths(transfer, "ang", entry)
    centers = _load(kinetics / "models.npz")["directional"]
    np.testing.assert_allclose(
        centers, _load(ang_kinetics / "models.npz")["directional"], atol=1e-10, rtol=0
    )
    rows = {}
    with TemporaryDirectory() as scratch:
        folder = Path(scratch)
        template, mapping, xtc = _archive(
            transfer, original, folder, entry, replica=replica
        )
        reference = _coordinates(template)[0]
        raw = _source_pairs(xtc, physical, reference)
        xyz = np.stack([raw[i] for i in physical])
        trace = _vectors(xyz, reference, mapping)
        labels = _nearest(_vector(trace), centers)[0]
        for source in (nm, ang):
            old = _load(source / f"R{replica}.npz")
            np.testing.assert_array_equal(old["ps"][physical - 1], times)
            for key in ("targets", "margins", "directions"):
                np.testing.assert_allclose(
                    trace[key], old[key][physical - 1], atol=1e-8, rtol=0
                )
            np.testing.assert_array_equal(
                trace["nearest"], old["nearest"][physical - 1]
            )
        for source in (kinetics, ang_kinetics):
            previous = _load(source / "labels.npz")["directional"][replica - 1]
            np.testing.assert_array_equal(labels, previous[physical - 1])
        indices = {t: i for i, t in enumerate(times)}
        arrays = dict(reference=reference, centers=centers)
        for start, sample in grid.items():
            name = f"{division}-{start // 1000:02d}ns"
            eligible = [
                indices[t]
                for t in sample
                if labels[indices[t]] >= 0
                and trace["margins"][indices[t], 0] <= -0.005
                and mapping["keys"][trace["nearest"][indices[t], 0]][1] == "ASP"
            ]
            if not eligible:
                rows[name] = dict(status="empty", grid_count=len(sample))
                continue
            k = eligible[0]
            rows[name] = dict(
                status="available",
                grid_count=len(sample),
                eligible_count=len(eligible),
                time_ps=int(times[k]),
                index=int(physical[k]),
                label=int(labels[k]),
                nearest=int(trace["nearest"][k, 0]),
                clearance_nm=float(trace["margins"][k, 0]),
            )
            arrays[name] = xyz[k]
        pdb = out / f"{entry}.pdb"
        mapping_path = out / f"{entry}-mapping.json"
        table = {k: np.asarray(v).tolist() for k, v in mapping.items()}
        if pdb.exists():
            if (
                _sha(pdb) != _sha(folder / pdb.name)
                or json.loads(mapping_path.read_text()) != table
            ):
                raise ValueError("Replica parent mappings do not agree")
        else:
            shutil.copyfile(folder / pdb.name, pdb)
            _write(out, mapping_path.name, table)
        np.savez_compressed(out / f"{division}.npz", **arrays)
    return rows


def _freeze(transfer, original, evidence, out):
    _check_inputs(transfer)
    earlier = [json.loads((evidence / name).read_text()) for name in _SELECTIONS]
    out.mkdir()
    divisions = {}
    for entry in _ENTRIES:
        for replica in (2, 3):
            division = f"{entry}-R{replica}"
            excluded = _excluded(earlier, division)
            rows = _select(transfer, original, entry, replica, excluded, out)
            divisions[division] = dict(excluded_ps=excluded, cases=rows)
            print(
                division,
                sum(row["status"] == "available" for row in rows.values()),
                flush=True,
            )
    receipt = dict(
        horizon_ps=_HORIZON_PS,
        input_hashes={p.name: _sha(p) for p in sorted(out.iterdir())},
        prior_selections={name: _sha(evidence / name) for name in _SELECTIONS},
        divisions=divisions,
    )
    _write(out, "parents.json", receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "original", "evidence", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    _freeze(args.transfer, args.original, args.evidence, args.output)
