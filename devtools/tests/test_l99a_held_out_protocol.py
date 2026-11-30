"""Controls for the L99A protocol's assay-independent series split."""

import unittest

from devtools.plan_l99a_held_out import _partition, series_key


class TestL99aHeldOutProtocol(unittest.TestCase):
    def test_series_keeps_stereoisomers_and_pterin_tautomers_together(self):
        self.assertEqual(series_key("C[C@H](O)F"), series_key("C[C@@H](O)F"))
        self.assertEqual(
            series_key("Nc1nc2nccnc2c(=O)[nH]1"),
            series_key("Nc1nc2nccnc2c(O)n1"),
        )
        self.assertNotEqual(series_key("CCO"), series_key("CCCO"))
        with self.assertRaises(ValueError):
            series_key("CCO.O")

    def test_control_membership_reserves_the_series_regardless_of_assay_label(self):
        compounds = [
            {
                "identity": identity,
                "inchikey": identity,
                "smiles": smiles,
                "label": label,
                "evidence": "analytical control",
            }
            for identity, smiles, label in (
                ("substituted binder", "Cc1ccccc1", "binder"),
                ("substituted nondetection", "N#Cc1ccccc1", "binding_not_detected"),
                ("heterocycle", "c1ccncc1", "binder"),
            )
        ]
        panel, controls = _partition(compounds, {"benzene": "c1ccccc1"})
        self.assertEqual(
            controls, [{"identity": "benzene", "series": "scaffold:c1ccccc1"}]
        )
        self.assertEqual(
            [(row["partition"], row["matching_controls"]) for row in panel],
            [
                ("candidate_test", []),
                ("development", ["benzene"]),
                ("development", ["benzene"]),
            ],
        )
