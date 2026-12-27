"""Join a frozen fixed CDK2 selection to the archived transfer errors.

Only the readback opens the transfer results. Require the selection digest
recorded before this step. No coordinates, models or scores are changed.
"""

import argparse
import csv
from pathlib import Path

import numpy as np

from devtools import check_cdk2_fixed_inputs as baseline
from devtools import compare_cdk2_fixed_sites as study
from devtools import compare_cdk2_placement as placement
from devtools import compare_cdk2_transfer as transfer
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk


def _at_cutoff(order, ties, close):
    """Bound file recovery over every permutation of the tied cutoff group."""
    hit = int(bool(set(order[:5]) & close))
    for group in ties:
        start = order.index(group[0])
        if start < 5 < start + len(group):
            places = 5 - start
            fixed = bool(set(order[:start]) & close)
            positives = len(set(group) & close)
            lower = int(fixed or len(group) - positives < places)
            upper = int(fixed or positives > 0)
            return len(group), lower, upper
    return 0, hit, hit


def _verify(root, selection, digest):
    manifest = prior._load(selection / "freeze.json", digest)
    expected = {"choices.csv", "receptor.json"}
    expected.update(f"{arm}.json" for arm in placement._ARMS)
    expected.update(f"{kind}-{i}.json" for kind in study._FAMILIES for i in (0, 1))
    if set(manifest["files"]) != expected:
        raise ValueError("Incomplete freeze")
    for name, checksum in manifest["files"].items():
        cdk._checked(selection / name, checksum)
    pins, original, _ = baseline._open_inputs(root)
    frozen = {}
    for arm, panel in original.items():
        name = arm + ".json"
        rows = prior._load(selection / name, manifest["files"][name])
        if rows.keys() != panel.keys():
            raise ValueError("Changed panel")
        for code, old in panel.items():
            row = rows[code]
            poses = row["evidence"]
            orders = study._orders(old["inspection"]["order"], poses)
            if (
                row["orders"] != orders
                or row["ties"] != study._tied_groups(orders, poses, old)
                or orders["contacts"][:5] != old["inspection"]["contact_first"]
                or (
                    code == "LZM"
                    and any(orders[m] != orders["geometry"] for m in study._FAMILIES)
                )
            ):
                raise ValueError(f"Changed selection in {arm} {code}")
        frozen[arm] = rows
    return pins, original, frozen


def _outcomes(arm, code, record, errors):
    if errors.shape != (96,) or not np.isfinite(errors).all() or np.any(errors < 0):
        raise ValueError("Invalid reference errors")
    close = set(np.flatnonzero(errors <= 2.0))
    eligible = set(record["orders"]["file"])
    for method in study._METHODS:
        order = record["orders"][method]
        if sorted(order) != sorted(eligible):
            raise ValueError("Changed eligible set")
        hits = [i for i in order if i in close]
        selected = [i for i in order[:5] if i in close]
        count, lower, upper = _at_cutoff(order, record["ties"][method], close)
        supported = (
            sum(bool(p["support"][method]) for p in record["evidence"])
            if method in study._FAMILIES
            else "-"
        )
        yield {
            "placement": arm,
            "compound": code,
            "method": method,
            "eligible": len(order),
            "generated_close": len(close),
            "eligible_close": len(hits),
            "donor_supported": supported,
            "first_close_rank": 1 + order.index(hits[0]) if hits else "-",
            "selected_close": len(selected),
            "close_indices": " ".join(map(str, selected)) or "-",
            "cutoff_tie_size": count,
            "min_recovered": lower,
            "max_recovered": upper,
        }


def _summaries(rows):
    compounds = sorted({r["compound"] for r in rows})
    groups = [("all", "all", rows)]
    groups.extend(
        ("placement", a, [r for r in rows if r["placement"] == a])
        for a in placement._ARMS
    )
    for c in compounds:
        groups.append(("compound", c, [r for r in rows if r["compound"] == c]))
        groups.append(("omit", c, [r for r in rows if r["compound"] != c]))
    for scope, member, part in groups:
        for method in study._METHODS:
            group = [r for r in part if r["method"] == method]
            yield {
                "scope": scope,
                "member": member,
                "method": method,
                "files": len(group),
                "recoverable": sum(r["eligible_close"] > 0 for r in group),
                "recovered": sum(r["selected_close"] > 0 for r in group),
                "selected_close": sum(r["selected_close"] for r in group),
                "min_recovered": sum(r["min_recovered"] for r in group),
                "max_recovered": sum(r["max_recovered"] for r in group),
            }


def _csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _report(root, selection, digest, output):
    pins, original, frozen = _verify(root, selection, digest)
    results = prior._load(root / "readback/results.json", pins["readback/results.json"])
    if (
        results["selection_sha256"] != baseline._PLAN
        or prior._read_length(results["cutoff"], "rmsd") != 2
    ):
        raise ValueError("Different reference selection or cutoff")
    rows = []
    for arm in placement._ARMS:
        for code, (pdb, _, _) in transfer._panel().items():
            ref = results["files"][arm][code]
            errors = prior._read_length(ref["rmsds"], "rmsd")
            expected = transfer._evaluate(original[arm][code]["inspection"], errors)
            if ref["reference"] != pdb or any(ref[k] != v for k, v in expected.items()):
                raise ValueError(f"Original comparison changed in {arm} {code}")
            rows.extend(_outcomes(arm, code, frozen[arm][code], errors))
    controls = [r for r in rows if r["method"] == "contacts"]
    for stage, counts in zip(
        ("generated_close", "eligible_close", "selected_close"),
        ((20, 62), (17, 55), (10, 11)),
        strict=True,
    ):
        values = [r[stage] for r in controls]
        if (sum(v > 0 for v in values), sum(values)) != counts:
            raise ValueError(f"Changed transfer baseline for {stage}")
    summary = list(_summaries(rows))
    output.mkdir()
    _csv(output / "files.csv", rows)
    _csv(output / "summary.csv", summary)
    for row in summary:
        if row["scope"] == "all":
            print(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("selection", type=Path)
    parser.add_argument("digest")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    _report(args.archive, args.selection, args.digest, args.output)


if __name__ == "__main__":
    main()
