"""Check CDK2 geometric claims offline against the four published tables."""

import csv
from collections import defaultdict
from pathlib import Path


def _rows(name):
    folder = Path(__file__).resolve().parents[3] / "devguide/evidence"
    with (folder / f"cdk2_{name}_20261226.csv").open() as stream:
        return list(csv.DictReader(stream))


def _key(row):
    return row["compound"], row["reference"], int(row["conformer"])


def _value(field, unit="angstrom"):
    number, suffix = field.split()
    assert suffix == unit
    return float(number)


def _acceptance(row, eligible):
    for pdb in ("1HCK", "1HCL"):
        clear = _value(row[pdb + "_minimum"]) >= 1.2
        assert int(row[pdb + "_clear"]) == clear
        assert int(row[pdb + "_accepted"]) == (eligible and clear)


def test_free_fit_eligibility_uses_one_ring_and_same_position_for_all_tests():
    fits = _rows("fit_constraints")
    rings = _rows("fit_rings")
    assert len(fits) == 224 and len(rings) == 524
    groups = defaultdict(dict)
    for row in rings:
        key = (_key(row), row["fit_index"], row["mapping"])
        assert row["ring"] not in groups[key]
        match = (
            _value(row["center_distance"]) <= 4 and _value(row["angle"], "degree") <= 30
        )
        assert int(row["matches"]) == match
        groups[key][row["ring"]] = match
    minima = defaultdict(list)
    for row in fits:
        key = (_key(row), row["fit_index"], row["mapping"])
        candidates = groups.pop(key)
        assert int(row["disk"]) == any(candidates.values())
        if row["disk"] == "1":
            assert candidates[row["assigned_ring"]]
        else:
            assert row["assigned_ring"] == "-"
        error = _value(row["symmetry_rmsd"])
        assert error <= _value(row["mapped_rmsd"])
        assert int(row["close"]) == (error <= 2)
        _acceptance(row, error <= 2 and row["disk"] == "1")
        minima[_key(row)].append(_value(row["mapped_rmsd"]))
    assert not groups
    assert {k: min(v) for k, v in minima.items()} == {
        _key(r): _value(r["free_rmsd"]) for r in _rows("conformers")
    }
    for field, counts in [
        ("close", (206, 43, 12)),
        ("1HCK_accepted", (107, 30, 10)),
        ("1HCL_accepted", (90, 26, 9)),
    ]:
        keys = [_key(r) for r in fits if r[field] == "1"]
        assert (len(keys), len(set(keys)), len({k[0] for k in keys})) == counts


def test_parallel_bounds_bracket_the_witness_and_cover_every_previous_hit():
    rows = _rows("parallel")
    baseline = {_key(r): r for r in _rows("conformers")}
    assert len(rows) == 96 and len(baseline) == 48
    pairs = defaultdict(dict)
    for row in rows:
        key = _key(row)
        ref = baseline[key]
        limit = _value(row["radius"])
        assert limit not in pairs[key]
        pairs[key][limit] = row
        low, high = _value(row["lower_rmsd"]), _value(row["witness_rmsd"])
        actual = min(
            _value(ref[arm + "_best_rmsd"])
            for arm in ("original", "turn", "shift", "combined")
        )
        assert row["free_rmsd"] == ref["free_rmsd"]
        assert row["observed_hits"] == ref["total_hits"]
        assert low <= _value(row["observed_best"]) == actual
        assert _value(row["free_rmsd"]) <= high
        assert 0 <= high - low < 0.006
        assert 0 <= _value(row["offset"]) <= limit
        assert 0 <= int(row["step"]) < 3600
        assert row["flipped"] in {"0", "1"}
        if high <= 2:
            assert row["status"] == "reachable"
        else:
            assert low > 2 and row["status"] == "excluded"
            assert int(ref["total_hits"]) == 0
        _acceptance(row, high <= 2)
    assert pairs.keys() == baseline.keys()
    for small_and_large in pairs.values():
        first, second = small_and_large[1.5], small_and_large[4.0]
        assert _value(second["witness_rmsd"]) <= _value(first["witness_rmsd"])
        assert first["status"] == second["status"]
    for radius in (1.5, 4.0):
        panel = [pair[radius] for pair in pairs.values()]
        possible = [r for r in panel if r["status"] == "reachable"]
        assert len(possible) == 33
        assert {k[0] for k in baseline} - {r["compound"] for r in possible} == {
            "2A6",
            "N20",
        }
        assert sum(int(r["1HCK_accepted"]) for r in possible) == 28
        assert sum(int(r["1HCL_accepted"]) for r in possible) == 27
