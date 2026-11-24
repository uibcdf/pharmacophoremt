---
summary: Add explicit ArgDigest controls to saved screening-run summary and comparison.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/185
status: resolved
opened: 2026-11-23
closed: 2026-11-23
verification: measured
area: [screening, validation, arguments]
guard: tests/test_saved_run_comparison.py::test_saved_run_operation_uses_only_literal_true_for_bypass
normative: devguide/saved_run_comparison.md
blocked_by: []
supersedes: []
---

# Saved screening-run argument controls

`summarize_screening_run` and `compare_screening_runs` now declare keyword-only
`skip_digestion=False` through their existing definition-owned closed contracts.
The ordinary path uses the shared boolean digester. Only literal Python `True`
bypasses digestion. In the comparison this affects the outer call; both arm
summaries keep their own default public admission. Unknown descriptor fields,
including an attempted arm-local bypass, are rejected.

The scientific bodies retain the original view, cohort and declared mapping
checks, native labels and stored-score consistency, metric settings and common
criterion requirements. They retain the saved schemas, exact evidence and
pending/failure accounting. This increment follows
[Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38) and the
[retained comparison](prepared_linked_run_comparison.md).

## Evidence on 2026-11-23

The baseline with the same guard bytes had 103 failures and 32 passes across
the two saved-run modules. All 314 selected source cases passed after the change.
Tests exercise both modes, explicit keyword admission, nonboolean and NumPy
controls, two independent arm summaries, and the existing validated failures.
The retained original and both linked runs give identical full outputs across
omitted, false and true controls. Their saved bytes, one-item scored intersection
and undefined paired AUC/BEDROC deltas remain intact.

The [receipt](../evidence/saved_run_argument_controls_20261123.json) records the
source checks, strict offline HTML and bounded execution in `MolI_dev@3.14`.
Broader historical #6 adoption and installed/public qualification retain their
separate gates.
