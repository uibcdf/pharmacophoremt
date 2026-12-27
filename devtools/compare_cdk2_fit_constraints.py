"""Check the original ATP disk and both CDK2 proteins at the 224 free fits.

Use the two verified archives in devguide/pose_inspection_plan.md. Coordinates
and distances in the numerical steps are in angstroms. The fitted coordinates
depend on the reference ligand and never enter generation or inspection.
"""

import argparse
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools import compare_cdk2_conformers as conformers
from devtools import compare_cdk2_transfer as transfer
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from pharmacophoremt.screening import PoseEvaluator

_FITS = "9c13860d35eafcd83ed464e737b9b0b434d07dbc4e758ef3df7a427a3a476538"
_CUTOFF = 2.0
_CLEARANCE = 1.2


def _pins(root, digest):
    manifest = cdk._checked(root / "SHA256SUMS", digest)
    return {
        name: pin
        for pin, name in (
            s.split(maxsplit=1) for s in manifest.read_text().splitlines()
        )
    }


def _reconstruct(bases, target, permutations):
    """Fit on mapped heavy atoms, moving all atoms in their original order."""
    count = len(target)
    heavy = list(range(count))
    if not permutations or any(sorted(p) != heavy for p in permutations):
        raise ValueError("Invalid heavy-atom correspondence")
    # Entry j of p is the probe index corresponding to reference index j.
    # Reorder only the target, leaving the probe and all its hydrogens intact.
    fits = []
    for p in permutations:
        fitted = msm.structure.least_rmsd_fit(
            cdk._angstrom(bases),
            selection_fit=heavy,
            reference_molecular_system=cdk._angstrom(target[np.argsort(p)][None]),
            reference_selection_fit=heavy,
            num_threads=1,
        )
        fits.append(cdk._values(fitted))
    return np.stack(fits, axis=1).reshape(-1, *bases.shape[1:])


def _errors(xyz, target, permutations, expected):
    """Recheck each fit, then compare all mappings without moving that pose."""
    n = len(permutations)
    if expected.shape != (conformers._N, n) or len(xyz) != expected.size:
        raise ValueError("Incomplete panel of free fits")
    errors = np.column_stack(
        [
            np.linalg.norm(xyz[:, p] - target, axis=(1, 2)) / np.sqrt(len(target))
            for p in permutations
        ]
    )
    mapped = errors[np.arange(len(xyz)), np.arange(len(xyz)) % n]
    if not np.isfinite(errors).all() or not np.allclose(
        mapped, expected.ravel(), atol=conformers._ATOL, rtol=0
    ):
        raise ValueError("Changed mapped fit error")
    return mapped, errors.min(axis=1), errors.argmin(axis=1)


def _protein(xyz, protein, disk, close):
    """Keep the nearest pair and the veto, even if the disk or RMSD fails."""
    distances = cdk._distances(xyz, protein)
    if (
        distances.shape != (*xyz.shape[:2], len(protein))
        or not np.isfinite(distances).all()
    ):
        raise ValueError("Incomplete protein measurements")
    nearest = distances.reshape(len(xyz), -1).argmin(axis=1)
    ligand, receptor = np.divmod(nearest, len(protein))
    minimum = distances[np.arange(len(xyz)), ligand, receptor]
    clear = minimum >= _CLEARANCE
    return {
        "minimum": cdk._record(minimum, "minimum"),
        "ligand_atom_indices": ligand.tolist(),
        "protein_atom_indices": receptor.tolist(),
        "clear": clear.tolist(),
        "accepted": (clear & disk & close).tolist(),
    }


def _screen(system, xyz, n_maps, evaluator):
    """Use the archived topology and a new structure index per fitted mapping."""
    indices = np.repeat(np.arange(conformers._N), n_maps).tolist()
    return _screen_indices(system, xyz, indices, evaluator)


def _screen_indices(system, xyz, indices, evaluator):
    """Test fitted positions in the supplied order, preserving the source series."""
    if not len(indices) or len(xyz) != len(indices):
        raise ValueError("Expected one fitted position per selected structure")
    series = msm.extract(system, structure_indices=indices)
    msm.set(series, coordinates=cdk._angstrom(xyz))
    msm.set(series, structure_id=list(map(str, range(len(indices)))))
    coordinates = cdk._values(msm.get(series, coordinates=True))
    if not np.allclose(coordinates, xyz, atol=conformers._ATOL, rtol=0):
        raise ValueError("Changed fitted coordinates")
    assignments = []
    for i in range(len(indices)):
        result = evaluator.evaluate(series, structure_index=i, pose_id=i)
        status = result["status"]
        if status not in {"matched", "not_matched"} or len(
            result["assignments"]
        ) != int(status == "matched"):
            raise ValueError("Incomplete disk evaluation")
        assignments.append(result["assignments"][0] if status == "matched" else None)
    return coordinates, assignments


def _compound(system, target, saved, proteins, evaluator):
    permutations = saved["permutations"]
    expected = prior._read_length(saved["fit_errors"], "rmsd")
    heavy = msm.select(system, selection='atom_type != "H"')
    if list(heavy) != list(range(len(target))) or list(
        msm.get(system, structure_id=True)
    ) != list(map(str, range(cdk._COUNT))):
        raise ValueError("Unexpected heavy atom or structure order")
    bases = cdk._values(msm.get(system, coordinates=True))[: conformers._N]
    xyz = _reconstruct(bases, target, permutations)
    xyz, assignments = _screen(system, xyz, len(permutations), evaluator)
    mapped, symmetry, best = _errors(xyz, target, permutations, expected)
    close = symmetry <= _CUTOFF
    disk = np.array([a is not None for a in assignments])
    return {
        "reference": saved["reference"],
        "permutations": permutations,
        "coordinates": cdk._record(xyz, "coordinates"),
        "mapped": cdk._record(mapped, "rmsd"),
        "symmetry": cdk._record(symmetry, "rmsd"),
        "best_mapping": best.tolist(),
        "close": close.tolist(),
        "assignments": assignments,
        "proteins": {
            pdb: _protein(xyz[:, heavy], protein, disk, close)
            for pdb, protein in proteins.items()
        },
    }


def _diagnose(study, diagnostic):
    source = _pins(study, conformers._MANIFEST)
    fits = _pins(diagnostic, _FITS)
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
    disk = cdk._checked(study / "prepared/disk.json", source["prepared/disk.json"])
    evaluator = PoseEvaluator(phmt.io.load_json(disk))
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
        name = "prepared/" + fit["prepared_file"]
        system = msm.h5msm.read(cdk._checked(study / name, source[name]))
        target = prior._read_length(ref["aligned_coordinates"], "coordinates")
        rows[code] = _compound(system, target, fit, proteins, evaluator)
    if sum(len(row["assignments"]) for row in rows.values()) != 224:
        raise ValueError("Incomplete CDK2 fit comparison")
    return {
        "transfer_manifest": conformers._MANIFEST,
        "fit_manifest": _FITS,
        "cutoff": cdk._record(_CUTOFF, "rmsd"),
        "clearance": cdk._record(_CLEARANCE, "minimum"),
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
        ackredit.session("CDK2 free fit constraints"),
        ackredit.capture("disk and protein") as capture,
        phmt.attribution(),
    ):
        results = _diagnose(args.study, args.diagnostic)
        cdk._write(args.output / "results.json", results)
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
