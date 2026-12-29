"""Guard the Gal3 extension exercise and the decisions in PHMT #206."""

import hashlib
from pathlib import Path

import numpy as np
import pytest

from devtools.galectin_ligand_controls import _torsions
from devtools.galectin_ligand_extension import (
    _contact_roles,
    _counts,
    _criteria,
    _direction_error,
    _example,
    _passes,
)
from devtools.tests.scientific._cookbook import replay


@pytest.fixture(scope="module")
def lesson(tmp_path_factory):
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(Path(__file__).resolve().parents[3] / "docs/content/cookbook")
        patch.setenv("MPLBACKEND", "Agg")
        patch.setenv("MPLCONFIGDIR", str(tmp_path_factory.mktemp("galectin-design")))
        yield replay("galectin_ligand_extension.ipynb")


def test_distinct_acceptor_directions_are_order_invariant():
    pair = np.array([[[1.0, 0, 0], [-0.5, np.sqrt(0.75), 0]]])
    np.testing.assert_allclose(_direction_error(pair, pair[:, ::-1]), 0, atol=1e-5)
    duplicate = np.repeat(pair[:, :1], 2, axis=1)
    np.testing.assert_allclose(_direction_error(pair, duplicate), 120)
    np.testing.assert_allclose(_direction_error(-pair, pair), 60)


def test_removed_hydrogen_and_renumbered_hydrogen_are_distinct():
    dh = {(18, 43)}
    assert _contact_roles([[2248, 2274, 1158], [785, 796, 2246]], dh, {16})
    assert not _contact_roles([[2249, 2273, 1158]], dh, {16})
    assert not _contact_roles([[785, 796, 2246]], dh, {})
    assert not _contact_roles([[2248, 2274, 1158]], set(), {16})


def test_one_conformation_must_satisfy_both_donors_and_all_other_tests():
    data = dict(
        to_water=np.full(5, 0.12),
        ha=np.full((5, 2), 0.24),
        dha=np.full((5, 2), 130.0),
        error=np.full(5, 45),
        reversed_error=np.full(5, 60),
        heavy=np.full((5, 1), 0.8),
        hydrogen=np.full((5, 1), 0.13),
        other_waters=np.zeros(5),
    )
    data["ha"][0, 1] = 0.25
    data["dha"][1, 0] = 120
    data["hydrogen"][2] = 0.129
    data["other_waters"][3] = 1
    np.testing.assert_array_equal(
        _passes(data["ha"], data["dha"])[:2], [[True, False], [False, True]]
    )
    gates = _criteria(data, True, True)
    assert list(_counts(gates).values()) == [5, 5, 5, 3, 3, 2, 1]
    assert _example(gates, data["to_water"]) == 4
    assert _counts(_criteria(data, False, True))["acceptor"] == 0
    assert _counts(_criteria(data, True, True, reverse=True))["two_directions"] == 0
    assert _counts(_criteria(data, True, False, retention=True))["no_extra_water"] == 0


def test_example_ties_follow_torsion_order_after_contact_depth():
    masks = {
        "near": np.array([False, True, True, True]),
        "clear": np.zeros(4, dtype=bool),
    }
    distance = np.array([0.01, 0.1, 0.09, 0.09])
    assert _example(masks, distance) == 2
    assert _example({"near": masks["near"]}, distance) == 1


def test_inputs_grids_and_roles(lesson):
    for name, digest in [
        (
            "galectin_ligand_seeds_20261229.sdf",
            "c18d571e40dc097e8cfe2ed50955d8d9ee37174e389e00c9d234376dbf177b54",
        ),
        (
            "galectin_ligand_geometry_20261229.npz",
            "c979c059b3737922569a270ccf88f0a49940b5d926bb5fba9b3a6b5c935bead3",
        ),
        (
            "galectin_ligand_extension_20261229.json",
            "c12c73629abd9a07e5c79d01dfbb9b48192602a89d3e1448eb65cf670af72575",
        ),
        (
            "galectin_ligand_checks_20261229.json",
            "750647ec1a91c5e9b100855cffafd1f3d9958b2d761e260df1856ec94a6b5395",
        ),
    ]:
        assert (
            hashlib.sha256((lesson["folder"] / name).read_bytes()).hexdigest() == digest
        )
    assert lesson["case"]["source_indices"] == list(range(2230, 2273)) + [2274]
    for name, count in (("methyl", 12), ("amide", 432), ("isobutyl", 432)):
        angles = _torsions(name)[1]
        np.testing.assert_array_equal(lesson["g"][name + "_angles"], angles)
        assert len(np.unique(angles, axis=0)) == count
        arm = lesson["arms"][name]
        assert 19 in arm["acceptors"] and not any(d == 19 for d, h in arm["donors"])
        assert (46 in arm["acceptors"]) == (name == "amide")
        for key, value in arm["frames"]["29"]["positional_check"].items():
            assert value == ("matched" if name == "amide" else "not_matched")


def test_anchor_contact_and_clashes(lesson):
    assert np.all(lesson["d_water"] < 2.5) and np.all(lesson["a_water"] > 120)
    assert lesson["methyl_pass"].tolist() == [0, 7]
    g = lesson["g"]
    np.testing.assert_allclose(lesson["error"], g["amide_error"], atol=0.0001)
    np.testing.assert_allclose(lesson["ha"], g["amide_ha"] * 10, atol=1e-6)
    np.testing.assert_allclose(lesson["dha"], g["amide_dha"], atol=0.001)
    assert (lesson["near"] & lesson["both"]).sum() == 3
    assert not np.any(lesson["near"] & lesson["both"] & lesson["fits"]("amide"))
    assert lesson["example"] == 215 and [lesson["added"], lesson["neighbor"]] == [
        47,
        497,
    ]
    assert lesson["trial"]["isobutyl"]["incidental_contacts_at_risk"] == [
        [8728, 8729, 2247]
    ]
    assert lesson["trial"]["amide"]["removed_water_contacts"] == [[19261, 19262, 2249]]


def test_replay_classification_for_every_anchor_conformation(lesson):
    g = lesson["g"]
    for name, record in lesson["trial"].items():
        data = {
            k.removeprefix(name + "_"): v
            for k, v in g.items()
            if k.startswith(name + "_")
        }
        gates = _criteria(data, name == "amide", True, retention=name == "methyl")
        assert _counts(gates) == record["counts"]
        assert {k: int(v.sum()) for k, v in gates.items()} == record[
            "independent_counts"
        ]
        if name == "amide":
            assert _counts(_criteria(data, False, True)) == record["role_removed"]
            assert (
                _counts(_criteria(data, True, True, reverse=True)) == record["reversed"]
            )


def test_twelve_frames_and_two_sensitivities(lesson):
    assert len(lesson["frames"]) == 12
    supported = []
    for i in lesson["frames"]:
        original = lesson["case"]["parent"][i]
        assert original["trp"] and not original["hydroxyl_donations"]
        assert original["retained"] == (i not in ("30", "31"))
        audit = lesson["audit"][i]
        assert bool(audit["methyl"]) == original["retained"]
        assert audit["amide"] == audit["isobutyl"] == []
        for name, arm in lesson["arms"].items():
            record = arm["frames"][i]
            assert len(audit[name]) == record["counts"]["no_extra_water"]
        amide = lesson["amide"][i]
        assert (
            amide["role_removed"]["acceptor"]
            == amide["reversed"]["two_directions"]
            == 0
        )
        supported.extend((i, j) for j in audit["directed"])
    assert supported == [("21", 136), ("21", 171), ("22", 171)]
    assert lesson["audit"]["21"]["relaxed"][0]["index"] == 170
    for r in (0.75, 0.8, 0.85):
        for angle in (30, 45, 60):
            expected = {"21": 1} if (r, angle) == (0.75, 60) else {}
            assert lesson["passing"](r, angle) == expected
