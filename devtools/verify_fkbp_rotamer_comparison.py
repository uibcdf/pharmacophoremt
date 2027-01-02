"""Independently verify the retained rotamer and elastic outcome tables."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation

from devtools.fkbp_elastic_targets import _paths
from devtools.fkbp_rotamer_comparison import _ARMS, _DISTANCES
from devtools.fkbp_transfer import _load


def _fit(coords, reference, anchors):
    point = coords[anchors].mean(axis=0)
    origin = reference[anchors].mean(axis=0)
    rotation, _ = Rotation.align_vectors(
        reference[anchors] - origin, coords[anchors] - point
    )
    return rotation.apply(coords - point) + origin


def _dihedrals(coords, quartets):
    a, b, c, d = coords[np.asarray(quartets)].transpose(1, 0, 2)
    axis = c - b
    axis /= np.linalg.norm(axis, axis=1, keepdims=True)
    left, right = a - b, d - c
    left -= np.sum(left * axis, axis=1, keepdims=True) * axis
    right -= np.sum(right * axis, axis=1, keepdims=True) * axis
    return np.arctan2(
        np.sum(np.cross(axis, left) * right, axis=1), np.sum(left * right, axis=1)
    )


def _angle_check(xyz, quartets, expected):
    observed = _dihedrals(xyz, quartets)
    np.testing.assert_allclose(np.cos(observed), np.cos(expected), atol=1e-9, rtol=0)
    np.testing.assert_allclose(np.sin(observed), np.sin(expected), atol=1e-9, rtol=0)


def _open(xyz, mapping, ref):
    fitted = _fit(xyz, ref, mapping["anchors"])
    a, b = fitted[np.asarray(mapping["pairs"])].transpose(1, 0, 2)
    v = b - a
    lengths = np.linalg.norm(v, axis=1)
    unit = v / lengths[:, None]
    tips = a + 0.3 * unit
    distance = cdist(tips, fitted[mapping["heavy"]])
    margin = distance.min(axis=1) - 0.12
    nearest = np.asarray(mapping["heavy"])[distance.argmin(axis=1)]
    return fitted, tips, unit, margin, nearest, lengths


def _class(tips, unit, margin, centers):
    vector = np.r_[tips.ravel(), margin, unit.ravel() / 10]
    distance = np.linalg.norm(centers - vector, axis=1)
    return (
        -2
        if np.count_nonzero(abs(distance - distance.min()) <= 1e-10) > 1
        else int(distance.argmin())
    )


def _partition(start, pieces):
    """Three-factor Shapley formula with explicit subset weights."""
    distance = {
        bits: np.linalg.norm(start + sum((pieces[i] for i in bits), np.zeros(3)))
        for n in range(4)
        for bits in combinations(range(3), n)
    }
    result = np.zeros(3)
    for i in range(3):
        other = tuple(k for k in range(3) if k != i)
        for n, weight in enumerate((1 / 3, 1 / 6, 1 / 3)):
            for keys in combinations(other, n):
                result[i] += weight * (
                    distance[tuple(sorted((*keys, i)))] - distance[keys]
                )
    return result


def _contacts(coords, heavy):
    distance = cdist(coords[heavy], coords[heavy])
    return set(zip(*np.nonzero(np.triu(distance <= 0.10, k=1)), strict=True))


def _check(xyz, ref, centers, mapping, target, row, parent, initial_contacts):
    _, tips, unit, margin, nearest, lengths = _open(xyz, mapping, ref)
    np.testing.assert_allclose(lengths, row["xh_lengths_nm"], atol=1e-9, rtol=0)
    if row["status"] == "invalid_donor_geometry":
        assert np.any((lengths <= 0.07) | (lengths >= 0.14))
        return 0.0
    np.testing.assert_allclose(tips[0], row["tip_nm"], atol=1e-9, rtol=0)
    np.testing.assert_allclose(margin[0], row["clearance_nm"], atol=1e-9, rtol=0)
    assert row["nearest"] == nearest[0]
    assert row["label"] == _class(tips, unit, margin, centers)
    edges = np.asarray(mapping["edges"])
    initial = np.linalg.norm(parent[edges[:, 1]] - parent[edges[:, 0]], axis=1)
    changed = np.abs(
        np.linalg.norm(xyz[edges[:, 1]] - xyz[edges[:, 0]], axis=1) - initial
    )
    np.testing.assert_allclose(
        changed.max(), row["max_bond_change_nm"], atol=1e-10, rtol=0
    )
    bond = changed.argmax()
    if changed[bond] > 1e-12:
        np.testing.assert_array_equal(edges[bond], row["bond_witness"])
    new_pairs = _contacts(xyz, mapping["heavy"]) - initial_contacts
    heavy = mapping["heavy"]
    assert sorted([heavy[i], heavy[j]] for i, j in new_pairs) == row["new_heavy_pairs"]
    admissible = changed.max() <= 0.03 and not new_pairs
    assert row["structural"] == admissible
    if target is not None:
        error = float(np.linalg.norm(tips[0] - target["tip_nm"][1]))
        np.testing.assert_allclose(error, row["target_error_nm"], atol=1e-9, rtol=0)
        assert row["hits"] == [
            admissible and margin[0] > 0 and error <= t for t in _DISTANCES
        ]
    return float(np.linalg.norm(tips[0] - row["tip_nm"]))


def _verify(transfer, selected, run):
    report = json.loads((run / "report.json").read_text())
    selection = json.loads((selected / "targets.json").read_text())
    totals = {
        arm: dict(
            slots=0, available=0, measured=0, clear=0, structural=0, hit=[0, 0, 0]
        )
        for arm in _ARMS
    }
    checks = []
    cases = {}
    for entry, definitions in report.items():
        base, kin = _paths(transfer, "nm", entry)
        m = json.loads((base / "mapping.json").read_text())
        centers = _load(kin / "models.npz")["directional"]
        ref = _load(selected / f"{entry}.npz")["reference"]
        cases[entry] = {}
        for mechanism, row in definitions.items():
            expected = selection[entry]["cases"][mechanism]["chosen"]
            if expected is None:
                assert row is None
                continue
            assert row["target"] == expected
            xyz = _load(run / f"{entry}-{mechanism}" / "coordinates.npz")
            parent = xyz["parent"]
            a, tip, direction, _, _, _ = _open(parent, m, ref)
            b, _, next_direction, _, _, _ = _open(xyz["destination"], m, ref)
            oxygen, blocker = m["pairs"][0][0], expected["nearest"][0]
            effect = _partition(
                tip[0] - a[blocker],
                [
                    b[oxygen] - a[oxygen],
                    0.3 * (next_direction[0] - direction[0]),
                    a[blocker] - b[blocker],
                ],
            )
            np.testing.assert_allclose(
                effect, expected["contribution_nm"], atol=1e-8, rtol=0
            )
            initial = _contacts(parent, m["heavy"])
            rows = {k: row[k] for k in ("parent", "destination", "oracle")}
            for arm, series in row["proposals"].items():
                assert len(series) == 4
                for s, case in enumerate(series):
                    if case["status"] != "unavailable":
                        rows[f"{arm}{s}"] = case
                for key, n in row["summary"][arm].items():
                    if key == "hit":
                        totals[arm][key] = [
                            x + y for x, y in zip(totals[arm][key], n, strict=True)
                        ]
                    else:
                        totals[arm][key] += n
            for arm, endpoint in row["relaxed"].items():
                if "minimization" in endpoint:
                    rows["relaxed_" + arm] = endpoint
            assert rows.keys() == xyz.keys()
            for key, result in rows.items():
                checks.append(
                    _check(xyz[key], ref, centers, m, expected, result, parent, initial)
                )
                if key in ("parent", "oracle"):
                    angles = row[
                        "torsions_from_degrees"
                        if key == "parent"
                        else "torsions_to_degrees"
                    ]
                    _angle_check(xyz[key], row["quartets"], np.deg2rad(angles))
                if key.startswith(("local", "combined")):
                    choice = row["torsion_requests"][int(key[-1])]
                    _angle_check(
                        xyz[key], row["quartets"], np.asarray(choice["angles"])
                    )
            keep = (
                "target",
                "torsion_delta_degrees",
                "library",
                "parent",
                "oracle",
                "summary",
                "proposals",
                "relaxed",
            )
            cases[entry][mechanism] = {k: row[k] for k in keep}
    return dict(
        cases=cases,
        totals=totals,
        cutoffs_nm=list(_DISTANCES),
        verified_endpoints=len(checks),
        max_tip_delta_nm=max(checks, default=0.0),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "selected", "run", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    result = _verify(args.transfer, args.selected, args.run)
    with args.output.open("x") as file:
        print(json.dumps(result, indent=2, allow_nan=False), file=file)
