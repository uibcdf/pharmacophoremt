---
summary: Add the explicit ArgDigest control to RetrospectiveValidator construction.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/187
status: resolved
opened: 2026-11-24
closed: 2026-11-24
verification: measured
area: [validation, screening, arguments]
guard: tests/test_retrospective_contracts.py::test_retrospective_constructor_exposes_keyword_only_control
normative: docs/content/cookbook/retrospective_validation.md
blocked_by: []
supersedes: []
---

# Retrospective validator constructor argument control

`RetrospectiveValidator` declares keyword-only `skip_digestion=False` through
its existing closed ArgDigest contract. Only literal Python `True` bypasses
the constructor's digestion. Both modes check the inert historical threshold,
the explicit native evaluator and its score criterion. Placed evaluation
defaults to checked coverage, seed-only search to its binary criterion.
Legacy rigid or conformer coverage still requires an explicit choice.

The constructor keeps its previous positional arguments. The control applies
to construction. Each `run()` retains independent argument admission and
forwards evaluator options to the selected native tool.

## Evidence on 2026-11-24

Three focused cases reproduced the missing public control. All 245 selected
source cases passed after the change, including both constructor modes, strict
flag admission, invalid native selections, legacy coverage consent, seeded
ranking and forwarding of native options. The analytical placed-pose cookbook
report is identical across omitted, false and true flags.

The [receipt](../evidence/retrospective_validator_argument_control_20261124.json)
records the source and documentation evidence in `MolI_dev@3.14`.
Installed and public qualification and the
[ecosystem audit](https://git.uibcdf.org/MolI/pharmacophoremt/issues/40)
remain open.
