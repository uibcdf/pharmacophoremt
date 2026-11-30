"""Verify the primary L99A assay panel against the frozen workbook."""

import argparse
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize

_INTAKE_SHA256 = "f5cdf20aa5065136e3f66292546f312b6f56ca37b4761685aa687e0c4d513cfb"
_REVIEW_SHA256 = "8ba048d438c1685d131793ad413ff5fc568f4638da748124345851ccbc790914"
_GRAVES_SHA256 = "b0922638ef0aefe7fdbb0350b6a12cea0a88e899e5b4b56f69f60e9da12843f0"
_GRAVES_SUPPLEMENT_SHA256 = (
    "f73ec338e42c0460497a55ac13c2c402a8e190c94d3637f6e6b24300aadc63f3"
)
_DIAGRAMS_SHA256 = "1de913ae7dede7998f227fc5fec5fedcaf02e0c1483da82a681c4b6eb824d1fe"
_MOBLEY_SHA256 = "cc67c7e21c5ff249d127d8ab1f79efafb06b854f3f4d6fc73c11922875de908b"

# Workbook row, article table and item, Table S4 item, pH, transcribed structure.
_GRAVES_COMPOUNDS = (
    (122, "T3-06", 45, 3.0, "Fc1ccccc1C=O"),
    (123, "T3-05", 44, 5.4, "Fc1cccc(C#N)c1"),
    (124, "T3-13", 50, 6.8, "C=Cn1ccnc1"),
    (125, "T3-10", 49, 6.8, "n1ccc(C=C)cc1"),
    (126, "T3-09", 48, 5.4, "Brc1cncnc1"),
    (127, "T3-08", 47, 3.0, "c1ccccc1N=O"),
    (128, "T3-07", 46, 3.0, "FC(F)(Cl)C(=O)OC"),
    (129, "T3-19", 51, 3.0, "OCc1ccccc1C"),
    (130, "T5-05", 57, 6.8, "Oc1c(N)ccc(N)c1"),
    (131, "T5-07", 59, 5.4, "N1=CC=CC2=CN=CC=C12"),
    (132, "T5-06", 58, 6.8, "s1ccc2c(NN)ncnc12"),
    (133, "T5-09", 61, 5.4, "c12ncccn1ncn2"),
    (134, "T5-03", 55, 6.8, "n1cccc2cccc(N)c12"),
    (135, "T5-11", 63, 3.0, "Cc1cccc2ccccc12"),
    (136, "T5-08", 60, 6.8, "COCc1c[nH]c2ccccc12"),
    (137, "T5-04", 56, 3.0, "c1cc2cccc3c2c(c1)C=C3"),
    (138, "T5-02", 54, 6.8, "NC1=NC2=NC=CN=C2C(=O)N1"),
    (139, "T5-01", 53, 6.8, "Nc1nc(SC)nc2ccccc12"),
    (140, "T5-10", 62, 3.0, "OCc1cccc2ccccc12"),
    (141, "T5-12", 64, 3.0, "n1ccccc1Cc1ccccc1"),
)

# Workbook row, Table 4 outcome, reported thermal shift, pH, Figure 6 structure.
_MOBLEY_COMPOUNDS = (
    (8, "binder", 2.20, 5.4, "Cn1cccc1"),
    (10, "binder", 2.50, 3.0, "Sc1ccccc1S"),
    (12, "binder", 2.90, 5.4, "Clc1ccccc1Cl"),
    (58, "binder", 1.00, 6.8, "c1ccccc1NC"),
    (81, "binding_not_detected", -0.40, 6.8, "C1=CN=CC2=C1C=CS2"),
)


def _read_checked(path, expected_sha256):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected_sha256:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    return data


def _anchor(row, label, source_smiles):
    number = row["worksheet_row"]
    if row["source_label"] != label:
        raise ValueError(f"Experimental label differs from workbook row {number}")
    depicted = Chem.MolFromSmiles(source_smiles)
    if depicted is None:
        raise ValueError(f"Invalid transcribed structure for workbook row {number}")
    identity = Chem.MolToSmiles(depicted)
    matches = "exact_structure"
    if identity != row["canonical_isomeric_smiles"]:
        if number != 138:
            raise ValueError(f"Structure differs from workbook row {number}")
        enumerator = rdMolStandardize.TautomerEnumerator()
        tabulated = Chem.MolFromSmiles(row["canonical_isomeric_smiles"])
        if Chem.MolToSmiles(enumerator.Canonicalize(depicted)) != Chem.MolToSmiles(
            enumerator.Canonicalize(tabulated)
        ):
            raise ValueError(
                "Pterin tautomers do not identify the same parent compound"
            )
        matches = "same_parent_by_tautomer"
    return {
        "worksheet_row": number,
        "label": label,
        "compound": row["source_cells"]["A"],
        "workbook_smiles": row["canonical_isomeric_smiles"],
        "primary_smiles": identity,
        "identity_match": matches,
    }


def _graves_anchors(rows, diagrams):
    for number, diagram, s4_item, ph, smiles in _GRAVES_COMPOUNDS:
        row = rows[number]
        if "Graves et al., 2005" not in row["source_cells"].values():
            raise ValueError(f"Missing Graves attribution at workbook row {number}")
        yield {
            **_anchor(row, "binding_not_detected", smiles),
            "study": "graves_2005",
            "article_diagram": diagram,
            "article_diagram_sha256": diagrams[diagram]["sha256"],
            "article_diagram_url": diagrams[diagram]["url"],
            "supplement_table_s4_item": s4_item,
            "assay_ph": ph,
        }


def _mobley_anchors(rows):
    for number, label, shift, ph, smiles in _MOBLEY_COMPOUNDS:
        row = rows[number]
        if "Mobley et al., 2007" not in row["source_cells"].values():
            raise ValueError(f"Missing Mobley attribution at workbook row {number}")
        if float(row["source_cells"]["D"]) != shift:
            raise ValueError(f"Thermal shift differs from workbook row {number}")
        assay = {
            "assay_ph": ph,
            "delta_tm_celsius": shift,
        }
        if number == 81:
            assay["assay_concentration_millimolar"] = 2.5
        yield {
            **_anchor(row, label, smiles),
            "study": "mobley_2007",
            "article_table": 4,
            **assay,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intake", type=Path)
    parser.add_argument("label_review", type=Path, help="earlier assay review receipt")
    parser.add_argument("graves_archive", type=Path)
    parser.add_argument(
        "assay_sources", type=Path, help="archived Graves and Mobley PDFs"
    )
    args = parser.parse_args()

    workbook = json.loads(_read_checked(args.intake, _INTAKE_SHA256))
    label_review = json.loads(_read_checked(args.label_review, _REVIEW_SHA256))
    _read_checked(args.graves_archive / "graves-pmc.html", _GRAVES_SHA256)
    diagrams = json.loads(
        _read_checked(
            args.graves_archive / "article-structure-links.json", _DIAGRAMS_SHA256
        )
    )
    for _, key, _, _, _ in _GRAVES_COMPOUNDS:
        _read_checked(args.graves_archive / f"{key}.jpg", diagrams[key]["sha256"])
    _read_checked(
        args.assay_sources / "jm0491187_si_001.pdf", _GRAVES_SUPPLEMENT_SHA256
    )
    _read_checked(args.assay_sources / "mobley-et-al-2007.pdf", _MOBLEY_SHA256)

    rows = {row["worksheet_row"]: row for row in workbook["rows"]}
    anchors = [*_graves_anchors(rows, diagrams), *_mobley_anchors(rows)]
    indices = {row["worksheet_row"] for row in anchors}
    geometry_controls = {
        number
        for group in label_review["reserved_geometry_control_rows"].values()
        for number in group
    }
    if len(indices) != len(anchors) or indices & geometry_controls:
        raise ValueError(
            "Repeated assay anchor or overlap with the Merski geometry controls"
        )
    if len({row["workbook_smiles"] for row in anchors}) != len(anchors):
        raise ValueError("Repeated compound in the assay panel")

    receipt = {
        "target": "T4 lysozyme L99A",
        "intake_sha256": _INTAKE_SHA256,
        "label_review_sha256": _REVIEW_SHA256,
        "studies": {
            "graves_2005": {
                "doi": "10.1021/jm0491187",
                "pmc": "https://pmc.ncbi.nlm.nih.gov/articles/PMC1557646/",
                "pmc_html_sha256": _GRAVES_SHA256,
                "supplement_doi": "10.1021/jm0491187.s001",
                "supplement_sha256": _GRAVES_SUPPLEMENT_SHA256,
                "tested_concentration_range_millimolar": [1, 10],
                "compound_concentrations_reported": False,
            },
            "mobley_2007": {
                "doi": "10.1016/j.jmb.2007.06.002",
                "pmc": "https://pmc.ncbi.nlm.nih.gov/articles/PMC2104542/",
                "archived_pdf_sha256": _MOBLEY_SHA256,
            },
        },
        "label_counts": Counter(row["label"] for row in anchors),
        "reserved_geometry_control_rows": sorted(geometry_controls),
        "anchors": sorted(anchors, key=lambda row: row["worksheet_row"]),
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
