"""Checks for the secondary-acceptance comparison on the saved panels."""

from itertools import permutations

import numpy as np
import pytest

from devtools import compare_secondary_acceptance as study
from pharmacophoremt import pyunitwizard as puw


def test_secondary_acceptance_and_donor_identity_are_distinct():
    # Seven cases from the inspection plan. Index 5 has different donors.
    primary = [[], None, [], [4], [4], [4], [6]]
    secondary = [[], [4], [4], [4], None, [6], [6]]
    tiers = {
        "either": [1, None, 0, 0, 0, 0, 0],
        "both": [2, None, 0, 0, 1, 0, 0],
        "shared": [2, None, 1, 0, 1, 1, 0],
    }
    for order in permutations(range(7)):
        row = study._rank([primary[i] for i in order], [secondary[i] for i in order])
        for method, priority in tiers.items():
            expected = sorted((i for i in order if i != 1), key=priority.__getitem__)
            assert [order[i] for i in row["orders"][method]] == expected
            for n in (1, 5):
                assert [order[i] for i in row["choices"][method][str(n)]] == expected[
                    :n
                ]


def test_fallback_with_veto_and_positions_of_changed_contacts():
    row = study._rank([[], [4], [4], [], [], [6]], [None, None, [], [], [3], [6]])
    assert row["orders"] == {
        "either": [1, 2, 4, 5, 0, 3],
        "both": [2, 4, 5, 1, 0, 3],
        "shared": [5, 1, 2, 4, 0, 3],
    }
    assert row["moved"][0] == {
        "structure_index": 1,
        "reason": "secondary_veto",
        "ranks": {"either": 1, "both": 4, "shared": 2},
    }
    assert {r["structure_index"] for r in row["moved"]} == {1, 2, 4, 5}
    assert study._rank([None], [[1]])["choices"]["both"] == {"1": [], "5": []}


def test_incomplete_screen_and_changed_baseline_fail():
    with pytest.raises(ValueError, match="complete"):
        study._checked_orders([[]] * 96, [[]] * 95, {}, {})
    with pytest.raises(ValueError, match="donor indices"):
        study._rank([[]], ["failed"])
    empty = [[]] * 96
    prior = study._rank(empty, empty)
    prior["orders"]["either"][-2:] = [95, 94]
    with pytest.raises(ValueError, match="historical"):
        study._checked_orders(empty, empty, prior["orders"], prior["choices"])


def test_reference_threshold_and_units_under_a_different_policy():
    row = study._rank([[], [3], []], [[], [], []])
    with puw.context(standard_units=["pm", "fs"]):
        errors = np.full(96, 3.0)
        errors[0] = 2.0
        errors[1] = 2.00001
        result = study._recovery(row, errors)["both"]
        assert result["first_recovery_rank"] == 2
        assert result["prefixes"]["1"]["count"] == 0
        five = result["prefixes"]["5"]
        assert five["indices"] == [1, 0, 2] and five["recovered"] == [0]
        assert study._read_length(five["best"], "rmsd") == pytest.approx(2.0)
        errors[2] = np.nan
        with pytest.raises(ValueError, match="Invalid reference errors"):
            study._recovery(row, errors)


def test_changed_selection_stops_before_reading_saved_data(tmp_path):
    path = tmp_path / "changed.json"
    path.write_text("{}")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._readback(tmp_path / "absent", path, "0" * 64)
