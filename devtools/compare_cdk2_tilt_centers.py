"""After CDK2 readback, bound each placement's error by translation alone.

Hold the selected ring and orientation fixed. Keep this crystal-guided
diagnostic outside generation, protein clearance and inspection.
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
from devtools import compare_cdk2_tilt as tilt
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk


def _minimum(errors, difference, offsets, radius):
    """Minimize RMSD within the ring center ball. All lengths are in Å."""
    if (
        not np.isfinite(radius)
        or radius <= 0
        or difference.shape != offsets.shape
        or difference.shape != (errors.size, 3)
        or errors.shape != (errors.size,)
        or not np.isfinite(difference).all()
        or not np.isfinite(offsets).all()
        or not np.isfinite(errors).all()
        or np.any(errors < 0)
        or np.any(np.linalg.norm(offsets, axis=1) > radius)
    ):
        raise ValueError("Invalid translation inputs")
    # The centroid contribution is identical for every atom permutation.
    centered = errors**2 - np.sum(difference**2, axis=1)
    if np.any(centered < -1e-10):
        raise ValueError("RMSD smaller than the heavy-atom centroid displacement")
    distance = np.linalg.norm(offsets + difference, axis=1)
    residual = np.maximum(distance - radius, 0.0)
    minimum = np.sqrt(np.maximum(centered, 0.0) + residual**2)
    if np.any(minimum > errors + conformers._ATOL):
        raise ValueError("Translation bound above the measured error")
    return minimum


def _diagnose(root, folder, digest, selection):
    data = prior._load(folder / "readback/results.json", digest)
    if data["selection_sha256"] != selection or set(data["files"]) != set(tilt._ARMS):
        raise ValueError("Unpaired tilt results")
    freeze = folder / "freeze"
    records = tilt._preflight(freeze, selection)
    pins = fixed._pins(root, conformers._MANIFEST)
    prep = prior._load(
        root / "prepared/diagnostics.json", pins["prepared/diagnostics.json"]
    )
    query = phmt.io.load_json(
        cdk._checked(root / "prepared/disk.json", pins["prepared/disk.json"])
    )
    center = cdk._values(query.interaction_sites[0].shape.center)
    results = {}
    for arm, rows in records.items():
        radius = tilt._LIMITS[int(arm in ("wide", "wide_tilt"))]
        files = data["files"][arm]
        if rows.keys() != files.keys():
            raise ValueError("Incomplete tilt results")
        results[arm] = {}
        for code, row in files.items():
            system = msm.h5msm.read(freeze / arm / f"{code}.h5msm")
            centers = placement._centers(system, prep[code]["placement"])
            mean = msm.structure.get_center(
                system, selection='atom_type != "H"', num_threads=1
            )
            target = prior._read_length(row["aligned_coordinates"], "coordinates")
            difference = target.mean(0) - cdk._values(mean).reshape(cdk._COUNT, 3)
            errors = prior._read_length(row["rmsds"], "rmsd")
            lower = _minimum(
                errors, difference, cdk._values(centers)[:, 0] - center, radius
            )
            results[arm][code] = cdk._record(lower, "rmsd")
    return {"results_sha256": digest, "selection_sha256": selection, "minimum": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--digest", required=True)
    parser.add_argument("--selection-digest", required=True)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        ackredit.session("CDK2 tilt translation diagnostic"),
        ackredit.capture("translation bounds") as capture,
        phmt.attribution(),
    ):
        result = _diagnose(args.study, args.folder, args.digest, args.selection_digest)
        cdk._write(args.output / "results.json", result)
        with ackredit.scope("devtools.compare_cdk2_tilt_centers"):
            tilt._credit_molsysmt("structure.get_center")
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
