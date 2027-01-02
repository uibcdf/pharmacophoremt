"""Compare a fixed joint rotamer library with target-directed torsion trials."""

import argparse
import json
from pathlib import Path

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _sha
from devtools.fkbp_coupled_motion import _regions
from devtools.fkbp_local_calibration import _CONTROLS, _REPEAT, _write
from devtools.fkbp_protection_ablation import _experiment, _generate, _holdout, _passes
from devtools.fkbp_rotamer_comparison import _rotate, _system, _torsions
from devtools.fkbp_target_guidance_inputs import _ABLATION

_ARMS = ("steric", "ranked", "guided")
_BUDGET = 24
_SLOTS = 3
_MASK = "ABD"
_PROBE = np.deg2rad(10)
_STEP = np.deg2rad(30)
_LIMIT = np.deg2rad(60)
_DAMPING = 0.05
_CLEARANCE = 0.005
_DISPLACEMENT = np.array([0.30, 0.0, 0.0])


def _residual(geometry, goal):
    if geometry["status"] != "measured":
        return None
    return np.r_[
        np.asarray(geometry["tip_nm"]) - goal,
        max(0.0, _CLEARANCE - geometry["clearance_nm"]),
    ]


def _cost(residual, geometry):
    if residual is None or not geometry["structural"]:
        return np.inf
    return float(residual @ residual)


def _search(evaluate, baseline, goal):
    offsets = np.zeros(5)
    residual = _residual(baseline, goal)
    if residual is None:
        raise ValueError("The blocked parent must have measurable donor geometry")
    cost = _cost(residual, baseline)
    for _ in range(2):
        trials = []

        def score(point):
            point = point.clip(-_LIMIT, _LIMIT)
            geometry = evaluate(point)
            value = _residual(geometry, goal)
            trials.append((_cost(value, geometry), point, value))
            return point, value

        jacobian = np.zeros((4, 5))
        for index, axis in enumerate(np.eye(5)):
            minus, lo = score(offsets - _PROBE * axis)
            plus, hi = score(offsets + _PROBE * axis)
            if lo is not None and hi is not None:
                jacobian[:, index] = (hi - lo) / (plus[index] - minus[index])
        step = np.linalg.lstsq(
            np.vstack((jacobian, _DAMPING * np.eye(5))),
            np.r_[-residual, np.zeros(5)],
            rcond=None,
        )[0].clip(-_STEP, _STEP)
        score(offsets + step)
        score(offsets + 0.5 * step)
        cost, offsets, residual = min(
            [(cost, offsets, residual), *trials], key=lambda t: t[0]
        )


def _rank(population, goal, slots=_SLOTS):
    def key(name):
        row = population[name]["geometry"]
        if row["status"] != "measured":
            return True, True, np.inf
        return (
            not row["structural"],
            row["clearance_nm"] <= 0,
            float(np.linalg.norm(np.asarray(row["tip_nm"]) - goal)),
        )

    names = sorted(population, key=key)[:slots]
    return names + [None] * (slots - len(names))


def _load_cases(transfer, original, frozen, selection, inputs):
    receipt = json.loads(inputs.read_text())
    if receipt["previous_manifest_sha256"] != _ABLATION:
        raise ValueError("Changed previous reserve")
    if receipt["selection_sha256"] != _sha(selection):
        raise ValueError("Changed target comparison reserve")
    return dict(_holdout(transfer, original, frozen, selection, receipt["coordinates"]))


def _place(case, path, qualify):
    path.mkdir()
    parent = case.points["blocked"]
    goal = np.asarray(case.target["tip_nm"][1])
    source = _system(case.template, parent)
    groups, fixed, _, _ = _regions(source, case.mapping, case.target)
    quartets = [q for group in groups for q in group]
    fixed = np.intersect1d(*fixed)
    angles = _torsions(source, quartets)
    baseline = case.measure(parent)
    populations = dict(library={}, guided={})

    def retain(population, xyz, provider):
        table = populations[population]
        name = f"{population}-{len(table):02d}"
        np.testing.assert_allclose(xyz[fixed], parent[fixed], atol=1e-10, rtol=0)
        np.save(path / f"{name}.npy", xyz, allow_pickle=False)
        matrix = {
            "geometry": case.measure(xyz),
            "provider": provider,
            "torsions_rad": _torsions(_system(case.template, xyz), quartets).tolist(),
        }
        table[name] = matrix
        return matrix["geometry"]

    models, search = _generate(case, attempts=_BUDGET, slots=_BUDGET)
    for xyz, details in models:
        retain("library", xyz, details)

    def evaluate(offsets):
        turned = _rotate(source, quartets, angles + offsets, fixed)
        return retain(
            "guided", _coordinates(turned)[0], dict(offsets_rad=offsets.tolist())
        )

    _search(evaluate, baseline, goal)
    if len(populations["guided"]) != _BUDGET or search["attempts"] > _BUDGET:
        raise ValueError("Unexpected candidate budget")
    library = populations["library"]
    steric = list(library)[:_SLOTS]
    ranks = dict(
        steric=steric + [None] * (_SLOTS - len(steric)),
        ranked=_rank(library, goal),
        guided=_rank(populations["guided"], goal),
        displaced=_rank(library, goal + _DISPLACEMENT),
    )
    refined = {}
    refinement = {}
    for arm in _ARMS:
        name = ranks[arm][0]
        if name is None or not qualify:
            refinement[arm] = None
            continue
        start = np.load(path / f"{name}.npy", allow_pickle=False)
        equivalent = next(
            (prior for prior, xyz in refined.items() if np.array_equal(xyz, start)),
            None,
        )
        if equivalent is None:
            refined[name] = start
            case.points[name] = start
            print("refine", path.name, name, flush=True)
            refinement[arm] = dict(
                start=name,
                endpoint=case.run(name, _MASK, _REPEAT, path / f"refined-{name}.npy"),
            )
        else:
            refinement[arm] = next(
                receipt
                for receipt in refinement.values()
                if receipt is not None and receipt["start"] == equivalent
            )
    return dict(
        baseline=baseline,
        target_nm=goal.tolist(),
        displaced_nm=(goal + _DISPLACEMENT).tolist(),
        search=search,
        populations=populations,
        ranks=ranks,
        refinement=refinement,
    )


def _run(transfer, original, frozen, selection, inputs, out):
    cases = _load_cases(transfer, original, frozen, selection, inputs)
    out.mkdir()
    controls = _experiment(cases, (_MASK,), out / "controls")
    paths = out / "proposals"
    paths.mkdir()
    rows = {}
    for name, case in cases.items():
        print("propose", name, flush=True)
        qualify = all(_passes(controls[name][_MASK][state]) for state in _CONTROLS)
        rows[name] = _place(case, paths / name, qualify)
        _write(paths / name, "comparison.json", rows[name])
    _write(paths, "comparison.json", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "original", "frozen", "selection", "inputs", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    _run(
        args.transfer,
        args.original,
        args.frozen,
        args.selection,
        args.inputs,
        args.output,
    )
