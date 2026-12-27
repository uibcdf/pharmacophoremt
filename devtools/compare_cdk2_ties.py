"""Break CDK2 contact ties with the smaller of two receptor minima.

Use the two stages in devguide/pose_inspection_plan.md. Selection only needs
the archived screens. Readback checks the frozen orders before loading errors.
"""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

from devtools import compare_cdk2_placement as placement
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk

_RUN = "phmt-cdk2-placement-20261226.OE656XVP"
_MANIFEST = "ae6cdb730651ff2113f2f1574f442ce382ee570e5802d63a081693a066041d58"
_METHODS = ("shared", "either")


def _minimum(measurements):
    distances = []
    for pdb in ("1HCK", "1HCL"):
        values = prior._read_length(measurements[pdb]["minimum"], "minimum")
        if (
            values.shape != (cdk._COUNT,)
            or not np.isfinite(values).all()
            or (values < 0).any()
        ):
            raise ValueError(f"Expected all heavy-atom minima for {pdb}")
        distances.append(values)
    return np.minimum(*distances)


def _rank(groups, minimum):
    file_order, separated, allocation = [], [], []
    for name, indices in groups:
        slots = {
            str(n): min(len(indices), max(0, n - len(file_order))) for n in cdk._BUDGETS
        }
        allocation.append({"name": name, "indices": indices, "slots": slots})
        file_order.extend(indices)
        separated.extend(sorted(indices, key=lambda i: (-minimum[i], i)))
    orders = {"file": file_order, "separation": separated}
    return {
        "groups": allocation,
        "orders": orders,
        "choices": placement._choices(orders),
    }


def _select_file(row):
    original = prior._checked_orders(
        row["contacts"]["1HCK"], row["contacts"]["1HCL"], row["orders"], row["choices"]
    )
    minimum = _minimum(row["measurements"])
    common, other, contacts, fallback = [], [], [], []
    for i, reason in enumerate(original["reasons"]):
        if reason == "primary_veto":
            continue
        if reason == "fallback":
            fallback.append(i)
        else:
            contacts.append(i)
            (common if reason == "same_donor" else other).append(i)
    groups = {
        "shared": [("common", common), ("other", other), ("fallback", fallback)],
        "either": [("contact", contacts), ("fallback", fallback)],
    }
    methods = {key: _rank(group, minimum) for key, group in groups.items()}
    for key, case in methods.items():
        if case["orders"]["file"] != original["orders"][key]:
            raise ValueError(f"Changed {key} contact groups")
    return {"minimum": cdk._record(minimum, "minimum"), "methods": methods}


def _pins(root):
    path = cdk._checked(root / _RUN / "SHA256SUMS", _MANIFEST)
    return {
        name: digest
        for digest, name in (
            line.split(maxsplit=1) for line in path.read_text().splitlines()
        )
    }


def _select(root):
    pins = _pins(root)
    plan = prior._load(root / _RUN / "freeze/plan.json", pins["freeze/plan.json"])
    if plan != placement._plan(plan["orders_sha256"]):
        raise ValueError("Changed CDK2 placement schedule")
    files = {}
    for arm in placement._ARMS:
        path = f"freeze/{arm}/orders.json"
        data = prior._load(root / _RUN / path, pins[path])
        if (
            pins[path] != plan["orders_sha256"][arm]
            or data["panel"].keys() != cdk._PANEL.keys()
        ):
            raise ValueError(f"Unpaired CDK2 orders for {arm}")
        files[arm] = {code: _select_file(row) for code, row in data["panel"].items()}
    return {
        "manifest": _MANIFEST,
        "source_orders": plan["orders_sha256"],
        "files": files,
    }


def _bounds(groups, hits):
    # Only a partially inspected group can change the count at a cutoff.
    counts = {str(n): [0, 0] for n in cdk._BUDGETS}
    offset, ranks = 0, None
    for group in groups:
        size = len(group["indices"])
        close = len(hits.intersection(group["indices"]))
        missed = size - close
        if close and ranks is None:
            ranks = [offset + 1, offset + missed + 1]
        for budget, slots in group["slots"].items():
            counts[budget][0] += max(0, slots - missed)
            counts[budget][1] += min(slots, close)
        offset += size
    return {"counts": counts, "first_recovery_rank": ranks}


def _evaluate(case, errors, original):
    methods = prior._recovery(case, errors)
    if any(original[k] != v for k, v in methods["file"].items()):
        raise ValueError("Changed file-order recovery")
    bounds = _bounds(case["groups"], set(np.flatnonzero(errors <= 2.0)))
    changes = {}
    for budget in bounds["counts"]:
        old, new = (
            set(methods[k]["prefixes"][budget]["recovered"])
            for k in ("file", "separation")
        )
        changes[budget] = {"gained": sorted(new - old), "lost": sorted(old - new)}
    return {**methods, "changes": changes, "bounds": bounds}


def _readback(root, selection, digest):
    frozen = prior._load(selection, digest)
    if frozen != _select(root):
        raise ValueError("Changed orders or group allocation")
    pins = _pins(root)
    files = {}
    for arm, panel in frozen["files"].items():
        path = f"readback/{arm}/results.json"
        reference = prior._load(root / _RUN / path, pins[path])
        if (
            reference["orders_sha256"] != frozen["source_orders"][arm]
            or reference["panel"].keys() != panel.keys()
        ):
            raise ValueError(f"Unpaired crystal results for {arm}")
        files[arm] = {}
        for code, row in panel.items():
            saved = reference["panel"][code]
            errors = prior._read_length(saved["rmsds"], "rmsd")
            files[arm][code] = {
                m: _evaluate(row["methods"][m], errors, saved["methods"][m])
                for m in _METHODS
            }
    return {
        "selection_sha256": digest,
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
