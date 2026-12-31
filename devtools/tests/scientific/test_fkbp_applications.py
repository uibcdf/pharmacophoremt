"""The application fixtures must stay blind, paired and clearly synthetic."""

import json
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import binom, binomtest

from devtools.blind_redocking import (
    _check,
    _choose,
    _evaluate,
    _freeze,
    _point_test,
    _select,
    _sha,
)
from devtools.fkbp_application_controls import _fixture, _power, _precision, _save
from devtools.tests.scientific._cookbook import replay

_DATA = Path(__file__).resolve().parents[3] / "devguide/evidence"
_RESULTS = json.loads((_DATA / "fkbp_applications_20261231.json").read_text())
_SLOTS = [f"mock-search-{i}" for i in range(18)]


def test_whole_alternatives_and_retained_waters():
    hashes = set()
    for name, case in _RESULTS["waters"].items():
        wet = case["wet"]
        dry = case["depleted"]
        choices = {"SER80", "ARG73"} if name == "7APWA" else {"SER80", "ILE122"}
        assert set(wet["local"]) == set(dry["local"]) == choices
        assert [r["choices"] for r in wet["variants"]] == [
            r["choices"] for r in dry["variants"]
        ]
        for row in (wet, dry):
            assert (
                row["local_combinations"]
                == row["retained"]
                == row["without_short_protein_contacts"]
                == 4
            )
            assert max(row["control_distances_A"]) <= 3.5
            assert {tuple(v["choices"].values()) for v in row["variants"]} == {
                ("A", "A"),
                ("A", "B"),
                ("B", "A"),
                ("B", "B"),
            }
            hashes.update(r["sha256"] for r in row["variants"])
        assert (
            wet["short_ligand_water"] == (name == "7APQAB")
            and not dry["short_ligand_water"]
        )
    assert len(hashes) == 24


@pytest.mark.parametrize("unit", ["nm", "angstrom"])
def test_blind_opportunities_reversed_outcomes_and_failures(unit):
    blind, reference = _fixture(_SLOTS, unit)
    choices = _freeze(_SLOTS, blind)
    result = _evaluate(choices, reference)
    saved = _RESULTS["simulated_panel"]
    assert saved["synthetic_only"] and saved["registered"] == 18
    assert result["rules"] == saved["rules"]
    assert result["opportunities"] == saved["opportunities"]
    assert result["rules"]["directional"] == dict(
        retained=2, gain=2, loss=2, abstain_loss=2, unavailable=10
    )
    assert all(sum(r.values()) == 18 for r in result["rules"].values())


@pytest.mark.parametrize(
    "radius,angle,expected",
    [
        (0.25, 30, True),
        (0.35, 30, True),
        (0.249, 20, False),
        (0.30, 31, False),
        (0.351, 20, False),
    ],
)
def test_inclusive_oxygen_and_centroid_control(radius, angle, expected):
    rad = np.radians(angle)
    xyz = np.array([[radius * np.cos(rad), radius * np.sin(rad), 0.0]])
    axes = np.array([[[0, 0, 0], [0.1, 0, 0]]])
    mask = np.array([True])
    assert _point_test(xyz, mask, xyz[0] + [0, 0.4, 0], axes) == (True, expected)
    assert _point_test(xyz, mask, xyz[0] + [0, 0.401, 0], axes) == (False, False)
    assert _point_test(xyz, mask, xyz[0], None) == (True, None)


@pytest.mark.parametrize(
    "bad",
    [
        "label",
        "duplicate",
        "rank",
        "unit",
        "empty",
        "missing",
        "nonnumeric",
        "order",
        "map",
    ],
)
def test_reject_contamination_or_missing_rows(bad):
    blind, _ = _fixture(_SLOTS, "nm")
    rows = blind["slots"]
    p = rows[0]["poses"][0]
    if bad == "label":
        p["rmsd_angstrom"] = 1.0
    elif bad == "duplicate":
        rows[0]["search_id"] = rows[1]["search_id"]
    elif bad == "rank":
        p["rank"] = True
    elif bad == "unit":
        rows[0]["unit"] = "pm"
    elif bad == "empty":
        rows[0]["poses"] = []
    elif bad == "missing":
        rows.pop()
    elif bad == "nonnumeric":
        p["xyz"][0][0] = False
    elif bad == "order":
        rows[0]["poses"].reverse()
    else:
        rows[0]["heavy_ids"][1] = "O1"
    with pytest.raises(ValueError):
        _freeze(_SLOTS, blind)


def test_first_matching_rank_and_unavailable_are_distinct():
    blind, ref = _fixture(_SLOTS, "nm")
    row = blind["slots"][0]
    row["poses"][0]["xyz"] = row["poses"][1]["xyz"]
    assert _choose(row)["choices"]["directional"] == 1
    decisions = _freeze(_SLOTS, blind)
    ref["slots"][-1]["poses"].reverse()
    with pytest.raises(ValueError, match="order"):
        _evaluate(decisions, ref)


def test_verify_before_reading_outcomes(tmp_path, monkeypatch):
    from devtools import blind_redocking as panel

    slots, blind, choices, ref = [
        tmp_path / s for s in ("registration", "blind", "choices", "reference")
    ]
    _save(slots, dict(slots=[dict(search_id=s) for s in _SLOTS]))
    monkeypatch.setattr(panel, "_DIGEST", _sha(slots))
    data, outcomes = _fixture(_SLOTS, "nm")
    _save(blind, data)
    _save(choices, _select(slots, blind))
    digest = _sha(choices)
    with pytest.raises(ValueError, match="Frozen"):
        _check(slots, blind, choices, "x", ref)
    _save(ref, outcomes)
    assert len(_check(slots, blind, choices, digest, ref)["rows"]) == 18
    blind.write_bytes(blind.read_bytes() + b" ")
    with pytest.raises(ValueError, match="Frozen"):
        _check(slots, blind, choices, digest, ref)
    slots.write_bytes(slots.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration"):
        _select(slots, blind)


@pytest.mark.parametrize("discordance", [0.10, 0.20, 0.40, 0.60])
def test_power_matches_enumeration(discordance):
    n = 14
    value = 0.0
    p = (discordance + 0.1) / (2 * discordance)
    for d in range(1, n + 1):
        for wins in range(d + 1):
            if binomtest(wins, d).pvalue <= 0.05:
                value += binom.pmf(d, n, discordance) * binom.pmf(wins, d, p)
    assert _power(n, discordance) == pytest.approx(value, abs=1e-12)
    assert _power(40, discordance, 0.0) <= 0.05
    assert _power(4, discordance) == 0


def test_power_is_planning_only():
    with pytest.raises(ValueError):
        _power(30, 0.01, gain=0.10)
    for d, row in _precision().items():
        assert row == pytest.approx(_RESULTS["power"][d])
    assert _RESULTS["power"]["0.2"]["100"] < 0.8 < _RESULTS["power"]["0.2"]["200"]


def test_application_lesson():
    replay("fkbp_applications.ipynb")
