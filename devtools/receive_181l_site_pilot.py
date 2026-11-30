"""Verify and replay the archived 181L site pilot and geometric screen."""

import argparse
import json
from hashlib import file_digest
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from bindingmt import BindingSite
from elastnetmt import SampledConformations
from pyunitwizard.record import QuantityRecord

import pharmacophoremt as phmt
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.io import load_json
from pharmacophoremt.modeler import get_excluded_volume_sites, get_features
from pharmacophoremt.screening import PoseEvaluator

_GEOMETRY_TOLERANCE = 1e-13


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _sha256(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _manifest(directory, schema):
    path = directory / "report.json"
    report = _json(path)
    _require(report["schema"] == schema, f"Unexpected schema in {path}")
    for name, digest in report["files"].items():
        asset = directory / name
        _require(
            Path(name).name == name and asset.resolve().parent == directory.resolve(),
            f"Asset must be inside the archive directory: {name}",
        )
        _require(_sha256(asset) == digest, f"Checksum mismatch for {asset}")
    return report, _sha256(path)


def _nm(quantity):
    return np.asarray(puw.get_value(quantity, to_unit="nm"), dtype=float)


def _length_record(record, field):
    return QuantityRecord.from_dict(record).to_quantity(
        field=field, unit="nm", dimensionality={"[L]": 1}
    )


def _summary(result):
    return {
        "status": result["status"],
        "fit_value": result["fit_value"],
        "missing_essential_sites": result["missing_essential_sites"],
        "clash_count": len(result["excluded_volume_clashes"]),
    }


def _receive_queries(directory, pilot, ensemble, coordinates, ligand):
    site = BindingSite.from_dict(
        _json(directory / pilot["site"]), experimental=True
    ).to_dict()
    source = pilot["source"]
    _require(
        site["context"]["source"]["revision"] == "sha256:" + source["sha256"],
        "BindingSite and pilot must identify the same source",
    )
    fit_radius = _nm(
        puw.ensure_quantity(pilot["aromatic_control_radius"], standardized=False)
    )
    queries, centers, rows = [], [], []
    for index, row in enumerate(pilot["structures"]):
        _require(row["structure_index"] == index, "Unexpected structure order")
        region = BindingSite.region_from_dict(
            _json(directory / row["region"]), experimental=True
        )
        projection = region["projection"]
        axes = projection["axes"]
        _require(
            region["definition_ref"]["content_sha256"] == site["content_sha256"]
            and projection["coverage"] == "complete"
            and axes["target_structure_index"] == index
            and axes["source_structure_index"] == source["structure_index"]
            and axes["chemical_state_index"] == source["chemical_state_index"],
            f"Structure {index} does not reopen the declared site and state",
        )
        for entry in projection["entries"]:
            np.testing.assert_array_equal(
                ensemble.atom_indices[entry["target_atom_indices"]],
                entry["output_source_atom_indices"],
            )
        members = projection["exported_target_atom_indices"]
        query = load_json(directory / row["query"])
        expected_region = {
            "uri": row["region"],
            "sha256": pilot["files"][row["region"]],
        }
        _require(
            query.metadata["receptor_region"] == expected_region
            and query.metadata["attribution"]["status"] == "captured",
            f"Query {index} lost the site or its saved attribution",
        )
        volumes = query.metadata["excluded_volumes"]
        _require(
            volumes["structure_index"] == index
            and volumes["chemical_state"] == axes["chemical_state_index"],
            f"Query {index} has exclusions from a different structure or state",
        )
        inventory = get_features(
            ensemble.molecular_system,
            selection=members,
            structure_index=index,
            chemical_state=axes["chemical_state_index"],
            features=["included volume"],
        )
        rebuilt = get_excluded_volume_sites(inventory, radius=pilot["exclusion_radius"])
        saved = [query.interaction_sites[i] for i in volumes["global_site_indices"]]
        positive = query.interaction_sites[0]
        _require(
            query.n_interaction_sites == len(saved) + 1
            and positive.features == ["aromatic ring"]
            and positive.shape_name == "disk",
            "The geometric oracle requires one aromatic disk and its exclusions",
        )
        np.testing.assert_allclose(
            _nm(positive.center), ligand.mean(axis=0), atol=_GEOMETRY_TOLERANCE, rtol=0
        )
        np.testing.assert_allclose(_nm(positive.radius), fit_radius, rtol=0)
        _require(
            len(saved) == len(rebuilt["interaction_sites"]), "Exclusion count differs"
        )
        for original, fresh in zip(saved, rebuilt["interaction_sites"], strict=True):
            atom = original.metadata["atom_indices"][0]
            _require(
                atom in members
                and original.metadata["atom_indices"] == fresh.metadata["atom_indices"]
                and original.metadata["structure_index"] == index,
                "An exclusion was assigned to a different atom or structure",
            )
            np.testing.assert_allclose(
                [_nm(original.center), _nm(fresh.center)],
                np.repeat(coordinates[index, atom][None], 2, axis=0),
                atol=_GEOMETRY_TOLERANCE,
                rtol=0,
            )
            np.testing.assert_allclose(_nm(original.radius), _nm(fresh.radius), rtol=0)
        queries.append(query)
        centers.append([_nm(sphere.center) for sphere in saved])
        rows.append(
            {
                "structure_index": index,
                "site_record_id": site["record_id"],
                "region_record_id": region["record_id"],
                "chemical_state_index": axes["chemical_state_index"],
                "exclusion_sites": len(saved),
            }
        )
    return queries, np.asarray(centers), rows


def _replay_controls(directory, pilot, evaluators, benzene):
    output = []
    for row, evaluator in zip(pilot["structures"], evaluators, strict=True):
        saved = _json(directory / row["controls"])
        position = _length_record(
            saved["clash_placement"]["translation"], "181l_site_pilot.clash_translation"
        )
        clash_pose = msm.structure.translate(benzene, translation=position)
        observed = evaluator.evaluate(benzene, pose_id="observed_benzene")
        clash = evaluator.evaluate(clash_pose, pose_id="steric_clash_control")
        _require(
            _summary(observed) == row["observed"]
            and _summary(clash) == row["clash"]
            and clash["excluded_volume_clashes"]
            == saved["clash"]["excluded_volume_clashes"],
            f"Archived pose decision differs at structure {row['structure_index']}",
        )
        output.append({"observed": _summary(observed), "translated": _summary(clash)})
    return output


def _comparison(static, ensemble):
    return {
        "static_matched": int(static.sum()),
        "ensemble_matched": int(ensemble.sum()),
        "matched_by_both": int((static & ensemble).sum()),
        "matched_only_by_ensemble": int((~static & ensemble).sum()),
        "matched_only_by_static": int((static & ~ensemble).sum()),
        "matched_by_neither": int((~static & ~ensemble).sum()),
    }


def _check_screen(directory, screen, pilot, ligand, centers):
    ledger = _json(directory / screen["evaluations"])
    offsets = _nm(
        _length_record(ledger["translations"], "181l_site_screen.translations")
    )
    batch = screen["budget"]
    groups = ledger["groups"]
    rows = [row for group in groups for row in group]
    indices = np.array([row["ensemble_structure_index"] for row in rows])
    _require(
        [row["pose_index"] for row in rows] == list(range(batch["poses"]))
        and offsets.shape == (batch["poses"], 3)
        and len(np.unique(offsets, axis=0)) == batch["poses"]
        and len(groups) == batch["groups"]
        and batch["poses_per_group"] == 4
        and batch["evaluations_per_arm"] == batch["poses"]
        and batch["static_structure_index"] == 0
        and batch["static_counts_in_structure_order"] == [batch["poses"], 0, 0, 0]
        and all(
            sorted(row["ensemble_structure_index"] for row in group) == [0, 1, 2, 3]
            for group in groups
        )
        and np.bincount(indices, minlength=4).tolist()
        == batch["ensemble_counts_in_structure_order"],
        "Screen ledger does not match the declared evaluation budget",
    )
    radius = _nm(puw.ensure_quantity(pilot["exclusion_radius"], standardized=False))
    fit_radius = _nm(
        puw.ensure_quantity(pilot["aromatic_control_radius"], standardized=False)
    )
    translated = ligand[None, :, :] + offsets[:, None, :]
    distances = np.linalg.norm(
        translated[None, :, :, None] - centers[:, None, None, :], axis=-1
    )
    clash_counts = (distances < radius).sum(axis=(-1, -2))
    fit = np.linalg.norm(offsets, axis=-1) <= fit_radius
    matches = fit[None, :] & (clash_counts == 0)
    for pose, row in enumerate(rows):
        for arm, index in (("static", 0), ("ensemble", indices[pose])):
            _require(
                row[arm]
                == {
                    "status": "matched" if matches[index, pose] else "not_matched",
                    "fit_value": float(fit[pose]),
                    "missing_essential_sites": [] if fit[pose] else [0],
                    "clash_count": int(clash_counts[index, pose]),
                },
                f"Geometric check differs for {arm} pose {pose}",
            )
    static = matches[0]
    ensemble = matches[indices, np.arange(batch["poses"])]
    pose_counts = _comparison(static, ensemble)
    group_counts = _comparison(
        static.reshape(-1, batch["poses_per_group"]).any(axis=1),
        ensemble.reshape(-1, batch["poses_per_group"]).any(axis=1),
    )
    _require(
        pose_counts == screen["pose_matches"]
        and group_counts == screen["group_matches"],
        "Geometric decisions do not reproduce the archived aggregate",
    )
    geometry = {
        "offsets_nm": offsets,
        "matches": matches,
        "fit": fit,
        "clash_counts": clash_counts,
    }
    return geometry, {"poses": pose_counts, "groups": group_counts}


def _screen_archives(pilot_directory, screen_directory):
    pilot, pilot_digest = _manifest(
        pilot_directory, "elastnetmt.example.181l_site_pilot@1"
    )
    screen, screen_digest = _manifest(
        screen_directory, "elastnetmt.example.181l_site_screen@1"
    )
    query_names = [row["query"] for row in pilot["structures"]]
    used = {pilot["ensemble"], pilot["site"], pilot["benzene"]}
    used.update(
        row[field]
        for row in pilot["structures"]
        for field in ("query", "region", "controls")
    )
    _require(
        used <= pilot["files"].keys() and screen["evaluations"] in screen["files"],
        "Required assets must have declared checksums",
    )
    _require(
        screen["pilot"]["report_sha256"] == pilot_digest
        and screen["pilot"]["queries_in_structure_order"] == query_names
        and screen["pilot"]["benzene"] == pilot["benzene"]
        and all(
            pilot["files"].get(name) == digest
            for name, digest in screen["pilot"]["files"].items()
        ),
        "Screen report is bound to a different pilot",
    )
    return pilot, screen, pilot_digest, screen_digest


def _pilot_geometry(pilot_directory, pilot):
    ensemble = SampledConformations.load(pilot_directory / pilot["ensemble"])
    benzene = msm.h5msm.read(str(pilot_directory / pilot["benzene"]))
    coordinates = _nm(msm.get(ensemble.molecular_system, coordinates=True))
    ligand = _nm(msm.get(benzene, coordinates=True))[0]
    indices = msm.select(ensemble.molecular_system, selection='group_name == "BNZ"')
    np.testing.assert_allclose(
        coordinates[:, indices],
        np.broadcast_to(ligand, (4, 6, 3)),
        atol=_GEOMETRY_TOLERANCE,
        rtol=0,
    )
    queries, centers, structures = _receive_queries(
        pilot_directory, pilot, ensemble, coordinates, ligand
    )
    return benzene, ligand, queries, centers, structures


def receive(pilot_directory, screen_directory):
    pilot, screen, pilot_digest, screen_digest = _screen_archives(
        pilot_directory, screen_directory
    )
    with ackredit.session("181L site pilot receiving"), phmt.attribution():
        benzene, ligand, queries, centers, structures = _pilot_geometry(
            pilot_directory, pilot
        )
        evaluators = [PoseEvaluator(query) for query in queries]
        controls = _replay_controls(pilot_directory, pilot, evaluators, benzene)
        geometry, comparison = _check_screen(
            screen_directory, screen, pilot, ligand, centers
        )
        diagnostic_poses = {}
        for index in (39, 242):
            pose = msm.structure.translate(
                benzene, translation=puw.quantity(geometry["offsets_nm"][index], "nm")
            )
            results = [
                evaluator.evaluate(pose, pose_id=index) for evaluator in evaluators
            ]
            status = [result["status"] == "matched" for result in results]
            _require(
                status == geometry["matches"][:, index].tolist(),
                f"Native pose {index} differs",
            )
            diagnostic_poses[str(index)] = {
                "supporting_structure_indices": np.flatnonzero(status).tolist(),
                "decisions": [_summary(result) for result in results],
            }
    return {
        "pilot_report_sha256": pilot_digest,
        "screen_report_sha256": screen_digest,
        "verified_files": {
            "pilot": len(pilot["files"]),
            "screen": len(screen["files"]),
        },
        "source": pilot["source"],
        "screen_budget": screen["budget"],
        "site": structures,
        "pose_controls": controls,
        "screen": comparison,
        "native_pose_rechecks": diagnostic_poses,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pilot_directory", type=Path)
    parser.add_argument("screen_directory", type=Path)
    args = parser.parse_args()
    result = receive(args.pilot_directory, args.screen_directory)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
