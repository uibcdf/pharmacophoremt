"""Offline guards for Hsp90 water replacement and retention (PHMT #207)."""

import base64
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from devtools.hsp90_crystal_inputs import _molecule
from devtools.hsp90_water_replacement import _occupancy, _partners
from devtools.tests.scientific._cookbook import replay


@pytest.fixture(scope="module")
def book(tmp_path_factory):
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(Path(__file__).resolve().parents[3] / "docs/content/cookbook")
        patch.setenv("MPLBACKEND", "Agg")
        patch.setenv("MPLCONFIGDIR", str(tmp_path_factory.mktemp("hsp90")))
        yield replay("hsp90_water_replacement.ipynb")


def test_empty_and_competing_waters_do_not_confirm_replacement():
    assert _occupancy(1.21, True, True, [], 1.2) == "unresolved"
    assert _occupancy(1.2, True, True, [], 1.2) == "site_replacement"
    assert _occupancy(1.1, False, True, [], 1.2) == "occupation_only"
    assert _occupancy(1.1, True, False, [], 1.2) == "occupation_only"
    hits = [("7", 1.2), ("8", 0.5)]
    assert _occupancy(1.5, False, False, hits, 1.2) == "ambiguous"
    assert _occupancy(1.2, True, True, hits[:1], 1.2) == "ambiguous"
    assert _occupancy(1.5, False, False, hits[:1], 1.2) == "water"


def test_portable_evidence_and_figure(book):
    for name, digest in [
        (
            "hsp90_water_replacement_20261229.json",
            "51bdd1ff2d7ba3d04a8bee549f27b0ec5ec09376413d85bd8f6a2b20640d07b0",
        ),
        (
            "hsp90_crystal_checks_20261229.json",
            "d8cabf096ca2247e0bd7e22bcdf1a2480f0b58dd9036993c9ec59434d7d50663",
        ),
        (
            "hsp90_density_planes_20261229.npz",
            "5901932148d050aa0c7bf957cc8e3be2563862a5405a4cfb8fd79590d4001897",
        ),
    ]:
        assert (
            hashlib.sha256((book["folder"] / name).read_bytes()).hexdigest() == digest
        )
    stored = json.loads(
        (
            book["root"] / "docs/content/cookbook/hsp90_water_replacement.ipynb"
        ).read_text()
    )
    (cell,) = [c for c in stored["cells"] if c["id"] == "plot"]
    (png,) = [
        o["data"]["image/png"]
        for o in cell["outputs"]
        if "image/png" in o.get("data", {})
    ]
    assert (
        base64.b64decode("".join(png))
        == (
            book["root"] / "docs/content/validation/figures/hsp90_density.png"
        ).read_bytes()
    )


def test_parent_tautomers_and_sites(book):
    assert book["selected"] == {"4FCPA": ("408", "433"), "4FCPB": ("401", "403")}
    assert book["n7_roles"] == ["not_matched", "matched"]
    for key in book["parents"]:
        row = book["copies"][key]
        molecules = [
            _molecule(book["graphs"]["4FCP"], row["order"], row["ligand"], form)
            for form in (None, "9H")
        ]
        for i, mol in enumerate(molecules):
            np.testing.assert_array_equal(
                mol.GetConformer().GetPositions(), row["ligand"]
            )
            for name, count in [("N7", 1 - i), ("N9", i)]:
                assert (
                    mol.GetAtomWithIdx(row["order"].index(name)).GetTotalNumHs()
                    == count
                )
        assert len(row["ca"]) == 208


def test_full_contact_tables_and_asn51_angle(book):
    for key, c in book["copies"].items():
        assert _partners(c, book["graphs"][key[:4]]) == c["contacts"]
    for k in book["analogues"]:
        c = book["copies"][k]["contacts"]
        assert c["distance_ok"] and not c["angle120"] and not c["angle135"]
        assert 103 < c["approach"] < 104
        assert c["tip_od1"] > 4.9 and not c["target"]
        np.testing.assert_allclose(
            book["approach"](k), [c["tip_nd2"], c["approach"]], atol=1e-5, rtol=0
        )
    assert set(book["copies"]["4FCQA"]["contacts"]["control"]) == {"401"}
    assert set(book["copies"]["4FCRA"]["contacts"]["control"]) == {"402"}


def test_unfitted_ligands_and_exact_coordinate_negatives(book):
    for (ref, name), (shift, (gap, _), (control, atom), pos, neg) in book[
        "local"
    ].items():
        saved = book["fits"][ref + "/" + name]["local"]
        assert saved["n_ca"] == 12
        assert 0.3 < shift < 0.5 and gap > 3 and control < 0.56
        np.testing.assert_allclose(
            [shift, gap, control],
            [
                saved["offset"],
                saved["target"]["distance"],
                saved["control"]["distance"],
            ],
            atol=1e-6,
            rtol=0,
        )
        assert atom == saved["control"]["water"]
        assert (pos, neg) == ("matched", "not_matched")


def test_crystal_symmetry_and_fit_sensitivity(book):
    crystal = book["checks"]["all_crystal_distances"]
    assert len(crystal) == 16
    for pair, fits in book["fits"].items():
        is_parent = pair.split("/")[1] in book["parents"]
        assert len(fits) == (2 if is_parent else 3)
        for key, out in fits.items():
            near = crystal[pair + "/" + key]
            for site in ("target", "control"):
                assert near[site][1] > 1.6
                assert abs(near[site][0] - out[site]["distance"]) < 1e-5
            assert near["control"][0] < 0.8 and out["control"]["partners"]
            assert out["target"]["partners"] == is_parent
            for test in out["tests"].values():
                assert test == (
                    [False, "water"] if is_parent else [True, "site_replacement"]
                )
    assert book["sensitivity"](1.2, 120) == (12, 0)
    assert book["sensitivity"](1.2, 100) == (12, 2)


def test_density_planes_and_different_tip_support(book):
    planes = book["planes"]
    ix, iy = [np.flatnonzero(planes[axis] == 0).item() for axis in ("x", "y")]
    assert book["checks"]["n_map_samples"] == 891
    for key, row in book["copies"].items():
        p = planes[key]
        assert p.shape == (len(planes["y"]), len(planes["x"])) and np.isfinite(p).all()
        target = (
            row["waters"][book["selected"][key][0]]
            if key in book["parents"]
            else row["tip"]
        )
        assert abs(p[iy, ix] - target["map_sigma"]) < 0.0006
    assert planes["4FCQA"][iy, ix] < 1 and planes["4FCRA"][iy, ix] > 4
