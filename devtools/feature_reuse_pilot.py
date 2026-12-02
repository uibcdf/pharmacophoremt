"""Run or compare the two arms of the fixed molecular feature-reuse pilot."""

import argparse
import hashlib
import json
import os
import sys
import tracemalloc
from importlib.metadata import version
from pathlib import Path
from time import perf_counter_ns, process_time_ns

from devtools.feature_reuse_plan import ROOT, verify_inputs

_PLAN = ROOT / "devguide/evidence/feature_reuse_profile_plan_20261108.json"
_ARM_SCHEMA = "pharmacophoremt.dev.feature_reuse_pilot_arm@1"
_RESULT_SCHEMA = "pharmacophoremt.dev.feature_reuse_pilot_result@1"
_PREPARATION = ("imports", "snapshots", "reference_inventories")


def _canonical(document):
    return json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _binding(plan, raw, verified, *, pair=None):
    if pair is None:
        pilot = plan["admission_pilot"]
        case = next(
            row
            for row in plan["pairs"]
            if row["cid"] == pilot["cid"] and row["workload"] == pilot["workload"]
        )
        occurrence = {}
    else:
        case = pair
        occurrence = {key: pair[key] for key in ("pair_key", "repeat", "arm_order")}
    return {
        "plan_sha256": hashlib.sha256(raw).hexdigest(),
        **occurrence,
        "cid": case["cid"],
        "workload": case["workload"],
        "queries": case["queries"],
        "snapshots": [
            {key: record[key] for key in ("cid", "bytes", "sha256")}
            for record in verified
        ],
    }


def _clock(timed):
    return (perf_counter_ns(), process_time_ns()) if timed else None


def _elapsed(start):
    if start is None:
        return None
    wall, cpu = start
    cpu_ns = process_time_ns() - cpu
    return {"wall_ns": perf_counter_ns() - wall, "cpu_ns": cpu_ns}


def _run_arm(arm, plan, binding, verified, *, timed=False, tracked=False):
    if timed and (
        tracked
        or sys.getprofile() is not None
        or sys.gettrace() is not None
        or tracemalloc.is_tracing()
    ):
        raise ValueError("Timing requires attribution, profiling and tracing disabled")
    started = _clock(timed)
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

    preparation = {"imports": _elapsed(started)}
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
    with phmt.attribution(enabled=tracked):
        started = _clock(timed)
        source = msm.h5msm.read(paths[cid])
        reference_systems = {
            row["cid"]: msm.h5msm.read(paths[row["cid"]]) for row in plan["references"]
        }
        preparation["snapshots"] = _elapsed(started)
        started = _clock(timed)
        references = {
            row["key"]: extract(reference_systems[row["cid"]], row["cid"])
            for row in plan["references"]
        }
        preparation["reference_inventories"] = _elapsed(started)
        del reference_systems
        before_references = detached(references)
        before_coordinates = _source_coordinates(source)
        reused, inventory_build = None, None
        if arm == "reused":
            started = _clock(timed)
            reused = extract(source, cid)
            inventory_build = _elapsed(started)
        extractions = int(reused is not None)
        queries = []
        query_times = []
        for request in binding["queries"]:
            inventory, extraction = reused, None
            if inventory is None:
                started = _clock(timed)
                inventory = extract(source, cid)
                extraction = _elapsed(started)
                extractions += 1
            before_inventory = detached(inventory)
            key = request["reference"]
            started = _clock(timed)
            native = _native_query(
                source,
                {"key": key, "inventory": references[key]},
                inventory,
                source_options,
                proposal,
                placement,
            )
            native_time = _elapsed(started)
            if timed:
                query_times.append(
                    {
                        "key": request["key"],
                        "extraction": extraction,
                        "native": native_time,
                    }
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

    result = {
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
    if timed:
        result["timing"] = {
            "preparation": preparation,
            "inventory_build": inventory_build,
            "queries": query_times,
        }
    return result


def _interval(record):
    if (
        not isinstance(record, dict)
        or record.keys() != {"wall_ns", "cpu_ns"}
        or any(type(value) is not int or value < 0 for value in record.values())
    ):
        raise ValueError("Timing intervals require nonnegative integer nanoseconds")
    return record


def _total(intervals):
    return {
        key: sum(interval[key] for interval in intervals)
        for key in ("wall_ns", "cpu_ns")
    }


def _timing_summary(name, timing, request_keys):
    preparation = {key: _interval(timing["preparation"][key]) for key in _PREPARATION}
    inventory_build = timing["inventory_build"]
    if name == "reused":
        _interval(inventory_build)
    elif inventory_build is not None:
        raise ValueError("The fresh arm must time extraction inside each query")
    if [row["key"] for row in timing["queries"]] != request_keys:
        raise ValueError(f"The {name} arm timing queries differ from the pilot binding")
    queries = []
    for row in timing["queries"]:
        native = _interval(row["native"])
        intervals = [native]
        if name == "fresh":
            intervals.append(_interval(row["extraction"]))
        elif row["extraction"] is not None:
            raise ValueError("A reused query cannot include another source extraction")
        queries.append({**row, "complete": _total(intervals)})
    query_costs = [row["complete"] for row in queries]
    return {
        "preparation": preparation,
        "inventory_build": inventory_build,
        "queries": queries,
        "first_request": query_costs[0],
        "subsequent_requests": _total(query_costs[1:]),
        "total": _total(
            query_costs if inventory_build is None else [inventory_build, *query_costs]
        ),
    }


def _compare(plan, binding, fresh, reused, *, require_pilot_fit=True):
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
    if require_pilot_fit:
        aspirin = next(
            row for row in summaries if row["reference"] == "aspirin-acceptors"
        )
        if not any(pose["status"] == "matched" for pose in aspirin["checked_poses"]):
            raise ValueError(
                "The aspirin self-query did not produce a matched checked pose"
            )

    result = {
        "schema": _RESULT_SCHEMA,
        "binding": binding,
        "runtime": fresh["runtime"],
        "native_evidence_equal": True,
        "outer_source_extractions": expected_counts,
        "timed_samples": 0,
        "queries": summaries,
    }
    arm_timing = {"fresh": fresh.get("timing"), "reused": reused.get("timing")}
    if any(timing is not None for timing in arm_timing.values()):
        if any(timing is None for timing in arm_timing.values()):
            raise ValueError("The measured comparison requires timing in both arms")
        keys = [key for key, _ in request_keys]
        result["timed_samples"] = 1
        result["timing"] = {
            "included_in_schedule": False,
            **{
                name: _timing_summary(name, timing, keys)
                for name, timing in arm_timing.items()
            },
        }
    return result


def _receive_attribution(plan, binding, inputs, output):
    raw = (output / "reused.json").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    expected = json.loads(raw)
    comparison = json.loads((output / "compare.json").read_bytes())
    if (
        comparison["schema"] != _RESULT_SCHEMA
        or comparison["timed_samples"] != 1
        or comparison["native_evidence_equal"] is not True
        or comparison["arm_sha256"]["reused"] != digest
        or _canonical(comparison["binding"]) != _canonical(binding)
    ):
        raise ValueError("Attribution requires a verified measured reused arm")

    import ackredit

    import pharmacophoremt as phmt
    from pharmacophoremt._ackredit import attributed

    with ackredit.session("Molecular feature reuse"), phmt.attribution():
        observed = attributed()(_run_arm)("reused", plan, binding, inputs, tracked=True)
    for key in (
        "binding",
        "runtime",
        "references",
        "queries",
        "outer_source_extractions",
    ):
        if _canonical(expected[key]) != _canonical(observed[key]):
            raise ValueError(
                f"Untimed attribution differs from the measured arm in {key}"
            )
    capture = observed["attribution"]
    if capture["status"] != "captured" or not capture["references"]["uses"]:
        raise ValueError("The untimed workload did not capture actual attribution uses")
    return {
        "schema": "pharmacophoremt.dev.feature_reuse_attribution@1",
        "arm_sha256": digest,
        "native_evidence_equal": True,
        "attribution": capture,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fresh", "reused", "compare", "attribution"))
    parser.add_argument("snapshot_root", type=Path)
    parser.add_argument("output", type=Path, help="existing private pilot directory")
    parser.add_argument("--timed", action="store_true", help="measure a single arm")
    parser.add_argument("--pair", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        if args.timed and args.stage not in ("fresh", "reused"):
            raise ValueError("Only fresh and reused arm executions accept --timed")
        if args.pair is not None and not args.timed:
            raise ValueError("A scheduled pair requires a timed arm execution")
        if not args.output.is_dir():
            raise ValueError("Choose an existing private pilot directory")
        destination = args.output / f"{args.stage}.json"
        if destination.exists():
            raise ValueError(f"Pilot output already exists: {destination}")
        raw = _PLAN.read_bytes()
        plan = json.loads(raw)
        inputs = verify_inputs(plan, snapshot_root=args.snapshot_root)
        case = None
        if args.pair is not None:
            case = next(
                (row for row in plan["pairs"] if row["pair_key"] == args.pair), None
            )
            if case is None:
                raise ValueError(f"Unknown scheduled pair: {args.pair}")
        binding = _binding(plan, raw, inputs, pair=case)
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
        elif args.stage == "attribution":
            result = _receive_attribution(plan, binding, inputs, args.output)
            verify_inputs(plan, snapshot_root=args.snapshot_root)
        else:
            result = _run_arm(args.stage, plan, binding, inputs, timed=args.timed)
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
