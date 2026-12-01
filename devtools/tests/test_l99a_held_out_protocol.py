"""Controls for the L99A protocol's assay-independent series split."""

import json
import unittest
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from rdkit import Chem

from devtools.plan_l99a_held_out import (
    CONFIRMATORY_PANEL_SCHEMA,
    _partition,
    load_confirmatory_panel,
    series_key,
)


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

    def test_confirmatory_panel_refuses_unreviewed_or_reused_members(self):
        def entry(identity, smiles, label):
            return {
                "identity": identity,
                "smiles": smiles,
                "inchikey": Chem.MolToInchiKey(Chem.MolFromSmiles(smiles)),
                "label": label,
                "evidence": {
                    "source": "fixture:analytical",
                    "locator": identity,
                    "experimental_context": "synthetic label for testing input handling",
                },
            }

        binder = entry("fixture:binder", "C1CC1", "binder")
        nondetection = entry("fixture:nondetection", "C1CCC1", "binding_not_detected")
        prior = {
            "compounds": [
                {
                    "identity": "prior:compound",
                    "inchikey": "UHOVQNZJYSORNB-UHFFFAOYSA-N",
                    "series": series_key("c1ccccc1"),
                }
            ],
            "geometry_controls": [
                {"identity": "prior:control", "series": series_key("c1ccncc1")}
            ],
        }
        panel = {
            "schema": CONFIRMATORY_PANEL_SCHEMA,
            "compounds": [binder, nondetection],
        }
        with TemporaryDirectory() as temporary:
            path = Path(temporary) / "panel.json"

            def receive(contents):
                data = json.dumps(contents).encode()
                path.write_bytes(data)
                return load_confirmatory_panel(path, sha256(data).hexdigest(), prior)

            rows = receive(panel)
            self.assertEqual(
                [row["identity"] for row in rows],
                ["fixture:binder", "fixture:nondetection"],
            )
            self.assertEqual(rows[1]["series"], series_key(nondetection["smiles"]))
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                load_confirmatory_panel(path, "0" * 64, prior)

            for changes, expected in (
                ({"label": "provisional"}, "reviewed assay label"),
                ({"evidence": {}}, "experimental context"),
                ({"inchikey": binder["inchikey"]}, "disagree"),
                ({"identity": binder["identity"]}, "Repeated"),
                ({"identity": "prior:control"}, "previously used"),
            ):
                with self.subTest(changes=changes):
                    modified = deepcopy(panel)
                    modified["compounds"][1].update(changes)
                    with self.assertRaisesRegex(ValueError, expected):
                        receive(modified)

            for smiles, expected in (
                (binder["smiles"], "Repeated"),
                ("c1ccccc1", "previously used"),
                ("Cc1ccncc1", "series was used previously"),
            ):
                with self.subTest(smiles=smiles):
                    modified = deepcopy(panel)
                    modified["compounds"][1] = entry(
                        "fixture:nondetection", smiles, "binding_not_detected"
                    )
                    with self.assertRaisesRegex(ValueError, expected):
                        receive(modified)

            with self.assertRaisesRegex(ValueError, "both reviewed assay labels"):
                receive({**panel, "compounds": [binder]})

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
