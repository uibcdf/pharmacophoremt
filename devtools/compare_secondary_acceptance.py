"""Compare secondary acceptance and shared donors on the two frozen panels.

See devguide/pose_inspection_plan.md. Select in original structure order
before joining any crystal errors. All ranks are one-based within a compound.
"""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

from devtools.run_cdk2_pose_inspection import _orders, _prefix, _record
from pharmacophoremt import pyunitwizard as puw

_T4 = "phmt-l99a-m102q-pilot-paused-20261205.VDtoK6kn/run"
_CDK = "phmt-cdk2-inspection-20261226.f8u7BnUm"
_CONTACTS = "phmt-t4-paired-donors-20261226.12OBIZUA/choices.json"
_PRIORITY = "phmt-t4-donor-priority-20261226.ovcK67LJ/orders.json"
_PANEL = f"{_CDK}/freeze/orders.json"
_SELECTION = {
    _CONTACTS: "9c898476e0a448d30cd2fa143095d8e70ba404525872eb50183fc25933db6e77",
    _PRIORITY: "63bf23fe4fd95326a8d6aed563885b062962ee5f8196f25b6797e6f70934a02e",
    _PANEL: "2547e6379c8bdacdfd8c20995d84a914516f61eb210780214d6ac387e8992efd",
}
_T4_RESULTS = f"{_T4}/result.json"
_CDK_RESULTS = f"{_CDK}/evaluation/results.json"
_RESULTS = {
    _T4_RESULTS: "7a97d015acea20e43034274d1aac606fd07146537c6c46f062333b90aa1ada3e",
    _CDK_RESULTS: "8427d90234717fd194c7b41e7deabac14e2e2bc006b05a5004a41db7d14c51f0",
}
_BUDGETS = (1, 5)


def _load(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"Digest mismatch for {path.name}")
    return json.loads(raw)


def _read_length(record, field):
    quantity = puw.QuantityRecord.from_dict(record).to_quantity(
        field=field, unit="angstrom"
    )
    return np.asarray(puw.get_value(quantity, to_unit="angstrom"))


def _donors(row):
    # None denotes a completed rejection. [] is an accepted pose with no contact.
    if row is None:
        return None
    if not isinstance(row, list) or any(type(i) is not int or i < 0 for i in row):
        raise ValueError("Invalid donor indices")
    return set(row)


def _reason(left, right):
    if left is None:
        return "primary_veto"
    if not (left or right):
        return "fallback"
    if right is None:
        return "secondary_veto"
    if left & right:
        return "same_donor"
    if left and right:
        return "different_donors"
    return "primary_only" if left else "secondary_only"


def _rank(primary, secondary):
    """Prioritize contacts accepted in both receptors, regardless of donor identity."""
    left = [_donors(x) for x in primary]
    right = [_donors(x) for x in secondary]
    reasons = [_reason(a, b) for a, b in zip(left, right, strict=True)]
    orders = _orders(left, right)
    # Split just the contact prefix, preserving the entire fallback sequence.
    contacts = [i for i in orders["either"] if reasons[i] != "fallback"]
    accepted = [i for i in contacts if right[i] is not None]
    vetoed = [i for i in contacts if right[i] is None]
    orders["both"] = accepted + vetoed + orders["either"][len(contacts) :]
    choices = {
        method: {str(b): ids[:b] for b in _BUDGETS} for method, ids in orders.items()
    }
    ranks = {
        method: {i: r for r, i in enumerate(ids, 1)} for method, ids in orders.items()
    }
    moved = []
    for i in contacts:
        positions = {method: rank[i] for method, rank in ranks.items()}
        if len(set(positions.values())) > 1:
            moved.append(
                {"structure_index": i, "reason": reasons[i], "ranks": positions}
            )
    return {"orders": orders, "choices": choices, "reasons": reasons, "moved": moved}


def _checked_orders(left, right, prior, choices):
    if len(left) != 96 or len(right) != 96:
        raise ValueError("Expected two complete 96-pose screens")
    result = _rank(left, right)
    for name in ("either", "shared"):
        if (
            result["orders"][name] != prior[name]
            or result["choices"][name] != choices[name]
        ):
            raise ValueError(f"Changed historical {name} order or prefix")
    return result


def _select(root):
    paired = _load(root / _CONTACTS, _SELECTION[_CONTACTS])
    original = _load(root / _PRIORITY, _SELECTION[_PRIORITY])
    cdk = _load(root / _PANEL, _SELECTION[_PANEL])["panel"]
    if (
        paired["panels"].keys() != original["panels"].keys()
        or len(cdk) != 4
        or len(paired["panels"]) != 5
        or original["inputs"][_CONTACTS] != _SELECTION[_CONTACTS]
        or not np.array_equal(
            _read_length(paired["window"], "donor_oxygen"), [2.5, 3.5]
        )
    ):
        raise ValueError("Unexpected donor panel")
    t4 = {}
    for key, panel in paired["panels"].items():
        rows = panel["rows"]
        if any(
            (x["file_position"], x["structure_index"]) != (i + 1, i)
            for i, x in enumerate(rows)
        ):
            raise ValueError("Changed T4 structure order")
        prior = original["panels"][key]
        choices = {
            m: {b: c[m] for b, c in prior["choices"].items()} for m in prior["orders"]
        }
        ranked = _checked_orders(
            [r["donors"]["1LGU"] for r in rows],
            [r["donors"]["1LI2"] for r in rows],
            prior["orders"],
            choices,
        )
        t4[key] = {
            "name": panel["name"],
            "pose_sha256": paired["inputs"][f"{_T4}/{key}-oriented.h5msm"],
            **ranked,
        }
    kinase = {}
    for code, panel in cdk.items():
        ranked = _checked_orders(
            panel["contacts"]["1HCK"],
            panel["contacts"]["1HCL"],
            panel["orders"],
            panel["choices"],
        )
        kinase[code] = {"inchikey": panel["inchikey"], **ranked}
    return {"inputs": _SELECTION, "T4": t4, "CDK2": kinase}


def _recovery(row, errors):
    if errors.shape != (96,) or not np.isfinite(errors).all() or (errors < 0).any():
        raise ValueError("Invalid reference errors")
    rmsds = errors.tolist()
    return {
        method: {
            "first_recovery_rank": _prefix(order, rmsds)["first_recovery_rank"],
            "prefixes": {str(n): _prefix(order[:n], rmsds) for n in _BUDGETS},
        }
        for method, order in row["orders"].items()
    }


def _readback(root, selection, digest):
    plan = _load(selection, digest)
    if plan != _select(root):
        raise ValueError("Selection differs from the archived screens")
    t4 = _load(root / _T4_RESULTS, _RESULTS[_T4_RESULTS])
    cdk = _load(root / _CDK_RESULTS, _RESULTS[_CDK_RESULTS])
    compounds = {k: x for k, x in t4["compounds"].items() if x["role"] == "primary"}
    if (
        cdk["orders_sha256"] != _SELECTION[_PANEL]
        or cdk["panel"].keys() != plan["CDK2"].keys()
        or compounds.keys() != plan["T4"].keys()
    ):
        raise ValueError("Unpaired reference panel")
    results = {
        "orders_sha256": digest,
        "inputs": _RESULTS,
        "cutoff": _record(2.0, "rmsd"),
        "T4": {},
        "CDK2": {},
    }
    for key, row in plan["T4"].items():
        arm = compounds[key]["arms"]["oriented"]
        matched = [
            r["pose_structure_index"]
            for r in arm["decisions"]
            if r["status"] == "matched"
        ]
        if arm["pose_sha256"] != row["pose_sha256"] or matched != sorted(
            row["orders"]["either"]
        ):
            raise ValueError("Changed T4 poses or primary decisions")
        # This digest-pinned legacy result stores RMSDs in angstroms.
        refs = arm["rmsds_angstrom"]
        if not refs:
            results["T4"][key] = None
            continue
        errors = np.min(list(refs.values()), axis=0)
        results["T4"][key] = {
            "references": list(refs),
            "methods": _recovery(row, errors),
        }
    for code, row in plan["CDK2"].items():
        saved = cdk["panel"][code]
        methods = _recovery(row, _read_length(saved["rmsds"], "rmsd"))
        for m in ("either", "shared"):
            if any(v != saved["methods"][m][k] for k, v in methods[m].items()):
                raise ValueError("Changed CDK2 recovery")
        results["CDK2"][code] = {"references": [saved["reference"]], "methods": methods}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["select", "readback"])
    parser.add_argument("data_root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    if args.operation == "readback":
        if not args.selection or not args.digest:
            parser.error("Readback requires --selection and --digest")
        data = _readback(args.data_root, args.selection, args.digest)
    else:
        if args.selection or args.digest:
            parser.error("Selection does not accept readback arguments")
        data = _select(args.data_root)
    raw = (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as output:
        output.write(raw)
    print(sha256(raw).hexdigest(), args.output.name)


if __name__ == "__main__":
    main()
