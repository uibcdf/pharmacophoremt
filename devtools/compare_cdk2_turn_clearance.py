"""Check whether another CDK2 turn clears both proteins at once.

Revisit only the close minima that failed at least one clearance.
All numerical lengths are in angstroms, all signed turns in radians.
The crystal is used throughout. The five choices stay frozen.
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
from devtools import compare_cdk2_turns as turns
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.screening import PoseEvaluator

_RESULTS = "26ca5245392a108fbbfe415f50584e45467c4fb69a3c28f06ba70513cceb9365"


def _search(xyz, center, axis, target, maps, protein, *, levels=17):
    """Bisect only arcs that might contain an acceptable joint witness."""
    base = xyz - center
    n = len(target)
    radius = np.linalg.norm(base[:n], axis=1).max()
    # Outside this ball, an atom cannot veto any turn about this center.
    if not np.isfinite(protein).all():
        raise ValueError("Nonfinite protein coordinates")
    nearby = protein[
        np.linalg.norm(protein - center, axis=1)
        <= radius + fixed._CLEARANCE + conformers._ATOL
    ]
    half = np.pi / 16
    angles = np.arange(-15, 16, 2) * half
    tested = 0
    for _ in range(levels):
        if len(angles) > 128:
            break
        tested += len(angles)
        matrices = turns._matrices(np.tile(axis, (len(angles), 1)), angles)
        moved = center + base @ matrices.swapaxes(1, 2)
        rmsd = np.linalg.norm(moved[:, maps] - target, axis=(-2, -1)).min(
            axis=1
        ) / np.sqrt(n)
        if not np.isfinite(rmsd).all():
            raise ValueError("Nonfinite turn errors")
        # The same chord bounds the RMSD change under every permutation
        # and the change in every ligand-protein pair distance.
        slack = 2 * radius * np.sin(half / 2) + conformers._ATOL
        possible = rmsd <= fixed._CUTOFF + slack
        valid = rmsd <= fixed._CUTOFF
        if len(nearby) and possible.any():
            distances = cdk._distances(moved[possible, :n], nearby)
            if not np.isfinite(distances).all():
                raise ValueError("Nonfinite joint clearance")
            nearest = distances.min(axis=(1, 2))
            valid[possible] &= nearest >= fixed._CLEARANCE
            possible[possible] = nearest + slack >= fixed._CLEARANCE
        if valid.any():
            i = np.flatnonzero(valid)[0]
            return {
                "status": "witness",
                "tested": tested,
                "angle": puw.QuantityRecord.from_quantity(
                    puw.quantity(angles[i], "radian"), field="angle", unit="radian"
                ).to_dict(),
                "rmsd": cdk._record(rmsd[i], "rmsd"),
            }, moved[i]
        if not possible.any():
            return {"status": "excluded", "tested": tested}, None
        half /= 2
        angles = (angles[possible, None] + [-half, half]).ravel()
    return {"status": "unresolved", "tested": tested}, None


def _revisit(system, schedule, failed, target, maps, proteins, evaluator):
    centers, axes = turns._planes(system, schedule)
    xyz = cdk._values(msm.get(system, coordinates=True))
    joint = np.concatenate(list(proteins.values()))
    results = {}
    for i in failed:
        row, witness = _search(xyz[i], centers[i, 0], axes[i], target, maps, joint)
        if witness is not None:
            coords, assignments = fixed._screen_indices(
                system, witness[None], [i], evaluator
            )
            if assignments[0] is None:
                raise ValueError("A witness failed the ATP disk")
            passed = np.ones(1, dtype=bool)
            measured = {
                name: fixed._protein(coords[:, : len(target)], protein, passed, passed)
                for name, protein in proteins.items()
            }
            if not all(x["accepted"][0] for x in measured.values()):
                raise ValueError("A witness failed the separate protein checks")
            row.update(
                assignment=assignments[0],
                proteins=measured,
                coordinates=cdk._record(coords[0], "coordinates"),
            )
        results[str(i)] = row
    return results


def _diagnose(study, diagnostic, archive, result):
    previous = prior._load(result, _RESULTS)
    source = fixed._pins(study, conformers._MANIFEST)
    fits = fixed._pins(diagnostic, fixed._FITS)
    pins = fixed._pins(archive, turns._TILT)
    saved = prior._load(
        diagnostic / "editable/results.json", fits["editable/results.json"]
    )
    data = prior._load(
        study / "prepared/diagnostics.json", source["prepared/diagnostics.json"]
    )
    readback = "editable/readback/results.json"
    positions = prior._load(archive / readback, pins[readback])
    proteins = {
        pdb: prior._read_length(data[pdb]["coordinates"], "coordinates")
        for pdb in ("1HCK", "1HCL")
    }
    disk = cdk._checked(study / "prepared/disk.json", source["prepared/disk.json"])
    evaluator = PoseEvaluator(phmt.io.load_json(disk))
    files = {}
    for arm, rows in previous["files"].items():
        files[arm] = {}
        for code, record in rows.items():
            screen = record["screen"]
            if screen is None:
                continue
            failed = [
                i
                for k, i in enumerate(screen["indices"])
                if not all(v["clear"][k] for v in screen["proteins"].values())
            ]
            if failed:
                name = f"editable/freeze/{arm}/{code}.h5msm"
                system = msm.h5msm.read(cdk._checked(archive / name, pins[name]))
                target = positions["files"][arm][code]["aligned_coordinates"]
                files[arm][code] = _revisit(
                    system,
                    data[code]["placement"],
                    failed,
                    prior._read_length(target, "coordinates"),
                    saved["panel"][code]["permutations"],
                    proteins,
                    evaluator,
                )
    return {"minimum_sha256": _RESULTS, "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("study", "diagnostic", "archive", "result", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        ackredit.session("CDK2 alternate turns"),
        ackredit.capture("joint clearance") as capture,
        phmt.attribution(),
    ):
        result = _diagnose(args.study, args.diagnostic, args.archive, args.result)
        cdk._write(args.output / "results.json", result)
        with ackredit.scope("devtools.compare_cdk2_turn_clearance"):
            for operation in (
                "get_least_squares_plane",
                "get_rotation_matrix_from_axis_angle",
                "get_distances",
            ):
                tilt._credit_molsysmt("structure." + operation)
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
