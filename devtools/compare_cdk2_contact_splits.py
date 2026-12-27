"""Divide five CDK2 inspection places between poses with and without contacts.

Freeze every split with select before joining crystal errors with readback.
See devguide/pose_inspection_plan.md for the paired comparisons.
"""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from devtools import compare_cdk2_contact_priority as priority
from devtools import compare_cdk2_ties as ties
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk

_RUN = "phmt-cdk2-priority-20261226.H3pjPWdQ"
_ORDERS = "b2e4cc6c0427d16215b4e44cd05f5cb0a245c1ceef0b415002ab5147ec11181e"
_RESULTS = "5dce387a71772136b237935c453567897c333c25b062a5b7b30fbf3fc318162a"
_BUDGET = 5


def _splits(order, fallback):
    """Keep both groups in their original order and transfer unused places."""
    boundary = len(order) - len(fallback)
    contacts, rest = order[:boundary], order[boundary:]
    if len(order) < _BUDGET or len(set(order)) != len(order):
        raise ValueError("Expected at least five distinct eligible poses")
    if set(rest) != set(fallback):
        raise ValueError("Expected all poses without contacts at the end")
    baseline = order[:_BUDGET]
    choices = {}
    for requested in range(_BUDGET + 1):
        # Respect the minimum forced by a short fallback list and the
        # maximum allowed by the available contacts.
        used = min(len(contacts), max(requested, _BUDGET - len(rest)))
        indices = contacts[:used] + rest[: _BUDGET - used]
        choices[str(requested)] = {
            "contacts": used,
            "fallback": _BUDGET - used,
            "indices": indices,
            "incoming": [i for i in indices if i not in baseline],
            "outgoing": [i for i in baseline if i not in indices],
        }
    return choices


def _select_file(row):
    cases = {}
    for key, case in row["cases"].items():
        cases[key] = {}
        for method in ties._METHODS:
            choices = _splits(case["orders"][method], row["groups"]["fallback"])
            if choices["5"]["indices"] != case["choices"][method]["5"]:
                raise ValueError(f"Changed {method} choices for {key}")
            cases[key][method] = choices
    return cases


def _select(root):
    original = prior._load(root / _RUN / "orders.json", _ORDERS)
    if original != priority._select(root):
        raise ValueError("Changed contact priorities or orders")
    return {
        "priority_orders_sha256": _ORDERS,
        "source_orders": original["source_orders"],
        "files": {
            arm: {code: _select_file(row) for code, row in panel.items()}
            for arm, panel in original["files"].items()
        },
    }


def _evaluate(choices, errors, baseline):
    orders = {q: choice["indices"] for q, choice in choices.items()}
    measured = prior._recovery({"orders": orders}, errors)
    if measured["5"]["prefixes"]["5"] != baseline:
        raise ValueError("Changed contact-first recovery")
    results = {}
    for q, record in measured.items():
        prefix = record["prefixes"]["5"]
        changes = priority._changes(baseline, prefix)
        if any(changes[k] != choices[q][k] for k in ("incoming", "outgoing")):
            raise ValueError("Changed substitutions")
        results[q] = {**prefix, **changes}
    return results


def _readback(root, selection, digest):
    frozen = prior._load(selection, digest)
    if frozen != _select(root):
        raise ValueError("Changed contact allocations or choices")
    original = prior._load(root / _RUN / "results.json", _RESULTS)
    if original["selection_sha256"] != _ORDERS:
        raise ValueError("Unpaired contact results")
    pins = ties._pins(root)
    files = {}
    for arm, panel in frozen["files"].items():
        path = f"readback/{arm}/results.json"
        ref = prior._load(root / ties._RUN / path, pins[path])
        if (
            ref["orders_sha256"] != frozen["source_orders"][arm]
            or ref["panel"].keys() != panel.keys()
        ):
            raise ValueError(f"Unpaired crystal results for {arm}")
        files[arm] = {}
        for code, cases in panel.items():
            errors = prior._read_length(ref["panel"][code]["rmsds"], "rmsd")
            saved = original["files"][arm][code]
            files[arm][code] = {
                key: {
                    method: _evaluate(
                        choices, errors, saved[key]["methods"][method]["prefixes"]["5"]
                    )
                    for method, choices in methods.items()
                }
                for key, methods in cases.items()
            }
    return {
        "selection_sha256": digest,
        "priority_results_sha256": _RESULTS,
        "cutoff": cdk._record(2.0, "rmsd"),
        "files": files,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    stages.add_parser("select")
    read = stages.add_parser("readback")
    read.add_argument("--selection", type=Path, required=True)
    read.add_argument("--digest", required=True)
    for stage in stages.choices.values():
        stage.add_argument("root", type=Path)
        stage.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.stage == "select":
        result = _select(args.root)
    else:
        result = _readback(args.root, args.selection, args.digest)
    raw = (
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(sha256(raw).hexdigest(), args.output.name)


if __name__ == "__main__":
    main()
