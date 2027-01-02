"""Calibrate pocket protection masks on R1 and challenge them on R2/R3."""

import argparse
import json
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _sha
from devtools.fkbp_coupled_motion import _regions, _residue, _verify_manifest
from devtools.fkbp_elastic_targets import _paths
from devtools.fkbp_local_calibration import (
    _CONTROLS,
    _REPEAT,
    _Case,
    _load_cases,
    _masks,
    _outcome,
    _write,
)
from devtools.fkbp_rotamer_comparison import _Measure, _system
from devtools.fkbp_rotamer_targets import _archive
from devtools.fkbp_transfer import _load

_CALIBRATION = "c658c23af10f445d918b9ec67e2894e2ce60885b87a553498cfc6679fc2845fc"
_RESERVE = "881085a6b60b1dcc637895a0483e24a50ba427c2acd2f691b8d6267ed8f778c3"
_RECEIPT = "fc3258a0e8175c555774f97b763409c64dcacd8dd2896e2df0287d459a739b69"
_GROUPS = ("A", "B", "D")
_POLICIES = tuple(
    "".join(group) or "none" for n in range(4) for group in combinations(_GROUPS, n)
)
_SLOTS = 3


def _protections(mapping, blocker):
    asp = _residue(mapping, blocker, "ASP")
    return dict(
        A=list(mapping["anchors"]),
        B=[asp[atom] for atom in ("CG", "OD1", "OD2")],
        D=mapping["pairs"][0].tolist(),
    )


def _active(segments, groups, policy):
    fixed = [i for key in policy if key in groups for i in groups[key]]
    return np.setdiff1d(segments, fixed)


def _receiving_case(case):
    groups = _protections(case.mapping, case.target["nearest"][0])
    segments = case.masks["segments"]
    masks = {key: _active(segments, groups, key) for key in _POLICIES}
    return _Case(
        case.template,
        case.points,
        masks,
        case.target,
        case.measure,
        case.mapping,
        np.unique([i for g in groups.values() for i in g]),
    )


def _passes(row):
    return not row["failed"] and row["minimization"].get("converged", False)


def _choose(tally, fixed, n):
    passing = [
        policy
        for policy, count in tally.items()
        if all(count[s] == n for s in _CONTROLS)
    ]
    return min(
        passing, key=lambda p: (fixed[p], 0 if p == "none" else len(p), p), default=None
    )


def _tally(table, policies):
    return {
        p: {s: sum(_passes(case[p][s]) for case in table.values()) for s in _CONTROLS}
        for p in policies
    }


def _configuration(case):
    groups = _protections(case.mapping, case.target["nearest"][0])
    return dict(
        groups=groups,
        masks={k: v.tolist() for k, v in case.masks.items()},
        original={k: case.measure(v) for k, v in case.points.items()},
        target=case.target,
    )


def _experiment(cases, policies, out):
    out.mkdir()
    observations = {}
    for name, case in cases.items():
        where = out / name
        where.mkdir()
        observations[name] = {}
        for mask in policies:
            print(out.name, name, mask, flush=True)
            observations[name][mask] = {
                state: case.run(state, mask, _REPEAT, where / f"{mask}-{state}.npy")
                for state in _CONTROLS
            }
    _write(out, "observations.json", observations)
    return observations


def _holdout(transfer, original, frozen, selection, receipt):
    declared = json.loads(selection.read_text())
    if (frozen / "reserve.json").read_bytes() != selection.read_bytes():
        raise ValueError("Changed reserved case selection")
    families = {}
    for division, record in declared.items():
        entry, _ = division.split("-R")
        path = frozen / f"{division}.npz"
        if _sha(path) != receipt[path.name]:
            raise ValueError("Changed reserved coordinates")
        arrays = _load(path)
        if entry not in families:
            with TemporaryDirectory() as tmp:
                template, mapping, _ = _archive(transfer, original, Path(tmp), entry)
            _, kin = _paths(transfer, "nm", entry)
            families[entry] = (
                template,
                mapping,
                _load(kin / "models.npz")["directional"],
            )
        template, mapping, centers = families[entry]
        for name, target in record["cases"].items():
            x = arrays[name]
            measure = _Measure(x[0], arrays["reference"], mapping, centers, target)
            _, fixed, _, regions = _regions(_system(template, x[0]), mapping, target)
            masks = _masks(mapping["keys"], mapping["edges"], fixed, regions, [])
            points = dict(blocked=x[0], open=x[1])
            for k, state in enumerate(_CONTROLS):
                geom = measure(points[state])
                np.testing.assert_allclose(
                    geom["tip_nm"], target["tip_nm"][k], atol=1e-8, rtol=0
                )
                np.testing.assert_allclose(
                    geom["clearance_nm"], target["clearance_nm"][k], atol=1e-8, rtol=0
                )
                if (geom["nearest"], geom["label"]) != (
                    target["nearest"][k],
                    target["classes"][k],
                ):
                    raise ValueError("Changed replica map")
            yield (
                name,
                _receiving_case(
                    _Case(
                        template,
                        points,
                        masks,
                        target,
                        measure,
                        mapping,
                        np.array([], int),
                    )
                ),
            )


def _generate(case, *, attempts=32, slots=_SLOTS):
    import molsysmt as msm

    parent = case.points["blocked"]
    source = _system(case.template, parent)
    pair = case.mapping["pairs"][0, 0]
    [tyr] = msm.get(source, selection=[int(pair)], group_index=True)
    [asp] = msm.get(
        source, selection=[int(case.target["nearest"][0])], group_index=True
    )
    search = msm.build.sample_side_chain_rotamers(
        source,
        [int(tyr), int(asp)],
        move_existing=True,
        max_attempts=attempts,
        max_candidates=slots,
        overlap_threshold="0.04 nm",
    )
    receipt = search["report"]
    models = []
    for structure, evidence in zip(
        search["molecular_systems"], receipt["candidates"], strict=True
    ):
        xyz = _coordinates(structure)[0]
        changed = np.flatnonzero(np.any(abs(xyz - parent) > 1e-10, axis=1))
        allowed = np.asarray(receipt["mobile_atom_indices"])
        if not np.all(np.isin(changed, allowed)):
            raise ValueError("Rotamer changed a fixed atom")
        models.append(
            (
                xyz,
                dict(
                    attempt=int(evidence["attempt"]),
                    changed=changed.tolist(),
                    rotamers=evidence["rotamers"],
                    overlaps=int(evidence["contacts"]["n_overlaps"]),
                ),
            )
        )
    facts = {
        k: receipt[k]
        for k in (
            "status",
            "stop_reason",
            "attempts",
            "search_size",
            "search_complete",
            "unavailable_groups",
            "rotamer_reference_sha256",
        )
    }
    return models, facts


def _placements(cases, chosen, eligible, out):
    out.mkdir()
    records = {}
    for name, case in cases.items():
        path = out / name
        path.mkdir()
        models, search = _generate(case)
        slots = [dict(status="unavailable") for _ in range(_SLOTS)]
        for i, (coords, details) in enumerate(models):
            key = f"candidate-{i}"
            np.save(path / f"{key}.npy", coords, allow_pickle=False)
            slots[i] = dict(
                status="available", provider=details, initial=case.measure(coords)
            )
            if eligible:
                case.points[key] = coords
                slots[i]["refined"] = case.run(
                    key, chosen, _REPEAT, path / f"{key}-refined.npy"
                )
        records[name] = dict(search=search, slots=slots)
        print("placements", name, len(models), flush=True)
    _write(out, "placements.json", records)


def _run(
    transfer, original, prior, selected, calibration, reserve, selection, receipts, out
):
    if _sha(selection) != _RESERVE or _sha(receipts) != _RECEIPT:
        raise ValueError("Changed registered reserve")
    _verify_manifest(calibration, digest=_CALIBRATION)
    cases = {
        k: _receiving_case(v)
        for k, v in _load_cases(transfer, original, prior, selected).items()
    }
    out.mkdir()
    _write(
        out,
        "development_configuration.json",
        {k: _configuration(v) for k, v in cases.items()},
    )
    controls = _experiment(cases, _POLICIES, out / "development")
    tally = _tally(controls, _POLICIES)
    fixed = {
        p: sum(len(c.masks["none"]) - len(c.masks[p]) for c in cases.values())
        for p in _POLICIES
    }
    selected_policy = _choose(tally, fixed, len(cases))
    _write(
        out,
        "development_decision.json",
        dict(
            selected=selected_policy,
            tallies=tally,
            newly_fixed=fixed,
            reserve_sha256=_sha(selection),
            coordinate_manifest_sha256=_sha(receipts),
        ),
    )
    reserve_cases = dict(
        _holdout(
            transfer, original, reserve, selection, json.loads(receipts.read_text())
        )
    )
    starting = sum(
        not _outcome(
            dict(geometry=case.measure(case.points[state]), anchor_max_shift_nm=0),
            state,
        )
        for case in reserve_cases.values()
        for state in _CONTROLS
    )
    _write(
        out,
        "reserve_configuration.json",
        {k: _configuration(v) for k, v in reserve_cases.items()},
    )
    policies = tuple(dict.fromkeys([p for p in (selected_policy, "ABD") if p]))
    moved = _experiment(reserve_cases, policies, out / "reserve")
    reserve_tally = _tally(moved, policies)
    passed = bool(
        selected_policy
        and len(reserve_cases) == 8
        and starting == 16
        and all(reserve_tally[selected_policy][s] == 8 for s in _CONTROLS)
    )
    _write(
        out,
        "reserve_decision.json",
        dict(eligible=passed, baseline_passed=starting, counts=reserve_tally),
    )
    _placements(reserve_cases, selected_policy, passed, out / "candidates")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in (
        "transfer",
        "original",
        "prior",
        "selected",
        "calibration",
        "reserve",
        "selection",
        "receipts",
        "output",
    ):
        p.add_argument(field, type=Path)
    a = p.parse_args()
    _run(
        a.transfer,
        a.original,
        a.prior,
        a.selected,
        a.calibration,
        a.reserve,
        a.selection,
        a.receipts,
        a.output,
    )
