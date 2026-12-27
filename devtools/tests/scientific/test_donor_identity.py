"""Controls for the donor identity diagnostic. No molecular archive required."""

from itertools import permutations

import numpy as np
import pytest

from devtools import compare_donor_identity as study
from pharmacophoremt import pyunitwizard as puw


def test_only_the_two_contact_group_is_split():
    # Veto, empty, one-sided, vetoed secondary, disjoint and two shared cases.
    a = [-1, 0, 0, 1, 1, 2, 3]
    b = [2, 0, 1, -1, 2, 2, 1]
    for order in permutations(range(7)):
        each, same, different = study._orders(
            [a[i] for i in order], [b[i] for i in order]
        )
        eligible = [i for i in order if i]
        assert [order[i] for i in each] == sorted(
            eligible, key=[None, 2, 1, 1, 0, 0, 0].__getitem__
        )
        assert [order[i] for i in same] == sorted(
            eligible, key=[None, 3, 2, 2, 1, 0, 0].__getitem__
        )
        assert [order[i] for i in different] == [4]


def test_disjoint_contact_can_change_order_without_changing_membership():
    each, same, different = study._orders([1, 1, 1, 2], [2, 0, 1, 2])
    assert different == [0]
    assert each == [0, 2, 3, 1] and same == [2, 3, 0, 1]
    assert study._orders([-1], [1]) == ([], [], [])
    with pytest.raises(ValueError):
        study._orders([1, 2], [1])


def test_heavy_atom_veto_and_inclusive_donor_window(monkeypatch):
    monkeypatch.setattr(study, "_TURNS", 1)
    monkeypatch.setattr(study, "_N", 3)
    xyz = np.zeros((1, 3, 3, 3))
    xyz[0, :, :, 0] = [[2.5, 3.5, 1.2], [2.4999, 3.5001, 1.2], [3.0, 3.0, 1.1999]]
    masks, _ = study._masks(xyz, [0, 1, 2], [0, 1], np.zeros((1, 3)), 0)
    assert masks == [[3, 0, -1]]
    assert [study._indices(m, [4, 8]) for m in masks[0]] == [[4, 8], [], None]
    with pytest.raises(ValueError, match="Incomplete"):
        study._masks(xyz[:, :2], [0, 1, 2], [0, 1], np.zeros((1, 3)), 0)


def test_whole_file_rotation_with_nondefault_units():
    xyz = np.array([[[2.0, 0.0, 0.0]], [[1.0, 0.0, 1.0]]])
    turns = np.stack(
        [np.eye(3), [[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]], np.eye(3)]
    )
    with puw.context(standard_units=["pm", "fs"]):
        result = study._rotate(
            xyz, puw.quantity(np.array([0.1, 0.0, 0.0]), "nm"), turns
        )
    np.testing.assert_allclose(result[0], xyz, atol=1e-12)
    np.testing.assert_allclose(
        result[1], [[[1.0, 1.0, 0.0]], [[1.0, 0.0, 1.0]]], atol=1e-12
    )


def test_no_padding_and_inclusive_recovery():
    summary = study._recover(
        [[], [1, 0], [0]], np.array([[0.0, 0.0], [2.0, 2.0001], [2.0, 4.0]])
    )
    assert summary == {
        "first_recovery_rank": [None, 2, 1],
        "one": [0, 0, 1],
        "five": [0, 1, 1],
    }


def test_digest_guard_before_reference_access(tmp_path):
    wrong = tmp_path / "orders.json"
    wrong.write_text("{}")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._readback(tmp_path / "missing", wrong, "0" * 64)
