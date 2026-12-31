"""Cross-check archived #217 and #214 summaries and reproduce offline lessons."""

import json
from pathlib import Path

import pytest

from devtools.blind_admission import _account, _admission
from devtools.tests.scientific._cookbook import replay

_DATA = Path(__file__).resolve().parents[3] / "devguide/evidence"
_CORE = json.loads((_DATA / "fkbp_cores_20261231.json").read_text())
_BLIND = json.loads((_DATA / "blind_admission_20261231.json").read_text())


def test_probes_and_calibration_cover_both_unit_policies():
    checks = _CORE["checks"]
    assert checks["unit_difference"] < 1e-9
    assert (checks["matrices"], checks["forecasts"], checks["arrays"]) == (96, 72, 104)
    for case in _CORE["controls"]:
        assert abs(case["error_stay"]) < 0.01
        assert abs(case["error_return"]) < 0.01
        assert case["sparse"]["double"]["exit_rate"] < 0.02


@pytest.mark.parametrize(
    "key,one,deep,unseen",
    [
        ("2ppp_A", 1581, 464, [629, 2493, 4241]),
        ("3kz7_A", 1129, 349, [932, 2373, 3622]),
    ],
)
def test_molecular_boundaries_and_temporal_aliasing(key, one, deep, unseen):
    report = _CORE[key]
    assert len(report["observed"]) == 3
    for row in report["observed"]:
        assert len(row["boundaries"]) == 4
        for cell in row["boundaries"]:
            a, b = cell["near"]
            c, d = cell["far"]
            assert b > 0 and d > 0 and a * d > c * b
        assert (
            sum(sum(cell[q][0] for q in ("near", "far")) for cell in row["boundaries"])
            == row["runs"]["total"] - 1
        )
        assert row["sampled"]["10"]["hidden"] == row["raw"]["returned"]
        assert row["runs"]["returns"] == sum(
            row["runs"][k]["total"] for k in ("one", "two", "longer")
        )
    assert row["runs"]["one"] == dict(total=one, reached_core=deep)
    assert [row["sampled"][k]["hidden"] for k in ("2", "5", "10")] == unseen


@pytest.mark.parametrize(
    "key,delta,total,deeper",
    [
        ("2ppp_A", 0.00165666515942, 27, 13),
        ("3kz7_A", 0.00057446976840, 23, 11),
    ],
)
def test_negative_kinetic_and_forecast_decisions(key, delta, total, deeper):
    report = _CORE[key]
    primary = report["forecast"]["10"]
    assert primary["paired"]["double"]["delta"] == pytest.approx(delta)
    assert primary["paired"]["double"]["n"] >= 0.95 * primary["requested"]
    assert len(primary["blocks"]) == 10 and not primary["passes"]
    r3 = report["observed"][2]
    assert r3["shuffle"]["double"]["stayed"] > r3["labels"]["double"]["stayed"]
    assert not any(m["gates"]["slow_and_repeated"] for m in report["kinetics"].values())
    assert max(report["kinetics"]["double"]["cross"]["10"]) > 0.1
    assert report["native"]["count"] == 4 and report["native"]["max_error_nm"] < 1e-8
    for r in report["representatives"]:
        assert r["test_mean_nm"] >= r["original_mean_nm"]
        assert r["time_ps"] == r["structure_index"] * 10 and r["core_visits"] > 0
    elastic = report["elastic"].values()
    assert sum(r["accepted"] for r in elastic) == total
    assert sum(r["deeper"] for r in elastic) == deeper
    assert sum(r["other_core"] for r in elastic) == 0
    assert sum(r["in_core"] for r in elastic) == (27 if key == "2ppp_A" else 0)


def test_registration_and_synthetic_controls_are_separate():
    inventory = _BLIND["registration"]
    assert inventory["preparation"] == {"not_admitted": 18}
    rows = inventory["by_target"]
    assert len(rows) == 6 and not any(r["seen_pdb"] for r in rows.values())
    assert len({s for r in rows.values() for s in r["searches"]}) == 18
    for name, m, ex in (("producer", 9, 10), ("consumer", 10, 12)):
        sample = _BLIND["synthetic"][name]
        assert sample["measured"] == m and sample["with_executed_empty"] == ex
        assert all(sum(r.values()) == 3 for r in sample["per_target"].values())
        assert sample["counts"]["missing_measurement"] == ex - m


@pytest.mark.parametrize("bad", ["seed", "key", "admitted"])
def test_admission_refuses_unreviewed_changes(bad):
    slots = [dict(key="a", seed=s, search_id=str(s)) for s in range(123, 126)]
    entries = {"a": {"admitted": False}}
    if bad == "admitted":
        entries["a"]["admitted"] = 1
    else:
        slots[0][bad] = slots[1]["seed"] if bad == "seed" else "x"
    with pytest.raises(ValueError):
        _admission(slots, entries, set())


def test_admission_flags_a_repeat_without_losing_a_seed():
    slots = [dict(key="1HSG/A/L", seed=s, search_id=str(s)) for s in range(123, 126)]
    entries = {
        "1HSG/A/L": dict(
            admitted=True,
            ligand_source="test",
            protein_hydrogens=2,
            all_water_hydrogens=0,
        )
    }
    record = _admission(slots, entries, {"1HSG"})
    assert record["by_target"]["1HSG/A/L"]["seen_pdb"]
    assert record["preparation"] == {"admitted": 3}


def test_missing_measurement_and_no_pose_have_distinct_denominators():
    slots = [dict(key="entry", search_id=s) for s in ("a", "b", "c")]
    decisions = dict(
        slots=[
            dict(search_id=s, status=status)
            for s, status in (("a", "empty"), ("b", "returned"), ("c", "returned"))
        ]
    )
    rows = [
        dict(search_id=s, opportunity=kind)
        for s, kind in (("c", "none"), ("a", "unavailable"), ("b", "unavailable"))
    ]
    result = _account(
        slots, decisions, dict(rows=rows, opportunities={"unavailable": 2})
    )
    assert result["counts"] == dict(missing_measurement=1, empty=1, measured=1)
    with pytest.raises(ValueError):
        _account(slots, decisions, dict(rows=rows, opportunities={"unavailable": 1}))


@pytest.mark.parametrize(
    "lesson", ["fkbp_cores", "fkbp_core_models", "blind_admission"]
)
def test_lessons(lesson):
    replay(lesson + ".ipynb")


def test_published_forecasts_are_paired_on_the_same_origins():
    page = (_DATA.parents[1] / "docs/content/validation/fkbp_cores.md").read_text()
    reports = [_CORE[key]["forecast"] for key in ("2ppp_A", "3kz7_A")]
    for label, name in (
        ("R2 frequency", "frequency"),
        ("Current event held fixed", "persistence"),
        ("Raw direct", "raw"),
        ("Confirmed direct", "double"),
        ("Confirmed propagated", "double_propagated"),
    ):
        cells = [f"{report['10']['shared'][name]:.6f}" for report in reports]
        assert f"| {label} | {cells[0]} | {cells[1]} |" in page
    for lag in (1, 5, 10, 50):
        vals = []
        for report in reports:
            result = report[str(lag)]
            s = result["shared"]
            assert result["common"] == result["paired"]["double"]["n"]
            delta = s["double"] - s["raw"]
            assert delta > 0
            assert delta == pytest.approx(result["paired"]["double"]["delta"])
            vals.append(f"{delta:+.6f}")
        if lag != 10:
            assert f"| {lag * 10} ps | {vals[0]} | {vals[1]} |" in page
