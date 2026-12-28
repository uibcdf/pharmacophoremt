"""Select the first matching 5X72 pose in each archived protein-only search.

The opt-in driver needs BindingMT's source tree and its historical controls
on PYTHONPATH. Run the protocol in devguide/receptor_ensemble_screening.md.
"""

import argparse
import csv
import json
from pathlib import Path

import ackredit
import bindingmt as bmt
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools.receive_181l_site_pilot import _length_record, _nm, _require
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Disk, Sphere
from pharmacophoremt.io import to_json
from pharmacophoremt.modeler import get_features
from pharmacophoremt.screening import PoseEvaluator

_RINGS = [list(range(i, i + 6)) for i in (1, 9, 18)]
_RULES = ("sphere", "disk", "occupied_disk")


def _map(control, order):
    atoms = [*range(7, 18), 29, 6, *range(6), *range(18, 24)]
    if order == "first_fixed":
        atoms[1:12] = reversed(atoms[1:12])
    keep = [i for i, atom in enumerate(atoms) if atom != 29]
    _require(
        order in {"native", "first_fixed"}
        and control["pdbqt_to_source_atom_indices"] == atoms
        and control["heavy_pdbqt_indices"] == keep
        and control["heavy_pdbqt_to_reference_atom_indices"]
        == [atoms[i] for i in keep],
        "Unexpected 5X72 mapping",
    )
    return np.argsort(atoms)[:24]


def _read(run, doc):
    case = doc["cases"][run["ligand"]]
    control = case["controls"][run["order"]]
    mapping = _map(control, run["order"])
    receptor = (
        doc["preparation"]["receptors"]["occupied"]["sha256"]
        if run.get("receptor") == "occupied"
        else doc["input_sha256"]["5x72_receptor.pdbqt"]
    )
    result = bmt.DockingResult.from_dict(run["result"])
    artifacts = result.provenance["backend_artifacts"]
    bmt.verify_captured_inputs(artifacts)
    _require(
        result.to_dict() == run["result"]
        and artifacts["partner"]["sha256"] == control["sha256"]
        and artifacts["receptor"]["sha256"] == receptor
        and case["source_to_reference_heavy_atom_indices"] == list(range(24)),
        "Unverified BindingMT record",
    )
    poses = []
    for rank, pose in enumerate(result.poses, 1):
        xyz = _nm(pose.coordinates)
        _require(
            pose.rank == rank
            and pose.metadata["pose_atom_order"] == "verified_pdbqt_order"
            and xyz.shape == (25, 3)
            and np.isfinite(xyz).all(),
            "Invalid native pose",
        )
        poses.append((xyz[mapping], pose.scores["vina"]))
    return poses


def _place(system, xyz):
    msm.set(
        system,
        element="atom",
        selection="all",
        structure_indices=[0],
        coordinates=puw.quantity(xyz[None], "nm"),
    )
    actual = _nm(msm.get(system, element="atom", coordinates=True))[0]
    np.testing.assert_allclose(actual, xyz, rtol=0, atol=1e-12)


def _planes(xyz):
    points = xyz[_RINGS]
    centers = points.mean(axis=1)
    delta = points - centers[:, None]
    values, axes = np.linalg.eigh(delta.transpose(0, 2, 1) @ delta)
    _require(
        np.all(values[:, 1] - values[:, 0] > 1e-10), "Indeterminate aromatic plane"
    )
    return centers, axes[:, :, 0]


def _queries(system, xyz, exclusions, folder):
    _place(system, xyz)
    rings = get_features(system, features=["aromatic ring"])["features"]
    _require([r["atom_indices"] for r in rings] == _RINGS, "Unexpected anchor rings")
    center, normal = rings[1]["center"], rings[1]["normal"]
    centers, normals = _planes(xyz)
    np.testing.assert_allclose(_nm(center), centers[1], atol=1e-12, rtol=0)
    axis = puw.get_value(normal, to_unit="dimensionless")
    _require(abs(abs(axis @ normals[1]) - 1) < 1e-10, "Anchor normal disagrees")
    evaluators = {}
    for rule in _RULES:
        model = phmt.Pharmacophore(name=rule)
        shape = (
            Sphere(center, "0.40 nm")
            if rule == "sphere"
            else Disk(center, normal, "0.40 nm")
        )
        model.add_interaction_site(InteractionSite(shape, "aromatic ring"))
        if rule == "occupied_disk":
            for point in exclusions:
                sphere = Sphere(puw.quantity(point, "nm"), "0.12 nm")
                model.add_interaction_site(
                    InteractionSite(sphere, "excluded volume", weight=0.0)
                )
        to_json(model, folder / f"{rule}.json")
        evaluators[rule] = PoseEvaluator(model)
    return evaluators, (centers[1], normals[1], exclusions)


def _check(anchor, xyz, rule, report):
    """Rebuild each eligibility set and each veto from mapped coordinates."""
    center, normal, excluded = anchor
    centers, normals = _planes(xyz)
    ring = report["recognition"]["aromatic_ring"]
    geometry = report["recognition"]["aromatic_geometry"]
    _require(
        ring["atom_offsets"] == [0, 6, 12, 18]
        and ring["atom_indices"] == sum(_RINGS, []),
        "Different ligand rings",
    )
    np.testing.assert_allclose(
        _nm(_length_record(geometry["centers"], None))[0], centers, rtol=0, atol=1e-12
    )
    dots = (np.asarray(geometry["normals"])[0] * normals).sum(axis=1)
    np.testing.assert_allclose(abs(dots), 1, atol=1e-10, rtol=0)
    distances = np.linalg.norm(centers - center, axis=1)
    cosines = abs(normals @ normal)
    cutoff = np.sqrt(3) / 2
    gaps = np.linalg.norm(excluded[:, None] - xyz[None, :], axis=2) - 0.12
    _require(
        np.min(abs(distances - 0.4)) > 1e-12
        and np.min(abs(cosines - cutoff)) > 1e-10
        and np.min(abs(gaps)) > 1e-12,
        "Ambiguous geometric boundary",
    )
    accepted = distances < 0.4
    if rule != "sphere":
        accepted &= cosines > cutoff
    clashes = []
    if rule == "occupied_disk":
        clashes = [
            dict(site_index=int(i) + 1, atom_index=int(j))
            for i, j in np.argwhere(gaps < 0)
        ]
    assigned = bool(accepted.any())
    matched = assigned and not clashes
    _require(
        report["status"] == ("matched" if matched else "not_matched")
        and report["fit_value"] == float(assigned)
        and len(report["assignments"]) == int(assigned)
        and report["missing_essential_sites"] == ([] if assigned else [0])
        and report["excluded_volume_clashes"] == clashes,
        "Independent check disagrees",
    )
    if assigned:
        (assignment,) = report["assignments"]
        i = _RINGS.index(assignment["atom_indices"])
        distance = float(_nm(_length_record(assignment["distance"], "distance")))
        _require(
            accepted[i] and abs(distance - distances[i]) < 1e-12,
            "Wrong ring assignment",
        )
    return matched


def _job(run, doc, system, evaluators, anchor, stream):
    params = run["result"]["protocol_info"]["parameters"]
    row = dict(
        ligand=run["ligand"],
        order=run["order"],
        seed=params["seed"],
        effort=params["exhaustiveness"],
    )
    key = "-".join(map(str, row.values()))
    poses = _read(run, doc)
    chosen = dict.fromkeys(_RULES)
    for rank, (xyz, score) in enumerate(poses, 1):
        _place(system, xyz)
        for rule, evaluator in evaluators.items():
            report = evaluator.evaluate(system, pose_id=f"{key}-{rank}")
            if _check(anchor, xyz, rule, report) and chosen[rule] is None:
                chosen[rule] = rank
            stream.write(
                json.dumps(
                    dict(rule=rule, score=score, report=report),
                    sort_keys=True,
                    allow_nan=False,
                )
                + "\n"
            )

    # Recovery labels enter only after the selections are final.
    reference = np.asarray(
        doc["cases"][run["ligand"]]["reference_coordinates_angstrom"]
    )
    hits = []
    for rank, ((xyz, score), metric) in enumerate(
        zip(poses, run["heavy_atom_metrics"], strict=True), 1
    ):
        rmsd = float(np.sqrt(np.mean(np.sum((10 * xyz - reference) ** 2, axis=1))))
        _require(
            metric["rank"] == rank
            and metric["vina_score_kcal_mol"] == score
            and abs(rmsd - metric["heavy_atom_positional_rmsd_angstrom"]) < 1e-10
            and metric["recovered"] is (rmsd <= 2.5),
            "Unexpected recovery label",
        )
        if metric["recovered"]:
            hits.append(rank)
    return dict(
        **row, poses=len(poses), recovered_ranks=" ".join(map(str, hits)), **chosen
    )


def _heavy_template(template, snapshot):
    atoms = snapshot["topology"]["atoms"]
    elements = list(msm.get(template, element="atom", atom_type=True))
    _require(
        elements == [a["atom_type"] for a in atoms]
        and "H" not in elements[:24]
        and elements[24:] == ["H"] * 15
        and snapshot["structure_units"]["coordinates"] == "nm",
        "Different source atom order or units",
    )
    np.testing.assert_allclose(
        _nm(msm.get(template, element="atom", coordinates=True)),
        snapshot["structures"]["coordinates"],
        rtol=0,
        atol=1e-12,
    )
    return msm.extract(template, selection=list(range(24)))


def _compare(folder, stream):
    from bmt_test_support.qualify_chemical_templates import SDF_DIGESTS, load_5x72
    from bmt_test_support.synthesize_5x72_controls import read_archive, recovery_groups

    doc, identity = read_archive("root_order")
    rows = []
    for ligand, other, source in [
        ("p59", "p69", "occupancy"),
        ("p69", "p59", "reciprocal"),
    ]:
        occupied, _ = read_archive(source)
        _require(
            occupied["baseline_sha256"] == identity["sha256"]
            and occupied["cases"] == doc["cases"]
            and occupied["input_sha256"] == doc["input_sha256"]
            and doc["input_sha256"][f"5x72_ligand_{ligand}H.sdf"]
            == SDF_DIGESTS[ligand],
            "Different source or occupied control",
        )
        (control,) = [
            r
            for r in occupied["new_runs"]
            if r["ligand"] == ligand
            and r["receptor"] == "occupied"
            and r["order"] == "native"
            and r["result"]["protocol_info"]["parameters"]["seed"] == 7
            and r["result"]["protocol_info"]["parameters"]["exhaustiveness"] == 8
        ]
        first, _ = _read(control, occupied)[0]
        excluded = (
            np.asarray(doc["cases"][other]["reference_coordinates_angstrom"]) / 10
        )
        _, template = load_5x72(ligand)
        system = _heavy_template(template, doc["cases"][ligand]["source_snapshot"])
        (folder / ligand).mkdir()
        evaluators, anchor = _queries(system, first, excluded, folder / ligand)
        rows.extend(
            _job(run, doc, system, evaluators, anchor, stream)
            for run in doc["new_runs"]
            if run["ligand"] == ligand
        )
        recovery_groups(source, occupied)
    recovery_groups("root_order", doc)
    _require(
        len(rows) == 24 and sum(r["poses"] for r in rows) == 99, "Incomplete population"
    )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--unit", choices=["nm", "angstrom"], default="nm")
    args = parser.parse_args()
    args.output.mkdir()
    with (
        puw.context(standard_units=[args.unit, "ps"]),
        ackredit.session("5X72 first match"),
        ackredit.capture("Archived search results") as credits,
        phmt.attribution(),
        (args.output / "reports.jsonl").open("x") as stream,
    ):
        rows = _compare(args.output, stream)
    with (args.output / "choices.csv").open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (args.output / "attribution.json").write_text(credits.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
