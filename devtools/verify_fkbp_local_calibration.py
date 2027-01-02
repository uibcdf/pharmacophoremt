"""Read FKBP minimization endpoints and recompute the control gate independently."""

import argparse
import json
from pathlib import Path

import numpy as np

from devtools.fkbp_elastic_targets import _paths
from devtools.fkbp_local_calibration import _CONTROLS, _POLICIES
from devtools.fkbp_transfer import _load
from devtools.verify_fkbp_rotamer_comparison import _check, _contacts


def _read(path):
    return json.loads(path.read_text())


def _count(endpoint, state):
    r = endpoint.get("geometry", {})
    if r.get("status") != "measured":
        return False
    consistent = (
        r["structural"] and r["clearance_nm"] <= 0
        if state == "blocked"
        else r["hits"][1]
    )
    return bool(consistent and endpoint["anchor_max_shift_nm"] <= 0.02)


def _boundary_change(x, y, mobile, mapping):
    edges = np.asarray(mapping["edges"])
    left, right = edges.T
    cross = np.isin(left, mobile) ^ np.isin(right, mobile)
    edge = edges[cross]
    values = np.linalg.norm(y[edge[:, 1]] - y[edge[:, 0]], axis=1) - np.linalg.norm(
        x[edge[:, 1]] - x[edge[:, 0]], axis=1
    )
    return len(edge), None if not len(values) else float(abs(values).max())


def _peptide_crossings(mapping, mobile):
    keys = mapping["keys"]
    chosen = set(mobile)
    return [
        (a, b)
        for a, b in mapping["edges"]
        if (a in chosen) != (b in chosen)
        and keys[a][0] != keys[b][0]
        and {keys[a][2], keys[b][2]} == {"C", "N"}
    ]


def _bond_receipts(before, after, pairs, keys, *, baseline=None):
    base = before if baseline is None else baseline
    evidence = []
    for a, b in pairs:
        evidence.append(
            dict(
                atoms=[keys[a], keys[b]],
                baseline_nm=float(np.linalg.norm(base[b] - base[a])),
                before_nm=float(np.linalg.norm(before[b] - before[a])),
                after_nm=float(np.linalg.norm(after[b] - after[a])),
            )
        )
    return evidence


def _read_row(
    path, source, measurement, ref, centers, mapping, cfg, policy, state, baseline
):
    if measurement["minimization"]["status"] != "measured":
        assert not path.exists()
        return dict(
            status="failed",
            converged=False,
            gate_pass=False,
            error=measurement["minimization"]["reason"],
        ), None
    xyz = np.load(path, allow_pickle=False)
    mobile = cfg["masks"][policy]
    fixed = np.setdiff1d(np.arange(len(xyz)), mobile)
    np.testing.assert_array_equal(xyz[fixed], source[fixed])
    try:
        error = _check(
            xyz,
            ref,
            centers,
            mapping,
            cfg["target"],
            measurement["geometry"],
            baseline,
            _contacts(baseline, mapping["heavy"]),
        )
    except (AssertionError, ValueError) as err:
        raise ValueError(f"Independent endpoint check failed at {path.name}") from err
    n, max_length_change = _boundary_change(source, xyz, mobile, mapping)
    assert n == measurement["seam"]["count"]
    if max_length_change is None:
        assert measurement["seam"]["max_delta_nm"] is None
    else:
        np.testing.assert_allclose(
            max_length_change, measurement["seam"]["max_delta_nm"], rtol=0, atol=1e-10
        )
    a = mapping["anchors"]
    np.testing.assert_allclose(
        np.linalg.norm(xyz[a] - source[a], axis=1).max(),
        measurement["anchor_max_shift_nm"],
        rtol=0,
        atol=1e-10,
    )
    mechanical = measurement["minimization"]
    assert mechanical["force_measure"] == "final_mobile_physical_force_rms"
    assert mechanical["converged"] == (
        mechanical["force_rms"] <= mechanical["force_tolerance"]
    )
    assert mechanical["model_selection"]["source"] == "recipe"
    assert mechanical["engine_force_tolerance"] <= mechanical["force_tolerance"]
    r = measurement["geometry"]
    compact = {
        k: r[k]
        for k in (
            "status",
            "clearance_nm",
            "target_error_nm",
            "label",
            "nearest",
            "structural",
            "hits",
            "max_bond_change_nm",
        )
        if k in r
    }
    if "nearest" in r:
        compact["limiting_atom"] = mapping["keys"][r["nearest"]]
        compact["limiting_bond"] = [mapping["keys"][i] for i in r["bond_witness"]]
    return dict(
        **compact,
        converged=mechanical["converged"],
        force_rms=mechanical["force_rms"],
        iterations=mechanical["iterations"],
        gate_pass=_count(measurement, state),
        stop_reason=mechanical["stop_reason"],
        anchor_shift_nm=measurement["anchor_max_shift_nm"],
        seam=measurement["seam"],
        energy_change_kJ_mol=mechanical["final_energy"] - mechanical["initial_energy"],
        peptide_boundaries=_bond_receipts(
            source, xyz, _peptide_crossings(mapping, mobile), mapping["keys"]
        ),
    ), error


def _totals(rows):
    return dict(
        requested=len(rows),
        assessed=sum(r["status"] == "measured" for r in rows),
        converged=sum(r["converged"] for r in rows),
        clear=sum(r.get("clearance_nm", 0) > 0 for r in rows),
        admissible=sum(r.get("structural", False) for r in rows),
        gate_pass=sum(r["gate_pass"] for r in rows),
        matches=sum(r.get("hits", [False] * 3)[1] for r in rows),
    )


def _verify(transfer, prior, selected, run):
    cfg = _read(run / "configuration.json")["cases"]
    primary = _read(run / "primary.json")
    repeat = _read(run / "repeat.json")
    decision = _read(run / "decision.json")
    candidates = _read(run / "candidates.json")
    inherited = _read(prior / "measured" / "report.json")
    assert set(cfg) == set(primary) and len(cfg) == 6
    chosen = decision["chosen"]
    promoted = decision["promoted"]
    assert set(repeat) == (set(cfg) if chosen is not None else set())
    assert set(candidates) == (set(cfg) if promoted is not None else set())
    results = {}
    errors = []
    for label, case in cfg.items():
        entry, _ = label.rsplit("-", 1)
        base, kin = _paths(transfer, "nm", entry)
        mapping = _read(base / "mapping.json")
        mapping["keys"] = [[int(i), r, a] for i, r, a in mapping["keys"]]
        centers = _load(kin / "models.npz")["directional"]
        ref = _load(selected / "selected" / f"{entry}.npz")["reference"]
        source = _load(prior / "measured" / label / "coordinates.npz")
        starts = {
            "open": source["open_11"],
            "blocked": source["blocked_00"],
            "placed": source["placed_11"],
        }
        masks = case["masks"]
        assert set(masks) == set(_POLICIES)
        assert set(masks["distal"]).issubset(masks["segments"])
        assert set(masks["protected"]) == set(masks["segments"]) - set(
            case["protected"]
        )
        assert masks["all"] == list(range(len(starts["blocked"])))
        rows = dict(primary={}, repeat={}, candidate=None)
        assert set(primary[label]) == set(_POLICIES)
        for policy, by_state in primary[label].items():
            assert set(by_state) == set(_CONTROLS)
            rows["primary"][policy] = {}
            for state, item in by_state.items():
                result, error = _read_row(
                    run / label / f"160-{policy}-{state}.npy",
                    starts[state],
                    item,
                    ref,
                    centers,
                    mapping,
                    case,
                    policy,
                    state,
                    starts["blocked"],
                )
                rows["primary"][policy][state] = result
                if error is not None:
                    errors.append(error)
        if chosen:
            for state, item in repeat[label][chosen].items():
                result, error = _read_row(
                    run / label / f"320-{chosen}-{state}.npy",
                    starts[state],
                    item,
                    ref,
                    centers,
                    mapping,
                    case,
                    chosen,
                    state,
                    starts["blocked"],
                )
                rows["repeat"][state] = result
                if error is not None:
                    errors.append(error)
        if promoted:
            result, error = _read_row(
                run / label / f"320-{promoted}-placed.npy",
                starts["placed"],
                candidates[label],
                ref,
                centers,
                mapping,
                case,
                promoted,
                "placed",
                starts["blocked"],
            )
            rows["candidate"] = result
            if error is not None:
                errors.append(error)
                _, mechanism = label.rsplit("-", 1)
                before = inherited[entry][mechanism]["direct"]["placement"]["placed_11"]
                raw_pairs = [bond["atoms"] for bond in before["seams"]]
                pairs = [[mapping["keys"].index(a) for a in bond] for bond in raw_pairs]
                refined = np.load(run / label / f"320-{promoted}-placed.npy")
                rows["candidate"]["placement_boundaries"] = _bond_receipts(
                    starts["placed"],
                    refined,
                    pairs,
                    mapping["keys"],
                    baseline=starts["blocked"],
                )
        rows["initial"] = case["initial"]
        rows["mobile_counts"] = {k: len(ids) for k, ids in masks.items()}
        rows["target"] = case["target"]
        results[label] = rows
    summary = {
        p: {
            s: _totals([c["primary"][p][s] for c in results.values()])
            for s in _CONTROLS
        }
        for p in _POLICIES
    }
    first = {
        p: {s: r["gate_pass"] for s, r in states.items()}
        for p, states in summary.items()
    }
    assert first == decision["primary"]
    eligible = [
        p for p in ("segments", "protected") if first[p] == dict(blocked=6, open=6)
    ]
    assert chosen == (eligible[0] if eligible else None)
    second = (
        {s: _totals([c["repeat"][s] for c in results.values()]) for s in _CONTROLS}
        if chosen
        else None
    )
    assert promoted == (
        chosen if second and all(v["gate_pass"] == 6 for v in second.values()) else None
    )
    return dict(
        cases=results,
        summary=summary,
        decision=decision,
        stability=second,
        candidate_summary=_totals([c["candidate"] for c in results.values()])
        if promoted
        else None,
        independently_checked=len(errors),
        max_tip_difference_nm=max(errors, default=0.0),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "prior", "selected", "run", "output"):
        p.add_argument(field, type=Path)
    a = p.parse_args()
    report = _verify(a.transfer, a.prior, a.selected, a.run)
    with a.output.open("x") as stream:
        print(json.dumps(report, indent=2, allow_nan=False), file=stream)
