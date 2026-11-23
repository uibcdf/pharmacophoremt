"""Admission and child validation at the aligned clique model boundary."""

from importlib import import_module
from inspect import Parameter, signature

import numpy as np
import pytest
from argdigest import describe_contract

from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion.argument import _contracts
from pharmacophoremt._private.smonitor.exceptions import ArgumentError, CliqueLimitError
from pharmacophoremt.modeler import from_aligned_ligand_cliques
from tests.test_aligned_model_argument_controls import placeholders, prepared

OWNER = import_module("pharmacophoremt.modeler.aligned_cliques")


def test_public_constructor_owns_a_closed_contract():
    assert from_aligned_ligand_cliques is OWNER.from_aligned_ligand_cliques
    control = signature(from_aligned_ligand_cliques).parameters["skip_digestion"]
    assert control.kind is Parameter.KEYWORD_ONLY and control.default is False
    plan = from_aligned_ligand_cliques.digestion_plan
    assert plan.contract_owner == "definition"
    assert plan.contract_caller == f"{OWNER.__name__}.from_aligned_ligand_cliques"
    assert (
        describe_contract(plan.contracts.resolve(plan.contract_caller), plan.domains)[
            "admits"
        ]
        == "signature"
    )


@pytest.mark.parametrize("flag", [False, True, np.bool_(False), np.bool_(True)])
def test_only_literal_true_skips_outer_digestion(flag, monkeypatch):
    seen = []
    original = _contracts._boolean

    def boolean(value, argument):
        if argument == "skip_digestion":
            seen.append(value)
        return original(value, argument)

    class ReachedExtraction(Exception):
        pass

    def reached(*args, **kwargs):
        raise ReachedExtraction

    monkeypatch.setattr(_contracts, "_boolean", boolean)
    monkeypatch.setattr(OWNER, "get_features", reached)
    with pytest.raises(ReachedExtraction):
        from_aligned_ligand_cliques(placeholders(), skip_digestion=flag)
    assert len(seen) == (0 if flag is True else 1)
    if flag is not True:
        assert seen[0] is flag


def forbid_extraction(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Invalid input reached feature extraction")

    monkeypatch.setattr(OWNER, "get_features", forbidden)


@pytest.mark.parametrize("flag", [None, 1, "true"])
def test_invalid_control_fails_before_extraction(flag, monkeypatch):
    forbid_extraction(monkeypatch)
    with pytest.raises(ArgumentError, match="skip_digestion"):
        from_aligned_ligand_cliques(placeholders(), skip_digestion=flag)


@pytest.mark.parametrize("skip", [False, True])
def test_missing_ligands_and_unknown_keywords_are_refused(skip, monkeypatch):
    forbid_extraction(monkeypatch)
    with pytest.raises(TypeError):
        from_aligned_ligand_cliques(skip_digestion=skip)
    with pytest.raises(TypeError):
        from_aligned_ligand_cliques(
            placeholders(), unexpected=True, skip_digestion=skip
        )


@pytest.mark.parametrize("skip", [False, True])
@pytest.mark.parametrize(
    "option,value",
    [
        ("features", ["included volume"]),
        ("min_support", 0),
        ("min_support", 3),
        ("min_sites", True),
        ("distance_tolerance", "1 ps"),
        ("direction_tolerance", "181 degrees"),
        ("radius", "0 nm"),
        ("max_graph_nodes", 0),
        ("max_cliques", 1.5),
        ("max_combinations", -1),
    ],
)
def test_native_domains_are_enforced_before_extraction(
    option, value, skip, monkeypatch
):
    forbid_extraction(monkeypatch)
    with pytest.raises(ArgumentError, match=option):
        from_aligned_ligand_cliques(
            placeholders(), skip_digestion=skip, **{option: value}
        )


@pytest.mark.parametrize("skip", [False, True])
@pytest.mark.parametrize("duplicate", [False, True])
def test_later_record_is_checked_before_first_extraction(skip, duplicate, monkeypatch):
    ligands = placeholders()
    if duplicate:
        ligands[1]["ligand_id"] = ligands[0]["ligand_id"]
    else:
        del ligands[1]["molecular_system"]
    forbid_extraction(monkeypatch)
    with pytest.raises(ArgumentError, match="ligands|ligand_ids"):
        from_aligned_ligand_cliques(ligands, skip_digestion=skip)


@pytest.mark.parametrize("skip", [False, True])
def test_real_model_keeps_child_validation_and_physical_results(skip, monkeypatch):
    invoked = []

    def observe(child):
        def checked(*args, **kwargs):
            assert "skip_digestion" not in kwargs
            invoked.append(child.__name__)
            return child(*args, **kwargs)

        return checked

    monkeypatch.setattr(OWNER, "get_features", observe(OWNER.get_features))
    monkeypatch.setattr(
        OWNER,
        "get_aligned_consensus_hypotheses",
        observe(OWNER.get_aligned_consensus_hypotheses),
    )
    with puw.context(standard_units=["angstrom", "ps", "degrees"]):
        result = from_aligned_ligand_cliques(
            prepared(),
            features=["positive charge"],
            distance_tolerance="150 pm",
            radius="50 pm",
            name="Aligned",
            skip_digestion=skip,
        )
    assert invoked == ["get_features"] * 3 + ["get_aligned_consensus_hypotheses"]
    assert result["complete"] and len(result["models"]) == 1
    model = result["models"][0]
    assert model.name == "Aligned hypothesis_00000"
    assert result["report"]["n_ligands"] == 3
    assert [source["structure_index"] for source in model.metadata["sources"]] == [
        1,
        0,
        0,
    ]
    centers = sorted(
        tuple(puw.get_value(site.center, to_unit="nm"))
        for site in model.interaction_sites
    )
    np.testing.assert_allclose(
        centers, [[0.0625, 0, 0], [0.0625, 1, 0], [1.0625, 0, 0]]
    )
    radius = puw.QuantityRecord.from_dict(model.metadata["emitted_radius"]).to_quantity(
        unit="nm", dimensionality={"[L]": 1}
    )
    assert puw.get_value(radius, to_unit="nm") == pytest.approx(0.05)


@pytest.mark.parametrize("skip", [False, True])
def test_single_ligand_remains_usable_with_support_one(skip):
    result = from_aligned_ligand_cliques(
        [prepared()[1]],
        features=["positive charge"],
        min_support=1,
        skip_digestion=skip,
    )
    assert result["complete"] and len(result["models"]) == 1
    assert result["report"]["hypotheses"][0]["joint_ligand_ids"] == ["reference"]
    assert result["models"][0].n_interaction_sites == 3


@pytest.mark.parametrize("skip", [False, True])
def test_graph_exhaustion_is_not_a_completed_model(skip):
    with pytest.raises(CliqueLimitError):
        from_aligned_ligand_cliques(
            prepared(),
            features=["positive charge"],
            max_graph_nodes=1,
            skip_digestion=skip,
        )
