"""Check admission and orientation of the common L99A site transformation."""

import unittest

import numpy as np
from molsysmt._private.smonitor import ArgumentError

from devtools.l99a_site_placement import place_site_relative
from pharmacophoremt import pyunitwizard as puw

_LANDMARKS = [[0, 0, 0], [2, 0, 0], [0, 3, 0], [0, 0, 4]]
_ROTATION = [[0, -1, 0], [0, 0, 1], [-1, 0, 0]]
_TARGET = [[1, 2, 3], [1, 2, 2.8], [0.7, 2, 3], [1, 2.4, 3]]
_SETTINGS = {
    "rotation": _ROTATION,
    "translation": puw.quantity([1, 2, 3], "nm"),
    "relative_landmarks": puw.quantity(_LANDMARKS, "angstrom"),
    "receptor_landmarks": puw.quantity(_TARGET, "nm"),
    "tolerance_nm": 1e-13,
}


class TestL99aSitePlacement(unittest.TestCase):
    def test_one_proper_transform_places_every_pose_and_preserves_source(self):
        source = [[[1.0, 2.0, 3.0]], [[-2.0, 4.0, 1.0]]]
        quantity = puw.quantity(source, "angstrom")
        placed, error = place_site_relative(quantity, **_SETTINGS)
        self.assertLessEqual(error, _SETTINGS["tolerance_nm"])
        np.testing.assert_allclose(
            puw.get_value(placed, to_unit="nm"),
            [[[0.8, 2.3, 2.9]], [[0.6, 2.1, 3.2]]],
            atol=1e-13,
            rtol=0,
        )
        np.testing.assert_array_equal(
            puw.get_value(quantity, to_unit="angstrom"), source
        )

    def test_rejects_reflection_and_pose_specific_transform(self):
        pose = puw.quantity([[[0.0, 0.0, 0.0]]], "nm")
        with self.assertRaisesRegex(ArgumentError, "determinant"):
            place_site_relative(pose, **(_SETTINGS | {"rotation": np.diag([-1, 1, 1])}))
        with self.assertRaisesRegex(ValueError, "one finite 3 × 3 rotation"):
            place_site_relative(
                pose, **(_SETTINGS | {"rotation": [_ROTATION, _ROTATION]})
            )
        with self.assertRaisesRegex(ValueError, "one finite length vector"):
            place_site_relative(
                pose,
                **(
                    _SETTINGS
                    | {"translation": puw.quantity([[1, 2, 3], [1, 2, 3]], "nm")}
                ),
            )

    def test_rejects_degenerate_or_misordered_landmarks(self):
        pose = puw.quantity([[[0.0, 0.0, 0.0]]], "nm")
        degenerate = puw.quantity(
            [[0, 0, 0], [2, 0, 0], [3, 0, 0], [4, 0, 0]], "angstrom"
        )
        with self.assertRaisesRegex(ValueError, "noncollinear"):
            place_site_relative(
                pose, **(_SETTINGS | {"relative_landmarks": degenerate})
            )
        swap = puw.quantity([_TARGET[index] for index in (1, 0, 2, 3)], "nm")
        with self.assertRaisesRegex(ValueError, "ordered receptor landmarks"):
            place_site_relative(pose, **(_SETTINGS | {"receptor_landmarks": swap}))
