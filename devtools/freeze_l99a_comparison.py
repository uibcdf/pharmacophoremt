"""Bind the verified 181L and crystal receptors before scoring the L99A cohort."""

import argparse
from copy import deepcopy
from pathlib import Path
from shutil import copyfile

import ackredit
import molsysmt as msm
from bindingmt import BindingSite, export_site_ensemble, read_site_ensemble

import pharmacophoremt as phmt
from devtools import receive_181l_site_pilot as archive
from devtools.analyze_l99a_screen import _candidate_members, load_protocol
from devtools.plan_l99a_pose_queries import make_plan
from devtools.replay_l99a_site_transform import _length
from devtools.run_l99a_screen import _load_evaluators, _verified_asset, _write_atomic
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.modeler import get_excluded_volume_sites, get_features
from pharmacophoremt.modeler.excluded_volumes import _attach_receptor_exclusions

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide/evidence"
_PREPARED = (
    _EVIDENCE / "receptor_ensemble_l99a_prepared_crystals_receiving_20261201.json"
)
_PILOT = _EVIDENCE / "receptor_ensemble_bindingmt_01_receiving_20261130.json"
_POSE_FILES_SHA256 = "2bd3dbd3dece57b3933328c91328cf2bfb15bf8b2b47c7592690d86e599c3d37"
_CRYSTALS = ("4W52", "4W59")


def _nm(record):
    return archive._nm(puw.quantity(record["value"], record["unit"]))


def _occurrences(pilot, pilot_root, prepared, crystal_directory):
    members = {member["id"]: member for member in pilot["members"]}
    reference = pilot["reference_occurrence_id"]
    reviewed_order = [
        reference,
        *(identity for identity in members if identity != reference),
    ]
    for identity in reviewed_order:
        folder = pilot_root / members[identity]["directory"]
        files = pilot["occurrences"][identity]["files"]
        yield {
            "occurrence_id": identity,
            "receptor_h5msm": _verified_asset(
                folder, "receptor.h5msm", files["receptor.h5msm"]
            ),
            "receptor_sha256": files["receptor.h5msm"],
            "region": archive._json(
                _verified_asset(folder, "region.json", files["region.json"])
            ),
        }
    for name in _CRYSTALS:
        identity = f"181l-accessibility/{name}/A/0"
        receipt = prepared["by_occurrence_id"][identity]
        yield {
            "occurrence_id": identity,
            "receptor_h5msm": _verified_asset(
                crystal_directory / "181l-accessibility-controls" / name,
                "prepared.h5msm",
                receipt["prepared_receptor_sha256"],
            ),
            "receptor_sha256": receipt["prepared_receptor_sha256"],
            "region": archive._json(
                _verified_asset(
                    crystal_directory,
                    f"{name}-prepared-region.json",
                    receipt["prepared_region_sha256"],
                )
            ),
        }


def _queries(directory, exported, positive, radius):
    slots = []
    for slot, member in enumerate(exported["members"]):
        identity = member["id"]
        occurrence = exported["occurrences"][identity]
        folder = directory / member["directory"]
        files = occurrence["files"]
        region_name = f"region-{slot:03d}.json"
        query_name = f"query-{slot:03d}.json"
        copyfile(folder / "region.json", directory / region_name)
        receptor = msm.h5msm.read(str(folder / "receptor.h5msm"))
        structure = occurrence["structure_index"]
        state = occurrence["chemical_state_index"]
        inventory = get_features(
            receptor,
            selection=occurrence["ordered_site_atom_indices"],
            structure_index=structure,
            chemical_state=state,
            features=["included volume"],
        )
        exclusions = get_excluded_volume_sites(inventory, radius=radius)
        if len(exclusions["interaction_sites"]) != 35:
            raise ValueError(f"Expected 35 mapped exclusions for {identity}")
        query = phmt.Pharmacophore(name=f"L99A {identity}")
        query.add_interaction_site(deepcopy(positive))
        _attach_receptor_exclusions(query, exclusions)
        query.metadata["receptor_region"] = {
            "uri": region_name,
            "sha256": files["region.json"],
        }
        phmt.io.to_json(query, directory / query_name)
        slots.append(
            {
                "query_slot": slot,
                "structure_index": structure,
                "chemical_state_index": state,
                "region_file": region_name,
                "region_sha256": files["region.json"],
                "query_file": query_name,
                "query_sha256": archive._sha256(directory / query_name),
                "receptor_occurrence": member,
            }
        )
    return slots


def freeze(pilot_root, pilot_archive, crystal_directory, pose_directory, output):
    reviewed = archive._json(_PREPARED)
    prior = archive._json(_PILOT)
    protocol, protocol_digest = load_protocol()
    pilot_digest = reviewed["reference_ensemble_manifest_sha256"]
    pilot = read_site_ensemble(
        pilot_root / "ensemble.json", manifest_sha256=pilot_digest, experimental=True
    )
    reference = pilot["reference_occurrence_id"]
    if reference != reviewed["reference_occurrence_id"] or (
        pilot["site"]["content_sha256"] != reviewed["site_definition_sha256"]
    ):
        raise ValueError("The receptor review binds a different reference site")
    archived = prior["query_bindings"][0]
    positive_path = _verified_asset(
        pilot_archive, "query-000.json", archived["query_sha256"]
    )
    seed = phmt.io.load_json(positive_path)
    (positive,) = [
        site for site in seed.interaction_sites if site.features != ["excluded volume"]
    ]
    if (
        positive.features != ["aromatic ring"]
        or positive.shape_name != "disk"
        or not positive.essential
    ):
        raise ValueError("The frozen positive control requires the 181L aromatic disk")
    radius = "0.12 nm"
    occurrences = list(_occurrences(pilot, pilot_root, reviewed, crystal_directory))
    plan = make_plan(len(occurrences))
    output.mkdir()
    query_directory = output / "queries"
    manifest_path = export_site_ensemble(
        query_directory,
        site=BindingSite.from_dict(pilot["site"], experimental=True),
        occurrences=occurrences,
        reference_occurrence_id=reference,
        site_to_receptor=pilot["site_to_receptor"],
        experimental=True,
    )
    manifest_digest = archive._sha256(manifest_path)
    exported = read_site_ensemble(
        manifest_path, manifest_sha256=manifest_digest, experimental=True
    )
    transform = exported["site_to_receptor"]
    plan_path = output / "plan.json"
    _write_atomic(plan_path, plan)
    audit = reviewed["development_ligand_audit"]
    if audit["protocol_sha256"] != protocol_digest:
        raise ValueError("The development audit belongs to a different protocol")
    pose_hashes = archive._json(
        _verified_asset(pose_directory, "files.json", _POSE_FILES_SHA256)
    )
    with (
        ackredit.session("L99A held-out query freeze"),
        ackredit.capture("L99A held-out query freeze") as credit,
        phmt.attribution(),
    ):
        cohort = {
            "protocol_sha256": protocol_digest,
            "plan_sha256": archive._sha256(plan_path),
            "compound_ids": audit["compound_ids"],
            "pose_sha256": pose_hashes,
            "site_content_sha256": reviewed["site_definition_sha256"],
            "reference_occurrence_id": reference,
            "query_slots": _queries(query_directory, exported, positive, radius),
            "site_transform": {
                "rotation": transform["rotation"],
                "tolerance_nm": float(_nm(transform["tolerance"])),
                "translation": _length(
                    _nm(transform["translation"]), "l99a_site_transform.translation"
                ),
                "relative_landmarks": _length(
                    _nm(transform["relative_landmarks"]),
                    "l99a_site_transform.relative_landmarks",
                ),
                "receptor_landmarks": _length(
                    _nm(exported["occurrences"][reference]["site_coordinates"]),
                    "l99a_site_transform.receptor_landmarks",
                ),
            },
        }
        _candidate_members(cohort, plan, protocol)
        _load_evaluators(cohort, plan, query_directory)
    (output / "attribution.json").write_text(
        credit.attribution.to_json() + "\n", encoding="utf-8"
    )
    cohort_path = output / "cohort.json"
    _write_atomic(cohort_path, cohort)
    _write_atomic(
        output / "freeze.json",
        {
            "schema": "pharmacophoremt.dev.l99a_comparison_inputs@1",
            "cohort_sha256": archive._sha256(cohort_path),
            "plan_sha256": cohort["plan_sha256"],
            "protocol_sha256": protocol_digest,
            "prepared_review_sha256": archive._sha256(_PREPARED),
            "reference_pilot_manifest_sha256": pilot_digest,
            "verified_ensemble_manifest_sha256": manifest_digest,
            "source_positive_query_sha256": archived["query_sha256"],
            "exclusion_radius": radius,
            "reference_occurrence_id": reference,
            "query_slots": cohort["query_slots"],
            "compound_ids": cohort["compound_ids"],
            "pose_file_manifest_sha256": _POSE_FILES_SHA256,
        },
    )
    return cohort_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (
        "pilot_root",
        "pilot_archive",
        "crystal_directory",
        "pose_directory",
        "output",
    ):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(freeze(**vars(args)))


if __name__ == "__main__":
    main()
