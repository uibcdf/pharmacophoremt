import inspect
import warnings
from types import SimpleNamespace

import numpy as np
import pytest
from argdigest import describe_contract

from pharmacophoremt import Pharmacophore
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.smonitor.exceptions import ArgumentError
from pharmacophoremt.interaction_site import (
    HBDonorPoint,
    HBDonorSphereAndVector,
    PositiveChargeSphere,
)


@pytest.fixture
def mixed_model():
    model = Pharmacophore()
    model.add_interaction_site(PositiveChargeSphere("[0,0,0] nm", ".1 nm"))
    model.add_interaction_site(
        HBDonorSphereAndVector("[3,4,0] angstrom", "2 angstrom", [0, 2, 0])
    )
    return model


def test_pharmacophore_basic_management():
    ph = Pharmacophore(name="Test")
    site = PositiveChargeSphere(
        center="[1, 1, 1] nm", radius="0.5 nm", skip_digestion=True
    )
    ph.add_interaction_site(site)

    assert ph.n_interaction_sites == 1
    assert ph.name == "Test"

    ph.remove_interaction_site(0)
    assert ph.n_interaction_sites == 0


def test_pharmacophore_get_quantities():
    ph = Pharmacophore()
    ph.add_interaction_site(
        PositiveChargeSphere(
            center="[0, 0, 0] nm", radius="1.0 nm", skip_digestion=True
        )
    )
    ph.add_interaction_site(
        PositiveChargeSphere(
            center="[1, 1, 1] nm", radius="1.0 nm", skip_digestion=True
        )
    )

    centers = ph.get(get_center=True, skip_digestion=True)
    assert puw.is_quantity(centers)
    assert centers.shape == (2, 3)

    radii = ph.get(get_radius=True, skip_digestion=True)
    assert puw.get_unit(radii) == "nanometer"


def test_pharmacophore_distance_matrix():
    ph = Pharmacophore()
    ph.add_interaction_site(
        PositiveChargeSphere(
            center="[0, 0, 0] nm", radius="1.0 nm", skip_digestion=True
        )
    )
    ph.add_interaction_site(
        PositiveChargeSphere(
            center="[1, 0, 0] nm", radius="1.0 nm", skip_digestion=True
        )
    )

    dist = ph.get_distance_matrix()
    assert dist[0, 1].magnitude == 1.0
    assert dist[1, 0].magnitude == 1.0
    assert dist[0, 0].magnitude == 0.0


@pytest.mark.parametrize("skip", [False, True])
def test_get_preserves_explicit_selection_order_and_live_sites(mixed_model, skip):
    sites = mixed_model.interaction_sites
    for indices in (np.array([1, 0, 1, -2]), iter([1, 0, 1, -2]), (1, 0, 1, -2)):
        selected = mixed_model.get(indices, skip_digestion=skip)
        assert all(
            actual is expected
            for actual, expected in zip(selected, [sites[1], sites[0]] * 2, strict=True)
        )
    assert mixed_model.get(
        range(2), "hb donor", "sphere and vector", skip_digestion=skip
    ) == [sites[1]]
    assert mixed_model.get(feature_name="absent", skip_digestion=skip) == []


@pytest.mark.parametrize("skip", [False, True])
@pytest.mark.parametrize("unit", ["nm", "pm"])
def test_get_keeps_positional_output_order_geometry_and_feature_identity(
    mixed_model, skip, unit
):
    with puw.context(standard_units=[unit, "ps", "radians"]):
        centers, radii, directions, features = mixed_model.get(
            "all", None, None, True, True, True, True, skip
        )
    np.testing.assert_allclose(
        puw.get_value(centers, to_unit="nm"), [[0, 0, 0], [0.3, 0.4, 0]]
    )
    np.testing.assert_allclose(puw.get_value(radii, to_unit="nm"), [0.1, 0.2])
    np.testing.assert_array_equal(directions, [[0, 0, 0], [0, 1, 0]])
    assert features[0] is mixed_model.interaction_sites[0].features
    assert features[1] is mixed_model.interaction_sites[1].features
    assert mixed_model.get([], get_direction=True, skip_digestion=skip).shape == (0,)


@pytest.mark.parametrize("skip", [False, True])
def test_get_rejects_invalid_selections_and_missing_requested_radius(mixed_model, skip):
    for selection in (1, "none", [True], [np.bool_(False)], [2], [-3], [[0]], b"\x00"):
        with pytest.raises(ArgumentError, match="selection"):
            mixed_model.get(selection, skip_digestion=skip)
    mixed_model.add_interaction_site(HBDonorPoint("[0,0,0] nm"))
    with pytest.raises(ArgumentError, match="selected site.*radius"):
        mixed_model.get([2], get_radius=True, skip_digestion=skip)


def test_get_uses_a_closed_defining_contract_and_digests_its_flags(mixed_model):
    class ApplicationModel(Pharmacophore):
        pass

    operation = ApplicationModel.get
    control = inspect.signature(operation).parameters["skip_digestion"]
    assert (
        control.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
        and control.default is False
    )
    plan = operation.digestion_plan
    owner = "pharmacophoremt.pharmacophore.get"
    assert plan.contract_owner == "definition" and plan.contract_caller == owner
    assert (
        describe_contract(plan.contracts.resolve(owner), plan.domains)["admits"]
        == "signature"
    )
    assert ApplicationModel().get(get_features=np.bool_(True)) == []
    for name in (
        "get_center",
        "get_radius",
        "get_direction",
        "get_features",
        "skip_digestion",
    ):
        with pytest.raises(ArgumentError, match=name):
            mixed_model.get(**{name: "true"})
    for name in ("feature_name", "shape_name"):
        with pytest.raises(ArgumentError, match=name):
            mixed_model.get(**{name: 1})
    for skip in (False, True):
        with pytest.raises(TypeError, match="get_feature"):
            mixed_model.get(get_feature=True, skip_digestion=skip)


@pytest.mark.parametrize("skip", [False, True])
def test_viewer_batch_uses_cached_sphere_and_vector_directions(mixed_model, skip):
    calls = []

    def add_interaction_sites(**kwargs):
        calls.append(kwargs)

    view = SimpleNamespace(
        shapes=SimpleNamespace(add_interaction_sites=add_interaction_sites)
    )
    tag = ["cached"]
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert mixed_model.add_to_molsysviewer(view, tag, skip) is None
    assert not any(
        "No digester is registered for argument 'tag'" in str(w.message) for w in caught
    )
    (batch,) = calls
    assert batch["kinds"] == ["positive charge", "hb donor"]
    assert batch["tag"] is tag
    assert set(batch) == {"centers", "radii", "directions", "kinds", "tag", "name"}
    np.testing.assert_allclose(
        puw.get_value(batch["centers"], to_unit="angstrom"), [[0, 0, 0], [3, 4, 0]]
    )
    np.testing.assert_allclose(
        puw.get_value(batch["radii"], to_unit="angstrom"), [1, 2]
    )
    np.testing.assert_array_equal(batch["directions"], [[0, 0, 0], [0, 1, 0]])


def test_viewer_overlay_has_closed_defining_admission_on_empty_models():
    class ApplicationModel(Pharmacophore):
        pass

    operation = ApplicationModel.add_to_molsysviewer
    plan = operation.digestion_plan
    owner = "pharmacophoremt.pharmacophore.add_to_molsysviewer"
    assert plan.contract_owner == "definition" and plan.contract_caller == owner
    assert (
        describe_contract(plan.contracts.resolve(owner), plan.domains)["admits"]
        == "signature"
    )
    assert inspect.signature(operation).parameters["skip_digestion"].default is False
    empty = ApplicationModel()
    assert empty.add_to_molsysviewer(None) is None
    for flag in (None, 1, "true"):
        with pytest.raises(ArgumentError, match="skip_digestion"):
            empty.add_to_molsysviewer(None, None, flag)
    for skip in (False, True):
        with pytest.raises(TypeError, match="layer_tag"):
            empty.add_to_molsysviewer(
                None, skip_digestion=skip, layer_tag="typographical"
            )
