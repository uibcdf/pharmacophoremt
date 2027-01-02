# Current development checkpoint

## Paused — 2027-01-02

Liliana paused development at the FKBP torsional comparison
(`a79d66e`). Resume from Forgejo `origin/main` using
the [pause handoff](pause_and_restart_20270102.md) for the live
workstream decisions, environment recovery and data locations.
The latest code used `MolI_dev@3.14`. The GitHub suspension
and [deferred qualification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md)
remain in force.

The next scientific gate is a separately received, mapped
FKBP MD collection for the two four-angle proposal bases
under [#226](pending_proposals/fkbp_elastic_nomination_replication.md).
The [handoff table](pause_and_restart_20270102.md#work-ready-to-resume)
also preserves the pharmacophore MSM, hydration, BindingMT
and MolSysViewer threads. Historical dated sections below retain
the reasoning and evidence that led to this checkpoint.

## Finite covalent torsional modes — 2027-01-02

The [matched comparison](fkbp_torsional_study_sequence.md#decisions)
preserves covalent geometry in all 1,728 generated structures.
The five-angle and five-mode arms each match one of eight opening
windows at 0.05 nm. Restricted modes and the supplemental
four-angle direct arm match two each, with different FKBP25
windows. All active methods alert in all 16 no-opening windows.
[Run record](archive/fkbp_torsional_study.md) ·
[Cookbook](../docs/content/cookbook/fkbp_torsional_study.ipynb).

**Next structural comparison.** Qualify the independent trajectory
sources before testing the two four-angle arms again. Carry
both as geometric proposal methods and retain the false-alert
denominator under [#226](pending_proposals/fkbp_elastic_nomination_replication.md).

## Elastic receptor nominations — 2027-01-01

The [matched comparison](fkbp_elastic_nomination_sequence.md#decisions)
evaluates 24 structures per arm and parent. The two Cα elastic
arms provide no admissible open candidate. Their shared
nomination yields the same false alert after local completion.
The separate finite torsional check preserves heavy-bond
lengths on two parents and gives one clear structure.
[Evidence](fkbp_elastic_nomination_results.md) ·
[Cookbook](../docs/content/cookbook/fkbp_elastic_nomination.ipynb).

The [finite torsional comparison](fkbp_torsional_study_sequence.md)
extends the capability check to all 24 parents.

## Receptor-only nominations — 2027-01-01

The [development comparison](fkbp_receptor_nomination_sequence.md#decisions)
freezes 24 receptor-only nominations before receiving 500 ps
windows. Eight have an observed opening. All methods miss every
one at 0.05 nm. The guide reaches all 24 nominated positions at
that radius. At 0.10 nm the library recovers three windows and
the guide one. [Cookbook](../docs/content/cookbook/fkbp_receptor_nomination.ipynb) ·
[Evidence](archive/fkbp_receptor_nomination.md).

The [elastic comparison](fkbp_elastic_nomination_sequence.md)
extends this receiver and includes a matched unguided arm.

## Target-guided pocket proposals — 2027-01-01

The [comparison](fkbp_target_guidance_sequence.md#decisions) holds
24 evaluated trials and three slots per parent. Guided torsions
recover four of eight disclosed Tyr tip positions within 0.05 nm.
Both library rankings recover zero. The full mask preserves all
16 controls and every first-slot minimization converges.
[Cookbook](../docs/content/cookbook/fkbp_target_guidance.ipynb) ·
[Run record](archive/fkbp_target_guidance.md).

The [receptor-only comparison](fkbp_receptor_nomination_sequence.md)
freezes receptor-derived targets and measures point and class
recovery separately.

## Transfer of pocket protections — 2027-01-01

[Ten milestones](fkbp_protection_sequence.md#decisions) and the
[cookbook](../docs/content/cookbook/fkbp_protection_ablation.ipynb)
report the locked donor-and-blocker mask. It passes all 12 R1
controls and 13 of 16 reserved R2/R3 controls. Anchor drift
accounts for all three reserve failures. The predeclared full
reference preserves all 16. Retain the 24 generated proposals
with their original geometry. [Run record](archive/fkbp_protection_ablation.md).

The [target-guided comparison](fkbp_target_guidance_sequence.md)
uses the full mask on a new reserve.

## Local minimization controls — 2027-01-01

[Ten milestones](fkbp_local_minimization_sequence.md#decisions) and
the [cookbook](../docs/content/cookbook/fkbp_local_calibration.ipynb)
retain 48 controls, 12 longer repeats and six protected repairs.
Only the protected segments preserve all observed open and closed
controls. All six repaired placements converge. The registered
0.05 nm tally stays at 1/6 while all structures become admissible.
[Run evidence](archive/fkbp_local_calibration.md).

The [protection transfer study](fkbp_protection_sequence.md#decisions)
evaluates the smallest R1 mask on other observations.

## Coupled Tyr and Asp motions — 2027-01-01

[Ten milestones](fkbp_coupled_sequence.md#decisions) reuse six
observed openings. Joint Tyr and Asp torsions clear three tips
on the blocked background. Local residue placement reproduces
one observed destination with all geometry filters. The finite
dry relaxation closes even the six unedited open controls.
[Cookbook](../docs/content/cookbook/fkbp_coupled_motion.ipynb) ·
[Run record](archive/fkbp_coupled_motion.md).

The [local calibration](fkbp_local_minimization_sequence.md#decisions)
tests an alternative refinement under paired controls.

## Recurring FKBP openings — 2027-01-01

[Ten milestones](fkbp_rotamer_sequence.md#decisions) and the
[cookbook](../docs/content/cookbook/fkbp_rotamer_comparison.ipynb)
follow six openings chosen by the dominant geometric term in R1.
All 72 fixed-budget proposals fail to reproduce the destination.
Seven local rotations create a clear tip on an admissible
structure at another position. All six observed MD destinations
pass. The [run record](archive/fkbp_rotamer_comparison.md) retains
114 checked endpoints, including 24 bounded relaxations.

The [coupled study](fkbp_coupled_sequence.md#decisions) extends
the six paired targets to two measured backgrounds.

## Guided elastic pocket motion — 2027-01-01

[Ten milestones](fkbp_elastic_sequence.md#decisions) and the
[cookbook](../docs/content/cookbook/fkbp_elastic_opening.ipynb) follow a
rare Tyr82 opening in FKBP12. The guided direction advances farther
than the matched controls. All 39 proposals remain in the starting
class and relaxation leaves the primary guided target obstructed.
FKBP25 has no qualifying pair. [Run record](archive/fkbp_elastic_opening.md)
includes the isolated Å archive failure tracked in ElastNetMT #21.

The [recurring Tyr comparison](fkbp_rotamer_sequence.md#decisions)
extends the test beyond the rare Tyr82 displacement.

## Predictions from complete pharmacophores — 2026-12-31

[Ten decisions](fkbp_prediction_sequence.md#decisions) and
[run record](archive/fkbp_prediction.md) cover the FKBP comparison
and separate blind handoff. The [forecast lesson](../docs/content/cookbook/fkbp_prediction.ipynb)
shows the primary and reversed roles. The past improves FKBP25
in nine blocks, with too small a reduction for the registered
criterion. No predictor passes in both systems. The 176 forecasts
reopen and both unit routes agree. Keep the empirical class rate
and reserve independent trajectories for any replication.
[Verification and deferred routes](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-prediction--2026-12-31).

[Real pose decisions](pending_proposals/fixed_pose_panel.md#paired-result-after-disclosure--2026-12-31)
supersede the two artificial exercises. The [paired lesson](../docs/content/cookbook/panel_choices.ipynb)
shows why reporting 5/6 would hide abstentions. The separate
[BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
delivery reproduced exactly. All three policies recover 5/9 and
nine further searches were unavailable. Keep #214 open for a
panel that also has later-only recoveries.

The subsequent [R1 motion test](archive/fkbp_elastic_opening.md)
compares elastic proposals and matched directions before and
after refinement. The [pause handoff](pause_and_restart_20270102.md)
records the current assay, water and first-time participant work.

## Pharmacophore core visits — 2026-12-31

[Ten decisions](fkbp_core_sequence.md#decisions) and [run record](archive/fkbp_cores.md)
follow the six FKBP development trajectories. The [trajectory lesson](../docs/content/cookbook/fkbp_cores.ipynb)
shows why confirmation creates apparent persistence. Both 100 ps
forecasts deteriorate. Keep raw assignments and empirical counts.
The [representative comparison](../docs/content/cookbook/fkbp_core_models.ipynb)
retains eight reopened medoids. No accepted elastic proposal
reaches a different core. The [blind audit](../docs/content/cookbook/blind_admission.ipynb)
checks the two artificial exchanges at the earlier pre-search
checkpoint. [Local checks and limitations](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-core-visits--2026-12-31).

## FKBP family transfer — 2026-12-31

The [ten follow-ups](fkbp_transfer_sequence.md#decisions) cover six
ATLAS trajectories, 72 elastic proposals, 24 FKBP51 coordinate sets,
a blind consumer exercise and paired precision. The [record](archive/fkbp_transfer.md)
links the inputs, tests and [verification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-transfer--2026-12-31).
The [trajectory lesson](../docs/content/cookbook/fkbp_transfer.ipynb)
separates uninterrupted visits from returns. The added directional
weight misses the improvement criterion twice. Direct transfer is
inconsistent across FKBP25 replicas. Keep the geometric baseline and
avoid kinetic weights. The [application lesson](../docs/content/cookbook/fkbp_applications.ipynb)
uses real crystal alternatives and mock search outcomes.

The [core comparison](archive/fkbp_cores.md) follows up on short
returns. For registered BindingMT searches, qualify input maps
and freeze real choices before receiving the independent outcome
ledger.

## Ten decisions — 2026-12-31

The [current results and inputs](ensemble_validation_sequence.md#measured-decisions)
cover the stable zinc control, three FKBP12 replicas and twelve elastic
proposals. The [trajectory lesson](../docs/content/cookbook/fkbp12_ensemble.ipynb)
reproduces the empirical network directly from pharmacophore geometry.
Lag and memory checks preclude an MSM here. The [decision lesson](../docs/content/cookbook/ensemble_decisions.ipynb)
links the noise, missing-data, FKBP51, pose and assay controls.
The [verification record](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp12-and-application-controls--2026-12-31)
separates local runs and pending CI.

The [subsequent test](archive/fkbp_transfer.md) includes local and
chain alignment and explicit donor orientation. Neither protein
supplies validated basins. Fresh replicas of the same system,
independent assays, solvent qualification and human observation
remain outstanding.

## Pharmacophore observations — 2026-12-31

The [water comparison](archive/hydration_comparison.md#measured-comparison)
shows both missed and apparent retentions. The [two aromatic faces](dynamics_and_msm.md#shared-exclusions--2026-12-31)
change clearance at a fixed target even when one face always clears.
The [segmented graph](archive/pharmacophore_state_trajectory.md#measured-comparison)
reproduces both lags from native models using Metabasis. In the
[two-basin test](archive/pharmacophore_basins.md#measured-comparison),
all three fine joint partitions recover the hidden pairing given
the group sizes. At 100 steps the direct Brier score is 0.07902
against 0.25224 for frequency. The [receipt](dynamics_and_msm.md#geometry-and-kinetics-receipt--2026-12-31)
links four offline lessons, both unit policies, the provider build
and [checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#geometry-and-kinetics--2026-12-31).
These are structural comparisons and synthetic controls. Molecular
metastability and screening gains remain open.

The [next comparison](archive/fkbp12_ensemble.md) tests unequal groups,
noise and selective gaps without supplying group sizes.

## Water bridges and ligand extensions — 2026-12-29

[Observation control #203](archive/water_bridge_observations.md#timed-galectin-result)
now spans a [synthetic exchange](../docs/content/cookbook/water_bridge_exchange.ipynb),
the [ten separate galectin structures](../docs/content/cookbook/galectin_water_paths.ipynb)
and a [new timed trajectory](../docs/content/cookbook/galectin_contact_series.ipynb).
In the reserved interval, two paths from Arg144 to thiolactose
lose their shared water-to-O8x leg at 2.50 and 2.55 ps. The same
water still accepts from NH1. O8x still accepts from another
water on a path to Trp181. The seven observed ligand roles and atom
indices alone miss this change. The [checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#continuous-galectin--2026-12-28)
include independent enumeration of single-water paths, two fits,
unit policies and periodic images. The [provider recheck](archive/water_bridge_observations.md#source-and-provider-checks)
confirms the AMBER partition fix and separate chemical preparation.
One short charged-box trajectory cannot establish site populations,
binding or kinetics.

The [hydration maps](../docs/content/cookbook/galectin_hydration_sites.ipynb)
learned from the first 21 frames leave O19261 unassigned at 2.45 ps
under all 24 settings. The oxygen remains within 0.45 Å of that
position at both observed bridge failures. Keep the original paths
even when a site label is unavailable. [Evidence](archive/galectin_hydration_sites.md#measured-comparison)
and [checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#galectin-hydration-maps--2026-12-29)
include a separate DCD fit and assignment check. [MolSysMT #816](https://git.uibcdf.org/MolI/molsysmt/issues/816)
tracks reusable spatial assignment.

The [ligand extension exercise](../docs/content/cookbook/galectin_ligand_extension.ipynb)
tests one acceptor against both Arg144 donors. At 2.45 ps three
nearby amide conformations pass both donor tests. All three clash.
Two methyl rotations leave room for the original waters. Only
jointly relaxing two limits admits one amide in a different frame.
The [record](archive/galectin_ligand_extension.md#measured-comparison)
covers the fixed scaffold, controls and numerical disagreement.
[Checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#galectin-ligand-extension--2026-12-29)
include independent DCD replay. [MolSysMT #821](https://git.uibcdf.org/MolI/molsysmt/issues/821)
tracks relative separation and [BindingMT #129](https://git.uibcdf.org/MolI/bindingmt/issues/129)
tracks mapped pose comparison.

The [Hsp90α crystals](../docs/content/cookbook/hsp90_water_replacement.ipynb)
show the original Asn51 water position occupied by a nitrile in
4FCQ and 4FCR. A second water keeps all three contacts. Both
short contacts fail the 120° nitrile approach test. The [record](archive/hsp90_water_replacement.md#measured-comparison)
distinguishes position, proton assignment and direction. The
[checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#hsp90-water-replacement--2026-12-29)
include independent map samples and symmetry mates.

In [concanavalin A](../docs/content/cookbook/cona_water_retention.ipynb)
a water connects the extended sugar to Asn14, Asp16 and Arg228
in all four 3D4K copies at 3.5 Å. A 1.2 Å sphere on the 1CVN
water recovers 16/16 local fits and 8/16 whole-protein fits.
The [measurements](archive/cona_water_retention.md#measured-comparison)
and [checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#concanavalin-a-water-retention--2026-12-29)
separate path retention from positional overlap in two crystals.

The [FKBP51 lesson](../docs/content/cookbook/fkbp51_methyl_water.ipynb)
finds a methyl at 2.50–2.52 Å from the 7APQ water. In 7APW,
a nearby water enters the larger sphere but loses the two-water
path to Gln85 at 3.5 Å. The [record](archive/fkbp51_methyl_water.md#measured-comparison)
separates the minor ligand conflict, the additional CCD bond
change in 7APS and the [recognition question](https://git.uibcdf.org/MolI/molsysmt/issues/822).
The [checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp51-methyl-comparison--2026-12-29)
cover both unit policies, maps and neighboring waters.

**Next hydration step.** The [paired starts](pending_proposals/fkbp51_starting_waters.md)
retain 7APQ B as a conflict. Resolve protein alternatives, hydrogens
and ligand parameters before simulating 7APQ A and 7APW.
Keep galectin as the explicit ligand bridge control.

## Flexible receptor cookbook — 2026-12-28

The [crystal exercise](../docs/content/cookbook/lysozyme_crystal_contrast.ipynb)
and [187L exercise](../docs/content/cookbook/lysozyme_elastic_probes.ipynb)
run from the checkout. The [crystal contrast](dynamics_and_msm.md#crystal-contrast-result--2026-12-28)
holds the disk and two poses fixed. Benzene passes throughout. Two
Val111 clashes veto n-hexylbenzene in 4W52 A and 4W59 B. It fits
4W59 A. [Verification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#flexible-receptor-cookbook--2026-12-28)
includes replay of saved notebook outputs and both unit policies.
The outcome concerns these poses. Solvent access and binding remain
unresolved.

The [new case](../docs/content/validation/fkbp12_ensemble.md)
adds a stable experimental feature and a separate FKBP12 ensemble.
All accepted proposals remain in the initial geometric class.

## Whole-protein clearance on 187L — 2026-12-28

The [validation case](../docs/content/validation/flexible_receptors.md#does-the-rest-of-the-protein-leave-these-points-clear)
and [measurement record](dynamics_and_msm.md#whole-protein-clearance-and-signed-modes--2026-12-28)
show two of five centers clear on every original model and every
signed displacement of modes 0, 2 and 5. The exclusions on Gly107 O
and Phe114 O each contain an entire required sphere. One displacement
reproduces an earlier proposal. The [checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#187l-clearance--2026-12-28)
cover two unit policies and an independent readback. Keep the 35 local
exclusions in the saved models distinct from the whole-protein diagnostic.
No pose, opening, kinetic or enrichment claim follows.

## Pharmacophore state trajectories — 2026-12-28

The [MSM research plan](pharmacophore_msm_plan.md) defines states from
time-ordered pharmacophores. Protein conformational clustering supplies
a comparator. The [first deliverable](archive/pharmacophore_state_trajectory.md)
under [Forgejo #202](https://git.uibcdf.org/MolI/pharmacophoremt/issues/202)
is a synthetic replay with exact counts at two lags. [Metabasis #5](https://git.uibcdf.org/MolI/metabasis/issues/5)
shares the counting control. [Local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#pharmacophore-msm-plan--2026-12-27)
cover the plan and expected counts. The [later replay](archive/pharmacophore_state_trajectory.md#measured-comparison)
adds provider evidence.

Both plans now share a [comparison method proposal](pharmacophore_space.md)
and [reference system register](flexible_receptor_plan.md#reference-systems-and-their-roles).
The [review](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#pharmacophore-space--2026-12-27)
adds checks for censored transitions and separates compression from
selection. [Elastic coverage](flexible_receptor_plan.md#can-elastic-modes-cover-the-md-basins)
requires independently supported MD basins.

The [comparison audit](pharmacophore_comparison_audit.md) and
[106 selected tests](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#pharmacophore-partitions--2026-12-27)
include the first synthetic trials of prototype assignment, k-means
and grid patterns. Moving the grid origin merged both groups. Joint
representations kept the crossed alternatives distinct. The four native
hypotheses were reopened from JSON. The [three methods](pharmacophore_space.md#three-ways-to-assign-microstates)
remain under study.

The [revised study sequence](pharmacophore_msm_plan.md#order-of-experiments)
adds a [four-state process](pharmacophore_msm_plan.md#four-pharmacophores-and-two-basins)
where the best two geometric medoids lose the slow exchange. The
[analytical checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#pharmacophore-study-design--2026-12-28)
cover the expected probabilities and counts. No kinetics were fitted.

The [December 31 study](archive/pharmacophore_basins.md#measured-comparison)
extends that analytical control. Elastic path order supplies no
transition counts.

## Common receptor preparation — 2026-12-27

[MolSysMT #799](https://git.uibcdf.org/MolI/molsysmt/issues/799) supplied
one mapped protein and state for the [187L comparison](../docs/content/validation/flexible_receptors.md).
The reference, two elastic alternatives and two later trajectory frames
retained all five probe positions within 0.5 Å. The largest shift was
0.093 Å at Leu84. All 120 earlier MD centers were reproduced by automatic
recognition after fitting. The motion is small and MD covers only 0.02 ps.

The [receipt](dynamics_and_msm.md#shared-187l-result--2026-12-27)
covers fresh provider exports, both unit policies and the original
and repeated runs. The [literature review](dynamics_and_msm.md#literature-and-implementation-choices--2026-12-27)
separates receptor proposals and ligand observations. All 228
[selected tests](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#one-187l-receptor--2026-12-27)
and strict HTML passed. Full source and installed checks remain due.

The [flexible receptor plan](flexible_receptor_plan.md) separates
describing a site, evaluating placed poses and testing screening on
unseen series. It also defines an independent study of observed ligand
interactions in MD. [Local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#flexible-receptor-plan--2026-12-27)
cover the plan and existing controls. The [paired clearance table](evidence/187l_clearance_20261228.csv)
extends this comparison under a separate run identity.

## Flexible receptors and later poses — 2026-12-27

The [flexible receptor study](../docs/content/validation/flexible_receptors.md)
preserves a model for each structure. Native generation identified five
donor pairs on the 181L reference and each of three elastic samples.
The three frames of 187L use explicit geometric probes. The TPR has
partial connectivity. Neither series establishes accessibility or
equilibrium populations.

The [5X72 diagnostic](../docs/content/validation/5x72_first_match.md)
found the seven later P59 recoveries using center distance alone.
The disk with exclusions also chose nine poses outside the cutoff and
abstained eight times. No successful first pose was at risk. Keep the
public score and all docking work in their existing components.

[Fresh reconstructions](receptor_ensemble_screening.md#replay-of-the-two-receptor-controls)
reproduced the per-policy outputs. All 416 [selected tests](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#receptor-geometry-and-5x72--2026-12-27)
and strict HTML passed. Full source, installed and release checks remain open.

**Follow-up in the [common 187L comparison](#common-receptor-preparation--2026-12-27).** Qualify a single prepared receptor and site
for the static reference, elastic modes and a trajectory. Check the
topology and N–H correspondence with [MolSysMT #799](https://git.uibcdf.org/MolI/molsysmt/issues/799),
the displacement and hydrogen treatment with [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13)
and the site mapping with [BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103).
Require whole structures and an explicit local alignment before
testing the [same poses on each model](dynamics_and_msm.md).

## First retained benzene pose — 2026-12-27

The [comparison](receptor_ensemble_screening.md#benzene-filter-results--2026-12-27)
now has verified mappings for all [29 original benzene poses](evidence/181l_benzene_filter_20261227.csv).
The first match retained all 13 original first-pose recoveries. It
abstained in the one job without a recovered pose. The companion uses
BindingMT's preparation and storage recipes on the captured study.
It leaves docking, ranking and the original archive unchanged.

The [two reconstructions](receptor_ensemble_screening.md#evidence-for-the-filter)
reproduced all 36 reports in each unit policy. The 34 remaining
para-xylene poses are unassessed. The [local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#benzene-filter--2026-12-27)
passed 209 selected tests and the strict HTML build. Full source,
installed and release checks remain pending.

The [5X72 follow-up](#flexible-receptors-and-later-poses--2026-12-27)
identified first-pose misses with later recovery. Neither 181L nor the
[1HSG and 1STP panel](https://git.uibcdf.org/MolI/bindingmt/src/commit/41857c75ada5a2b4ad937f3b8d780cc0fd2c062d/devguide/validation/data/panel_diagnostics_2026-12-26/README.md)
had such a search. The [distance-only control](pharmacophore_strategy.md#order-of-work-and-acceptance)
explained every gain.

## Fixed BindingMT poses — 2026-12-27

The [181L comparison](../docs/content/validation/181l_pose_annotations.md)
preserves all [70 original poses](evidence/181l_annotations_20261227.csv)
in order. Two benzene and six para-xylene poses matched. One para-xylene
pose missed the aromatic disk. The other 61 lacked a saved binding.
The [independent checks](receptor_ensemble_screening.md#fixed-181l-pose-results--2026-12-27)
reproduced the nine decisions and the full ledger under two unit
policies. The initial angstrom read failed and was reported to
[BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103).
Only that reader used a scoped nm context. Docking and ranking are unchanged.

The [local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fixed-181l-poses--2026-12-27)
covered 198 selected tests, the strict documentation build and the
shared run archive. Ruff, the index, six reporting tests, 18 archive
tests and local link checks passed. Full source and installed checks
remain pending.

After the [BindingMT reader fix](https://git.uibcdf.org/MolI/bindingmt/commit/41857c75ada5a2b4ad937f3b8d780cc0fd2c062d),
both original ledgers and their native reports reproduced byte for byte
with a direct read. The driver no longer changes the caller's length policy.
Separately, a facilitator can [observe first-time use](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session)
with the untouched participant task.

## Caffeine query edit — 2026-12-27

The [worked example](../docs/content/cookbook/edited_caffeine_query.md)
tightened one site from 0.15 to 0.05 nm. Aspirin kept its score by
exchanging the first two assigned atoms. The PharmacophoreMT panel
under Add-ons now explains the saved search, assignments and missing
sites. Python and the panel recovered two pending entries and produced
identical full reports with matching attribution settings. The
[receipt](guided_expert_journey_receiving.md#edited-caffeine-results--2026-12-27)
includes a separate three-failure control and the original mismatches.
The labels check query origin only.

The [local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#edited-caffeine-task--2026-12-27)
passed six browser controls and the five cookbook cells. Of 444 pytest
cases, two discovery checks failed on OpenCASTp in the shared environment.
All 444 passed in a temporary environment without it. The strict HTML
build, local links, Node syntax, Ruff, index, six reporting tests and
18 archive tests passed. Full source, installed and release checks
remain open.

## Fixed CDK2 sites — 2026-12-27

On the [same 4,608 poses](../docs/content/validation/cdk2_fixed_sites.md),
contacts first recovered ten of the 17 files with an eligible close pose.
The directed donor rule recovered four. None of its 18 matches was close.
The [decision](pose_inspection_plan.md#decision-on-the-added-site--2026-12-27)
keeps the public score unchanged. BindingMT continues to own docking.

The [execution record](receptor_ensemble_screening.md#fixed-cdk2-sites--2026-12-27)
preserves the frozen choices, source identities and failed strict check.
Independent geometry changed ranks or ties in 13 files and kept the same
five structures in all 288 lists. The [local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fixed-cdk2-sites--2026-12-27)
used one editable provider. Full source and installed checks remain pending.

## Scientific design review — 2026-12-27

The [review](pharmacophore_strategy.md) and [inventory](capability_inventory.md#capability-review--2026-12-27)
compare PharmacophoreMT `3436eff` with BindingMT `e4bba9a4`. Keep feature
alignment and hypothesis evaluation here. BindingMT owns docking. This
increment changes developer documentation only. The [roadmap](roadmap.md#priorities-after-the-scientific-review--2026-12-27)
keeps guided and expert use and future pose annotation distinct from the
research question.

The [focused checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#scientific-design-review--2026-12-27)
passed 50 tests. Local review verified the new links, both transfer table
hashes, the paired choices and the baseline counts. Full source and installed
coverage remain pending.

The [fixed-pose protocol](pose_inspection_plan.md#comparing-hypotheses-on-fixed-cdk2-poses)
was the first experiment proposed in this review. Its results are above.

## CDK2 combined motions — 2026-12-27

With the existing tilts and a 1.5 Å center limit, [all twelve
compounds](../docs/content/validation/cdk2_inspection_transfer.md#can-the-sampled-tilts-work-if-we-change-both-the-center-and-the-turn)
can reach 2 Å and clear both proteins. N20 needs a different
turn at its fitted center. These fits used the crystal. The
original five choices recovered zero compounds in this arm.
The [proposal to vary centers and turns](pose_inspection_plan.md#next-test-at-96-placements)
at 96 placements remains deferred.

The [independent replay](receptor_ensemble_screening.md#cdk2-combined-motions--2026-12-27)
checked all 4,608 positions and 258 alternate angle searches.
All 273 selected tests passed per provider. OpenFF dependencies
remain incomplete and [full coverage](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-combined-motions--2026-12-27)
is pending.

## CDK2 turns at frozen centers — 2026-12-27

Among four earlier misses only 292 reaches 2 Å with a [turn
alone](../docs/content/validation/cdk2_inspection_transfer.md#can-a-turn-alone-recover-a-missed-pose).
Of 273 close minima, 208 clear both proteins. Another angle works
for 36 more starting positions. All 29 remaining vetoes hold over
the whole circle. The crystal determined these turns. Keep the
original choices and score.

The [independent replay](receptor_ensemble_screening.md#cdk2-turns-at-frozen-centers--2026-12-27)
checks all 4,608 placements. All 257 selected tests passed per
provider. OpenFF dependencies remain incomplete and [full coverage](pending_bugs/full_ci_routes_and_skipped_push_recovery.md)
is pending.

## CDK2 tilt at 96 placements — 2026-12-26

At 1.5 Å, [tilting the rings](../docs/content/validation/cdk2_inspection_transfer.md#does-tilting-the-ring-help-at-96-placements)
reduced recovery in five choices from three compounds to zero.
Both 4 Å searches recovered LZ7 and N69. Of the four earlier
misses only LZ9 can reach 2 Å by translating one of the sampled
orientations. This diagnostic uses the crystal and ignores
clearance. Keep the original comparator and public score.

The [replay](receptor_ensemble_screening.md#cdk2-tilt-at-96-placements--2026-12-26)
checks 4,608 placed structures and their translation bounds.
All 234 selected tests and five table checks passed per provider.
Full qualification remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

## CDK2 parallel ring limits — 2026-12-26

The same [33 of 48 conformers](../docs/content/validation/cdk2_inspection_transfer.md#does-a-wider-center-limit-help-parallel-rings)
can reach 2 Å with parallel rings at either center limit. For
292 and LZ9 a 1.5 Å limit already permits a close placement
that clears both proteins. For 2A6 and N20 even 4 Å cannot
compensate for the parallel orientation. The [replay](receptor_ensemble_screening.md#cdk2-parallel-ring-limits--2026-12-26)
checks 2,096 minima and 4,608 original positions. All 222 selected
tests passed per provider, plus two offline table checks. Full
qualification remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

## CDK2 disk and protein at the free fits — 2026-12-26

At least one [crystal-guided fit](../docs/content/validation/cdk2_inspection_transfer.md#which-free-fits-pass-the-disk-and-protein-checks)
meets the 2 Å cutoff, ATP disk and 1HCK clearance for 30 conformers
across ten compounds. They include 2A6, N20, 292 and LZ9, missed
by all four original searches. DTQ and LZ5 fail at the free
fits despite passing in the original searches. The [replay](receptor_ensemble_screening.md#cdk2-disk-and-protein-at-the-free-fits--2026-12-26)
checks all 224 fits. All 214 selected tests passed with each
provider. Full qualification remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

## CDK2 conformations and placement — 2026-12-26

In the [free fit diagnostic](../docs/content/validation/cdk2_inspection_transfer.md#how-close-could-the-starting-conformers-get),
43 of 48 conformers can reach 2 Å. Only 17 did so in the original
searches. All twelve ligands have at least two compatible conformers.
The [independent replay](receptor_ensemble_screening.md#cdk2-conformer-results-and-replay--2026-12-26)
verified 224 fits and all 4,608 pose errors. All 208 selected
tests passed with each provider. Full qualification remains
[pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

The free fits use the reference without enforcing pocket constraints.
The [disk and protein check](#cdk2-disk-and-protein-at-the-free-fits--2026-12-26)
evaluates those positions.
Keep these diagnostics separate from the five choices and public score.

## Second CDK2 panel — 2026-12-26

On [twelve new compounds](../docs/content/validation/cdk2_inspection_transfer.md),
reserving one of five places changed eight choices and recovered
exactly the same 11 poses in ten of 48 files as taking contacts
first. The four searches per ligand reuse conformers and some
ligands share scaffolds. Public scoring is unchanged.

The [independent replay](receptor_ensemble_screening.md#second-cdk2-panel-results-and-replay--2026-12-26)
checks all [48 pairs](evidence/cdk2_transfer_20261226.csv) and
4,608 pose errors. All 200 selected tests passed with each provider.
Full qualification remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

In 28 files no generated pose reached 2 Å. The [conformer
diagnostic](#cdk2-conformations-and-placement--2026-12-26) tests
whether any rigid placement could have reached that threshold.

## Sharing five CDK2 inspection places — 2026-12-26

With shared donor priority and decreasing minimum separation,
[reserving one place](../docs/content/validation/cdk2_pose_inspection.md#should-we-reserve-a-place-for-a-pose-without-a-contact)
for a pose without a contact raises coverage from nine to ten of
16 files. It adds NW1 with both motions. Close poses fall from
18 to 16 in 80 choices. No fixed split covers OLO and all four
CMG files together. The four compounds were already known and
public scoring is unchanged.

The [independent replay](receptor_ensemble_screening.md#contact-split-results-and-replay--2026-12-26)
verified [384 lists](evidence/cdk2_contact_splits_20261226.csv).
All 194 selected tests passed with each provider. Full qualification
remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

The [second CDK2 panel](#second-cdk2-panel--2026-12-26) tests the
same four plus one split without adjusting it to the new compounds.

## CDK2 contact priority — 2026-12-26

With five choices per file, [separation alone](../docs/content/validation/cdk2_pose_inspection.md#what-if-we-remove-contact-priority)
recovers turned NW1, turned OLO and NW1 with both motions but loses
all four CMG files relative to shared donor priority. Coverage falls
from nine to eight of 16 files and recoveries from 18 to 14 of 80
choices. In file order, coverage falls from nine to six. These
searches reuse four compounds. Public scoring is unchanged.

The [independent replay](receptor_ensemble_screening.md#contact-priority-results-and-replay--2026-12-26)
verified all 611 matches and [128 paired comparisons](evidence/cdk2_contact_priority_20261226.csv).
All 188 selected tests passed with each provider. Full qualification
remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

The [six allocations](#sharing-five-cdk2-inspection-places--2026-12-26)
divide five choices between poses with and without contacts.

## CDK2 contact ties — 2026-12-26

In the [tie-break study](../docs/content/validation/cdk2_pose_inspection.md#can-a-different-tie-break-rescue-missed-poses),
putting the largest minimum separations first raises recoveries
within five choices from 12 to 18 with shared priority and from
10 to 17 with either contact. Each still covers nine of the 16
files from four placement schemes per compound. Neither rule can reach a
close NW1 pose in five with both motions. Public scoring is unchanged.

The [independent check](receptor_ensemble_screening.md#contact-tie-results-and-replay--2026-12-26)
recomputes all 3,072 minima and [64 paired comparisons](evidence/cdk2_contact_ties_20261226.csv).
All 182 focused tests passed with each provider. Full qualification
is [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

The [contact priority comparison](#cdk2-contact-priority--2026-12-26)
removes grouping from both orders on the same primary matches.

## CDK2 at 96 placements per compound — 2026-12-26

In the [fixed-budget comparison](../docs/content/validation/cdk2_pose_inspection.md#what-changes-with-only-96-placements),
turning OLO at fixed ring centers gives two close poses at ranks 11
and 17. Combining the turn with a shift gives one at rank 8. Across
all four compounds the combined change raises eligible recoveries
from 9 to 14 but reduces recoveries in five choices per compound
from 5 to 1 with shared priority. This is one schedule on known
ligands. Public scoring and APIs are unchanged.

The [independent verification](receptor_ensemble_screening.md#fixed-budget-results-and-replay--2026-12-26)
covers 1,536 RMSDs and [all 64 lists](evidence/cdk2_placement_20261226.csv).
All 176 focused tests passed under each provider. Full validation
remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

The [tie-break study](#cdk2-contact-ties--2026-12-26) varies the order
within each contact group, holding all poses and exclusions fixed.

## Donor identity and sampling — 2026-12-26

The [rotation experiment](../docs/content/validation/cdk2_pose_inspection.md#do-both-contacts-need-the-same-donor)
found [95 cases](evidence/disjoint_donors_20261226.csv) where different
atoms make the two contacts. Giving a common atom priority changed
four first choices. CDK2 recovery counts at one and five and first
recovery ranks stayed fixed. The three T4 compounds have no reference
here. We kept the public score and API unchanged.

The [independent check and replay](receptor_ensemble_screening.md#donor-identity-results-and-replay--2026-12-26)
cover 898,560 receptor decisions and 138,240 CDK2 RMSDs. All 170 focused
tests passed under each MolSysMT provider. Full validation remains
[pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

OLO reached 1.801 Å in the larger search. Its original 96 placements
all missed 2 Å. The [fixed-budget comparison](#cdk2-at-96-placements-per-compound--2026-12-26)
uses one angle per structure index.

## Secondary receptor acceptance — 2026-12-26

The [three-order comparison](../docs/content/validation/cdk2_pose_inspection.md#what-does-the-second-receptor-contribute)
isolates the second receptor's clash test across 571 primary matches.
It accounts for the NW1 gain, moving the first recovery from third
to second. All seven 3HUA contacts pass both screens. Shared priority
improves the first RMSD there but drops one recovery in five.
The [81 rank changes](evidence/secondary_acceptance_moves_20261226.csv)
and [independent checks](receptor_ensemble_screening.md#secondary-acceptance-results-and-replay--2026-12-26)
cover all nine compounds. Six have reference structures. All 164
focused tests passed under each MolSysMT provider. Public APIs and
scoring are unchanged. Full coverage remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

All 67 poses with contacts in both proteins share a donor here.
The [rotation experiment](#donor-identity-and-sampling--2026-12-26)
tests the missing case.

## Donor priority in CDK2 — 2026-12-26

In the [CDK2 case](../docs/content/validation/cdk2_pose_inspection.md)
both rules recover one of four compounds on the first choice and
three in five choices. Shared priority moves NW1's first recovery
from third to second and adds a pose at 1.9993 Å. OLO has no
generated pose within 2 Å. The four compounds share a protein pair.
Scores and public APIs are unchanged.

The [protocol](pose_inspection_plan.md#cdk2-panel-before-placement--2026-12-26)
and [choices](pose_inspection_plan.md#cdk2-choices-before-reference-readback--2026-12-26)
precede the corresponding measurements. The
[verification and replay](receptor_ensemble_screening.md#cdk2-results-and-replay--2026-12-26)
cover 384 poses in two receptors. All 159 focused cases passed with
each MolSysMT provider. Full validation of this head remains pending
under [#9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

The [secondary receptor comparison](#secondary-receptor-acceptance--2026-12-26)
follows this study on both exposed panels.

## Shared donor priority — 2026-12-26

The [thirteenth notebook](../docs/content/cookbook/lysozyme_donor_priority.ipynb)
compares two orderings of the same 417 primary matches. In 3HUA,
shared priority puts index 40 first (0.912 Å). A single group for
contacts in either protein starts with 26 (1.729 Å) and replaces
63 with 56 in the first five. Recoveries rise from 3/5 to 4/5
with the same best RMSD. The two 3HUQ lists coincide.

The [independent check](receptor_ensemble_screening.md#shared-donor-priority-results-and-replay--2026-12-26)
reproduces the one- and five-pose choices and the counts across all
5,040 orders of seven qualifying 3HUA poses. At five places the
counts tie in 3,696 orders. All 155 focused tests passed with each
MolSysMT provider. The original screens and public APIs are unchanged.
Full validation remains pending under [#9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

The [CDK2 comparison](#donor-priority-in-cdk2--2026-12-26) follows
this control with a separate receptor pair and four reference poses.

## Five poses from paired donor contacts — 2026-12-26

The [twelfth notebook](../docs/content/cookbook/lysozyme_paired_donors.ipynb)
compares three inspection rules on the same 417 primary matches.
For 3HUA, file order recovers 0/5 poses within 2 Å, the 1LGU donor
window recovers 1/5 and the paired list recovers 3/5. Both donor
rules start with index 40 at 0.912 Å. The two extra recoveries,
26 and 51, qualify only through 1LI2. The three 3HUQ lists coincide.

The [selection record](pose_inspection_plan.md#choices-before-reference-readback--2026-12-26)
precedes crystal readback. The [independent check](receptor_ensemble_screening.md#paired-donor-results-and-replay--2026-12-26)
covers 960 decisions, all 15 lists and 288 crystal errors. The same
155 focused source tests passed under both MolSysMT providers.
No score, exclusion, public API or default changed. Full validation
of this head remains pending under [#9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

The [shared donor control](pose_inspection_plan.md#shared-priority-control-before-reference-readback--2026-12-26)
continues this comparison on the same primary pool.

## T4 ring rotation and pose inspection — 2026-12-26

The [eleventh notebook](../docs/content/cookbook/lysozyme_ring_rotation.ipynb)
turns rigid JZ9 at two exact ring centers in 1LGU and aligned 1LI2.
At the JZ9 center, 110 of 360 angles put NAG within 2.5–3.5 Å of
Gln102 OE1 and keep the nearest carbons at least 2 Å apart in both
proteins. At the phenol center none do. Only 19 at JZ9 also reach
both unrotated carbon minima. That comparison uses the known crystal
orientation. No screening decisions, scores or APIs changed.

The [independent reconstruction and replay](receptor_ensemble_screening.md#ring-rotation-results-and-replay--2026-12-26)
cover 1,440 combinations. All 140 focused source tests passed with
both the pilot and active MolSysMT providers. Full validation of
this head remains pending under [#9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

The [seven-row inspection control](pose_inspection_plan.md#first-control-and-acceptance-criteria)
checks the ordering rule used in the paired donor comparison above.

## MolSysViewer View migration — 2026-12-25

The optional constructor and DepDigest now use `View` and
`molsysviewer_View` without aliases. The [receiving record](viewer_addon_workflow.md#receiving-the-view-class--2026-12-25)
lists the tested source pair and 13 passing cases, including placement
isolation between views. Historical pins and receipts remain unchanged.
Next check a live tab switch with a pending placement. Installed and
full CI coverage remain pending under the existing qualification and
[CI recovery](pending_bugs/full_ci_routes_and_skipped_push_recovery.md)
work. The T4 rotation results are recorded above.

## T4 ring centers and sampled offsets — 2026-12-14

The [tenth notebook](../docs/content/cookbook/lysozyme_ring_centers.ipynb)
found that only indices 0–3 start at the phenol center. The other
92 retain their scheduled displacements. The
[corrected comparison](receptor_ensemble_screening.md#correction-after-checking-the-original-centers)
tests the phenol and JZ9 centers both with and without these offsets.

Moving to the exact JZ9 center lengthens the shortest carbon distance
in both proteins for all seven original low-RMSD poses. Across all 96
generated poses, counts below 2 Å rise from 43 to 48 in 1LGU and
from 41 to 51 in 1LI2. Only generated indices 40 and 56 reach the
JZ9 reference minimum in both proteins at that center. The
[independent check and replay](receptor_ensemble_screening.md#ring-center-results-and-replay--2026-12-14)
cover 1,540 minima. No screening decisions, exclusions or API changed.

The [rotation protocol](receptor_ensemble_screening.md#decision-before-measuring-the-rotations)
continues this study with the crystal shape and ring plane fixed.

## Ligand shape and placement — 2026-12-14

The [ninth notebook](../docs/content/cookbook/lysozyme_shape_and_placement.ipynb)
places the JZ9 crystal geometry at each original tetrahydroindole
position. All 96 carbon minima in each protein remain below that
protein's transferred JZ9 minimum. With a nine-atom fit, 40 of 43
originally short placements in 1LGU and 35 of 41 in 1LI2 still
have a carbon pair below 2 Å. For the reverse exchange, fitting
the four generated shapes at the crystal position gives minima of
2.940–3.212 Å in 1LGU and 3.117–3.130 Å in 1LI2.

The [fit checks and replay](receptor_ensemble_screening.md#shape-and-placement-results-and-replay--2026-12-14)
cover both the nine-atom and five-atom fits and 594 minima.
Individual contacts depend on the fitting atoms. The known crystal
ligand has occupancy 0.50. The exercise leaves the API, exclusions,
screening decisions and inspection lists unchanged.

The [center comparison](#t4-ring-centers-and-sampled-offsets--2026-12-14)
holds each orientation fixed during translation.

## Carbon contacts across all 96 placements — 2026-12-12

The [eighth notebook](../docs/content/cookbook/lysozyme_carbon_distribution.ipynb)
finds a carbon pair below 2 Å in 30 of 83 accepted tetrahydroindole
placements in 1LGU and 30 of 84 in 1LI2. Of 82 accepted in both, 27
have such a contact in both. Only index 26 combines this contact with
a crystal RMSD at most 2 Å. Each protein's transferred JZ9 has a
longer minimum carbon distance than all 96 generated placements.

The [verification and replay](receptor_ensemble_screening.md#carbon-distribution-results-and-replay--2026-12-12)
reproduce the 192 decisions, all seven five-pose lists and the
measured distributions. The sub-2 Å comparison is descriptive.
The original 1.2 Å exclusions, ranking rules and API are unchanged.

The [geometry exchange](#ligand-shape-and-placement--2026-12-14)
uses the same JZ9 mapping and both original proteins.

## Short contacts in T4 lysozyme — 2026-12-12

The [seventh notebook](../docs/content/cookbook/lysozyme_short_contacts.ipynb)
traces ligand atom 6 to JZ9 CAD. Its distance to Val103 CG2 in 3HUA
falls from 3.542 Å in the deposited complex to 1.828 Å at index 26.
At index 51 the CAI–Ala99 CB distance falls from 3.509 to 2.558 Å.
Index 40 has the largest minimum carbon separation of the three in
each protein. The original screening decisions and API are unchanged.

The [independent check and replay](receptor_ensemble_screening.md#short-contact-results-and-replay--2026-12-12)
cover 372,960 distances under two Cα alignments. Both preserve the
nearest atom identities. JZ9 has occupancy 0.50. Neither protein
alternate label specifies a unique partner for this ligand.

The [full distributions](#carbon-contacts-across-all-96-placements--2026-12-12)
place these examples alongside the rejected placements and the
transferred control.

## Two T4 receptor exclusion sets — 2026-12-11

The [sixth notebook](../docs/content/cookbook/lysozyme_paired_receptors.ipynb)
replays 480 placements on each observed protein. Both 3HUA indices
26 and 51 pass the 1LI2 exclusions and retain the first two directional
slots. The two crystal ligands keep their five choices from the
oxygen-only baseline. Across all five compounds nine placements gain a
match and twelve lose one. Eight losses involve Gln102 OE1.

The [paired check](receptor_ensemble_screening.md#paired-exclusion-results-and-replay--2026-12-11)
reproduces the 1LGU ledger and verifies every reported clash against
all 1,290 observed heavy atoms in each protein. Both deposits lack
residues 163 and 164. No activity or physical packing claim follows.
The package API is unchanged.

At 3HUA index 26, ligand carbon 6 lies only 1.915 Å from 1LI2 Val103
CG2. The [contact comparison](#short-contacts-in-t4-lysozyme--2026-12-12)
keeps the original 1.2 Å veto for reproduction.

## Ligand hydrogen sensitivity — 2026-12-11

The [fifth T4 notebook](../docs/content/cookbook/lysozyme_h11.ipynb)
reproduces the four tetrahydroindole conformers and all 96 placements.
N4–H11 moved rigidly with the ligand. Rebuilding H11 in the same
chemical state changed its position by 0.031–0.040 Å. None of the 83
matches crossed the angular threshold with either OE1 position. Index
40 remains below 130°. All directional lists retain their original five
indices. This result concerns two modeled hydrogen placements.

The [audit and replay](receptor_ensemble_screening.md#h11-results-and-replay--2026-12-11)
cover 288 independent heavy-atom fits, 498 angles, 96 crystal errors
and both placement controls. The 1LI2 oxygen comparison still uses
1LGU steric vetoes. No public API or package behavior changed.

The [paired receptor protocol](receptor_ensemble_screening.md#paired-receptor-exclusions--2026-12-11)
keeps the original H positions fixed.

## Gln102 position sensitivity — 2026-12-11

The [fourth T4 notebook](../docs/content/cookbook/lysozyme_oe1_position.ipynb)
changes only the Gln102 OE1 position. The aligned oxygen from 1LI2
lies 0.327 Å from the one in 1LGU. In the five directional choices
for 3HUA the number within 2 Å rises from zero to two. For distance
alone it rises from one to four. The donor-free 3HUQ control keeps
the same five indices. The three assay nondetections retain preferred
placements. The original receptor vetoes still apply throughout.

The [paired comparison and replay](receptor_ensemble_screening.md#oe1-position-results-and-replay--2026-12-11)
include an independent alignment, 1,636 triplets, 20 lists and 288
crystal comparisons. The result measures sensitivity to one coordinate.
It cannot establish a preferred receptor or a general ranking rule.

The [hydrogen audit](receptor_ensemble_screening.md#tetrahydroindole-donor-geometry--2026-12-11)
keeps these two OE1 positions fixed.

## Gln102 contact preference — 2026-12-11

The [third T4 notebook](../docs/content/cookbook/lysozyme_gln102.ipynb)
keeps the 417 matches and five inspections per compound. The 2.5–3.5 Å
donor distance preference puts the closest 3HUA pose first (index 40,
0.912 Å crystal RMSD). Adding the 130° minimum removes both preferred
poses. Index 40 measures 123.99° and index 51 misses the distance window
by 0.012 Å. The donor-free 3HUQ control keeps its original four hits.
The three assay nondetections all have geometrically compatible poses.

The [measurements and replay](receptor_ensemble_screening.md#gln102-results-and-replay--2026-12-11)
cover an independent check of 818 triplets and 288 crystal comparisons.
The receptor lacks a declaration of complete connectivity. This local
test uses the deposited amide assignment and ligand H coordinates.
It does not establish a physical bond, a ranking default or activity.

The [position comparison](receptor_ensemble_screening.md#sensitivity-to-the-position-of-oe1--2026-12-11)
keeps these measurements as its baseline.

## Diverse pose selection — 2026-12-11

The [second T4 notebook](../docs/content/cookbook/lysozyme_pose_diversity.ipynb)
uses the same 417 accepted placements and five inspections per compound.
Greedy farthest-first selection improved representation in four of five
compounds relative to file order. It retained the first 3HUQ hit and
still missed 3HUA. Only 8 of 76 distant 3HUA starts led to a close pick
in the next four positions. Keep diversity for inspecting alternatives.
These two exposed crystal examples do not justify a new ranking API.

The [results and replay](receptor_ensemble_screening.md#diversity-results-and-replay--2026-12-11)
cover both Jupyter runs, the independent check of 17,202 distances
and all 417 lists, and a chemical symmetry control. The first notebook
and its archive remain unchanged.

The [contact protocol](receptor_ensemble_screening.md#optional-gln102-contact--2026-12-11)
retains these lists for comparison.

## Applied pilot in T4 lysozyme — 2026-12-11

Start with the [executed notebook](../docs/content/cookbook/lysozyme_pose_selection.ipynb)
and its 3HUA overlay in section 6.
The user decision is which five accepted poses to inspect per compound.
The rebuilt 1LI2/1LGU query reproduced all 480 oriented decisions for
the five primary compounds. Coverage tied at one on 417 matches and
63 steric vetoes. Ordering matches by assigned ring distance recovered
3HUQ within 2 Å and missed 3HUA, just like file order. The results
use an exposed panel and precomputed placements. The API is unchanged.

The 18 code cells ran in Jupyter. The separate coordinate check verified
the exclusions, shortlists and reported distances. All 79 targeted
source tests and 24 reporting and archive tests passed. The executed notebook,
strict HTML build and shared data checks are documented in the
[pilot record](receptor_ensemble_screening.md#five-pose-results-and-replay--2026-12-11).
The tested development wheel avoids the stale editable build stamp.
Exact-head CI, public distribution and the first-time addon session keep
their separate scope.

The [diversity protocol](receptor_ensemble_screening.md#five-diverse-poses--2026-12-11)
preserves this comparison as the baseline.

## Pause and applied pilot — 2026-12-05

The active receptor comparison is complete. Independent verification of
the L99A/M102Q run reproduced all 1,152 decisions and the reference
RMSDs. Aromatic orientation improved the two primary crystal-pose
recoveries. The three assay nondetections had a geometric hit in both
arms, with more accepted placements after orientation. The original
run and the verification retain distinct manifests in the shared area.
[Results and replay](receptor_ensemble_screening.md#polar-cavity-placement-results--2026-12-05)

The [capability report](../docs/content/about/what.md), [worked cases](../docs/content/showcase/index.md)
and [validation index](../docs/content/validation/index.md) record the
implemented workflows, molecular systems, tests and benchmarks available
for an applied pilot. Pick a molecular system, a prepared candidate set
and a decision the analysis should support. Record the input criteria
and expected outputs, then work from model construction through screening,
failure review and inspection of the saved results. Use that session to
prioritize changes to the library.

The closeout passed 67 prepared-workflow, CCD and pose-evaluation tests
and 24 reporting and archive tests. The HTML build passed with Sphinx
warnings treated as errors. Local links in the rendered catalog and
lysozyme case were checked.

The registry, Python policy review and native-dependency work are
already represented in `main`. The two earlier chemical-domain
receiving branches remain historical. The corrected receiving was
integrated and closed in the [chemical-domain record](chemical_domain_receiving.md#source-adoption-integrated--2026-11-03).

The exact-head qualification and publication gates, the
[first-time addon participant session](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session)
and [larger receptor studies](receptor_validation_evidence_review.md)
retain their own conditions. RCSB still listed all ten indole structures
`29NF`–`29NO` as unreleased (HPUB) on December 5. Continue that extension
when the source structures are released.
[RCSB holdings status](https://data.rcsb.org/rest/v1/holdings/status/29NF)

## Shared development data — 2026-12-01

The project data root for both maintainers is
`/fast_data_2/MolI/pharmacophoremt/local_data/`, with group `moli-users`.
For the migrated workspaces in older records, replace the former checkout's
`build/` prefix with this data root. The relative paths within each workspace
and the original evidence records retain their recorded identities.

The migration verified SHA-256 for 30,875 files across 120 task directories
and preserved 151 symlinks. It retained the exact historical inputs, run
databases, package artifacts and continuity archives. An additional 66
validation artifacts from the checkout cache are available under `receipts/`.
Two test FIFOs were omitted. The group-readable inventory is
`MIGRATION_MANIFEST_2026_12_01.json`, SHA-256
`9628323fc6b41991a4f6249dfbe86e67654d47551bf52212cbeb871691f351ba`.

Use `phmt-pubchem3d-receiving-20261107-wmmlnn0j/attempt3/` under the data
root for the historical participant exercise. All five required files were
opened at the new location and match the original SHA-256 values.
[Original PubChem3D exercise](pending_proposals/qualify_public_library_workflow.md#original-attempt3-receiving--2026-12-01)

The exact validated `4154352` wheel and selected CI evidence are now in
`phmt-ci-4154352.FyYyei/` under the shared root. The frozen December
PubChem3D capsule and the saved browser, facilitator and session setup
evidence are there under their original workspace names. All 87 copied
files matched SHA-256, and both saved comparisons reproduced their
recorded exports from the final shared paths.
[Shared receiving inventory](evidence/shared_development_receiving_20261201.json) ·
[Shared wheel](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#shared-wheel-and-validation-evidence) ·
[Shared rehearsal](pending_proposals/qualify_public_library_workflow.md#shared-december-rehearsal)

### Checkout storage consolidation — 2026-12-04

Consolidated the Ixtlilton checkout's retained `build/` workspaces into
`/fast_data_2/MolI/pharmacophoremt/local_data/`. Before releasing each local
copy, the transfer verified the shared SHA-256 of 67,937 regular files and
preserved 1,157 symlink targets and six named test FIFOs. It matched 272
existing entries and added the missing entries without replacing shared data.
The `BUILD_RELOCATION_MANIFEST_2026_12_04.json` inventory maps all 260
relocated paths and records their checksums. Its SHA-256 is
`9da1685849c93a3c18b9155937da3cff760d63a3634bb474a3b9dbfd518b4456`.

The checkout retained compatibility symlinks for historical paths. The
allocated size of `build/` went from 7,250,898,944 to 174,039,040 bytes,
freeing about 6.6 GiB. Readback verified 87 existing checksums and reopened
the L99A pose and the three PubChem3D `attempt3` structures from their shared
paths. A follow-up distinguished 11 private browser profile directories
from eight identical `chrome-local` launchers. The launchers now share one
file on the shared volume with the original archive paths and SHA-256
`179643a01db8c1b3f2fc4dd47dcb5c4ff03876e0a5f7332340fb9c334dbac50a`.
After verifying the shared test results and checking for open files, removed
the 11 obsolete browser profiles and 23 regenerable cache directories from
the checkout, releasing 167.30 MiB. A separate shared-storage inventory
found five historical pytest working trees with 1,436.92 MiB in files and
20 historical virtual environments with 0.78 MiB in files. The pytest trees
are candidates for review against their archived validation receipts.
Keep work destined for Forgejo branches in the checkout. Read retained
development data outside Git at its shared path and create new retained
runs there with `moli-users` access. Remove disposable checkout files
and caches when they stop serving a local task.
[Shared validation data workflow](validation_collection.md#shared-validation-data-on-ixtlilton) ·
[Run scratch and cleanup](validation_collection.md#run-scratch-and-cleanup)

## Resume here — 2026-11-28

Resume on Forgejo `main` in `MolI_dev@3.14`. The live analytical screening
journey passed in Jupyter and Chrome. It exercised the inline launch refusal
and retry, Stop and recovery in a fresh view, ranking with the saved criterion,
and the original pose for the selected occurrence. All four confirmations
appeared in the JSONL export, which matched the native reader byte for byte.
[Live workflow and evidence](pending_proposals/qualify_public_library_workflow.md#live-recoverable-screening--2026-11-28)

PharmacophoreMT now presents Models, Build, Evaluate, Screening and Results
as native tabs in the Studio/Add-ons card. Models starts with revision and
site rows. Method choices reveal their own fields in Build and Evaluate.
The pre-redesign source is recoverable at `e0cd86d`. All 78 focused addon tests
passed, and Chrome/Jupyter exercised native model loading, site actions,
the five tabs and draft recovery.
[Studio presentation redesign](viewer_addon_redesign_plan.md#studio-presentation-redesign--2026-11-30)
Prepared export receipts now download as canonical JSON text from the Python
host. The configuration encoding is preserved in the downloaded file.
[Receipt identity](pending_proposals/qualify_public_library_workflow.md#prepared-export-receipt-identity--2026-11-29)
The December PubChem3D acquisition yielded the exact original SDF identities
after restoration of the original export timestamps. The current provider
prepared a separate capsule. The automated panel and independent Python runs
resumed after one confirmation, reproduced all three outcomes and
exported identical JSONL.
[Source recovery](pending_proposals/qualify_public_library_workflow.md#recovering-the-original-pubchem3d-sources--2026-12-01)
The PubChem3D browser scenario now reopens the run in a fresh view and
opens the saved fitted pose for aspirin. All 21 atom coordinates agree
with the saved alignment, and the export matches the Python reference.
[Fresh-view rehearsal](pending_proposals/qualify_public_library_workflow.md#fresh-view-pubchem3d-rehearsal--2026-12-01)
The facilitator command now verifies capsule identity, prepares the panel
run and compares the participant's export with an independent Python run.
Its rehearsal accepted the December reproduction with the explicit flag and
refused it under the historical `attempt3` identities.
[Facilitator rehearsal](pending_proposals/qualify_public_library_workflow.md#facilitator-command-rehearsal--2026-12-01)
The participant recipe now starts from a prepared folder in an empty
view. The facilitator checks shell and notebook import identity before
capture and records the stopped pass, recovered counts, fitted pose and
export on the session sheet. The corrected reproduction passed from
initial open through fresh-view recovery and native export comparison.
[Session setup rehearsal](pending_proposals/qualify_public_library_workflow.md#participant-session-setup-rehearsal--2026-12-01)
The shared `attempt3` capsule has arrived. All five original file identities
match, and the technical panel and independent Python runs each recovered
from one confirmation and exported identical JSONL. A separate prepared
directory and notebook are ready for the first-time participant.
[Original capsule receiving](pending_proposals/qualify_public_library_workflow.md#original-attempt3-receiving--2026-12-01)

Native prepared-run operations now expose the explicit argument control.
The 157 selected tests cover plan parity, resumption and saved binding
refusals in both modes. [Contract and evidence](public_prepared_runs.md#native-prepared-run-argument-controls--2026-11-28)
The local worker now rejects invalid controls before method entry, and its
start, recovery and export checks pass in a 187-case source selection.
[Local worker evidence](public_prepared_runs.md#local-prepared-worker-boolean-admission--2026-11-28)
`screen_prepared()` now admits the explicit control. Its evaluator checks
options before the first pull, and the caller's input stays lazy in both modes.
[Iterator contract and evidence](public_prepared_screening.md#explicit-argument-control--2026-11-28)
The independent reader now exposes the control when opening, inspecting and
exporting saved screening results. Both modes verify the database and preserve
exclusive export publication. [Reader contract and evidence](public_prepared_runs.md#independent-reader-argument-control--2026-11-28)
The independent writer also exposes the control. Both modes preserve the
exact reopen binding, retained attempts and exclusive creation.
[Writer contract and evidence](public_prepared_runs.md#independent-writer-argument-control--2026-11-28)
The companion's 23 decorated operations now expose the control, including
`canonical_json()`. Encoder checks cover exact UTF-8 bytes and invalid data in
both modes. [Codec contract and evidence](public_prepared_runs.md#canonical-json-argument-control--2026-11-28)

The internal `0.8.0` tag at `60d1e01` passed the complete manual Linux
source run in Ixtlilton with 5,940 cases and 190 subtests. Five controls passed
on its exact local wheel. The turn is released. The post-tag panel change
retains its focused source and browser evidence.
[Manual qualification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#manual-source-and-wheel-receiving-for-080--2026-11-28)

The post-tag candidate `c9c282b` passed the complete Linux/Python 3.14.10
run in Ixtlilton with fixed providers. All 6,012 source tests and 244
subtests passed. The same local `0.8.0+13.gc9c282b` wheel passed five
installed controls. Provider fingerprints matched and the turn is released.
[Post-tag validation](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#manual-source-and-wheel-validation-for-c9c282b--2026-11-29)

The later candidate `4154352` passed 6,057 source tests, 244 subtests and
26 additional L99A cases in the complete Linux/Python 3.14.10 checkpoint.
The exact local `0.8.0+52.g4154352` wheel passed seven installed controls
and the independent dependency check. Provider fingerprints matched and
the Ixtlilton turn was released.
[Current candidate receipt](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#manual-source-and-wheel-validation-for-4154352--2026-12-01)

`io.load()` now exposes its own keyword-only argument control. The selected
reader or MolSysMT still admits the format options and raises its own
diagnostics. The 312-case source selection and strict cookbook build passed.
[Dispatcher contract and evidence](native_io_argdigest_receiving.md#dispatcher-argument-control--2026-11-29)

`PoseEvaluator` uses an explicit angular conversion under the caller's unit
policy. The retained H0/H1 case now evaluates with only pm/fs standards in
both argument modes. The matching result and saved angular criterion agree
with the complete-policy reference.
[Angle conversion evidence](pose_argument_controls.md#angle-conversion-with-application-unit-policies--2026-11-29)

The first receptor-ensemble control confirms that a placed pose must satisfy
both the required features and exclusions of an individual structure. The
native queries reopen with their structure, chemical state and attribution.
[Analytical control](receptor_ensemble_screening.md) ·
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)

The archived 181L pilot reopens four mapped structures and 35 exclusions
per structure. The observed benzene matched in all four. The independently
checked geometric comparison reproduced 81 matched groups per arm, with
one different matched group in each arm.
[181L receiving](receptor_ensemble_screening.md#independent-receiving-of-the-archived-181l-pilot--2026-11-29)

Two source compilations agree on the identity and experimental label
for 126 of the 137 L99A entries audited from the Shoichet Lab workbook.
The candidate pool now has 13 binders and 21 binding nondetections.
Indole adds one binder. Its two recent complexes expand the cavity and
are closest to the intermediate F-helix reference in the measured comparison.
[Independent indole geometry](receptor_ensemble_screening.md#independent-indole-geometry-check--2026-11-29)

Receptor-independent preparation saved 96 site-relative poses for each of the
34 candidates. The 3,264 poses reopened with their declared chemical states.
The matched development schedule plans 96 evaluations per compound per arm
and allocates six poses from every conformer to each of four ensemble queries.
[Candidate poses](receptor_ensemble_screening.md#receptor-independent-candidate-poses--2026-11-29) ·
[Matched schedule](receptor_ensemble_screening.md#matched-pose-and-query-schedule--2026-11-29)

Native replay of the first 96 archived benzene translations used 96 evaluations
per arm and reproduced all 192 independent geometric decisions. The static arm
matched 16 poses and the ensemble matched 14. A repeat with an angstrom policy
reproduced the ledger and receipt byte for byte.
[Native 181L replay](receptor_ensemble_screening.md#native-replay-of-the-matched-budget--2026-11-30)

The chemical-series rule reserves 15 prepared compounds that share a
development scaffold. The candidate test cohort has four binders and 15
assay nondetections across 16 series. The protocol fixes a 96-pose budget,
30 s dispatch limit per arm and compound, and paired analysis rules.
[L99A comparison protocol](receptor_ensemble_screening.md#held-out-cohort-and-comparison-protocol--2026-11-30)

The L99A analyzer verifies the bound cohort and placement plan and reports
paired rates, tie-aware enrichment and scaffold-level bootstrap intervals.
Five analytical controls verify its output and incomplete-run handling.
[Paired L99A analysis](receptor_ensemble_screening.md#paired-analysis-of-native-decisions--2026-11-30)

The native dispatcher applies the 30 s limit separately in each arm.
The complete 181L replay reproduced the archived ledger. The timed control
retained the in-flight match and passed the interrupted ledger to the analyzer.
[Timed dispatch](receptor_ensemble_screening.md#timed-dispatch-on-native-181l-poses--2026-11-30)

A single verified site transformation recovered 96 archived benzene poses
and reproduced their 192 native decisions. The receipt preserves four query
bindings with structure, chemical state, region and query identities.
[Common site transformation](receptor_ensemble_screening.md#common-site-transformation-and-query-binding--2026-11-30)

The cohort executor verifies the saved pose series and query bindings, then
writes a native decision ledger for the paired analyzer. The complete 181L
control reproduced 192 decisions. The timed control retained 76 completed
calls and the analyzer counted the 116 missing poses separately.
[Native cohort execution](receptor_ensemble_screening.md#native-cohort-execution--2026-11-30)

The mapped 181L pilot from BindingMT #103 passed consumer readback.
The common transform recovered 35 reference landmarks, and all 140
exclusions matched the archived queries. The receipt binds each prepared
receptor to its archived query by occurrence ID.
[BindingMT 181L pilot readback](receptor_ensemble_screening.md#bindingmt-181l-pilot-readback--2026-11-30)

The executor now uses each saved receptor's occurrence ID, region and local
axes. The mapped ZIP reproduced the full and timed 181L ledgers through the
executor and analyzer. The shared molecular system replay reproduced its
earlier ledger hashes.
[Execution with separate receptor files](receptor_ensemble_screening.md#execution-with-separate-receptor-files--2026-11-30)

BindingMT's experimental 0.1 manifest reopened with the 181L reference
second. Joining the query slots to the manifest by occurrence ID reproduced
the full and timed ledgers. A position-based join failed the reference check.
[BindingMT 0.1 consumer receiving](receptor_ensemble_screening.md#bindingmt-01-consumer-receiving--2026-11-30)

BindingMT's five accessibility controls reopened by occurrence ID and
matched the verified 0.1 reference and site. The 4W52 and 4W59 observations
preserve unresolved physical access. Two synthetic certificates and the
missing-correspondence refusal passed receiving.
[Accessibility controls](receptor_ensemble_screening.md#bindingmt-accessibility-controls--2026-11-30)

The prepared 4W52 and 4W59 files passed mapped receiving. PharmacophoreMT
verified the retained coordinates and arginine bond orders and reconstructed
35 exclusions per receptor. The development-ligand review for this package
kept the 19 prospective test compounds across 16 series.
[Prepared crystals and ligand review](receptor_ensemble_screening.md#prepared-crystals-and-development-ligand-review--2026-12-01)

The paired comparison inputs are frozen for 19 compounds against a static
181L reference and a six-receptor ensemble. Both arms share the archived
aromatic positive site and use exclusions from their assigned prepared
structure. The input receipt fixes the query and plan identities.
[Frozen comparison inputs](receptor_ensemble_screening.md#frozen-inputs-for-the-paired-comparison--2026-12-01)

The paired L99A comparison completed 1,824 native decisions per arm with
identical binary calls. Both arms recovered all four binders and called
14 of 15 nondetections positive. The ensemble ranked the panel higher
under the declared metrics, with paired intervals including zero.
[Paired L99A result](receptor_ensemble_screening.md#paired-l99a-result--2026-12-01)

The receptor-envelope trial preserved all nine development binder hits
and reduced positive ensemble nondetections from six to five. Static
binary calls stayed the same. The diagnostic reproduced the 162 original
matches and recovered their ring and envelope measurements.
[Ligand confinement trial](receptor_ensemble_screening.md#ligand-confinement-development-trial--2026-12-01)

The independent assay intake verified eight candidate binders in six
series. All 20 candidate nondetections trace to the same Morton survey
and await the experimental table. Four aromatic rows across three
series have priority for the existing query.
[Independent assay intake](receptor_ensemble_screening.md#independent-l99a-assay-intake--2026-12-01)

The Kamenik review resolved four thermal-only ligand drawings and added
one previously unused series to the positive reserve. The reserve now
contains nine compounds in seven series. Table 1 and Figure 3 give
different shifts for two compounds. Their shared positive labels are
retained and the exact numeric assignments remain unresolved.
[Thermal identity review](receptor_ensemble_screening.md#kamenik-thermal-identity-review--2026-12-01)

The Graves supplement corroborates the identity and historical L99A
nondetection label of all four priority aromatic compounds. The 20
direct Graves assays are already in the earlier protocol. Compound-level
conditions for the priority set still await Morton. A new holdings check
found all ten indole accessions on publication hold.
[Nondetection cross-reference](receptor_ensemble_screening.md#graves-nondetection-cross-reference--2026-12-01)

The confirmatory preparation route now accepts a frozen reviewed panel,
checks assay classes, molecular identities and series overlap, and builds
a pose bundle and assignment plan bound to their input hashes.
[Confirmatory panel preparation](receptor_ensemble_screening.md#confirmatory-panel-preparation--2026-12-01)

The confirmation driver binds the reviewed panel, prepared poses and
assignments to all six frozen receptors and the accepted confinement
rule. Two controls with synthetic labels completed both arms, and
development row 136 reproduced its saved native decisions and veto.
[Confirmatory binding and execution](receptor_ensemble_screening.md#confirmatory-receptor-binding-and-paired-execution--2026-12-01)

For work-plane placement, the scoped run at `61a08ad` used Python 3.14.10, MolSysViewer
`8fbb17ebf67e2bb714e8d75b2f965af0cd999f15` and MolSysMT
`be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44`. It passed 176 scoped cases, four
older-Viewer compatibility cases, Chromium and the strict cookbook build.
[Development environment](#development-context-and-retained-evidence) ·
[Placement receipts](viewer_addon_workflow.md#place-a-site-on-a-work-plane)

### Delivered since the 0.7.0 tag

- **Author and inspect from a view.** Select individual sites in a keyed
  center batch, recover overlay figures after Viewer Undo and Redo, and
  place a new site by confirming a point on a work plane. The addon uses
  native site authoring and keeps the original model revision. The form or
  Python supplies orientation and size before placement.
  [Site picking](viewer_addon_workflow.md#pick-site-centers-in-the-canvas) ·
  [Placement](viewer_addon_workflow.md#place-a-site-on-a-work-plane)
- **Inspect results and reopen evidence.** Floating cards link saved and
  replayed rankings, leave-one-out fits and retrospective scores to the
  exact saved results and available poses. Independent poses preserve their
  evaluated chemical state. Validation evidence can be exported and reopened.
  [Result cards](viewer_addon_workflow.md#open-saved-results-in-a-floating-chart) ·
  [Portable validation](viewer_addon_workflow.md#share-and-reopen-validation-evidence)
- **Receive molecular context.** Source reviews expire after a structure or
  molecular-system change. The Case H panel and Python path reopen the
  verified BindingSite association with its saved region and recognition
  context. [Source review](viewer_addon_workflow.md#review-again-after-the-molecular-source-changes) ·
  [Case H](viewer_addon_workflow.md#open-the-saved-bindingsite-case-h)

### Next work

Forgejo carries the internal 0.9.0 tag at the validated commit `74d564f`.
The Linux/Python 3.14 run passed 6,140 source cases, 244 subtests, 23
additional L99A cases and 64 isolated wheel cases. The BindingMT 0.1 replay
reproduced all 192 archived 181L decisions. The run used the alternate
scratch filesystem and its unit exited before the turn was released.
The `37d50d4` baseline retains its separate request.
[0.9.0 qualification](evidence/manual_ci_090_20261203.json) ·
[Plan and follow-up](plan_0_9_0.md#other-workstreams)

Development restores the bundled two-site query and its packaged Pharmer
sample path. The legacy ZINC entry point reports acquisition as unavailable
and directs callers to prepared screening. Source and distribution-contract
checks passed, along with the three first-use cases from the isolated
development wheel at `ed27a77`.
[First-use example](../docs/content/user/index.md#try-the-bundled-query) ·
[Chemical-library scope](../docs/content/user/chemical_libraries.md) ·
[Installed-wheel receipt](evidence/first_use_installed_20261203.json)

The full feature-reuse campaign completed 96 arms and found exact native
equivalence in all 48 pairs. Reuse lowered work time in all 12 eight-query
pairs and 11 of 12 two-query pairs. Twelve untimed attribution replays
matched, the shared archive reproduced the report and the turn was released.
Keep in-memory reuse for repeated queries. Evaluate persistence against a
representative collection and its complete build and retrieval costs.
[Campaign result and evidence](feature_reuse_measurement.md#full-campaign-result--2026-12-02)

The independent L99A comparison completed 1,344 evaluations of seven
aromatic compounds across six series. Confinement preserved all three
binder calls and left all four Morton nondetections positive in each arm.
The two deposited indole poses from Spiliopoulou et al. fit their own holo,
apo and `181L` envelopes. In the receptor-state diagnostic all three Kamenik
open poses match the open reference and clash with Val111 in the closed
and intermediate primary references. All three pass the open-like
`4W57` B alternate and clash in closed-like `4W59` B. The subsequent
3,840-call generated-pose comparison found no binary change between
alternates. Ring centering at the same budget raised geometric hits
from 125 to 279. The three open ligands still gave the same accepted
pose indices in the closed, intermediate and open primary references.
Aligning ring normals at the same centers and budget improved the best
accepted holo RMSD for all five controls. The oriented comparison found
one `7LX6` pose at 1.98 Å RMSD accepted only by the open primary reference.
Keep the ring orientation method and its 96 placements fixed. The review
of 28 used series found two remaining aromatic assay binders in the
workbook. The exact PDB search yielded no L99A pose for either. The
reviewed aromatic nondetections all fall in used series. The separate
L99A/M102Q pilot uses two quantified crystal binders, three experimental
nondetections and one weak binder with two simultaneous ligands, all in
unused series. Its completed and verified comparison is linked from
the [pause checkpoint](#pause-and-applied-pilot--2026-12-05).
Extend the indole challenge when RCSB releases `29NF`–`29NO`.
[Morton primary assay review](receptor_ensemble_screening.md#morton-primary-assay-review--2026-12-04) ·
[Independent confirmation](receptor_ensemble_screening.md#independent-confirmation-of-ligand-confinement--2026-12-04) ·
[Crystallographic indole challenge](receptor_ensemble_screening.md#crystallographic-indole-pose-challenge--2026-12-04) ·
[Deposited poses across receptor states](receptor_ensemble_screening.md#deposited-poses-across-receptor-states--2026-12-04) ·
[Open poses and receptor alternates](receptor_ensemble_screening.md#open-crystal-poses-and-receptor-alternates--2026-12-04) ·
[Generated poses across receptor alternates](receptor_ensemble_screening.md#generated-poses-across-fixed-receptor-alternates--2026-12-05) ·
[Ring-centered placement](receptor_ensemble_screening.md#ring-centered-placement-with-fixed-orientations--2026-12-05) ·
[Aromatic ring orientation](receptor_ensemble_screening.md#aromatic-ring-orientation-at-fixed-centers--2026-12-05) ·
[Assay and crystal coverage](receptor_ensemble_screening.md#assay-and-crystal-coverage-for-new-l99a-series--2026-12-05) ·
[Independent polar-cavity panel](receptor_ensemble_screening.md#independent-l99am102q-panel--2026-12-05)

The first-time participant session under Forgejo #38 is on hold at the
maintainer's direction. Its separate run from the verified `attempt3`
capsule is ready. On resumption, record where the participant needs help
and compare the saved output with an independent Python reference.
[Participant steps](../docs/content/cookbook/viewer_addon.md#practice-with-a-prepared-pubchem3d-run-folder) ·
[Session sheet](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session) ·
[Verification procedure](pending_proposals/qualify_public_library_workflow.md#verify-the-capsule-and-compare-the-two-runs) ·
[Roadmap](roadmap.md#accepted-destination-a-mature-pre-10-0x)

## 0.7.0 development tag — 2026-11-25

Liliana selected an internal source checkpoint at
`04af3dd59193b7e03565008f0f0117610bcdd281`. Forgejo resolves the annotated
`0.7.0` tag object `bf7b6b0f9a925aa33bfd938cf325f0d7809d7b96` to that
commit. The authorized delivery was the tag alone, with complete CI and
installed qualification deferred. Seventeen targeted tests passed on that
exact source, and 5,922 cases were collected. The pending Ixtlilton turn
remains attached to that commit.
[Tag](https://git.uibcdf.org/MolI/pharmacophoremt/src/tag/0.7.0) ·
[Forgejo #41](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41) ·
[Qualification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#segmented-source-qualification--2026-11-25)

## MolSysViewer addon redesign

The live source-review control confirms that a changed structure and a
replacement molecular system invalidate a pending review. The panel
shows the refusal in **Build and evaluate**, retains the earlier report,
and accepts a fresh review of the replacement.
[Source review evidence](viewer_addon_workflow.md#review-again-after-the-molecular-source-changes)

Attached and recipe-reopened rankings can open a floating card from the
addon panel or Python using the experimental MolSysViewer contract in
`cdc5ee55`. Each selection verifies the saved run identity before recovering
the chosen pose. Leave-one-out fits also use the floating card with the
native held-out input identity and captured placement. Retrospective scores
at or above the chosen threshold now open the exact evaluated placements
from live or imported evidence.
MolSysViewer `65233aa3` provides experimental logical shape references
and per-glyph picking. The addon uses the shape reference across Studio
history, with new references for verified figures in reopened sessions.
The panel and Python can now inspect individual sites from the keyed
center-marker batch. Chromium picked two sites of the same type in the
notebook and repeated one pick from the external canvas. The scoped Python
run for picking passed 174 cases. **Place on a work plane** in the addon and
`ph.models.place_site()` in Python use MolSysViewer `8fbb17e` to pass a
confirmed position to native site authoring. Chromium verified drag and
confirmation on the empty primary canvas and a loaded external canvas.
Cancel, closure and structure navigation kept existing revisions intact.
The newer placement increment passed 176 scoped source cases.
[Floating chart from a recipe](viewer_addon_workflow.md#open-a-floating-chart-from-a-ranking-recipe) ·
[Floating leave-one-out chart](viewer_addon_workflow.md#open-leave-one-out-round-fits-in-a-floating-chart) ·
[Floating retrospective chart](viewer_addon_workflow.md#open-retrospective-poses-at-a-score-threshold) ·
[Pick site centers](viewer_addon_workflow.md#pick-site-centers-in-the-canvas) ·
[Place a site on a work plane](viewer_addon_workflow.md#place-a-site-on-a-work-plane) ·
[Provider sequence and receiving checks](viewer_addon_redesign_plan.md#acceptance-review-after-070) ·
[MolSysViewer handoff](https://git.uibcdf.org/MolI/molsysviewer/src/commit/65233aa3515f57fa6cebcc07036ab70ab8d9d2cd/devguide/checkpoints.md#shape-identity-across-undo-and-redo)

The live two-window control verified simultaneous and independent
model inspection, shared rendering, removal of closed widgets and
listeners, and disposal of a delayed reply from a closed panel. The
remaining canvas and replacement panel both continued to work.
[Popup lifecycle evidence](viewer_addon_workflow.md#use-the-addon-from-two-windows)

The Studio history case covers two registered overlays and a caller
figure. Viewer references recover the restored figures, including the
untouched overlay whose handle was rebuilt. The addon leaves a new
same-tag figure outside the registered overlay.
[Studio workflow and evidence](viewer_addon_workflow.md#edit-addon-shapes-in-studio)

**Open a BindingSite association** registers the exact Case H hypothesis
and its saved provenance from the panel or Python. Chromium verified the
three distinct atom sets, rejection of modified bytes, explicit display,
remount and preservation of the existing linked view. The Ixtlilton
preflight verified cgroup enforcement. Full candidate qualification
still needs an operator-confirmed turn.
[Case H and linked `show()` receiving](viewer_addon_workflow.md#open-the-saved-bindingsite-case-h) ·
[Site admission](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#ixtlilton-admission-recheck--2026-11-26)

The linked and detached `Pharmacophore.show()` controls passed with the
explicit palette and the shared missing-viewer diagnostic. Collection
found 5,935 source cases on the updated checkout. The next exact-candidate
run needs a confirmed revision and Ixtlilton turn.
[Show verification](archive/pharmacophore_show_viewer_dispatch.md) ·
[Collection and scope](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#viewer-dispatch-and-candidate-inventory--2026-11-26)

**Inspect placed-pose evidence** shows native assignments and distances,
missing essential sites and exclusion clashes. Focus and atom selection
resolve the evaluated query and require the matching scene.
[Workflow and evidence](viewer_addon_workflow.md#placed-pose-evidence)

**Inspect selected structure** links the floating score plot to those same
types of evidence for the currently displayed structure. It applies to
live scores and independent views from captured or replayed recipes.
Unscored structures retain their diagnostics.
[Workflow and evidence](viewer_addon_workflow.md#inspect-the-structure-selected-in-the-score-plot)

**Inspect scores in a chart** selects a ranked screening result by its
saved work identity. **Replay a recipe** restores the chart for a saved
ranking and verifies the selected run before reading each result. Both
routes can open available poses via MolSysViewer and download the selected
work recipe. A replayed ranking can also open the floating result card.
[Replayed rankings](viewer_addon_workflow.md#inspect-a-replayed-ranking) ·
[Ranked score chart](viewer_addon_workflow.md#inspect-ranked-scores-in-the-panel) ·
[MolSysViewer #362](https://git.uibcdf.org/MolI/molsysviewer/issues/362)

**Score threshold** inspects retained retrospective scores in the
PharmacophoreMT panel. The table shows scored actives and decoys above,
at and below the cut, and keeps failed inputs visible with their reasons.
The atom-selection command binds the original input to the evaluated
molecular system and structure.
[Threshold workflow](viewer_addon_workflow.md#inspect-retrospective-outcomes-at-a-score-threshold)

**Held-out ligand** opens the retained result of each leave-one-out round.
The panel and Python recover its training and source indices, inspection
and available pose. The independent view uses the hypothesis and the captured
held-out ligand.
[Round workflow](viewer_addon_workflow.md#inspect-a-leave-one-out-round)

**Download validation evidence** and **Open validation evidence** preserve
retrospective and leave-one-out reports, original cohort identities and
prepared ligand snapshots in a verified JSON file. The exact local wheels
reopened both browser artifacts, rendered the retained hypothesis in Qt
and downloaded the original evidence bytes.
[Portable validation](viewer_addon_workflow.md#share-and-reopen-validation-evidence) ·
[Installed and Qt receiving](viewer_addon_workflow.md#installed-wheel-and-native-qt-receiving)

The [addon acceptance review](viewer_addon_redesign_plan.md#acceptance-review-after-070)
records the remaining host and provider work. The addon now uses
MolSysViewer's delivered state projection for independent poses. The
empty-canvas and complete ERα browser journeys passed on Viewer
`44893ded` with MolSysMT `be9aadc06`. The offline wheels from
`c39aa3f` and that Viewer passed the installed pose and ERα replay
checks and rendered the alternate chemical state in native Qt. Next,
assemble complete source and installed qualification for the selected
candidate under [Forgejo #41](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41).
[Pose chemistry](viewer_addon_workflow.md#display-an-evaluated-chemical-state) ·
[Installed checks](viewer_addon_workflow.md#installed-pose-and-erα-receiving)

**Inspect original samples** links each row of an attached or replayed
comparison to its native evidence on either side. The replay retains the
verified locations of both runs and checks the selected file before reading
it again. A verified prepared folder can supply a saved pose to the host's
independent presentation service.
[Replay evidence](viewer_addon_workflow.md#inspect-a-replayed-comparison) ·
[Attached comparisons](viewer_addon_workflow.md#inspect-either-side-of-a-saved-run-comparison)

The panel and cookbook use MolSysMT's structure terminology for displayed
coordinates and prepared conformers. The rule is in `AGENTS.md`.
[Terminology update](viewer_addon_workflow.md#structure-terminology)

The **Compare models** task now shows bounded pages of matched pairs and
unpaired sites from the complete native report. Each focus action uses the
original compared revision. Python can read the retained report and both
revision IDs after the panel closes.
[Workflow and evidence](viewer_addon_workflow.md#site-by-site-model-comparison--2026-11-25)

**Fill aromatic disks** and **Site body opacity** in the PharmacophoreMT
panel delegate to the Python scene facade. The addon projects native aromatic
Disk sites through MolSysViewer's oriented glyph renderer when requested.
Linked projects restore the exact rendered profile and opacity.
[Workflow and evidence](viewer_addon_workflow.md#filled-aromatic-disks--2026-11-25)

The **Focus site** action in the PharmacophoreMT panel delegates to the
same Python scene facade and MolSysViewer's repaired shape focus. Select an
overlay and a zero-based site index. A live renamed glyph can still receive
focus, and a hidden or removed primary shape prompts the user to show it.
[Workflow and evidence](viewer_addon_workflow.md#focus-a-site--2026-11-25)

The [redesign plan](viewer_addon_redesign_plan.md) now has a first
view-scoped implementation in the PharmacophoreMT panel and Python. It repairs the linked
`Pharmacophore.show()` route, opens native JSON without replacing the scene,
authors and curates independent model revisions, and obtains reference-ligand
queries and placed-pose reports from the visible MolSys. The panel and Python
also receive donor/aromatic receptor projections and complex modeling from
named analyses on the source. The workspace exposes point/sphere comparison
and inspection of attached saved-run snapshots.
[Current workflow and evidence](viewer_addon_workflow.md#view-scoped-workspace--2026-11-24) ·
[Forgejo #193](https://git.uibcdf.org/MolI/pharmacophoremt/issues/193)

The panel builds aligned, aligned-clique and rigid consensus from distinct
prepared ligand selections. It fits poses on one structure or a prepared ensemble
and can open the original and fitted geometry in independent host views.
[Consensus, pose workflow and evidence](viewer_addon_workflow.md#consensus-and-independent-poses--2026-11-24)

The panel reviews native plans for local prepared libraries and can
launch, stop and resume the bounded Linux placed-screening worker.
Confirmed work remains in the native database and can be inspected after the
exclusive writer closes. [Prepared-run workflow and evidence](viewer_addon_workflow.md#prepared-library-screening--2026-11-24)

The PubChem3D pilot now receives the three original native snapshots in the
PharmacophoreMT panel and Python. Run capture verifies each file identity and the native run carries
the original CIDs, conformers and declared SDF identities. The worker also
supports bounded rigid `seeded_hit` for the pilot.
[PubChem3D receiving and evidence](viewer_addon_workflow.md#pubchem3d-pilot-screening--2026-11-24)

`LocalPreparedScreeningRun` now owns local execution and the prepared PubChem3D
receipt in the public PharmacophoreMT API. The addon delegates both operations
and keeps the View-specific query selection, review and display.
[Ownership and headless verification](viewer_addon_workflow.md#headless-prepared-screening-api--2026-11-24)

The PharmacophoreMT panel and Python facade compare two attached saved runs
through the native labelled-cohort comparison. The panel shows both arm
denominators, the shared scored population and paired metric differences.
[Workflow and evidence](viewer_addon_workflow.md#paired-saved-run-comparison--2026-11-24)

The PharmacophoreMT panel also runs bounded retrospective validation and
leave-one-out from distinct prepared ligands. The Python facade delegates
to the same native validators.
[Cohort workflow and evidence](viewer_addon_workflow.md#prepared-cohort-validation-and-frame-plots--2026-11-24)

The panel and Python can open a native MolSysViewer floating chart of checked
pose coverage. A click selects the structure and refreshes its native pose
evidence in the panel. Offline source tests verify that an unscored structure,
a valid zero and a full-coverage exclusion clash retain distinct outcomes.
[Linked plot workflow and evidence](viewer_addon_workflow.md#linked-frame-scores-in-the-addon--2026-11-24)

The panel and Python can now save and reopen a project for one native query
and its exact closed screening result. Both files verify before attachment.
An absent or changed asset retains its expected identity for a retry with an
exact copy. The model reuses its projection on repeated reopening.
[Project workflow and evidence](viewer_addon_workflow.md#exact-native-project-reopening--2026-11-25)

The project can be reopened alongside a native MolSysViewer session in a
fresh view. The panel offers an explicit choice to keep the query graphics
already in the scene. A session saved without them can receive one managed
overlay when the native project opens. Jupyter preserves named selections.
MolSysViewer also fixed the active-selection reset during mount in `1b0826d5`.
[MolSysViewer #364](https://git.uibcdf.org/MolI/molsysviewer/issues/364).
[Session workflow and evidence](viewer_addon_workflow.md#session-and-project-reopening--2026-11-25)

Projects can link the exact bytes of an optional MolSysViewer session.
The panel and Python verify the three original assets before reopening
them in an independent view. The manifest follows the author's choice
to keep the archived query graphics or draw one new overlay.
[Linked session workflow and evidence](viewer_addon_workflow.md#linked-session-projects--2026-11-25)

A linked project can bind the complete managed query overlay to its exact
saved shapes and site indices. On reopen, the add-on adopts those Viewer
handles and exposes per-site visibility and whole-overlay removal. The
record retains archived visibility and unrelated shapes.
[Managed overlay workflow and evidence](viewer_addon_workflow.md#managed-query-overlays-after-reopening--2026-11-25)

The panel and Python browse saved work by original manifest order, saved
status and exact source key. The selected item returns its native
confirmation, attempts and score or failure.
[Saved work workflow and evidence](viewer_addon_workflow.md#saved-work-pages-in-the-addon--2026-11-25)

The addon ranks observed saved scores under an explicit native criterion
and can open the selected occurrence's original and retained fitted poses.
New local requests bind their prepared snapshots to the native run ID.
Older requests and standalone databases retain native scalar inspection.
[Ranking and pose workflow](viewer_addon_workflow.md#ranking-and-exact-saved-poses--2026-11-25)

The panel can download ready-to-replay recipes for saved pages, ranking,
work details, exact saved poses and paired comparisons. Python checks the
original run and prepared snapshot identities before replay. Reviewed
Python evaluation snippets now include the exact query revision.
[Recipe workflow](viewer_addon_workflow.md#portable-saved-operation-recipes--2026-11-25)

The panel replays saved work, comparison and source recipes with verified
asset locations and explicit model and pose presentation. Reviewed modeling,
placed evaluation and fitting can capture the complete molecular source as
H5MSM and run on that exact snapshot before publishing it.
[Source capture and panel replay](viewer_addon_workflow.md#source-capture-and-panel-replay--2026-11-25)

Structure scoring now supports exact H5MSM capture, replay and an independent
view with the retained native scores. The live plot path still serves
interactive analysis of the current molecular view.
[Trajectory workflow and host evidence](viewer_addon_workflow.md#portable-trajectory-scores--2026-11-25)

The PharmacophoreMT panel can name curated variants and reopen the exact
download against the original registered revision and overlay. Placed-pose
evidence retains the evaluated revision and native query hash when the
chosen revision changes. The prepared ERα/estradiol case exercises the
scientific path with a native query above the previous upload limit.
[Existing complex workflow](viewer_addon_workflow.md#existing-erα-complex--2026-11-25)

The empty-canvas journey imports a native model, adds an oriented site by
coordinates and keeps the chosen camera. Remount, panel-only drawing and
canvas-popup removal retain the other scene graphics.
[Empty canvas workflow](viewer_addon_workflow.md#empty-canvas--2026-11-25)

The panel can reopen a prepared run by folder and export confirmed native
results after the writer closes. The export receipt carries the run identity,
output hash and pending count. A fresh plan review and explicit local-worker
opt-in govern resumption. The browser journey exercised Stop, reattachment
from a fresh view and resumption of pending work. The final export matched
the native reader's output byte for byte.
[Recoverable screening workflow](viewer_addon_workflow.md#recoverable-screening--2026-11-25)

The Qt probe completed graphical recipe replay on Xvfb with Vulkan/SwiftShader.
Its independent chart moved the visible result to structure 1, while the source
stayed at structure 2. The settled-scene check passed and the early-selection
lifecycle defect has a minimal provider reproduction.
[Qt workflow and evidence](viewer_addon_workflow.md#qt-webgl-and-panel-receiving--2026-11-25)
· [MolSysViewer #369](https://git.uibcdf.org/MolI/molsysviewer/issues/369)

Local Linux Python 3.14 source probes completed the ERα attribution and
fresh-reader case. They also detected and corrected a regression in mixed
sphere and directed-sphere batches and two stale native reading controls.
All 1,421 cases passed in the corrected block, including the 60 addon cases.
The offline wheel from the earlier `1d84582` checkout passed addon
discovery, resource checks and byte-identical export of the relocated run.
The Ixtlilton turn remains pending for complete suite and installed checks
on the exact tagged commit.
[Qualification record](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#segmented-source-qualification--2026-11-25)

Receive bounded PubChem3D acquisition from [MolSysMT #664](https://git.uibcdf.org/MolI/molsysmt/issues/664)
and reusable collection preparation from [MolSysMT #646](https://git.uibcdf.org/MolI/molsysmt/issues/646)
when their public contracts are available. Notebook result, canvas and panel
popups passed their selected receiving checks.
Floating charts for independent result identities are tracked in
[MolSysViewer #362](https://git.uibcdf.org/MolI/molsysviewer/issues/362).
Free placement and dragging are tracked in
[MolSysViewer #366](https://git.uibcdf.org/MolI/molsysviewer/issues/366).
Independent poses use the explicit state projection delivered under
[MolSysViewer #367](https://git.uibcdf.org/MolI/molsysviewer/issues/367).
The exact source and owned wheel for `4154352` passed the manual checkpoint.
Consolidate the remaining addon acceptance evidence through the participant
exercise under [Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38).

## BindingMT regional recognition handoff — 2026-11-24

[Forgejo #86](https://git.uibcdf.org/MolI/pharmacophoremt/issues/86)
supplies a prepared three-atom control for Case H. The Site declares
only oxygen. PharmacophoreMT recognizes the complete water context and
projects one explicitly retained donor into a complementary acceptor.
The archived handoff includes a nonidentity atom-map control and cold
native readback. BindingMT owns the saved S0/H/S1 association.
See [the case and verification](archive/binding_site_regional_case.md).

The BindingMT 0.2.0 candidate records joint acceptance and
PharmacophoreMT's Python check.
S1 retains the original region `[1]`, the recognition context `[0, 1, 2]`
and the donor projection `[1, 0]`. The evidence includes native reloading
from nm/ps into pm/fs and superposition through the PharmacophoreMT addon.
Direct import of S1 and the exact hypothesis was subsequently verified in
the [PharmacophoreMT panel](viewer_addon_workflow.md#open-the-saved-bindingsite-case-h).
[Joint acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11437) ·
[PharmacophoreMT check](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/a3869d48132f9f5832abfe753372455133b897be/devguide/archive/binding_site_regional_case.md)

## Cached MolSysViewer overlay contract — 2026-11-24

`Pharmacophore.add_to_molsysviewer()` has closed ArgDigest admission and retains
the positional call. Sphere and directed-sphere sites share one Viewer batch.
The wrapper forwards explicit center and radius quantities, directions, model
name and original tag. MolSysViewer validates and converts the batch through
its public API. Other supported geometries use the addon's shape projection.
See
[Forgejo #192](https://git.uibcdf.org/MolI/pharmacophoremt/issues/192) and the
[verification report](archive/molsysviewer_cached_overlay_contract.md).

`Pharmacophore.show()` opens linked systems through the current MolSysMT
view factory and opens a separate canvas for a detached model. Both paths
retain the supplied palette and give `PHMT-E001` when MolSysViewer is
unavailable. [Forgejo #193](https://git.uibcdf.org/MolI/pharmacophoremt/issues/193) ·
[Verification](archive/pharmacophore_show_viewer_dispatch.md)

## Cached site selection and properties — 2026-11-24

`Pharmacophore.get()` now uses closed definition-owned argument admission.
Integer selections include NumPy arrays and preserve order, repeated entries
and Python negative offsets. Directions use a zero vector for sites without a
stored direction, including in the cached viewer batch. The positional
control and return ordering are preserved. See
[Forgejo #191](https://git.uibcdf.org/MolI/pharmacophoremt/issues/191) and the
[verification report](archive/pharmacophore_get_site_queries.md).

## Saved rigid consensus argument control — 2026-11-24

`summarize_rigid_consensus()` exposes keyword-only `skip_digestion=False`
through a closed definition-owned contract. Both modes validate the recorded
method, completion, counts and hypothesis site references. Valid saved
reports give a detached summary without molecular access or new attribution.
See [Forgejo #190](https://git.uibcdf.org/MolI/pharmacophoremt/issues/190) and the
[verification report](archive/rigid_consensus_summary_argument_control.md).

The exported `validation` functions and both validators' constructors and
runs now have explicit ArgDigest controls.

## Retrospective evaluator option forwarding — 2026-11-24

`RetrospectiveValidator.run()` now forwards evaluator options with their
original names, values and identities in ordinary and bypass operation.
Its own cohort, metric, failure-policy and boolean digestion remains active
on the ordinary path. The selected evaluator validates its own options.
See [Forgejo #189](https://git.uibcdf.org/MolI/pharmacophoremt/issues/189) and the
[verification report](archive/retrospective_evaluator_option_forwarding.md).

## Leave-one-out argument controls — 2026-11-24

`LeaveOneOutValidator` now declares the constructor's keyword-only
`skip_digestion=False` and its existing positional-or-keyword `run()` control
in definition-owned contracts. Each round passes the modeler and evaluator
their original options. The selected evaluator retains its own admission,
while the threshold, required factory and round accounting retain their checks.
See [Forgejo #188](https://git.uibcdf.org/MolI/pharmacophoremt/issues/188) and the
[verification report](archive/leave_one_out_argument_controls.md).

## Retrospective validator constructor argument control — 2026-11-24

`RetrospectiveValidator` now declares keyword-only `skip_digestion=False` on its
existing closed constructor contract. Both modes retain the explicit native
evaluator, inert historical threshold and score-criterion checks. The
constructor control is independent of `run()` and native evaluator admission.
The 245 selected source cases passed. See
[Forgejo #187](https://git.uibcdf.org/MolI/pharmacophoremt/issues/187) and the
[verification report](archive/retrospective_validator_argument_control.md).

## Detached screening-result argument controls — 2026-11-23

`summarize_screening_results` and `compare_screening_results` now expose
keyword-only `skip_digestion=False`. Cohort, mapping, native evidence, criterion
and metric checks apply in both modes. Each comparison arm uses default summary
admission. The 349 selected source cases passed, and the retained ESR1 replay
gave identical complete summaries and paired results across modes. See
[Forgejo #186](https://git.uibcdf.org/MolI/pharmacophoremt/issues/186) and the
[verification report](archive/batch_result_argument_controls.md).

## Saved screening-run argument controls — 2026-11-23

`summarize_screening_run` and `compare_screening_runs` now expose keyword-only
`skip_digestion=False`. The existing view, cohort, mapping, label, criterion and
metric checks apply in both modes. The comparison keeps each arm summary on
ordinary admission. All 314 selected source checks passed. The retained original
and linked runs give identical full results across modes. See
[Forgejo #185](https://git.uibcdf.org/MolI/pharmacophoremt/issues/185) and the
[verification report](archive/saved_run_argument_controls.md).

## Comparing original and linked screening runs — 2026-11-23

The [saved comparison recipe](../docs/content/cookbook/saved_run_comparison.md#compare-an-archived-run-with-its-linked-run)
now shows label-free progress and provenance inspection followed by paired
analysis with an explicit labelled cohort. For the retained original and
either linked run, one item has a score in both arms. AUC and BEDROC deltas
remain undefined. The saved bytes are unchanged. See
[Forgejo #184](https://git.uibcdf.org/MolI/pharmacophoremt/issues/184) and the
[verification report](archive/prepared_linked_run_comparison.md).

## Linked screening runs after a software change — 2026-11-23

The [linked-run recipe](../docs/content/cookbook/recoverable_prepared_screening.md#start-a-linked-run-after-a-software-change)
was exercised against a real pre-#142 partial store. Its original result remains
readable even with scientific imports blocked. The two new runs confirm both
declared items with distinct identities, the original parent ID and identical
full results to each other. Original storage, query and manifest bytes remain
intact. See [Forgejo #183](https://git.uibcdf.org/MolI/pharmacophoremt/issues/183)
and the [verification report](archive/prepared_linked_run_after_software_change.md).

## Prepared screening restart diagnostics — 2026-11-23

The guided writer and expert store identify the first incompatible saved binding
as `query`, `context`, or `manifest` in `PHMT-E201`. The no-write guard exercises
partial runs, independent saved reading and continuation of only the remaining
work with the original inputs. The [source report](archive/prepared_run_binding_diagnostics.md)
records 113 selected passing cases. [Forgejo #142](https://git.uibcdf.org/MolI/pharmacophoremt/issues/142)

## Rigid ligand model admission — 2026-11-23

`from_rigid_ligands` now declares keyword-only `skip_digestion=False` and uses
its definition-owned ArgDigest contract. The constructor validates prepared
records, pivot index, strategy choices, quantities and search budgets before
feature extraction. Its public children validate independently. The scientific
body remains identical after admission. This completes explicit controls for
the ten inspected modeling functions. Broader historical #6 adoption and full
later-head qualification remain open. [Forgejo #37](https://git.uibcdf.org/MolI/pharmacophoremt/issues/37) · [Archived report](archive/rigid_model_argument_controls.md)

## Historical issue recovery — 2026-11-23

Forgejo holds 101 partial historical issue copies and 24 recovered comments.
Ninety-one are closed according to their resolved reports. Ten retain active or
recorded follow-up. The third batch recovered 51 issue texts from creation
requests with positive source responses and one comment for #238. The responses
omit the original issue authors. Nine standalone comments for #10, #23 and #106
remain local pending the original issue bodies. The [issue map](ISSUE_TRACKING.md#partial-recovery-from-local-captures)
links the copies, owning reports and receipts. Seventy-one documented issue
references await a source body. The next verification is a comparison with the
original tracker after explicit GitHub resumption or with a newly available
capture of the remaining records. [Creation receipt batch](evidence/forgejo_issue_creation_recovery_20261123.json).

## Aligned clique model admission — 2026-11-23

`from_aligned_ligand_cliques` now declares the keyword-only
`skip_digestion=False` option and uses the definition-owned ArgDigest contract.
Native validators check prepared ligand records, feature families, physical
quantities and search bounds before extraction. The public children validate
independently. One ligand is still accepted with `min_support=1`.
The 581 passing source cases include 40 new controls. Evidence and scope are in
[Forgejo #36](https://git.uibcdf.org/MolI/pharmacophoremt/issues/36) and its [archived report](archive/aligned_clique_model_argument_controls.md).

## Final legacy retirement — 2026-11-20

[Authorized retirement](legacy_retirement_20261120.md) removed the old clone's
contents/.git and 27 reconstructible temporary source checkouts. Only the empty
old root directory remains (4 KiB), preserving the terminal cwd by agreement.
The old Conda prefix was left unchanged; its PHMT target was intentionally
retired and it is no longer a development environment. All 10,582 Git objects,
required payloads and metadata are preserved. 130 links were rehomed and 48 empty
artifact directories retained so current copies no longer depend on the old root.
[Forgejo #35](https://git.uibcdf.org/MolI/pharmacophoremt/issues/35) owns the
[receipt](evidence/legacy_retirement_20261120.json), interruptions and recovery.
Post-retirement custody, Git connectivity and isolated new-environment imports
passed before development resumed.

## Forgejo receiving — 2026-11-19

Liliana explicitly resumed local development using Forgejo while the LMMV
GitHub suspension continues. Use the [transition record](forgejo_transition_20261119.md)
and [issue mapping](ISSUE_TRACKING.md). **Do not interact with GitHub**, including
read-only probes, CI queries or recovery posts. Forgejo origin is authorized;
the earlier all-origin pause is historical. No new release is selected.

[Forgejo #33](https://git.uibcdf.org/MolI/pharmacophoremt/issues/33) owns this
transition. The legacy clone's two unpublished commits ea46c95 and 998467e are
preserved by merge b6fa652959fd84f621b5b875fec03045f89584d8, together with the
Forgejo-only guide and issue-mapping commits 79fc853 and dbabe6d. The six
existing tags retain identical objects. The synchronized guide is preserved.
Local receiving is verified: all 30,820 selected development entries match their
source; three SDKs are independent of legacy Git objects. The new environment
passes 561 distinct selected source cases (131/216/189/25), with zero failures/
errors/skips. The [new receipt](evidence/forgejo_transition_20261119.json) and
transition record keep scope, original failed collection attempt and limitations.
Forgejo #33 records the exact committed delivery and push/readback outcome.

## Legacy cleanup — 2026-11-20

[Authorized cleanup](legacy_cleanup_20261120.md) removed 136 reconstructible/cache
subtrees from the old clone, reducing its allocated size from 13.17 to 1.83 GB.
At that earlier checkpoint, the old root and original assets were retained and
its connectivity/import checks passed. Final retirement above supersedes that
old-root location; the earlier receipt keeps its original observations.
A private version-probe tag and 270 generated metadata files were preserved first.
[Forgejo #34](https://git.uibcdf.org/MolI/pharmacophoremt/issues/34) owns the exact
allowlist/recovery receipt. The original scientific scope and qualification
limits are recorded below.

## Development context and retained evidence

The new checkout is `/fast_data/home/liliana/repos@MolI/pharmacophoremt`.
Liliana selected the existing Conda environment `MolI_dev@3.14`. Use
`/fast_data/home/liliana/miniconda3/envs/MolI_dev@3.14/bin/python` explicitly.
An execution shell may still inherit the retired prefix; its PHMT editable
target is empty. Select the active interpreter explicitly.
Current editable metadata is older than this documentary merge; it is not the
historical private wheel or an exact-head installed artifact.

The historical controlled receiving context and ignored development assets have
a separate relocation route in the transition record. Preserve original provider
pins/native origins and original receipts. Do not change providers to make a
migration check pass or mutate the legacy shared prefix. The migration receipt
qualifies 561 selected source cases in its recorded provider context. Full
shared-environment closure and wider scientific compatibility remain open.

## Historical hypothesis controls — 2026-11-15

The latest implementation at the November 15 pause was
[GitHub #238's hypothesis controls](hypothesis_argument_controls.md),
producer 38a3ce23331e2436987f94d87832f93fe8402fd6, previously received at f1f283e.
It adds explicit keyword-only `skip_digestion=False` and definition-owned
ArgDigest admission to `get_aligned_consensus_hypotheses`. Nine native validators
and the shared count/support check precede discovery; scientific logic remains.

[Original evidence](evidence/hypothesis_argument_controls_20261115.json)
receives **131/216/189/25 distinct cases per source/private-installed context**
(561/context), including 131 new controls. Original private wheel
`0.6.0+40.g38a3ce2`, SHA-256
`bda64876243e64be415bdaa55fc8a4175cacf6568240906d04986ea505ddede5`,
is retained without rebuilding. Its 246 payloads/191 equal Python bodies,
173 target-only modules/group, 27 distribution controls and strict docs retain
their original identities. Migration checks add only their stated scope.
The original rigid 512 MiB DATA MemoryError/empty XML and later unchanged
25-case pass with 1 GiB DATA remain distinct.

The [bounded modeling inventory](consensus_argument_controls.md) is complete for
its ten inspected controls. The broader #6 migration remains partial. The mature
pre-1.0 plan is in the [roadmap](roadmap.md).

## Gates and recovery that remain open

[Historical pause checkpoint](checkpoint_history_20261115.md) and
[pause handoff](pause_and_restart_20261115.md) preserve exact earlier observations.
[Prepared GitHub recovery](evidence/hypothesis_argument_controls_delivery_recovery_20261115.json)
is deferred until explicit GitHub resumption: #238/#6 responses succeeded but
independent readback is unreceived; #9 presence is unknown and #23 was not posted.
[#239's creation snapshot](evidence/hypothesis_preflight_proposal_239_snapshot_20261115.json)
remains separate. Forgejo continuation does not resolve those unavailable records.

[Source-only 0.6.0](release_0_6_0_source_cut.md) retains tag object
529fb2d01383513d7a21b105b76f51b288acf9fa at
327dcbb1a35bb22bb8e8071c16514c7d1301ce47. Original full source run43607484734
attempt1 receives eight Linux x86_64/macOS arm64 × Python3.11–3.14 cells,
3,703 cases/cell, zero skips, 48 warnings and 128 XML paths. Policy43615674988,
publication43615679874 and tag-policy43619324161 remain separate. These results
do not qualify later heads, current editable providers or a public package.

Full later-head source/installed/public/provider/platform, biological/human/scale
and publishing gates remain open under their historical #9/#10/#23 owners and
new Forgejo continuation issues as needed. Routine transition commits use
`[skip ci]`; no remote CI is requested. Preserve publisher/shared-prefix/native/
data pauses and stopped #148/#165 work. Heavy tasks require fresh capacity
checks and conservative serial limits; observations do not reserve resources.
Retained migration resources have a 2026-11-29 review, without automatic deletion.
