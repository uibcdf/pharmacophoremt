"""Independent checks for the regional donor and its retained native hypothesis."""

import json
from pathlib import Path

import molsysmt as msm
import numpy as np
import pytest

import pharmacophoremt as phmt
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.smonitor.exceptions import ArgumentError
from pharmacophoremt_features import FeatureAssetError, FeatureInventoryPayload
from phmt_test_support.binding_site_regional_case import (
    FAMILIES,
    PROFILE,
    capture,
    encode,
    retain,
)
from phmt_test_support.feature_snapshot_case import identity, load_parent, projection

EVIDENCE = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/binding_site_regional_case_20261124"
)


def assert_retained_model(model, feature_index, atoms):
    (site,) = model.interaction_sites
    assert tuple(site.features) == ("hb acceptor",)
    assert site.essential and site.weight == 1 and model.ref_struct == 0
    assert site.shape_name == "sphere"
    assert site.metadata["source_feature_index"] == feature_index
    assert site.metadata["atom_indices"] == atoms
    assert site.metadata["geometry_atom_indices"] == atoms
    assert site.metadata["chemical_state"] == 0
    np.testing.assert_allclose(
        puw.get_value(site.center, to_unit="nm"), [0.28, 0, 0], rtol=0, atol=1e-12
    )
    assert puw.get_value(site.radius, to_unit="nm") == pytest.approx(0.02, abs=1e-12)


def test_original_region_expanded_capture_and_one_retained_projection():
    source, parent = load_parent("water")
    regional = capture(source, [1])
    expanded = capture(source, [0, 1, 2])
    assert regional["evaluation"]["selected_atom_indices"] == [1]
    assert regional["evaluation"]["coverage"] == {
        "hb donor": {"count": 0, "status": "evaluated_empty"},
        "hb acceptor": {"count": 1, "status": "completed"},
    }
    assert expanded["evaluation"]["coverage"] == {
        "hb donor": {"count": 2, "status": "completed"},
        "hb acceptor": {"count": 1, "status": "completed"},
    }
    rows = projection(expanded["inventory"])["features"]
    assert [row["atom_indices"] for row in rows] == [[1, 0], [1, 2], [1]]
    assert [row["kind"] for row in rows] == ["hb donor", "hb donor", "hb acceptor"]
    np.testing.assert_allclose(
        [row["direction"] for row in rows[:2]],
        [[1, 0, 0], [0, 1, 0]],
        rtol=0,
        atol=1e-12,
    )
    model = retain(expanded["inventory"], [1, 0])
    assert_retained_model(model, feature_index=0, atoms=[1, 0])
    assert model.metadata["omitted_feature_indices"] == [1, 2]

    payload = encode(expanded, parent)
    assert projection(payload.to_inventory(required_families=FAMILIES)) == projection(
        expanded["inventory"]
    )
    with pytest.raises(FeatureAssetError) as uncovered:
        payload.to_inventory(required_families=["aromatic ring"])
    assert uncovered.value.code == "PHMT-E334"
    with pytest.raises(ArgumentError, match="nonempty atom selection"):
        capture(source, [])


def test_public_nonidentity_map_retains_participant_and_geometry():
    source, _ = load_parent("water")
    permuted = msm.permute_atoms(source, [2, 0, 1], return_report=True)
    report = permuted["report"]
    assert report["source_to_output_atom_indices"].tolist() == [1, 2, 0]
    assert report["output_to_source_atom_indices"].tolist() == [2, 0, 1]
    target = permuted["molecular_system"]
    regional = capture(target, [2])
    assert regional["evaluation"]["coverage"]["hb donor"]["status"] == "evaluated_empty"
    expanded = capture(target, [0, 1, 2])
    model = retain(expanded["inventory"], [2, 1])
    assert_retained_model(model, feature_index=1, atoms=[2, 1])
    assert model.metadata["omitted_feature_indices"] == [0, 2]


def test_saved_native_hypothesis_and_inventory_replay_without_recognition(monkeypatch):
    def unexpected_recognition(*args, **kwargs):
        pytest.fail("A cold reader tried to recognize molecular features")

    monkeypatch.setattr(phmt.modeler, "capture_features", unexpected_recognition)
    monkeypatch.setattr(phmt.modeler.features, "get_features", unexpected_recognition)
    receipt = json.loads((EVIDENCE / "observation.json").read_text())
    for path, expected in receipt["artifacts"].items():
        assert identity(EVIDENCE / path) == expected
    with puw.context(standard_units=["pm", "ps", "radians"]):
        model = phmt.io.load_json(str(EVIDENCE / "hypothesis-H.json"))
        reader = FeatureInventoryPayload.from_bytes(
            (EVIDENCE / "inventory.json").read_bytes(), payload_profile=PROFILE
        )
        inv = reader.to_inventory(required_families=FAMILIES)
        assert_retained_model(model, feature_index=0, atoms=[1, 0])
        assert projection(inv) == receipt["expanded"]["inventory"]
        assert (
            reader.describe()["extraction_producer"]["capture_sha256"]
            == (receipt["expanded"]["capture_sha256"])
        )
        assert receipt["readback_attribution"]["uses"] == []
