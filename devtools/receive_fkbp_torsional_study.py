"""Bind equal-budget rotamer choices and receive verified FKBP torsional windows."""

import argparse
from pathlib import Path

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _sha
from devtools.fkbp_coupled_motion import _verify_manifest
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_receptor_nomination import (
    _isolated,
    _prediction_receipt,
    _read,
    _template,
)
from devtools.fkbp_rotamer_comparison import _DISTANCES, _system
from devtools.fkbp_torsional_study import _ARMS, _receipt, _topology
from devtools.fkbp_transfer import _load
from devtools.receive_fkbp_elastic_nomination import _expected
from devtools.receive_fkbp_receptor_nomination import (
    _open_run,
    _score,
    _verify_score,
    _verify_window,
)
from devtools.verify_fkbp_rotamer_comparison import (
    _angle_check,
    _check,
    _contacts,
    _dihedrals,
    _fit,
)

_PRIOR = "01feb6fc547fad8c0270a9d2efd2dc53d7fd1ce1cab2c4d07e758c9ba817bc2b"
_ELASTIC = "a46e77bc491db57b571bab9ca6fb94378e26dffa13515fd8d151b51cfd2b8234"
_ELASTIC_SCORES = "c19a1191bf6e2a2d287092f03ed5c472adfef70932c5d099ce3a0103c3102274"


def _steric(population):
    selected = []
    for row in population:
        geometry = row["geometry"]
        if not geometry.get("structural") or geometry["clearance_nm"] < 0.005:
            continue
        tip = np.asarray(geometry["tip_nm"])
        if all(np.linalg.norm(tip - prior["tip_nm"]) >= 0.025 for prior in selected):
            selected.append(dict(candidate=row["name"], **geometry))
        if len(selected) == 3:
            break
    return selected


def _compact(rows):
    return [{k: row[k] for k in ("candidate", "tip_nm", "label")} for row in rows]


def _library(path, declared):
    source = path / "populations.json"
    coordinates = path / "coordinates.npz"
    if (_sha(source), _sha(coordinates)) != (
        declared["populations_sha256"],
        declared["coordinates_sha256"],
    ):
        raise ValueError(f"Changed earlier library artifacts for {path.name}")
    return [
        dict(name=k, geometry=v)
        for k, v in _read(source)["geometries"]["library"].items()
    ]


def _lock(forecast, previous, baseline_receipt):
    archive = previous / "predictions.json"
    baseline = _read(baseline_receipt)
    if _prediction_receipt(archive) != baseline:
        raise ValueError("Changed frozen rotamer baseline")
    receipt = _receipt(forecast / "forecast.json")
    if _read(forecast / "receipt.json") != receipt:
        raise ValueError("Generated torsional receipt differs from predictions")
    assert set(receipt["cases"]) == set(baseline["cases"])
    assert receipt["parents_sha256"] == baseline["parent_receipt_sha256"]
    cases = {}
    for name, spec in baseline["cases"].items():
        population = _library(previous / name, spec)
        cases[name] = dict(
            library_slots=len(population),
            library_clearance=_compact(_expected(population, None)),
            library_steric=_compact(_steric(population)),
        )
    return dict(
        torsions=receipt, library_receipt_sha256=_sha(baseline_receipt), cases=cases
    )


def _boundary_audit(xyz, parent, mapping, exterior, bonds, triplets):
    axes = mapping["anchors"]
    fitted = _fit(xyz, parent, axes)
    drift = max(np.linalg.norm(fitted[exterior] - parent[exterior], axis=1))
    a, b = bonds.T
    old = np.linalg.norm(parent[a] - parent[b], axis=1)
    new = np.linalg.norm(xyz[a] - xyz[b], axis=1)
    bond = max(abs(new - old))
    a, b, c = triplets.T

    def valence(coordinates):
        u = coordinates[a] - coordinates[b]
        v = coordinates[c] - coordinates[b]
        return np.arctan2(
            np.linalg.norm(np.cross(u, v), axis=1), np.einsum("ij,ij->i", u, v)
        )

    bend = max(abs(valence(xyz) - valence(parent)))
    return np.asarray([drift, bond, bend])


def _recipe(reference, offsets, arm):
    keep = min(reference.shape)
    axes = []
    for j in range(keep):
        column = reference[:, j]
        axes.append(column / column[np.argmax(abs(column))])
    pure = np.asarray(axes)
    if keep == 5:
        mixes = [pure[0] - pure[1] + pure[2] + pure[3] - pure[4]]
    else:
        assert arm == "fixed_oh"
        mixes = [pure.sum(axis=0), pure[0] - pure[1] + pure[2] - pure[3]]
    angular = np.vstack((pure, mixes))
    angular = angular / np.max(abs(angular), axis=1, keepdims=True)
    for cap, block in ((15, offsets[:12]), (45, offsets[12:])):
        np.testing.assert_allclose(
            block[::2], np.deg2rad(cap) * angular, atol=1e-12, rtol=0
        )
        np.testing.assert_allclose(block[1::2], -block[::2], atol=1e-12, rtol=0)


def _spectrum(folder, arm, quartets, indices):
    import elastnetmt as enm

    root = enm.TorsionalModes.load(folder / f"{arm}-modes.npz")
    samples = enm.TorsionalSamples.load(folder / f"{arm}-samples.npz")
    for source in (root, samples):
        np.testing.assert_array_equal(source.atom_indices, indices)
        np.testing.assert_array_equal(source.dihedral_quartets, quartets)
    assert len(root.eigenvalues) == len(quartets)
    np.testing.assert_allclose(
        root.jacobian_nm_per_rad @ root.angular_modes_rad_per_nm,
        root.cartesian_modes,
        atol=1e-9,
        rtol=0,
    )
    return root, samples


def _counts(rows):
    geometry = [r["geometry"] for r in rows if r.get("covalent", True)]
    clear = [r for r in geometry if r.get("structural") and r["clearance_nm"] >= 0.005]
    return dict(
        realized=len(rows),
        admissible=sum(bool(r.get("structural")) for r in geometry),
        clear=len(clear),
        distinct_clear_tips=len({tuple(np.round(r["tip_nm"], 6)) for r in clear}),
        best_clearance_nm=max(
            (r["clearance_nm"] for r in geometry if r.get("structural")), default=None
        ),
    )


def _check_case(
    path, prediction, template, parent, ref, mapping, centers, start, contacts
):
    for name, digest in prediction["artifacts"].items():
        if _sha(path / name) != digest:
            raise ValueError(f"Changed torsional proposal {path.name}/{name}")
    table = _read(path / "populations.json")
    xyz = _load(path / "coordinates.npz")
    quartets, exterior = (
        np.asarray(table[key], dtype=int) for key in ("quartets", "exterior")
    )
    source = _system(template, parent)
    bonds, angles = _topology(source, exterior, len(parent))
    assert (len(bonds), len(angles)) == (table["n_bonds"], table["n_boundary_angles"])
    start_angles = _dihedrals(parent, quartets)
    _check(parent, ref, centers, mapping, None, table["baseline"], parent, contacts)
    assert table["baseline"]["nearest"] == start["nearest"]
    assert table["baseline"]["label"] == start["label"]
    site = {mapping["keys"][i][0] for i in (mapping["pairs"][0, 0], start["nearest"])}
    nodes = np.unique(
        [
            *mapping["ca"],
            *(i for i, key in enumerate(mapping["keys"]) if key[0] in site),
        ]
    )
    assert tuple(table["arms"]) == _ARMS
    stats = {}
    visited = set()
    for arm, data in table["arms"].items():
        rows = data["rows"]
        if data["status"] == "rank_deficient":
            assert not rows and not prediction["selected"][arm]
            stats[arm] = dict(slots=data["slots"], missing=data["slots"], **_counts([]))
            continue
        assert len(rows) == data["slots"] == 24
        offsets = np.array([row["offsets_rad"] for row in rows])
        root = None
        if arm == "direct":
            _recipe(np.eye(len(quartets)), offsets, arm)
        else:
            use = (
                np.array([0, 1, 3, 4])
                if arm == "fixed_oh"
                else np.arange(len(quartets))
            )
            if arm == "fixed_oh":
                np.testing.assert_array_equal(offsets[:, 2], 0)
            root, samples = _spectrum(path, arm, quartets[use], nodes)
            native_positions = _coordinates(samples.molecular_system)
            _recipe(root.angular_modes_rad_per_nm, offsets[:, use], arm)
            np.testing.assert_allclose(
                samples.mode_amplitudes_nm @ root.angular_modes_rad_per_nm.T,
                offsets[:, use],
                atol=1e-11,
                rtol=0,
            )
        for i, row in enumerate(rows):
            key = row["name"]
            assert key not in visited and key == f"{arm}-{i:02d}"
            visited.add(key)
            candidate = xyz[key]
            if root is not None:
                np.testing.assert_allclose(
                    candidate, native_positions[i], atol=1e-11, rtol=0
                )
            _check(
                candidate,
                ref,
                centers,
                mapping,
                None,
                row["geometry"],
                parent,
                contacts,
            )
            _angle_check(candidate, quartets, start_angles + offsets[i])
            deviation = _boundary_audit(
                candidate, parent, mapping, exterior, bonds, angles
            )
            names = (
                "max_fixed_shift_nm",
                "max_bond_change_nm",
                "max_boundary_angle_change_rad",
            )
            np.testing.assert_allclose(
                deviation, [row[k] for k in names], atol=1e-10, rtol=0
            )
            assert row["covalent"] == bool(np.all(deviation <= 1e-8))
            assert row["peak_deg"] == (15 if i < 12 else 45)
            np.testing.assert_allclose(
                np.max(np.abs(np.rad2deg(offsets[i]))), row["peak_deg"], atol=1e-10
            )
        chosen = _expected([r for r in rows if r["covalent"]], None)
        assert prediction["selected"][arm] == chosen
        stats[arm] = dict(
            slots=len(rows),
            missing=0,
            **_counts(rows),
            by_peak_deg={
                str(cap): _counts([r for r in rows if r["peak_deg"] == cap])
                for cap in (15, 45)
            },
            max_covalent=dict(
                exterior_shift_nm=max(r["max_fixed_shift_nm"] for r in rows),
                bond_change_nm=max(r["max_bond_change_nm"] for r in rows),
                boundary_angle_change_rad=max(
                    r["max_boundary_angle_change_rad"] for r in rows
                ),
            ),
        )
    assert set(xyz) == visited
    return stats, len(visited) + 1


def _receive(
    transfer, old, elastic, parent_receipt, forecast, locked, baseline_receipt, out
):
    freeze = _read(locked)
    if freeze != _lock(forecast, old / "predict", baseline_receipt):
        raise ValueError("Changed frozen choices")
    _verify_manifest(old, digest=_PRIOR)
    if (_sha(elastic / "SHA256SUMS"), _sha(elastic / "receive" / "scores.json")) != (
        _ELASTIC,
        _ELASTIC_SCORES,
    ):
        raise ValueError("Changed Cartesian comparator receipt")
    schema = _isolated(old / "frozen", parent_receipt)
    assert _sha(parent_receipt) == freeze["torsions"]["parents_sha256"]
    controls = _read(baseline_receipt)["cases"]
    prediction = _read(forecast / "forecast.json")["cases"]
    previous = _read(old / "receive" / "scores.json")["windows"]
    assert set(controls) == set(prediction) == set(previous)
    result = {}
    readback = dict(
        torsional_coordinates=0, library_coordinates=0, future_coordinates=0
    )
    out.mkdir()
    for division, group in schema["divisions"].items():
        entry, replica = division.split("-R")
        template, mapping = _template(old / "frozen", entry)
        arrays = _load(old / "frozen" / f"{division}.npz")
        ref, centers = arrays["reference"], arrays["centers"]
        for name, start in group["cases"].items():
            if start["status"] != "available":
                continue
            print("receive", name, flush=True)
            parent = arrays[name]
            contacts = _contacts(parent, mapping["heavy"])
            stats, checked = _check_case(
                forecast / name,
                prediction[name],
                template,
                parent,
                ref,
                mapping,
                centers,
                start,
                contacts,
            )
            library = _library(old / "predict" / name, controls[name])
            data = _load(old / "predict" / name / "coordinates.npz")
            for row in library:
                _check(
                    data[row["name"]],
                    ref,
                    centers,
                    mapping,
                    None,
                    row["geometry"],
                    parent,
                    contacts,
                )
            stats["library"] = _counts(library)
            readback["torsional_coordinates"] += checked
            readback["library_coordinates"] += len(library)
            window = _load(old / "receive" / division / f"{name}.npz")
            times = np.arange(start["time_ps"] + 10, start["time_ps"] + 510, 10)
            np.testing.assert_array_equal(times, window["times_ps"])
            tips, margins, labels = _verify_window(
                transfer,
                entry,
                int(replica),
                times // 10,
                window["positions"],
                ref,
                mapping,
                centers,
            )
            accepted = _open_run(margins)
            np.testing.assert_array_equal(accepted, window["open_run"])
            assert int(accepted.sum()) == previous[name]["open_frames"]
            readback["future_coordinates"] += len(times)
            arms = dict(
                **prediction[name]["selected"],
                library_clearance=freeze["cases"][name]["library_clearance"],
                library_steric=freeze["cases"][name]["library_steric"],
            )
            scores = {}
            for arm, slots in arms.items():
                row = _score(slots, tips[accepted], labels[accepted], times[accepted])
                _verify_score(row, slots, tips, labels, margins, times)
                scores[arm] = dict(n_slots=len(slots), **row)
            result[name] = dict(
                parent_time_ps=start["time_ps"],
                open_frames=int(accepted.sum()),
                arms=scores,
                populations=stats,
            )
    _write(
        out, "scores.json", dict(radii_nm=_DISTANCES, readback=readback, windows=result)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    operations = parser.add_subparsers(dest="step", required=True)
    lock = operations.add_parser("lock")
    for name in ("forecast", "library", "baseline_receipt", "output"):
        lock.add_argument(name, type=Path)
    receive = operations.add_parser("receive")
    for name in (
        "transfer",
        "old",
        "elastic",
        "parent_receipt",
        "forecast",
        "locked",
        "baseline_receipt",
        "output",
    ):
        receive.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.step == "lock":
        _write(
            args.output.parent,
            args.output.name,
            _lock(args.forecast, args.library, args.baseline_receipt),
        )
    else:
        _receive(
            args.transfer,
            args.old,
            args.elastic,
            args.parent_receipt,
            args.forecast,
            args.locked,
            args.baseline_receipt,
            args.output,
        )
