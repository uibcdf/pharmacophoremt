"""Offline checks for the continuous galectin interval and the worked example."""

import hashlib
from pathlib import Path

import pytest

from devtools.galectin_contact_series import _changes, _patterns
from devtools.tests.scientific._cookbook import replay


def _blank():
    return [
        {
            "structure_index": i,
            "step": 1000 + 50 * i,
            "time_ps": (1000 + 50 * i) / 1000,
            "paths": [],
        }
        for i in range(41)
    ]


def test_reserve_excludes_crossing_and_rejects_gaps():
    rows = _blank()
    rows[20]["paths"] = [[[2248, 2274, 10951], [10951, 10952, 841]]]
    assert _changes(rows) == []
    for field in ("step", "time_ps", "structure_index"):
        bad = _blank()
        bad[29][field] = bad[28][field]
        with pytest.raises(ValueError, match="Incomplete series"):
            _changes(bad)
    with pytest.raises(ValueError, match="Incomplete series"):
        _changes(rows[:25] + rows[26:])


def test_water_identity_and_hydrogen_identity_are_distinct():
    rows = _blank()
    one = [[2248, 2274, 10951], [10951, 10952, 841]]
    other = [[2248, 2274, 2275], [2275, 2276, 841]]
    rows[21]["paths"] = [one]
    rows[22]["paths"] = [[one[0], [10951, 10953, 841]]]
    rows[23]["paths"] = [one, other]
    rows[24]["paths"] = [other]
    rows[25]["paths"] = [one]
    rows[26]["paths"] = [[[10951, 10952, 2248], [10951, 10953, 841]]]
    rows[27]["paths"] = [[[2248, 2274, 10951], [10951, 10952, 2275], [2275, 2276, 841]]]
    assert _patterns(rows[23]) == {(2248, 841, False, True): {10951, 2275}}
    assert _patterns(rows[27]) == {}
    events = _changes(rows)
    assert [(e["index"], e["kind"]) for e in events] == [
        (24, "replacement"),
        (25, "loss"),
        (26, "loss"),
    ]
    assert events[0]["old"] == [2275] and events[0]["new"] == [10951]


def test_loss_ties_use_directed_endpoints_before_water_index():
    rows = _blank()
    rows[39]["paths"] = [
        [[2248, 2274, 2275], [2275, 2276, 842]],
        [[10951, 10952, 2248], [10951, 10953, 841]],
        [[2248, 2274, 10951], [10951, 10952, 841]],
        [[2248, 2274, 2278], [2278, 2280, 841]],
    ]
    first, second, third = _changes(rows)
    assert first["path"] == rows[39]["paths"][3]
    assert first["old"] == [2278, 10951]
    assert second["path"] == rows[39]["paths"][1]
    assert third["path"] == rows[39]["paths"][0]


@pytest.fixture(scope="module")
def example(tmp_path_factory):
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(Path(__file__).resolve().parents[3] / "docs/content/cookbook")
        patch.setenv("MPLBACKEND", "Agg")
        patch.setenv("MPLCONFIGDIR", str(tmp_path_factory.mktemp("galectin-series")))
        yield replay("galectin_contact_series.ipynb")


def test_interval_projection_and_assessed_domain(example):
    for file, digest in [
        (
            "galectin_contact_series_20261228.json",
            "0b23dfa619394a465c7acba8f98b2a365870e30504e93f5c67824b4fcb8874cb",
        ),
        (
            "galectin_contact_geometry_20261228.csv",
            "ce53ed0ccf2c7d5d66738f5438b5f94401a9ce6afb63a22b23856bdcd295051d",
        ),
    ]:
        assert (
            hashlib.sha256((example["folder"] / file).read_bytes()).hexdigest()
            == digest
        )
    series = example["series"]
    rows = series["frames"]
    assert series["replica"] == "galectin-203-a"
    assert series["first_reserved"] == 21
    assert series["translated_oxygen"] == 19261
    assert _changes(rows) == series["changes"]
    assert all(not r["failed_endpoint_check"] for r in rows)
    assert all(max(r["rmsd_nm"][1::2]) <= 0.30 for r in rows)
    assert sum(bool(r["paths"]) for r in rows) == 31
    assert sum(len(r["ligand_only"]) for r in rows) == 34
    for length, total, coverage in [(2, 38, 19), (3, 77, 30)]:
        counts = [sum(len(p) == length for p in r["paths"]) for r in rows]
        assert (sum(counts), sum(map(bool, counts))) == (total, coverage)


def test_ligand_roles_can_hide_a_lost_partner(example):
    rows = example["rows"]
    first = example["series"]["first"]
    assert first == dict(
        index=29,
        kind="loss",
        path=[[19261, 19262, 2249], [496, 507, 19261]],
        old=[19261],
        new=[],
    )
    assert example["i"] == 29
    assert example["key"] == (2249, 496, True, False)
    assert example["groups"] == [_patterns(r) for r in rows]
    assert example["groups"][29] == {
        (2249, i, True, False): {19261} for i in (496, 497)
    }
    assert example["groups"][30] == example["groups"][31] == {}
    assert example["groups"][32] == example["groups"][29]
    assert rows[29]["features"] == rows[30]["features"]
    assert example["alternative"] == [
        [[8926, 8927, 2249], [8929, 8930, 8926], [1104, 1115, 8929]]
    ]
    assert not any(
        protein in (841, 842, 1191)
        for group in example["groups"]
        for _, protein, _, _ in group
    )
    assert example["groups"][38][2248, 1158, False, True] == {7516}


def test_independent_donor_geometry_and_distance_only_counterexample(example):
    assert example["passed"][:, 29:33].tolist() == [
        [True, False, False, True],
        [True] * 4,
    ]
    assert example["ha"][0, 30] == pytest.approx(2.57717, abs=0.00001)
    assert example["angles"][0, 30] == pytest.approx(118.0574, abs=0.0001)
    assert example["ha"][0, 31] > 2.5 and example["angles"][0, 31] > 120
    assert [float(r["both"]) for r in example["table"]] == example["exact"].tolist()
    assert example["false_positives"].tolist() == [2.50, 2.55]
    assert int(example["feature"].sum()) == 39
    assert int(example["exact"].sum()) == 18
