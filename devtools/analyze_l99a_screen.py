"""Analyze paired L99A pose decisions against a separately bound test cohort."""

import argparse
import json
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import ceil
from pathlib import Path
from random import Random

import numpy as np

from devtools.plan_l99a_pose_queries import make_plan, summarize_decisions
from pharmacophoremt.validation import enrichment_factor

_PROTOCOL = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/receptor_ensemble_l99a_held_out_protocol_20261130.json"
)
_PROTOCOL_SHA256 = "0a7aa855818d01bab242926f87787962a75e6e65e03d9254ad2dbb954f946199"
_ARMS = ("static", "ensemble")
_LABELS = ("binder", "binding_not_detected")
_DIFFERENCES = ("enrichment_factor", "binder_recovery_at_matched_rate")


def _summaries(members, plan, decisions):
    identities = {member["identity"] for member in members}
    if decisions.keys() - identities:
        raise ValueError("Pose decisions include a compound outside the bound cohort")
    schedules = {row["identity"]: row for row in plan["compounds"]}
    budget = plan["evaluations_per_compound_per_arm"]
    rows = []
    for member in sorted(members, key=lambda row: row["identity"]):
        identity = member["identity"]
        schedule = schedules[identity]
        ensemble_slots = schedule["ensemble_query_slots"]
        if len(ensemble_slots) != budget:
            raise ValueError(f"Unexpected ensemble budget for {identity}")
        recorded = decisions.get(identity, {})
        if recorded.keys() - set(_ARMS):
            raise ValueError(f"Unexpected screening arm for {identity}")
        assignments = {
            "static": [plan["static_query_slot"]] * budget,
            "ensemble": ensemble_slots,
        }
        rows.append(
            {
                **member,
                "arms": {
                    arm: summarize_decisions(assignments[arm], recorded.get(arm, []))
                    for arm in _ARMS
                },
            }
        )
    return rows


def _binary_rates(rows):
    rates = {}
    for arm in _ARMS:
        rates[arm] = {}
        for label, endpoint in zip(
            _LABELS, ("binder_recovery", "false_positive_rate"), strict=True
        ):
            outcomes = Counter(
                row["arms"][arm]["hit_status"] for row in rows if row["label"] == label
            )
            denominator = outcomes.total()
            hits, unknown = outcomes["matched"], outcomes["unresolved"]
            rates[arm][endpoint] = {
                "denominator": denominator,
                "hits": hits,
                "negative_calls": outcomes["not_matched"],
                "unresolved": unknown,
                "bounds": [hits / denominator, (hits + unknown) / denominator]
                if denominator
                else None,
            }
    discordance = {
        label: {"static_only": [], "ensemble_only": [], "unresolved": []}
        for label in _LABELS
    }
    for row in rows:
        statuses = tuple(row["arms"][arm]["hit_status"] for arm in _ARMS)
        group = discordance[row["label"]]
        if "unresolved" in statuses:
            group["unresolved"].append(row["identity"])
        elif statuses[0] != statuses[1]:
            arm = _ARMS[statuses.index("matched")]
            group[f"{arm}_only"].append(row["identity"])
    return {"arms": rates, "compound_ids_by_discordance": discordance}


def _ranked_recovery(rows, scores, allowance, floor):
    groups = defaultdict(list)
    for row, score in zip(rows, scores, strict=True):
        if score >= floor:
            groups[score].append(row)
    misses_by_series = {
        row["series"]: Fraction(1) for row in rows if row["label"] == "binder"
    }
    recovered = Fraction(0)
    cutoff = None
    remaining = allowance
    for score in sorted(groups, reverse=True):
        group = groups[score]
        negatives = sum(row["label"] == "binding_not_detected" for row in group)
        probability = (
            min(Fraction(1), remaining / negatives) if negatives else Fraction(1)
        )
        positives_by_series = Counter(
            row["series"] for row in group if row["label"] == "binder"
        )
        recovered += probability * positives_by_series.total()
        remaining -= probability * negatives
        for series, count in positives_by_series.items():
            misses_by_series[series] *= (1 - probability) ** count
        cutoff = {"matches": score, "inclusion_probability": float(probability)}
        if probability < 1:
            break
    return {
        "expected_false_positives": float(allowance - remaining),
        "expected_recovered_binders": float(recovered),
        "expected_recovered_series": float(
            sum(1 - miss for miss in misses_by_series.values())
        ),
        "series_inclusion_probabilities": {
            key: float(1 - misses_by_series[key]) for key in sorted(misses_by_series)
        },
        "cutoff": cutoff,
    }


def _ranking_metrics(rows, settings):
    labels = [int(row["label"] == "binder") for row in rows]
    positives = sum(labels)
    negatives = len(rows) - positives
    scores = {
        arm: [len(row["arms"][arm]["matched_pose_structure_indices"]) for row in rows]
        for arm in _ARMS
    }
    floor = settings["matched_rate_score_floor_in_native_matches"]
    allowance = min(
        Fraction(str(settings["matched_false_positive_rate_cap"])) * negatives,
        *(
            sum(
                not label and score >= floor
                for label, score in zip(labels, values, strict=True)
            )
            for values in scores.values()
        ),
    )
    fraction = settings["enrichment_fraction"]
    arms = {}
    for arm, values in scores.items():
        recovery = _ranked_recovery(rows, values, allowance, floor)
        arms[arm] = {
            "enrichment_factor": enrichment_factor(labels, values, fraction=fraction),
            "binder_recovery_at_matched_rate": recovery["expected_recovered_binders"]
            / positives,
            **recovery,
        }
    difference = {
        key: arms["ensemble"][key] - arms["static"][key] for key in _DIFFERENCES
    }
    return {
        "top_count": ceil(fraction * len(rows)),
        "matched_false_positive_rate": float(allowance / negatives),
        "arms": arms,
        "ensemble_minus_static": difference,
    }


def _bootstrap(rows, settings):
    groups = defaultdict(list)
    for row in rows:
        groups[row["series"]].append(row)
    series = tuple(groups[key] for key in sorted(groups))
    random = Random(settings["bootstrap_seed"])
    draws = settings["bootstrap_draws"]
    differences = {key: [] for key in _DIFFERENCES}
    accepted = 0
    for _ in range(draws):
        sample = [
            row for group in random.choices(series, k=len(series)) for row in group
        ]
        if len({row["label"] for row in sample}) == 2:
            for key, value in _ranking_metrics(sample, settings)[
                "ensemble_minus_static"
            ].items():
                differences[key].append(value)
            accepted += 1
    tail = (1 - settings["bootstrap_confidence_level"]) / 2
    return {
        "requested_draws": draws,
        "usable_draws": accepted,
        "draws_missing_an_assay_class": draws - accepted,
        "confidence_level": settings["bootstrap_confidence_level"],
        "intervals": {
            key: np.quantile(values, [tail, 1 - tail], method="linear").tolist()
            if values
            else None
            for key, values in differences.items()
        },
    }


def analyze(members, plan, decisions, settings):
    """Apply the declared comparison rules to bound members and native decision rows."""
    rows = _summaries(members, plan, decisions)
    ranked = [
        row
        for row in rows
        if all(arm["ranking_score"] is not None for arm in row["arms"].values())
    ]
    complete_ids = {row["identity"] for row in ranked}
    both_labels = len({row["label"] for row in ranked}) == 2
    return {
        "compounds": rows,
        "binary": _binary_rates(rows),
        "ranking": {
            "scope": "full_cohort"
            if len(ranked) == len(rows)
            else "jointly_complete_secondary",
            "omitted_compound_ids": [
                row["identity"] for row in rows if row["identity"] not in complete_ids
            ],
            "label_counts": {
                label: sum(row["label"] == label for row in ranked) for label in _LABELS
            },
            "series_count": len({row["series"] for row in ranked}),
            "metrics": _ranking_metrics(ranked, settings) if both_labels else None,
            "uncertainty": _bootstrap(ranked, settings) if both_labels else None,
        },
    }


def _read(path):
    data = path.read_bytes()
    return json.loads(data), sha256(data).hexdigest()


def load_protocol():
    protocol, protocol_digest = _read(_PROTOCOL)
    if protocol_digest != _PROTOCOL_SHA256:
        raise ValueError("Unexpected SHA-256 for the frozen L99A protocol")
    return protocol, protocol_digest


def _check_cohort_plan(cohort, plan_digest, protocol_digest):
    if cohort["protocol_sha256"] != protocol_digest:
        raise ValueError("The cohort must bind the frozen L99A protocol")
    if cohort["plan_sha256"] != plan_digest:
        raise ValueError("The cohort must bind the exact equal-budget plan")


def _read_ledger(ledger_path, cohort_digest):
    ledger, ledger_digest = _read(ledger_path)
    if ledger["cohort_sha256"] != cohort_digest:
        raise ValueError("The native ledger must bind the exact cohort")
    return ledger["compounds"], ledger_digest


def _candidate_members(cohort, plan, protocol):
    if plan != make_plan(plan["ensemble_size"]):
        raise ValueError("The cohort must bind the exact equal-budget plan")

    candidates = {
        row["identity"]: row
        for row in protocol["compounds"]
        if row["partition"] == "candidate_test"
    }
    identities = cohort["compound_ids"]
    if (
        not isinstance(identities, list)
        or not identities
        or any(
            not isinstance(identity, str) or identity not in candidates
            for identity in identities
        )
        or len(set(identities)) != len(identities)
    ):
        raise ValueError("The cohort must identify unique candidate-test compounds")
    if (
        plan["evaluations_per_compound_per_arm"]
        != protocol["evaluation"]["planned_per_compound_per_arm"]
    ):
        raise ValueError("The native schedule must preserve the frozen pose budget")
    return [candidates[identity] for identity in identities]


def analyze_files(cohort_path, plan_path, ledger_path):
    protocol, protocol_digest = load_protocol()
    cohort, cohort_digest = _read(cohort_path)
    plan, plan_digest = _read(plan_path)
    decisions, ledger_digest = _read_ledger(ledger_path, cohort_digest)
    _check_cohort_plan(cohort, plan_digest, protocol_digest)
    members = _candidate_members(cohort, plan, protocol)
    return {
        "schema": "pharmacophoremt.dev.l99a_paired_analysis@1",
        "protocol_sha256": protocol_digest,
        "cohort_sha256": cohort_digest,
        "plan_sha256": plan_digest,
        "decisions_sha256": ledger_digest,
        **analyze(members, plan, decisions, protocol["analysis"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", type=Path)
    parser.add_argument("pose_query_plan", type=Path)
    parser.add_argument("native_decisions", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            analyze_files(args.cohort, args.pose_query_plan, args.native_decisions),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
