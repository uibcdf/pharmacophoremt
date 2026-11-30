"""Audit independent indole binding and compare the deposited F helices."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import gemmi
import molsysmt as msm
import numpy as np
from molsysmt import pyunitwizard as puw
from rdkit import Chem, rdBase

_REFERENCE_STATES = {"closed": "4W52", "intermediate": "4W57", "open": "4W59"}
_INDOLE_COMPLEXES = ("9R4G", "9R4H", "185L")
_INDOLE_STUDY_DOI = "10.1038/s42004-025-01784-9"
_SERIAL_PREPRINT_DOI = "10.64898/2026.03.26.714466"
_INDOLE_INCHI_KEY = "SIKJAQJRHWYJAI-UHFFFAOYSA-N"
_PROTEIN = 'chain_id == "A" and group_type == "amino acid"'
_F_HELIX = tuple(range(107, 116))
_CPU = {"num_threads": 1, "parallel": False, "use_gpu": False}

_WORKBOOK_SHA256 = "f5cdf20aa5065136e3f66292546f312b6f56ca37b4761685aa687e0c4d513cfb"
_ASSAY_SHA256 = "526c63254375a75b06472a8fd745b70789e528426544e25a45cc86fe5f37486b"
_POSITIVE_EXPANSION_SHA256 = (
    "635e1bc458175c622869cb78fe072bbbd593a1af9207e1000712048e0133aab5"
)
_INDOLE_CCD_SHA256 = "e40e1c1b797a76646eaf3f357f78b51b121ba490c09bbf9c9975ea29840ffc67"
_HOLDINGS_SHA256 = "0c71b44be5c5c87b64731bb08e5e148c6c928906f2c2ce4216d78916c12d98c3"


def _checked_json(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    return json.loads(data)


def _indole_identity(path, workbook, assay, expansion):
    data = path.read_bytes()
    if sha256(data).hexdigest() != _INDOLE_CCD_SHA256:
        raise ValueError("Unexpected checksum for the archived indole CCD")
    block = gemmi.cif.read_string(data.decode("utf-8")).sole_block()
    descriptors = {
        (kind, program): descriptor
        for kind, program, descriptor in (
            tuple(map(gemmi.cif.as_string, row))
            for row in block.find(
                "_pdbx_chem_comp_descriptor.", ["type", "program", "descriptor"]
            )
        )
    }
    molecule = Chem.MolFromSmiles(descriptors["SMILES_CANONICAL", "OpenEye OEToolkits"])
    if (
        Chem.MolToInchiKey(molecule) != _INDOLE_INCHI_KEY
        or descriptors["InChIKey", "InChI"] != _INDOLE_INCHI_KEY
    ):
        raise ValueError("The indole CCD descriptors identify different structures")
    smiles = Chem.MolToSmiles(molecule)
    (historical,) = [
        row for row in workbook["rows"] if row["canonical_isomeric_smiles"] == smiles
    ]
    if (
        historical["source_label"] != "binder"
        or historical["source_cells"]["F"] != "185L"
    ):
        raise ValueError(
            "The workbook entry does not link indole to the historical evidence"
        )
    earlier_pool = [
        *(row["workbook_smiles"] for row in assay["anchors"]),
        *(
            row["canonical_isomeric_smiles"]
            for row in expansion["verified_binders"]
            if not row["reserve_reasons"]
        ),
    ]
    if any(
        Chem.MolToInchiKey(Chem.MolFromSmiles(candidate)) == _INDOLE_INCHI_KEY
        for candidate in earlier_pool
    ):
        raise ValueError("Indole is already in the proposed assay pool")
    return {
        "ccd_id": "IND",
        "ccd_url": "https://files.rcsb.org/ligands/download/IND.cif",
        "ccd_sha256": _INDOLE_CCD_SHA256,
        "canonical_isomeric_smiles": smiles,
        "inchi_key": _INDOLE_INCHI_KEY,
        "label": "binder",
        "workbook_row": historical["worksheet_row"],
        "earlier_assay_rows_with_indole_core": [
            row["worksheet_row"]
            for row in assay["anchors"]
            if Chem.MolFromSmiles(row["workbook_smiles"]).HasSubstructMatch(molecule)
        ],
    }


def _load_structure(path):
    data = path.read_bytes()
    block = gemmi.cif.read_string(data.decode("utf-8")).sole_block()
    pdb_id = path.stem
    citation = block.find_value("_citation.pdbx_database_id_DOI")
    if block.find_value("_entry.id") != pdb_id:
        raise ValueError(f"Expected PDB accession {pdb_id}")
    if pdb_id.startswith("9R4") and citation != _INDOLE_STUDY_DOI:
        raise ValueError(f"Unexpected study recorded in {pdb_id}")
    ligand_residues = {
        (chain, number)
        for code, chain, number in block.find(
            "_atom_site.", ["label_comp_id", "auth_asym_id", "auth_seq_id"]
        )
        if code == "IND"
    }
    if len(ligand_residues) != int(pdb_id in _INDOLE_COMPLEXES):
        raise ValueError(f"Unexpected modeled indole count in {pdb_id}")

    system = msm.convert(path, to_form="molsysmt.MolSys")
    if msm.get(system, n_structures=True) != 1:
        raise ValueError(f"{pdb_id} must contain a single deposited model")
    msm.build.solve_atoms_with_alternate_location(
        system, selection=_PROTEIN, location_id="A"
    )
    return system, {
        "source_url": f"https://files.rcsb.org/download/{pdb_id}.cif",
        "sha256": sha256(data).hexdigest(),
        "primary_doi_in_mmcif": citation,
        "indole_residues": sorted(ligand_residues),
    }


def _alpha_carbons(system):
    atoms = msm.select(system, selection=f'{_PROTEIN} and atom_name == "CA"')
    numbers, names = msm.get(
        system, element="atom", selection=atoms, group_id=True, group_name=True
    )
    if len(set(numbers)) != len(atoms):
        raise ValueError("Expected unique C-alpha residue numbers in chain A")
    return {
        (int(number), name): int(atom)
        for number, name, atom in zip(numbers, names, atoms, strict=True)
    }


def _measure(archive):
    accessions = ("9R4F", *_INDOLE_COMPLEXES, *_REFERENCE_STATES.values())
    systems, sources = {}, {}
    for pdb_id in accessions:
        systems[pdb_id], sources[pdb_id] = _load_structure(archive / f"{pdb_id}.cif")
    mappings = {pdb_id: _alpha_carbons(system) for pdb_id, system in systems.items()}
    common = sorted(set.intersection(*(set(mapping) for mapping in mappings.values())))
    helix = [key for key in common if key[0] in _F_HELIX]
    core = [key for key in common if key[0] not in _F_HELIX]
    pocket = [(99, "ALA"), (102, "MET"), (112, "ALA")]
    if [key[0] for key in helix] != list(_F_HELIX) or not set(pocket).issubset(common):
        raise ValueError("Expected the shared L99A pocket and F-helix residues 107–115")

    core_atoms = {
        pdb_id: [mapping[key] for key in core] for pdb_id, mapping in mappings.items()
    }
    helix_atoms = {
        pdb_id: [mapping[key] for key in helix] for pdb_id, mapping in mappings.items()
    }
    aligned = {
        pdb_id: msm.structure.least_rmsd_fit(
            system,
            selection_fit=core_atoms[pdb_id],
            reference_molecular_system=systems["4W52"],
            reference_selection_fit=core_atoms["4W52"],
            precision="double",
            **_CPU,
        )
        for pdb_id, system in systems.items()
    }

    for pdb_id, system in aligned.items():
        rmsds = {}
        for state, reference in {"matched_apo": "9R4F", **_REFERENCE_STATES}.items():
            rmsd = msm.structure.get_rmsd(
                system,
                selection=helix_atoms[pdb_id],
                reference_molecular_system=aligned[reference],
                reference_selection=helix_atoms[reference],
                **_CPU,
            )[0]
            rmsds[state] = round(float(puw.get_value(rmsd, to_unit="angstrom")), 6)
        coordinates = msm.get(
            systems[pdb_id],
            element="atom",
            selection=[mappings[pdb_id][pocket[0]], mappings[pdb_id][pocket[2]]],
            coordinates=True,
        )
        ca99, ca112 = puw.get_value(coordinates, to_unit="angstrom")[0]
        sources[pdb_id].update(
            ala99_ala112_ca_distance_angstrom=round(
                float(np.linalg.norm(ca99 - ca112)), 6
            ),
            f_helix_ca_rmsd_angstrom=rmsds,
            closest_f_helix_reference=min(_REFERENCE_STATES, key=rmsds.__getitem__),
        )
    return len(core), sources


def _serial_study_holdings(path):
    holdings = _checked_json(path, _HOLDINGS_SHA256)
    states = {}
    for record in holdings:
        pdb_id = record["pdb_id"]
        reply = record["reply"]
        if record["http_status"] != 200 or reply["rcsb_id"] != pdb_id:
            raise ValueError(f"Missing individual holdings response for {pdb_id}")
        states[pdb_id] = reply["rcsb_repository_holdings_combined"]["status_code"]
    return {
        "preprint_doi": _SERIAL_PREPRINT_DOI,
        "holdings_date": "2026-11-29",
        "holdings_sha256": _HOLDINGS_SHA256,
        "reported_states": states,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("assay_panel", type=Path)
    parser.add_argument("positive_expansion", type=Path)
    args = parser.parse_args()

    workbook = _checked_json(args.workbook, _WORKBOOK_SHA256)
    assay = _checked_json(args.assay_panel, _ASSAY_SHA256)
    expansion = _checked_json(args.positive_expansion, _POSITIVE_EXPANSION_SHA256)
    ligand = _indole_identity(args.archive / "IND.ccd.cif", workbook, assay, expansion)
    serial_holdings = _serial_study_holdings(
        args.archive / "individual-29N-status.json"
    )
    core_count, structures = _measure(args.archive)
    result = {
        "study_doi": _INDOLE_STUDY_DOI,
        "ligand": ligand,
        "geometry_references": _REFERENCE_STATES,
        "fit_reference": "4W52",
        "chain_id": "A",
        "alternate_location_id": "A",
        "core_ca_count": core_count,
        "f_helix_residue_ids": _F_HELIX,
        "structures": structures,
        "serial_preprint_holdings": serial_holdings,
        "candidate_pool_label_counts": {
            **expansion["candidate_pool_label_counts"],
            "binder": expansion["candidate_pool_label_counts"]["binder"] + 1,
        },
        "workbook_sha256": _WORKBOOK_SHA256,
        "assay_panel_sha256": _ASSAY_SHA256,
        "positive_expansion_sha256": _POSITIVE_EXPANSION_SHA256,
        "molsysmt": msm.__version__,
        "rdkit": rdBase.rdkitVersion,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
