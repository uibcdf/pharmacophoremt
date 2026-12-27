"""Reconcile the CDK2 angular diagnostics with the frozen comparison offline."""

import csv
import math
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3] / "devguide/evidence"
_ARMS = ("original", "tilt", "wide", "wide_tilt")


def _table(name, *, old=False, indexed=False):
    key = ("compound", "placement") + (("structure_index",) if indexed else ())
    date = "20261226" if old else "20261227"
    with (_ROOT / f"cdk2_{name}_{date}.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    records = {tuple(r[k] for k in key): r for r in rows}
    assert len(records) == len(rows)
    return records


def _ids(s):
    ids = [] if s == "-" else list(map(int, s.split()))
    assert ids == sorted(set(ids)) and all(0 <= i < 96 for i in ids)
    return set(ids)


def _quantity(s, unit="angstrom"):
    x, u = s.split()
    value = float(x)
    assert unit == u and math.isfinite(value)
    if unit == "radian":
        assert abs(value) <= math.pi + 1e-12
    else:
        assert value >= 0
    return value


def test_each_index_belongs_to_one_group_and_zero_turn_retains_every_hit():
    original = _table("tilt", old=True)
    centers = _table("tilt_centers", old=True)
    files = _table("turns")
    assert files.keys() == original.keys() == centers.keys()
    assert len(files) == 48
    for key, row in files.items():
        assert (
            row["reference"] == original[key]["reference"] == centers[key]["reference"]
        )
        actual = _ids(original[key]["generated_recovered"])
        turns = _ids(row["turn_indices"])
        shifts = _ids(centers[key]["possible_indices"])
        assert actual <= turns & shifts
        for name, ids in {
            "initial_hits": actual,
            "turn_hits": turns,
            "translation_hits": shifts,
            "turn_only": turns - shifts,
            "translation_only": shifts - turns,
            "both": turns & shifts,
            "neither": set(range(96)) - (turns | shifts),
        }.items():
            assert int(row[name]) == len(ids)
        assert 0 <= int(row["best_index"]) < 96
        assert (int(row["best_index"]) in turns) == bool(turns)
        assert (_quantity(row["minimum_rmsd"]) <= 2) == bool(turns)


def test_minimum_rows_match_the_two_protein_checks_including_alternate_rings():
    minima = _table("turn_minima", indexed=True)
    assert len(minima) == 273
    centers = _table("tilt_centers", old=True)
    original = _table("tilt", old=True)
    other = 0
    for key, row in _table("turns").items():
        turns = _ids(row["turn_indices"])
        disk = _ids(row["disk_indices"])
        primary = _ids(row["primary_indices"])
        secondary = _ids(row["secondary_indices"])
        assert primary | secondary <= disk <= turns
        assert _ids(row["joint_indices"]) == primary & secondary
        values = {}
        for i in turns:
            item = minima.pop((*key, str(i)))
            assert item["reference"] == row["reference"]
            assert int(item["conformer_index"]) == i % 4
            assert int(item["mapping_index"]) >= 0 and int(item["ring_index"]) >= 0
            _quantity(item["turn"], "radian")
            values[i] = _quantity(item["minimum_rmsd"])
            start = _quantity(item["original_rmsd"])
            assert values[i] <= min(2, start)
            assert (start <= 2) == (i in _ids(original[key]["generated_recovered"]))
            assert (_quantity(item["translation_rmsd"]) <= 2) == (
                i in _ids(centers[key]["possible_indices"])
            )
            assert (item["matched_ring"] != "-") == (i in disk)
            other += item["matched_ring"] not in ("-", item["ring_index"])
            for name, accepted in (("1HCK", primary), ("1HCL", secondary)):
                clear = _quantity(item[name + "_minimum"]) >= 1.2
                assert int(item[name + "_clear"]) == int(clear)
                assert (i in accepted) == (i in disk and clear)
        if turns:
            assert (
                min(values.values())
                == values[int(row["best_index"])]
                == _quantity(row["minimum_rmsd"])
            )
    assert not minima and other == 90


def test_only_failed_minima_are_revisited_and_a_witness_must_clear_both():
    alt = _table("turn_clearance", indexed=True)
    minima = _table("turn_minima", indexed=True)
    failed = {
        key for key, r in minima.items() if "0" in (r["1HCK_clear"], r["1HCL_clear"])
    }
    assert alt.keys() == failed and len(failed) == 65
    assert sum(int(r["tested"]) for r in alt.values()) == 2354
    for key, row in alt.items():
        assert row["reference"] == minima[key]["reference"]
        assert 16 <= int(row["tested"]) <= 17 * 128
        if row["status"] == "witness":
            _quantity(row["turn"], "radian")
            assert (
                _quantity(minima[key]["minimum_rmsd"]) <= _quantity(row["rmsd"]) <= 2.0
            )
            assert min(_quantity(row[k + "_minimum"]) for k in ("1HCK", "1HCL")) >= 1.2
        else:
            assert row["status"] == "excluded"
            assert all(
                row[k] == "-" for k in ("turn", "rmsd", "1HCK_minimum", "1HCL_minimum")
            )


def test_published_counts_distinguish_placements_and_compounds():
    alt = _table("turn_clearance", indexed=True)
    files = _table("turns")
    counts = ("turn_only", "translation_only", "both", "neither")
    for arm, expected in {
        "original": (96, 22, 29, 1005, 125, 105, 98, 97, 19, 9),
        "tilt": (76, 18, 24, 1034, 100, 83, 78, 77, 11, 8),
        "wide": (22, 63, 4, 1063, 26, 20, 21, 19, 4, 6),
        "wide_tilt": (18, 52, 4, 1078, 22, 18, 16, 15, 2, 5),
    }.items():
        panel = {c: r for (c, a), r in files.items() if a == arm}
        assert len(panel) == 12
        groups = [sum(int(r[k]) for r in panel.values()) for k in counts]
        screens = [
            sum(len(_ids(r[k + "_indices"])) for r in panel.values())
            for k in ("disk", "primary", "secondary", "joint")
        ]
        added = [
            c for (c, a, i), r in alt.items() if a == arm and r["status"] == "witness"
        ]
        joint = {c for c, r in panel.items() if _ids(r["joint_indices"])}
        assert (*groups, *screens, len(added), len(joint.union(added))) == expected
        assert set(added) - joint == ({"LZ8"} if arm == "wide" else set())


def test_only_292_has_a_close_turn_among_the_four_earlier_misses():
    files = _table("turns")
    for arm in _ARMS:
        for code in ("292", "2A6", "N20", "LZ9"):
            record = files[code, arm]
            expected = {86} if code == "292" and arm in ("original", "tilt") else set()
            assert (
                _ids(record["turn_indices"])
                == _ids(record["joint_indices"])
                == expected
            )
            assert int(record["initial_hits"]) == 0
