"""Independent expectations for the nine synthetic water-exchange structures."""

import molsysmt as msm
import numpy as np
import pytest
from molsysmt import pyunitwizard as puw
from rdkit import Chem

from devtools.tests.scientific._cookbook import replay

# Hand-labeled source indices in the declared model. Each leg is D, H, A.
_L1, _L2 = (0, 6, 4), (0, 6, 5)
_A1, _A2 = (4, 14, 2), (5, 16, 2)
_D1 = (3, 11, 4)
_CHAIN = (5, 16, 4)
_IDS = (0, 1, 2, 3, 4, 6, 7, 8)
_ONE = {
    0: [(_L1, _A1)],
    1: [(_L2, _A2)],
    6: [(_L1, _A1), (_L1, _D1)],
    7: [(_L1, _D1)],
}
_TWO = {8: [(_L2, _CHAIN, _A1)]}


def _check_paths(one, two, original):
    for actual, expected in ((one, _ONE), (two, _TWO)):
        assert sorted(actual) == list(_IDS)
        for i in _IDS:
            legs = [
                tuple(tuple(int(original[k]) for k in leg) for leg in path)
                for _, path in actual[i]
            ]
            assert sorted(legs) == sorted(expected.get(i, []))


@pytest.fixture(scope="module", params=["nm", "angstrom"])
def example(request, tmp_path_factory):
    # The notebook also runs in an ordinary Python process without a display.
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("MPLBACKEND", "Agg")
        patch.setenv("MPLCONFIGDIR", str(tmp_path_factory.mktemp("water-plot")))
        with puw.context(
            standard_units=[
                request.param,
                "ps",
                "radians",
                "K",
                "kJ/mol",
                "kJ/mol/nm",
                "1/ps",
            ]
        ):
            yield replay("water_bridge_exchange.ipynb")


def test_complete_paths_and_single_legs(example):
    ns = example
    _check_paths(ns["one"], ns["two"], np.arange(18))
    bonds = ns["bonds"]
    assert bonds.evaluated_structure_indices.tolist() == list(_IDS)
    legs = {i: [] for i in _IDS}
    for i, j in zip(
        bonds.occurrence_structures, bonds.occurrence_relations, strict=True
    ):
        legs[i].append(
            tuple(p["atom_indices"].item() for p in bonds.relation(j)["participants"])
        )
    assert legs[2] == [_L2] and legs[3] == [_A2] and not legs[4]
    assert not ns["one"][2] and not ns["one"][3]
    # A third single-water path at 6 has two receptor endpoints.
    assert list(ns["samples"][1].occurrence_structures).count(6) == 3
    assert len(ns["one"][6]) == 2
    assert ns["single"] == {0, 1, 6, 7} and ns["double"] == {8}
    assert ns["occupied"] == {0, 1, 2, 3, 6, 7, 8}
    assert ns["bridged"] == {0, 1, 6, 7, 8}


def test_observed_ligand_feature_and_required_protein_contact(example):
    ns = example
    assert ns["one"][0][0][0] == ns["one"][1][0][0]
    assert ns["one"][0][0][1] != ns["one"][1][0][1]
    assert ns["required_roles"](6) == [
        ("S", "acceptor from D"),
        ("S", "donor toward A"),
    ]
    assert ns["required_roles"](7) == [("S", "acceptor from D")]
    assert ns["required_roles"](8) == [("T", "donor toward A")]
    assert ns["required_roles"](2) == []
    assert sorted(ns["models"]) == list(_IDS)
    for i, model in ns["models"].items():
        if i in (3, 4):
            assert not model.interaction_sites
        else:
            (site,) = model.interaction_sites
            assert site.features == ["hb donor"]
            np.testing.assert_allclose(
                puw.get_value(site.center, to_unit="nm"),
                [-0.29, 0, 0],
                atol=1e-12,
                rtol=0,
            )


def test_reversing_atom_indices_and_moving_the_system_preserves_patterns(example):
    ns = example
    original = list(range(17, -1, -1))
    graph = Chem.RenumberAtoms(ns["graph"], original)
    names = {original.index(i): label for i, label in ns["names"].items()}
    rotation = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]])
    offset = np.array([0.4, 0.7, -0.9])
    xyz = ns["xyz"][:, original] @ rotation.T + offset
    system = msm.convert(graph, to_form="molsysmt.MolSys")
    system.structures.append(coordinates=puw.quantity(xyz * 10, "angstrom"))
    centers = {k: ns[k] @ rotation.T + offset for k in ("S", "T")}
    oxygens = set(msm.physchem.get_water_sites(system)["water_atom_indices"][:, 0])
    sites = ns["site_maps"](system, centers, oxygens, list(_IDS))
    assert {i: {original[k]: v for k, v in m.items()} for i, m in sites.items()} == ns[
        "sites"
    ]
    mapped = []
    for order, baseline in enumerate((ns["one"], ns["two"]), start=1):
        result = msm.interactions.water_bridges.get_water_bridges(
            system, structure_indices=list(reversed(_IDS)), order=order, pbc=False
        )
        observed = ns["site_paths"](result, sites, names)
        for i in _IDS:
            assert sorted(p for p, _ in observed[i]) == sorted(
                p for p, _ in baseline[i]
            )
        mapped.append(observed)
    _check_paths(*mapped, original)


def test_unassessed_empty_ambiguous_and_unmapped_are_distinct(example):
    ns = example
    assert ns["sites"][4] == {} and 5 not in ns["sites"]
    np.testing.assert_array_equal(ns["xyz"][5], ns["xyz"][0])
    assert 5 not in ns["one"] and 5 not in ns["two"]
    missing = dict(ns["sites"])
    missing[8] = {5: "S"}
    with pytest.raises(ValueError, match="outside"):
        ns["site_paths"](ns["samples"][2], missing, ns["names"])
    for x, err in [(0.08, "boundary"), (0.03, "ambiguous")]:
        with pytest.raises(ValueError, match=err):
            ns["site_maps"](ns["system"], {"S": ns["S"], "T": [x, 0, 0]}, {4, 5}, [0])
    # Reinstating the withheld copy adds one assessed occupied bridge.
    ids = list(range(9))
    sites = ns["site_maps"](ns["system"], {"S": ns["S"], "T": ns["T"]}, {4, 5}, ids)
    result = msm.interactions.water_bridges.get_water_bridges(
        ns["system"], pbc=False, order=1
    )
    restored = ns["site_paths"](result, sites, ns["names"])
    assert restored[5] == restored[0]
    assert sum("S" in m.values() for m in sites.values()) == 8
    assert ns["through_s"](restored) | ns["double"] == {0, 1, 5, 6, 7, 8}
