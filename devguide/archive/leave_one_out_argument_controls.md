---
summary: Add explicit leave-one-out argument controls and preserve delegated evaluator options.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/188
status: resolved
opened: 2026-11-24
closed: 2026-11-24
verification: measured
area: [validation, screening, arguments]
guard: tests/test_virtual_screening.py::test_loo_delegates_original_options_and_keeps_each_control_local
normative: docs/content/cookbook/ligand_based_modeler.md
blocked_by: []
supersedes: []
---

# Leave-one-out argument controls

The constructor declares keyword-only `skip_digestion=False` through a closed,
definition-owned contract. `run()` uses its own definition-owned contract and
keeps the historic positional-or-keyword slot. Only literal Python `True`
bypasses the relevant call's digestion. The constructor retains its threshold
and factory checks. The ordinary run digests its input collection and the
boolean control.

The evaluator factory can return a native subclass with its own options.
The run therefore delegates option names and values intact. Each evaluator
validates its own options. The modeler receives its original options in each
round. The original algorithm still selects the first hypothesis, retrieves
by native hit status and raises on native failures.

## Evidence on 2026-11-24

The baseline reproduced the missing constructor control, implicit run
contract and a default-path option rewrite from `system` to `molecular_system`
before the selected evaluator. All 203 selected source cases passed after
the change. A prepared analytical fixture retained recall of two thirds,
repeated sources, a native negative and failure propagation in both modes.
An unsupported native option still raised. A separate delegation guard
checks the exact options and held-out inputs with the control omitted and
across Python and NumPy booleans.

A separate probe reproduced the option rewrite in the ordinary path of
`RetrospectiveValidator.run()`. Its fix is tracked in
[Forgejo #189](https://git.uibcdf.org/MolI/pharmacophoremt/issues/189).

The [receipt](../evidence/leave_one_out_argument_controls_20261124.json) records
the source and strict offline HTML checks in `MolI_dev@3.14`. The broader
[ecosystem audit](https://git.uibcdf.org/MolI/pharmacophoremt/issues/40)
and installed/public qualification remain open.
