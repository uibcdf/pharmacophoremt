"""Check coordinate interventions, relaxed controls and matched FKBP outcomes."""

import argparse
import json
from pathlib import Path

import numpy as np

from devtools.fkbp_coupled_motion import _ARMS, _BACKGROUNDS, _RELAX
from devtools.fkbp_elastic_targets import _paths
from devtools.fkbp_rotamer_comparison import _DISTANCES
from devtools.fkbp_transfer import _load
from devtools.verify_fkbp_rotamer_comparison import _angle_check, _check, _contacts

_PLANS = tuple(f"{base}_{arm}" for base in _BACKGROUNDS for arm in _ARMS) + (
    "alternate_11",
    "placed_00",
    "placed_11",
)


def _coordinates_match_direct(a, b):
    if a.keys() != b.keys():
        raise ValueError("Repeat did not preserve every direct structure")
    max_delta = 0.0
    for key in a:
        np.testing.assert_allclose(a[key], b[key], rtol=0, atol=1e-9)
        max_delta = max(max_delta, float(np.max(abs(a[key] - b[key]))))
    return max_delta


def _test_fixed(a, b, indices):
    np.testing.assert_allclose(a[indices], b[indices], rtol=0, atol=1e-10)


def _test_placements(xyz, direct, mapping):
    xyz0 = xyz["blocked_00"]
    groups = direct["regions"]
    ids = np.arange(len(xyz0))
    outside = np.setdiff1d(ids, np.concatenate([group["atoms"] for group in groups]))
    for arm, info in direct["placement"].items():
        before = xyz[f"blocked_{arm[-2:]}"]
        final = xyz[arm]
        _test_fixed(before, final, outside)
        for group in groups:
            indices = group["atoms"]
            # Intraresidue distances survive a rigid placement.
            for a in indices:
                np.testing.assert_allclose(
                    np.linalg.norm(before[indices] - before[a], axis=1),
                    np.linalg.norm(final[indices] - final[a], axis=1),
                    rtol=0,
                    atol=1e-10,
                )
        for row in info["seams"]:
            p, q = (mapping["keys"].index(atom) for atom in row["atoms"])
            expected = np.linalg.norm(final[p] - final[q]) - np.linalg.norm(
                xyz0[p] - xyz0[q]
            )
            np.testing.assert_allclose(row["change_nm"], expected, rtol=0, atol=1e-10)


def _compact(record, mapping):
    if record["status"] != "measured":
        return record
    result = {
        k: record[k]
        for k in (
            "status",
            "clearance_nm",
            "target_error_nm",
            "label",
            "destination_class",
            "structural",
            "hits",
            "max_bond_change_nm",
        )
    }
    result["nearest_atom"] = mapping["keys"][record["nearest"]]
    result["limiting_bond"] = [mapping["keys"][i] for i in record["bond_witness"]]
    result["new_heavy_pairs"] = len(record["new_heavy_pairs"])
    if "minimization" in record:
        result["minimization"] = record["minimization"]
    return result


def _summaries(outcomes):
    measured = [r for r in outcomes if r["status"] == "measured"]
    return dict(
        possible=len(outcomes),
        measured=len(measured),
        clear=sum(r["clearance_nm"] > 0 for r in measured),
        structural=sum(r["structural"] for r in measured),
        target_hits=[
            sum(r["hits"][i] for r in measured) for i in range(len(_DISTANCES))
        ],
        converged=sum(
            r.get("minimization", {}).get("converged", False) for r in measured
        ),
    )


def _verify(transfer, selected, run, repeat):
    result = json.loads((run / "report.json").read_text())
    repeated = json.loads((repeat / "report.json").read_text())
    targets = json.loads((selected / "targets.json").read_text())
    discrepancies = []
    repeat_delta = 0.0
    cases = {}
    known = {key: [] for key in _PLANS}
    relaxed = {key: [] for key in _RELAX}
    for entry, definitions in result.items():
        base, kin = _paths(transfer, "nm", entry)
        m = json.loads((base / "mapping.json").read_text())
        m["keys"] = [[int(residue), name, atom] for residue, name, atom in m["keys"]]
        centers = _load(kin / "models.npz")["directional"]
        references = _load(selected / f"{entry}.npz")
        cases[entry] = {}
        for name, case in definitions.items():
            expected = targets[entry]["cases"][name]["chosen"]
            assert case["target"] == expected
            xyz = _load(run / f"{entry}-{name}" / "coordinates.npz")
            rep = _load(repeat / f"{entry}-{name}" / "coordinates.npz")
            direct = case["direct"]
            assert set(direct["points"]) == set(_PLANS) == set(rep)
            repeat_delta = max(
                repeat_delta,
                _coordinates_match_direct({key: xyz[key] for key in _PLANS}, rep),
            )
            initial = _contacts(xyz["blocked_00"], m["heavy"])
            np.testing.assert_allclose(
                [xyz["blocked_00"], xyz["open_11"]],
                references[name],
                rtol=0,
                atol=1e-9,
            )
            _test_placements(xyz, direct, m)
            checkpoints = {}
            for key in _PLANS:
                measurement = direct["points"][key]
                delta = _check(
                    xyz[key],
                    references["reference"],
                    centers,
                    m,
                    expected,
                    measurement,
                    xyz["blocked_00"],
                    initial,
                )
                discrepancies.append(delta)
                # Compare threshold decisions across the two execution policies.
                original = _compact(measurement, m)
                again = _compact(repeated[entry][name]["direct"]["points"][key], m)
                for field in (
                    "status",
                    "hits",
                    "structural",
                    "label",
                    "destination_class",
                    "nearest_atom",
                ):
                    assert original.get(field) == again.get(field), (
                        entry,
                        name,
                        key,
                        field,
                    )
                for i, q in enumerate(direct["quartets"]):
                    _angle_check(xyz[key], q, direct["angles_radians"][key][i])
                if key.startswith(("blocked_", "open_")):
                    scheme, arm = key.split("_")
                    reference_id = f"{scheme}_{'00' if scheme == 'blocked' else '11'}"
                    unchanged = set(range(len(xyz[key])))
                    for i, changed in enumerate(arm):
                        if changed != reference_id[-2 + i]:
                            unchanged.intersection_update(direct["fixed"][i])
                    _test_fixed(xyz[key], xyz[reference_id], sorted(unchanged))
                known[key].append(original)
                checkpoints[key] = original
            outcomes = {}
            for key, row in case["relaxed"].items():
                if f"relaxed_{key}" in xyz:
                    discrepancies.append(
                        _check(
                            xyz[f"relaxed_{key}"],
                            references["reference"],
                            centers,
                            m,
                            expected,
                            row,
                            xyz["blocked_00"],
                            initial,
                        )
                    )
                outcomes[key] = _compact(row, m)
                relaxed[key].append(outcomes[key])
            cases[entry][name] = dict(
                target=expected,
                direct=checkpoints,
                relaxed=outcomes,
                effects=direct["effects"],
                placement=direct["placement"],
            )
    return dict(
        cases=cases,
        direct={k: _summaries(rows) for k, rows in known.items()},
        relaxed={k: _summaries(rows) for k, rows in relaxed.items()},
        cutoffs_nm=list(_DISTANCES),
        checks=dict(
            endpoints=len(discrepancies),
            max_tip_delta_nm=max(discrepancies, default=0.0),
            repeat_coordinate_delta_nm=repeat_delta,
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("transfer", "selected", "run", "repeat", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    data = _verify(a.transfer, a.selected, a.run, a.repeat)
    with a.output.open("x") as stream:
        print(json.dumps(data, indent=2, allow_nan=False), file=stream)
