"""Offline guards for FKBP51 water exclusion (PHMT #209)."""

import base64
import hashlib
import json
from pathlib import Path

import pytest

from devtools.fkbp51_crystal_inputs import _changes, _signs
from devtools.fkbp51_methyl_water import _control, _evidence, _pick
from devtools.tests.scientific._cookbook import replay


@pytest.fixture(scope="module")
def book(tmp_path_factory):
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(Path(__file__).resolve().parents[3] / "docs/content/cookbook")
        patch.setenv("MPLBACKEND", "Agg")
        patch.setenv("MPLCONFIGDIR", str(tmp_path_factory.mktemp("fkbp51")))
        yield replay("fkbp51_methyl_water.ipynb")


def test_published_case_files_and_figure(book):
    for name, digest in [
        (
            "fkbp51_methyl_water_20261229.json",
            "485f334be7e6d269f08b71c5114c02196ca34819ee49250c218b0ca71b87e3ce",
        ),
        (
            "fkbp51_crystal_checks_20261229.json",
            "7703b5bf3325c5fe218bac565289a421b6950cf31283128e204bb563950a006c",
        ),
    ]:
        assert (
            hashlib.sha256((book["folder"] / name).read_bytes()).hexdigest() == digest
        )
    stored = json.loads(
        (book["root"] / "docs/content/cookbook/fkbp51_methyl_water.ipynb").read_text()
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
            book["root"] / "docs/content/validation/figures/fkbp51_methyl_water.png"
        ).read_bytes()
    )
    assert book["checks"]["map_samples"] == 274
    assert book["checks"]["water_positions"] == 838


def test_conflicting_evidence_precedes_short_methyl():
    assert _evidence(["x"], 2.4, 3.7, 3.8, 3.0) == "water_present"
    assert _evidence([], 2.4, 3.7, 2.2, 3.0) == "parent_conflict"
    assert _evidence([], 2.4, 2.9, 3.8, 3.0) == "other_carbon"
    assert _evidence([], 3.0, 3.7, 3.8, 3.0) == "short_methyl"
    assert _evidence([], 3.0001, 3.7, 3.8, 3.0) == "unresolved"


def test_preserve_mapped_stereocenters_and_extra_bond_change(book):
    g = book["graphs"]
    assert _changes(g["7APQ"], g["7APW"]) == []
    assert _changes(g["7APT"], g["7APS"]) == [
        ["C1", "C2", "DOUB", "CBC", "CBB", "SING"]
    ]
    for key, c in book["copies"].items():
        graph = g[key[:4]]
        assert _signs(graph["neighbors"], c["ligand"]) == graph["ideal_signs"]
        assert len(c["signs"]) == (4 if graph["methyl"] else 3)
    assert book["copies"]["7APWA"]["explicit_h"] == 28
    assert [
        book["copies"][key]["branch_bond"] for key in ("7APTA", "7APSA", "7APSB")
    ] == [1.261603, 1.420111, 1.443653]


def test_parent_alternatives_and_site_controls(book):
    rows = book["copies"]
    assert [rows[key]["occupancy"] for key in ("7APQAA", "7APQAB", "7APTA")] == [
        0.6,
        0.2,
        0.7,
    ]
    choices = rows["7APSA"]["ca"]["28"]
    assert _pick(choices["positions"], "B") == choices["positions"]["C"]
    assert choices["occupancy"] == {"A": 0.38, "C": 0.62}
    assert len(book["fits"]) == 8
    for name, fits in book["fits"].items():
        assert len(fits) == 6
        for scope, f in fits.items():
            assert f["n_ca"] == (
                14 if scope.startswith("local") else (127 if "7APT" in name else 128)
            )
            assert (
                _control(f["control"]["contacts"])
                and f["control"]["nearest"][0][0] < 0.49
            )
            if "methyl" not in f:
                assert f["target"]["nearest"][0][0] < 0.401
    assert book["checks"]["fits"] == 48


def test_methyl_geometry_is_distinct_from_occupancy(book):
    assert [r[:2] for r in book["triangles"]] == [
        ("A372", "A541"),
        ("A440", "B449"),
        ("A440", "A495"),
    ]
    for pair, expected in zip(
        book["pairs"], [[0, 0, 6], [0, 0, 0], [0, 2, 6]], strict=True
    ):
        assert [book["counts"](pair, r) for r in (0.8, 1.2, 1.6)] == expected
        for f in book["fits"][pair].values():
            assert 2.32 < f["methyl"] < 2.53 and f["inherited"][0] > 3.56
            assert all(not t["center_hit"] for t in f["tests"].values())
    for alt, status in [("A", "short_methyl"), ("B", "parent_conflict")]:
        for f in book["fits"]["7APQA" + alt + "/7APWA"].values():
            assert set(f["tests"]["1.2"]["checks"].values()) == {status}
            assert f["tests"]["1.6"]["checks"]["3.0"] == "water_present"


def test_network_can_change_with_a_nearby_water(book):
    before = book["second_step"]("7APQAA", "A372")
    after = book["second_step"]("7APWA", "A541")
    assert before[0][1] == "A364" and max(before[0][0], before[0][2]) < 3
    assert after[0][1] == "A413" and min(x[0] for x in after) > 3.95
    assert book["copies"]["7APWA"]["near_tip"][0][1] == "A413"
    assert (
        book["fits"]["7APQAA/7APWA"]["local_A_A"]["target"]["nearest"][0][1] == "A541"
    )


def test_centered_recognition_controls(book):
    for k, aromatic in (("7APSA", "CAV"), ("7APSB", "CAV"), ("7APWA", "CBG")):
        controls = book["copies"][k]["controls"]
        tip = book["graphs"][k[:4]]["methyl"]
        assert (
            controls[aromatic + "/hydrophobicity"]
            == controls["O/hb acceptor"]
            == "matched"
        )
        for role in ("hydrophobicity", "hb donor", "hb acceptor"):
            assert controls[tip + "/" + role] == "not_matched"
