"""Check one reserved place on the separate CDK2 panel.

Prepare the original placements, select both lists under all four schemes,
then freeze plan.json before readback. Only readback opens a crystal complex.
"""

import argparse
import csv
from hashlib import sha256
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
import rdkit

import pharmacophoremt as phmt
from devtools import compare_cdk2_contact_priority as priority
from devtools import compare_cdk2_contact_splits as splits
from devtools import compare_cdk2_placement as placement
from devtools import compare_cdk2_ties as ties
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from devtools.l99a_site_placement import pose_coordinate_digest
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.screening import PoseEvaluator

_DATA = Path(__file__).resolve().parents[1] / "tests/data/cdk2_transfer"
_SOURCES = _DATA / "sources.tsv"
_INTAKE = _DATA / "intake.tsv"
_SOURCE_PIN = "ac6be9a899b752df1aad2cd990a95c96dd4457362473451f93d92996b861b075"
_INTAKE_PIN = "fac05f59a34e02ff621f50140fe8e8cb3a21a7a890cf76c47acc8e77d3219cbf"


def _panel():
    cdk._checked(_SOURCES, _SOURCE_PIN)
    with cdk._checked(_INTAKE, _INTAKE_PIN).open() as stream:
        rows = [
            r
            for r in csv.DictReader(stream, delimiter="\t")
            if r["decision"] == "include"
        ]
    return {r["component"]: (r["pdb"], r["chain"], int(r["residue"])) for r in rows}


def _prepare(root, output):
    cdk._select(root, output, panel=_panel(), sources=_SOURCES, donorless=("LZM",))
    print(sha256((output / "orders.json").read_bytes()).hexdigest(), "orders.json")


def _choices(row):
    shared = ties._select_file(row)["methods"]["shared"]
    order = shared["orders"]["separation"]
    groups = {group["name"]: group["indices"] for group in shared["groups"]}
    fallback = groups["fallback"]
    first = order[:5]
    reserve = (
        splits._splits(order, fallback)["4"]["indices"] if len(order) >= 5 else first
    )
    return {
        "order": order,
        "available_contacts": len(order) - len(fallback),
        "shortfall": 5 - len(first),
        "contact_first": first,
        "reserved": reserve,
    }


def _plan(pins, preparation):
    return {
        "sources_sha256": _SOURCE_PIN,
        "intake_sha256": _INTAKE_PIN,
        "preparation": preparation,
        "angles": puw.QuantityRecord.from_quantity(
            placement._schedule(), field="angle", unit="degree"
        ).to_dict(),
        "orders_sha256": pins,
    }


def _check_pose(system, row):
    if list(msm.get(system, structure_id=True)) != list(map(str, range(cdk._COUNT))):
        raise ValueError("Changed structure order")
    xyz = cdk._values(msm.get(system, coordinates=True))
    if pose_coordinate_digest(xyz) != row["coordinates_sha256"]:
        raise ValueError("Changed pose coordinates")


def _select(prepared, output):
    panel = _panel()
    preparation = {
        name: sha256((prepared / name).read_bytes()).hexdigest()
        for name in ("disk.json", "schedule.json", "orders.json", "diagnostics.json")
    }
    original = prior._load(prepared / "orders.json", preparation["orders.json"])
    if (
        original["sources_sha256"] != _SOURCE_PIN
        or original["panel"].keys() != panel.keys()
    ):
        raise ValueError("Unexpected prepared panel")
    diagnostics = prior._load(
        prepared / "diagnostics.json", preparation["diagnostics.json"]
    )
    receptors = {
        pdb: (
            prior._read_length(diagnostics[pdb]["coordinates"], "coordinates"),
            diagnostics[pdb]["oxygen"],
        )
        for pdb in ("1HCK", "1HCL")
    }
    query = phmt.io.load_json(prepared / "disk.json")
    evaluator = PoseEvaluator(query)
    disk = query.interaction_sites[0].shape
    rotations = placement._rotations(
        np.asarray(puw.get_value(disk.normal, to_unit="dimensionless")),
        placement._schedule(),
    )
    panels = {arm: {} for arm in placement._ARMS}
    for arm in panels:
        (output / arm).mkdir()
    for code in panel:
        row = original["panel"][code]
        source = prepared / f"{code}.h5msm"
        system = msm.h5msm.read(source)
        _check_pose(system, row)
        centers = placement._centers(system, diagnostics[code]["placement"])
        variants = placement._variants(system, centers, disk.center, rotations)
        for arm, records in panels.items():
            path = output / arm / source.name
            if arm == "original":
                path.write_bytes(source.read_bytes())
                entry = {**row, "measurements": diagnostics[code]["measurements"]}
            else:
                msm.convert(variants[arm], to_form=str(path))
                saved = msm.h5msm.read(path)
                screen, metrics = cdk._screen(
                    saved, evaluator, receptors, donorless=code == "LZM"
                )
                _check_pose(saved, screen)
                if screen["pairs"] != row["pairs"]:
                    raise ValueError(f"Changed donors in {code}")
                entry = {**row, **screen, "measurements": metrics}
            entry["inspection"] = _choices(entry)
            records[code] = entry
            chosen = entry["inspection"]
            print(
                code,
                arm,
                len(chosen["order"]),
                chosen["contact_first"],
                chosen["reserved"],
                flush=True,
            )
    pins = {}
    for arm, records in panels.items():
        path = output / arm / "orders.json"
        cdk._write(path, records)
        pins[arm] = sha256(path.read_bytes()).hexdigest()
    path = output / "plan.json"
    cdk._write(path, _plan(pins, preparation))
    print(sha256(path.read_bytes()).hexdigest(), "plan.json")


def _preflight(selection, digest):
    plan = prior._load(selection / "plan.json", digest)
    pins = plan["orders_sha256"]
    if set(pins) != set(placement._ARMS) or plan != _plan(pins, plan["preparation"]):
        raise ValueError("Changed transfer plan")
    panel = _panel()
    records = {}
    for arm in placement._ARMS:
        folder = selection / arm
        records[arm] = prior._load(folder / "orders.json", pins[arm])
        if records[arm].keys() != panel.keys():
            raise ValueError("Incomplete transfer panel")
        for code, row in records[arm].items():
            if row["inspection"] != _choices(row):
                raise ValueError(f"Changed choices in {arm} for {code}")
            _check_pose(msm.h5msm.read(folder / f"{code}.h5msm"), row)
    return records


def _evaluate(inspection, rmsds):
    first = cdk._prefix(inspection["contact_first"], rmsds)
    reserved = cdk._prefix(inspection["reserved"], rmsds)
    return {
        "generated": cdk._prefix(list(range(cdk._COUNT)), rmsds),
        "eligible": cdk._prefix(sorted(inspection["order"]), rmsds),
        "contact_first": first,
        "reserved": reserved,
        "changes": priority._changes(first, reserved),
    }


def _readback(root, selection, digest, output):
    records = _preflight(selection, digest)
    target = cdk._core(cdk._chain(root, "1HCK", sources=_SOURCES))
    graph = cdk._helper(root, "run_state_alternates.py", "ccd_graph")
    files = {}
    for arm in placement._ARMS:
        files[arm] = {}
        for code, position in _panel().items():
            row = records[arm][code]
            aligned, fit, errors = cdk._reference(
                root,
                selection / arm,
                code,
                position,
                row,
                target,
                graph,
                sources=_SOURCES,
            )
            results = _evaluate(row["inspection"], errors)
            files[arm][code] = {
                "reference": position[0],
                "calpha_fit": fit,
                "aligned_coordinates": cdk._record(aligned, "coordinates"),
                "rmsds": cdk._record(errors, "rmsd"),
                **results,
            }
            print(arm, code, results["changes"], flush=True)
    path = output / "results.json"
    cdk._write(
        path,
        {
            "selection_sha256": digest,
            "cutoff": cdk._record(2.0, "rmsd"),
            "files": files,
        },
    )
    print(sha256(path.read_bytes()).hexdigest(), "results.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["prepare", "select", "readback"])
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    reading = args.operation == "readback"
    if reading != bool(args.selection) or reading != bool(args.digest):
        parser.error("Supply --selection and --digest only for readback")
    args.output.mkdir()
    with (
        ackredit.session("CDK2 transfer panel"),
        ackredit.capture(args.operation) as capture,
        phmt.attribution(),
    ):
        if reading:
            _readback(args.root, args.selection, args.digest, args.output)
        elif args.operation == "select":
            _select(args.root, args.output)
        else:
            _prepare(args.root, args.output)
        key = "pharmacophoremt:comparison:software:rdkit:" + rdkit.__version__
        ackredit.register_item(
            id=key,
            type="software",
            title="RDKit: Open-source cheminformatics",
            version=rdkit.__version__,
            url="https://www.rdkit.org",
        )
        with ackredit.scope("devtools.compare_cdk2_transfer." + args.operation):
            ackredit.track_item(
                key, roles=["executed_software"], context={"operation": args.operation}
            )
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
