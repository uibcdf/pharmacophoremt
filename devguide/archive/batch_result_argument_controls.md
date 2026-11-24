---
summary: Add explicit ArgDigest controls to detached screening-result summary and comparison.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/186
status: resolved
opened: 2026-11-23
closed: 2026-11-23
verification: measured
area: [screening, validation, arguments]
guard: tests/test_saved_results.py::test_batch_operation_admits_only_its_declared_controls
normative: docs/content/cookbook/retrospective_validation.md
blocked_by: []
supersedes: []
---

# Detached screening-result argument controls

`summarize_screening_results` and `compare_screening_results` expose keyword-only
`skip_digestion=False` in their existing definition-owned closed contracts. Only
literal Python `True` bypasses the outer argument digestion. Each arm summary
uses its ordinary public admission. Arm descriptors remain closed and reject
arm-local controls.

Both modes apply the original cohort, mapping, native evidence, scoring and
metric checks. Failure and upstream unavailability retain their separate
counts. Scores, common original indices and the paired metrics follow the
same scientific bodies.

## Evidence on 2026-11-23

Five focused cases exposed the missing admission on the baseline. The updated
checkout passed all 349 selected source cases. The guards exercise both modes,
including malformed mappings and evidence, metric settings, undefined paired
subsets, independent child admission and the literal boolean control.

Replay of the immutable [ESR1 evidence](native_retrospective_result_summaries.md)
verified identical outputs across omitted, false and true controls for each
standalone summary and for the comparison. Each arm retains 64 original, 45
scored and 19 unscored inputs. The scored intersection and the paired metrics
match the saved replay and its checks against the original evidence. The
archived bytes were unchanged.

The [receipt](../evidence/batch_result_argument_controls_20261123.json) records
bounded execution in `MolI_dev@3.14`, source checks, strict offline HTML and the
replay. The retained exercise used saved records only. The broader
[ecosystem audit](https://git.uibcdf.org/MolI/pharmacophoremt/issues/40) and
installed/public qualification remain open.
