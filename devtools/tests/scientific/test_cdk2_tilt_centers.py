"""Controls for the CDK2 translation diagnostic after the inspection freeze."""

from hashlib import sha256

import numpy as np
import pytest

from devtools import compare_cdk2_tilt_centers as centers


def test_centered_error_survives_projection_and_offset_direction_matters():
    # Identical centroid errors, with the ring pointing toward or away from the boundary.
    errors = np.full(3, 5.0)
    difference = np.tile([0.0, 0.0, 4.0], (3, 1))
    offsets = np.array([[0.0, 0.0, 1.5], [0.0, 0.0, -1.5], [0.0, 1.5, 0.0]])
    minimum = centers._minimum(errors, difference, offsets, 1.5)
    np.testing.assert_allclose(
        minimum, [5.0, np.sqrt(10.0), np.hypot(3.0, np.hypot(4.0, 1.5) - 1.5)]
    )
    np.testing.assert_allclose(
        centers._minimum(errors, difference, offsets, 4.0)[:2],
        [np.hypot(3.0, 1.5), 3.0],
    )


def test_any_rigid_translation_preserves_the_order_of_heavy_atom_mappings():
    xyz = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 1.0], [-1.0, -1.0, -1.0]])
    target = xyz[[1, 2, 0]] + [0.0, 0.0, 3.5]
    orders = [[0, 1, 2], [1, 2, 0]]

    def error(points):
        return min(
            np.linalg.norm(points[order] - target) / np.sqrt(len(target))
            for order in orders
        )

    result = centers._minimum(
        np.array([error(xyz)]),
        (target.mean(0) - xyz.mean(0))[None],
        np.zeros((1, 3)),
        1.5,
    )
    np.testing.assert_allclose(result, [error(xyz + [0.0, 0.0, 1.5])])
    np.testing.assert_allclose(result, [2.0])


def test_nonphysical_or_unpaired_inputs_fail_before_the_diagnostic(tmp_path):
    delta = np.array([[0.0, 0.0, 1.0]])
    with pytest.raises(ValueError, match="centroid displacement"):
        centers._minimum(np.array([0.8]), delta, delta, 1.5)
    for offsets in (delta * 2, delta * np.nan, delta[0]):
        with pytest.raises(ValueError, match="translation inputs"):
            centers._minimum(np.array([1.2]), delta, offsets, 1.5)
    readback = tmp_path / "readback"
    readback.mkdir()
    path = readback / "results.json"
    path.write_text('{"selection_sha256":"other"}')
    with pytest.raises(ValueError, match="Unpaired"):
        centers._diagnose(
            tmp_path, tmp_path, sha256(path.read_bytes()).hexdigest(), "expected"
        )


def test_separate_captures_keep_both_molsysmt_uses_and_only_one_rdkit_use():
    import json

    import ackredit

    with ackredit.session("Test paired attribution"):
        with ackredit.capture("readback") as first:
            centers.tilt._credit_alignment()
        with ackredit.capture("translation") as second:
            with ackredit.scope("devtools.compare_cdk2_tilt_centers"):
                centers.tilt._credit_molsysmt("structure.get_center")
    for capture, expected in (
        (first, {"CalcRMS", "structure.least_rmsd_fit"}),
        (second, {"structure.get_center"}),
    ):
        raw = capture.attribution.to_json()
        data = json.loads(raw)
        assert {u["context"]["operation"] for u in data["uses"]} == expected
        assert {i["id"] for i in data["items"]} == {u["item_id"] for u in data["uses"]}
        report = ackredit.Attribution.from_json(raw).report("bibtex")
        assert "MolSysMT" in report
        assert ("RDKit" in report) == ("CalcRMS" in expected)
