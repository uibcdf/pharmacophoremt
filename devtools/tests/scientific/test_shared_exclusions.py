"""Recompute the limiting atom from the specified point geometry."""

import json
from math import hypot
from pathlib import Path

import pytest

from devtools.shared_exclusions import _measure
from devtools.tests.scientific._cookbook import replay
from pharmacophoremt import pyunitwizard as puw

_EVIDENCE = Path(__file__).resolve().parents[3] / "devguide/evidence"


@pytest.mark.parametrize("unit", ["nm", "angstrom"])
def test_two_faces_in_the_same_structure(unit):
    with puw.context(
        standard_units=[unit, "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    ):
        result = _measure()
    assert result == json.loads(
        (_EVIDENCE / "shared_exclusions_20261231.json").read_text()
    )
    assert result["missing"]["status"] == "unassessed"
    for i, row in enumerate(result["structures"]):
        assert row["structure_index"] == i and row["any_clear"]
        for side, margin in zip(
            ("positive", "negative"), [[-0.08, 0.52], [0.52, -0.08]][i], strict=True
        ):
            face = row["faces"][side]
            assert face["blocker_nm"] == margin
            assert face["clear"] == (margin > 0)
            assert face["minimum_nm"] == pytest.approx(
                min(hypot(0.14, 0.30) - 0.12, margin)
            )
            assert face["limiting_atoms"] == (list(range(6)) if margin > 0 else [6])


def test_worked_example():
    replay("shared_exclusions.ipynb")
