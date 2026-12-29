"""Observe the one Gal3 interval declared in #203 using the structural case chemistry."""

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from molsysmt.native import Structures
from openmm import app, unit

import pharmacophoremt as phmt
from devtools.galectin_water_paths import (
    _INPUTS,
    _LIGAND,
    _endpoint_check,
    _keys,
    _map_graph,
    _nm,
    _observations,
    _require,
    _signature,
    _trace,
)
from devtools.sample_galectin_interval import _REPLICA, _STEPS
from pharmacophoremt import pyunitwizard as puw

_INDICES = list(range(len(_STEPS)))
_SPLIT = 21


def _digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def _partition(carrier):
    sizes = [2230, 45] + [3] * 7164
    _require(msm.get(carrier, n_molecules=True) == len(sizes), "AMBER molecule count")
    np.testing.assert_array_equal(
        msm.get(carrier, element="atom", molecule_index=True),
        np.repeat(np.arange(len(sizes)), sizes),
    )
    for query, expected in [
        ('molecule_type=="protein"', range(2230)),
        ('group_name=="UNK"', _LIGAND),
    ]:
        np.testing.assert_array_equal(
            msm.select(carrier, selection=query), list(expected)
        )


def _load(root, sample):
    inputs = {k: v for k, v in _INPUTS.items() if not k.endswith(".dcd")}
    for name, expected in inputs.items():
        _require(_digest(root / name) == expected, f"Different {name}")
    clock = json.loads((sample / "clock.json").read_text())
    _require(
        clock["replica"] == _REPLICA and len(clock["frames"]) == len(_STEPS),
        "Wrong interval",
    )
    _require(
        clock["input_sha256"]
        == {k: v for k, v in inputs.items() if not k.endswith(".sdf")},
        "Wrong source",
    )
    with np.load(sample / "trace.npz") as frames:
        xyz, box, times = frames["nm"], frames["box_nm"], frames["time_ps"]
        np.testing.assert_array_equal(frames["step"], list(_STEPS))
    _require(
        xyz.shape == (41, 23767, 3) and np.isfinite(xyz).all(), "Incomplete coordinates"
    )
    _require(box.shape == (41, 3, 3), "Incomplete box")
    np.testing.assert_allclose(
        box, np.tile(np.eye(3) * 6.33138334, (41, 1, 1)), atol=1e-10, rtol=0
    )
    np.testing.assert_allclose(times, np.array(_STEPS) / 1000, atol=1e-10, rtol=0)
    start = 0
    for step, t, r in zip(_STEPS, times, clock["frames"], strict=True):
        _require(
            r["start_step"] == start
            and r["final_step"] == step
            and r["steps_completed"] == step - start
            and abs(r["start_time_ps"] - start / 1000) < 1e-10
            and r["final_time_ps"] == t,
            "Clock gap",
        )
        _require(
            r["velocity_seed"] == (20302 if start == 0 else None), "Velocity reset"
        )
        _require(
            np.isfinite(
                [r["potential_energy_kj_per_mol"], r["kinetic_energy_kj_per_mol"]]
            ).all(),
            "Nonfinite state",
        )
        start = step
    top = str(root / "solvated_system.prmtop")
    _partition(top)
    source = msm.convert(top, to_form="molsysmt.MolSys")
    source.structures = Structures(
        coordinates=puw.quantity(xyz, "nm"),
        box=puw.quantity(box, "nm"),
        structure_id=[str(i) for i in _STEPS],
        time=puw.quantity(times, "ps"),
    )
    _partition(source)
    return source, xyz, box


def _fits(root, source, xyz):
    reference = (
        app.PDBFile(str(root / "solvated_system.pdb"))
        .getPositions(asNumpy=True)
        .value_in_unit(unit.nanometer)
    )
    keys = _keys(source)
    ca = [i for i, (name, _, _) in enumerate(keys[:2230]) if name == "CA"]
    local = [
        i for i in ca if keys[i][1] + 113 in (144, 158, 160, 165, 174, 181, 184, 186)
    ]
    _require((len(local), len(ca)) == (8, 138), "Unresolved alignment")
    heavy = [i for i in _LIGAND if keys[i][2] != "H"]
    _require(len(heavy) == 23, "Ligand heavy atoms")
    values = []
    for ids in (local, ca):
        coords = Structures(
            coordinates=puw.quantity(
                np.concatenate((reference[None, :2275], xyz[:, :2275])), "nm"
            )
        )
        fitted = msm.structure.least_rmsd_fit(
            coords,
            selection_fit=ids,
            reference_structure_index=0,
            parallel=False,
            use_gpu=False,
            num_threads=1,
        )
        diff = _nm(msm.get(fitted, coordinates=True))[1:] - reference[:2275]
        for atoms in (ids, heavy):
            values.append(
                np.sqrt(np.mean(np.sum(diff[:, atoms] ** 2, axis=-1), axis=1))
            )
    _require(
        np.isfinite(values).all() and max(values[1]) <= 0.30 and max(values[3]) <= 0.30,
        "Reassess bound-pose coverage",
    )
    return np.round(np.array(values).T, 7).tolist()


def _patterns(row):
    groups = {}
    for path in row["paths"]:
        if len(path) == 2:
            groups.setdefault(_signature(path), set()).add(max(path[0][::2]))
    return groups


def _changes(rows):
    _require(
        [r["step"] for r in rows] == list(_STEPS)
        and [r["structure_index"] for r in rows] == _INDICES
        and all(r["time_ps"] == r["step"] / 1000 for r in rows),
        "Incomplete series",
    )
    events = []
    for i in range(_SPLIT, len(rows) - 1):
        before, after = map(_patterns, rows[i : i + 2])
        for key, old in sorted(before.items()):
            new = after.get(key, set())
            if not new or old.isdisjoint(new):
                paths = [
                    p for p in rows[i]["paths"] if len(p) == 2 and _signature(p) == key
                ]
                path = min(paths, key=lambda p: (max(p[0][::2]), p))
                events.append(
                    dict(
                        index=i,
                        kind="replacement" if new else "loss",
                        path=path,
                        old=sorted(old),
                        new=sorted(new),
                    )
                )
    return events


def _translate(system, axis, rows, event, box):
    # Move the entire water in the unwrapped copy, leaving the reference path unchanged.
    oxygen = event["old"][0]
    water = np.flatnonzero(np.isin(axis, [oxygen, oxygen + 1, oxygen + 2]))
    _require(len(water) == 3, "Incomplete mapped water")
    shifted = _nm(msm.get(system, coordinates=True)).copy()
    shifted[:, water] += box[:, :1]
    system.structures = Structures(
        coordinates=puw.quantity(shifted, "nm"), box=puw.quantity(box, "nm")
    )
    observed = _trace(system, axis, 1, True, _INDICES)
    for row, found in zip(rows, observed, strict=True):
        expected = sorted(p for p in row["paths"] + row["ligand_only"] if len(p) == 2)
        _require(found == expected, "Image-dependent observation")
    i = event["index"]
    _require(
        event["path"] not in _trace(system, axis, 1, False, _INDICES)[i],
        "Missing negative control",
    )
    return oxygen


def _run(root, sample):
    source, xyz, box = _load(root, sample)
    residuals = _fits(root, source, xyz)
    _, system, axis, keys, dh = _map_graph(root, source, xyz, box, periodic=True)
    rows = _observations(system, axis, _INDICES)
    _endpoint_check(system, axis, rows)
    for row, step, fit in zip(rows, _STEPS, residuals, strict=True):
        row.update(step=step, time_ps=step / 1000, rmsd_nm=fit)
    events = _changes(rows)
    first = next(
        (e for e in events if e["kind"] == "loss"), events[0] if events else None
    )
    translated = _translate(system, axis, rows, first, box) if first else None
    names = msm.get(source, element="group", group_name=True)
    endpoints = {_signature(p)[1] for row in rows for p in row["paths"]}
    labels = {
        str(i): f"{names[keys[i][1]]}{keys[i][1] + 113} {keys[i][0]}" for i in endpoints
    }
    result = dict(
        case="galectin_contact_series_20261228",
        source="https://doi.org/10.5281/zenodo.20086271",
        replica=_REPLICA,
        first_reserved=_SPLIT,
        translated_oxygen=translated,
        protein_atoms=labels,
        ligand_atoms={str(i): keys[i][0] for i in _LIGAND},
        selected_waters=(len(axis) - 2275) // 3,
        max_xh_nm=round(dh, 8),
        rmsd_columns=["local_CA", "ligand_local", "all_CA", "ligand_all"],
        frames=rows,
        changes=events,
        first=first,
    )
    return result, axis


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "sample", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--unit", choices=("nm", "angstrom"), default="nm")
    args = parser.parse_args()
    units = [args.unit, "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    with (
        puw.context(standard_units=units),
        ackredit.session("Galectin interval"),
        ackredit.capture("Timed contacts") as capture,
        phmt.attribution(),
    ):
        result, axis = _run(args.inputs, args.sample)
    record = {
        "input_sha256": {k: v for k, v in _INPUTS.items() if not k.endswith(".dcd")},
        "sample_sha256": {
            k: _digest(args.sample / k)
            for k in ("clock.json", "trace.npz", "sample.dcd")
        },
        "unit": args.unit,
        "versions": {
            p: version(p)
            for p in (
                "pharmacophoremt",
                "molsysmt",
                "rdkit",
                "openmm",
                "numpy",
                "pyunitwizard",
                "ackredit",
            )
        },
        "driver_sha256": _digest(Path(__file__)),
        "atom_indices_in_source": axis.tolist(),
        "attribution": json.loads(capture.attribution.to_json()),
    }
    args.output.mkdir(parents=True, exist_ok=False)
    for file, data in [("run", record), ("observations", result)]:
        (args.output / f"{file}.json").write_text(
            json.dumps(data, sort_keys=True, allow_nan=False) + "\n"
        )
    print("Waters", result["selected_waters"], "first change", result["first"])
    print(
        "Largest residuals (nm)",
        np.max([r["rmsd_nm"] for r in result["frames"]], axis=0),
    )


if __name__ == "__main__":
    main()
