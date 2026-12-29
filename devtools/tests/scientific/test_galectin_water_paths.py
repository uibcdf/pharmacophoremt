"""Offline checks of the #203 measurements, pattern choice and worked example."""

from hashlib import sha256
from pathlib import Path

import pytest

from devtools.galectin_water_paths import _choose, _signature
from devtools.tests.scientific._cookbook import replay


@pytest.fixture(scope="module")
def example(tmp_path_factory):
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(Path(__file__).resolve().parents[3] / "docs/content/cookbook")
        patch.setenv("MPLBACKEND", "Agg")
        patch.setenv("MPLCONFIGDIR", str(tmp_path_factory.mktemp("galectin-plot")))
        yield replay("galectin_water_paths.ipynb")


def test_full_projection_and_distinct_coverage(example):
    folder = example["folder"]
    assert (
        sha256((folder / "galectin_water_paths_20261228.json").read_bytes()).hexdigest()
        == "de8b90ae6fa764aa182f291d6a3895e6604259b245c4f2a2c5a23585bf898817"
    )
    assert (
        sha256(
            (folder / "galectin_site_geometry_20261228.csv").read_bytes()
        ).hexdigest()
        == "b6be4db9ea9e18852af83178714a16e008184809e8cb30a72fa1d7147cb155ba"
    )
    rows = example["rows"]
    assert [row["structure_index"] for row in rows] == list(range(10))
    assert [len(row["features"]) for row in rows] == [
        5,
        11,
        10,
        9,
        10,
        11,
        11,
        10,
        9,
        8,
    ]
    assert [sum(len(p) == 2 for p in row["paths"]) for row in rows] == [
        0,
        0,
        5,
        1,
        1,
        2,
        2,
        5,
        2,
        2,
    ]
    assert [sum(len(p) == 3 for p in row["paths"]) for row in rows] == [
        0,
        8,
        8,
        3,
        7,
        8,
        11,
        7,
        3,
        5,
    ]
    assert sum(len(row["ligand_only"]) for row in rows) == 22
    assert _signature(rows[0]["ligand_only"][0]) == (2248, 2259, True, True)
    for row in rows:
        assert not row["failed_endpoint_check"]
        assert all(2230 <= _signature(p)[1] < 2275 for p in row["ligand_only"])
        for path in row["paths"]:
            atom, protein, accepts, _ = _signature(path)
            assert protein < 2230
            assert (
                ["hb acceptor", atom] if accepts else ["hb donor", atom, path[0][1]]
            ) in row["features"]


def test_no_original_anchor_and_exploratory_rule(example):
    rows = example["rows"]
    assert _choose(rows, 0) is None and _choose(rows, 1) is None
    chosen = ((2248, 841, False, True), 10951)
    assert _choose(rows, 2) == _choose(rows[:5], 2) == chosen
    assert (
        _choose([{**row, "paths": list(reversed(row["paths"]))} for row in rows], 2)
        == chosen
    )
    assert example["site"]["anchor"] == 2
    assert {tuple(p[1]) for p in example["shared"]} == {
        (10951, 10952, 841),
        (1191, 1203, 10951),
    }
    assert _signature([[2248, 2274, 10951], [1191, 1203, 10951]]) == (
        2248,
        1191,
        False,
        False,
    )
    with pytest.raises(ValueError, match="Disconnected"):
        _signature([[2248, 2274, 10951], [9682, 9683, 841]])


def test_same_position_alternative_role_and_ambiguity(example):
    states = example["states"]
    assert states(0.12) == [
        "empty",
        "empty",
        "OE1",
        "OE1",
        "occupied",
        "empty",
        "OE2",
        "empty",
        "empty",
        "empty",
    ]
    assert states(0.10)[3] == "empty"
    assert states(0.14)[5] == "ambiguous"
    with pytest.raises(ValueError, match="radii"):
        states(0.15)
    row8 = example["rows"][8]
    assert [[11047, 11049, 2248], [11047, 11048, 841]] in row8["paths"]
    assert _signature(row8["paths"][0]) == (2248, 841, True, True)


def test_independent_geometry_projection(example):
    passes = example["passes"]
    positive = {
        (int(leg["structure_index"]), int(leg["hydrogen"]))
        for leg in example["geometry"]
        if passes(leg)
    }
    assert positive == {
        (2, 2274),
        (2, 10952),
        (2, 1203),
        (3, 2274),
        (3, 9683),
        (5, 20712),
        (6, 2274),
    }
    assert not passes({"HA_angstrom": 2.5, "DHA_degrees": 170})
    assert not passes({"HA_angstrom": 2, "DHA_degrees": 120})
