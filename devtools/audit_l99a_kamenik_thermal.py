"""Verify Kamenik's remaining thermal ligand drawings and review series overlap."""

import argparse
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from rdkit import Chem, rdBase

from devtools.plan_l99a_held_out import _load, series_key

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide/evidence"
_SOURCE_PDF = "https://files.docking.org/bkslab/publications/kamenik_2021.pdf"
_SOURCE_PDF_SHA256 = "660fb7e6a19926d98581d163ecd7cb5efada17bb7454d883d1403cf58339f7ce"
_PUBCHEM_URL = (
    "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/"
    "519073,19089,252325,6424797/property/InChIKey,SMILES,MolecularFormula,IUPACName/JSON"
)
_PUBCHEM_SHA256 = "53db3e26b60415bf01d760e6605e07c2a97093bd5894aeeba1b51c12775d5fb6"
_PROTOCOL_SHA256 = "0a7aa855818d01bab242926f87787962a75e6e65e03d9254ad2dbb954f946199"
_INTAKE_SHA256 = "3ed331f6911692f393605fff7b3895805564069542e0242abdaaeeb1e6149698"

# Transcribe the structures from Table 1 before checking the PubChem graphs.
# The last two columns record the table and the approximate Figure 3 values.
_THERMAL_ROWS = (
    (6, "ZINC02512480", "CCCc1ccsc1", 519073, 2.0, 2.0),
    (7, "ZINC01574322", "COCCc1ccccc1", 19089, 5.5, 1.0),
    (8, "ZINC01692469", "C/C=C/c1ccccc1", 252325, 1.0, 5.5),
    (15, "ZINC33947720", "Cn1cccc1Cc1cccn1C", 6424797, 1.4, 1.4),
)


def audit(source_pdf, pubchem_properties, workbook_path):
    if sha256(source_pdf.read_bytes()).hexdigest() != _SOURCE_PDF_SHA256:
        raise ValueError(f"Unexpected SHA-256 for {source_pdf}")
    pubchem = _load(pubchem_properties, _PUBCHEM_SHA256)
    compounds_by_cid = {
        row["CID"]: row for row in pubchem["PropertyTable"]["Properties"]
    }
    protocol = _load(
        _EVIDENCE / "receptor_ensemble_l99a_held_out_protocol_20261130.json",
        _PROTOCOL_SHA256,
    )
    intake = _load(
        _EVIDENCE / "receptor_ensemble_l99a_independent_assay_intake_20261201.json",
        _INTAKE_SHA256,
    )
    workbook_sha256 = protocol["source_sha256"]["workbook_ledger"]
    workbook = _load(workbook_path, workbook_sha256)
    workbook_by_key = defaultdict(list)
    for row in workbook["rows"]:
        molecule = Chem.MolFromSmiles(row["canonical_isomeric_smiles"])
        workbook_by_key[Chem.MolToInchiKey(molecule)].append(row["worksheet_row"])

    prior_members = protocol["geometry_controls"] + protocol["compounds"]
    prior_identities = {row["inchikey"] for row in protocol["compounds"]}
    reserved_binders = intake["source_verified_binders"]
    reserved_identities = {row["inchikey"] for row in reserved_binders}
    rows = []
    for number, zinc, smiles, cid, table_shift, figure_shift in _THERMAL_ROWS:
        molecule = Chem.MolFromSmiles(smiles)
        compound = compounds_by_cid[cid]
        pubchem_molecule = Chem.MolFromSmiles(compound["SMILES"])
        canonical = Chem.MolToSmiles(molecule)
        inchikey = Chem.MolToInchiKey(molecule)
        if (
            canonical != Chem.MolToSmiles(pubchem_molecule)
            or inchikey != compound["InChIKey"]
        ):
            raise ValueError(f"Table 1 structure differs from PubChem for {zinc}")
        series = series_key(canonical)
        overlapping_members = [
            row["identity"] for row in prior_members if row["series"] == series
        ]
        overlapping_reserve = [
            row["workbook_row"] for row in reserved_binders if row["series"] == series
        ]
        prior_exact_match = (
            inchikey in prior_identities or inchikey in reserved_identities
        )
        rows.append(
            {
                "table_row": number,
                "zinc_id": zinc,
                "pubchem_cid": cid,
                "canonical_isomeric_smiles": canonical,
                "inchikey": inchikey,
                "label": "binder",
                "table_delta_tm_celsius": table_shift,
                "figure_approx_delta_tm_celsius": figure_shift,
                "numeric_shift_status": "consistent"
                if table_shift == figure_shift
                else "source_conflict",
                "series": series,
                "exact_identity_in_prior_panel_or_reserve": prior_exact_match,
                "exact_workbook_rows": workbook_by_key[inchikey],
                "same_series_prior_members": overlapping_members,
                "same_series_independent_reserve_rows": overlapping_reserve,
                "eligible_for_positive_reserve": not (
                    prior_exact_match or overlapping_members or overlapping_reserve
                ),
            }
        )
    return {
        "schema": "pharmacophoremt.dev.l99a_kamenik_thermal_review@1",
        "assay_doi": "10.1073/pnas.2106195118",
        "source_pdf": _SOURCE_PDF,
        "source_pdf_sha256": _SOURCE_PDF_SHA256,
        "pubchem_properties_url": _PUBCHEM_URL,
        "pubchem_properties_sha256": _PUBCHEM_SHA256,
        "protocol_sha256": _PROTOCOL_SHA256,
        "previous_intake_sha256": _INTAKE_SHA256,
        "workbook_ledger_sha256": workbook_sha256,
        "rdkit_version": rdBase.rdkitVersion,
        "assay": "differential scanning fluorimetry with SYPRO Orange",
        "assay_concentration_micromolar": 100,
        "rows": rows,
        "new_confirmatory_nondetections": 0,
        "confirmatory_poses_evaluated": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_pdf", type=Path)
    parser.add_argument("pubchem_properties", type=Path)
    parser.add_argument("workbook_ledger", type=Path)
    args = parser.parse_args()
    result = audit(args.source_pdf, args.pubchem_properties, args.workbook_ledger)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
