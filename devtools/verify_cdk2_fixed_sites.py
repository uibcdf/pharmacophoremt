"""Independent checks on the fixed-site comparison, after transfer verification.

The original archive's verify.py checks the graph, all coordinates, alignment,
aromatic membership, donors, clearance, both selections and all reference errors.
This companion recomputes the new hypotheses and results directly from those
inputs, without importing the selection or readback drivers. Units are angstroms
and degrees unless a saved quantity explicitly declares another unit.
"""

import argparse
import csv
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
from molsysmt import pyunitwizard as puw

_ARMS = ("original", "turn", "shift", "combined")
_METHODS = ("contacts", "file", "disk", "geometry", "position", "directed")


def _load(path):
    return json.loads(path.read_bytes())


def _value(record, field, unit="angstrom"):
    q = puw.QuantityRecord.from_dict(record).to_quantity(field=field, unit=unit)
    return np.asarray(puw.get_value(q, to_unit=unit))


def _unit(vector):
    return vector / np.linalg.norm(vector)


def _plane(xyz):
    return np.linalg.eigh(np.cov(xyz.T))[1][:, 0]


def _check(actual, expected, tol=1e-8):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=tol)


def _projections(root, selected, primary):
    context = _load(selected / "receptor.json")
    assert context["source_indices"][322:325] == [609, 610, 611]
    assert context["support_atom_indices"] == [324, 323, 322]
    assert primary["atoms"][611] == [81, "GLU", "O", "O"]
    ca, c, o = _value(primary["coordinates"], "coordinates")[609:612]
    axis = _unit(o - c)
    side = _unit(np.cross(np.cross(axis, ca - c), axis))
    directions = np.array([0.5 * axis + s * np.sqrt(0.75) * side for s in (1, -1)])
    centers = o + 3 * directions
    _check(directions, context["directions"])
    _check(_value(context["origins"], "origin"), np.stack([o, o]))
    disk = _load(root / "prepared/disk.json")["interaction_sites"][0]
    for kind in ("directed", "position"):
        for j in (0, 1):
            query = _load(selected / f"{kind}-{j}.json")
            assert query["units"] == {"length": "nm", "direction": "dimensionless"}
            ring, donor = query["interaction_sites"]
            assert ring == disk and not donor["essential"] and donor["weight"] == 1
            assert donor["features"] == ["hb donor"]
            shape = donor["shape"]
            _check(10 * np.array(shape["center"]), centers[j])
            _check(10 * shape["radius"], 1)
            if kind == "directed":
                _check(shape["direction"], -directions[j])
            else:
                assert shape["type"] == "sphere" and "direction" not in shape
    return (
        centers,
        directions,
        10 * np.array(disk["shape"]["center"]),
        np.array(disk["shape"]["normal"]),
    )


def _score(distance_nm, angle, *, zero=False):
    """Apply the stated numerical limits only for the post-readback check."""
    if zero and distance_nm <= 1e-9 and angle <= 1e-5:
        return 0.0
    return max(distance_nm / 0.4, angle / 30)


def _reorder(method, scores, errors):
    if method == "geometry":
        return _ordered(errors)
    return _ordered({i: (scores[i][0], x) for i, x in errors.items()})


def _sensitivity(arm, code, method, scores, grades, frozen, errors):
    measured, groups = _ordered(scores)
    if method in ("geometry", "position", "directed"):
        saved, tied = _reorder(method, scores, {i: g[3] for i, g in grades.items()})
        zeroed = _reorder(method, scores, {i: g[4] for i, g in grades.items()})
        alternative = _reorder(method, scores, {i: g[5] for i, g in grades.items()})
        assert zeroed == alternative, (arm, code, method, "numerical limit")
    else:
        saved, tied = measured, groups
        zeroed = (measured, groups)
    assert saved == frozen["orders"][method] and tied == frozen["ties"][method]

    def metrics(order, ties):
        chosen = set(order[:5])
        hits = set(np.flatnonzero(errors <= 2))
        first = next((n for n, i in enumerate(order, 1) if i in hits), "-")
        boundary = next(
            (g for g in ties if len(order) > 5 and order[4] in g and order[5] in g), []
        )
        fixed = bool(chosen.intersection(hits).difference(boundary))
        lower = fixed or len(chosen.intersection(boundary)) > len(set(boundary) - hits)
        upper = fixed or bool(set(boundary) & hits)
        return [first, len(chosen & hits), int(lower), int(upper)]

    rows = []
    base = metrics(saved, tied)
    for kind, (order, ties) in (("independent", (measured, groups)), ("zero", zeroed)):
        summary = metrics(order, ties)
        rows.append(
            {
                "placement": arm,
                "compound": code,
                "method": method,
                "calculation": kind,
                "order_changed": int(order != saved),
                "ties_changed": int(ties != tied),
                "prefix_changed": int(order[:5] != saved[:5]),
                "membership_changed": int(set(order[:5]) != set(saved[:5])),
                "first_rank_changed": int(summary[0] != base[0]),
                "first_close_rank": summary[0],
                "selected_close": summary[1],
                "min_recovered": summary[2],
                "max_recovered": summary[3],
                "indices": " ".join(map(str, order[:5])),
                "tied_indices": "|".join(" ".join(map(str, g)) for g in ties) or "-",
            }
        )
    return saved, tied, rows


def _inspect(row, xyz, rings, pairs, query, maxima):
    centers, directions, target, normal = query
    measured = {}
    for atoms in rings:
        points = xyz[atoms]
        distance = np.linalg.norm(points.mean(axis=0) - target)
        plane = _plane(points)
        angle = np.degrees(
            np.arctan2(np.linalg.norm(np.cross(plane, normal)), abs(plane @ normal))
        )
        if distance <= 4 and angle <= 30:
            measured[tuple(sorted(atoms))] = (distance, angle)
    assert len(measured) == len(row["rings"]) > 0
    assert set(measured) == {tuple(sorted(r["atom_indices"])) for r in row["rings"]}
    archived = []
    for r in row["rings"]:
        distance, angle = measured[tuple(sorted(r["atom_indices"]))]
        nm = float(_value(r["distance"], "distance", "nm"))
        saved = nm * 10
        theta = float(_value(r["angle"], "angle", "degree"))
        archived.append((nm, theta))
        assert r["error"] == _score(nm, theta)
        _check(saved, distance)
        _check(theta, angle, 1e-5)
        maxima[0] = max(maxima[0], abs(distance - saved))
        maxima[1] = max(maxima[1], abs(angle - theta))
        _check(r["error"], max(distance / 4, angle / 30), 1e-5 / 30)
    error = min(max(d / 4, a / 30) for d, a in measured.values())
    _check(row["ring_error"], error, 1e-5 / 30)
    grades = [error]
    for kind in ("position", "directed"):
        evidence = []
        for j, center in enumerate(centers):
            valid = {}
            for donor, h in pairs:
                dist = np.linalg.norm(xyz[donor] - center)
                toward = _unit(xyz[donor] - xyz[h]) @ directions[j]
                if dist <= 1 and (kind == "position" or toward >= np.sqrt(0.75)):
                    valid[donor, h] = dist
            if valid:
                evidence.append(j)
            result = row["native"][kind][j]
            found = result["assignments"]
            assert [a["site_index"] for a in found] == ([0, 1] if valid else [0])
            assert result["fit_value"] == (1 if valid else 0.5)
            atom_ids = tuple(sorted(found[0]["atom_indices"]))
            _check(
                _value(found[0]["distance"], "distance", "nm") * 10,
                measured[atom_ids][0],
            )
            if valid:
                assigned = tuple(found[1]["atom_indices"])
                _check(
                    _value(found[1]["distance"], "distance", "nm") * 10, valid[assigned]
                )
        assert row["support"][kind] == evidence
        grades.append(bool(evidence))
    grades.append(min(_score(d, a) for d, a in archived))
    grades.append(min(_score(d, a, zero=True) for d, a in archived))
    grades.append(min(_score(d / 10, a, zero=True) for d, a in measured.values()))
    assert row["ring_error"] == grades[3]
    return grades


def _ordered(scores):
    groups = defaultdict(list)
    for i, key in scores.items():
        groups[key].append(i)
    groups = [sorted(groups[k]) for k in sorted(groups)]
    return [i for g in groups for i in g], [g for g in groups if len(g) > 1]


def _check_result(row, order, ties, errors, support):
    close = set(np.flatnonzero(errors <= 2))
    selected = [i for i in order[:5] if i in close]
    rank = next((str(n) for n, i in enumerate(order, 1) if i in close), "-")
    assert row["first_close_rank"] == rank
    assert row["close_indices"] == (" ".join(map(str, selected)) or "-")
    assert int(row["selected_close"]) == len(selected)
    assert int(row["generated_close"]) == len(close)
    assert int(row["eligible"]) == len(order)
    assert int(row["eligible_close"]) == len(close.intersection(order))
    assert row["donor_supported"] == str(support)
    crossing = [g for g in ties if len(order) > 5 and order[4] in g and order[5] in g]
    assert int(row["cutoff_tie_size"]) == sum(map(len, crossing))
    for field, last in (("min_recovered", True), ("max_recovered", False)):
        trial = list(order)
        for g in crossing:
            start = order.index(g[0])
            trial[start : start + len(g)] = sorted(
                g, key=lambda i: (i in close) == last
            )
        assert int(row[field]) == int(bool(close.intersection(trial[:5])))


def _verify(root, selected, report, diagnosis=None):
    if not __debug__:
        raise RuntimeError("Independent verification requires assertions")
    assert (
        sha256((root / "readback/results.json").read_bytes()).hexdigest()
        == "f014f2e7105b85874fd24238c9f5cae76882222477c3735ee882edbb46735efb"
    )
    diagnostics = _load(root / "prepared/diagnostics.json")
    query = _projections(root, selected, diagnostics["1HCK"])
    references = _load(root / "readback/results.json")["files"]
    with (report / "files.csv").open() as stream:
        results = {
            (r["placement"], r["compound"], r["method"]): r
            for r in csv.DictReader(stream)
        }
    with (selected / "choices.csv").open() as stream:
        choices = {(r["placement"], r["compound"]): r for r in csv.DictReader(stream)}
    assert len(results) == 288 and len(choices) == 48
    count = 0
    changes = []
    maxima = np.zeros(2)
    for arm in _ARMS:
        frozen = _load(selected / f"{arm}.json")
        original = _load(root / f"freeze/{arm}/orders.json")
        assert frozen.keys() == original.keys() and len(frozen) == 12
        for code, old in original.items():
            sy = msm.h5msm.read(root / f"freeze/{arm}/{code}.h5msm")
            xyz = puw.get_value(msm.get(sy, coordinates=True), to_unit="angstrom")
            assert list(msm.get(sy, structure_id=True)) == list(map(str, range(96)))
            rings = diagnostics[code]["placement"]["ring_atom_indices"]
            selected_file = frozen[code]
            poses = selected_file["evidence"]
            indices = [
                i
                for i, contacts in enumerate(old["contacts"]["1HCK"])
                if contacts is not None
            ]
            assert [p["structure_index"] for p in poses] == indices
            count += len(indices)
            grades = {
                i: _inspect(p, xyz[i], rings, old["pairs"], query, maxima)
                for i, p in zip(indices, poses, strict=True)
            }
            separation = np.minimum(
                *(_value(m["minimum"], "minimum") for m in old["measurements"].values())
            )

            def priority(i):
                left, right = (
                    set(old["contacts"][k][i] or []) for k in ("1HCK", "1HCL")
                )
                return (not (left & right), not (left | right), -separation[i])

            keys = {
                "file": {i: i for i in indices},
                "disk": {i: 0 for i in indices},
                "contacts": {i: priority(i) for i in indices},
                "geometry": {i: x[0] for i, x in grades.items()},
                "position": {i: (not x[1], x[0]) for i, x in grades.items()},
                "directed": {i: (not x[2], x[0]) for i, x in grades.items()},
            }
            ref = references[arm][code]
            errors = _value(ref["rmsds"], "rmsd")
            assert int(choices[arm, code]["eligible"]) == len(indices)
            for method in _METHODS:
                if diagnosis is None:
                    order, ties = _ordered(keys[method])
                    assert order == selected_file["orders"][method], (arm, code, method)
                    assert ties == selected_file["ties"][method], (arm, code, method)
                else:
                    order, ties, details = _sensitivity(
                        arm, code, method, keys[method], grades, selected_file, errors
                    )
                    changes.extend(details)
                assert list(map(int, choices[arm, code][method].split())) == order[:5]
                support = (
                    sum(not s[0] for s in keys[method].values())
                    if method in ("position", "directed")
                    else "-"
                )
                _check_result(results[arm, code, method], order, ties, errors, support)
    assert count == 1372
    if diagnosis is not None:
        with diagnosis.open("x", newline="") as stream:
            writer = csv.DictWriter(
                stream, fieldnames=list(changes[0]), lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(changes)
        print("Sensitivity only. Full precision differences are retained in the CSV.")
    print(
        "Verified",
        count,
        "eligible structures,",
        4 * count,
        "native evaluations,",
        len(results),
        "orders",
    )
    print(
        "Maximum differences for qualifying rings",
        maxima[0],
        "angstrom,",
        maxima[1],
        "degree",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("selection", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument(
        "--diagnose-roundoff",
        type=Path,
        metavar="CSV",
        help="Diagnose discrepancies separately from strict verification.",
    )
    args = parser.parse_args()
    _verify(args.archive, args.selection, args.report, args.diagnose_roundoff)


if __name__ == "__main__":
    main()
