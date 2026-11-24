"""Reproduce the finite regional receptor handoff for BindingMT Case H."""

import argparse
import json
from pathlib import Path

import molsysmt as msm

import pharmacophoremt as phmt
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._pyunitwizard import STANDARD_UNITS
from pharmacophoremt_features import FeatureInventoryPayload
from phmt_test_support.feature_snapshot_case import identity, load_parent, projection

FAMILIES = ["hb donor", "hb acceptor"]
PROFILE = "native-classical-v1"
SOURCE_REGION = [1]
SOURCE_CONTEXT = [0, 1, 2]
SOURCE_DONOR = [1, 0]
NEW_TO_OLD = [2, 0, 1]


def capture(source, selection, frame=0, state=0):
    return phmt.modeler.capture_features(
        source,
        selection=selection,
        structure_index=frame,
        chemical_state=state,
        features=FAMILIES,
    )


def retain(inventory, donor):
    (index,) = (
        i
        for i, feature in enumerate(inventory["features"])
        if feature["kind"] == "hb donor" and feature["atom_indices"] == donor
    )
    return phmt.modeler.from_receptor_projections(
        inventory,
        projection_specs=[
            {
                "feature_index": index,
                "label": "place a complementary acceptor along the retained O-H",
                "projection_direction": inventory["features"][index]["direction"],
                "distance": puw.quantity(0.28, "nm"),
            }
        ],
        radius=puw.quantity(0.02, "nm"),
        name="BindingSite Case H: one complementary acceptor",
    )


def encode(expanded, input_identity):
    parent = {
        key: input_identity[key]
        for key in (
            "source_key",
            "occurrence_key",
            "artifact_sha256",
            "artifact_bytes",
            "n_atoms",
            "preparation",
        )
    }
    parent["mapping_policy"] = "caller-declared-local-atom-axis@1"
    return FeatureInventoryPayload.from_capture(
        expanded, parent=parent, payload_profile=PROFILE
    )


def _write_json(path, record):
    path.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")


def _observation(observation):
    return {
        "evaluation": observation["evaluation"],
        "inventory": projection(observation["inventory"]),
        "capture_sha256": observation["capture_sha256"],
        "producer": observation["producer"],
    }


def _project_region(output, source, input_identity):
    # BindingMT is needed only to reproduce its existing regional declaration.
    import bindingmt as bmt

    site = bmt.BindingSite.from_atoms(
        source={
            "owner": "pharmacophoremt",
            "id": "feature-snapshot:water",
            "revision": input_identity["artifact_sha256"],
        },
        atom_indices=SOURCE_REGION,
        structure_indices=[0],
    )
    site.save(str(output / "site-S0.json"))
    common = dict(view="membership", structure_index=0, chemical_state=0)
    original = site.resolve_region(source, **common)
    permuted = msm.permute_atoms(source, NEW_TO_OLD, return_report=True)
    target = permuted["molecular_system"]
    mapped_options = dict(
        target=target,
        atom_map=permuted["report"],
        structure_correspondence=[0],
        **common,
    )
    mapped = site.resolve_region(source, **mapped_options)
    refusals = {}
    for key, changes in (
        ("missing_atom_map", {"atom_map": None}),
        ("out_of_range_target_structure", {"target_structure_index": 1}),
        ("conflicting_chemical_state", {"chemical_state": 1}),
    ):
        try:
            site.resolve_region(source, **(mapped_options | changes))
        except bmt.exceptions.ArgumentError as error:
            refusals[key] = {"code": error.code, "message": str(error)}
        else:
            raise AssertionError(f"Expected BindingSite to refuse {key}")
    _write_json(output / "region-source.json", dict(original))
    _write_json(output / "region-mapped.json", dict(mapped))
    return (
        original["projection"],
        mapped["projection"],
        target,
        permuted["report"],
        refusals,
    )


def main():
    import ackredit as ack

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for case observations")
    output = parser.parse_args().output
    output.mkdir()

    with puw.context(
        default_form="pint", default_parser="pint", standard_units=STANDARD_UNITS
    ):
        with ack.capture("binding-site-case-h") as attribution:
            source, input_identity = load_parent("water")
            original, mapped, target, atom_map, refusals = _project_region(
                output, source, input_identity
            )
            axes = original["axes"]
            frame, state = axes["target_structure_index"], axes["chemical_state_index"]
            regional = capture(
                source, original["exported_target_atom_indices"], frame, state
            )
            expanded = capture(source, SOURCE_CONTEXT, frame, state)
            model = retain(expanded["inventory"], SOURCE_DONOR)
            payload = encode(expanded, input_identity)
            hypothesis_path = output / "hypothesis-H.json"
            phmt.io.to_json(model, str(hypothesis_path))
            (output / "inventory.json").write_bytes(payload.to_bytes())
            mapped_axes = mapped["axes"]
            old_to_new = atom_map["source_to_output_atom_indices"]
            mapped_capture = capture(
                target,
                sorted(int(old_to_new[i]) for i in SOURCE_CONTEXT),
                mapped_axes["target_structure_index"],
                mapped_axes["chemical_state_index"],
            )
            mapped_model = retain(
                mapped_capture["inventory"], [int(old_to_new[i]) for i in SOURCE_DONOR]
            )
        with ack.capture("binding-site-case-h-readback") as readback:
            restored_model = phmt.io.load_json(str(hypothesis_path))
            restored_inventory = FeatureInventoryPayload.from_bytes(
                (output / "inventory.json").read_bytes(), payload_profile=PROFILE
            ).to_inventory(required_families=FAMILIES)
        assert projection(restored_inventory) == projection(expanded["inventory"])
        assert restored_model.metadata == model.metadata
        receipt = {
            "input": input_identity,
            "unit_policy": {
                "default_form": "pint",
                "default_parser": "pint",
                "standard_units": STANDARD_UNITS,
            },
            "artifacts": {
                path.name: identity(path) for path in sorted(output.iterdir())
            },
            "regional": _observation(regional),
            "expanded": _observation(expanded),
            "mapped": _observation(mapped_capture),
            "region_refusals": refusals,
            "mapped_retained_sites": mapped_model.metadata["sites"],
            "mapped_omitted_feature_indices": mapped_model.metadata[
                "omitted_feature_indices"
            ],
            "attribution": attribution.attribution.to_dict(),
            "readback_attribution": readback.attribution.to_dict(),
        }
        _write_json(output / "observation.json", receipt)


if __name__ == "__main__":
    main()
