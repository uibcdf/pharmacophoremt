"""Check the published CDK2 tilt comparison offline, including zero recoveries."""

import csv
from itertools import product
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3] / "devguide/evidence"
_SEARCHES = ("original", "tilt", "wide", "wide_tilt")
_COMPARISONS = (
    ("original", "tilt"),
    ("wide", "wide_tilt"),
    ("original", "wide"),
    ("tilt", "wide_tilt"),
)
_STAGES = ("generated", "eligible", "contact_first")


def _rows(name):
    with (_ROOT / f"cdk2_{name}_20261226.csv").open() as stream:
        return list(csv.DictReader(stream))


def _files(name):
    rows = _rows(name)
    files = {(r["compound"], r["placement"]): r for r in rows}
    assert len(files) == len(rows) == 48
    return files


def _indices(s):
    ids = [] if s == "-" else [int(x) for x in s.split()]
    assert len(set(ids)) == len(ids)
    assert all(0 <= i < 96 for i in ids)
    return ids


def test_unchanged_arm_and_frozen_choices_cover_the_same_compounds():
    previous = _files("transfer")
    baseline = {c: r for (c, arm), r in previous.items() if arm == "original"}
    choices = _files("tilt_choices")
    results = _files("tilt")
    assert len(baseline) == 12
    assert choices.keys() == results.keys() == set(product(baseline, _SEARCHES))
    for (code, arm), row in results.items():
        initial = baseline[code]
        frozen = choices[code, arm]
        assert row["reference"] == frozen["reference"] == initial["reference"]
        assert int(frozen["disk"]) == int(row["generated"]) == 96
        assert len(bytes.fromhex(frozen["exact_sha256"])) == 32
        assert int(row["common"]) <= int(row["contacts"]) <= int(row["eligible"]) <= 96
        for key in ("eligible", "contacts", "common", "shortfall"):
            assert row[key] == frozen[key]
        top = _indices(frozen["contact_first"])
        assert top == _indices(row["contact_first_indices"])
        assert len(top) == min(5, int(row["eligible"])) == 5 - int(row["shortfall"])
        if arm == "original":
            assert all(row[k] == initial[k] for k in row.keys() & initial.keys())


def test_recovery_stages_and_ranks_include_every_short_list():
    for row in _rows("tilt"):
        top = _indices(row["contact_first_indices"])
        generated, eligible, inspected = [
            _indices(row[k + "_recovered"]) for k in _STAGES
        ]
        assert set(eligible) <= set(generated)
        assert inspected == [i for i in top if i in eligible]
        for key, values in zip(_STAGES, (generated, eligible, inspected), strict=True):
            assert len(values) == int(row[key + "_hits"])
            size = len(top) if key == "contact_first" else int(row[key])
            assert len(values) <= size
            best = row[key + "_best_index"]
            error = row[key + "_best_rmsd"]
            if not size:
                assert (best, error) == ("none", "unavailable")
                continue
            value, unit = error.split()
            assert unit == "angstrom" and 0 <= int(best) < 96
            assert (float(value) <= 2) == bool(values) == (int(best) in values)
            if key == "contact_first":
                assert int(best) in top
        rank = row["first_eligible_rank"]
        if not eligible:
            assert rank == "-"
        elif inspected:
            assert int(rank) == top.index(inspected[0]) + 1
        else:
            assert len(top) < int(rank) <= int(row["eligible"])


def test_every_gain_and_loss_compares_one_factor_at_a_time():
    results = _files("tilt")
    compounds = {c for c, _ in results}
    rows = _rows("tilt_changes")
    expected = set(product(compounds, _COMPARISONS, _STAGES))
    for row in rows:
        code, before, after, stage = (
            row[k] for k in ("compound", "before", "after", "stage")
        )
        expected.remove((code, (before, after), stage))
        a, b = (results[code, arm] for arm in (before, after))
        assert a["reference"] == b["reference"] == row["reference"]
        past, current = (set(_indices(r[stage + "_recovered"])) for r in (a, b))
        assert int(row["coverage_delta"]) == int(bool(current)) - int(bool(past))
        assert _indices(row["gained"]) == sorted(current - past)
        assert _indices(row["lost"]) == sorted(past - current)
        assert _indices(row["retained"]) == sorted(current & past)
    assert not expected


def test_translation_bounds_retain_generated_hits_at_the_same_indices():
    actual = _files("tilt")
    bounds = _files("tilt_centers")
    assert actual.keys() == bounds.keys()
    for key, row in bounds.items():
        before = actual[key]
        assert row["reference"] == before["reference"]
        assert row["generated_hits"] == before["generated_hits"]
        indices = set(_indices(row["possible_indices"]))
        assert len(indices) == int(row["possible_hits"])
        assert indices.issuperset(_indices(before["generated_recovered"]))
        best = int(row["best_index"])
        assert 0 <= best < 96
        value, unit = row["minimum_rmsd"].split()
        assert unit == "angstrom" and float(value) <= float(
            before["generated_best_rmsd"].split()[0]
        )
        assert bool(indices) == (best in indices) == (float(value) <= 2)
    for code in {c for c, _ in bounds}:
        for a, b in _COMPARISONS[2:]:
            original, wide = (bounds[code, arm] for arm in (a, b))
            assert set(_indices(original["possible_indices"])) <= set(
                _indices(wide["possible_indices"])
            )
            assert float(original["minimum_rmsd"].split()[0]) >= float(
                wide["minimum_rmsd"].split()[0]
            )


def test_tilt_recovery_counts_match_the_published_panel():
    results = _files("tilt")
    for arm, expected in {
        "original": ((5, 14), (4, 11), (3, 3)),
        "tilt": ((4, 9), (2, 7), (0, 0)),
        "wide": ((3, 3), (3, 3), (2, 2)),
        "wide_tilt": ((3, 3), (3, 3), (2, 2)),
    }.items():
        panel = [r for (code, a), r in results.items() if a == arm]
        for stage, pair in zip(_STAGES, expected, strict=True):
            counts = [int(r[stage + "_hits"]) for r in panel]
            assert (sum(n > 0 for n in counts), sum(counts)) == pair
    bounds = _files("tilt_centers")
    for code in ("2A6", "N20", "292", "LZ9"):
        for arm in _SEARCHES:
            assert int(results[code, arm]["generated_hits"]) == 0
            ids = _indices(bounds[code, arm]["possible_indices"])
            assert ids == ([7] if code == "LZ9" and arm in ("original", "wide") else [])
