---
summary: Add explicit ArgDigest controls to rigid ligand consensus construction.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/37
status: resolved
opened: 2026-11-23
closed: 2026-11-23
verification: measured
area: [modeling, consensus, api, arguments]
guard: tests/test_rigid_model_argument_controls.py
normative: devguide/rigid_consensus_workflow.md
blocked_by: []
supersedes: []
---

# Rigid ligand model argument controls

`from_rigid_ligands` now declares keyword-only `skip_digestion=False` and uses
its definition-owned ArgDigest signature contract. Only literal Python `True`
bypasses ordinary digestion. NumPy booleans go through digestion. Both modes
reuse twenty native validators before feature extraction, including record
shape and unique identity, pivot index, strategy and seed options, minimum match
and support counts, physical units, and search budgets. Existing cross-option
checks and the post-extraction non-collinearity check retain their scientific
roles. The source minimum remains two ligands. Public extraction, proposal,
placement, refinement and hypothesis calls keep their independent validation.

## Evidence on 2026-11-23

The [source receipt](../evidence/rigid_model_argument_controls_20261123.json)
records **70 new passing controls and 223 disjoint passing regression cases**
in `MolI_dev@3.14`. The same new guard against the pre-change source has
68 failures and two passes. The final controls include both digestion modes,
closed admission, before-extraction refusals, real prepared models with direct
placement and greedy refinement, explicit physical units, and actual trial,
fit and layout exhaustion. Exhausted tasks retain the original diagnostic stage
with `complete=False`. The related groups exercise rigid consensus, modular
placement and refinement, ligand and dispatcher facades, and the preceding
aligned clique model contract.

AST comparison verifies that the scientific body after the added admission
statements is identical to the pre-change constructor, with the same signal
and attribution decorators. This increment completes the
[ten inspected modeling controls](../consensus_argument_controls.md). Broader
historical #6 adoption, the full source matrix, installed and public artifact
qualification remain open. The next increment reviews the prepared-input
screening workflow under historical #108.
