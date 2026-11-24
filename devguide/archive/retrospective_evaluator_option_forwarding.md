---
summary: Preserve evaluator-owned names and values in RetrospectiveValidator.run.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/189
status: resolved
opened: 2026-11-24
closed: 2026-11-24
severity: medium
verification: measured
area: [validation, screening, arguments]
guard: tests/test_retrospective_contracts.py::test_retrospective_preserves_evaluator_owned_options
normative: docs/content/cookbook/retrospective_validation.md
blocked_by: []
supersedes: []
---

# Retrospective evaluator option forwarding

The ordinary run previously applied a shared standardizer and value digesters
to the evaluator's options. An application evaluator could receive
`molecular_system` in place of its `system` option or get a Python integer in
place of the original `numpy.int64` for `structure_index`. The existing
instance-selected forwarding contract left the evaluator in charge of option
membership.

The definition-owned run contract now registers digesters only for the
retrospective cohorts, metric settings, failure policy and boolean control.
The selected evaluator receives its options intact and validates them through
its own public run method. Retrospective scoring, input accounting and failure
checks continue to use the same implementation. The constructor and public
run signature remain identical.

## Evidence on 2026-11-24

Six focused cases reproduced altered names or values on the baseline, while
five passed. The same guards passed after the change. All 256 selected source
cases passed, covering omitted and positional controls, NumPy flags,
incompatible evaluator options, retrospective metric settings, native scoring,
and original-cohort failure accounting. The analytical cookbook returned the
same complete report across omitted, false and true run controls.

The [receipt](../evidence/retrospective_evaluator_option_forwarding_20261124.json)
records tests, strict offline HTML and the cookbook execution in
`MolI_dev@3.14`. The broader
[ecosystem audit](https://git.uibcdf.org/MolI/pharmacophoremt/issues/40) and
installed/public qualification remain open.
