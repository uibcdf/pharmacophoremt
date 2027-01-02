"""Nominate and generate FKBP openings from the isolated parent package."""

import argparse
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.spatial.transform import Rotation

from devtools.fkbp12_ensemble import _PAIRS, _SITE, _coordinates, _sha, _source
from devtools.fkbp_coupled_motion import _regions, _residue
from devtools.fkbp_directions import _SECOND, _vectors
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_protection_ablation import _generate
from devtools.fkbp_rotamer_comparison import _Measure, _rotate, _system, _torsions
from devtools.fkbp_target_guidance import _BUDGET, _search
from devtools.fkbp_transfer import _load

_ARMS = ("static", "steric", "ranked", "guided")
_ANGLES = np.array([sign * i for i in range(10, 61, 10) for sign in (-1, 1)])
_SEPARATION_NM = 0.025
_NOMINATION_GAP_NM = 0.005
_SLOTS = 3


def _read(path):
    return json.loads(path.read_text())


def _isolated(folder, receipt):
    declaration = _read(receipt)
    if (folder / "parents.json").read_bytes() != receipt.read_bytes():
        raise ValueError("Altered parent package")
    for name, digest in declaration["input_hashes"].items():
        if _sha(folder / name) != digest:
            raise ValueError(f"Altered isolated input {name}")
    return declaration


def _template(folder, entry):
    site = _SITE if entry == "2ppp_A" else _SECOND
    donors = [(site[_SITE.index(res)], *atoms) for res, *atoms in _PAIRS]
    system, mapping = _source(folder, entry=entry, site=site, donors=donors)
    expected = _read(folder / f"{entry}-mapping.json")
    if {k: np.asarray(v).tolist() for k, v in mapping.items()} != expected:
        raise ValueError("Altered parent atom map")
    return system, mapping


def _nominate(parent, ref, mapping, blocker):
    o, h = mapping["pairs"][0]
    tyr = _residue(mapping, o, "TYR")
    asp = _residue(mapping, blocker, "ASP")
    axis = parent[o] - parent[tyr["CZ"]]
    axis /= np.linalg.norm(axis)
    oh = parent[h] - parent[o]
    oh /= np.linalg.norm(oh)
    rays = Rotation.from_rotvec(np.deg2rad(_ANGLES)[:, None] * axis).apply(oh)
    tips = parent[o] + 0.30 * rays
    heavy = np.asarray(mapping["heavy"])
    d = np.linalg.norm(tips[:, None] - parent[heavy], axis=2)
    fixed = ~np.isin(heavy, [asp[a] for a in ("CG", "OD1", "OD2")])
    fixed_gap = d[:, fixed].min(axis=1) - 0.12
    full_gap = d.min(axis=1) - 0.12
    eligible = np.flatnonzero(fixed_gap >= _NOMINATION_GAP_NM)
    picked = int(eligible[full_gap[eligible].argmax()]) if len(eligible) else None
    align = _vectors(parent[None], ref, mapping)
    aligned = tips @ align["rotation"][0] + align["translation"][0, 0]
    return dict(
        choice=picked,
        goal_nm=None if picked is None else aligned[picked].tolist(),
        probes=[
            dict(
                angle_deg=int(a),
                tip_nm=t.tolist(),
                fixed_gap_nm=float(f),
                full_gap_nm=float(m),
            )
            for a, t, f, m in zip(_ANGLES, aligned, fixed_gap, full_gap, strict=True)
        ],
    )


def _select_slots(population, goal=None):
    ordered = [
        (name, np.asarray(row["tip_nm"]))
        for name, row in population.items()
        if row.get("structural") and row["clearance_nm"] > 0
    ]
    if goal is not None:
        ordered.sort(key=lambda item: float(np.linalg.norm(item[1] - goal)))
    chosen = []
    for name, tip in ordered:
        if all(
            np.linalg.norm(tip - selected) >= _SEPARATION_NM for _, selected in chosen
        ):
            chosen.append((name, tip))
        if len(chosen) == _SLOTS:
            break
    return [name for name, _ in chosen]


def _forecast(template, parent, ref, mapping, centers, start, path):
    measure = _Measure(parent, ref, mapping, centers)
    baseline = measure(parent)
    if (baseline["nearest"], baseline["label"]) != (start["nearest"], start["label"]):
        raise ValueError("Changed blocked-start identity")
    np.testing.assert_allclose(
        baseline["clearance_nm"], start["clearance_nm"], atol=1e-10, rtol=0
    )
    target = _nominate(parent, ref, mapping, start["nearest"])
    goal = target["goal_nm"]
    source = _system(template, parent)
    context = SimpleNamespace(
        template=template,
        points={"blocked": parent},
        mapping=mapping,
        target={"nearest": [start["nearest"]]},
    )
    groups, fix, _, _ = _regions(source, mapping, context.target)
    quartets = [q for group in groups for q in group]
    fixed = np.intersect1d(*fix)
    angles = _torsions(source, quartets)
    geometries = dict(library={}, guided={})
    coordinates = {}

    def retain(pool, xyz):
        group = geometries[pool]
        name = f"{pool}-{len(group):02d}"
        np.testing.assert_allclose(xyz[fixed], parent[fixed], atol=1e-10, rtol=0)
        coordinates[name] = xyz
        group[name] = measure(xyz)
        return name

    library, search = _generate(context, attempts=_BUDGET, slots=_BUDGET)
    details = {}
    for xyz, info in library:
        details[retain("library", xyz)] = info

    if goal is not None:

        def evaluate(offset):
            turned = _rotate(source, quartets, angles + offset, fixed)
            name = retain("guided", _coordinates(turned)[0])
            details[name] = dict(offsets_rad=offset.tolist())
            return geometries["guided"][name]

        _search(evaluate, baseline, goal)
        if len(geometries["guided"]) != _BUDGET:
            raise ValueError("Changed guided structure budget")
    raw = {k: v for group in geometries.values() for k, v in group.items()}
    slots = dict(
        static=[],
        steric=_select_slots(geometries["library"]),
        ranked=_select_slots(geometries["library"], goal) if goal is not None else [],
        guided=_select_slots(geometries["guided"], goal),
    )
    np.savez_compressed(path / "coordinates.npz", **coordinates)
    _write(path, "populations.json", dict(geometries=geometries, provider=details))
    return dict(
        baseline=baseline,
        nomination=target,
        search=search,
        guided_attempts=len(geometries["guided"]),
        slots={
            arm: [dict(candidate=k, **raw[k]) for k in ids]
            for arm, ids in slots.items()
        },
        coordinates_sha256=_sha(path / "coordinates.npz"),
        populations_sha256=_sha(path / "populations.json"),
    )


def _predict(folder, receipt, out):
    declaration = _isolated(folder, receipt)
    out.mkdir()
    results = {}
    for division, spec in declaration["divisions"].items():
        entry, _ = division.split("-R")
        template, mapping = _template(folder, entry)
        data = _load(folder / f"{division}.npz")
        reference, centers = (data[k] for k in ("reference", "centers"))
        for case, start in spec["cases"].items():
            if start["status"] != "available":
                continue
            path = out / case
            path.mkdir()
            print("nominate", case, flush=True)
            results[case] = _forecast(
                template, data[case], reference, mapping, centers, start, path
            )
    _write(
        out,
        "predictions.json",
        dict(parent_receipt_sha256=_sha(receipt), cases=results),
    )


def _prediction_receipt(path):
    full = _read(path)
    return dict(
        parent_receipt_sha256=full["parent_receipt_sha256"],
        predictions_sha256=_sha(path),
        cases={
            name: dict(
                goal_nm=row["nomination"]["goal_nm"],
                coordinates_sha256=row["coordinates_sha256"],
                populations_sha256=row["populations_sha256"],
                slots={
                    arm: [
                        {k: v[k] for k in ("candidate", "tip_nm", "label")}
                        for v in slots
                    ]
                    for arm, slots in row["slots"].items()
                },
            )
            for name, row in full["cases"].items()
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("parents", "receipt", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    _predict(args.parents, args.receipt, args.output)
