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

## Blind receiving contract — 2026-12-31

BindingMT [registered 18 searches](https://git.uibcdf.org/MolI/bindingmt/src/commit/a07a9c513d9c9c2fdd30699ceabc3f59a131d547/devguide/validation/data/docking_workflows_2026-12-31/slots.json).
[Freeze](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/cd425d1a59e4a2e0778d28e85bd6bc2d7b422b4c/devguide/fkbp_transfer_sequence.md#application-controls)
the query, native-order rule, center control and abstention handling
before observing any reference. No real outcomes or search payloads
were available. Use a reviewed projection of the producer's full
export into the following local JSON tables. BindingMT retains the
source identities, preparation, states, maps and protocol. Keep
these contracts distinct from its public APIs.

Both tables have one `slots` array, one row per exact `search_id`
and no replacement rows. Use the same registered coordinate system
for a search and its receiving geometries.

- Each search row has `search_id` and `status`. For
  `preparation_failed`, `engine_failed`, `empty` or `unavailable`
  supply only those fields. A `returned` search adds `unit`
  (nm or angstrom), `box_center` as a triple, ordered `heavy_ids`,
  `elements`, `donors` and one or two `poses`. The search order is
  canonical. Poses have `pose_id`, 1-based `rank` and `xyz`, one
  triple per heavy ID. No outcome fields are admitted.
- Each receptor donor has `heavy_id`, `hydrogen_id`, `element`
  (N or O) and `xyz` with the heavy position then the hydrogen.
  A missing donor inventory is null. An empty list indicates that
  the supplied inventory has no eligible donor. The placement
  rule uses mapped ligand oxygen atoms as a geometric proxy. An
  inclusive tolerance of 1e−12 nm and a dot-product tolerance of
  1e−14 nm² absorb arithmetic roundoff.
- Keep the choice file and independently recorded SHA-256 before
  releasing the outcomes. Zero means an abstention and null means
  unavailable. The outcome table uses `search_id`, `status`, identical
  `heavy_ids` and `poses` with original `pose_id`, `rank` and
  `rmsd_angstrom` (null if unavailable). Failed searches have null
  IDs for the heavy map and an empty pose array. Bind the original
  correspondence at the provider. Withhold incomplete searches
  from recovery comparisons and keep them in the full denominator.

```bash
python -m devtools.blind_redocking choose slots.json searches.json choices.json
# Record the printed digest as CHOICE_DIGEST before receiving outcomes.
python -m devtools.blind_redocking evaluate slots.json searches.json comparison.json \
  --choices choices.json --digest "$CHOICE_DIGEST" --outcomes reference.json
```

The [standalone receiver](../../devtools/blind_redocking.py) reproduced
the [artificial exercise](../../docs/content/cookbook/fkbp_applications.ipynb)
in separate processes and unit policies. See the
[verified run](../archive/fkbp_transfer.md) and
[negative controls](../../devtools/tests/scientific/test_fkbp_applications.py).
Next inspect target overlap and preparation evidence with BindingMT
before freezing actual choices. Preserve the outcome separation.

## Admission audit — 2026-12-31

The [six entries](../evidence/blind_admission_20261231.json) have
no PDB identifier in common with the four previous controls. No
entry is admitted in the [BindingMT snapshot](https://git.uibcdf.org/MolI/bindingmt/src/commit/497239f803b2f3d382e2ad88f391dd1e3293090c/devguide/validation/data/docking_followup_2026-12-31/README.md#admission).
The [receiver audit](../../devtools/blind_admission.py) reopens the
BindingMT and PharmacophoreMT synthetic exercises in nm and Å. For
each target distinguish empty searches, missing measurements,
preparation and execution failures and unavailable material.
[Reproduce the denominators](../../docs/content/cookbook/blind_admission.ipynb).
The [retained exchange](../archive/fkbp_cores.md) leaves the frozen
reader unchanged. Check protein and series overlap, mapped inputs
and prepared states before a real handoff. Retain all 18 IDs.
