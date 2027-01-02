"""Verify locked FKBP predictions and receive the corresponding MD windows."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from devtools.fkbp12_ensemble import _sha
from devtools.fkbp_coupled_motion import _regions, _residue
from devtools.fkbp_directions import _vectors
from devtools.fkbp_elastic_targets import _paths
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_partition import _nearest, _vector
from devtools.fkbp_receptor_nomination import _isolated, _prediction_receipt, _read
from devtools.fkbp_receptor_nomination_inputs import _HORIZON_PS
from devtools.fkbp_recurrence import _check_inputs
from devtools.fkbp_rotamer_comparison import _DISTANCES, _system
from devtools.fkbp_rotamer_targets import _archive, _source_pairs
from devtools.fkbp_transfer import _load
from devtools.verify_fkbp_rotamer_comparison import (
    _angle_check,
    _check,
    _class,
    _contacts,
    _dihedrals,
    _fit,
    _open,
)


def _open_run(margins):
    open_frame = np.asarray(margins) >= 0.005
    pairs = open_frame[1:] & open_frame[:-1]
    return open_frame & (np.r_[False, pairs] | np.r_[pairs, False])


def _score(slots, tips, labels, times):
    if not slots or not len(times):
        return dict(
            alerts=bool(slots),
            best_error_nm=None,
            first_hit_ps=[None] * len(_DISTANCES),
            first_class_hit_ps=[None] * len(_DISTANCES),
        )
    distances = np.linalg.norm(
        np.asarray([r["tip_nm"] for r in slots])[:, None] - tips, axis=2
    )
    classes = np.asarray([r["label"] for r in slots])[:, None]
    agreement = (classes == labels) & (classes >= 0)

    def first(mask):
        indices = np.flatnonzero(mask.any(axis=0))
        return int(times[indices[0]]) if len(indices) else None

    return dict(
        alerts=True,
        best_error_nm=float(distances.min()),
        first_hit_ps=[first(distances <= radius) for radius in _DISTANCES],
        first_class_hit_ps=[
            first((distances <= radius) & agreement) for radius in _DISTANCES
        ],
    )


def _verify_score(row, slots, tips, labels, margins, times):
    if row["alerts"] != bool(slots):
        raise ValueError("Changed opening alert")
    observations = [
        i
        for i, m in enumerate(margins)
        if m >= 0.005
        and (
            (i and margins[i - 1] >= 0.005)
            or (i + 1 < len(margins) and margins[i + 1] >= 0.005)
        )
    ]
    distances = [
        (
            float(np.linalg.norm(tips[i] - point["tip_nm"])),
            int(times[i]),
            labels[i] >= 0 and labels[i] == point["label"],
        )
        for i in observations
        for point in slots
    ]
    expected = min((r[0] for r in distances), default=None)
    if expected is None:
        assert row["best_error_nm"] is None
    else:
        np.testing.assert_allclose(row["best_error_nm"], expected, atol=1e-12, rtol=0)
    for k, radius in enumerate(_DISTANCES):
        matches = [
            (time, class_ok) for error, time, class_ok in distances if error <= radius
        ]
        assert row["first_hit_ps"][k] == min(
            (time for time, _ in matches), default=None
        )
        assert row["first_class_hit_ps"][k] == min(
            (time for time, same in matches if same), default=None
        )


def _verify_nomination(parent, reference, mapping, blocker, nomination):
    aligned = _fit(parent, reference, mapping["anchors"])
    o, h = mapping["pairs"][0]
    tyr = _residue(mapping, o, "TYR")
    asp = _residue(mapping, blocker, "ASP")
    axis = aligned[o] - aligned[tyr["CZ"]]
    axis /= np.linalg.norm(axis)
    unit = aligned[h] - aligned[o]
    unit /= np.linalg.norm(unit)
    parallel = np.dot(unit, axis) * axis
    across = np.cross(axis, unit)
    heavy = np.asarray(mapping["heavy"])
    fixed = np.setdiff1d(heavy, [asp[k] for k in ("CG", "OD1", "OD2")])
    eligible = []
    for index, probe in enumerate(nomination["probes"]):
        sign = -1 if index % 2 == 0 else 1
        assert probe["angle_deg"] == sign * 10 * (1 + index // 2)
        angle = np.deg2rad(probe["angle_deg"])
        tip = aligned[o] + 0.30 * (
            parallel + np.cos(angle) * (unit - parallel) + np.sin(angle) * across
        )
        full = float(np.linalg.norm(aligned[heavy] - tip, axis=1).min() - 0.12)
        gap = float(np.linalg.norm(aligned[fixed] - tip, axis=1).min() - 0.12)
        np.testing.assert_allclose(tip, probe["tip_nm"], atol=1e-10, rtol=0)
        np.testing.assert_allclose(
            [full, gap],
            [probe["full_gap_nm"], probe["fixed_gap_nm"]],
            atol=1e-10,
            rtol=0,
        )
        if probe["fixed_gap_nm"] >= 0.005:
            eligible.append(index)
    assert len(nomination["probes"]) == 12
    best = max(
        eligible, key=lambda i: nomination["probes"][i]["full_gap_nm"], default=None
    )
    assert nomination["choice"] == best
    assert nomination["goal_nm"] == (
        None if best is None else nomination["probes"][best]["tip_nm"]
    )


def _verify_predictions(parent, ref, mapping, centers, template, start, record, folder):
    for filename, field in (
        ("coordinates.npz", "coordinates_sha256"),
        ("populations.json", "populations_sha256"),
    ):
        if _sha(folder / filename) != record[field]:
            raise ValueError(f"Changed prediction artifact {folder.name}/{filename}")
    coordinates = _load(folder / "coordinates.npz")
    body = _read(folder / "populations.json")
    geometries, provider = (body[k] for k in ("geometries", "provider"))
    _verify_nomination(parent, ref, mapping, start["nearest"], record["nomination"])
    groups, fixed_groups, _, _ = _regions(
        _system(template, parent), mapping, {"nearest": [start["nearest"]]}
    )
    fixed = np.intersect1d(*fixed_groups)
    quartets = [q for group in groups for q in group]
    angles = _dihedrals(parent, quartets)
    contacts = _contacts(parent, mapping["heavy"])
    _check(parent, ref, centers, mapping, None, record["baseline"], parent, contacts)
    library, guided = (geometries[k] for k in ("library", "guided"))
    raw = {**library, **guided}
    assert set(coordinates) == set(raw) == set(provider)
    assert 0 <= len(library) <= record["search"]["attempts"] <= 24
    goal = record["nomination"]["goal_nm"]
    assert len(guided) == record["guided_attempts"] == (24 if goal is not None else 0)
    for name, row in raw.items():
        xyz = coordinates[name]
        _check(xyz, ref, centers, mapping, None, row, parent, contacts)
        np.testing.assert_allclose(xyz[fixed], parent[fixed], atol=1e-10, rtol=0)
        if name in guided:
            offsets = np.asarray(provider[name]["offsets_rad"])
            assert np.all(abs(offsets) <= np.pi / 3 + 1e-12)
            _angle_check(xyz, quartets, angles + offsets)

    for arm, slots in record["slots"].items():
        pool = guided if arm == "guided" else library
        order = [
            i for i, v in pool.items() if v.get("structural") and v["clearance_nm"] > 0
        ]
        if arm == "static" or (arm != "steric" and goal is None):
            order = []
        elif arm != "steric":
            order.sort(
                key=lambda i: float(
                    np.linalg.norm(np.asarray(pool[i]["tip_nm"]) - goal)
                )
            )
        expected = []
        for item in order:
            if all(
                np.linalg.norm(np.asarray(pool[item]["tip_nm"]) - pool[i]["tip_nm"])
                >= 0.025
                for i in expected
            ):
                expected.append(item)
            if len(expected) == 3:
                break
        assert slots == [dict(candidate=i, **pool[i]) for i in expected]
    return len(raw) + 1


def _verify_window(
    transfer, entry, replica, indexes, positions, reference, mapping, centers
):
    trace = _vectors(positions, reference, mapping)
    labels = _nearest(_vector(trace), centers)[0]
    for unit in ("nm", "ang"):
        base, kin = _paths(transfer, unit, entry)
        previous = _load(base / f"R{replica}.npz")
        np.testing.assert_array_equal(previous["ps"][indexes - 1], indexes * 10)
        for key in ("targets", "margins", "directions"):
            delta = 1e-8 if key != "directions" else 1e-7
            np.testing.assert_allclose(
                trace[key], previous[key][indexes - 1], atol=delta, rtol=0
            )
        np.testing.assert_array_equal(
            previous["nearest"][indexes - 1], trace["nearest"]
        )
        expected = _load(kin / "labels.npz")["directional"][replica - 1, indexes - 1]
        np.testing.assert_array_equal(expected, labels)
    for i, xyz in enumerate(positions):
        _, tips, axes, margins, nearest, _ = _open(xyz, mapping, reference)
        np.testing.assert_allclose(tips, trace["targets"][i], atol=1e-9, rtol=0)
        np.testing.assert_allclose(margins, trace["margins"][i], atol=1e-9, rtol=0)
        np.testing.assert_array_equal(nearest, trace["nearest"][i])
        assert _class(tips, axes, margins, centers) == labels[i]
    return trace["targets"][:, 0], trace["margins"][:, 0], labels


def _receive(
    transfer, original, parents, parent_receipt, predictions, prediction_receipt, out
):
    schema = _isolated(parents, parent_receipt)
    declared = _read(prediction_receipt)
    full = predictions / "predictions.json"
    if declared != _prediction_receipt(full) or declared[
        "parent_receipt_sha256"
    ] != _sha(parent_receipt):
        raise ValueError("Predictions differ from the committed receipt")
    if schema["horizon_ps"] != _HORIZON_PS:
        raise ValueError("Changed nomination horizon")
    records = _read(full)["cases"]
    _check_inputs(transfer)
    out.mkdir()
    counts = dict(prediction_coordinates=0, future_coordinates=0)
    results = {}
    for division, group in schema["divisions"].items():
        entry, suffix = division.split("-R")
        replica = int(suffix)
        data = _load(parents / f"{division}.npz")
        reference, centers = data["reference"], data["centers"]
        active = {k: r for k, r in group["cases"].items() if r["status"] == "available"}
        horizon = {
            k: r["index"] + np.arange(1, 1 + _HORIZON_PS // 10)
            for k, r in active.items()
        }
        with TemporaryDirectory() as temp:
            system, mapping, xtc = _archive(
                transfer, original, Path(temp), entry, replica=replica
            )
            for name, row in active.items():
                counts["prediction_coordinates"] += _verify_predictions(
                    data[name],
                    reference,
                    mapping,
                    centers,
                    system,
                    row,
                    records[name],
                    predictions / name,
                )
            if not active:
                continue
            wanted = np.unique(np.concatenate(list(horizon.values())))
            raw = _source_pairs(xtc, wanted, reference)
        raw_path = out / division
        raw_path.mkdir()
        for name, indexes in horizon.items():
            print("receive", name, flush=True)
            positions = np.stack([raw[i] for i in indexes])
            times = indexes * 10
            tips, margins, labels = _verify_window(
                transfer,
                entry,
                replica,
                indexes,
                positions,
                reference,
                mapping,
                centers,
            )
            counts["future_coordinates"] += len(times)
            accepted = _open_run(margins)
            record = records[name]
            scores = {}
            for arm, slots in record["slots"].items():
                scores[arm] = _score(
                    slots, tips[accepted], labels[accepted], times[accepted]
                )
                _verify_score(scores[arm], slots, tips, labels, margins, times)
            position = record["nomination"]["goal_nm"]
            nomination = [] if position is None else [dict(tip_nm=position, label=-1)]
            aim = _score(nomination, tips[accepted], labels[accepted], times[accepted])
            np.savez_compressed(
                raw_path / f"{name}.npz",
                positions=positions,
                times_ps=times,
                tips_nm=tips,
                clearance_nm=margins,
                labels=labels,
                open_run=accepted,
            )
            results[name] = dict(
                parent_time_ps=active[name]["time_ps"],
                open_frames=int(accepted.sum()),
                first_open_ps=int(times[accepted][0]) if accepted.any() else None,
                best_clearance_nm=float(margins.max()),
                nomination=aim,
                arms=scores,
            )
    assert set(records) == set(results)
    _write(
        out,
        "scores.json",
        dict(
            horizon_ps=_HORIZON_PS,
            window_open_clearance_nm=0.005,
            radii_nm=_DISTANCES,
            readback=counts,
            windows=results,
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in (
        "transfer",
        "original",
        "parents",
        "parent_receipt",
        "predictions",
        "prediction_receipt",
        "output",
    ):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    _receive(
        args.transfer,
        args.original,
        args.parents,
        args.parent_receipt,
        args.predictions,
        args.prediction_receipt,
        args.output,
    )
