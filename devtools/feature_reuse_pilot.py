"""Run or compare the two arms of the fixed molecular feature-reuse pilot."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version
from pathlib import Path

from devtools.feature_reuse_plan import ROOT, verify_inputs

_PLAN = ROOT / "devguide/evidence/feature_reuse_profile_plan_20261108.json"
_ARM_SCHEMA = "pharmacophoremt.dev.feature_reuse_pilot_arm@1"
_RESULT_SCHEMA = "pharmacophoremt.dev.feature_reuse_pilot_result@1"


def _canonical(document):
    return json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _binding(plan, raw, verified):
    pilot = plan["admission_pilot"]
    case = next(
        pair
        for pair in plan["pairs"]
        if pair["cid"] == pilot["cid"] and pair["workload"] == pilot["workload"]
    )
    return {
        "plan_sha256": hashlib.sha256(raw).hexdigest(),
        "cid": pilot["cid"],
        "workload": pilot["workload"],
        "queries": case["queries"],
        "snapshots": [
            {key: record[key] for key in ("cid", "bytes", "sha256")}
            for record in verified
        ],
    }


def _run_arm(arm, plan, binding, verified):
    import molsysmt as msm
    import numpy as np

    import pharmacophoremt as phmt
    from pharmacophoremt import pyunitwizard as puw
    from pharmacophoremt._private.molsysmt import detached
    from pharmacophoremt.modeler import get_features
    from phmt_test_support.feature_reuse_experiment import (
        _native_query,
        _source_coordinates,
        _workflow_options,
    )

    paths = {row["cid"]: row["path"] for row in verified}
    expected_counts = {
        row["cid"]: row["expected_acceptor_features"] for row in plan["source_records"]
    }
    families = tuple(plan["requested_families"])
    source_options = plan["source_options"]
    settings = dict(plan["settings"])
    for key in ("distance_tolerance", "direction_tolerance"):
        record = settings[key]
        settings[key] = puw.quantity(record["value"], record["unit"])
    proposal, placement = _workflow_options(source_options, families, settings)

    def extract(system, cid):
        inventory = get_features(system, features=families, **source_options)
        if len(inventory["features"]) != expected_counts[cid]:
            raise ValueError(f"Unexpected number of source features for CID {cid}")
        return inventory

    cid = binding["cid"]
    with phmt.attribution(enabled=False):
        references = {
            row["key"]: extract(msm.h5msm.read(paths[row["cid"]]), row["cid"])
            for row in plan["references"]
        }
        before_references = detached(references)
        source = msm.h5msm.read(paths[cid])
        before_coordinates = _source_coordinates(source)
        reused = extract(source, cid) if arm == "reused" else None
        extractions = int(reused is not None)
        queries = []
        for request in binding["queries"]:
            inventory = reused
            if inventory is None:
                inventory = extract(source, cid)
                extractions += 1
            before_inventory = detached(inventory)
            key = request["reference"]
            native = _native_query(
                source,
                {"key": key, "inventory": references[key]},
                inventory,
                source_options,
                proposal,
                placement,
            )
            if detached(inventory) != before_inventory:
                raise ValueError("Native query changed the source inventory")
            if detached(references) != before_references:
                raise ValueError("Native query changed a reference inventory")
            if not np.array_equal(_source_coordinates(source), before_coordinates):
                raise ValueError("Native query changed the source coordinates")
            queries.append(
                {**request, "source_inventory": before_inventory, "native": native}
            )

    return {
        "schema": _ARM_SCHEMA,
        "arm": arm,
        "pid": os.getpid(),
        "binding": binding,
        "runtime": {
            "python": sys.version,
            "pharmacophoremt": phmt.__version__,
            "provider_versions": {
                name: version(name)
                for name in (
                    "molsysmt",
                    "rdkit",
                    "numpy",
                    "scipy",
                    "networkx",
                    "argdigest",
                    "depdigest",
                    "pyunitwizard",
                    "smonitor",
                )
            },
        },
        "outer_source_extractions": extractions,
        "references": before_references,
        "queries": queries,
    }


def _compare(plan, binding, fresh, reused):
    request_keys = [(row["key"], row["reference"]) for row in binding["queries"]]
    expected_counts = {"fresh": len(request_keys), "reused": 1}
    for name, arm in (("fresh", fresh), ("reused", reused)):
        if arm["schema"] != _ARM_SCHEMA or arm["arm"] != name:
            raise ValueError(f"Invalid {name} arm identity")
        if _canonical(arm["binding"]) != _canonical(binding):
            raise ValueError(f"The {name} arm belongs to a different pilot binding")
        observed = [(row["key"], row["reference"]) for row in arm["queries"]]
        if observed != request_keys:
            raise ValueError(f"The {name} arm has missing or reordered queries")
        requests = arm["outer_source_extractions"]
        if type(requests) is not int or requests != expected_counts[name]:
            raise ValueError(f"Unexpected outer source extraction count in {name}")
    if fresh["pid"] == reused["pid"]:
        raise ValueError("Pilot arms must come from separate processes")
    for key in ("runtime", "references", "queries"):
        if _canonical(fresh[key]) != _canonical(reused[key]):
            raise ValueError(f"Native pilot arms differ in {key}")

    limit = plan["settings"]["max_placements"]
    summaries = []
    for row in fresh["queries"]:
        native = row["native"]
        proposals, placements = native["proposals"], native["placement_report"]
        if proposals["complete"] is not True or placements["complete"] is not True:
            raise ValueError(f"Incomplete native work for {row['key']}")
        proposed = len(proposals["correspondences"])
        selected = min(limit, proposed)
        if placements["n_fits"] != selected or len(native["native_evaluations"]) != len(
            placements["accepted_placements"]
        ):
            raise ValueError(f"Native work counts differ for {row['key']}")
        summaries.append(
            {
                "key": row["key"],
                "reference": row["reference"],
                "proposal_complete": proposals["complete"],
                "proposed_mappings": proposed,
                "selected_mappings": selected,
                "omitted_mappings": proposed - selected,
                "checked_poses": [
                    {
                        "status": evaluation["native_result"]["status"],
                        "score_method": evaluation["score_method"],
                        "score": evaluation["ranking_score"],
                    }
                    for evaluation in native["native_evaluations"]
                ],
            }
        )
    aspirin = next(row for row in summaries if row["reference"] == "aspirin-acceptors")
    if not any(pose["status"] == "matched" for pose in aspirin["checked_poses"]):
        raise ValueError(
            "The aspirin self-query did not produce a matched checked pose"
        )

    return {
        "schema": _RESULT_SCHEMA,
        "binding": binding,
        "runtime": fresh["runtime"],
        "native_evidence_equal": True,
        "outer_source_extractions": expected_counts,
        "timed_samples": 0,
        "queries": summaries,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fresh", "reused", "compare"))
    parser.add_argument("snapshot_root", type=Path)
    parser.add_argument("output", type=Path, help="existing private pilot directory")
    args = parser.parse_args(argv)
    try:
        if not args.output.is_dir():
            raise ValueError("Choose an existing private pilot directory")
        destination = args.output / f"{args.stage}.json"
        if destination.exists():
            raise ValueError(f"Pilot output already exists: {destination}")
        raw = _PLAN.read_bytes()
        plan = json.loads(raw)
        inputs = verify_inputs(plan, snapshot_root=args.snapshot_root)
        binding = _binding(plan, raw, inputs)
        if args.stage == "compare":
            arm_bytes = {
                stage: (args.output / f"{stage}.json").read_bytes()
                for stage in plan["admission_pilot"]["arm_order"]
            }
            result = _compare(
                plan,
                binding,
                json.loads(arm_bytes["fresh"]),
                json.loads(arm_bytes["reused"]),
            )
            result["arm_sha256"] = {
                stage: hashlib.sha256(raw_arm).hexdigest()
                for stage, raw_arm in arm_bytes.items()
            }
        else:
            result = _run_arm(args.stage, plan, binding, inputs)
            verify_inputs(plan, snapshot_root=args.snapshot_root)
        report = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
        with destination.open("x", encoding="utf-8") as stream:
            stream.write(report)
    except (KeyError, OSError, TypeError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
