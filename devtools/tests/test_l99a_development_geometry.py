"""Verify the numerical and decision boundaries for the envelope trial."""

import unittest
from itertools import product

import numpy as np
from scipy.spatial import ConvexHull

from devtools.evaluate_l99a_development_geometry import (
    _development_result,
    _face_offsets_nm,
    _inside_envelope,
)


class TestL99aDevelopmentGeometry(unittest.TestCase):
    def test_all_heavy_centers_are_subject_to_the_face_boundary(self):
        cube = ConvexHull(list(product((-1, 1), repeat=3))).equations
        offsets = _face_offsets_nm(np.array([[0, 0, 0], [1, 1, 1], [0, -1.2, 0]]), cube)
        np.testing.assert_allclose(offsets, [-1, 0, 0.2], atol=1e-14, rtol=0)
        self.assertTrue(_inside_envelope(offsets[:2].max()))
        self.assertFalse(_inside_envelope(offsets.max()))

    def test_development_gate_preserves_individual_binders_in_both_arms(self):
        members = [
            {"identity": "binder", "label": "binder", "series": "one"},
            {"identity": "negative", "label": "binding_not_detected", "series": "two"},
        ]
        plan = {
            "static_query_slot": 0,
            "evaluations_per_compound_per_arm": 1,
            "compounds": [
                {"identity": member["identity"], "ensemble_query_slots": [0]}
                for member in members
            ],
        }
        match = {
            "pose_structure_index": 0,
            "query_slot": 0,
            "status": "matched",
            "envelope_status": "matched",
        }
        rejected = match | {"envelope_status": "not_matched"}
        paired = {
            "binder": {"static": [match], "ensemble": [match]},
            "negative": {"static": [match], "ensemble": [rejected]},
        }
        self.assertTrue(
            _development_result(members, plan, paired)["passes_development_gate"]
        )
        paired["binder"]["ensemble"] = [rejected]
        report = _development_result(members, plan, paired)
        self.assertFalse(report["passes_development_gate"])
        self.assertEqual(
            report["lost_baseline_binders"], {"static": [], "ensemble": ["binder"]}
        )
