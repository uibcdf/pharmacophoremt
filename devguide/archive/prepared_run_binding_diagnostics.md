---
summary: Identify the first incompatible saved binding when reopening a prepared screening run.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/142
status: resolved
opened: 2026-11-23
closed: 2026-11-23
severity: medium
verification: measured
area: [screening, recovery, diagnostics, usability]
guard: tests/test_public_prepared_runs.py::test_reopen_reports_the_incompatible_saved_binding
normative: devguide/public_prepared_runs.md
blocked_by: []
supersedes: []
---

# Prepared screening restart diagnostics

The guided and expert routes previously emitted the same `PHMT-E201` message for
changed query bytes and changed execution context. A valid changed manifest had
its own wording. Callers received the same exception code for all three with no
binding field. The prepared-input workstream is tracked in
[Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38).

The saved store now identifies the first failed comparison as `query`, `context`,
or `manifest`. The public companion passes that identifier in
`ScreeningRunError.extra['binding']` with separate explanations. The original
cause remains a `ValueError`. A missing file retains its filesystem cause. The
stored formats, exact software policy, comparison order and scientific work
remain the same. The [restart recipe](../../docs/content/cookbook/recoverable_prepared_screening.md#diagnose-a-refused-restart)
shows where to find the saved query and context and when to supply the original
manifest bytes.

## Evidence on 2026-11-23

The pre-change source produced eight failures for the missing structured detail
and passed the missing-file case. All 113 selected source tests passed with the
fix. The nine focused cases cover both reopen routes, each mismatch, priority
when multiple inputs differ, and the separate missing-file error. They verify
unchanged saved bytes, an intact first confirmation and exactly one new
evaluation on a corrected resume. The related checks cover recovery, plans,
saved reading, CLI and exports. Strict HTML and the restart link passed offline
with cached documentation dependencies in a temporary overlay. The
[receipt](../evidence/prepared_run_binding_diagnostics_20261123.json)
records the original guard hash, results and resource controls. This remains
one editable-source check. Exact supported installed/public and later-head
qualification are tracked separately.
