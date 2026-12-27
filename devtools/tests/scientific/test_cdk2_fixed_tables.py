"""Check fixed-pose denominators and choices from versioned CDK2 tables."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "devguide/evidence"
METHODS = ("contacts", "file", "disk", "geometry", "position", "directed")


def _load(suffix, keys):
    date = "20261226" if suffix == "transfer" else "20261227"
    with (ROOT / f"cdk2_{suffix}_{date}.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    unique = {tuple(row[k] for k in keys): row for row in rows}
    assert len(rows) == len(unique)
    return unique


def _indices(text):
    return [] if text == "-" else list(map(int, text.split()))


def test_fixed_choices_recover_the_declared_indices_without_changing_inputs():
    fields = ("placement", "compound")
    old = _load("transfer", fields)
    choices = _load("fixed_choices", fields)
    measured = _load("fixed_sites", (*fields, "method"))
    assert choices.keys() == old.keys() and len(choices) == 48
    assert measured.keys() == {(*key, m) for key in old for m in METHODS}
    assert sum(int(r["eligible"]) for r in choices.values()) == 1372
    for key, row in choices.items():
        result = old[key]
        assert row["contacts"] == result["contact_first_indices"]
        assert row["disk"] == row["file"]
        assert row["eligible"] == result["eligible"]
        hits = _indices(result["eligible_recovered"])
        for m in METHODS:
            indices = _indices(row[m])
            assert len(set(indices)) == len(indices) == 5
            assert all(0 <= i < 96 for i in indices)
            rec = measured[*key, m]
            assert rec["eligible"] == result["eligible"]
            assert rec["generated_close"] == result["generated_hits"]
            assert len(hits) == int(rec["eligible_close"])
            close = [i for i in indices if i in hits]
            assert _indices(rec["close_indices"]) == close
            assert int(rec["selected_close"]) == len(close)
            rank = rec["first_close_rank"]
            if close:
                assert int(rank) == 1 + indices.index(close[0])
            elif hits:
                assert 5 < int(rank) <= int(row["eligible"])
            else:
                assert rank == "-"
            assert (
                int(rec["min_recovered"])
                <= int(bool(close))
                <= int(rec["max_recovered"])
            )
        if key[1] == "LZM":
            assert row["geometry"] == row["position"] == row["directed"]


def test_recovery_and_donor_support_count_different_events():
    choices = _load("fixed_choices", ("placement", "compound"))
    measured = _load("fixed_sites", ("placement", "compound", "method"))
    summary = _load("fixed_summary", ("scope", "member", "method"))
    assert len(summary) == 174
    for (scope, member, m), row in summary.items():
        group = [
            r
            for (a, c, method), r in measured.items()
            if method == m
            and {
                "all": member == "all",
                "placement": member == a,
                "compound": member == c,
                "omit": member != c,
            }[scope]
        ]
        assert len(group) == int(row["files"]) > 0
        for field in ("selected_close", "min_recovered", "max_recovered"):
            assert int(row[field]) == sum(int(r[field]) for r in group)
        for field, hits in [
            ("recoverable", "eligible_close"),
            ("recovered", "selected_close"),
        ]:
            assert int(row[field]) == sum(int(r[hits]) > 0 for r in group)
    recovered = {
        m: {
            (a, c)
            for (a, c, method), r in measured.items()
            if method == m and int(r["selected_close"])
        }
        for m in METHODS
    }
    assert [len(recovered[m]) for m in METHODS] == [10, 8, 8, 5, 5, 4]
    assert recovered["directed"] - recovered["contacts"] == {
        ("turn", "N5B"),
        ("combined", "N5B"),
    }
    assert len(recovered["contacts"] - recovered["directed"]) == 8
    for m, total, close in [("position", 67, 3), ("directed", 18, 0)]:
        count = hits = 0
        for key, row in choices.items():
            r = measured[*key, m]
            n = int(r["donor_supported"])
            # All supported structures precede the fallback and fit within five.
            assert 0 <= n <= 5
            count += n
            hits += len(
                set(_indices(row[m])[:n]).intersection(_indices(r["close_indices"]))
            )
        assert (count, hits) == (total, close)


def test_sensitivity_keeps_raw_order_disagreements_and_all_coverage():
    fields = ("placement", "compound", "method")
    measured = _load("fixed_sites", fields)
    choices = _load("fixed_choices", fields[:2])
    rows = _load("fixed_sensitivity", (*fields, "calculation"))
    assert rows.keys() == {
        (*key, k) for key in measured for k in ("independent", "zero")
    }
    changed = set()
    substitutions = set()
    for (a, c, m, kind), row in rows.items():
        ref = measured[a, c, m]
        original = _indices(choices[a, c][m])
        trial = _indices(row["indices"])
        assert int(row["prefix_changed"]) == (trial != original)
        assert int(row["membership_changed"]) == (set(trial) != set(original))
        if set(trial) != set(original):
            substitutions.add((kind, a, c, m))
        if kind == "independent" and (
            int(row["order_changed"]) or int(row["ties_changed"])
        ):
            changed.add((a, c))
        for field in ("min_recovered", "max_recovered", "selected_close"):
            assert row[field] == ref[field]
    assert len(changed) == 13
    assert substitutions == {
        ("zero", a, "N20", "position") for a in ("turn", "combined")
    }
