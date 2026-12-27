"""Measure what a turn alone can recover at each frozen CDK2 ring center.

Use the transfer, conformer and tilt archives in devguide/pose_inspection_plan.md.
The crystal determines each turn. These positions never enter inspection.
Numerical coordinates are in angstroms and signed angles in radians.
"""

import argparse
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools import compare_cdk2_conformers as conformers
from devtools import compare_cdk2_fit_constraints as fixed
from devtools import compare_cdk2_tilt as tilt
from devtools import compare_cdk2_transfer as transfer
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.screening import PoseEvaluator

_TILT = "9eadc3eec05ad48d8ae2ebaae0d240878cc1c4d26af7e18b69f1e4d53a40335e"


def _planes(system, schedule):
    rings = schedule["ring_atom_indices"]
    chosen = schedule["ring_index_by_pose"]
    indices = np.arange(cdk._COUNT)
    if not rings or chosen != ((indices // conformers._N) % len(rings)).tolist():
        raise ValueError("Unexpected CDK2 ring schedule")
    planes = msm.structure.get_least_squares_plane(system, selection=rings)
    if not np.array_equal(planes["structure_indices"], indices):
        raise ValueError("Changed ring plane order")
    return (
        cdk._values(planes["centers"])[indices, chosen, None, :],
        planes["normals"][indices, chosen],
    )


def _matrices(axes, angles):
    return np.stack(
        [
            msm.structure.get_rotation_matrix_from_axis_angle(axis, angle)
            for axis, angle in zip(axes, puw.quantity(angles, "radian"), strict=True)
        ]
    )


def _quarter_turns(xyz, centers, axes):
    """Yield all atoms at 0, 90, 180 and 270 degrees about each ring normal."""
    yield xyz
    quarter = _matrices(axes, np.full(len(xyz), np.pi / 2)).swapaxes(1, 2)
    rotated = xyz - centers
    for _ in range(3):
        rotated = rotated @ quarter
        yield centers + rotated


def _squared(points, target, maps):
    """Entry j of a mapping selects the probe atom paired to target atom j."""
    diff = points[:, maps] - target
    return np.einsum("...ij,...ij->...", diff, diff) / len(target)


def _coefficients(samples):
    """Constant, cosine and sine terms from four quarter turns."""
    zero, right, half, left = samples
    return (zero + half) / 2, (zero - half) / 2, (right - left) / 2


def _validate(xyz, centers, axes, target, maps, observed):
    count = len(xyz)
    n = len(target)
    if not maps or any(sorted(p) != list(range(n)) for p in maps):
        raise ValueError("Invalid heavy-atom correspondence")
    if (
        not count
        or not n
        or xyz.ndim != 3
        or xyz.shape[1] < n
        or xyz.shape[2] != 3
        or target.shape != (n, 3)
        or centers.shape != (count, 1, 3)
        or axes.shape != (count, 3)
        or observed.shape != (count,)
        or not all(np.isfinite(a).all() for a in (xyz, centers, axes, target, observed))
        or np.any(observed < 0)
    ):
        raise ValueError("Incomplete CDK2 turn inputs")

    if not np.allclose(
        np.sqrt(_squared(xyz, target, maps).min(axis=1)),
        observed,
        rtol=0,
        atol=conformers._ATOL,
    ):
        raise ValueError("Zero turn disagrees with the frozen RMSD")


def _minimum(xyz, centers, axes, target, maps, observed):
    """Minimize over the full circle and all probe-to-reference mappings."""
    _validate(xyz, centers, axes, target, maps, observed)
    count = len(xyz)
    base = xyz - centers
    constant, cosine, sine = _coefficients(
        _squared(points, target, maps) for points in _quarter_turns(xyz, centers, axes)
    )
    amplitude = np.hypot(cosine, sine)
    optimal = constant - amplitude
    rows = np.arange(count)
    winners = optimal.argmin(axis=1)
    angles = np.where(amplitude == 0, 0.0, np.arctan2(-sine, -cosine))[rows, winners]

    # Rebuild in original atom order, including H. Measure RMSD directly to
    # avoid cancellation near an exact fit in the squared error expression.
    moved = centers + base @ _matrices(axes, angles).swapaxes(1, 2)
    measured = _squared(moved, target, maps)
    minimum = np.sqrt(measured.min(axis=1))
    if (
        not np.allclose(
            measured[rows, winners], optimal[rows, winners], rtol=0, atol=1e-10
        )
        or not np.allclose(measured[rows, winners], minimum**2, rtol=0, atol=1e-10)
        or np.any(minimum > observed + conformers._ATOL)
    ):
        raise ValueError("Inconsistent rotation minimum")
    return minimum, angles, winners, moved


def _compare(observed, turns, shifts, free):
    """Classify the two independent motions at each original structure index."""
    if any(
        x.shape != observed.shape or not np.isfinite(x).all() or np.any(x < 0)
        for x in (turns, shifts, free, observed)
    ):
        raise ValueError("Incomplete placement bounds")
    for bound in (turns, shifts):
        if (
            np.any(bound > observed + conformers._ATOL)
            or np.any(bound < free - conformers._ATOL)
            or np.any((observed <= fixed._CUTOFF) & (bound > fixed._CUTOFF))
        ):
            raise ValueError("Inconsistent placement bounds")
    t, s = turns <= fixed._CUTOFF, shifts <= fixed._CUTOFF
    return {
        "turn_only": np.flatnonzero(t & ~s).tolist(),
        "translation_only": np.flatnonzero(s & ~t).tolist(),
        "both": np.flatnonzero(t & s).tolist(),
        "neither": np.flatnonzero(~t & ~s).tolist(),
    }


def _screen(system, moved, indices, n, proteins, evaluator):
    """Measure both vetoes for every close minimum, including disk failures."""
    if not indices:
        return None
    xyz, assignments = fixed._screen_indices(system, moved[indices], indices, evaluator)
    disk = np.array([a is not None for a in assignments])
    close = np.ones(len(indices), dtype=bool)
    return {
        "indices": indices,
        "coordinates": cdk._record(xyz, "coordinates"),
        "assignments": assignments,
        "proteins": {
            pdb: fixed._protein(xyz[:, :n], protein, disk, close)
            for pdb, protein in proteins.items()
        },
    }


def _compound(system, schedule, row, fit, shifts, proteins, evaluator):
    target = prior._read_length(row["aligned_coordinates"], "coordinates")
    heavy = msm.select(system, selection='atom_type != "H"')
    if list(heavy) != list(range(len(target))):
        raise ValueError("Unexpected heavy atom order")
    observed = prior._read_length(row["rmsds"], "rmsd")
    centers, axes = _planes(system, schedule)
    minimum, angles, winners, moved = _minimum(
        cdk._values(msm.get(system, coordinates=True)),
        centers,
        axes,
        target,
        fit["permutations"],
        observed,
    )
    free = prior._read_length(fit["lower_bounds"], "rmsd")
    groups = _compare(
        observed,
        minimum,
        prior._read_length(shifts, "rmsd"),
        np.tile(free, cdk._COUNT // conformers._N),
    )
    ids = np.flatnonzero(minimum <= fixed._CUTOFF).tolist()
    return {
        "reference": fit["reference"],
        "minimum": cdk._record(minimum, "rmsd"),
        "angle": puw.QuantityRecord.from_quantity(
            puw.quantity(angles, "radian"), field="angle", unit="radian"
        ).to_dict(),
        "mapping_indices": winners.tolist(),
        "groups": groups,
        "screen": _screen(system, moved, ids, len(target), proteins, evaluator),
    }


def _cases(study, diagnostic, archive, *, first=()):
    """Yield verified tilt placements with the matching controls and receptors."""
    source = fixed._pins(study, conformers._MANIFEST)
    fits = fixed._pins(diagnostic, fixed._FITS)
    pins = fixed._pins(archive, _TILT)
    saved = prior._load(
        diagnostic / "editable/results.json", fits["editable/results.json"]
    )
    data = prior._load(
        study / "prepared/diagnostics.json", source["prepared/diagnostics.json"]
    )
    readback = "editable/readback/results.json"
    centers = "editable/centers/results.json"
    positions = prior._load(archive / readback, pins[readback])
    shifts = prior._load(archive / centers, pins[centers])
    plan = pins["editable/freeze/plan.json"]
    panel = transfer._panel()
    if (
        saved["manifest_sha256"] != conformers._MANIFEST
        or saved["panel"].keys() != panel.keys()
        or positions["selection_sha256"] != plan
        or shifts["selection_sha256"] != plan
        or shifts["results_sha256"] != pins[readback]
        or set(positions["files"]) != set(tilt._ARMS)
        or set(shifts["minimum"]) != set(tilt._ARMS)
    ):
        raise ValueError("Unpaired CDK2 archives")
    freeze = archive / "editable/freeze"
    records = tilt._preflight(freeze, plan)
    proteins = {
        pdb: prior._read_length(data[pdb]["coordinates"], "coordinates")
        for pdb in ("1HCK", "1HCL")
    }
    disk = cdk._checked(study / "prepared/disk.json", source["prepared/disk.json"])
    evaluator = PoseEvaluator(phmt.io.load_json(disk))
    for arm, rows in records.items():
        results = positions["files"][arm]
        bounds = shifts["minimum"][arm]
        if rows.keys() != results.keys() or rows.keys() != bounds.keys():
            raise ValueError("Incomplete CDK2 panel")
    for code in dict.fromkeys((*first, *panel)):
        pdb = panel[code][0]
        for arm in records:
            fit = saved["panel"][code]
            row = positions["files"][arm][code]
            if (
                fit["reference"] != pdb
                or row["reference"] != pdb
                or fit["prepared_file"] != data[code]["prepared"]["file"]
            ):
                raise ValueError(f"Changed reference or ligand for {code}")
            name = f"editable/freeze/{arm}/{code}.h5msm"
            system = msm.h5msm.read(cdk._checked(archive / name, pins[name]))
            yield (
                arm,
                code,
                dict(
                    system=system,
                    schedule=data[code]["placement"],
                    row=row,
                    fit=fit,
                    shifts=shifts["minimum"][arm][code],
                    proteins=proteins,
                    evaluator=evaluator,
                ),
            )


def _diagnose(study, diagnostic, archive):
    files = {arm: {} for arm in tilt._ARMS}
    for arm, code, inputs in _cases(study, diagnostic, archive):
        files[arm][code] = _compound(**inputs)
    return {
        "transfer_manifest": conformers._MANIFEST,
        "fit_manifest": fixed._FITS,
        "tilt_manifest": _TILT,
        "cutoff": cdk._record(fixed._CUTOFF, "rmsd"),
        "clearance": cdk._record(fixed._CLEARANCE, "minimum"),
        "files": files,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("study", "diagnostic", "archive", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        ackredit.session("CDK2 fixed ring centers"),
        ackredit.capture("turns and clearance") as capture,
        phmt.attribution(),
    ):
        result = _diagnose(args.study, args.diagnostic, args.archive)
        cdk._write(args.output / "results.json", result)
        with ackredit.scope("devtools.compare_cdk2_turns"):
            for operation in (
                "get_least_squares_plane",
                "get_rotation_matrix_from_axis_angle",
            ):
                tilt._credit_molsysmt("structure." + operation)
            if any(
                row["screen"] is not None
                for files in result["files"].values()
                for row in files.values()
            ):
                tilt._credit_molsysmt("structure.get_distances")
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
