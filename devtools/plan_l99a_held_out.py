"""Freeze the L99A cohort and comparison rules before evaluating poses."""

import argparse
import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem.MolStandardize import rdMolStandardize
from rdkit.Chem.Scaffolds import MurckoScaffold

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide/evidence"
_INPUTS = {
    "assay_anchors": "526c63254375a75b06472a8fd745b70789e528426544e25a45cc86fe5f37486b",
    "positive_expansion": "635e1bc458175c622869cb78fe072bbbd593a1af9207e1000712048e0133aab5",
    "indole_geometry": "15b6901ac1cfe1f1c8f91baefb6da1e871664cf730b4395aa8a861aff11205cd",
    "candidate_poses": "35c035586eb239368e958653c4bf0f56068895f59775d6693302eff1c570085e",
    "pose_query_plan": "a9676f5f24ca0dbe09914762fe114e7080c4a2954209a59085fe1cf62212da6d",
    "workbook_ledger": "f5cdf20aa5065136e3f66292546f312b6f56ca37b4761685aa687e0c4d513cfb",
}
CONFIRMATORY_PANEL_SCHEMA = "pharmacophoremt.dev.l99a_confirmatory_panel@1"
_ASSAY_LABELS = {"binder", "binding_not_detected"}


def _load(path, expected_digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected_digest:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    return json.loads(data)


def series_key(smiles):
    molecule = Chem.MolFromSmiles(smiles)
    if (
        molecule is None
        or not molecule.GetNumAtoms()
        or len(Chem.GetMolFrags(molecule)) != 1
    ):
        raise ValueError(
            f"Expected one connected compound for series grouping: {smiles!r}"
        )
    Chem.RemoveStereochemistry(molecule)
    parent = rdMolStandardize.CanonicalTautomer(molecule)
    scaffold = MurckoScaffold.GetScaffoldForMol(parent)
    if scaffold.GetNumAtoms():
        return "scaffold:" + Chem.MolToSmiles(scaffold)
    return "acyclic:" + Chem.MolToSmiles(parent)


def load_confirmatory_panel(path, expected_digest, prior_protocol):
    """Check reviewed compound identities and their independence from the prior panel."""
    panel = _load(path, expected_digest)
    if (
        not isinstance(panel, dict)
        or panel.get("schema") != CONFIRMATORY_PANEL_SCHEMA
        or not isinstance(panel.get("compounds"), list)
    ):
        raise ValueError("Expected a frozen L99A confirmatory panel")

    prior_members = prior_protocol["compounds"] + prior_protocol["geometry_controls"]
    identities = {row["identity"] for row in prior_members}
    inchikeys = {row["inchikey"] for row in prior_protocol["compounds"]}
    prior_series = {row["series"] for row in prior_members}
    labels = set()
    entries = []
    for row in panel["compounds"]:
        if not isinstance(row, dict) or any(
            not isinstance(row.get(key), str) or not row[key].strip()
            for key in ("identity", "smiles", "inchikey", "label")
        ):
            raise ValueError("Expected compound identity, SMILES, InChIKey and label")

        identity = row["identity"]
        label = row["label"]
        if label not in _ASSAY_LABELS:
            raise ValueError(f"Expected a reviewed assay label for {identity}")
        evidence = row.get("evidence")
        if not isinstance(evidence, dict) or any(
            not isinstance(evidence.get(key), str) or not evidence[key].strip()
            for key in ("source", "locator", "experimental_context")
        ):
            raise ValueError(
                f"Missing source, locator or experimental context for {identity}"
            )

        molecule = Chem.MolFromSmiles(row["smiles"])
        if molecule is None or not any(
            atom.GetAtomicNum() > 1 for atom in molecule.GetAtoms()
        ):
            raise ValueError(f"Expected a molecule with heavy atoms for {identity}")
        inchikey = Chem.MolToInchiKey(molecule)
        if not inchikey or inchikey != row["inchikey"]:
            raise ValueError(f"SMILES and InChIKey disagree for {identity}")
        if identity in identities or inchikey in inchikeys:
            raise ValueError(
                f"Repeated or previously used compound identity for {identity}"
            )
        series = series_key(row["smiles"])
        if series in prior_series:
            raise ValueError(f"Chemical series was used previously for {identity}")

        identities.add(identity)
        inchikeys.add(inchikey)
        labels.add(label)
        entries.append(
            {
                "identity": identity,
                "smiles": row["smiles"],
                "inchikey": inchikey,
                "label": label,
                "series": series,
                "evidence": evidence,
            }
        )

    if labels != _ASSAY_LABELS:
        raise ValueError("Confirmation requires both reviewed assay labels")
    return entries


def _partition(compounds, controls):
    controls_by_series = defaultdict(list)
    control_records = []
    for identity, smiles in sorted(controls.items()):
        series = series_key(smiles)
        controls_by_series[series].append(identity)
        control_records.append({"identity": identity, "series": series})

    panel = []
    for row in sorted(compounds, key=lambda row: row["identity"]):
        series = series_key(row["smiles"])
        matches = controls_by_series.get(series, [])
        panel.append(
            {
                "identity": row["identity"],
                "inchikey": row["inchikey"],
                "evidence": row["evidence"],
                "label": row["label"],
                "series": series,
                "partition": "development" if matches else "candidate_test",
                "matching_controls": matches,
            }
        )
    return panel, control_records


def make_protocol(workbook_ledger):
    sources = {
        key: _load(_EVIDENCE / f"receptor_ensemble_l99a_{key}_20261129.json", digest)
        for key, digest in _INPUTS.items()
        if key != "workbook_ledger"
    }
    workbook = _load(workbook_ledger, _INPUTS["workbook_ledger"])
    rows = {row["worksheet_row"]: row for row in workbook["rows"]}
    controls = {
        f"workbook:{number}": rows[number]["canonical_isomeric_smiles"]
        for number in sources["assay_anchors"]["reserved_geometry_control_rows"]
    }
    controls.update(
        {
            f"pdb:{row['pdb_id']}": row["canonical_isomeric_smiles"]
            for row in sources["positive_expansion"]["verified_binders"]
            if row["reserve_reasons"]
        }
    )
    indole = sources["indole_geometry"]["ligand"]
    controls[f"workbook:{indole['workbook_row']}"] = indole["canonical_isomeric_smiles"]
    panel, control_records = _partition(
        sources["candidate_poses"]["compounds"], controls
    )

    partitions = {}
    for name in ("development", "candidate_test"):
        members = [row for row in panel if row["partition"] == name]
        partitions[name] = {
            "compound_count": len(members),
            "series_count": len({row["series"] for row in members}),
            "label_counts": dict(Counter(row["label"] for row in members)),
        }

    plan = sources["pose_query_plan"]
    budget = plan["evaluations_per_compound_per_arm"]
    return {
        "schema": "pharmacophoremt.dev.l99a_held_out_protocol@1",
        "source_sha256": dict(_INPUTS),
        "rdkit": rdBase.rdkitVersion,
        "series_method": "typed Bemis–Murcko scaffold of the stereo-free canonical tautomer",
        "acyclic_series_method": "canonical tautomer without stereochemistry",
        "geometry_controls": control_records,
        "partitions": partitions,
        "compounds": panel,
        "binding_status": "awaiting_mapped_receptor_export_and_leakage_review",
        "evaluation": {
            "planned_per_compound_per_arm": budget,
            "planned_per_arm_for_candidate_test": budget
            * partitions["candidate_test"]["compound_count"],
            "assignment_seed": plan["assignment_seed"],
            "wall_seconds_per_compound_per_arm_before_dispatch": 30,
            "hit_minimum_native_matches": 1,
            "ranking_score": plan["ranking_criterion"],
        },
        "analysis": {
            "enrichment_fraction": 0.20,
            "matched_false_positive_rate_cap": 0.10,
            "matched_rate_score_floor_in_native_matches": 1,
            "bootstrap_draws": 2000,
            "bootstrap_seed": 20261130,
            "bootstrap_confidence_level": 0.95,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook_ledger", type=Path)
    args = parser.parse_args()
    print(json.dumps(make_protocol(args.workbook_ledger), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
