"""Audit chemical identities and source labels in the frozen L99A workbook."""

import argparse
import json
import platform
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from rdkit import Chem, rdBase

_WORKSHEET = "L99A bindersnon-binders"
_WORKBOOK_SHA256 = "1aea14bc87c2d43e6b0d296ace29365bb4400d0758c28772f6cda21310df29b2"
_WORKBOOK_URL = (
    "https://docs.google.com/spreadsheets/d/"
    "10_ktB5aA1Okr7FjIsShNlAuPWQAw9lcewVeHWOwQeL4/export?format=xlsx"
)
_LABELS = {
    "binder": range(5, 73),
    "binding_not_detected": range(81, 150),
}


def _worksheet_cells(archive):
    workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
    sheet = workbook.find("./{*}sheets/{*}sheet")
    if sheet is None or sheet.get("name") != _WORKSHEET:
        raise ValueError(f"Expected {_WORKSHEET!r} as the first worksheet")
    shared_strings = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
    strings = [
        "".join(part.text or "" for part in entry.iterfind(".//{*}t"))
        for entry in shared_strings
    ]
    worksheet = ElementTree.fromstring(archive.read("xl/worksheets/sheet1.xml"))
    rows = {}
    for row in worksheet.iterfind("./{*}sheetData/{*}row"):
        cells = {}
        for cell in row:
            value = cell.findtext("{*}v")
            if value is not None:
                column = cell.attrib["r"].rstrip("0123456789")
                cells[column] = strings[int(value)] if cell.get("t") == "s" else value
        if cells:
            rows[int(row.attrib["r"])] = cells
    return rows


def _compound_records(cells):
    if cells[1]["A"] != "L99A binders" or cells[77]["A"] != "L99A non-binders":
        raise ValueError("Expected both L99A source label sections")
    identities = {}
    for label, row_numbers in _LABELS.items():
        for number in row_numbers:
            row = cells[number]
            molecule = Chem.MolFromSmiles(row["B"])
            if molecule is None:
                raise ValueError(f"Invalid SMILES in worksheet row {number}")
            identity = Chem.MolToSmiles(molecule)
            if identity in identities:
                raise ValueError(
                    f"Compound identity repeated at rows {identities[identity]} and {number}"
                )
            identities[identity] = number
            zinc = row["C"].strip().upper()
            if zinc == "N.A.":
                zinc = None
            elif (
                zinc.startswith("ZINC") and zinc[4:].isascii() and zinc[4:].isdecimal()
            ):
                zinc = f"ZINC{int(zinc[4:]):012d}"
            else:
                raise ValueError(
                    f"Unrecognized ZINC identifier in worksheet row {number}"
                )
            yield {
                "worksheet_row": number,
                "source_label": label,
                "canonical_isomeric_smiles": identity,
                "smiles_without_stereochemistry": Chem.MolToSmiles(
                    molecule, isomericSmiles=False
                ),
                "normalized_zinc_id": zinc,
                "source_cells": row,
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument(
        "--ledger", type=Path, help="write the row-level candidate inventory locally"
    )
    arguments = parser.parse_args()

    with arguments.workbook.open("rb") as stream:
        workbook_digest = file_digest(stream, "sha256").hexdigest()
        if workbook_digest != _WORKBOOK_SHA256:
            parser.error(f"Unexpected workbook SHA-256: {workbook_digest}")
        stream.seek(0)
        with ZipFile(stream) as archive:
            rows = list(_compound_records(_worksheet_cells(archive)))

    no_zinc = []
    zinc_groups = defaultdict(list)
    stereochemistry_groups = defaultdict(list)
    for row in rows:
        number = row["worksheet_row"]
        zinc = row["normalized_zinc_id"]
        if zinc is None:
            no_zinc.append(number)
        else:
            zinc_groups[zinc].append(number)
        stereochemistry_groups[row["smiles_without_stereochemistry"]].append(number)

    ledger = {"workbook_sha256": workbook_digest, "worksheet": _WORKSHEET, "rows": rows}
    ledger_text = (
        json.dumps(ledger, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    if arguments.ledger is not None:
        with arguments.ledger.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(ledger_text)
    receipt = {
        "workbook_url": _WORKBOOK_URL,
        "workbook_sha256": workbook_digest,
        "worksheet": _WORKSHEET,
        "python": platform.python_version(),
        "rdkit": rdBase.rdkitVersion,
        "label_counts": Counter(row["source_label"] for row in rows),
        "unique_isomeric_smiles": len(rows),
        "unique_smiles_without_stereochemistry": len(stereochemistry_groups),
        "groups_distinguished_by_stereochemistry": [
            group for group in stereochemistry_groups.values() if len(group) > 1
        ],
        "rows_without_zinc_id": no_zinc,
        "repeated_zinc_id_groups": [
            group for group in zinc_groups.values() if len(group) > 1
        ],
        "ledger_sha256": sha256(ledger_text.encode("utf-8")).hexdigest(),
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
