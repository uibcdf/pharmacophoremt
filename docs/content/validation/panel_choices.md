# Can either filter rescue a later pose?

**Neither filter selected a later pose in the nine returned searches.**
Both select the first pose six times and abstain three times.
At a budget of one pose per search, the change in recoveries can
only range from −3 to 0. [After the reference arrived](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/blind_outcomes_20261231.json),
the measured change was zero. All three approaches recovered
five of nine searches.

[Calculate the bounds](../cookbook/panel_choices.ipynb) ·
[Inspect the frozen choices](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b86f9988f8022064742bb3718e9d0d08756b2636/devguide/evidence/blind_choices_20261231.json) ·
[Check the denominators](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/blind_limits_20261231.json)

This 2026-12-31 control belongs to Liliana M. Moreno-Vargas under
[#214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214).
[BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
owns preparation, docking and reference measurements. The
[admission exercise](blind_admission.md) predates the real search file.

## Keep every registered search

BindingMT used the [six registered entries](https://git.uibcdf.org/MolI/bindingmt/src/commit/6a792e346bb07f9678b9b9c7778c6b002eda5272/devguide/validation/data/independent_panel_2026-12-31/README.md),
a known box and a rigid deposited ligand conformation. The dry
Vina searches used seeds 123, 124 and 125 and at most two poses.
Treat repeats on the same target as correlated.

| Entry | Poses in seed order | Poses passing center | Poses passing both | Selected ranks for both filters |
| --- | --- | ---: | ---: | --- |
| 3MQD | 2, 2, 2 | 0 | 0 | Three abstentions |
| 5HKO | 2, 2, 2 | 6 | 6 | 1, 1, 1 |
| 3SSJ | 1, 2, 1 | 4 | 4 | 1, 1, 1 |
| 2Y71, 4B78, 4B35 | Nine unavailable slots | — | — | Unavailable |

Each excluded target has a discontinuous protein backbone.
No search returned empty and none failed during preparation
or engine execution. Both middle-stratum entries were lost.
The [preparation review](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b86f9988f8022064742bb3718e9d0d08756b2636/devguide/pending_proposals/fixed_pose_panel.md#consumer-review-before-selection--2026-12-31)
covers assemblies, side chains, charged states, terminal caps and
omitted nonprotein components. No complete nonempty heavy skeleton
matches a previous control in [30 comparisons](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b86f9988f8022064742bb3718e9d0d08756b2636/devguide/evidence/blind_overlap_20261231.json).
The partial donor geometry and sequence comparisons cannot exclude
similar binding sites. This small panel cannot establish performance
on a new chemical series, flexible ligands or water retention.

## Freeze the masks before reading the reference

The [registered rules](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/fkbp_transfer_sequence.md#application-controls)
keep native order. Take the first pose, the first with its heavy
centroid within 0.4 nm of the box center, or the first satisfying
that limit plus a donor-direction test. The latter requires a
mapped ligand oxygen within 0.25–0.35 nm and 30° of a supplied
receptor N–H or O–H axis. This is a positional proxy. Save the
rank or an explicit abstention. Hash the file and publish the
[commitment](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b86f9988f8022064742bb3718e9d0d08756b2636/devguide/pending_proposals/fixed_pose_panel.md#committed-decisions--2026-12-31).

The [second reader](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/panel_choices.py) replays all 16 pose masks
with an independent all-pairs calculation in angstrom. Its
[artificial tests](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_panel_choices.py) exhaust all 64 binary
outcomes on three two-pose searches with different choices.
For the real searches, the direction test never changes eligibility
after the center test. Only 3MQD could lose first-pose recoveries.
A target containing a later-only recovery would still require a
method that actually chooses that pose.

## Measure the paired outcome separately

Use [the replay commands](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_prediction.md#blind-panel)
and the separately published reference digest. Accept a positional
heavy-atom RMSD of at most 2 Å with original order, without fitting
or permutation. Withhold an incompletely measured search from
paired recovery. Keep its reason in all 18 slots. Report the
gains, wrong choices, losses, abstentions and missed opportunities
for each target. Sharing an account cannot independently certify
blinding. Repeat the commitment procedure for new inputs or rules.

## What happened after disclosure?

The [separate delivery](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214)
reproduced the committed choices. The receiver verified the
reference digest, obtained an identical comparison file and
recomputed the 2 Å flags from the ordered measurements.

| Target | First pose | Center and directional filters | Opportunity |
| --- | --- | --- | --- |
| 3MQD | Three misses | Three abstentions | All six poses miss |
| 5HKO | Three recoveries | Three retained | Each second pose misses |
| 3SSJ | Two recoveries and a miss | Two retained and one wrong choice | Both singletons hit. Neither pose hits for seed 124. |

The first pose recovers five of nine. The two filters select six
poses and recover the same five searches. Reporting 5/6 as recovery
would exclude the three abstentions. In this small panel they all
occur on the same target. Nine unavailable searches remain in the
18-slot registration. There are zero later-only recoveries, zero
gains and zero losses. A future comparison needs actual opportunities
to rescue a later pose and distinct decisions from the methods.
Preserve every registered search even if the methods agree.
