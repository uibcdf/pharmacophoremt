"""Bound reference-guided CDK2 placement errors for parallel aromatic rings.

Use the frozen panel and free-fit archives in devguide/pose_inspection_plan.md.
Numerical lengths below are in angstroms. These positions never enter selection.
"""

import argparse
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools import compare_cdk2_conformers as conformers
from devtools import compare_cdk2_fit_constraints as fixed
from devtools import compare_cdk2_placement as placement
from devtools import compare_cdk2_transfer as transfer
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.screening import PoseEvaluator

_RADII = np.array([1.5, 4.0])
_STEPS = 3600
_INSET = 1e-10  # Keep boundary witnesses inside the ball through unit conversions.


def _turns(normal, steps):
    """Cover both directions of the unoriented plane with proper rotations."""
    axis = np.eye(3)[np.argmin(abs(normal))]
    flip = msm.structure.get_rotation_matrix_from_axis_angle(
        np.cross(normal, axis), "180 degree"
    )
    angles = puw.quantity(np.arange(steps) * (360.0 / steps), "degree")
    spins = placement._rotations(normal, angles)
    return np.stack([spins, spins @ flip])


def _bases(system, schedule, normal):
    """Use the first oriented occurrence of each conformer and selected ring."""
    rings = schedule["ring_atom_indices"]
    centers = cdk._values(placement._centers(system, schedule))
    xyz = cdk._values(msm.get(system, coordinates=True)) - centers
    bases = xyz[: len(rings) * conformers._N].reshape(
        len(rings), conformers._N, *xyz.shape[1:]
    )
    for series, ring in zip(bases, rings, strict=True):
        axes = np.linalg.svd(series[:, ring], full_matrices=False)[2][:, -1]
        if np.max(np.linalg.norm(np.cross(axes, normal), axis=1)) > 1e-8:
            raise ValueError("Expected parallel starting rings")
    return bases.swapaxes(0, 1)


def _scan(bases, target, maps, center, turns):
    """Keep the best azimuth per ring, direction, mapping and radius."""
    n = len(target)
    m = turns.shape[1]
    if not maps or any(sorted(p) != list(range(n)) for p in maps):
        raise ValueError("Invalid heavy-atom correspondence")
    grid = np.empty((len(bases), 2, len(maps), len(_RADII)))
    indices = np.empty(grid.shape, dtype=int)
    relative = target - target.mean(0)
    desired = target.mean(0) - center
    for r, base in enumerate(bases):
        for side, matrices in enumerate(turns):
            moved = (matrices @ base[:n].T).swapaxes(1, 2)
            means = moved.mean(axis=1)
            # Translation contributes the squared distance from the ideal
            # displacement to the ball. Atom permutations preserve the mean.
            radii = np.linalg.norm(desired - means, axis=1)
            penalty = np.maximum(radii[:, None] - _RADII, 0.0) ** 2
            centered = moved - means[:, None]
            for j, p in enumerate(maps):
                delta = centered[:, p] - relative
                square = np.einsum("kij,kij->k", delta, delta) / n
                errors = square[:, None] + penalty
                indices[r, side, j] = errors.argmin(axis=0)
                grid[r, side, j] = np.sqrt(errors.min(axis=0))

    # Moving to the nearest sampled angle with the same displacement
    # changes RMSD by at most the RMS displacement of the heavy atoms.
    spread = np.sqrt(np.sum(bases[:, :n] ** 2, axis=(1, 2)) / n)
    slack = 2 * np.sin(np.pi / (2 * m)) * spread
    lower = (grid.min(axis=(1, 2)) - slack[:, None]).min(axis=0)
    winners = []
    positions = []
    for i, radius in enumerate(_RADII):
        values = grid[..., i]
        r, side, j = np.unravel_index(values.argmin(), values.shape)
        k = indices[r, side, j, i]
        rotated = bases[r] @ turns[side, k].T
        shift = desired - rotated[:n].mean(0)
        length = np.linalg.norm(shift)
        if length > radius - _INSET:
            shift *= (radius - _INSET) / length
        positions.append(rotated + center + shift)
        winners.append([int(r), int(side), int(j), int(k)])
    return grid, indices, np.maximum(lower, 0.0), winners, positions


def _classify(lower, upper):
    if upper <= fixed._CUTOFF:
        return "reachable"
    if lower > fixed._CUTOFF:
        return "excluded"
    return "unresolved"


def _check_bounds(fit, grid, lower, upper):
    free = prior._read_length(fit["lower_bounds"], "rmsd")[:, None]
    observed = np.array(
        [
            prior._read_length(fit["observations"][arm]["best"], "rmsd")
            for arm in placement._ARMS
        ]
    )
    tol = conformers._ATOL
    if (
        not np.isfinite([grid, lower, upper]).all()
        or not np.allclose(grid, upper, atol=tol, rtol=0)
        or np.any(grid < free - tol)
        or np.any(lower > grid + tol)
        or np.any(lower > observed.min(axis=0)[:, None] + tol)
        or np.any(grid[:, 1] > grid[:, 0] + tol)
    ):
        raise ValueError("Inconsistent parallel placement bounds")


def _compound(
    system, schedule, fit, target, proteins, evaluator, center, normal, turns
):
    maps = fit["permutations"]
    heavy = msm.select(system, selection='atom_type != "H"')
    if list(heavy) != list(range(len(target))) or list(
        msm.get(system, structure_id=True)
    ) != list(map(str, range(cdk._COUNT))):
        raise ValueError("Unexpected heavy atom or structure order")
    scans = [
        _scan(b, target, maps, center, turns) for b in _bases(system, schedule, normal)
    ]
    grids, steps, lower, winners, positions = map(np.asarray, zip(*scans, strict=True))
    xyz, assignments = fixed._screen(
        system, np.concatenate(positions), len(_RADII), evaluator
    )
    disk = np.array([a is not None for a in assignments])
    if not disk.all():
        raise ValueError("A parallel placement failed the ATP disk")
    errors = np.linalg.norm(xyz[:, maps] - target, axis=(-2, -1)) / np.sqrt(len(target))
    upper = errors.min(axis=1).reshape(lower.shape)
    _check_bounds(fit, grids.min(axis=(1, 2, 3)), lower, upper)
    status = [_classify(a, b) for a, b in zip(lower.flat, upper.flat, strict=True)]
    close = upper.ravel() <= fixed._CUTOFF
    return {
        "reference": fit["reference"],
        "permutations": maps,
        "grid_minima": cdk._record(grids, "rmsd"),
        "grid_indices": steps.tolist(),
        "winners": winners.reshape(-1, 4).tolist(),
        "lower": cdk._record(lower.ravel(), "rmsd"),
        "upper": cdk._record(upper.ravel(), "rmsd"),
        "status": status,
        "coordinates": cdk._record(xyz, "coordinates"),
        "assignments": assignments,
        "proteins": {
            pdb: fixed._protein(xyz[:, heavy], protein, disk, close)
            for pdb, protein in proteins.items()
        },
    }


def _oriented(study, source, code):
    """Read the original oriented poses, after the initial InChIKey file."""
    name = f"freeze/original/{code}.h5msm"
    if source[name] != source[f"prepared/{code}.h5msm"]:
        raise ValueError(f"Changed oriented placements for {code}")
    return msm.h5msm.read(cdk._checked(study / name, source[name]))


def _diagnose(study, diagnostic):
    source = fixed._pins(study, conformers._MANIFEST)
    fits = fixed._pins(diagnostic, fixed._FITS)
    saved = prior._load(
        diagnostic / "editable/results.json", fits["editable/results.json"]
    )
    panel = transfer._panel()
    if (
        saved["manifest_sha256"] != conformers._MANIFEST
        or saved["panel"].keys() != panel.keys()
    ):
        raise ValueError("Unpaired conformer panel")
    references = prior._load(
        study / "readback/results.json", source["readback/results.json"]
    )
    diagnostics = prior._load(
        study / "prepared/diagnostics.json", source["prepared/diagnostics.json"]
    )
    proteins = {
        name: prior._read_length(diagnostics[name]["coordinates"], "coordinates")
        for name in ("1HCK", "1HCL")
    }
    query = phmt.io.load_json(
        cdk._checked(study / "prepared/disk.json", source["prepared/disk.json"])
    )
    evaluator = PoseEvaluator(query)
    disk = query.interaction_sites[0].shape
    center = cdk._values(disk.center)
    normal = np.asarray(puw.get_value(disk.normal, to_unit="dimensionless"))
    turns = _turns(normal, _STEPS)
    rows = {}
    for code, (pdb, _, _) in panel.items():
        fit = saved["panel"][code]
        ref = references["files"]["original"][code]
        if (
            fit["reference"] != pdb
            or ref["reference"] != pdb
            or fit["prepared_file"] != diagnostics[code]["prepared"]["file"]
        ):
            raise ValueError(f"Changed reference or ligand for {code}")
        system = _oriented(study, source, code)
        target = prior._read_length(ref["aligned_coordinates"], "coordinates")
        rows[code] = _compound(
            system,
            diagnostics[code]["placement"],
            fit,
            target,
            proteins,
            evaluator,
            center,
            normal,
            turns,
        )
    return {
        "transfer_manifest": conformers._MANIFEST,
        "fit_manifest": fixed._FITS,
        "cutoff": cdk._record(fixed._CUTOFF, "rmsd"),
        "clearance": cdk._record(fixed._CLEARANCE, "minimum"),
        "radii": cdk._record(_RADII, "radius"),
        "inset": cdk._record(_INSET, "distance"),
        "steps": _STEPS,
        "panel": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("diagnostic", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        ackredit.session("CDK2 parallel placement"),
        ackredit.capture("parallel rings and center limits") as capture,
        phmt.attribution(),
    ):
        results = _diagnose(args.study, args.diagnostic)
        cdk._write(args.output / "results.json", results)
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
