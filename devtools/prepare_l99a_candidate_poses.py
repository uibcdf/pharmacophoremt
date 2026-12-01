"""Prepare one local pose bundle from the frozen L99A compound panel."""

import argparse
import json
import tempfile
from collections import Counter
from hashlib import sha256
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
import scipy
from molsysmt import pyunitwizard as puw
from rdkit import Chem, rdBase
from rdkit.Chem import rdDistGeom
from scipy.spatial.transform import Rotation

from devtools.l99a_site_placement import (
    POSE_COORDINATE_PRECISION,
    pose_coordinate_digest,
)
from devtools.plan_l99a_held_out import load_confirmatory_panel

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide" / "evidence"
_INPUTS = {
    "assay_anchors": "526c63254375a75b06472a8fd745b70789e528426544e25a45cc86fe5f37486b",
    "positive_expansion": "635e1bc458175c622869cb78fe072bbbd593a1af9207e1000712048e0133aab5",
    "indole_geometry": "15b6901ac1cfe1f1c8f91baefb6da1e871664cf730b4395aa8a861aff11205cd",
}
_SEED = 20261129
_CONFORMERS = 4
_EMBED_ITERATIONS = 100
_PLACEMENTS = 96
_RADIUS_ANGSTROM = 1.5


def _json(value):
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


def _evidence(key):
    name = f"receptor_ensemble_l99a_{key}_20261129.json"
    data = (_EVIDENCE / name).read_bytes()
    if sha256(data).hexdigest() != _INPUTS[key]:
        raise ValueError(f"Unexpected SHA-256 for {name}")
    return json.loads(data)


def _panel():
    assay = _evidence("assay_anchors")
    expansion = _evidence("positive_expansion")
    indole = _evidence("indole_geometry")
    entries = [
        {
            "identity": f"workbook:{r['worksheet_row']}",
            "evidence": "assay_anchors",
            "label": r["label"],
            "smiles": r["primary_smiles"],
        }
        for r in assay["anchors"]
    ]
    entries.extend(
        {
            "identity": r["zinc_id"],
            "evidence": "positive_expansion",
            "label": "binder",
            "smiles": r["canonical_isomeric_smiles"],
        }
        for r in expansion["verified_binders"]
        if not r["reserve_reasons"]
    )
    entries.append(
        {
            "identity": f"workbook:{indole['ligand']['workbook_row']}",
            "evidence": "indole_geometry",
            "label": indole["ligand"]["label"],
            "smiles": indole["ligand"]["canonical_isomeric_smiles"],
        }
    )
    if (
        Counter(row["label"] for row in entries)
        != indole["candidate_pool_label_counts"]
    ):
        raise ValueError("Candidate pool does not match the measured label counts")
    return entries


def _pose_schedule():
    generator = np.random.Generator(np.random.PCG64(_SEED))
    quaternions = generator.standard_normal((_PLACEMENTS, 4))
    orientations = Rotation.from_quat(quaternions)
    directions = generator.standard_normal((_PLACEMENTS, 3))
    directions /= np.linalg.norm(directions, axis=1)[:, None]
    radii = _RADIUS_ANGSTROM * np.cbrt(generator.random(_PLACEMENTS))
    centers = directions * radii[:, None]
    centers[:_CONFORMERS] = 0
    rotations = orientations.as_matrix()
    np.testing.assert_allclose(np.linalg.det(rotations), 1.0, atol=1e-13, rtol=0)
    schedule = _json(
        {
            "quaternions_xyzw": orientations.as_quat().tolist(),
            "centers_angstrom": centers.tolist(),
        }
    )
    return rotations, centers, schedule


def _conformers(molecule, inchikey):
    hash_prefix = sha256(f"{_SEED}:{inchikey}".encode()).digest()[:4]
    seed = 1 + int.from_bytes(hash_prefix, "big") % (2**31 - 2)
    parameters = rdDistGeom.ETKDGv3()
    parameters.randomSeed = seed
    parameters.numThreads = 1
    parameters.maxIterations = _EMBED_ITERATIONS
    parameters.pruneRmsThresh = -1.0
    parameters.enforceChirality = True
    conformers = list(rdDistGeom.EmbedMultipleConfs(molecule, _CONFORMERS, parameters))
    return seed, conformers


def _write_positions(molecule, positions, path):
    posed = Chem.Mol(molecule)
    posed.RemoveAllConformers()
    for index, xyz in enumerate(positions):
        conformer = Chem.Conformer(posed.GetNumAtoms())
        conformer.SetPositions(np.ascontiguousarray(xyz))
        conformer.Set3D(True)
        conformer.SetId(index)
        posed.AddConformer(conformer, assignId=False)
    native = msm.convert(posed, to_form="molsysmt.MolSys")
    msm.convert(native, to_form=str(path))
    saved = msm.convert(path, to_form="molsysmt.MolSys")
    structure_ids = list(msm.get(saved, structure_id=True))
    if structure_ids != [str(index) for index in range(_PLACEMENTS)]:
        raise ValueError(f"Structure order changed in {path.name}")
    reopened = puw.get_value(
        msm.get(saved, element="atom", coordinates=True), to_unit="angstrom"
    )
    np.testing.assert_allclose(reopened, positions, atol=1e-10, rtol=0)
    return saved, reopened


def _prepare(entry, molecule, inchikey, rotations, centers, directory):
    with_hydrogens = Chem.AddHs(molecule)
    seed, conformers = _conformers(with_hydrogens, inchikey)
    row = {
        **entry,
        "inchikey": inchikey,
        "formal_charge": Chem.GetFormalCharge(molecule),
        "conformer_seed": seed,
        "embedded_conformer_count": len(conformers),
    }
    if not conformers:
        return {**row, "status": "embedding_failed", "pose_count": 0}
    heavy = [
        atom.GetIdx() for atom in with_hydrogens.GetAtoms() if atom.GetAtomicNum() > 1
    ]
    bases = np.stack(
        [with_hydrogens.GetConformer(i).GetPositions() for i in conformers]
    )
    bases -= bases[:, heavy, :].mean(axis=1, keepdims=True)
    base_indices = np.arange(_PLACEMENTS) % len(conformers)
    positions = bases[base_indices] @ rotations.transpose(0, 2, 1) + centers[:, None, :]
    path = directory / f"{inchikey}.h5msm"
    saved, reopened = _write_positions(with_hydrogens, positions, path)
    np.testing.assert_allclose(
        reopened[:, heavy].mean(axis=1), centers, atol=1e-10, rtol=0
    )
    bonds = with_hydrogens.GetBonds()
    atom_i = [bond.GetBeginAtomIdx() for bond in bonds]
    atom_j = [bond.GetEndAtomIdx() for bond in bonds]
    expected_bonds = np.linalg.norm(bases[:, atom_i] - bases[:, atom_j], axis=-1)
    observed_bonds = np.linalg.norm(reopened[:, atom_i] - reopened[:, atom_j], axis=-1)
    np.testing.assert_allclose(
        observed_bonds, expected_bonds[base_indices], atol=1e-10, rtol=0
    )
    recovered = msm.convert(saved, to_form="rdkit.Mol", structure_indices=0)
    if Chem.MolToSmiles(Chem.RemoveHs(recovered)) != Chem.MolToSmiles(molecule):
        raise ValueError(
            f"The native snapshot changed the prepared state of {inchikey}"
        )
    return {
        **row,
        "status": "prepared",
        "pose_count": _PLACEMENTS,
        "atom_count": msm.get(saved, n_atoms=True),
        "file": path.name,
        "coordinates_sha256": pose_coordinate_digest(reopened),
    }


def _run(directory, panel, evidence_hashes):
    rotations, centers, schedule = _pose_schedule()
    with (
        ackredit.session("L99A candidate pose preparation"),
        ackredit.capture("prepared poses") as capture,
        ackredit.scope("prepare_l99a_candidate_poses"),
    ):
        rows = []
        identities = set()
        for entry in panel:
            molecule = Chem.MolFromSmiles(entry["smiles"])
            if molecule is None:
                raise ValueError(f"Invalid state for {entry['identity']}")
            inchikey = Chem.MolToInchiKey(molecule)
            if not inchikey or inchikey in identities:
                raise ValueError(
                    f"Missing or repeated identity for {entry['identity']}"
                )
            identities.add(inchikey)
            rows.append(
                _prepare(entry, molecule, inchikey, rotations, centers, directory)
            )
        for software, tag, version, url in (
            ("RDKit", "rdkit", rdBase.rdkitVersion, "https://www.rdkit.org/"),
            ("SciPy", "scipy", scipy.__version__, "https://scipy.org/"),
            ("NumPy", "numpy", np.__version__, "https://numpy.org/"),
            (
                "MolSysMT",
                "molsysmt",
                msm.__version__,
                "https://doi.org/10.5281/zenodo.1298752",
            ),
        ):
            item_id = f"software:{tag}:{version}"
            ackredit.register_item(
                id=item_id, type="software", title=software, version=version, url=url
            )
            ackredit.track_item(item_id, roles=["executed_software"])
    (directory / "attribution.json").write_text(
        capture.attribution.to_json(), encoding="utf-8"
    )
    (directory / "schedule.json").write_text(schedule, encoding="utf-8")
    receipt = {
        "evidence_inputs_sha256": evidence_hashes,
        "coordinate_system": "site-relative Cartesian, origin at the future common site anchor",
        "coordinate_units": "angstrom",
        "placement_seed": _SEED,
        "placement_radius_angstrom": _RADIUS_ANGSTROM,
        "planned_placements_per_compound": _PLACEMENTS,
        "requested_conformers_per_compound": _CONFORMERS,
        "embedding_method": "ETKDGv3",
        "embedding_iterations_per_conformer": _EMBED_ITERATIONS,
        "schedule_sha256": sha256(schedule.encode()).hexdigest(),
        "coordinate_digest_decimal_places": POSE_COORDINATE_PRECISION,
        "pose_assignment": "structure_index modulo embedded_conformer_count",
        "molsysmt": msm.__version__,
        "rdkit": rdBase.rdkitVersion,
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "status_counts": Counter(row["status"] for row in rows),
        "pose_count": sum(row["pose_count"] for row in rows),
        "compounds": rows,
    }
    (directory / "receipt.json").write_text(_json(receipt), encoding="utf-8")
    checksums = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in sorted(directory.iterdir())
    }
    (directory / "files.json").write_text(_json(checksums), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output", type=Path, help="new bundle directory with an existing parent"
    )
    parser.add_argument(
        "--panel", type=Path, help="reviewed L99A confirmatory manifest"
    )
    parser.add_argument("--panel-sha256", help="expected manifest SHA-256")
    options = parser.parse_args()
    if (options.panel is None) != (options.panel_sha256 is None):
        parser.error("--panel and --panel-sha256 must be supplied together")
    output = options.output
    if output.exists():
        parser.error(f"Output already exists: {output}")
    if options.panel is None:
        panel, evidence_hashes = _panel(), _INPUTS
    else:
        from devtools.analyze_l99a_screen import load_protocol

        protocol, protocol_digest = load_protocol()
        try:
            panel = load_confirmatory_panel(
                options.panel, options.panel_sha256, protocol
            )
        except (OSError, ValueError) as error:
            parser.error(str(error))
        evidence_hashes = {
            "confirmatory_panel": options.panel_sha256,
            "prior_protocol": protocol_digest,
        }
    with tempfile.TemporaryDirectory(
        dir=output.parent, prefix=".l99a-poses-"
    ) as scratch:
        stage = Path(scratch) / "bundle"
        stage.mkdir()
        _run(stage, panel, evidence_hashes)
        stage.rename(output)


if __name__ == "__main__":
    main()
