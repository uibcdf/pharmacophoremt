"""Replay FKBP protection choices and newly generated placement decisions."""

import argparse
import json
from pathlib import Path

import numpy as np

from devtools.fkbp_elastic_targets import _paths
from devtools.fkbp_local_calibration import _CONTROLS
from devtools.fkbp_protection_ablation import _POLICIES, _SLOTS
from devtools.fkbp_transfer import _load
from devtools.verify_fkbp_local_calibration import _count, _read_row
from devtools.verify_fkbp_rotamer_comparison import _check, _contacts


def _json(path):
    return json.loads(path.read_text())


def _ledger(rows):
    return dict(
        possible=len(rows),
        measured=sum(r["status"] == "measured" for r in rows),
        geometric=sum(r["gate_pass"] for r in rows),
        converged=sum(r["converged"] for r in rows),
        joint=sum(r["gate_pass"] and r["converged"] for r in rows),
        clear=sum(r.get("clearance_nm", 0) > 0 for r in rows),
    )


def _rank(summary, frozen, n):
    viable = [
        policy
        for policy, r in summary.items()
        if all(r[s]["joint"] == n for s in _CONTROLS)
    ]
    return min(
        viable, key=lambda p: (frozen[p], 0 if p == "none" else len(p), p), default=None
    )


def _validate_masks(case, keys, mapping):
    target = case["target"]
    donor = set(mapping["pairs"][0])
    asp = keys[target["nearest"][0]][0]
    blocker = {
        i
        for i, (res, label, name) in enumerate(keys)
        if res == asp and label == "ASP" and name in ("CG", "OD1", "OD2")
    }
    assert len(blocker) == 3
    groups = dict(D=donor, B=blocker, A=set(mapping["anchors"]))
    assert {name: set(g) for name, g in case["groups"].items()} == groups
    all_mobile = set(case["masks"]["none"])
    for policy in _POLICIES:
        withheld = {i for group in policy if group in groups for i in groups[group]}
        assert set(case["masks"][policy]) == all_mobile - withheld


def _inputs(transfer, directory, prior, case, phase):
    if phase == "development":
        entry, _ = case.split("-")
        path = prior / "measured" / case / "coordinates.npz"
        arrays = _load(path)
        points = dict(blocked=arrays["blocked_00"], open=arrays["open_11"])
        ref = _load(directory / f"{entry}.npz")["reference"]
    else:
        entry, rep, _ = case.split("-")
        arrays = _load(directory / f"{entry}-{rep}.npz")
        points = dict(blocked=arrays[case][0], open=arrays[case][1])
        ref = arrays["reference"]
    base, kin = _paths(transfer, "nm", entry)
    mapping = _json(base / "mapping.json")
    mapping["keys"] = [[int(i), r, a] for i, r, a in mapping["keys"]]
    return points, ref, mapping, _load(kin / "models.npz")["directional"]


def _phase(transfer, directory, prior, run, phase):
    configurations = _json(run / f"{phase}_configuration.json")
    rows = _json(run / phase / "observations.json")
    assert set(rows) == set(configurations)
    compact = {}
    errors = []
    originals = 0
    for name, case in configurations.items():
        points, ref, mapping, centers = _inputs(transfer, directory, prior, name, phase)
        _validate_masks(case, mapping["keys"], mapping)
        original = case["original"]
        originals += sum(
            _count({"geometry": original[s], "anchor_max_shift_nm": 0}, s)
            for s in _CONTROLS
        )
        outcomes = {}
        for policy, evidence in rows[name].items():
            outcomes[policy] = {}
            for state, attempt in evidence.items():
                delta = run / phase / name / f"{policy}-{state}.npy"
                compact_row, error = _read_row(
                    delta,
                    points[state],
                    attempt,
                    ref,
                    centers,
                    mapping,
                    case,
                    policy,
                    state,
                    points["blocked"],
                )
                if error is not None:
                    errors.append(error)
                fields = (
                    "status",
                    "clearance_nm",
                    "target_error_nm",
                    "label",
                    "converged",
                    "force_rms",
                    "anchor_shift_nm",
                    "gate_pass",
                    "structural",
                    "limiting_atom",
                    "error",
                )
                outcomes[policy][state] = {
                    k: compact_row[k] for k in fields if k in compact_row
                }
        compact[name] = dict(target=case["target"], rows=outcomes)
    summary = (
        {
            p: {
                s: _ledger([r["rows"][p][s] for r in compact.values()])
                for s in _CONTROLS
            }
            for p in next(iter(rows.values()))
        }
        if rows
        else {}
    )
    return compact, summary, errors, originals


def _placements(transfer, directory, prior, run, selected, eligible):
    receipt = _json(run / "candidates" / "placements.json")
    config = _json(run / "reserve_configuration.json")
    assert receipt.keys() == config.keys()
    results = {}
    errors = []
    for case, row in receipt.items():
        points, ref, mapping, centers = _inputs(
            transfer, directory, prior, case, "reserve"
        )
        assert len(row["slots"]) == _SLOTS
        target = config[case]["target"]
        slots = []
        for i, slot in enumerate(row["slots"]):
            p = run / "candidates" / case / f"candidate-{i}.npy"
            refined = p.with_name(p.stem + "-refined.npy")
            if slot["status"] != "available":
                assert not (p.exists() or refined.exists())
                slots.append(dict(status="unavailable"))
                continue
            xyz = np.load(p, allow_pickle=False)
            changed = np.flatnonzero(
                np.any(abs(xyz - points["blocked"]) > 1e-10, axis=1)
            )
            np.testing.assert_array_equal(changed, slot["provider"]["changed"])
            assert set(changed).issubset(config[case]["masks"]["none"])
            residue_ids = {
                mapping["keys"][indices[0]][0]
                for group, indices in config[case]["groups"].items()
                if group in ("B", "D")
            }
            backbone = {"N", "CA", "C", "O", "OXT", "H", "HN", "HA", "CB"}
            assert all(
                mapping["keys"][i][0] in residue_ids
                and mapping["keys"][i][2] not in backbone
                for i in changed
            )
            initial = slot["initial"]
            errors.append(
                _check(
                    xyz,
                    ref,
                    centers,
                    mapping,
                    target,
                    initial,
                    points["blocked"],
                    _contacts(points["blocked"], mapping["heavy"]),
                )
            )
            keys = (
                "status",
                "tip_nm",
                "clearance_nm",
                "target_error_nm",
                "structural",
                "hits",
                "label",
                "destination_class",
                "nearest",
            )
            source = slot["provider"]
            rotamers = [
                {k: item[k] for k in ("group_name", "rotamer", "chi_degrees")}
                for item in source["rotamers"]
            ]
            record = dict(
                status="available",
                initial={k: initial[k] for k in keys if k in initial},
                attempt=source["attempt"],
                overlaps=source["overlaps"],
                rotamers=rotamers,
            )
            if eligible:
                result, error = _read_row(
                    refined,
                    xyz,
                    slot["refined"],
                    ref,
                    centers,
                    mapping,
                    config[case],
                    selected,
                    "placement",
                    points["blocked"],
                )
                result.pop("peptide_boundaries", None)
                record["refined"] = result
                if error is not None:
                    errors.append(error)
            else:
                assert not refined.exists() and "refined" not in slot
            slots.append(record)
        results[case] = dict(slots=slots, search=row["search"])
    return results, errors


def _verify(transfer, prior, selected, reserve, run):
    train, summary, first, _ = _phase(
        transfer, selected / "selected", prior, run, "development"
    )
    dev = _json(run / "development_decision.json")
    assert set(summary) == set(_POLICIES)
    assert dev["tallies"] == {
        p: {s: r[s]["joint"] for s in _CONTROLS} for p, r in summary.items()
    }
    config = _json(run / "development_configuration.json")
    frozen = {
        p: sum(len(c["masks"]["none"]) - len(c["masks"][p]) for c in config.values())
        for p in _POLICIES
    }
    assert dev["newly_fixed"] == frozen
    chosen = _rank(summary, frozen, len(train))
    assert dev["selected"] == chosen
    test, outcome, second, baseline = _phase(transfer, reserve, prior, run, "reserve")
    assert set(outcome) == {"ABD", chosen} - {None}
    decision = _json(run / "reserve_decision.json")
    assert decision["counts"] == {
        p: {s: r[s]["joint"] for s in _CONTROLS} for p, r in outcome.items()
    }
    assert decision["baseline_passed"] == baseline
    eligible = bool(
        chosen
        and len(test) == 8
        and baseline == 16
        and all(outcome[chosen][s]["joint"] == 8 for s in _CONTROLS)
    )
    assert decision["eligible"] == eligible
    proposals, third = _placements(transfer, reserve, prior, run, chosen, eligible)
    rows = [slot for c in proposals.values() for slot in c["slots"]]

    def scores(items):
        return dict(
            measured=len(items),
            clear=sum(i.get("clearance_nm", 0) > 0 for i in items),
            matches=[
                sum(i.get("hits", [False] * 3)[col] for i in items) for col in range(3)
            ],
        )

    result = dict(
        before=scores([r["initial"] for r in rows if r["status"] == "available"]),
        after=scores(
            [
                r["refined"]
                for r in rows
                if r.get("refined", {}).get("status") == "measured"
            ]
        ),
        slots=len(rows),
    )
    return dict(
        development=dev,
        development_summary=summary,
        development_cases=train,
        reserve=decision,
        reserve_summary=outcome,
        reserve_cases=test,
        candidates=result,
        proposal_records=proposals,
        checked=len(first + second + third),
        max_tip_error_nm=max(first + second + third, default=0.0),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "prior", "selected", "reserve", "run", "output"):
        p.add_argument(field, type=Path)
    a = p.parse_args()
    result = _verify(a.transfer, a.prior, a.selected, a.reserve, a.run)
    with a.output.open("x") as stream:
        print(json.dumps(result, indent=2, allow_nan=False), file=stream)
