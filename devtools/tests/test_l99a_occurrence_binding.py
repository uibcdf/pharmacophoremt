"""Check reference identity for shared and separately saved receptors."""

import unittest

from devtools.run_l99a_screen import _check_slot_identity


class TestL99aOccurrenceBinding(unittest.TestCase):
    def test_separate_files_can_share_local_indices(self):
        rows = [
            {"structure_index": 0, "receptor_occurrence": {"id": "reference"}},
            {"structure_index": 0, "receptor_occurrence": {"id": "sample"}},
        ]
        _check_slot_identity({"reference_occurrence_id": "reference"}, rows, 0)
        with self.assertRaisesRegex(ValueError, "must bind the reference occurrence"):
            _check_slot_identity({"reference_occurrence_id": "sample"}, rows, 0)
        with self.assertRaisesRegex(ValueError, "distinct receptor occurrence"):
            _check_slot_identity(
                {"reference_occurrence_id": "reference"}, rows[:1] * 2, 0
            )

    def test_shared_system_retains_structure_index_identity(self):
        rows = [{"structure_index": 0}, {"structure_index": 1}]
        _check_slot_identity({"reference_structure_index": 0}, rows, 0)
        with self.assertRaisesRegex(ValueError, "distinct receptor structure"):
            _check_slot_identity({"reference_structure_index": 0}, rows[:1] * 2, 0)
        with self.assertRaisesRegex(
            ValueError, "must declare a receptor occurrence ID"
        ):
            _check_slot_identity({"reference_occurrence_id": "reference"}, rows, 0)
