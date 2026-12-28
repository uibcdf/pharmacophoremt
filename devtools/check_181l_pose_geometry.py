"""Independent geometry control for the frozen 181L aromatic queries only."""

import argparse
import json
from math import acos, cos, degrees, dist, isclose, radians
from pathlib import Path

import numpy as np

from devtools.receive_181l_site_pilot import _length_record, _nm, _require
from pharmacophoremt import pyunitwizard as puw

_LENGTH_TOL = 1e-12  # nm
_AXIS_TOL = 1e-10  # dimensionless


def _measure(value, field, unit):
    return puw.QuantityRecord.from_quantity(
        puw.quantity(value, unit), field=field, unit=unit
    ).to_dict()


def _geometry(query, coordinates, atoms):
    """Use original pose order (C1 to C6 first), without a pose transform."""
    _require(query["units"]["length"] == "nm", "Expected the saved nm query")
    disk, *excluded = query["interaction_sites"]
    shape = disk["shape"]
    _require(
        disk["features"] == ["aromatic ring"]
        and disk["essential"]
        and shape["type"] == "disk"
        and shape["radius"] == 0.4
        and len(excluded) == 35,
        "Unexpected 181L hypothesis",
    )
    xyz = _nm(puw.quantity(coordinates["value"], coordinates["unit"]))
    _require(
        len(atoms) in (6, 8)
        and len(set(atoms)) == len(atoms)
        and xyz.shape == (len(atoms), 3)
        and np.isfinite(xyz).all(),
        "Expected finite coordinates for each distinct bound carbon",
    )
    # The provider uses rectangular SVD. Check its plane with the smallest
    # eigenvector of the centered second moment for this six-member ring.
    center = xyz[:6].mean(axis=0)
    delta = xyz[:6] - center
    values, axes = np.linalg.eigh(delta.T @ delta)
    _require(values[1] > values[0] + 1e-10, "Indeterminate ring plane")
    normal = np.asarray(shape["normal"])
    _require(
        isclose(np.linalg.norm(normal), 1, abs_tol=1e-12, rel_tol=0),
        "Invalid disk normal",
    )
    cosine = min(1.0, abs(float(axes[:, 0] @ normal)))
    distance = dist(center, shape["center"])
    cutoff = cos(radians(30))
    _require(
        abs(distance - shape["radius"]) > _LENGTH_TOL
        and abs(cosine - cutoff) > _AXIS_TOL,
        "Ambiguous disk boundary",
    )
    assigned = distance < shape["radius"] and cosine > cutoff
    clashes = []
    for index, site in enumerate(excluded, 1):
        sphere = site["shape"]
        _require(
            site["features"] == ["excluded volume"]
            and sphere["type"] == "sphere"
            and sphere["radius"] == 0.12,
            "Unexpected exclusion",
        )
        for atom, point in zip(atoms, xyz, strict=True):
            margin = dist(point, sphere["center"]) - sphere["radius"]
            _require(abs(margin) > _LENGTH_TOL, "Ambiguous exclusion boundary")
            if margin < 0:
                clashes.append(dict(site_index=index, atom_index=atom))
    return center, cosine, distance, assigned, clashes


def _verify(query, pose, binding, native):
    atoms = binding["atom_indices"]
    center, cosine, distance, assigned, clashes = _geometry(
        query, pose["coordinates"], atoms
    )
    ring = native["recognition"]["aromatic_ring"]
    _require(
        ring["atom_offsets"] == [0, 6] and ring["atom_indices"] == atoms[:6],
        "Expected exactly the six mapped aromatic carbons",
    )
    plane = native["recognition"]["aromatic_geometry"]
    observed = _nm(_length_record(plane["centers"], None))[0, 0]
    normal = np.asarray(plane["normals"])[0, 0]
    target = query["interaction_sites"][0]["shape"]["normal"]
    _require(
        dist(center, observed) <= _LENGTH_TOL
        and abs(abs(float(normal @ target)) - cosine) <= _AXIS_TOL,
        "Independent ring geometry disagrees",
    )
    expected = "matched" if assigned and not clashes else "not_matched"
    _require(
        native["status"] == expected
        and native["fit_value"] == float(assigned)
        and native["missing_essential_sites"] == ([] if assigned else [0])
        and native["excluded_volume_clashes"] == clashes
        and len(native["assignments"]) == int(assigned),
        "Independent decision or vetoes disagree",
    )
    if assigned:
        (assignment,) = native["assignments"]
        _require(
            assignment["site_index"] == 0
            and assignment["feature"] == "aromatic ring"
            and assignment["atom_indices"] == atoms[:6]
            and abs(
                float(_nm(_length_record(assignment["distance"], "distance")))
                - distance
            )
            <= _LENGTH_TOL,
            "Independent assignment disagrees",
        )
    return {
        "status": expected,
        "fit_value": float(assigned),
        "assigned_atom_indices": atoms[:6] if assigned else [],
        "missing_essential_sites": [] if assigned else [0],
        "excluded_volume_clashes": clashes,
        "center_distance": _measure(distance, "center_distance", "nm"),
        "axis_angle": _measure(degrees(acos(cosine)), "axis_angle", "degree"),
    }


def _take_lengths(row):
    """Read detached distances and plane measurements in a common unit."""
    report = row["native_result"]
    planes = report["recognition"]["aromatic_geometry"]
    lengths = {
        key: _nm(_length_record(planes.pop(key), None))
        for key in ("centers", "rms_deviation", "max_deviation")
    }
    _require(len(report["assignments"]) <= 1, "Unexpected assignment count")
    for assignment in report["assignments"]:
        lengths["distance"] = _nm(
            _length_record(assignment.pop("distance"), "distance")
        )
    return lengths


def _compare_reports(first, second):
    # Remove only the validated length records from these fresh JSON objects.
    left, right = _take_lengths(first), _take_lengths(second)
    _require(first == second and left.keys() == right.keys(), "Native evidence changed")
    errors = {}
    for key in left:
        a, b = left[key], right[key]
        _require(
            a.shape == b.shape and np.isfinite(a).all() and np.isfinite(b).all(),
            "Missing or invalid native measurement",
        )
        errors[key] = float(np.max(np.abs(a - b)))
        _require(errors[key] <= _LENGTH_TOL, f"Native {key} disagrees")
    return errors


def _check_report(case, report):
    """Reject a ledger decision that disagrees with the detached native result."""
    binding = case["annotation"]["binding"]
    decision = case["annotation"]["decision"]
    _require(
        binding["pose_index"] == case["pose_index"]
        and binding["pose_id"] == report["pose_id"]
        and binding["receptor_state_id"] == case["job"]["occurrence_id"]
        and binding["partner_state_id"] == case["original_pose"]["partner_state_id"]
        and binding["atom_indices"] == report["selected_atom_indices"]
        and binding["chemical_state_index"] == report["chemical_state"]
        and binding["structure_index"] == report["structure_index"]
        and all(
            decision[key] == report[key]
            for key in (
                "status",
                "fit_value",
                "missing_essential_sites",
                "excluded_volume_clashes",
            )
        ),
        "Saved annotation differs from native report",
    )


def _replay(nm, angstrom):
    baseline = json.loads((nm / "summary.json").read_bytes())
    replay = json.loads((angstrom / "summary.json").read_bytes())
    _require(
        baseline.pop("application_length") == "nm"
        and replay.pop("application_length") == "angstrom"
        and baseline == replay,
        "Expected matching studies run in nm and angstrom",
    )
    for name in ("ledger.jsonl", "attribution.json"):
        _require(
            (nm / name).read_bytes() == (angstrom / name).read_bytes(),
            f"Changed {name}",
        )
    cases = [
        json.loads(line) for line in (nm / "ledger.jsonl").read_bytes().splitlines()
    ]
    mapped = {
        (case["job"]["id"], case["original_pose"]["pose_id"]): case
        for case in cases
        if case["annotation"] is not None
    }
    expected = 36 if "benzene_study_sha256" in baseline else 9
    _require(
        len(cases) == 70 and len(mapped) == expected, "Incomplete annotation ledger"
    )
    maxima = {}
    with (
        (nm / "native.jsonl").open("rb") as a,
        (angstrom / "native.jsonl").open("rb") as b,
    ):
        for first, second in zip(a, b, strict=True):
            row = json.loads(first)
            key = row["job_id"], row["native_result"]["pose_id"]
            _require(key in mapped, "Unexpected or repeated native pose")
            _check_report(mapped.pop(key), row["native_result"])
            other = json.loads(second)
            for item, unit in [(row, "nanometer"), (other, "angstrom")]:
                planes = item["native_result"]["recognition"]["aromatic_geometry"]
                _require(
                    planes["centers"]["manifest"]["unit"] == unit,
                    "Unexpected application unit in native geometry",
                )
            for field, error in _compare_reports(row, other).items():
                maxima[field] = max(error, maxima.get(field, 0.0))
    _require(not mapped, "Missing native pose")
    return {key: _measure(value, key, "nm") for key, value in maxima.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Compare two independent 181L annotation runs"
    )
    parser.add_argument("nm", type=Path)
    parser.add_argument("angstrom", type=Path)
    args = parser.parse_args()
    print(json.dumps(_replay(args.nm, args.angstrom), indent=2, allow_nan=False))
