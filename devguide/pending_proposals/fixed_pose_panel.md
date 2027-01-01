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

## Consumer review before selection — 2026-12-31

[BindingMT's review](https://git.uibcdf.org/MolI/bindingmt/src/commit/6a792e346bb07f9678b9b9c7778c6b002eda5272/devguide/validation/data/independent_panel_2026-12-31/README.md)
and [assembly record](https://git.uibcdf.org/MolI/bindingmt/src/commit/6a792e346bb07f9678b9b9c7778c6b002eda5272/devguide/validation/data/independent_panel_2026-12-31/reviewed.json)
support the registered dry control. Preserve both copies for
3MQD and 3SSJ, the repaired side chains and remote caps, the
specified FNU and 62W hypotheses, and the omitted metals and water
as limitations. Do not bridge the three backbone gaps. Both middle
stratum entries are lost. Known boxes and deposited conformers
limit the question to choosing a pose. All 18 IDs stay.

The original PDB and chain [comparison](https://git.uibcdf.org/MolI/bindingmt/src/commit/6a792e346bb07f9678b9b9c7778c6b002eda5272/devguide/validation/data/independent_panel_2026-12-31/overlap.json)
found no exact matches. Our [additional screen](../../devtools/panel_overlap.py)
takes only published CCD templates, the four historical controls
and the blind search export. Compare unlabeled heavy graphs after
iterative leaf pruning. Of [30 pairs](../evidence/blind_overlap_20261231.json)
none shares a complete nonempty skeleton. Shared five- and
six-membered rings occur. Acyclic 62W has no scaffold by this rule.
For the three admitted targets compare counts of element-specific
donor pairs in 1 Å distance bins within 8 Å of the box center.
Count each heavy donor once. In old PDBs approximate these by
non-Pro N and Ser, Thr and Tyr hydroxyls around the old ligand
centroid. Intersections divided by unions range from 0.188 to 0.528
across 15 comparisons. All three have their largest value with
1STP. Different centering and donor perception, short motifs,
correlated seeds and exposure to this published panel preclude
a claim of pocket or series independence. No similarity cutoff
or selection adjustment. No new crystal coordinates, producer
archive, private maps or outcome ledger entered this review.
Shared-account access cannot prove masking independently.

## Committed decisions — 2026-12-31

The [public export check](https://git.uibcdf.org/MolI/bindingmt/src/commit/6a792e346bb07f9678b9b9c7778c6b002eda5272/devguide/validation/data/independent_panel_2026-12-31/check_transfer.py)
verified the 18 rows. The registered consumer at `3b18b8c` computed
[the choices](../evidence/blind_choices_20261231.json) before
disclosure. Pin these digests independently of the future outcome
file.

| Input | SHA-256 |
| --- | --- |
| searches.json | `691bd4ce32780634ef6212916f7176b41cec8003583a7e249ae3507a1f4bac90` |
| devtools/blind_redocking.py | `7caede73cd638641d31bf298e402c8a05cd0d9343b66bbb453ce442cf07a4f87` |
| blind_choices_20261231.json | `249690775fa9ec31b439eb7ec620e7dc1c3e3cdc5f5f7a05c918d4c50ed1585a` |

Both filters abstain on three 3MQD searches and choose rank one on
three 5HKO and three 3SSJ searches. Two 3SSJ searches have one pose.
Nine slots are unavailable. No empty or failed searches. Neither
filter can gain over the first pose on this export. Either can lose
a recovery by abstaining. The independent registration check and
25 application tests pass in `MolI_dev@3.14`. Compare all registered
outcomes only after BindingMT binds its ledger to this commitment.
Keep the missing middle stratum and shared decisions explicit.

## Limits before release — 2026-12-31

[Commitment b86f998](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b86f9988f8022064742bb3718e9d0d08756b2636/devguide/evidence/blind_choices_20261231.json)
was published on [BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
and [PharmacophoreMT #214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214)
before requesting positional measurements. Independent calculations
in Å and a PyUnitWizard conversion to nm agree on all 16 masks and
18 choices. [Bounds per target](../evidence/blind_limits_20261231.json)
allow zero to three losses and no gain versus rank one. The
[lesson](../../docs/content/cookbook/panel_choices.ipynb) uses
only frozen ranks. [Run the separate comparison](../archive/fkbp_prediction.md#blind-panel)
after the outcome file and independent digest arrive. Retain even
unfavorable or uninformative targets. A later panel should record
how often filters differ before disclosure and keep those counts
separate from its outcome measures.

## Paired result after disclosure — 2026-12-31

[Independent release](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214)
followed the publication of both digests and the choice file on
[BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130).
The [original reader](../../devtools/blind_redocking.py) reproduced
the provider's comparison bytes. [All 18 IDs](../evidence/blind_outcomes_20261231.json)
reconcile. The [target table](../../docs/content/validation/panel_choices.md#what-happened-after-disclosure)
gives three first-at-risk hits, two successful singletons, four
misses and nine unavailable. No gain or loss. The three abstentions
remove failures from the selected subset while leaving recovery at
5/9. [Digests and commands](../archive/fkbp_prediction.md#blind-panel)
bind this result separately from the pre-release limits.

The first handoff is complete. Keep #214 partial. No measured panel
has both first-pose successes and later-only recoveries. Register a
new cohort before scoring, record disagreements before reference
release and retain the full denominator. Search diversity belongs
to BindingMT. PharmacophoreMT owns its frozen geometric query.
