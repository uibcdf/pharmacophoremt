"""Check Graves's L99A nondetection evidence against the independent intake."""

import argparse
import json
from pathlib import Path

from rdkit import Chem, rdBase

from devtools.plan_l99a_held_out import _load, series_key
from devtools.verify_l99a_assay_anchors import (
    _GRAVES_COMPOUNDS,
    _GRAVES_SUPPLEMENT_SHA256,
    _read_checked,
)

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide/evidence"
_ARTICLE_SHA256 = "775a07d728610e0f1aa100efe70029031502d2471a0e132372e1fe4884d2cfdc"
_PROTOCOL_SHA256 = "0a7aa855818d01bab242926f87787962a75e6e65e03d9254ad2dbb954f946199"
_INTAKE_SHA256 = "3ed331f6911692f393605fff7b3895805564069542e0242abdaaeeb1e6149698"

# Workbook row, Graves Table S4 item, and independently transcribed structure.
# The three bridged comparisons below review connectivity from the drawings.
_HISTORICAL = (
    (82, 2, "ClC(Cl)Cl"),
    (83, 21, "CO"),
    (84, 10, "OCCBr"),
    (85, 11, "OCCI"),
    (86, 18, "CCO"),
    (87, 5, "CS(C)=O"),
    (88, 12, "CCCO"),
    (89, 15, "c1ccoc1"),
    (90, 31, "CC(C)C"),
    (92, 28, "CCN(CC)C(N)=O"),
    (100, 16, "Cc1ccc(C)o1"),
    (101, 20, "C1CCCCC1"),
    (102, 23, "c1ccc2nocc2c1"),
    (108, 13, "CCCCCCCO"),
    (110, 14, "CCCCCCCCO"),
    (111, 32, "CCCCSSCCCC"),
    (115, 19, "c1ccc2cccc-2cc1"),
    (117, 36, "C=C1C2CCC(C2)C1(C)C"),
    (118, 36, "C=C1C2CCC(C2)C1(C)C"),
    (119, 35, "CC12CCC(CC1=O)C2(C)C"),
    (119, 37, "CC12CCC(CC1=O)C2(C)C"),
)
_HISTORICAL_TABLE3 = {100: 24, 102: 18, 115: 25}
_CONNECTIVITY_ONLY = {117, 118, 119}


def audit(article, supplement, workbook_path):
    _read_checked(article, _ARTICLE_SHA256)
    _read_checked(supplement, _GRAVES_SUPPLEMENT_SHA256)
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
    workbook_rows = {row["worksheet_row"]: row for row in workbook["rows"]}
    if {number for number, _, _ in _HISTORICAL} != set(
        intake["nondetection_rows_awaiting_morton_primary_table"]
    ):
        raise ValueError("Table S4 review must cover the complete provisional intake")
    priority = {
        row["worksheet_row"] for row in intake["priority_aromatic_nondetections"]
    }

    historical = {}
    for number, item, drawing in _HISTORICAL:
        row = workbook_rows[number]
        molecule = Chem.MolFromSmiles(row["canonical_isomeric_smiles"])
        drawn = Chem.MolFromSmiles(drawing)
        compare_stereo = number not in _CONNECTIVITY_ONLY
        if Chem.MolToSmiles(
            molecule, isomericSmiles=compare_stereo
        ) != Chem.MolToSmiles(drawn, isomericSmiles=compare_stereo):
            raise ValueError(f"Table S4 item {item} differs from workbook row {number}")
        if row["source_label"] != "binding_not_detected":
            raise ValueError(f"Unexpected assay label for workbook row {number}")
        if number not in historical:
            historical[number] = {
                "workbook_row": number,
                "workbook_inchikey": Chem.MolToInchiKey(molecule),
                "structure_match": "exact" if compare_stereo else "connectivity_only",
                "table_s4_items": [],
                "table_3_item": _HISTORICAL_TABLE3.get(number),
                "aromatic_priority": number in priority,
            }
        historical[number]["table_s4_items"].append(item)

    prior = {
        row["identity"]: row
        for row in protocol["geometry_controls"] + protocol["compounds"]
    }
    retested = []
    for number, diagram, item, ph, drawing in _GRAVES_COMPOUNDS:
        series = series_key(drawing)
        identity = f"workbook:{number}"
        member = prior[identity]
        if member["series"] != series or member["label"] != "binding_not_detected":
            raise ValueError(f"Prior comparison binding differs for {identity}")
        retested.append(
            {
                "workbook_row": number,
                "article_diagram": diagram,
                "table_s4_item": item,
                "assay_ph": ph,
                "prior_partition": member["partition"],
                "series": series,
            }
        )
    return {
        "schema": "pharmacophoremt.dev.l99a_graves_nondetection_review@1",
        "article_doi": "10.1021/jm0491187",
        "article_sha256": _ARTICLE_SHA256,
        "supplement_doi": "10.1021/jm0491187.s001",
        "supplement_sha256": _GRAVES_SUPPLEMENT_SHA256,
        "protocol_sha256": _PROTOCOL_SHA256,
        "previous_intake_sha256": _INTAKE_SHA256,
        "workbook_ledger_sha256": workbook_sha256,
        "rdkit_version": rdBase.rdkitVersion,
        "historical_table_s4_cross_reference": list(historical.values()),
        "graves_assays_in_previous_comparison": retested,
        "new_confirmatory_nondetections": 0,
        "confirmatory_poses_evaluated": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("article", type=Path)
    parser.add_argument("supplement", type=Path)
    parser.add_argument("workbook_ledger", type=Path)
    args = parser.parse_args()
    result = audit(args.article, args.supplement, args.workbook_ledger)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
