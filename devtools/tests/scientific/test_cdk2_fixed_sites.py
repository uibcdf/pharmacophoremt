"""Controls for the optional-site CDK2 comparison, independent of the archive."""

from types import SimpleNamespace

import numpy as np
import pytest

from devtools import compare_cdk2_fixed_sites as study
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site.shape import Disk


def test_arg_permutation_is_local_and_complete():
    atoms = [(0, "NH1"), (0, "NH2"), (1, "NH1"), (1, "NH2")]
    assert study._map_template(["ARG", "other"], atoms, atoms) == [
        [0, 1],
        [1, 0],
        [2, 2],
        [3, 3],
    ]
    for bad in (atoms[:-1], [atoms[1], *atoms[1:]]):
        with pytest.raises(ValueError, match="atom map"):
            study._map_template(["ARG", "other"], bad, atoms)


def _ring(i, x, degrees):
    theta = np.deg2rad(degrees)
    return {
        "atom_indices": [i],
        "center": puw.quantity([x, 0, 0], "angstrom"),
        "normal": puw.quantity([np.sin(theta), 0, np.cos(theta)], "dimensionless"),
    }


def test_both_errors_must_come_from_the_same_ring_and_either_normal_sign():
    criteria = {
        "angle_comparison_cosine_slack": 1e-15,
        "position_comparison_relative_slack": 1e-15,
    }
    with puw.context(standard_units=["pm", "fs"]):
        disk = Disk(
            center=puw.quantity([0, 0, 0], "angstrom"),
            normal=[0, 0, 1],
            radius=puw.quantity(4.0, "angstrom"),
        )
        records = study._ring_errors(
            [
                _ring(1, 0, 27),
                _ring(2, 2, 180),
                _ring(3, 4, 30),
                _ring(4, 4.01, 0),
                _ring(5, 0, 31),
            ],
            disk,
            criteria,
        )
        assert [r["atom_indices"] for r in records] == [[1], [2], [3]]
        assert [r["error"] for r in records] == pytest.approx([0.9, 0.5, 1])
        for field, unit, expected in [
            ("distance", "nm", 0.2),
            ("angle", "degree", 0.0),
        ]:
            q = puw.QuantityRecord.from_dict(records[1][field]).to_quantity(
                field=field, unit=unit
            )
            assert puw.get_value(q, to_unit=unit) == pytest.approx(expected)
        with pytest.raises(ValueError, match="disk match"):
            study._ring_errors([_ring(0, 0, 40)], disk, criteria)
        with pytest.raises(ValueError, match="Invalid aromatic"):
            study._ring_errors([_ring(0, np.nan, 0)], disk, criteria)


def _pose(i, error, position=(), directed=()):
    return {
        "structure_index": i,
        "ring_error": error,
        "support": {"position": position, "directed": directed},
    }


def test_complete_matches_do_not_gain_extra_credit_for_two_directions():
    rows = [
        _pose(7, 0.3, [1], [1]),
        _pose(1, 0.3, [0, 1], [0, 1]),
        _pose(2, 0.1, [0]),
        _pose(5, 0),
    ]
    orders = study._orders([7, 2, 1, 5], rows)
    assert orders["contacts"] == [7, 2, 1, 5]
    assert orders["disk"] == orders["file"] == [1, 2, 5, 7]
    assert orders["geometry"] == [5, 2, 1, 7]
    assert orders["position"] == [2, 1, 7, 5]
    assert orders["directed"] == [1, 7, 5, 2]
    assert study._orders([7, 2, 1, 5], list(reversed(rows))) == orders


def test_no_donor_is_valid_but_missing_or_duplicate_evidence_is_not():
    poses = [_pose(1, 0.5), _pose(5, 0.3)]
    orders = study._orders([1, 5], poses)
    assert orders["position"] == orders["directed"] == orders["geometry"] == [5, 1]
    for bad in (poses[:-1], poses + poses, [_pose(1, np.nan), poses[1]]):
        with pytest.raises(ValueError, match="evidence"):
            study._orders([1, 5], bad)


def test_an_optional_site_cannot_replace_the_disk():
    evaluator = SimpleNamespace(
        evaluate=lambda *args, **kwargs: {
            "status": "matched",
            "fit_value": 0.5,
            "assignments": [{"site_index": 1}],
        }
    )
    with pytest.raises(ValueError, match="optional-site"):
        study._evaluate(None, 0, None, {"position": [evaluator]}, [])
