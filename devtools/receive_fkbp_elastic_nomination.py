"""Reopen the locked elastic proposals and the same #225 receiver windows."""

import argparse
from pathlib import Path

import numpy as np

from devtools.fkbp12_ensemble import _sha
from devtools.fkbp_coupled_motion import _regions, _residue, _verify_manifest
from devtools.fkbp_elastic_nomination import _receipt
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_receptor_nomination import (
    _isolated,
    _prediction_receipt,
    _read,
    _template,
)
from devtools.fkbp_rotamer_comparison import _DISTANCES, _system
from devtools.fkbp_transfer import _load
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


def _expected(rows, goal):
    clear = [
        r
        for r in rows
        if r.get("geometry", {}).get("structural")
        and r["geometry"]["clearance_nm"] >= 0.005
    ]
    if goal is None:
        clear.sort(key=lambda r: -r["geometry"]["clearance_nm"])
    else:
        clear.sort(
            key=lambda r: float(
                np.linalg.norm(np.asarray(r["geometry"]["tip_nm"]) - goal)
            )
        )
    picks = []
    for r in clear:
        tip = np.asarray(r["geometry"]["tip_nm"])
        if all(np.linalg.norm(tip - p["tip_nm"]) >= 0.025 for p in picks):
            picks.append(dict(candidate=r["name"], **r["geometry"]))
        if len(picks) == 3:
            break
    return picks


def _verify_motion(xyz, parent_fit, ref, mapping, blocker, row, baseline):
    aligned = _fit(xyz, ref, mapping["anchors"])
    a, h = mapping["pairs"][0]
    before, after = (x[h] - x[a] for x in (parent_fit, aligned))
    angle = np.rad2deg(
        np.arctan2(np.linalg.norm(np.cross(before, after)), before @ after)
    )
    delta = aligned - parent_fit
    observed = row["motion"]
    np.testing.assert_allclose(
        [np.linalg.norm(delta[a]), angle, np.linalg.norm(delta[blocker].mean(axis=0))],
        [
            observed["oxygen_shift_nm"],
            observed["axis_change_deg"],
            observed["asp_centroid_shift_nm"],
        ],
        atol=2e-6,
        rtol=0,
    )
    geometry = row["geometry"]
    if geometry["status"] == "measured":
        np.testing.assert_allclose(
            observed["tip_shift_nm"],
            np.linalg.norm(np.asarray(geometry["tip_nm"]) - baseline["tip_nm"]),
            atol=1e-10,
            rtol=0,
        )
        np.testing.assert_allclose(
            observed["clearance_gain_nm"],
            geometry["clearance_nm"] - baseline["clearance_nm"],
            atol=1e-10,
            rtol=0,
        )


def _batch(rows, path, coords, parent, ca, modes):
    import elastnetmt as enm

    if all(row["status"] == "undefined_direction" for row in rows):
        assert not path.exists()
        return
    sample = enm.SampledConformations.load(path)
    np.testing.assert_array_equal(sample.proposal_coordinates_nm[0], parent)
    np.testing.assert_array_equal(sample.atom_indices, np.arange(len(parent)))
    assert len(sample.proposal_history) == len(rows) == 8
    ledger = {row["draw_index"]: row for row in sample.proposal_history}
    for i, row in enumerate(rows):
        key = row["name"]
        item = ledger[i]
        assert item == row["provider"] and item["status"] == row["status"]
        if row["status"] != "retained":
            assert key not in coords
            continue
        xyz = sample.proposal_coordinates_nm[item["structure_index"]]
        np.testing.assert_array_equal(xyz, coords[key])
        shift = xyz[ca] - parent[ca]
        rms = np.linalg.norm(shift) / np.sqrt(len(ca))
        np.testing.assert_allclose(
            [rms, item["node_rms_nm"]], row["amplitude_nm"], atol=1e-8, rtol=0
        )
        if modes is not None:
            expected = np.einsum("i,ijk->jk", row["coefficients"], modes)
            expected *= (
                row["amplitude_nm"] * np.sqrt(len(ca)) / np.linalg.norm(expected)
            )
            np.testing.assert_allclose(shift, expected, atol=1e-8, rtol=0)


def _axes(shared, direct, gradient, coords, ca):
    rows = [r for r in shared[:6] if r.get("geometry", {}).get("status") == "measured"]
    basis_axes = np.vstack((np.eye(3), np.ones(3) / np.sqrt(3)))
    for index, axis in enumerate(basis_axes):
        np.testing.assert_allclose(shared[2 * index]["coefficients"], axis, atol=1e-12)
        np.testing.assert_allclose(
            shared[2 * index + 1]["coefficients"], -axis, atol=1e-12
        )
    control = np.random.default_rng(226).normal(size=(4, 3))
    control /= np.linalg.norm(control, axis=1, keepdims=True)
    for batch in (direct["unguided"][:8], direct["unguided"][8:]):
        np.testing.assert_allclose(
            [r["coefficients"] for r in batch[::2]], control, atol=1e-12
        )
        np.testing.assert_allclose(
            [r["coefficients"] for r in batch[1::2]], -control, atol=1e-12
        )
    if len(rows) != 6:
        assert gradient is None and all(
            r["status"] == "undefined_direction" for r in direct["clearance"]
        )
        return None

    gap = np.array([r["geometry"]["clearance_nm"] for r in rows])
    response = (gap[::2] - gap[1::2]) / 0.04
    np.testing.assert_allclose(response, gradient, atol=1e-12)
    if np.linalg.norm(response) <= 1e-8:
        assert all(r["status"] == "undefined_direction" for r in direct["clearance"])
    else:
        plus = response / np.linalg.norm(response)
        direction = np.cross(plus, np.eye(3)[np.argmin(np.abs(plus))])
        direction /= np.linalg.norm(direction)
        side = np.cross(plus, direction)
        axes = np.array(
            [plus, plus + 0.5 * direction, plus - 0.5 * direction, plus + 0.5 * side]
        )
        axes /= np.linalg.norm(axes, axis=1, keepdims=True)
        for batch in (direct["clearance"][:8], direct["clearance"][8:]):
            np.testing.assert_allclose(
                [r["coefficients"] for r in batch[::2]], axes, atol=1e-12
            )
            np.testing.assert_allclose(
                [r["coefficients"] for r in batch[1::2]], -axes, atol=1e-12
            )
    return np.stack(
        [
            (coords[rows[i]["name"]][ca] - coords[rows[i + 1]["name"]][ca]) / 0.04
            for i in (0, 2, 4)
        ]
    )


def _diagnostics(rows):
    usable = [row for row in rows if "geometry" in row]
    physical = [r for r in usable if r["geometry"].get("structural")]
    clear = [r for r in physical if r["geometry"]["clearance_nm"] >= 0.005]
    return dict(
        slots=len(rows),
        measured=len(usable),
        admissible=len(physical),
        clear=len(clear),
        best_clearance_nm=max(
            (r["geometry"]["clearance_nm"] for r in physical), default=None
        ),
    )


def _check_case(folder, spec, template, parent, ref, mapping, centers, start):
    for name, checksum in spec["artifacts"].items():
        if _sha(folder / name) != checksum:
            raise ValueError(f"Changed elastic artifact {folder.name}/{name}")
    receipt = _read(folder / "populations.json")
    shared, direct, local, gradient, baseline = (
        receipt[k] for k in ("shared", "direct", "local", "gradient", "baseline")
    )
    coords = _load(folder / "coordinates.npz")
    all_rows = shared + [
        row for table in (direct, local) for group in table.values() for row in group
    ]
    assert {row["name"] for row in all_rows if "geometry" in row} == set(coords)
    initial_contacts = _contacts(parent, mapping["heavy"])
    _check(parent, ref, centers, mapping, None, baseline, parent, initial_contacts)
    asp = _residue(mapping, start["nearest"], "ASP")
    blocker = [asp[a] for a in ("CG", "OD1", "OD2")]
    fitted = _fit(parent, ref, mapping["anchors"])
    for row in all_rows:
        if "geometry" in row:
            xyz = coords[row["name"]]
            _check(
                xyz,
                ref,
                centers,
                mapping,
                None,
                row["geometry"],
                parent,
                initial_contacts,
            )
            _verify_motion(xyz, fitted, ref, mapping, blocker, row, baseline)

    modes = _axes(shared, direct, gradient, coords, mapping["ca"])
    _batch(shared, folder / "probe.zip", coords, parent, mapping["ca"], modes)
    stats = {}
    for arm, rows in direct.items():
        assert len(rows) == 16
        for amp, part in ((4, rows[:8]), (8, rows[8:])):
            _batch(
                part,
                folder / f"{arm}-{amp:02d}.zip",
                coords,
                parent,
                mapping["ca"],
                modes,
            )
        population = shared + rows
        possible = [
            r
            for r in population
            if r.get("geometry", {}).get("structural")
            and r["motion"]["clearance_gain_nm"] >= 0.005
            and r["motion"]["tip_shift_nm"] >= 0.025
        ]
        possible.sort(key=lambda r: -r["geometry"]["clearance_nm"])
        picked = None if not possible else possible[0]
        assert spec["nominees"][arm] == (None if picked is None else picked["name"])
        assert spec["ranked"][arm] == _expected(population, None)
        key = f"{arm}_local"
        goal = None
        if picked is None:
            assert not local[arm]
        else:
            assert len(local[arm]) == 24
            goal = picked["geometry"]["tip_nm"]
            origin = coords[picked["name"]]
            regions, fixed, _, _ = _regions(
                _system(template, origin), mapping, {"nearest": [start["nearest"]]}
            )
            quartets = [q for group in regions for q in group]
            preserve = np.intersect1d(*fixed)
            angles = _dihedrals(origin, quartets)
            for row in local[arm]:
                xyz = coords[row["name"]]
                assert row["origin"] == picked["name"]
                assert np.all(abs(np.asarray(row["offsets_rad"])) <= np.pi / 3 + 1e-12)
                np.testing.assert_allclose(
                    xyz[preserve], origin[preserve], atol=1e-10, rtol=0
                )
                _angle_check(xyz, quartets, angles + row["offsets_rad"])
        assert spec["ranked"][key] == _expected(local[arm], goal)
        stats[arm] = dict(
            **_diagnostics(population),
            nomination=None if picked is None else picked["motion"],
        )
        stats[key] = _diagnostics(local[arm])
    return stats, len(coords) + 1


def _receive(
    transfer, prior, parents, parent_receipt, forecast, receipt, baseline_receipt, out
):
    spec = _isolated(parents, parent_receipt)
    source = forecast / "forecast.json"
    if _read(receipt) != _receipt(source):
        raise ValueError("Elastic forecasts differ from the locked receipt")
    plan = _read(source)
    if plan["parent_sha256"] != _sha(parent_receipt):
        raise ValueError("Elastic forecast used a different parent receipt")
    _verify_manifest(prior, digest=_PRIOR)
    old_forecast = prior / "predict" / "predictions.json"
    if _prediction_receipt(old_forecast) != _read(baseline_receipt):
        raise ValueError("Changed baseline predictions")
    baselines = _read(old_forecast)["cases"]
    previous = _read(prior / "receive" / "scores.json")
    assert previous["horizon_ps"] == spec["horizon_ps"] == 500
    records = plan["cases"]
    assert set(records) == set(baselines) == set(previous["windows"])
    windows = {}
    check_pred = check_future = 0
    out.mkdir()
    for division, body in spec["divisions"].items():
        entry, replicate = division.split("-R")
        template, mapping = _template(parents, entry)
        data = _load(parents / f"{division}.npz")
        ref, centers = data["reference"], data["centers"]
        for name, start in body["cases"].items():
            if start["status"] != "available":
                continue
            print("verify and receive", name, flush=True)
            result = records[name]
            stats, checked = _check_case(
                forecast / name,
                result,
                template,
                data[name],
                ref,
                mapping,
                centers,
                start,
            )
            check_pred += checked
            window = _load(prior / "receive" / division / f"{name}.npz")
            times = np.arange(start["time_ps"] + 10, start["time_ps"] + 510, 10)
            np.testing.assert_array_equal(times, window["times_ps"])
            check_future += len(times)
            tips, margins, labels = _verify_window(
                transfer,
                entry,
                int(replicate),
                times // 10,
                window["positions"],
                ref,
                mapping,
                centers,
            )
            accepted = _open_run(margins)
            np.testing.assert_array_equal(accepted, window["open_run"])
            before = previous["windows"][name]
            assert before["open_frames"] == accepted.sum()
            arms = {**baselines[name]["slots"], **result["ranked"]}
            scores = {}
            for arm, slots in arms.items():
                row = _score(slots, tips[accepted], labels[accepted], times[accepted])
                _verify_score(row, slots, tips, labels, margins, times)
                if arm in before["arms"]:
                    assert row == before["arms"][arm]
                scores[arm] = dict(n_slots=len(slots), **row)
            windows[name] = dict(
                parent_time_ps=start["time_ps"],
                open_frames=int(accepted.sum()),
                first_open_ps=before["first_open_ps"],
                arms=scores,
                populations=stats,
                motions={
                    arm: [r["candidate"] for r in result["ranked"][arm]]
                    for arm in result["ranked"]
                },
            )
    _write(
        out,
        "scores.json",
        dict(
            radii_nm=_DISTANCES,
            windows=windows,
            prediction_coordinates=check_pred,
            future_coordinates=check_future,
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (
        "transfer",
        "previous",
        "parents",
        "parent_receipt",
        "forecast",
        "receipt",
        "baseline_receipt",
        "output",
    ):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    _receive(
        args.transfer,
        args.previous,
        args.parents,
        args.parent_receipt,
        args.forecast,
        args.receipt,
        args.baseline_receipt,
        args.output,
    )
