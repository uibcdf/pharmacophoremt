"""Recheck the frozen #214 choices and bound the change in recoveries.

The blind path uses no positional outcomes. After delivery, pass the
separate producer reference and its independently published SHA-256.
"""

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from devtools.blind_admission import _account, _read
from devtools.blind_redocking import _RULES, _check, _index, _select, _sha, _slots
from devtools.panel_overlap import _SEARCH

_DECISION = "249690775fa9ec31b439eb7ec620e7dc1c3e3cdc5f5f7a05c918d4c50ed1585a"
_CHOICES = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/blind_choices_20261231.json"
)


def _masks(search):
    """Independent all-pairs check in the original writer unit (angstrom)."""
    if search["unit"] != "angstrom" or not search["donors"]:
        raise ValueError("Require actual donor pairs in angstrom")
    donors, hydrogens = np.array([p["xyz"] for p in search["donors"]]).transpose(
        1, 0, 2
    )
    axes = hydrogens - donors
    center = search["box_center"]
    oxygen = np.array(search["elements"]) == "O"
    masks = []
    for pose in search["poses"]:
        xyz = np.asarray(pose["xyz"])
        inside = math.dist(center, np.average(xyz, axis=0)) <= 4 + 1e-11
        v = xyz[oxygen, None, :] - donors
        d = np.sqrt(np.sum(v * v, axis=2))
        dot = np.einsum("ijk,jk->ij", v, axes)
        threshold = math.sqrt(0.75) * d * np.sqrt(np.sum(axes**2, axis=1))
        hit = (d >= 2.5 - 1e-11) & (d <= 3.5 + 1e-11) & (dot >= threshold - 1e-12)
        masks.append((inside, inside and bool(hit.any())))
    return masks


def _bounds(rows):
    """Range of possible paired recovery changes, conditional on complete measurement."""
    available = [s for s in rows if s["status"] == "returned"]
    limits = {}
    for rule in _RULES:
        choices = [s["choices"][rule] for s in available]
        if any(k is None for k in choices):
            raise ValueError("Require choices for every return")
        later = sum(k > 1 for k in choices)
        # An abstention can lose a first-rank recovery. Only a later rank can gain.
        limits[rule] = dict(
            first=choices.count(1),
            abstain=choices.count(0),
            later=later,
            net_min=-later - choices.count(0),
            net_max=later,
        )
    return dict(
        slots=len(rows),
        status=dict(Counter(s["status"] for s in rows)),
        poses=sum(len(s["poses"]) for s in available),
        singletons=sum(len(s["poses"]) == 1 for s in available),
        different_filters=sum(
            s["choices"]["center"] != s["choices"]["directional"] for s in available
        ),
        limits=limits,
    )


def _review(slots, searches):
    frozen = _read(_CHOICES, _DECISION)
    ids = _slots(slots)
    rows = _index(_read(searches, _SEARCH), ids)
    if _select(slots, searches) != frozen:
        raise ValueError("Receiver no longer reproduces the commitment")
    groups = defaultdict(list)
    for slot, search, decision in zip(
        _read(slots)["slots"], rows, frozen["slots"], strict=True
    ):
        if decision["status"] == "returned":
            expected = [(p["center"], p["directional"]) for p in decision["poses"]]
            if _masks(search) != expected:
                raise ValueError("Independent geometric check failed")
        groups[slot["key"]].append(decision)
    return dict(
        choice_sha256=_DECISION,
        search_sha256=_SEARCH,
        all=_bounds(frozen["slots"]),
        targets={k: _bounds(v) for k, v in groups.items()},
    )


def _results(slots, decisions, comparison):
    counts = _account(slots, decisions, comparison)
    groups = defaultdict(list)
    for slot, row in zip(slots, comparison["rows"], strict=True):
        if slot["search_id"] != row["search_id"]:
            raise ValueError("Results out of registration order")
        groups[slot["key"]].append(row)
    targets = {}
    for key, rows in groups.items():
        targets[key] = dict(
            opportunities=dict(Counter(x["opportunity"] for x in rows)),
            rules={
                rule: dict(Counter(x["rules"][rule] for x in rows)) for rule in _RULES
            },
        )
    return dict(denominators=counts, by_target=targets, comparison=comparison)


def _release(slots, searches, outcomes, digest):
    if _sha(outcomes) != digest:
        raise ValueError("Reference digest mismatch")
    comparison = _check(slots, searches, _CHOICES, _DECISION, outcomes)
    return dict(
        reference_sha256=digest,
        **_results(_read(slots)["slots"], _read(_CHOICES), comparison),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("slots", "searches", "output"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--outcomes", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    if (args.outcomes is None) != (args.digest is None):
        parser.error("Supply a separate reference and its published digest together")
    report = _review(args.slots, args.searches)
    if args.outcomes is not None:
        report.update(_release(args.slots, args.searches, args.outcomes, args.digest))
    with args.output.open("x") as stream:
        print(
            json.dumps(report, indent=2, sort_keys=True, allow_nan=False), file=stream
        )
