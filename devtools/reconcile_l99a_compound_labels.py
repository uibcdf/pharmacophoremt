"""Cross-reference the frozen L99A workbook with Xie et al., Table S1."""

import argparse
import json
import platform
import re
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
from pathlib import Path
from unicodedata import normalize

import pypdf
from rdkit import Chem, rdBase

_INPUTS = {
    "intake": "f5cdf20aa5065136e3f66292546f312b6f56ca37b4761685aa687e0c4d513cfb",
    "supplement": "7c6c1f3f7e5426405f0c10ae976e2918b8fcfb90c1a4669e99578579f305c106",
}
_LABELS = {
    "70 active compounds": ("binder", 70),
    "71 inactive compounds": ("binding_not_detected", 71),
}
_TABLE_ROW = re.compile(r"\s*(\S.*?\S)\s{2,}(\S+)\s*")
# Merski et al., DOI 10.1073/pnas.1500806112, Data Availability.
_GEOMETRY_CONTROL_LIGANDS = {
    "4W52": "c1ccccc1",
    "4W53": "Cc1ccccc1",
    "4W54": "CCc1ccccc1",
    "4W55": "CCCc1ccccc1",
    "4W56": "CCC(C)c1ccccc1",
    "4W57": "CCCCc1ccccc1",
    "4W58": "CCCCCc1ccccc1",
    "4W59": "CCCCCCc1ccccc1",
}


def _digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _name_key(name):
    normalized = normalize("NFKC", name).casefold().replace("β", "beta")
    return "".join(character for character in normalized if character.isalnum())


def _read_xie_table(supplement):
    reader = pypdf.PdfReader(supplement)
    rows = []
    label = None
    with rdBase.BlockLogs():
        for number in range(2, 5):
            page = reader.pages[number - 1].extract_text(extraction_mode="layout")
            for line in page.splitlines():
                line = line.strip()
                heading = line.partition("  ")[0]
                if heading in _LABELS:
                    label, _ = _LABELS[heading]
                    continue
                if label is None or not line or line == str(number):
                    continue
                match = _TABLE_ROW.fullmatch(line)
                if match is None:
                    raise ValueError(
                        f"Unrecognized Table S1 row on page {number}: {line}"
                    )
                name, smiles = match.groups()
                molecule = Chem.MolFromSmiles(smiles)
                rows.append(
                    {
                        "pdf_page": number,
                        "table_row": len(rows) + 1,
                        "name": name,
                        "source_smiles": smiles,
                        "source_label": label,
                        "canonical_isomeric_smiles": Chem.MolToSmiles(molecule)
                        if molecule is not None
                        else None,
                    }
                )
    if Counter(row["source_label"] for row in rows) != dict(_LABELS.values()):
        raise ValueError("Table S1 counts differ from the published counts")
    return rows


def _reconcile(workbook_rows, xie_rows):
    structures = defaultdict(list)
    names = defaultdict(list)
    for record in xie_rows:
        if record["canonical_isomeric_smiles"] is not None:
            structures[record["canonical_isomeric_smiles"]].append(record)
        names[_name_key(record["name"])].append(record)
    for row in workbook_rows:
        structure_matches = structures[row["canonical_isomeric_smiles"]]
        name_matches = names[_name_key(row["source_cells"]["A"])]
        if structure_matches:
            agreement = {match["source_label"] for match in structure_matches}
            status = (
                "structure_and_label_agree"
                if agreement == {row["source_label"]}
                else "label_conflict_for_same_structure"
            )
        elif name_matches:
            status = "name_only_identity_unresolved"
        else:
            status = "no_exact_structure_or_name_match"
        yield {
            "worksheet_row": row["worksheet_row"],
            "source_label": row["source_label"],
            "status": status,
            "exact_structure_matches": structure_matches,
            "name_matches": name_matches,
        }


def _geometry_control_rows(workbook_rows):
    by_connectivity = defaultdict(list)
    for row in workbook_rows:
        by_connectivity[row["smiles_without_stereochemistry"]].append(
            row["worksheet_row"]
        )
    reserved = {}
    for pdb_id, smiles in _GEOMETRY_CONTROL_LIGANDS.items():
        molecule = Chem.MolFromSmiles(smiles)
        connectivity = Chem.MolToSmiles(molecule, isomericSmiles=False)
        reserved[pdb_id] = by_connectivity[connectivity]
    return reserved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intake", type=Path)
    parser.add_argument("supplement", type=Path)
    parser.add_argument("--ledger", type=Path, help="write local row-by-row comparison")
    arguments = parser.parse_args()
    for name in _INPUTS:
        if _digest(getattr(arguments, name)) != _INPUTS[name]:
            parser.error(f"Unexpected SHA-256 for {name}")

    workbook = json.loads(arguments.intake.read_bytes())
    xie_rows = _read_xie_table(arguments.supplement)
    comparisons = list(_reconcile(workbook["rows"], xie_rows))
    control_rows = _geometry_control_rows(workbook["rows"])
    ledger = {
        "input_sha256": _INPUTS,
        "comparisons": comparisons,
        "xie_rows": xie_rows,
        "reserved_geometry_control_rows": control_rows,
    }
    content = json.dumps(ledger, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if arguments.ledger is not None:
        with arguments.ledger.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(content)

    by_status = defaultdict(Counter)
    worksheet_rows = defaultdict(list)
    for row in comparisons:
        status = row["status"]
        by_status[status][row["source_label"]] += 1
        if status != "structure_and_label_agree":
            worksheet_rows[status].append(row["worksheet_row"])
    receipt = {
        "intake_and_supplement_sha256": _INPUTS,
        "xie_table_s1_doi": "10.1021/acs.jctc.6b01183.s001",
        "xie_rows_with_unparseable_smiles": [
            record["table_row"]
            for record in xie_rows
            if record["canonical_isomeric_smiles"] is None
        ],
        "label_counts_by_status": by_status,
        "reserved_geometry_control_rows": control_rows,
        "workbook_rows_without_agreement": worksheet_rows,
        "workbook_rows_with_multiple_exact_xie_matches": [
            row["worksheet_row"]
            for row in comparisons
            if len(row["exact_structure_matches"]) > 1
        ],
        "ledger_sha256": sha256(content.encode("utf-8")).hexdigest(),
        "python": platform.python_version(),
        "pypdf": pypdf.__version__,
        "rdkit": rdBase.rdkitVersion,
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
