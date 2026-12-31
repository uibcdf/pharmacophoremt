---
summary: Qualify wet and depleted FKBP51 starts before a paired solvent study.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/213
status: partial
opened: 2026-12-31
closed:
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_ensemble_study.py
normative: devguide/hydration_design_plan.md
blocked_by: []
supersedes: []
---

# Prepare paired water controls

The [first comparison](../archive/fkbp51_methyl_water.md) motivates
a crowding test. [Replay](../../docs/content/cookbook/ensemble_decisions.ipynb)
the [six inventories](../evidence/fkbp51_starting_waters_20261231.json).
The [coordinate extractor](../../devtools/fkbp51_starting_waters.py)
checks source digests, isolates each ligand position and writes
coordinate-only CIFs. Reopen the files and check each ligand and
the target, control and Gln85 water identities. Remove one oxygen
per depleted set. Retain the original occupancies. The short-contact
diagnostic uses the previously mapped local water inventory.

Keep 7APQ A and 7APW as candidates. Treat 7APQ B as a conflict
control given the 2.202 Å C1–A372 contact. The path from A372 to
A364 reaches Gln85 O. A541 is 3.956 Å from the nearest equivalent
second water. The four residue contacts at A313 and A343 persist.
This test starts at water. Use [galectin](../archive/water_bridge_observations.md)
for direct bridge replacement.

Before dynamics, resolve the seven and fourteen protein positions
with alternatives. Reconcile hydrogens with the reviewed ligand
chemistry. RQW supplies zero of 26 CCD hydrogens and RSB supplies
28 of 28. Confirm protonation, charge, stereochemistry, ligand
parameters, solvent, stable preparation and replicate design.
Neither water removal nor one oxygen contact supplies evidence
of reversible exchange, affinity or a hydrogen bond. Keep the
[BindingMT comparison](https://git.uibcdf.org/MolI/bindingmt/issues/129)
separate. See [inputs and replication](../ensemble_validation_sequence.md#measured-decisions).
