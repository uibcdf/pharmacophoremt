"""Bound crystal-guided CDK2 turns with the ring center free inside its ball.

Hold the original ring, conformer and plane at each index. No reflection or
normal flip is allowed. The reference is used only after inspection.
Numerical lengths are in angstroms and angles in radians.
"""

import argparse
from pathlib import Path
from typing import NamedTuple

import ackredit
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools import compare_cdk2_conformers as conformers
from devtools import compare_cdk2_fit_constraints as fixed
from devtools import compare_cdk2_parallel as parallel
from devtools import compare_cdk2_tilt as tilt
from devtools import compare_cdk2_turns as turns
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from pharmacophoremt import pyunitwizard as puw

_TURNS = "eafb03855ba0733426d0b4c42cdb2bbd3751ffaa9dc07d6650e7e73641204af1"
_MAX_STEPS = 32 * parallel._STEPS
_FIRST = ("2A6", "N20", "292", "LZ9")


class _Scan(NamedTuple):
    steps: int
    index: int
    mapping: int
    angle: float
    offset: np.ndarray
    zero: float
    grid: float
    lower: float
    best: float


def _profiles(xyz, centers, axes, target, maps, origin):
    """Recover centered squared errors and ideal offsets from quarter turns."""
    ref_mean = target.mean(0)
    relative = target - ref_mean
    squared, offsets = [], []
    for points in turns._quarter_turns(xyz, centers, axes):
        mean = points[:, : len(target)].mean(axis=1, keepdims=True)
        squared.append(turns._squared(points - mean, relative, maps))
        offsets.append(ref_mean - origin - (mean - centers)[:, 0])
    return tuple(
        np.stack(turns._coefficients(samples), axis=1) for samples in (squared, offsets)
    )


def _scan(
    errors, offsets, radius, spread, control, *, steps=parallel._STEPS, limit=_MAX_STEPS
):
    """Bracket a single index. The final angle competes with the regular grid."""
    while True:
        angles = np.append(np.arange(steps) * (2 * np.pi / steps), control)
        terms = np.column_stack([np.ones_like(angles), np.cos(angles), np.sin(angles)])
        # The heavy-atom mean is invariant under the archived permutations.
        # Projection adds the same squared residual to every mapping.
        ideal = terms @ offsets
        distance = np.linalg.norm(ideal, axis=1)
        penalty = np.maximum(distance - radius, 0.0) ** 2
        squared = terms @ errors + penalty[:, None]
        if not np.isfinite(squared).all() or squared.min() < -1e-10:
            raise ValueError("Invalid combined squared error")
        rmsd = np.sqrt(np.maximum(squared, 0.0))
        k, j = np.unravel_index(rmsd.argmin(), rmsd.shape)
        grid = rmsd[:-1].min()
        # A change by half a grid step at unchanged center is always allowed.
        slack = 2 * spread * np.sin(np.pi / (2 * steps))
        lower = max(0.0, grid - slack - conformers._ATOL)
        if lower > fixed._CUTOFF or rmsd[k, j] <= fixed._CUTOFF or steps * 2 > limit:
            break
        steps *= 2

    shift = ideal[k]
    if distance[k] > radius - parallel._INSET:
        shift = shift * ((radius - parallel._INSET) / distance[k])
    return _Scan(steps, k, j, angles[k], shift, rmsd[0].min(), grid, lower, rmsd[k, j])


def _place(xyz, centers, axes, target, maps, origin, radius, angles, observed):
    turns._validate(xyz, centers, axes, target, maps, observed)
    if (
        origin.shape != (3,)
        or not np.isfinite(origin).all()
        or not np.isfinite(radius)
        or radius <= parallel._INSET
        or np.any(np.linalg.norm(centers[:, 0] - origin, axis=1) > radius)
        or angles.shape != observed.shape
        or not np.isfinite(angles).all()
        or np.any(abs(angles) > np.pi)
    ):
        raise ValueError("Invalid ring center or turn controls")
    errors, offsets = _profiles(xyz, centers, axes, target, maps, origin)
    relative = xyz - centers
    spread = np.linalg.norm(relative[:, : len(target)], axis=(1, 2)) / np.sqrt(
        len(target)
    )
    scans = [
        _scan(err, d, radius, r, a)
        for err, d, r, a in zip(errors, offsets, spread, angles, strict=True)
    ]
    steps, k, j, angle, shift, zero, grid, lower, best = map(
        np.asarray, zip(*scans, strict=True)
    )
    rotated = relative @ turns._matrices(axes, angle).swapaxes(1, 2)
    moved = rotated + (origin + shift)[:, None]
    return (
        {
            "steps": steps.tolist(),
            "angle_indices": k.tolist(),
            "mapping_indices": j.tolist(),
            "angle": puw.QuantityRecord.from_quantity(
                puw.quantity(angle, "radian"), field="angle", unit="radian"
            ).to_dict(),
            "offset": cdk._record(shift, "coordinates"),
            "grid": cdk._record(grid, "rmsd"),
            "lower": cdk._record(lower, "rmsd"),
        },
        moved,
        zero,
        best,
    )


def _check(result, xyz, target, maps, zero, best, shifts, rotation, free):
    """Use measured coordinates for upper bounds, including boundary positions."""
    lower = prior._read_length(result["lower"], "rmsd")
    measured = np.sqrt(turns._squared(xyz, target, maps))
    upper = measured.min(axis=1)
    mapped = measured[np.arange(len(upper)), result["mapping_indices"]]
    tol = conformers._ATOL
    if (
        not np.isfinite([zero, best, lower, upper, shifts, rotation, free]).all()
        or not np.allclose(zero, shifts, rtol=0, atol=tol)
        or not np.allclose(mapped, best, rtol=0, atol=tol)
        or not np.allclose(upper, best, rtol=0, atol=tol)
        or np.any(lower > upper + tol)
        or np.any(upper < free - tol)
        or np.any(upper > np.minimum(shifts, rotation) + tol)
        or np.any(
            (np.minimum(shifts, rotation) <= fixed._CUTOFF) & (upper > fixed._CUTOFF)
        )
    ):
        raise ValueError("Inconsistent combined placement bounds")
    return upper, [parallel._classify(a, b) for a, b in zip(lower, upper, strict=True)]


def _compound(system, schedule, row, fit, shifts, proteins, evaluator, control, radius):
    target = prior._read_length(row["aligned_coordinates"], "coordinates")
    if list(msm.select(system, selection='atom_type != "H"')) != list(
        range(len(target))
    ):
        raise ValueError("Unexpected heavy atom order")
    maps = fit["permutations"]
    origin = cdk._values(evaluator.sites[0].shape.center)
    centers, axes = turns._planes(system, schedule)
    angle = puw.QuantityRecord.from_dict(control["angle"]).to_quantity(
        field="angle", unit="radian"
    )
    observed = prior._read_length(row["rmsds"], "rmsd")
    rotation = prior._read_length(control["minimum"], "rmsd")
    translation = prior._read_length(shifts, "rmsd")
    free = np.tile(
        prior._read_length(fit["lower_bounds"], "rmsd"), cdk._COUNT // conformers._N
    )
    if (
        control["reference"] != row["reference"]
        or turns._compare(observed, rotation, translation, free) != control["groups"]
    ):
        raise ValueError("Unpaired single-motion controls")

    result, moved, zero, best = _place(
        cdk._values(msm.get(system, coordinates=True)),
        centers,
        axes,
        target,
        maps,
        origin,
        radius,
        np.asarray(puw.get_value(angle, to_unit="radian")),
        observed,
    )
    xyz, assignments = fixed._screen_indices(
        system, moved, list(range(cdk._COUNT)), evaluator
    )
    upper, status = _check(
        result,
        xyz,
        target,
        maps,
        zero,
        best,
        translation,
        rotation,
        free,
    )
    disk = np.array([a is not None for a in assignments])
    if not disk.all():
        raise ValueError("A combined position failed the ATP disk")
    close = upper <= fixed._CUTOFF
    return {
        **result,
        "reference": row["reference"],
        "radius": cdk._record(radius, "radius"),
        "coordinates": cdk._record(xyz, "coordinates"),
        "upper": cdk._record(upper, "rmsd"),
        "status": status,
        "assignments": assignments,
        "proteins": {
            name: fixed._protein(xyz[:, : len(target)], protein, disk, close)
            for name, protein in proteins.items()
        },
    }


def _diagnose(study, diagnostic, archive, control):
    pins = fixed._pins(control, _TURNS)
    saved = prior._load(
        control / "editable/results.json", pins["editable/results.json"]
    )
    if (
        saved["transfer_manifest"] != conformers._MANIFEST
        or saved["fit_manifest"] != fixed._FITS
        or saved["tilt_manifest"] != turns._TILT
        or set(saved["files"]) != set(tilt._ARMS)
    ):
        raise ValueError("Unpaired turn archive")
    files = {arm: {} for arm in tilt._ARMS}
    for arm, code, inputs in turns._cases(study, diagnostic, archive, first=_FIRST):
        radius = tilt._LIMITS[int(arm in ("wide", "wide_tilt"))]
        row = _compound(**inputs, control=saved["files"][arm][code], radius=radius)
        files[arm][code] = row
        print(
            code,
            arm,
            row["status"].count("reachable"),
            row["status"].count("unresolved"),
            sum(row["proteins"]["1HCK"]["accepted"]),
            flush=True,
        )
    if any(files[a].keys() != saved["files"][a].keys() for a in files):
        raise ValueError("Incomplete combined panel")
    return {
        "transfer_manifest": conformers._MANIFEST,
        "fit_manifest": fixed._FITS,
        "tilt_manifest": turns._TILT,
        "turn_manifest": _TURNS,
        "cutoff": cdk._record(fixed._CUTOFF, "rmsd"),
        "clearance": cdk._record(fixed._CLEARANCE, "minimum"),
        "inset": cdk._record(parallel._INSET, "distance"),
        "tolerance": cdk._record(conformers._ATOL, "rmsd"),
        "files": files,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("study", "diagnostic", "archive", "control", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        ackredit.session("CDK2 sampled planes"),
        ackredit.capture("combined motion bounds and clearance") as capture,
        phmt.attribution(),
    ):
        result = _diagnose(args.study, args.diagnostic, args.archive, args.control)
        cdk._write(args.output / "results.json", result)
        with ackredit.scope("devtools.compare_cdk2_combined"):
            for operation in (
                "get_least_squares_plane",
                "get_rotation_matrix_from_axis_angle",
                "get_distances",
            ):
                tilt._credit_molsysmt("structure." + operation)
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
