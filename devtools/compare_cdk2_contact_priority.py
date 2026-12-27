"""Measure the effect of removing CDK2 contact priority at fixed inspection budgets.

Run select and freeze its digest before readback as described in
devguide/pose_inspection_plan.md. Both stages reuse archived measurements.
"""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from devtools import compare_cdk2_placement as placement
from devtools import compare_cdk2_ties as ties
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk

_TIES = "phmt-cdk2-ties-20261226.fBS8KRnc"
_ORDERS = "552ba10464b41b6b1002e1817019cce412ba3bc95e8d6be82985d995ac1ae2e0"
_RESULTS = "bd1b37f56ff8c433b6366fc8d7ff33b027a4d754f54cf1de13f87439db3ac5ce"


def _select_file(row):
    methods = row["methods"]
    groups = {g["name"]: g["indices"] for g in methods["shared"]["groups"]}
    common, other, fallback = (groups[k] for k in ("common", "other", "fallback"))
    eligible = sorted(common + other + fallback)
    if len(set(eligible)) != len(eligible):
        raise ValueError("Overlapping contact groups")
    minimum = prior._read_length(row["minimum"], "minimum")
    raw = ties._rank([("all", eligible)], minimum)
    # Applying each priority must reproduce the whole archived order, including
    # the order of poses beyond both inspection budgets.
    shared = {i: p for p, ids in enumerate((common, other, fallback)) for i in ids}
    priority = {"shared": shared, "either": {i: p == 2 for i, p in shared.items()}}
    cases = {}
    for key, order in raw["orders"].items():
        orders = {"none": order}
        for name, ranks in priority.items():
            orders[name] = sorted(order, key=ranks.__getitem__)
            if orders[name] != methods[name]["orders"][key]:
                raise ValueError(f"Changed {name} order for {key}")
        choices = placement._choices(orders)
        for name in priority:
            if choices[name] != methods[name]["choices"][key]:
                raise ValueError(f"Changed {name} choices for {key}")
        cases[key] = {"orders": orders, "choices": choices}
    return {"groups": groups, "cases": cases}


def _select(root):
    original = prior._load(root / _TIES / "orders.json", _ORDERS)
    if original != ties._select(root):
        raise ValueError("Changed contact groups or minima")
    return {
        "grouped_orders_sha256": _ORDERS,
        "source_orders": original["source_orders"],
        "files": {
            arm: {code: _select_file(row) for code, row in panel.items()}
            for arm, panel in original["files"].items()
        },
    }


def _changes(grouped, raw):
    old, new = set(grouped["recovered"]), set(raw["recovered"])
    return {
        "gained": sorted(new - old),
        "lost": sorted(old - new),
        "coverage_delta": int(bool(new)) - int(bool(old)),
        "incoming": [i for i in raw["indices"] if i not in grouped["indices"]],
        "outgoing": [i for i in grouped["indices"] if i not in raw["indices"]],
    }


def _evaluate(case, errors, original, key):
    methods = prior._recovery(case, errors)
    changes = {}
    for name in ties._METHODS:
        if methods[name] != original[name][key]:
            raise ValueError(f"Changed {name} recovery for {key}")
        changes[name] = {
            budget: _changes(grouped, methods["none"]["prefixes"][budget])
            for budget, grouped in methods[name]["prefixes"].items()
        }
    return {"methods": methods, "changes": changes}


def _readback(root, selection, digest):
    frozen = prior._load(selection, digest)
    if frozen != _select(root):
        raise ValueError("Changed contact priorities or inspection orders")
    original = prior._load(root / _TIES / "results.json", _RESULTS)
    if original["selection_sha256"] != _ORDERS:
        raise ValueError("Unpaired contact recovery")
    pins = ties._pins(root)
    files = {}
    for arm, panel in frozen["files"].items():
        path = f"readback/{arm}/results.json"
        reference = prior._load(root / ties._RUN / path, pins[path])
        if (
            reference["orders_sha256"] != frozen["source_orders"][arm]
            or reference["panel"].keys() != panel.keys()
        ):
            raise ValueError(f"Unpaired crystal results for {arm}")
        files[arm] = {}
        for code, row in panel.items():
            errors = prior._read_length(reference["panel"][code]["rmsds"], "rmsd")
            saved = original["files"][arm][code]
            files[arm][code] = {
                key: _evaluate(case, errors, saved, key)
                for key, case in row["cases"].items()
            }
    return {
        "selection_sha256": digest,
        "grouped_results_sha256": _RESULTS,
        "cutoff": cdk._record(2.0, "rmsd"),
        "files": files,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["select", "readback"])
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    reading = args.operation == "readback"
    if reading != bool(args.selection) or reading != bool(args.digest):
        parser.error("Supply --selection and --digest only for readback")
    if reading:
        result = _readback(args.root, args.selection, args.digest)
    else:
        result = _select(args.root)
    raw = (
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(sha256(raw).hexdigest(), args.output.name)


if __name__ == "__main__":
    main()
