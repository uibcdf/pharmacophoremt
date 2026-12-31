"""Independent comparisons across the deposited crystal and MD controls."""

import json
from collections import Counter
from pathlib import Path

from devtools.hydration_comparison import _FILES, _compare, _crystals
from devtools.tests.scientific._cookbook import replay

_EVIDENCE = Path(__file__).resolve().parents[3] / "devguide/evidence"


def test_retention_and_role_are_distinct():
    summary = _compare()
    assert summary == json.loads(
        (_EVIDENCE / "hydration_comparison_20261231.json").read_text()
    )
    table = summary["comparisons"]
    for cutoff in ("3.2", "3.5", "3.8"):
        for fit, expected in (("local", [4, 16, 16]), ("all", [3, 8, 16])):
            for radius, n in zip((0.8, 1.2, 1.6), expected, strict=True):
                row = table[f"ConA {fit} {radius} {cutoff}"]
                assert row["inside_path"] == n
                assert row.get("outside_path", 0) == 16 - n
    for fit, n in (("local", 4), ("all", 8)):
        assert table[f"Hsp90/target {fit} 1.2 3.5"] == {"outside_broken": n}
        assert table[f"Hsp90/control {fit} 1.2 3.5"] == {"inside_path": n}
        assert table[f"FKBP51/7APQAA {fit} 1.2 3.5"] == {"outside_broken": n // 2}
        assert table[f"FKBP51/7APQAA {fit} 1.6 3.5"] == {"inside_broken": n // 2}
        assert table[f"FKBP51/7APTA {fit} 1.2 3.5"] == {"unassessed": n}
    inputs = [json.loads((_EVIDENCE / f).read_text()) for f in _FILES[:3]]
    rows = [r for r in _crystals(*inputs) if r["radius"] == 1.2 and r["cutoff"] == 3.5]
    assert len(rows) == 80
    for row in rows:
        tip = row["tip"]
        match row["case"]:
            case "Hsp90/target":
                assert (
                    tip["offset"] < 0.5
                    and tip["nd2"] < 3.5
                    and tip["angle"] < 120
                    and not tip["passes"]
                )
            case "ConA":
                assert tip["direct"]["14.ND2"] > 5
            case "FKBP51/7APQAA":
                assert row["water"] == "A541" and min(row["second_leg"].values()) > 3.95
                assert (
                    tip["checks"]["3.0"] == "short_methyl" and not tip["extra_changes"]
                )
            case "FKBP51/7APQAB":
                assert tip["checks"]["3.0"] == "parent_conflict"
            case "FKBP51/7APTA":
                assert tip["extra_changes"] and row["path"] is None


def test_timed_denominators():
    book = replay("hydration_comparison.ipynb")
    series = book["comparison"]["reserved"]
    assert Counter(row["fit"] for row in series) == {"local": 20, "all": 20}
    for fit in ("local", "all"):
        rows = [r for r in series if r["fit"] == fit]
        assert [r["time_ps"] for r in rows if not r["both"]] == [2.50, 2.55]
        assert all(r["inside"] for r in rows)
        assert rows[8]["map_status"] == {"unassigned": 12} and rows[8]["both"]
        assert all(r["donors"] == [] and r["displacement_A"] < 0.45 for r in rows[9:11])
