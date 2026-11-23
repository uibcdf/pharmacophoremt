"""Public admission and bounded execution for prepared rigid consensus."""

from importlib import import_module
from inspect import Parameter, signature

import numpy as np
import pytest
from argdigest import describe_contract

from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion.argument import _contracts
from pharmacophoremt._private.smonitor.exceptions import ArgumentError, CliqueLimitError
from pharmacophoremt.modeler import from_rigid_ligands
from tests.test_aligned_model_argument_controls import placeholders
from tests.test_rigid_consensus import consensus, inputs, symmetric_inputs
from tests.test_rigid_refinement import build_case, load_cases

OWNER = import_module("pharmacophoremt.modeler.rigid_consensus")


def test_rigid_constructor_owns_closed_argument_admission():
    assert from_rigid_ligands is OWNER.from_rigid_ligands
    control = signature(from_rigid_ligands).parameters["skip_digestion"]
    assert control.kind is Parameter.KEYWORD_ONLY and control.default is False
    plan = from_rigid_ligands.digestion_plan
    assert plan.contract_owner == "definition"
    assert plan.contract_caller == f"{OWNER.__name__}.from_rigid_ligands"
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
        from_rigid_ligands(placeholders(), skip_digestion=flag)
    assert len(seen) == (0 if flag is True else 1)
    if flag is not True:
        assert seen[0] is flag


@pytest.fixture
def no_extraction(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Invalid constructor arguments reached feature extraction")

    monkeypatch.setattr(OWNER, "get_features", forbidden)


@pytest.mark.parametrize("flag", [1, "true", None])
def test_invalid_control_fails_before_extraction(flag, no_extraction):
    with pytest.raises(ArgumentError, match="skip_digestion"):
        from_rigid_ligands(placeholders(), skip_digestion=flag)


@pytest.mark.parametrize("skip", [False, True])
def test_missing_ligands_and_unknown_keywords_are_refused(skip, no_extraction):
    with pytest.raises(TypeError):
        from_rigid_ligands(skip_digestion=skip)
    with pytest.raises(TypeError):
        from_rigid_ligands(placeholders(), unexpected=True, skip_digestion=skip)


@pytest.mark.parametrize("skip", [False, True])
@pytest.mark.parametrize(
    "option,value",
    [
        ("reference_index", -1),
        ("reference_index", 2),
        ("features", ["included volume"]),
        ("correspondence_strategy", "unknown"),
        ("n_seeds", 0),
        ("n_seeds", 1),  # Valid count that requires the ranked strategy.
        ("refinement_strategy", "unknown"),
        ("orientation_policy", "each_step"),  # Requires greedy refinement.
        ("orientation_policy", "unknown"),
        ("min_matches", 2),
        ("min_support", 3),
        ("min_sites", True),
        ("distance_tolerance", "1 ps"),
        ("direction_tolerance", "181 degrees"),
        ("radius", "0 nm"),
        ("max_graph_nodes", 0),
        ("max_cliques", 1.5),
        ("max_trials", 0),
        ("max_fits", -1),
        ("max_layouts", False),
        ("max_combinations", -1),
        ("max_matrix_entries", 0),
    ],
)
def test_native_domains_are_enforced_before_extraction(
    option, value, skip, no_extraction
):
    with pytest.raises(ArgumentError, match=option):
        from_rigid_ligands(placeholders(), skip_digestion=skip, **{option: value})


@pytest.mark.parametrize("skip", [False, True])
@pytest.mark.parametrize("problem", ["single", "duplicate", "missing_system"])
def test_prepared_record_shapes_and_identities_are_checked_first(
    skip, problem, no_extraction
):
    ligands = placeholders()
    if problem == "single":
        ligands.pop()
    elif problem == "duplicate":
        ligands[1]["ligand_id"] = ligands[0]["ligand_id"]
    else:
        del ligands[1]["molecular_system"]
    with pytest.raises(ArgumentError, match="ligands|ligand_ids"):
        from_rigid_ligands(ligands, min_support=1, skip_digestion=skip)


@pytest.mark.parametrize("skip", [False, True])
@pytest.mark.parametrize("greedy", [False, True])
def test_real_rigid_models_keep_independent_child_validation(skip, greedy, monkeypatch):
    proposal = import_module("pharmacophoremt.screening.rigid_correspondence")
    placement = import_module("pharmacophoremt.screening.rigid_placements")
    refinement = import_module("pharmacophoremt.screening.rigid_refinement")
    calls = []

    def watch(module, name):
        operation = getattr(module, name)

        def observed(*args, **kwargs):
            assert "skip_digestion" not in kwargs
            calls.append(name)
            return operation(*args, **kwargs)

        monkeypatch.setattr(module, name, observed)

    watch(OWNER, "get_features")
    watch(proposal, "get_rigid_feature_correspondences")
    watch(placement, "get_rigid_feature_placements")
    watch(refinement, "refine_rigid_feature_correspondences")
    watch(OWNER, "get_aligned_consensus_hypotheses")
    with puw.context(standard_units=["angstrom", "ps", "degrees"]):
        if greedy:
            case = load_cases()[0]
            result = from_rigid_ligands(
                build_case(case),
                correspondence_strategy="ranked_triplet_seeds",
                n_seeds=1,
                refinement_strategy="greedy",
                orientation_policy="each_step",
                skip_digestion=skip,
                **case["parameters"],
            )
        else:
            result = consensus(
                inputs(), distance_tolerance="20 pm", skip_digestion=skip
            )
    assert result["complete"] and result["models"]
    assert all(model.n_interaction_sites == 5 for model in result["models"])
    assert (
        calls
        == [
            "get_features",
            "get_features",
            "get_rigid_feature_correspondences",
            "refine_rigid_feature_correspondences"
            if greedy
            else "get_rigid_feature_placements",
        ]
        + ["get_aligned_consensus_hypotheses"] * result["report"]["n_layouts"]
    )
    if greedy:
        assert result["report"]["n_fits"] == 3


@pytest.mark.parametrize("skip", [False, True])
@pytest.mark.parametrize(
    "option,stage",
    [
        ("max_trials", "triplet_proposals"),
        ("max_fits", "rigid_alignment"),
        ("max_layouts", "alignment_layouts"),
    ],
)
def test_actual_budget_exhaustion_refuses_completion(option, stage, skip):
    with pytest.raises(CliqueLimitError) as caught:
        from_rigid_ligands(
            symmetric_inputs(),
            features=["hb acceptor"],
            distance_tolerance="0.01 nm",
            correspondence_strategy="triplet_seeds",
            skip_digestion=skip,
            **{option: 1},
        )
    assert caught.value.extra["stage"] == stage
    assert caught.value.extra["complete"] is False
