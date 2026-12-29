"""Offline guards for the Con A water comparison (PHMT #208)."""

import base64
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from devtools.cona_crystal_inputs import _handedness, _molecule
from devtools.cona_water_retention import _bridges, _contacts, _outcome
from devtools.tests.scientific._cookbook import replay


@pytest.fixture(scope="module")
def book(tmp_path_factory):
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(Path(__file__).resolve().parents[3] / "docs/content/cookbook")
        patch.setenv("MPLBACKEND", "Agg")
        patch.setenv("MPLCONFIGDIR", str(tmp_path_factory.mktemp("cona")))
        yield replay("cona_water_retention.ipynb")


def test_one_water_must_make_all_contacts():
    a = {
        "14.ND2": 2.9,
        "16.OD1": 3.0,
        "16.OD2": 4.8,
        "228.NH1": 5.1,
        "228.NH2": 3.5,
        "ligand": 3.5,
    }
    split = {"A": dict(a, ligand=3.501), "B": {**a, "14.ND2": 3.501}}
    assert not _bridges(split, 3.5)
    assert _bridges({**split, "C": a}, 3.5) == ["C"]
    assert _bridges(split, 3.8) == ["A", "B"]


def test_partial_and_ambiguous_contacts_are_visible():
    assert _outcome([], ["w"], False, False) == "bridge_outside"
    assert _outcome(["w"], ["w"], False, False) == "bridge_inside"
    assert _outcome(["v"], ["w"], False, False) == "ambiguous"
    assert _outcome(["v", "w"], [], False, False) == "ambiguous"
    assert _outcome([], ["v", "w"], True, True) == "ambiguous"
    assert _outcome(["w"], [], True, True) == "ambiguous"
    assert _outcome(["w"], [], False, True) == "incomplete"
    assert _outcome([], [], False, True) == "unresolved"
    assert _outcome([], [], True, False) == "position_only"
    assert _outcome([], [], True, True) == "possible_direct"


def test_published_case_files_and_figure(book):
    for name, digest in [
        (
            "cona_water_retention_20261229.json",
            "1dfb5ab369d7c4dfb67d2003fae1d3177471a8de4141535676ac85c496c7287d",
        ),
        (
            "cona_water_checks_20261229.json",
            "fdcbf114d1dc57c7b1561cc7871a14cac8f79c1f94d2da3fc72669ec1e8cf72b",
        ),
    ]:
        assert (
            hashlib.sha256((book["folder"] / name).read_bytes()).hexdigest() == digest
        )
    stored = json.loads(
        (book["root"] / "docs/content/cookbook/cona_water_retention.ipynb").read_text()
    )
    (plot,) = [c for c in stored["cells"] if c["id"] == "plot"]
    (png,) = [
        o["data"]["image/png"]
        for o in plot["outputs"]
        if "image/png" in o.get("data", {})
    ]
    assert (
        base64.b64decode("".join(png))
        == (
            book["root"] / "docs/content/validation/figures/cona_water_retention.png"
        ).read_bytes()
    )
    assert book["checks"]["checked_map_values"] == 925
    assert book["checks"]["second_nearest_min_angstrom"] > 3.6


def test_sugar_links_and_stereochemistry(book):
    graphs = book["data"]["graphs"]
    assert graphs["1CVN"]["ideal_sign"] == graphs["3D4K"]["ideal_sign"]
    for key, row in book["copies"].items():
        g = graphs[key[:4]]
        assert len(g["neighbors"]) == 15
        assert ["1.O3", "2.C1"] in g["edges"] and ["1.O6", "3.C1"] in g["edges"]
        assert _handedness(g, row["ligand"]) == row["triple_products"]
        reflected = {k: np.multiply(v, [-1, 1, 1]) for k, v in row["ligand"].items()}
        with pytest.raises(ValueError, match="stereochemistry"):
            _handedness(g, reflected)
        assert row["zero_occupancy"] == (["2.O6"] if key == "1CVNB" else [])
        assert row["nearby"] == book["data"]["local_ca"]
        assert "14.OD1" in row["metals"]["CA"]["shell"]
        assert len(row["metals"]["MN"]["shell"]) == 6


def test_role_control_changes_one_atom_in_place(book):
    assert book["roles"] == ["not_matched", "matched", "not_matched"]
    for key, row in book["copies"].items():
        g = book["data"]["graphs"][key[:4]]
        mol, idx = _molecule(g, row["ligand"])
        control, j = _molecule(g, row["ligand"], carbon=True)
        assert idx == j and mol.GetAtomWithIdx(idx).GetSymbol() == "O"
        assert control.GetAtomWithIdx(idx).GetSymbol() == "C"
        np.testing.assert_array_equal(
            mol.GetConformer().GetPositions(), control.GetConformer().GetPositions()
        )
        assert row["controls"] == {"OH": "matched", "carbon": "not_matched"}


def test_contacts_and_label_changes(book):
    assert list(book["selected"].values()) == [
        "A268",
        "B257",
        "C256",
        "D249",
        "A390",
        "B279",
        "C448",
        "D297",
    ]
    assert not book["paths"]("1CVNC")["C279"][1]
    assert not book["paths"]("3D4KD")["D580"][1]
    for key, water in book["selected"].items():
        row = book["copies"][key]
        c = _contacts(row, book["entries"][key[:4]]["waters"])
        assert c == row["contacts"]
        assert c["bridges"]["3.5"] == c["bridges"]["3.8"] == [water]
        assert bool(c["bridges"]["3.2"]) == (key not in ("1CVNC", "1CVND"))
        d = c["near"][water]
        assert (d["228.NH1"] < d["228.NH2"]) == (key in book["derivatives"])
        if key in book["derivatives"]:
            assert c["direct"]["14.ND2"] > 5
            assert max(c["direct"]["16.OD2"], c["direct"]["228.NH1"]) < 3.5


def test_alignment_and_site_thresholds(book):
    for scope, counts in [("local", [4, 16, 16]), ("all", [3, 8, 16])]:
        grid = book["grids"][scope]
        assert [np.sum(grid <= r) for r in (0.8, 1.2, 1.6)] == counts
    assert np.flatnonzero((book["grids"]["local"] <= 0.8).any(axis=1)).tolist() == [1]
    assert len(book["data"]["fits"]) == 28
    for pair, fits in book["data"]["fits"].items():
        ref, mobile = pair.split("/")
        for scope, fit in fits.items():
            assert fit["n_ca"] == (
                14
                if scope == "local"
                else len(
                    book["copies"][ref]["ca"].keys()
                    & book["copies"][mobile]["ca"].keys()
                )
            )
            d = book["offset"](ref, mobile, scope)
            assert fit["nearest"][0] == [d, book["selected"][mobile]]
            assert d <= (0.8 if mobile in book["parents"] else 1.34)
            for r, test in fit["tests"].items():
                assert not test["match"]
                assert test["states"]["3.5"] == (
                    "bridge_inside" if d <= float(r) else "bridge_outside"
                )
