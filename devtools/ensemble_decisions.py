"""Audit pose opportunities and paired study admission without rerunning docking."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide/evidence"
_ARMS = ("static", "ensemble")


def _csv(name):
    with (_EVIDENCE / f"{name}_20261227.csv").open() as stream:
        return list(csv.DictReader(stream))


def _opportunity(ranks):
    return "first" if 1 in ranks else "later" if ranks else "none"


def _pose_panels():
    jobs = defaultdict(list)
    for row in _csv("181l_benzene_filter"):
        jobs[row["job_id"]].append(row)
    summary = Counter()
    for rows in jobs.values():
        ranks = {int(r["native_rank"]) for r in rows if r["recovered"] == "True"}
        chosen = next(
            (
                int(r["native_rank"])
                for r in sorted(rows, key=lambda x: int(x["native_rank"]))
                if r["status"] == "matched"
            ),
            0,
        )
        summary[_opportunity(ranks)] += 1
        summary["correct" if chosen in ranks else "wrong" if chosen else "abstain"] += 1
    data = {"181L": dict(summary)}
    rows = _csv("5x72_first_match")
    for rule in ("sphere", "disk", "occupied_disk"):
        summary = Counter()
        for row in rows:
            ranks = {int(i) for i in row["recovered_ranks"].split()}
            chosen = int(row[rule] or 0)
            summary[_opportunity(ranks)] += 1
            summary[
                "correct" if chosen in ranks else "wrong" if chosen else "abstain"
            ] += 1
        data["5X72_" + rule] = dict(summary)
    return data


def _bindingmt(folder):
    # Read the provider's own outcomes without changing atom mapping or symmetry.
    def read(path, digest):
        raw = (folder / path).read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Changed panel asset {path}")
        return json.loads(raw)

    manifest = read(
        "manifest.json",
        "cf682006e41f620f65c9c85ef645102a74f235fb4ef39b47f758f20b9768a189",
    )
    saved = read(
        "records/saved_panel_comparison_2026-12-01.json",
        manifest["panel_comparison_sha256"],
    )
    data = defaultdict(Counter)
    for i, row in enumerate(saved["rows"]):
        path = f"rows/{i:03d}/redocking.json"
        report = read(path, manifest["files"][path]["sha256"])
        ranks = set()
        for rank, item in enumerate(report["poses"], 1):
            if item["rank"] != rank or (item["rmsd"] <= 2.0) != item["recovered"]:
                raise ValueError("Changed provider criterion")
            if item["recovered"]:
                ranks.add(rank)
        if (
            i != row["index"]
            or bool(ranks) != row["any_returned_recovered"]
            or (1 in ranks) != row["rank_one_recovered"]
        ):
            raise ValueError("Inconsistent panel")
        data[row["case"]][_opportunity(ranks)] += 1
        data[row["case"]]["poses"] += len(report["poses"])
    return dict(data)


def _sensitivity():
    rows = _csv("cdk2_fixed_sensitivity")
    result = {}
    previous = None
    for name in ("independent", "zero"):
        subset = [r for r in rows if r["calculation"] == name]
        affected = {
            (r["placement"], r["compound"])
            for r in subset
            if "1" in (r["order_changed"], r["ties_changed"])
        }
        lower = {
            (r["placement"], r["compound"], r["method"]): int(r["min_recovered"])
            for r in subset
        }
        upper = {
            (r["placement"], r["compound"], r["method"]): int(r["max_recovered"])
            for r in subset
        }
        outcomes = {
            (r["placement"], r["compound"], r["method"]): int(r["selected_close"])
            for r in subset
        }
        if result and (lower, upper, outcomes) != previous:
            raise ValueError("Changed recovery bounds or choices")
        previous = lower, upper, outcomes
        result[name] = dict(
            lists=len(lower),
            files_affected=len(affected),
            uncertain_boundary=sum(lower[k] != v for k, v in upper.items()),
            **{
                k: sum(int(r[k]) for r in subset)
                for k in subset[0]
                if k.endswith("_changed")
            },
        )
    return result


def _paired(rows, *, used_series=()):
    from devtools.analyze_l99a_screen import _ranked_recovery

    if len(rows) != len({r["identity"] for r in rows}):
        raise ValueError("Repeated compound")
    if any(not r["series"] or r["series"] in used_series for r in rows):
        raise ValueError("Series overlap or absent identity")
    if {r["label"] for r in rows} != {"binder", "binding_not_detected"}:
        raise ValueError("Require both assay classes")
    scores = {a: [] for a in _ARMS}
    unresolved = []
    for r in rows:
        pair = r["arms"]
        for arm in _ARMS:
            calls = pair[arm]
            total = calls["attempted"] + calls["missing_poses"]
            if (
                total != 96
                or not 0
                <= calls["matched_poses"]
                <= calls["attempted"] - calls["failed_poses"]
                <= calls["attempted"]
                <= 96
            ):
                raise ValueError("Unequal or invalid budget")
            if (
                calls["missing_poses"]
                or calls["failed_poses"]
                or calls["ranking_score"] is None
            ):
                unresolved.append([r["identity"], arm])
            elif calls["ranking_score"] != calls["matched_poses"] / total:
                raise ValueError("Changed denominator")
            scores[arm].append(calls["matched_poses"])
    if unresolved:
        return dict(unresolved=unresolved, paired=None)
    negatives = sum(r["label"] == "binding_not_detected" for r in rows)
    allowance = min(
        Fraction(negatives, 10),
        *(
            sum(
                r["label"] == "binding_not_detected" and m > 0
                for r, m in zip(rows, counts, strict=True)
            )
            for counts in scores.values()
        ),
    )
    metrics = {
        arm: _ranked_recovery(rows, values, allowance, 1)
        for arm, values in scores.items()
    }
    return dict(
        unresolved=[],
        paired=dict(
            matched_fpr=float(allowance / negatives),
            expected_fp=float(allowance),
            expected_binders={
                arm: m["expected_recovered_binders"] for arm, m in metrics.items()
            },
            matched_poses={arm: sum(s) for arm, s in scores.items()},
        ),
    )


def _controls():
    saved = json.loads(
        (_EVIDENCE / "receptor_ensemble_l99a_paired_result_20261201.json").read_text()
    )
    rows = saved["compounds"]
    metrics = _paired(rows)["paired"]
    for arm, value in metrics["expected_binders"].items():
        if (
            value
            != saved["ranking"]["metrics"]["arms"][arm]["expected_recovered_binders"]
        ):
            raise ValueError("Does not reproduce the existing endpoint")
    duplicate = deepcopy(rows)
    for row in duplicate:
        row["arms"]["ensemble"] = row["arms"]["static"].copy()
    return dict(
        compounds=len(rows),
        series=len({r["series"] for r in rows}),
        original=metrics,
        duplicate=_paired(duplicate)["paired"],
        bootstrap=saved["ranking"]["uncertainty"],
        independent_validation=False,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bindingmt", type=Path)
    args = p.parse_args()
    print(
        json.dumps(
            dict(
                panels=_pose_panels(),
                cdk2=_sensitivity(),
                provider=_bindingmt(args.bindingmt),
                l99a=_controls(),
            ),
            sort_keys=True,
            indent=2,
        )
    )
