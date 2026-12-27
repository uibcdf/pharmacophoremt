"""Controls for the post-readback CDK2 conformer diagnostic."""

import numpy as np
import pytest
from rdkit import Chem

from devtools import compare_cdk2_conformers as study
from pharmacophoremt import pyunitwizard as puw


def _bases():
    return np.random.default_rng(194).normal(size=(4, 6, 3))


def test_proper_motion_and_reflection_under_alternate_units():
    x = _bases()[0]
    examples = np.stack([x + 10, x * [-1, -1, 1], x * [-1, 1, 1]])
    before = examples.copy()
    with puw.context(standard_units=["pm", "fs"]):
        errors = study._fit_errors(examples, x)
    np.testing.assert_allclose(errors[:2], 0.0, atol=1e-10, rtol=0)
    assert errors[2] > 0.1
    np.testing.assert_array_equal(examples, before)


def test_graph_symmetry_exchanges_ends_but_keeps_distinct_atoms():
    bases = _bases()
    target = bases[0, ::-1]
    maps, errors = study._bounds(Chem.MolFromSmiles("CCCCCC"), bases, target)
    assert len(maps) == 2
    assert errors[0].min() < 1e-10 and errors[0].max() > 0.1
    maps, errors = study._bounds(Chem.MolFromSmiles("CCCCCO"), bases, target)
    assert len(maps) == 1 and errors[0, 0] > 0.1
    with pytest.raises(ValueError, match="Incomplete reference"):
        study._bounds(Chem.MolFromSmiles("CCCCCO"), bases, target[:-1])


def test_repeats_keep_their_position_and_changes_stop_the_check():
    bases = _bases()
    states = np.tile(bases, (5, 24, 1, 1))
    states[1:, :, :, :] += np.arange(96)[None, :, None, None]
    result = study._check_assignment(bases, states)
    assert study.prior._read_length(result, "rmsd") < 1e-10
    with pytest.raises(ValueError, match="Incomplete"):
        study._check_assignment(bases, states[:, :-1])
    states[2, 19] = bases[0]
    with pytest.raises(ValueError, match="internal geometry"):
        study._check_assignment(bases, states)


def test_best_placement_and_cutoff_use_original_indices_and_errors():
    errors = np.full(96, 4.0)
    errors[[4, 8, 17, 95]] = [2.0, 2.0, 2.000001, 1.2]
    with puw.context(standard_units=["pm", "fs"]):
        row = {"rmsds": study.cdk._record(errors, "rmsd")}
        report = study._observed(row, np.array([2.0, 1.5, 2.8, 0.3]))
        assert report["hits"] == [2, 0, 0, 1]
        assert report["best_indices"] == [4, 17, 2, 95]
        np.testing.assert_allclose(
            study.prior._read_length(report["best"], "rmsd"),
            [2.0, 2.000001, 4.0, 1.2],
        )


def test_reject_violated_bound_and_truncated_pose_errors():
    bounds = np.array([0.5, 0.7, 1.1, 0.8])
    row = {"rmsds": study.cdk._record(np.ones(96), "rmsd")}
    with pytest.raises(ValueError, match="smaller"):
        study._observed(row, bounds)
    row = {"rmsds": study.cdk._record(np.ones(95), "rmsd")}
    with pytest.raises(ValueError, match="Incomplete"):
        study._observed(row, bounds)


def test_changed_archive_stops_before_any_molecular_read(tmp_path):
    (tmp_path / "SHA256SUMS").write_bytes(b"")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._diagnose(tmp_path)
