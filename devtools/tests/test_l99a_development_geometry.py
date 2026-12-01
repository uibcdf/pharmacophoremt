"""Verify the numerical and decision boundaries for the envelope trial."""

import unittest
from itertools import product
from unittest.mock import patch

import numpy as np
from scipy.spatial import ConvexHull

from devtools.evaluate_l99a_development_geometry import (
    _development_result,
    _dispatch_envelope,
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

    def test_paired_dispatch_uses_the_assigned_envelope_and_keeps_native_failures(self):
        cube_points = np.array(list(product((-1, 1), repeat=3)))
        hulls = [
            ConvexHull(cube_points).equations,
            ConvexHull(cube_points + [1, 0, 0]).equations,
        ]
        coordinates = np.array([[[1.2, 0, 0]], [[0, 0, 0]]])
        plan = {"evaluations_per_compound_per_arm": 2, "static_query_slot": 0}
        schedule = {"ensemble_query_slots": [1, 0]}
        with (
            patch("devtools.evaluate_l99a_development_geometry.msm.extract"),
            patch("devtools.evaluate_l99a_development_geometry._evaluate") as native,
        ):
            native.side_effect = [
                {"status": status}
                for status in ("matched", "matched", "failed", "failed")
            ]
            rows, _ = _dispatch_envelope(
                object(),
                coordinates,
                plan,
                schedule,
                ["static query", "second query"],
                hulls,
                wall_seconds=30,
            )
        self.assertEqual(native.call_count, 4)
        self.assertEqual(rows["static"][0]["status"], "matched")
        self.assertEqual(rows["static"][0]["envelope_status"], "not_matched")
        self.assertEqual(rows["ensemble"][0]["envelope_status"], "matched")
        self.assertGreater(rows["static"][0]["max_face_offset_nm"], 0)
        self.assertLess(rows["ensemble"][0]["max_face_offset_nm"], 0)
        for arm in ("static", "ensemble"):
            self.assertEqual(rows[arm][1]["envelope_status"], "failed")
            self.assertNotIn("max_face_offset_nm", rows[arm][1])
