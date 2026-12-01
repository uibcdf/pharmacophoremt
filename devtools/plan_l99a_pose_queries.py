"""Allocate the same L99A poses and evaluation budget to both screening arms."""

import argparse
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random

_RECEIPT = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/receptor_ensemble_l99a_candidate_poses_20261129.json"
)
_POSES_SHA256 = "35c035586eb239368e958653c4bf0f56068895f59775d6693302eff1c570085e"
_ASSIGNMENT_SEED = 194
_STATUSES = {"matched", "not_matched", "failed"}


def _ensemble_slots(identity, budget, conformers, origin_count, ensemble_size):
    seed = sha256(f"{_ASSIGNMENT_SEED}:{identity}".encode()).digest()
    random = Random(int.from_bytes(seed, "big"))
    slot_order = list(range(ensemble_size))
    random.shuffle(slot_order)
    assignments = [None] * budget
    center_counts = Counter()
    cursor = 0
    for conformer in range(conformers):
        indices = list(range(conformer, budget, conformers))
        whole, extra = divmod(len(indices), ensemble_size)
        slots = slot_order * whole
        slots.extend(
            slot_order[(cursor + offset) % ensemble_size] for offset in range(extra)
        )
        cursor = (cursor + extra) % ensemble_size
        random.shuffle(slots)
        placed = [index for index in indices if index < origin_count]
        for index in placed:
            slot = min(slots, key=center_counts.__getitem__)
            assignments[index] = slot
            center_counts[slot] += 1
            slots.remove(slot)
        random.shuffle(slots)
        displaced = [index for index in indices if index >= origin_count]
        for index, slot in zip(displaced, slots, strict=True):
            assignments[index] = slot
    return assignments


def summarize_decisions(assignments, decisions):
    """Summarize native placed-pose decisions with a fixed planned denominator."""
    if not assignments:
        raise ValueError("A comparison needs at least one planned evaluation")
    statuses = {}
    for row in decisions:
        pose = row["pose_structure_index"]
        slot = row["query_slot"]
        status = row["status"]
        if (
            type(pose) is not int
            or not 0 <= pose < len(assignments)
            or pose in statuses
            or type(slot) is not int
            or slot != assignments[pose]
            or status not in _STATUSES
        ):
            raise ValueError(
                "Decision does not identify a unique planned pose and query"
            )
        statuses[pose] = status

    matched = sorted(index for index, status in statuses.items() if status == "matched")
    failed = sorted(index for index, status in statuses.items() if status == "failed")
    missing = sorted(set(range(len(assignments))) - statuses.keys())
    unresolved = len(failed) + len(missing)
    lower = len(matched) / len(assignments)
    upper = (len(matched) + unresolved) / len(assignments)
    return {
        "planned_count": len(assignments),
        "attempted_count": len(statuses),
        "matched_pose_structure_indices": matched,
        "supporting_query_slots": sorted({assignments[pose] for pose in matched}),
        "failed_pose_structure_indices": failed,
        "missing_pose_structure_indices": missing,
        "hit_status": "matched"
        if matched
        else "unresolved"
        if unresolved
        else "not_matched",
        "ranking_score": lower if not unresolved else None,
        "ranking_score_bounds": [lower, upper],
    }


def make_plan(
    ensemble_size, *, pose_receipt=_RECEIPT, pose_receipt_sha256=_POSES_SHA256
):
    data = pose_receipt.read_bytes()
    if sha256(data).hexdigest() != pose_receipt_sha256:
        raise ValueError("Unexpected SHA-256 for the frozen pose preparation receipt")
    receipt = json.loads(data)
    if not isinstance(receipt, dict):
        raise ValueError("Expected a pose preparation receipt")
    budget = receipt.get("planned_placements_per_compound")
    origin_count = receipt.get("requested_conformers_per_compound")
    compounds = receipt.get("compounds")
    if (
        type(budget) is not int
        or type(origin_count) is not int
        or not 1 <= origin_count <= budget
        or not isinstance(compounds, list)
        or not compounds
    ):
        raise ValueError(
            "Expected a nonempty pose receipt with a valid placement budget"
        )
    if type(ensemble_size) is not int or not 1 <= ensemble_size <= budget:
        raise ValueError(f"Ensemble size must be between 1 and {budget}")
    rows = []
    identities, inchikeys = set(), set()
    for compound in compounds:
        if not isinstance(compound, dict) or any(
            not isinstance(compound.get(key), str) or not compound[key].strip()
            for key in ("identity", "inchikey")
        ):
            raise ValueError(
                "Expected a compound identity and InChIKey in the pose receipt"
            )
        identity, inchikey = compound["identity"], compound["inchikey"]
        if identity in identities or inchikey in inchikeys:
            raise ValueError(f"Repeated pose receipt identity for {identity}")
        conformers = compound.get("embedded_conformer_count")
        if (
            compound.get("status") != "prepared"
            or compound.get("pose_count") != budget
            or type(conformers) is not int
            or not 1 <= conformers <= origin_count
        ):
            raise ValueError(f"Missing prepared placements for {identity}")
        if any(
            not isinstance(compound.get(key), str) or not compound[key].strip()
            for key in ("file", "coordinates_sha256")
        ):
            raise ValueError(f"Missing pose file or coordinate digest for {identity}")
        identities.add(identity)
        inchikeys.add(inchikey)
        rows.append(
            {
                "identity": identity,
                "inchikey": inchikey,
                "source_file": compound["file"],
                "coordinates_sha256": compound["coordinates_sha256"],
                "embedded_conformer_count": conformers,
                "ensemble_query_slots": _ensemble_slots(
                    inchikey,
                    budget,
                    conformers,
                    origin_count,
                    ensemble_size,
                ),
            }
        )
    return {
        "pose_receipt_sha256": pose_receipt_sha256,
        "assignment_seed": _ASSIGNMENT_SEED,
        "ensemble_size": ensemble_size,
        "static_query_slot": 0,
        "pose_structure_index_order": "ascending, starting at zero",
        "evaluations_per_compound_per_arm": budget,
        "evaluations_per_arm": budget * len(rows),
        "ranking_criterion": "fraction of planned evaluations with a complete native match",
        "compounds": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ensemble_size", type=int)
    parser.add_argument("--plan-output", type=Path)
    parser.add_argument(
        "--pose-receipt", type=Path, help="explicit pose preparation receipt"
    )
    parser.add_argument("--pose-receipt-sha256", help="expected receipt SHA-256")
    options = parser.parse_args()
    if (options.pose_receipt is None) != (options.pose_receipt_sha256 is None):
        parser.error(
            "--pose-receipt and --pose-receipt-sha256 must be supplied together"
        )
    try:
        plan = make_plan(
            options.ensemble_size,
            pose_receipt=options.pose_receipt or _RECEIPT,
            pose_receipt_sha256=options.pose_receipt_sha256
            if options.pose_receipt is not None
            else _POSES_SHA256,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))
    serialized = json.dumps(plan, sort_keys=True, separators=(",", ":")) + "\n"
    if options.plan_output is not None:
        with options.plan_output.open("x", encoding="utf-8") as stream:
            stream.write(serialized)
    counts = [Counter(row["ensemble_query_slots"]) for row in plan["compounds"]]
    summary = {
        "plan_sha256": sha256(serialized.encode()).hexdigest(),
        "pose_receipt_sha256": plan["pose_receipt_sha256"],
        "assignment_seed": plan["assignment_seed"],
        "ensemble_size": plan["ensemble_size"],
        "compound_count": len(counts),
        "evaluations_per_compound_per_arm": plan["evaluations_per_compound_per_arm"],
        "evaluations_per_arm": plan["evaluations_per_arm"],
        "ranking_criterion": plan["ranking_criterion"],
        "ensemble_evaluations_per_slot_per_compound": [
            [min(row[slot] for row in counts), max(row[slot] for row in counts)]
            for slot in range(plan["ensemble_size"])
        ],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
