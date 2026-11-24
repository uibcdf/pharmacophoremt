---
summary: Add explicit rigid consensus summary control and validate saved site references.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/190
status: resolved
opened: 2026-11-24
closed: 2026-11-24
severity: medium
verification: measured
area: [validation, modeling, arguments]
guard: tests/test_modular_rigid_tools.py::test_saved_summary_refuses_invalid_hypothesis_site_references
normative: docs/content/cookbook/modular_rigid_tools.md
blocked_by: []
supersedes: []
---

# Saved rigid consensus argument control

`summarize_rigid_consensus()` declares keyword-only `skip_digestion=False`
through its definition-owned signature contract. Both modes apply the native
report envelope, completion, order and count checks. A hypothesis must refer to
a nonempty sequence of distinct integer site indices within the corresponding
layout's candidate range. Completed reports with zero hypotheses remain valid.

The earlier summary accepted negative, boolean, repeated and empty hypothesis
site references. A negative index could select the last candidate and a
duplicate reference could inflate the reported site count. The reader now
rejects these cases with a specific report diagnostic.

## Evidence on 2026-11-24

Seven focused baseline cases reproduced the missing control or invalid site
reference handling. The same guards passed after the change. All 200 selected
source cases passed. They cover top-level and nested completion, method, counts,
placement order, refined evidence, original input preservation and detached
results. The valid JSON report retains its support and geometry in both modes.
The saved-report test blocks molecular access and verifies attribution parity.

Strict offline HTML and the manual's saved-report recipe passed. The recipe
retains six fits, six layouts, six hypotheses and three maximum jointly
supported sites across modes. A live inspection confirmed an explicit
`skip_digestion=False` on all 12 public callables exported through
`pharmacophoremt.validation`, counting the two constructors and their two
`run()` methods.

The [receipt](../evidence/rigid_consensus_summary_argument_control_20261124.json)
records source and manual verification in `MolI_dev@3.14`. The wider
[ecosystem audit](https://git.uibcdf.org/MolI/pharmacophoremt/issues/40)
and installed/public qualification remain open.
