"""Diagnose the second CDK2 panel's geometric limits after inspection.

Use the pinned transfer archive as input. Only the diagnostic fits the
ligand. All recovered poses and errors are from the original readback.
"""

import argparse
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
import rdkit
from rdkit import Chem

from devtools import compare_cdk2_placement as placement
from devtools import compare_cdk2_transfer as transfer
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk

_MANIFEST = "c99a0b3e49716de1022b6e522a22afb14d162bcb4f5c4e2b09a31b60453a2fdd"
_N = 4
_ATOL = 1e-8  # angstrom


def _fit_errors(positions, target):
    """Fit each ordered atom list to one target with a proper rigid motion, in Å."""
    fitted = msm.structure.least_rmsd_fit(
        cdk._angstrom(positions),
        selection_fit="all",
        reference_molecular_system=cdk._angstrom(target[None]),
        reference_selection_fit="all",
        num_threads=1,
    )
    return np.linalg.norm(cdk._values(fitted) - target, axis=(1, 2)) / np.sqrt(
        len(target)
    )


def _check_assignment(bases, placements):
    """Use all atoms, including H, with fixed atom order and no symmetry exchanges."""
    if bases.shape[0] != _N or placements.shape != (
        1 + len(placement._ARMS),
        cdk._COUNT,
        *bases.shape[1:],
    ):
        raise ValueError("Incomplete conformer assignment")
    errors = [
        _fit_errors(placements[:, i::_N].reshape(-1, *base.shape), base)
        for i, base in enumerate(bases)
    ]
    maximum = float(np.max(errors))
    if not np.isfinite(maximum) or maximum > _ATOL:
        raise ValueError("Changed internal geometry or conformer order")
    return cdk._record(maximum, "rmsd")


def _bounds(heavy, bases, reference):
    """Try every graph automorphism for each of the four starting conformers."""
    if reference.shape != (heavy.GetNumAtoms(), 3) or bases.shape != (
        _N,
        *reference.shape,
    ):
        raise ValueError("Incomplete reference or starting conformers")
    maps = heavy.GetSubstructMatches(heavy, uniquify=False, maxMatches=1000)
    if not 0 < len(maps) < 1000:
        raise ValueError("Incomplete graph symmetry enumeration")
    # The atom at position j in the permuted probe maps to target atom j.
    # Inverse permutations give the same set over all automorphisms.
    probes = bases[:, np.asarray(maps)]
    errors = _fit_errors(probes.reshape(-1, *reference.shape), reference)
    return maps, errors.reshape(_N, len(maps))


def _observed(record, bounds):
    errors = prior._read_length(record["rmsds"], "rmsd")
    if errors.shape != (cdk._COUNT,) or not np.isfinite(errors).all():
        raise ValueError("Incomplete placement errors")
    if np.any(errors.reshape(-1, _N) + _ATOL < bounds):
        raise ValueError("Placement error smaller than the free fit")
    indices = np.argmin(errors.reshape(-1, _N), axis=0) * _N + np.arange(_N)
    return {
        "best_indices": indices.tolist(),
        "best": cdk._record(errors[indices], "rmsd"),
        "hits": (errors.reshape(-1, _N) <= 2.0).sum(axis=0).tolist(),
    }


def _diagnose(root):
    manifest = cdk._checked(root / "SHA256SUMS", _MANIFEST)
    pins = {
        name: digest
        for digest, name in (
            line.split(maxsplit=1) for line in manifest.read_text().splitlines()
        )
    }

    def read_system(name):
        system = msm.h5msm.read(cdk._checked(root / name, pins[name]))
        if list(msm.get(system, structure_id=True)) != list(
            map(str, range(cdk._COUNT))
        ):
            raise ValueError(f"Unexpected structure order in {name}")
        return system, cdk._values(msm.get(system, coordinates=True))

    results = prior._load(root / "readback/results.json", pins["readback/results.json"])
    diagnostics = prior._load(
        root / "prepared/diagnostics.json", pins["prepared/diagnostics.json"]
    )
    reports = {}
    for code, (pdb, _, _) in transfer._panel().items():
        meta = diagnostics[code]["prepared"]
        system, raw = read_system("prepared/" + meta["file"])
        mol = msm.convert(system, to_form="rdkit.Mol", structure_indices=0)
        heavy = Chem.RemoveHs(mol)
        n = heavy.GetNumAtoms()
        if (
            meta["embedded_conformer_count"] != _N
            or Chem.MolToInchiKey(heavy) != meta["inchikey"]
            or [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum() > 1]
            != list(range(n))
        ):
            raise ValueError(f"Unexpected starting graph for {code}")
        bases = raw[:_N]
        poses = [raw]
        refs = {}
        for arm in placement._ARMS:
            _, xyz = read_system(f"freeze/{arm}/{code}.h5msm")
            poses.append(xyz)
            refs[arm] = results["files"][arm][code]
        maximum = _check_assignment(bases, np.stack(poses))
        target = refs["original"]["aligned_coordinates"]
        if any(
            row["reference"] != pdb or row["aligned_coordinates"] != target
            for row in refs.values()
        ):
            raise ValueError(f"Changed crystal reference for {code}")
        maps, errors = _bounds(
            heavy, bases[:, :n], prior._read_length(target, "coordinates")
        )
        bounds = errors.min(axis=1)
        reports[code] = {
            "reference": pdb,
            "prepared_file": meta["file"],
            "max_assignment_error": maximum,
            "permutations": maps,
            "fit_errors": cdk._record(errors, "rmsd"),
            "lower_bounds": cdk._record(bounds, "rmsd"),
            "compatible": np.flatnonzero(bounds <= 2.0).tolist(),
            "observations": {arm: _observed(row, bounds) for arm, row in refs.items()},
        }
    return {
        "manifest_sha256": _MANIFEST,
        "cutoff": cdk._record(2.0, "rmsd"),
        "panel": reports,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        ackredit.session("CDK2 conformer diagnostic"),
        ackredit.capture("free fit") as capture,
        ackredit.scope("devtools.compare_cdk2_conformers"),
    ):
        results = _diagnose(args.study)
        for name, version, operation in (
            ("rdkit", rdkit.__version__, "GetSubstructMatches"),
            ("molsysmt", msm.__version__, "least_rmsd_fit"),
        ):
            key = f"pharmacophoremt:comparison:software:{name}:{version}"
            metadata = (
                dict(
                    title="RDKit: Open-source cheminformatics",
                    url="https://www.rdkit.org",
                )
                if name == "rdkit"
                else dict(title="MolSysMT")
            )
            ackredit.register_item(id=key, type="software", version=version, **metadata)
            ackredit.track_item(
                key, roles=["executed_software"], context={"operation": operation}
            )
    cdk._write(args.output / "results.json", results)
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
