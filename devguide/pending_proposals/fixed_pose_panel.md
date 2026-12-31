---
summary: Qualify numerical ties and identify an independent panel with both kinds of pose recovery.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/214
status: partial
opened: 2026-12-31
closed:
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_ensemble_study.py
normative: devguide/pose_inspection_plan.md
blocked_by: []
supersedes: []
---

# Compare gains and losses under fixed pose budgets

Replaying [the diagnostic](../receptor_ensemble_screening.md#independent-reconstruction-and-exact-rank-failure)
reproduced the original sensitivity CSV byte for byte. All 5,488
native evaluations on 1,372 eligible structures checked. The strict
failure remains. Rounding only within both registered limits makes
the two implementations agree on all 288 orders and ties, changes
membership twice against the frozen order and preserves the bounds
including 17 uncertain cutoffs. Retain the current score.

The [panel audit](../../devtools/ensemble_decisions.py) checks the
24 BindingMT redocking receipts and all 91 positional outcomes at
2 Å. It also replays the saved [181L decisions](../evidence/181l_benzene_filter_20261227.csv)
and [5X72 choices](../evidence/5x72_first_match_20261227.csv).
[Keep the endpoints separate](../../docs/content/validation/ensemble_decisions.md).
No panel contains first-pose successes and later-only recoveries
together. Register the query, numerical ties and sampling before
opening a new independent panel with both opportunities and failures.
Keep the distance comparator. Report losses, gains, wrong choices
and abstentions. [BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
requests a separate search and outcome handoff before our comparison.
[Run record](../ensemble_validation_sequence.md#measured-decisions).
