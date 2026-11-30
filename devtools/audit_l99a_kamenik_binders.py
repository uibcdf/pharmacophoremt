"""Verify Kamenik's L99A binder identities and reserve geometry controls."""

import argparse
import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import gemmi
from rdkit import Chem, rdBase

_DOI = "10.1073/pnas.2106195118"
_WORKBOOK_SHA256 = "f5cdf20aa5065136e3f66292546f312b6f56ca37b4761685aa687e0c4d513cfb"
_ASSAY_PANEL_SHA256 = "526c63254375a75b06472a8fd745b70789e528426544e25a45cc86fe5f37486b"
_PUBCHEM_SHA256 = "93419cb66e717bf166e503890fa7d9c3b2b911c8dd14c06d5f9a44202a20eac8"
_SYNONYMS_SHA256 = "e1c8ac68963f291cf52d6cb273c841918df9db6a0e015a8d75521351ceb62743"

# Kamenik et al., Table 1 and Figure 4. State is the dominant X-ray assignment.
_COMPLEXES = (
    (1, "ZINC02548198", "7LOB", "ZNV", "closed"),
    (2, "ZINC00402617", "7LOC", "Y87", "closed"),
    (3, "ZINC00407029", "7LOA", "Y7V", "closed"),
    (4, "ZINC00407030", "7LOD", "Y8D", "closed"),
    (5, "ZINC00404216", "7LX8", "YGV", "intermediate"),
    (9, "ZINC01692476", "7LX9", "YGM", "intermediate"),
    (10, "ZINC02034874", "7LOG", "Y8J", "intermediate"),
    (11, "ZINC02004015", "7LOF", "Y8G", "intermediate"),
    (12, "ZINC01680348", "7LOE", "Y84", "intermediate"),
    (13, "ZINC02027307", "7LXA", "YGS", "intermediate"),
    (16, "ZINC34236890", "7LX7", "YGJ", "open"),
    (17, "ZINC97012132", "7LX6", "YGG", "open"),
    (18, "ZINC39290761", "7LOJ", "Y8M", "open"),
)
_GEOMETRY_RESERVE = {
    "7LOF": "intermediate crystal used in the upstream geometry comparison",
    "7LX7": "open crystal used in the upstream geometry and cavity probe checks",
    "7LX6": "open crystal used in the upstream cavity probe check",
    "7LOJ": "open crystal used in the upstream cavity probe check",
    "7LX9": "acyclic hydrocarbon side chain on benzene, analogous to the Merski series",
    "7LXA": "acyclic hydrocarbon side chain on benzene, analogous to the Merski series",
}
_THERMAL_ONLY_IDENTITIES_PENDING = (6, 7, 8, 15)


def _checked_json(path, expected_sha256):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected_sha256:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    return json.loads(data)


def _cif(path):
    data = path.read_bytes()
    block = gemmi.cif.read_string(data.decode("utf-8")).sole_block()
    return block, sha256(data).hexdigest()


def _value(block, tag):
    return gemmi.cif.as_string(block.find_value(tag))


def _molecule(smiles, expected_key):
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None or Chem.MolToInchiKey(molecule) != expected_key:
        raise ValueError(f"SMILES does not reproduce deposited identity {expected_key}")
    return Chem.MolToSmiles(molecule)


def _deposited_identity(archive, component):
    block, digest = _cif(archive / f"{component}.ccd.cif")
    if _value(block, "_chem_comp.id") != component:
        raise ValueError(f"Unexpected chemical component in {component}.ccd.cif")
    descriptors = {
        (kind, program): descriptor
        for kind, program, descriptor in (
            tuple(map(gemmi.cif.as_string, row))
            for row in block.find(
                "_pdbx_chem_comp_descriptor.", ["type", "program", "descriptor"]
            )
        )
    }
    key = descriptors["InChIKey", "InChI"]
    smiles = _molecule(descriptors["SMILES_CANONICAL", "OpenEye OEToolkits"], key)
    if _molecule(descriptors["SMILES_CANONICAL", "CACTVS"], key) != smiles:
        raise ValueError(f"CCD descriptors differ for {component}")
    return {
        "name": _value(block, "_chem_comp.name"),
        "canonical_isomeric_smiles": smiles,
        "inchi_key": key,
        "ccd_sha256": digest,
        "ccd_url": f"https://files.rcsb.org/ligands/download/{component}.cif",
    }


def _observed_ligand(archive, pdb_id, component):
    block, digest = _cif(archive / f"{pdb_id}.cif")
    mutations = block.find(
        "_struct_ref_seq_dif.", ["mon_id", "db_mon_id", "pdbx_auth_seq_num"]
    )
    if (
        _value(block, "_entry.id") != pdb_id
        or _value(block, "_citation.pdbx_database_id_DOI") != _DOI
        or _value(block, "_exptl.method") != "X-RAY DIFFRACTION"
        or ("ALA", "LEU", "99") not in {tuple(row) for row in mutations}
    ):
        raise ValueError(f"Unexpected source or receptor identity for {pdb_id}")
    modeled = {
        (asym_id, sequence_id)
        for category, identity, asym_id, sequence_id in block.find(
            "_atom_site.",
            ["group_PDB", "label_comp_id", "label_asym_id", "auth_seq_id"],
        )
        if category == "HETATM" and identity == component
    }
    if len(modeled) != 1:
        raise ValueError(f"Expected one modeled instance of {component} in {pdb_id}")
    asym_id, sequence_id = modeled.pop()
    return {
        "pdb_id": pdb_id,
        "ccd_id": component,
        "label_asym_id": asym_id,
        "auth_seq_id": sequence_id,
        "mmcif_sha256": digest,
        "mmcif_url": f"https://files.rcsb.org/download/{pdb_id}.cif",
    }


def _thermal_binder(archive):
    zinc = "ZINC01519708"
    properties = _checked_json(archive / f"{zinc}-pubchem.json", _PUBCHEM_SHA256)
    (compound,) = properties["PropertyTable"]["Properties"]
    synonyms = _checked_json(archive / "12480-synonyms.json", _SYNONYMS_SHA256)
    (identity,) = synonyms["InformationList"]["Information"]
    if (
        compound["CID"] != 12480
        or identity["CID"] != compound["CID"]
        or zinc not in identity["Synonym"]
    ):
        raise ValueError(
            "PubChem does not link the tested ZINC identifier to CID 12480"
        )
    return {
        "table_row": 14,
        "zinc_id": zinc,
        "name": "1-phenylpyrrole",
        "canonical_isomeric_smiles": _molecule(
            compound["SMILES"], compound["InChIKey"]
        ),
        "inchi_key": compound["InChIKey"],
        "evidence": "differential_scanning_fluorimetry",
        "dsf_concentration_micromolar": 100,
        "delta_tm_celsius": 0.92,
        "pubchem_cid": compound["CID"],
        "pubchem_properties_url": (
            "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
            f"{zinc}/property/SMILES,InChIKey/JSON"
        ),
        "pubchem_properties_sha256": _PUBCHEM_SHA256,
        "pubchem_synonyms_url": (
            "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/12480/synonyms/JSON"
        ),
        "pubchem_synonyms_sha256": _SYNONYMS_SHA256,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("workbook", type=Path, help="frozen workbook intake ledger")
    parser.add_argument("assay_panel", type=Path, help="earlier primary assay manifest")
    args = parser.parse_args()

    workbook = _checked_json(args.workbook, _WORKBOOK_SHA256)
    comparison = _checked_json(args.assay_panel, _ASSAY_PANEL_SHA256)
    workbook_by_key = defaultdict(list)
    for row in workbook["rows"]:
        key = Chem.MolToInchiKey(Chem.MolFromSmiles(row["canonical_isomeric_smiles"]))
        workbook_by_key[key].append(row["worksheet_row"])
    assay_labels = {row["worksheet_row"]: row["label"] for row in comparison["anchors"]}
    geometry_controls = set(comparison["reserved_geometry_control_rows"])

    binders = []
    for number, zinc, pdb_id, component, state in _COMPLEXES:
        binders.append(
            {
                "table_row": number,
                "zinc_id": zinc,
                "evidence": "x_ray_crystallography",
                "dominant_cavity_state": state,
                **_observed_ligand(args.archive, pdb_id, component),
                **_deposited_identity(args.archive, component),
            }
        )
    binders.append(_thermal_binder(args.archive))
    if len({row["inchi_key"] for row in binders}) != len(binders):
        raise ValueError("Repeated verified compound in the Kamenik positives")

    for row in binders:
        matches = workbook_by_key[row["inchi_key"]]
        row["matching_workbook_rows"] = matches
        row["matching_assay_rows"] = sorted(assay_labels.keys() & set(matches))
        if any(
            assay_labels[number] != "binder" for number in row["matching_assay_rows"]
        ):
            raise ValueError(f"Conflicting primary assay labels for {row['inchi_key']}")
        reasons = []
        if row.get("pdb_id") in _GEOMETRY_RESERVE:
            reasons.append(_GEOMETRY_RESERVE[row["pdb_id"]])
        if geometry_controls.intersection(matches):
            reasons.append("same identity as a reserved Merski geometry control")
        if row["matching_assay_rows"]:
            reasons.append("identity already included in the primary assay panel")
        row["reserve_reasons"] = reasons

    candidates = [row for row in binders if not row["reserve_reasons"]]
    result = {
        "source_doi": _DOI,
        "workbook_sha256": _WORKBOOK_SHA256,
        "assay_panel_sha256": _ASSAY_PANEL_SHA256,
        "gemmi": gemmi.__version__,
        "rdkit": rdBase.rdkitVersion,
        "verified_binders": sorted(binders, key=lambda row: row["table_row"]),
        "thermal_binder_rows_pending_identity": _THERMAL_ONLY_IDENTITIES_PENDING,
        "candidate_additions_by_evidence": Counter(
            row["evidence"] for row in candidates
        ),
        "candidate_additions_by_cavity_state": Counter(
            row.get("dominant_cavity_state", "unmeasured") for row in candidates
        ),
        "candidate_pool_label_counts": {
            **comparison["label_counts"],
            "binder": comparison["label_counts"]["binder"] + len(candidates),
        },
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
