"""Blind #214 consumer of the registered BindingMT #130 panel.

Use choose on the search export. Record the resulting file digest BEFORE
receiving the outcome ledger. Only evaluate loads the reference file.
This is an internal receiving schema. BindingMT owns docking and RMSD.
"""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np

_DIGEST = "cd41d3c42c9f4b3c699dc09f8a96a78dd5ed2fdde63d48785aa5dba0f25c07cf"
_RULES = ("first", "center", "directional")
_FAILURES = {"preparation_failed", "engine_failed", "empty", "unavailable"}


def _sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def _slots(file):
    if _sha(file) != _DIGEST:
        raise ValueError("Changed slot registration")
    return [s["search_id"] for s in json.loads(file.read_text())["slots"]]


def _keys(row, *expected):
    if type(row) is not dict or set(row) != set(expected):
        raise ValueError("Incomplete or unexpected ledger fields")


def _index(ledger, slots):
    _keys(ledger, "slots")
    rows = ledger["slots"]
    if type(rows) is not list or len(rows) != len(slots):
        raise ValueError("Account for every registered search")
    indexed = {r["search_id"]: r for r in rows}
    if set(indexed) != set(slots):
        raise ValueError("Duplicate or unregistered search")
    return [indexed[k] for k in slots]


def _nm(values, unit, shape):
    from pharmacophoremt import pyunitwizard as puw

    if unit not in ("angstrom", "nm"):
        raise ValueError("Explicit coordinate unit required")
    raw = np.asarray(values, dtype=object)
    if any(type(v) not in (float, int) for v in raw.flat):
        raise ValueError("Require numeric coordinates")
    x = np.asarray(values)
    if x.dtype.kind not in "ifu" or x.shape != shape or not np.isfinite(x).all():
        raise ValueError("Invalid coordinate inventory")
    return np.asarray(puw.get_value(puw.quantity(x.astype(float), unit), to_unit="nm"))


def _unique(keys):
    if (
        type(keys) is not list
        or not keys
        or not all(type(k) is str and k.strip() for k in keys)
        or len(set(keys)) != len(keys)
    ):
        raise ValueError("Require unique stable identities")


def _point_test(points, oxygen, origin, axes):
    # The numerical tolerance is confined to the analytic inclusive boundaries.
    center = bool(np.linalg.norm(points.mean(axis=0) - origin) <= 0.4 + 1e-12)
    if axes is None:
        return center, None
    if not center:
        return False, False
    for donor, h in axes:
        v = h - donor
        for atom in points[oxygen]:
            u = atom - donor
            d = np.linalg.norm(u)
            if (
                0.25 - 1e-12 <= d <= 0.35 + 1e-12
                and (u @ v) >= np.cos(np.pi / 6) * d * np.linalg.norm(v) - 1e-14
            ):
                return True, True
    return True, False


def _choose(row):
    search = row["search_id"]
    status = row["status"]
    if status in _FAILURES:
        _keys(row, "search_id", "status")
        return dict(search_id=search, status=status, poses=[], choices=None)
    _keys(
        row,
        "search_id",
        "status",
        "unit",
        "box_center",
        "heavy_ids",
        "elements",
        "donors",
        "poses",
    )
    if (
        status != "returned"
        or type(row["poses"]) is not list
        or not 1 <= len(row["poses"]) <= 2
    ):
        raise ValueError("Unrecognized or empty return")
    _unique(row["heavy_ids"])
    n = len(row["heavy_ids"])
    elements = row["elements"]
    if (
        type(elements) is not list
        or len(elements) != n
        or any(
            e not in {"C", "O", "N", "P", "S", "F", "Cl", "Br", "I", "B"}
            for e in elements
        )
    ):
        raise ValueError("Check heavy-atom elements")
    origin = _nm(row["box_center"], row["unit"], (3,))
    axes = None
    if row["donors"] is not None:
        if type(row["donors"]) is not list:
            raise ValueError("Invalid donor inventory")
        axes = []
        identifiers = set()
        for pair in row["donors"]:
            _keys(pair, "heavy_id", "hydrogen_id", "element", "xyz")
            ids = [pair["heavy_id"], pair["hydrogen_id"]]
            _unique(ids)
            p = _nm(pair["xyz"], row["unit"], (2, 3))
            if (
                pair["element"] not in ("N", "O")
                or not 0.07 < np.linalg.norm(p[1] - p[0]) < 0.14
                or ids[1] in identifiers
            ):
                raise ValueError("Review mapped donor")
            identifiers.add(ids[1])
            axes.append(p)
    poses = []
    for i, pose in enumerate(row["poses"], 1):
        _keys(pose, "pose_id", "rank", "xyz")
        if type(pose["rank"]) is not int or pose["rank"] != i:
            raise ValueError("Preserve native rank")
        x = _nm(pose["xyz"], row["unit"], (n, 3))
        center, direction = _point_test(x, np.array(elements) == "O", origin, axes)
        poses.append(
            dict(pose_id=pose["pose_id"], rank=i, center=center, directional=direction)
        )
    _unique([p["pose_id"] for p in poses])
    choices = {"first": 1}
    for k in _RULES[1:]:
        choices[k] = (
            None if poses[0][k] is None else next((p["rank"] for p in poses if p[k]), 0)
        )
    return dict(
        search_id=search,
        status=status,
        heavy_ids=row["heavy_ids"],
        poses=poses,
        choices=choices,
    )


def _freeze(slots, ledger):
    return [_choose(row) for row in _index(ledger, slots)]


def _evaluate(choices, outcomes):
    rows = []
    for decision, ref in zip(
        choices, _index(outcomes, [c["search_id"] for c in choices]), strict=True
    ):
        _keys(ref, "search_id", "status", "poses", "heavy_ids")
        if type(ref["poses"]) is not list:
            raise ValueError("Invalid outcomes")
        if ref["status"] != decision["status"] or ref["heavy_ids"] != decision.get(
            "heavy_ids"
        ):
            raise ValueError("Changed search status or correspondence")
        valid = bool(decision["poses"])
        flags = []
        for pose, item in zip(decision["poses"], ref["poses"], strict=True):
            _keys(item, "pose_id", "rank", "rmsd_angstrom")
            if (
                item["pose_id"] != pose["pose_id"]
                or type(item["rank"]) is not int
                or item["rank"] != pose["rank"]
            ):
                raise ValueError("Changed pose order")
            rms = item["rmsd_angstrom"]
            if rms is None:
                valid = False
            elif type(rms) not in (float, int) or not np.isfinite(rms) or rms < 0:
                raise ValueError("Invalid reference RMSD")
            else:
                flags.append(rms <= 2.0)
        if not valid:
            kind = "unavailable"
        elif flags[0]:
            kind = "first_at_risk" if not all(flags) else "first_safe"
        else:
            kind = "later_only" if any(flags) else "none"
        rules = {}
        for name in _RULES:
            selected = decision["choices"][name] if valid else None
            if selected is None:
                result = "unavailable"
            elif not selected:
                result = "abstain_loss" if flags[0] else "abstain"
            elif flags[selected - 1]:
                result = "retained" if flags[0] else "gain"
            else:
                result = "loss" if flags[0] else "wrong"
            rules[name] = result
        rows.append(dict(search_id=ref["search_id"], opportunity=kind, rules=rules))
    return dict(
        rows=rows,
        opportunities=dict(Counter(r["opportunity"] for r in rows)),
        rules={k: dict(Counter(r["rules"][k] for r in rows)) for k in _RULES},
    )


def _strict(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate ledger field")
    return dict(pairs)


def _select(registration, searches):
    content = searches.read_bytes()
    return dict(
        registration=_DIGEST,
        search_sha256=hashlib.sha256(content).hexdigest(),
        slots=_freeze(
            _slots(registration), json.loads(content, object_pairs_hook=_strict)
        ),
    )


def _check(registration, searches, choices, digest, outcomes):
    raw = choices.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Frozen choices differ")
    frozen = json.loads(raw, object_pairs_hook=_strict)
    expected = _select(registration, searches)
    if json.dumps(frozen, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("Frozen choices differ")
    return _evaluate(
        frozen["slots"], json.loads(outcomes.read_bytes(), object_pairs_hook=_strict)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest="command", required=True)
    for action in ("choose", "evaluate"):
        op = tasks.add_parser(action)
        for file in ("registration", "searches", "output"):
            op.add_argument(file, type=Path)
        if action == "evaluate":
            op.add_argument("--choices", type=Path, required=True)
            op.add_argument("--digest", required=True)
            op.add_argument("--outcomes", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "choose":
        result = _select(args.registration, args.searches)
    else:
        result = _check(
            args.registration, args.searches, args.choices, args.digest, args.outcomes
        )
    with args.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")
    print(_sha(args.output))


if __name__ == "__main__":
    main()
