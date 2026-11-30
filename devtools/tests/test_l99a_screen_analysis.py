"""Analytical controls for the paired L99A screening report."""

import json
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from devtools.analyze_l99a_screen import _PROTOCOL, analyze, analyze_files
from devtools.plan_l99a_pose_queries import make_plan

_SETTINGS = json.loads(_PROTOCOL.read_bytes())["analysis"]


def _case():
    cases = {
        "p1": ("binder", "series-p", 2, 0),
        "p2": ("binder", "series-p", 2, 0),
        "p3": ("binder", "series-q", 0, 3),
        "n1": ("binding_not_detected", "series-n", 2, 1),
        "n2": ("binding_not_detected", "series-m", 0, 0),
    }
    members = []
    plan = {
        "evaluations_per_compound_per_arm": 4,
        "static_query_slot": 0,
        "compounds": [],
    }
    decisions = {}
    for identity, (label, series, static_matches, ensemble_matches) in cases.items():
        members.append({"identity": identity, "label": label, "series": series})
        ensemble_slots = [1, 0, 1, 0]
        plan["compounds"].append(
            {"identity": identity, "ensemble_query_slots": ensemble_slots}
        )
        decisions[identity] = {
            arm: [
                {
                    "pose_structure_index": index,
                    "query_slot": slot,
                    "status": "matched" if index < matches else "not_matched",
                }
                for index, slot in enumerate(slots)
            ]
            for arm, slots, matches in (
                ("static", [0] * 4, static_matches),
                ("ensemble", ensemble_slots, ensemble_matches),
            )
        }
    return members, plan, decisions


def _write_json(path, value):
    data = json.dumps(value).encode()
    path.write_bytes(data)
    return sha256(data).hexdigest()


class TestL99aScreenAnalysis(unittest.TestCase):
    def test_fractional_cutoff_and_shared_series(self):
        settings = _SETTINGS | {"bootstrap_draws": 96}
        members, plan, decisions = _case()
        report = analyze(members, plan, decisions, settings)
        ranking = report["ranking"]
        self.assertEqual(ranking["scope"], "full_cohort")
        metrics = ranking["metrics"]
        self.assertEqual(metrics["top_count"], 1)
        self.assertEqual(metrics["matched_false_positive_rate"], 0.10)
        static, ensemble = (metrics["arms"][key] for key in ("static", "ensemble"))
        self.assertEqual(static["cutoff"], {"matches": 2, "inclusion_probability": 0.2})
        self.assertEqual(
            ensemble["cutoff"], {"matches": 1, "inclusion_probability": 0.2}
        )
        self.assertEqual(
            static["expected_false_positives"], ensemble["expected_false_positives"]
        )
        self.assertAlmostEqual(static["expected_recovered_binders"], 0.4)
        self.assertAlmostEqual(static["expected_recovered_series"], 0.36)
        self.assertAlmostEqual(static["enrichment_factor"], 10 / 9)
        self.assertEqual(ensemble["expected_recovered_binders"], 1)
        self.assertEqual(
            ensemble["series_inclusion_probabilities"], {"series-p": 0, "series-q": 1}
        )
        self.assertAlmostEqual(ensemble["enrichment_factor"], 5 / 3)
        self.assertEqual(
            report["binary"]["compound_ids_by_discordance"]["binder"],
            {"static_only": ["p1", "p2"], "ensemble_only": ["p3"], "unresolved": []},
        )
        self.assertEqual(
            report, analyze(list(reversed(members)), plan, decisions, settings)
        )

    def test_matched_zero_rate_keeps_only_positive_score_bins_above_cutoff(self):
        members, plan, decisions = _case()
        decisions["n1"]["ensemble"][0]["status"] = "not_matched"
        report = analyze(members, plan, decisions, _SETTINGS | {"bootstrap_draws": 2})
        metrics = report["ranking"]["metrics"]
        self.assertEqual(metrics["matched_false_positive_rate"], 0)
        self.assertEqual(metrics["arms"]["static"]["expected_recovered_binders"], 0)
        self.assertEqual(metrics["arms"]["ensemble"]["expected_recovered_binders"], 1)

    def test_incomplete_ranks_keep_resolved_hits_and_full_binary_denominators(self):
        members, plan, decisions = _case()
        decisions["p1"]["static"] = decisions["p1"]["static"][:2]
        decisions["p1"]["static"][1]["status"] = "failed"
        del decisions["n2"]["static"]
        report = analyze(members, plan, decisions, _SETTINGS | {"bootstrap_draws": 2})
        rank = report["ranking"]
        self.assertEqual(rank["scope"], "jointly_complete_secondary")
        self.assertEqual(rank["omitted_compound_ids"], ["n2", "p1"])
        self.assertEqual(rank["label_counts"], {"binder": 2, "binding_not_detected": 1})
        binary = report["binary"]
        self.assertEqual(
            binary["arms"]["static"]["false_positive_rate"]["bounds"], [0.5, 1]
        )
        self.assertEqual(
            binary["compound_ids_by_discordance"]["binder"]["static_only"], ["p1", "p2"]
        )
        self.assertEqual(
            binary["compound_ids_by_discordance"]["binding_not_detected"]["unresolved"],
            ["n2"],
        )
        pose = next(row for row in report["compounds"] if row["identity"] == "p1")[
            "arms"
        ]["static"]
        self.assertEqual(pose["failed_pose_structure_indices"], [1])
        self.assertEqual(pose["missing_pose_structure_indices"], [2, 3])
        self.assertEqual(pose["ranking_score_bounds"], [0.25, 1])
        self.assertIsNone(pose["ranking_score"])

    def test_paired_bootstrap_samples_whole_series_and_counts_single_class_draws(self):
        members, plan, decisions = _case()
        for row in members:
            row["series"] = row["label"]
            rows = decisions[row["identity"]]
            for static, ensemble in zip(rows["static"], rows["ensemble"], strict=True):
                ensemble["status"] = static["status"]
        report = analyze(members, plan, decisions, _SETTINGS)
        uncertainty = report["ranking"]["uncertainty"]
        self.assertEqual(uncertainty["requested_draws"], 2000)
        self.assertEqual(
            uncertainty["usable_draws"] + uncertainty["draws_missing_an_assay_class"],
            2000,
        )
        self.assertGreater(uncertainty["draws_missing_an_assay_class"], 800)
        self.assertLess(uncertainty["draws_missing_an_assay_class"], 1200)
        self.assertEqual(
            uncertainty["intervals"],
            {"enrichment_factor": [0, 0], "binder_recovery_at_matched_rate": [0, 0]},
        )

    def test_file_binding_checks_cohort_and_schedule_and_keeps_unattempted_members(
        self,
    ):
        protocol_data = _PROTOCOL.read_bytes()
        protocol = json.loads(protocol_data)
        member = next(
            row for row in protocol["compounds"] if row["partition"] == "candidate_test"
        )
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            cohort, plan, ledger = (
                root / f"{name}.json" for name in ("cohort", "plan", "ledger")
            )
            plan_digest = _write_json(plan, make_plan(4))
            cohort_digest = _write_json(
                cohort,
                {
                    "protocol_sha256": sha256(protocol_data).hexdigest(),
                    "plan_sha256": plan_digest,
                    "compound_ids": [member["identity"]],
                },
            )
            ledger_digest = _write_json(
                ledger, {"cohort_sha256": cohort_digest, "compounds": {}}
            )
            report = analyze_files(cohort, plan, ledger)
            self.assertEqual(report["decisions_sha256"], ledger_digest)
            self.assertEqual(report["plan_sha256"], plan_digest)
            self.assertIsNone(report["ranking"]["metrics"])
            self.assertEqual(
                report["compounds"][0]["arms"]["ensemble"][
                    "missing_pose_structure_indices"
                ],
                list(range(96)),
            )
            decision = {"pose_structure_index": 0, "status": "matched", "query_slot": 3}
            _write_json(
                ledger,
                {
                    "cohort_sha256": cohort_digest,
                    "compounds": {member["identity"]: {"static": [decision]}},
                },
            )
            with self.assertRaisesRegex(ValueError, "unique planned pose and query"):
                analyze_files(cohort, plan, ledger)
            with plan.open("a", encoding="utf-8") as stream:
                stream.write("\n")
            with self.assertRaisesRegex(ValueError, "exact equal-budget plan"):
                analyze_files(cohort, plan, ledger)
            with cohort.open("a", encoding="utf-8") as stream:
                stream.write("\n")
            with self.assertRaisesRegex(ValueError, "exact cohort"):
                analyze_files(cohort, plan, ledger)
