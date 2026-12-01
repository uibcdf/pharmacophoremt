"""Controls for equal-budget assignment and native outcome aggregation."""

import json
import unittest
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from devtools.plan_l99a_pose_queries import make_plan, summarize_decisions


class TestL99aPoseQueryPlan(unittest.TestCase):
    def test_receipt_binding_and_preparation_failures(self):
        repo = Path(__file__).resolve().parents[2]
        source = (
            repo
            / "devguide/evidence/receptor_ensemble_l99a_candidate_poses_20261129.json"
        )
        receipt = json.loads(source.read_bytes())
        receipt["compounds"] = receipt["compounds"][:2]
        with TemporaryDirectory() as temporary:
            path = Path(temporary) / "receipt.json"

            def plan(contents):
                data = json.dumps(contents).encode()
                path.write_bytes(data)
                digest = sha256(data).hexdigest()
                return make_plan(6, pose_receipt=path, pose_receipt_sha256=digest)

            planned = plan(receipt)
            self.assertEqual(
                planned["pose_receipt_sha256"], sha256(path.read_bytes()).hexdigest()
            )
            self.assertEqual(planned["evaluations_per_arm"], 192)
            for row in planned["compounds"]:
                self.assertEqual(
                    Counter(row["ensemble_query_slots"]),
                    {slot: 16 for slot in range(6)},
                )

            with self.assertRaisesRegex(ValueError, "SHA-256"):
                make_plan(6, pose_receipt=path, pose_receipt_sha256="0" * 64)
            with self.assertRaisesRegex(ValueError, "Repeated"):
                plan({**receipt, "compounds": [receipt["compounds"][0]] * 2})
            failed = {
                **receipt["compounds"][0],
                "status": "embedding_failed",
                "pose_count": 0,
            }
            with self.assertRaisesRegex(ValueError, "Missing prepared placements"):
                plan({**receipt, "compounds": [failed]})

    def test_four_slots_share_each_conformer_and_the_origin_poses(self):
        plan = make_plan(4)
        self.assertEqual(plan["evaluations_per_compound_per_arm"], 96)
        self.assertEqual(plan["evaluations_per_arm"], 3264)
        self.assertEqual(plan, make_plan(4))
        self.assertEqual(plan["static_query_slot"], 0)
        for row in plan["compounds"]:
            slots = row["ensemble_query_slots"]
            self.assertEqual(Counter(slots), {slot: 24 for slot in range(4)})
            self.assertEqual(set(slots[:4]), set(range(4)))
            for conformer in range(4):
                self.assertEqual(
                    Counter(slots[conformer::4]), {slot: 6 for slot in range(4)}
                )

    def test_uneven_budgets_are_balanced_and_use_every_slot(self):
        for size in (1, 3, 5, 7, 24, 31, 96):
            with self.subTest(size=size):
                for row in make_plan(size)["compounds"]:
                    assignments = row["ensemble_query_slots"]
                    slots = Counter(assignments)
                    self.assertEqual(len(slots), size)
                    self.assertLessEqual(max(slots.values()) - min(slots.values()), 1)
                    for conformer in range(4):
                        group = Counter(assignments[conformer::4])
                        counts = [group[slot] for slot in range(size)]
                        self.assertLessEqual(max(counts) - min(counts), 1)
        for invalid in (0, 97, True):
            with self.assertRaises(ValueError):
                make_plan(invalid)

    def test_failed_and_missing_poses_have_uncertainty_bounds(self):
        matched = {"pose_structure_index": 0, "query_slot": 1, "status": "matched"}
        failed = {"pose_structure_index": 1, "query_slot": 0, "status": "failed"}
        result = summarize_decisions([1, 0, 1, 0], [failed, matched])
        self.assertEqual(result["hit_status"], "matched")
        self.assertIsNone(result["ranking_score"])
        self.assertEqual(result["ranking_score_bounds"], [0.25, 1.0])
        self.assertEqual(result["failed_pose_structure_indices"], [1])
        self.assertEqual(result["missing_pose_structure_indices"], [2, 3])
        self.assertEqual(result["supporting_query_slots"], [1])
        self.assertEqual(summarize_decisions([0], [])["hit_status"], "unresolved")
        with self.assertRaises(ValueError):
            summarize_decisions([1, 0], [matched, matched])
        with self.assertRaises(ValueError):
            summarize_decisions([0], [matched])

    def test_whole_query_decisions_preserve_the_steric_veto(self):
        repo = Path(__file__).resolve().parents[2]
        path = repo / "devguide/evidence/receptor_ensemble_181l_receiving_20261129.json"
        diagnostic = json.loads(path.read_bytes())["native_pose_rechecks"]
        expected = {"static": [0, 0], "ensemble": [1, 2]}
        results = {}
        for arm, assignments in expected.items():
            decisions = [
                {
                    "pose_structure_index": index,
                    "query_slot": slot,
                    **diagnostic[identity]["decisions"][slot],
                }
                for index, (identity, slot) in enumerate(
                    zip(("39", "242"), assignments, strict=True)
                )
            ]
            veto = [row for row in decisions if row["status"] == "not_matched"]
            self.assertEqual(len(veto), 1)
            self.assertEqual(veto[0]["fit_value"], 1.0)
            self.assertGreater(veto[0]["clash_count"], 0)
            results[arm] = summarize_decisions(assignments, decisions)
        self.assertEqual(results["static"]["matched_pose_structure_indices"], [0])
        self.assertEqual(results["ensemble"]["matched_pose_structure_indices"], [1])
        self.assertEqual(
            [result["ranking_score"] for result in results.values()], [0.5, 0.5]
        )
        closed = [{"pose_structure_index": 0, "query_slot": 0, "status": "not_matched"}]
        self.assertEqual(summarize_decisions([0], closed)["ranking_score"], 0.0)
