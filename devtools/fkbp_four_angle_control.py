"""Replay the staged development panel with four direct covalent torsions."""

import argparse
from pathlib import Path

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _sha
from devtools.fkbp_elastic_nomination import _slots
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_receptor_nomination import _isolated, _read, _template
from devtools.fkbp_rotamer_comparison import _Measure, _rotate, _system
from devtools.fkbp_torsional_study import _FIXED_OH, _plan, _topology
from devtools.fkbp_transfer import _load
from devtools.receive_fkbp_elastic_nomination import _expected
from devtools.receive_fkbp_receptor_nomination import _open_run, _score, _verify_score
from devtools.receive_fkbp_torsional_study import _boundary_audit, _counts, _recipe
from devtools.verify_fkbp_rotamer_comparison import (
    _angle_check,
    _check,
    _contacts,
    _dihedrals,
)


def _proposals(old, receipt, forecast, locked, out):
    parents = old / "frozen"
    schema = _isolated(parents, receipt)
    frozen = _read(locked)["torsions"]
    if frozen["parents_sha256"] != _sha(receipt):
        raise ValueError("Changed supplemental parent receipt")
    _, offsets = _plan(np.eye(4))
    _recipe(np.eye(4), offsets, "fixed_oh")
    requests = np.zeros((24, 5))
    requests[:, _FIXED_OH] = offsets
    out.mkdir()
    coordinates = {}
    results = {}
    for division, group in schema["divisions"].items():
        entry, _ = division.split("-R")
        template, mapping = _template(parents, entry)
        data = _load(parents / f"{division}.npz")
        ref, centers = data["reference"], data["centers"]
        for name, start in group["cases"].items():
            if start["status"] != "available":
                continue
            print("direct four", name, flush=True)
            meta = forecast / name / "populations.json"
            if _sha(meta) != frozen["cases"][name]["artifacts"][meta.name]:
                raise ValueError("Changed torsional topology receipt")
            record = _read(meta)
            full = np.asarray(record["quartets"])
            active = full[list(_FIXED_OH)]
            exterior = np.asarray(record["exterior"])
            parent = data[name]
            source = _system(template, parent)
            bonds, angles = _topology(source, exterior, len(parent))
            start_angles = _dihedrals(parent, full)
            measure = _Measure(parent, ref, mapping, centers)
            contacts = _contacts(parent, mapping["heavy"])
            population = []
            xyz = []
            for i, increment in enumerate(requests):
                position = _coordinates(
                    _rotate(
                        source,
                        active,
                        (start_angles + increment)[list(_FIXED_OH)],
                        exterior,
                    )
                )[0]
                _angle_check(position, full, start_angles + increment)
                deviation = _boundary_audit(
                    position, parent, mapping, exterior, bonds, angles
                )
                geometry = measure(position)
                _check(
                    position, ref, centers, mapping, None, geometry, parent, contacts
                )
                population.append(
                    dict(
                        name=f"direct-four-{i:02d}",
                        covalent=bool(np.all(deviation <= 1e-8)),
                        deviation=deviation.tolist(),
                        geometry=geometry,
                    )
                )
                xyz.append(position)
            eligible = [row for row in population if row["covalent"]]
            slots = _slots(eligible)
            assert slots == _expected(eligible, None)
            coordinates[name] = np.stack(xyz)
            results[name] = dict(
                population=population,
                slots=slots,
                diagnostics=_counts(population),
                division=division,
                start_time_ps=start["time_ps"],
            )
    np.savez_compressed(out / "coordinates.npz", **coordinates)
    _write(
        out,
        "predictions.json",
        dict(
            cases=results,
            primary_receipt_sha256=_sha(locked),
            coordinates_sha256=_sha(out / "coordinates.npz"),
        ),
    )


def _receive(old, out):
    predictions = _read(out / "predictions.json")["cases"]
    previous = _read(old / "receive" / "scores.json")["windows"]
    result = {}
    for name, record in predictions.items():
        window = _load(old / "receive" / record["division"] / f"{name}.npz")
        tips, labels, times, margins = (
            window[key] for key in ("tips_nm", "labels", "times_ps", "clearance_nm")
        )
        expected = record["start_time_ps"] + np.arange(10, 510, 10)
        np.testing.assert_array_equal(times, expected)
        mask = _open_run(margins)
        np.testing.assert_array_equal(mask, window["open_run"])
        assert int(mask.sum()) == previous[name]["open_frames"]
        slots = record["slots"]
        row = _score(slots, tips[mask], labels[mask], times[mask])
        _verify_score(row, slots, tips, labels, margins, times)
        result[name] = dict(
            open_frames=int(mask.sum()),
            n_slots=len(slots),
            **row,
            population=record["diagnostics"],
        )
    _write(
        out,
        "supplement.json",
        dict(
            predictions_sha256=_sha(out / "predictions.json"),
            cases=result,
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("old", "parent_receipt", "forecast", "primary_receipt", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    _proposals(
        args.old, args.parent_receipt, args.forecast, args.primary_receipt, args.output
    )
    _receive(args.old, args.output)
