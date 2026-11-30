"""Controls for the per-arm native dispatch deadline."""

import unittest

from devtools.analyze_l99a_screen import analyze, load_protocol
from devtools.l99a_pose_dispatch import dispatch_poses


class TestL99aPoseDispatch(unittest.TestCase):
    def test_preserves_the_crossing_call_and_keeps_failed_and_missing_poses_distinct(
        self,
    ):
        members = [{"identity": "control", "label": "binder", "series": "control"}]
        poses = [object(), object(), object()]
        assignments = {"static": [0, 0, 0], "ensemble": [1, 0, 1]}
        calls = []
        now = 0
        outcomes = {
            ("static", 0): (28, {"status": "failed", "error": {"stage": "source"}}),
            ("ensemble", 0): (30, {"status": "not_matched"}),
            ("static", 1): (3, {"status": "matched"}),
        }

        def evaluate(arm, slot, pose, index):
            nonlocal now
            self.assertIs(pose, poses[index])
            self.assertEqual(slot, assignments[arm][index])
            calls.append((arm, index))
            elapsed, outcome = outcomes[arm, index]
            now += elapsed
            return outcome

        decisions, elapsed = dispatch_poses(
            poses, assignments, evaluate, wall_seconds=30, clock=lambda: now
        )
        self.assertEqual(calls, [("static", 0), ("ensemble", 0), ("static", 1)])
        self.assertEqual(elapsed, {"static": 31, "ensemble": 30})
        self.assertEqual(decisions["static"][0]["error"], {"stage": "source"})
        plan = {
            "static_query_slot": 0,
            "evaluations_per_compound_per_arm": len(poses),
            "compounds": [
                {"identity": "control", "ensemble_query_slots": assignments["ensemble"]}
            ],
        }
        protocol, _ = load_protocol()
        report = analyze(members, plan, {"control": decisions}, protocol["analysis"])
        static = report["compounds"][0]["arms"]["static"]
        ensemble = report["compounds"][0]["arms"]["ensemble"]
        self.assertEqual(static["hit_status"], "matched")
        self.assertEqual(static["failed_pose_structure_indices"], [0])
        self.assertEqual(static["missing_pose_structure_indices"], [2])
        self.assertEqual(static["ranking_score_bounds"], [1 / 3, 1])
        self.assertEqual(ensemble["hit_status"], "unresolved")
        self.assertEqual(ensemble["missing_pose_structure_indices"], [1, 2])
        self.assertEqual(report["ranking"]["scope"], "jointly_complete_secondary")

    def test_a_match_does_not_end_dispatch_and_each_compound_starts_fresh(self):
        poses = [object(), object()]
        assignments = {"static": [0, 0], "ensemble": [1, 0]}
        now = 0

        def evaluate(arm, slot, pose, index):
            nonlocal now
            now += 2
            return {"status": "matched"}

        for _ in range(2):
            decisions, elapsed = dispatch_poses(
                poses, assignments, evaluate, wall_seconds=30, clock=lambda: now
            )
            self.assertEqual(elapsed, {"static": 4, "ensemble": 4})
            for rows in decisions.values():
                self.assertEqual([row["pose_structure_index"] for row in rows], [0, 1])
