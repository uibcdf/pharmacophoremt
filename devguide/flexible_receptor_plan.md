# Flexible receptor pharmacophores

Working plan of 2026-12-27 for [PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
and related research. The [roadmap](roadmap.md#priorities-after-the-scientific-review--2026-12-27)
sets the project priorities. This plan orders the work within flexible
modeling. Only the evidence linked below has been measured.

## What should a user be able to do?

Given a prepared protein and a proposed site, start with one structure.
Add structures from elastic modes, molecular dynamics (MD) or experiment.
Inspect which complementary ligand features move together, which become
obstructed and which proposals depend on a particular conformation.
Reopen the actual model and source atoms behind each conclusion. A user
can stop here without supplying any ligand or running docking.

| Question | What we have | Decision still to make |
| --- | --- | --- |
| Can we repeat the same construction? | [187L](dynamics_and_msm.md#shared-187l-result--2026-12-27) has one reference, two unrelaxed elastic proposals and two later MD frames. All 20 alternative point checks passed locally. | Do the points remain clear when the rest of the protein is included? |
| Can we distinguish compatible states? | The [analytical control](receptor_ensemble_screening.md#declared-analytical-control) catches an impossible combination. The [prepared crystals](receptor_ensemble_screening.md#prepared-crystals-and-development-ligand-review--2026-12-01) have verified maps. | Can an independently chosen structural change explain a specific change in a placed pose? |
| Does flexibility improve screening? | In the [L99A comparison](receptor_ensemble_screening.md#paired-l99a-result--2026-12-01) both arms hit 4/4 binders and 14/15 assay nondetections. Both paired intervals included zero. | Can we recover more binders at the same false-positive rate and cost on unseen series? |

Start with [point clearance](#a-check-each-point-against-the-whole-protein)
and [mapped controls](#b-qualify-a-contrast-before-sampling-more-structures).
The first product is an [ensemble a user can inspect](#c-build-and-inspect-an-ensemble-of-models).
Its value for [screening](#d-decide-whether-flexibility-helps-screening)
requires a separate test. The [complex trajectory study](#parallel-study-of-observed-interactions)
can proceed independently once the necessary inputs are available.

The companion [MSM study in pharmacophore space](pharmacophore_msm_plan.md)
uses the time-ordered MD models from C. Its synthetic controls can
start alongside A. It tests a separate selection rule for screening
without changing the primary comparison in D.

## A. Check each point against the whole protein

**Next experiment.** Use the [archived 187L inputs and pinned sources](dynamics_and_msm.md#reproduction).
The question is whether the 35 local exclusions missed an obstruction
under the existing rule. Change only the set of receptor atoms examined.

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

Deliver a case driver, focused tests, the table and a [replay record](validation_collection.md)
under a new run identity. Review each changed verdict against the source
atoms. A failed replay stops interpretation. Carry confirmed obstructions
into B as regression cases. If none changes, retain 187L as a stability
control. Keep the same radius either way. These uniform spheres test
point clearance only. A whole ligand, a route to the exterior and binding
each require other evidence.

## B. Qualify a contrast before sampling more structures

- Keep the [same-structure test](../tests/test_public_receptor_generation.py).
  Include a pose whose features fit only one structure while clearance
  holds only in another. The ensemble must reject it. Include a genuine
  positive in one member and a rigid copy with the same verdict.
- For a mapped experimental pair, predeclare the structural difference,
  the independent evidence for it and a fixed placed control before
  reading PHMT scores. Require one complete match and a specific steric
  veto in the other member. Trace the veto to mapped atoms and repeat
  after a common rigid transform. Include a stable site as a control.
- Assess 4W52 and 4W59 for eligibility first. Their [different exterior link counts](receptor_ensemble_screening.md#bindingmt-accessibility-controls--2026-11-30)
  concern particular components and probes. They leave physical access
  unresolved. Without independent evidence, retain them for mapping
  and select a different pair. Keep an unknown path separate from a
  closed path and from a pose clash. Never reject a pose solely because
  exterior connectivity is unknown.

Proceed to a claim about opening only after the independent contrast
and stable controls pass. If the evidence cannot distinguish the states,
report that limitation and restrict C to descriptive geometry.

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
2. Match roles by mapped atoms and declared chemical equivalences, then
   position and direction in aligned coordinates. Freeze tolerances
   before comparing sources. Track partner changes, ambiguous assignments
   and lost atom maps. Test an alternative anchor selection. Report
   alignment-sensitive conclusions alongside internal distances.
3. Export a feature-by-structure table with present, absent and unknown
   entries, plus separate clearance outcomes. Show the present count
   over assessed members, the assessed count over requested members and
   rejection reasons. Assign absence only after successful evaluation.
   Report spatial spread and joint support on the **same assessed members**.
   Count a structure once if one of its hypotheses contains the complete
   combination. Never merge incompatible alternatives within a structure.
4. Group similar models using a declared distance, clustering rule and
   tie order. Select an actual member from each group and retain the
   membership list. Test duplicate sensitivity and replay all members
   against representatives on the same placed controls. Report every
   lost or newly accepted pose. If grouping changes a decision, retain
   the complete set for evaluation and use groups for inspection only.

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

## D. Decide whether flexibility helps screening

Use the [paired protocol](receptor_ensemble_screening.md#held-out-cohort-and-comparison-protocol--2026-11-30)
as the starting point for a **new** preregistration. The inspected L99A
series, development ligands and sites used to tune choices remain
development evidence. The following design is proposed for review.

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

**Decisions still open.** Select the independent mapped pair, the second
site, the ligand-free MD data and the assay panel. Fix the sampling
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
Keep trajectory order and block uncertainty. Solvent-mediated features
need retained waters and a dedicated protocol. Neither hydration nor
observed ligand contacts can be inferred from the projected 187L protein.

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
