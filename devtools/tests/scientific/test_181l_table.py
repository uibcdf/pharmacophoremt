"""Check the shipped 181L review table without opening either study archive."""

import csv
from collections import Counter
from pathlib import Path

import pytest

from devtools import export_181l_annotations as table
from pharmacophoremt import pyunitwizard as puw

_CSV = (
    Path(__file__).resolve().parents[3]
    / "devguide/evidence/181l_annotations_20261227.csv"
)


def test_table_preserves_native_ranks_and_separates_unknowns_from_rejections():
    with _CSV.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({(row["job_id"], row["pose_id"]) for row in rows}) == 70
    ranks = Counter()
    for row in rows:
        ranks[row["job_id"]] += 1
        assert int(row["native_rank"]) == ranks[row["job_id"]]
        assert bool(row["benzene_symmetry_rmsd_angstrom"]) == (
            row["ligand"] == "benzene"
        )
        if row["status"] == "unassessed":
            assert row["reason"] == (
                "no_saved_geometry_binding" if row["entry"] else "outside_named_entries"
            )
            assert not any(
                row[k]
                for k in (
                    "coverage",
                    "center_distance_nm",
                    "axis_angle_deg",
                    "missing_sites",
                    "exclusion_clashes",
                )
            )
        else:
            assert row["exclusion_clashes"] == "0" and not row["reason"]
            fits = (
                float(row["center_distance_nm"]) <= 0.4
                and float(row["axis_angle_deg"]) <= 30
            )
            assert float(row["coverage"]) == int(fits)
            assert row["status"] == ("matched" if fits else "not_matched")
    assert len(ranks) == 28
    assert Counter(row["reason"] for row in rows) == {
        "": 9,
        "no_saved_geometry_binding": 4,
        "outside_named_entries": 57,
    }
    (rejected,) = [row for row in rows if row["status"] == "not_matched"]
    assert (rejected["job_id"], rejected["native_rank"], rejected["missing_sites"]) == (
        "p-xylene-r0-s197",
        "3",
        "[0]",
    )


def test_table_uses_the_column_units_under_another_application_policy():
    with puw.context(standard_units=["pm", "fs"]):
        distance = puw.QuantityRecord.from_quantity(
            puw.quantity(2, "angstrom"), field="center_distance", unit="angstrom"
        )
        assert table._value(
            distance.to_dict(), "center_distance", "nm"
        ) == pytest.approx(0.2)
        angle = puw.QuantityRecord.from_quantity(
            puw.quantity(0.5, "radian"), field="axis_angle", unit="radian"
        )
        assert table._value(angle.to_dict(), "axis_angle", "degree") == pytest.approx(
            28.64788976
        )
