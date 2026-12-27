"""Check published CDK2 counts and choices without the shared molecular files."""

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "devguide/evidence"


def _table(name):
    with (EVIDENCE / f"cdk2_transfer{name}_20261226.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    table = {(r["compound"], r["placement"]): r for r in rows}
    assert len(table) == len(rows) == 48
    return table


def _indices(value):
    indices = [] if value == "-" else list(map(int, value.split()))
    assert len(set(indices)) == len(indices)
    assert all(0 <= i < 96 for i in indices)
    return indices


def test_every_frozen_pair_has_one_readback_with_the_same_choices():
    with (ROOT / "tests/data/cdk2_transfer/intake.tsv").open() as stream:
        panel = {
            r["component"]: r["pdb"]
            for r in csv.DictReader(stream, delimiter="\t")
            if r["decision"] == "include"
        }
    frozen = _table("_choices")
    results = _table("")
    assert (
        frozen.keys()
        == results.keys()
        == {
            (code, arm)
            for code in panel
            for arm in ("original", "turn", "shift", "combined")
        }
    )
    for key, row in results.items():
        assert row["reference"] == panel[key[0]]
        for field, value in frozen[key].items():
            if field in ("contact_first", "reserved"):
                field += "_indices"
            assert row[field] == value
        first = _indices(row["contact_first_indices"])
        reserved = _indices(row["reserved_indices"])
        assert len(first) == len(reserved) == 5
        assert first[:4] == reserved[:4]
        changed = 5 <= int(row["contacts"]) < int(row["eligible"])
        assert (first != reserved) == changed
        assert _indices(row["outgoing"]) == (first[4:] if changed else [])
        assert _indices(row["incoming"]) == (reserved[4:] if changed else [])


def test_published_recoveries_follow_eligible_and_inspected_indices():
    stages = Counter()
    for row in _table("").values():
        generated = set(_indices(row["generated_recovered"]))
        eligible = set(_indices(row["eligible_recovered"]))
        assert len(generated) == int(row["generated_hits"])
        assert len(eligible) == int(row["eligible_hits"])
        assert eligible <= generated
        for rule in ("contact_first", "reserved"):
            choices = _indices(row[rule + "_indices"])
            hits = _indices(row[rule + "_recovered"])
            assert hits == [i for i in choices if i in eligible]
            assert len(hits) == int(row[rule + "_hits"])
        assert row["contact_first_recovered"] == row["reserved_recovered"]
        assert row["gained"] == row["lost"] == "-"
        assert row["coverage_delta"] == "0"
        covered = int(row["reserved_hits"]) > 0
        stages[bool(generated), bool(eligible), covered] += 1
    assert stages == {
        (False, False, False): 28,
        (True, False, False): 3,
        (True, True, False): 7,
        (True, True, True): 10,
    }
