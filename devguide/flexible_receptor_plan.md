# Flexible receptor pharmacophores

Working plan of 2026-12-27 for [PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
and related research. The [roadmap](roadmap.md#priorities-after-the-scientific-review--2026-12-27)
sets the project priorities. This plan orders the work within flexible
modeling. Only the evidence linked below has been measured.

The [FKBP transfer comparison](archive/fkbp_transfer.md) measures
geometric coverage at three amplitudes for each protein. Smaller
motions preserve more structures but add no accepted directional
class. Test a relevant pocket motion before expanding the ensemble.
The [core comparison](archive/fkbp_cores.md) preserves that result
after measuring depth. Keep nearest-center members for the current
geometric comparison. The [observed medoids](../docs/content/cookbook/fkbp_core_models.ipynb)
reduce no class's mean distance on the third replicas. Test new
proposals against the specific target that changes in MD and retain
the bond and close-contact witnesses. Geometric cores require
kinetic testing before any basin interpretation.
The [prediction test](archive/fkbp_prediction.md) leaves the class
rate as a reference. The [guided experiment](archive/fkbp_elastic_opening.md)
uses a specific Tyr82 motion from R1, matched directions and the
two-stage geometry from [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13).
The chosen event includes a 96.4° O–H reorientation. No draw
reaches its destination class. The [recurring opening study](archive/fkbp_rotamer_comparison.md)
tests six stratified pairs. Local rotations create clear sites at
other positions. The [coupled comparison](archive/fkbp_coupled_motion.md)
reproduces one of six destinations when local placement accompanies
the observed torsions. The [local calibration](archive/fkbp_local_calibration.md)
protects a donor and the observed blocker atoms, preserves the
paired controls and repairs peptide seams. The [replica comparison](archive/fkbp_protection_ablation.md)
finds that the minimal R1 mask permits excess anchor motion.
The full mask keeps the reserved controls. The [target-guided comparison](archive/fkbp_target_guidance.md)
recovers four of eight disclosed destinations at 0.05 nm.
The steric and position-ranked libraries recover zero.
The [receptor-only nomination](archive/fkbp_receptor_nomination.md)
locks its hypotheses before opening the future coordinates on
the same collection. It reaches its nominated points and
misses all eight observed openings at 0.05 nm. Compare
[elastic nominations](pending_proposals/fkbp_elastic_nomination_replication.md)
and qualify new trajectories for independent validation.
The [matched Cα elastic study](fkbp_elastic_nomination_results.md)
abstains on all direct proposals and finds only one false alert
after local completion. The [covalent torsional comparison](archive/fkbp_torsional_study.md)
preserves bond geometry and recovers two of eight opening
windows after fixing the hydroxyl torsion in both bases.
The false-alert denominator remains 16 of 16.
The [power scenarios](pending_proposals/paired_ensemble_screening.md#precision-check--2026-12-31)
illustrate how large an independent paired test can become.

## What should a user be able to do?

Given a prepared protein and a proposed site, start with one structure.
Add structures from elastic modes, molecular dynamics (MD) or experiment.
Inspect which complementary ligand features move together, which become
obstructed and which proposals depend on a particular conformation.
Reopen the actual model and source atoms behind each conclusion. A user
can stop here without supplying any ligand or running docking.

| Question | What we have | Decision still to make |
| --- | --- | --- |
| Can we repeat the same construction? | [187L](dynamics_and_msm.md#whole-protein-clearance-and-signed-modes--2026-12-28) retains five locally clear centers per structure. Two clear the whole protein, including on three signed ANM paths. | Which hypotheses survive on an independently stable site? |
| Can we distinguish compatible states? | [Two crystal poses](dynamics_and_msm.md#crystal-contrast-result--2026-12-28) separate a stable benzene decision from two Val111 vetoes on n-hexylbenzene. | How often does the same rule imply a change where none is independently supported? |
| Does flexibility improve screening? | In the [L99A comparison](receptor_ensemble_screening.md#paired-l99a-result--2026-12-01) both arms hit 4/4 binders and 14/15 assay nondetections. Both paired intervals included zero. | Can we recover more binders at the same false-positive rate and cost on unseen series? |

Carry the [point clearance results](#a-check-each-point-against-the-whole-protein)
into the [mapped controls](#b-qualify-a-contrast-before-sampling-more-structures).
The first product is an [ensemble a user can inspect](#c-build-and-inspect-an-ensemble-of-models).
Its value for [screening](#d-decide-whether-flexibility-helps-screening)
requires a separate test. The [complex trajectory study](#parallel-study-of-observed-interactions)
can proceed independently once the necessary inputs are available.

The companion [MSM study in pharmacophore space](pharmacophore_msm_plan.md)
uses the time-ordered MD models from C. Its synthetic controls can
start alongside A. It tests a separate selection rule for screening
without changing the primary comparison in D.

The [shared definition of pharmacophore space](pharmacophore_space.md)
specifies what can change within and between models. After C, test
[compression and selection](#compression-and-selection) separately.
[Elastic coverage of MD basins](#can-elastic-modes-cover-the-md-basins)
can be studied once independent MD supports those basins. The
[order of experiments](pharmacophore_msm_plan.md#order-of-experiments)
connects the two plans. Calibrate geometric resolution separately from
the later decision about how many kinetic basins the data support.

## Reference systems and their roles

Select systems for the evidence they can supply. The first two rows
are controls. The later roles require independent admission. The
[MSM study](pharmacophore_msm_plan.md) shares this register.

| Role | Current candidate or gap | Test before use |
| --- | --- | --- |
| Synthetic models with known states | [Crossed chemical and steric patterns](pharmacophore_space.md#synthetic-examples-with-known-answers) and [ordered strings](archive/pharmacophore_state_trajectory.md) | Recover the expected comparisons and counts without molecular labels. |
| Rigid negative control | Start with identical copies and rigid transformations of a prepared receptor. The [experimental zinc shell](../docs/content/validation/fkbp12_ensemble.md) qualifies one probe. | Recover one model after fitting. Quantify any false changes on the stable site at the declared resolution. |
| T4 lysozyme L99A | 181L site definition and mapped 187L geometry. Independent ligand-free MD is still needed. | Reproduce A. Preserve ligand history and separate preparations. |
| Known cavity conformations | 4W52 A and 4W59 A/B meet the [placed-pose contrast](dynamics_and_msm.md#crystal-contrast-result--2026-12-28). Physical access remains unresolved. | Retain the alternate labels. Use separate evidence for a route to the exterior. |
| Multiple conformational basins | [FKBP12](archive/fkbp12_ensemble.md) permits geometric comparison. Neither space supports slow groups in this test. | Withhold protein labels during pharmacophore assignment. Compare partitions at the same held-out times, allowing either to have fewer states. |
| Screening and replication | New assay panel with reviewed positives and negatives. Reserve a second site with different chemistry. | Check series independence, statistical precision and applicable budgets under D. Keep the inspected L99A panel in development. |

Before each study, record the system ID, source, usage rights, preparation,
mapping, ligand history, replicas, observation intervals, independent
evidence, intended role and split. Mark each role eligible, restricted
or unresolved with a reason. A system may serve several roles. Do not
reuse a system or series that informed a choice as independent evidence
for that choice.

## A. Check each point against the whole protein

**Measured on 2026-12-28.** The [paired test and signed mode check](dynamics_and_msm.md#whole-protein-clearance-and-signed-modes--2026-12-28)
identify Arg95 O, Gly107 O and Phe114 O as blockers missed by the 35
local exclusions. Retain these three cases and both clear points. A
second test found two required spheres completely blocked in every
member. This limits the use of the original five-point hypothesis.

The protocol below applies to the [archived 187L inputs and pinned sources](dynamics_and_msm.md#reproduction).
Change only the set of receptor atoms examined for clearance.

1. Verify the MolSysMT and PHMT manifests. Reconstruct the five aligned
   proteins with the [existing driver](../devtools/compare_187l_receptors.py),
   chemical state, periodic checks and 15 anchors. Reopen each native query.
   Recover the full atom map from the prepared protein. Partition its
   heavy atoms by identity into the 35 site atoms and their complement.
   Require a disjoint, exhaustive partition including the atoms that
   define the projections.
2. Make **25 rows** keyed by member and mapped donor pair. For each row
   examine the fixed reference point and the corresponding current
   center separately. For each point record the nearest atom identities,
   distances and signed clearance (distance minus 0.12 nm) in both sets.
   Keep ties. Check that the minimum over all heavy atoms agrees with
   the smaller of the two minima. Record the center displacement and
   the fixed point's 0.05 nm positive-site test separately.
3. Reproduce the five reference and 20 alternative local checks before
   comparing local and whole-protein decisions. Preserve the driver's
   ambiguity guard within 1e-12 nm of a decision boundary. Flag these
   cases for review. Keep missing or invalid inputs unassessed.
   The [native pose evaluator](../pharmacophoremt/screening/pose_evaluation.py)
   retains its own documented boundary rules for actual poses.
4. Test a blocker outside the site, a clear point, a tie, a boundary,
   a rigid transform, reordered atoms with a valid map, a broken map
   and a split periodic image. Require matching identities and decisions
   under nm and angstrom policies and a fresh replay. Adding exclusions
   cannot rescue a veto. The two point definitions coincide at the root.

The [25 rows](evidence/187l_clearance_20261228.csv) reproduce the earlier
local decisions. The [60 additional rows](evidence/187l_modes_20261228.csv)
test sign and amplitude at the same radii. One proposal repeats an earlier
sample. Use these as regression controls for obstructions, coexisting
features and duplicate detection. A whole ligand, a route to the
exterior and binding each require other evidence.

## B. Qualify a contrast before sampling more structures

**Partially measured on 2026-12-28.** In the [crystal exercise](../docs/content/cookbook/lysozyme_crystal_contrast.ipynb)
the same 3GZ pose fits 4W59 A and clashes with two Val111 atoms in both
4W52 A and 4W59 B. A 90° rotation and translation preserve all six
decisions. The smaller BNZ pose fits all three. A second site is needed
to measure false changes in an independently stable receptor.

**2026-12-31.** The [zinc control](ensemble_validation_sequence.md#measured-decisions)
meets the local displacement criterion under both fits. The separate
FKBP12 experiment retained three proposals, all in the initial
geometric class. Test new proposals against independent geometry
before expanding sampling. Keep the 187L failures visible.
For a required sphere, report
total containment in an exclusion separately from a failed ligand search.

- Keep the [same-structure test](../tests/test_public_receptor_generation.py).
  Include a pose whose features fit only one structure while clearance
  holds only in another. The ensemble must reject it. Include a genuine
  positive in one member and a rigid copy with the same verdict.
- For a mapped experimental pair, predeclare the structural difference,
  the independent evidence for it and a fixed placed control before
  reading PHMT scores. Require one complete match and a specific steric
  veto in the other member. Trace the veto to mapped atoms and repeat
  after a common rigid transform. Include a stable site as a control.
- The [different exterior link counts](receptor_ensemble_screening.md#bindingmt-accessibility-controls--2026-11-30)
  in 4W52 and 4W59 concern particular components and probes. They
  leave physical access unresolved. Keep an unknown path separate from
  a closed path and from a pose clash. Never reject a pose solely
  because exterior connectivity is unknown.

Proceed to a claim about opening only after the independent contrast
and stable controls pass. If the evidence cannot distinguish the states,
report that limitation and restrict C to descriptive geometry.

### Two faces with shared exclusions

The [native generator](../pharmacophoremt/modeler/receptor_generation.py)
builds [one exclusion recipe](receptor_generation_exclusions.md) per
call and attaches copies to every alternative. In the [crossed example](pharmacophore_space.md#synthetic-examples-with-known-answers)
exclusions can differ between alternatives at one time. Keep that
example for information retention. Test this additional geometry
before interpreting the molecular ensembles.

In aligned coordinates place an aromatic center at the origin with
its axis along z. Use a single 0.30 nm face offset with a hypothesis
budget of at least two. Check the total enumeration is two and both
targets at z = +0.30 and −0.30 nm were returned. Keep the same
mapped heavy atoms, with one blocker moving along z. Give all exclusions
radius 0.12 nm. Choose the remaining atoms so they clear both centers.
The table gives signed clearance from the moving atom alone.

| Blocker z (nm) | Positive-z target (nm) | Negative-z target (nm) | Clear target |
| ---: | ---: | ---: | --- |
| +0.34 | −0.08 | +0.52 | Negative z |
| −0.34 | +0.52 | −0.08 | Positive z |

For each structure verify both hypotheses were generated with the
same exclusion geometry and that the positive centers stayed fixed.
Recover the table by an independent distance check. Verify whole-set
clearance decisions, retain the limiting atom and swap the sign of
the supplied axis. Match targets by position after that swap. Test
a common rigid transform and both unit policies. A missing blocker
record makes the comparison unassessed.

An observer recording only that *some* face is clear sees no change.
Predicting whether the positive-z face is clear tests local information
at a fixed place. This [forecast](pharmacophore_msm_plan.md#predict-the-same-event-across-partitions)
uses an axis fixed in the site, independent of the provider's sign.
These are analytical point checks, with no claim about a whole ligand,
access from outside or binding.

The [native result](dynamics_and_msm.md#shared-exclusions--2026-12-31)
reproduced both rows, including the sign and missing-data controls.
The [notebook](../docs/content/cookbook/shared_exclusions.ipynb)
distinguishes the margin to the moving atom from the overall minimum.

## C. Build and inspect an ensemble of models

**Select structures before seeing hits.** Use the [construction rules](dynamics_and_msm.md#a-model-for-each-structure).
Keep one static baseline per preparation. Count a shared initial structure
once in the inventory. Report it separately from each source's alternatives.
Never combine different chemical states or pool elastic counts with MD time.
For the [kinetic study](pharmacophore_msm_plan.md#1-define-one-observation-at-each-time)
preserve the complete ordered series before selecting representatives.
Keep repeated observations, segment boundaries and missing times. A
shared initial structure can occupy its own time in a trajectory even
when the model inventory stores it only once.

| Source | Design and controls | Interpretation |
| --- | --- | --- |
| Static and experimental | One-member replay, independently mapped alternatives and duplicated or rigidly moved copies | Baseline, structural contrast and invariance |
| ElastNetMT | Freeze mode combinations, signs, amplitudes, seed, interpolation, relaxation policy and rejection criteria. Check local bonds, contacts and redundancy before selection. | Sensitivity to a designed displacement. Retain lineage and rejections. |
| MD via MolSysMT | Freeze preparation, ligand history, replicas, analyzed intervals, stride, cells and alignment. Compare independent blocks or replicas and a second stride. | Frequency in the sampled frames. Population claims require separate equilibration, weighting and correlation analysis. |

The 187L trajectory spans 0.02 ps with para-xylene present. Projection
onto the protein preserves that history. Source a genuinely ligand-free
trajectory for the apo question. Compare sources at equal numbers of
usable representatives and report how much local motion each covers.
If one source lacks enough valid members, mark that comparison incomplete.
Do not replace rejected structures after viewing their matches.

**Construct and compare.** Start with the five donor projections.
Reuse [native receptor generation](public_receptor_generation.md) and
[placed evaluation](placed_pose_workflow.md). Add other feature families
individually with a mapped positive, an absence and an orientation or
symmetry control where applicable. Require a second site with different
chemistry before generalizing the workflow.

1. Save one inventory per usable structure, including each alternative
   hypothesis with its own features and exclusions. Keep source digests,
   structure ID, `structure_index`, atom map, state, fit residuals and
   transform. Restore the single-structure result exactly.
2. Follow mapped atoms to explain changes in the site. Independently
   compare the [chemical, steric and joint views](pharmacophore_space.md#candidate-dissimilarities)
   without source identities. Flag exchanges of supplying atoms that
   preserve the ligand opportunities. Freeze tolerances before comparing
   sources. Track ambiguous assignments and missing maps. Test an
   alternative anchor selection and compare with internal distances.
3. Export a feature-by-structure table with present, absent and unknown
   entries, plus separate clearance outcomes. Show the present count
   over assessed members, the assessed count over requested members and
   rejection reasons. Assign absence only after successful evaluation.
   Report spatial spread and joint support on the **same assessed members**.
   Count a structure once if one of its hypotheses contains the complete
   combination. Never merge incompatible alternatives within a structure.
4. Compare [three approaches](pharmacophore_space.md#three-ways-to-assign-microstates)
   on the same models. Evaluate distance and tolerance to observed
   representatives, k-means on complete observations and sparse grid
   patterns. Check [resolution](pharmacophore_space.md#calibrate-the-resolution)
   and [computational cost](pharmacophore_space.md#scale-to-long-trajectories)
   on development data. Test duplicate sensitivity, ambiguity and the
   [grid and co-occurrence controls](pharmacophore_comparison_audit.md#analytical-controls).
   Select an actual member of each group and retain its membership list.
   Preserve uncertainty for unseen combinations. Apply the
   [compression or selection criteria](#compression-and-selection)
   appropriate to the intended use of these representatives.

**Acceptance example for the summary.** In a synthetic set with four
assessed structures and one missing map, let A occur in structures 1
and 2 and B in 3 and 4. Both features have support 2/4 with coverage
4/5. Their joint support is 0/4. No representative can require both.
Repeat with A and B together in 1 and 2. The marginal counts stay fixed
and joint support becomes 2/4. Reopening the models must reproduce both
answers, even after changing their input order.

**First user exercise.** Starting from a site, reopen the baseline and
a representative, identify a persistent feature and a state-dependent
one in the controls, then explain a veto from its source atom. Verify
the same answer with the saved models and the full table. A summary
may describe alternatives. A screening query must preserve a combination
that actually coexists, including its exclusions.

## Compression and selection

Treat these as separate experiments on a frozen inventory.

| Objective | Comparison | Decision |
| --- | --- | --- |
| Compression | Replay the same placed controls on every model and on the proposed subset. Keep the matching and aggregation rules fixed. | Require identical declared decisions and unresolved statuses to substitute the subset for this workload. Check scores and ranks too if those are claimed to be preserved. Report work saved. |
| Selection | Choose representatives by a prespecified rule and evaluate them against alternatives at the same cost on held-out compounds. | Report gains and losses. Judge improvement using the paired endpoint under D or the separate MSM comparison. |

For a fixed pose accepted by any complete member, removing members can
only preserve a hit or lose it. A new hit under this compression test
requires an audit of the query, pose, assignment and schedule. Preserve
supporting member IDs even if fewer are retained. If the subset changes
a required result, keep the full set for that result. The subset can
still enter a declared selection study. Never call a change in the
search budget a benefit of compression.

## Can elastic modes cover the MD basins?

**Question.** Which pharmacophoric arrangements in the cores of
independently supported MD basins can be reached by elastic proposals?
This comparison depends on the [MSM basin controls](pharmacophore_msm_plan.md#3-count-transitions-and-look-for-basins).
If the data support only a geometric partition, report coverage of
geometric classes and leave basin coverage unresolved.

1. Fit the [assignment rule](pharmacophore_space.md#assign-states-and-examine-resolution)
   on development MD. Qualify the basins on separate replicas. Before
   seeing elastic projections, freeze the site, preparation, alignment,
   comparison profile, fitted assignment rule, novelty limits, core
   membership criterion and supported basins. Define how to handle uncertain
   membership. Never refit on pooled elastic and MD observations.
2. Start from a matched reference and exclude the starting structure
   from the proposal count. Keep a static baseline. Compare individual
   modes and mixtures under the [ElastNetMT handoff](https://git.uibcdf.org/MolI/elastnetmt/issues/13).
   Record modes, signs, displacement convention, relaxation, seed,
   lineage and rejected proposals. Match attempted budgets and compare
   at common accepted counts and local displacement ranges where possible.
3. Assign each valid proposal once with the frozen rule. A hit requires
   an unambiguous assignment inside a supported core. Keep boundary,
   ambiguous, out-of-range, invalid and failed observations separate.
   Report per-core hit counts, nearest distances, within-core diversity,
   unique versus repeated models and the fraction left unassigned.
4. At each budget report the number of distinct cores hit divided by
   the number of eligible MD cores. Report cores already covered by
   the reference and additional cores separately. An empty denominator
   is unassessed. Include elapsed time, acceptance rate, preparation and
   sampling costs, variability across seeds and sensitivity to resolution.

Suppose MD supports cores A, B and C. The reference covers A. Four
proposals receive A, B, B and unassigned. They cover 2/3 of the cores
and add only B to the reference. One of four proposals is unassigned.
Reordering this set or repeating B cannot increase distinct coverage.
Elastic proposal counts carry no MD populations, residence times or
transitions. Test screening independently.

## D. Decide whether flexibility helps screening

Use the [paired protocol](receptor_ensemble_screening.md#held-out-cohort-and-comparison-protocol--2026-11-30)
as the starting point for a **new** preregistration of a selection
experiment. A subset need not pass a lossless compression test to enter
this comparison. The inspected L99A series, development ligands and
sites used to tune choices remain development evidence. The following
design is proposed for review.

1. **Before unblinding**, identify an independent assay panel with
   reviewed labels and enough distinct active and inactive series.
   Freeze eligibility, series splits, cutoff ties, budgets, search order,
   primary comparison, minimum useful gain, allowed unresolved rate and
   precision requirement. Justify panel size against that gain. With
   inadequate data, report feasibility only. Keep poses, conformers and
   related series together when splitting. Exclude test ligands from
   site and model selection.
2. Compare static, repeated static, elastic and MD arms. Hold the library,
   candidate placements, chemistry and score fixed. Balance receptor
   slots across ensemble arms. Run the repeated static control through
   the ensemble schedule with the reference in every slot. It must
   reproduce the baseline on the same completed placements. Give every
   arm the same total query and wall-time limits per ligand. Record
   construction, sampling and search costs separately. Include a simple
   center-only control and compare models with and without exclusions
   to identify the source of a gain.
3. A pose passes when one complete hypothesis in one member satisfies
   every required feature and veto check. Keep the supporting member,
   hypothesis and assignment. A compound with a complete hit is positive.
   A failure-free, exhausted schedule without a hit is negative. All
   other compounds remain unresolved. Preserve every scheduled call.
   Compare binary hits with ranking by the fraction of scheduled calls
   matched. A call counts once regardless of the number of assignments.
   Keep score bounds for incomplete schedules. If ranks are incomplete,
   label any comparison on the jointly complete subset as secondary.
4. **Primary comparison proposed for review.** Measure the change in
   binder recovery from static to elastic at a common false-positive
   rate capped at 10%, with the existing tie rule. Report the achieved
   rate, paired 95% intervals resampling whole series, early enrichment,
   new and lost active series, false positives, unresolved compounds and
   time. Report MD and other comparisons separately. Do not select the
   best arm after seeing the panel.
5. Recommend a screening change only if the lower interval bound exceeds
   the prespecified useful gain, costs and unresolved rates meet their
   limits and the gain survives the controls and an independent repeat.
   An interval spanning the useful gain leaves the decision open. An
   upper bound below it argues against adoption for that use. Keep the
   baseline in either case and publish losses and null results.

**Decisions still open.** Select a stable control and an independent
replication site, ligand-free MD and the assay panel. Fix the sampling
budget and meaningful effect size for the intended use before starting
the corresponding comparisons. These choices do not block A.

## Parallel study of observed interactions

The [Dynophores precedent](dynamics_and_msm.md#literature-and-implementation-choices--2026-12-27)
addresses a different user question. Given an MD trajectory of a complex,
which interactions did the ligand actually make and when did partners
change? Require the ligand, its atom map, the receptor and the time axis.
Use MolSysMT interaction observations with explicit definitions. Retain
ligand feature atoms, interaction type, partner atoms, aligned positions,
replica, step and time. Distinguish a partner switch from a lost contact
and a missing observation. Test a short trace with all three events and
verify the counts and co-occurrences by independent inspection.

Deliver a time series and spatial distributions with assessed intervals.
Keep trajectory order and block uncertainty. The [hydration study](hydration_design_plan.md)
requires retained waters. Its [analytical exercise](../docs/content/cookbook/water_bridge_exchange.ipynb)
separates changes in water identity from changes in a directed path.
The projected 187L protein cannot establish either hydration or
observed ligand contacts.

## Delivery and ownership

- [MolSysMT](https://git.uibcdf.org/MolI/molsysmt/issues/799) owns molecular
  access, chemistry, mapping and geometry. [ElastNetMT](https://git.uibcdf.org/MolI/elastnetmt/issues/13)
  owns elastic sampling. [BindingMT](https://git.uibcdf.org/MolI/bindingmt/issues/103)
  owns site handoff and docking. [TopoMT](https://git.uibcdf.org/MolI/topomt/issues/154)
  owns pocket correspondence and exterior paths, including probe settings
  and uncertainty. Its [ensemble comparison](https://git.uibcdf.org/MolI/topomt/issues/155)
  could supply an independent measure of pocket change. Send reusable
  requests to the owning repositories.
- PharmacophoreMT owns construction, correspondence between pharmacophoric
  features, support, matching and interpretation. Use the existing native
  generation and pose tools in case drivers first. Record inputs, methods
  and Ackredit attribution. Keep each frozen protocol, measured table,
  reproducible run and limitation linked under the [evidence workflow](validation_collection.md#source-of-truth-layout).
- After C works on two sites, review a small public workflow for repeated
  operations. Require an independent replay, ArgDigest validation, unit
  and serialization tests, and an executable example. Any viewer work
  belongs in the PharmacophoreMT panel under Add-ons. Keep screening
  defaults unchanged pending D. Track a public API or a separate complex
  analysis product in its own issue when scoped. Neither expands the
  [acceptance criteria for #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
