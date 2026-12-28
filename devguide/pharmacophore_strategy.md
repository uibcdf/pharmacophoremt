# PharmacophoreMT scientific direction

Design review, 2026-12-27 · [PharmacophoreMT source](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/3436effc859f19837f3b8d53614911e430b987c0)
· [BindingMT scope](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/devguide/SCIENTIFIC_SCOPE.md)
· [Capability inventory](capability_inventory.md#capability-review--2026-12-27)

**The scientific product is a testable pharmacophore hypothesis.** A user
should be able to explain which features support it, which molecules or
supplied poses satisfy it, which observations would disfavor it and how
sensitive those conclusions are to the model. Construction, editing, search,
screening and validation all serve that question. A ligand-only project
should be useful without a receptor or a docking installation.

The first [fixed-pose experiment](../docs/content/validation/cdk2_fixed_sites.md)
following this review found that the directed donor rule lost six files
on balance. The [edited caffeine example](../docs/content/cookbook/edited_caffeine_query.md)
shows why an unchanged score can hide a different assignment. The
[BindingMT annotation](../docs/content/validation/181l_pose_annotations.md)
exercises the same separation of coverage and decision on fixed poses.
First-time observation and broader pose coverage remain independent
steps in the [mature 0.x plan](roadmap.md#accepted-destination-a-mature-pre-10-0x).

## Where a new operation belongs

Decide by the scientific question and the output the caller needs. A rigid
rotation occurs in both alignment and docking. Its presence, the use of a
receptor or the choice of backend cannot determine ownership on its own.

| Question | Owner and result |
| --- | --- |
| Which atoms, chemical states, features and coordinates are present? | MolSysMT owns the molecular system, preparation, recognition, atom maps, geometry, fits and transformations. Record the provider of any supplied conformers. |
| Where are cavities and what is their geometry? | TopoMT owns pocket detection and topography. BindingMT can use a region to define a binding problem. |
| Which observed or complementary features form a hypothesis? | PharmacophoreMT owns sites, alternatives, exclusions, provenance, curation and comparisons between hypotheses. |
| Which assignments or alignments satisfy the hypothesis? | PharmacophoreMT owns correspondence, bounded feature placement, geometric evaluation, screening and the explanation of each result. |
| Which partner configurations should be sampled in a binding site, refined or ranked for binding? | BindingMT owns the binding problem, site and interface, docking protocols, pose identity, flexibility, physical refinement and composition of binding scores. This includes receptor-relative search guided only by geometry. |
| How can a user inspect or change a model? | PharmacophoreMT owns scientific actions in Python and the PharmacophoreMT panel under Add-ons. MolSysViewer owns the scene, Studio and shared controls. |

Keep [`RigidPoseSearch`, `get_rigid_feature_placements` and
`refine_rigid_feature_correspondences`](../pharmacophoremt/screening/__init__.py)
in PharmacophoreMT. Their targets are feature assignments and geometric
agreement. The [refinement](rigid_refinement_workflow.md) revises an assignment
and its fit. It has no energy objective. A single disk can be evaluated on a
placed ligand, while the triplet search needs three non-collinear essential
centers. A search for bound configurations in the remaining degrees of freedom
belongs in BindingMT.

Keep the [CDK2 placements](../devtools/run_cdk2_pose_inspection.py) and
[crystal-guided fits](../devtools/compare_cdk2_combined.py) as reproducible
development controls. These calculations run without Vina. If a study needs
a reusable site sampler, develop it in BindingMT. Its [rigid trials](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/bindingmt/rigid_trials.py)
cover a pair of protein chains. A small-molecule caller needs its own supported
contract. This follows the [suite map](../MOLSYSSUITE_GUIDE.md#component-responsibility-map)
and [BindingMT vision](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/devguide/VISION.md).
Earlier references to [DockingMT](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/devguide/archive/rename_bindingmt.md)
predate the rename to BindingMT.

## What limits the current answers

* **Specificity.** In the [L99A comparison](receptor_ensemble_screening.md#paired-l99a-result--2026-12-01)
  the aromatic hypothesis accepted all four binders and 14 of 15 assay
  nondetections with either receptor strategy. The paired intervals for
  differences in ranking included zero. Test what each feature contributes
  before giving the query more receptor alternatives.
* **Selection.** Every one of the 4,608 [CDK2 transfer poses](receptor_ensemble_screening.md#second-cdk2-panel-results-and-replay--2026-12-26)
  matched the ATP disk. Of 48 files, 20 contained a close pose, 17 retained
  one after the primary clearance test and ten had one in the first five.
  Seven files leave room to improve selection. Four of those belong to
  [N5B](../docs/content/validation/cdk2_inspection_transfer.md#where-did-the-other-38-files-lose-coverage).
  Changing the candidate set would obscure the contribution of the query.
* **Interpretation.** The [ERα activity pilot](../docs/content/validation/esr1_activity_pilot.md)
  measured a cellular endpoint with an evaluated-subset ROC AUC of 0.5614.
  Pose recovery, matching an observed interaction, enrichment for an assay
  and prediction of binding each require their own reference and denominator.
  The [two receptor studies](pending_proposals/qualify_receptor_screening_studies.md)
  still need admissible data and independent comparisons.

## Scientific questions to investigate

### 1. What does a site assert?

Preserve the [native semantics](native_constraint_semantics.md). A Point or
Sphere can accept alternative kinds. One typed feature record fills at most
one site. Two records can share atoms. A donor–H vector has a direction and
an aromatic plane admits either sign of the normal. An essential site of
weight zero still matters. A heavy atom inside an exclusion sphere vetoes
the pose independently of positive coverage.

Use separate hypotheses for mutually exclusive arrangements. Before adding
a joint rule such as “two of these three sites”, exhibit a case where the
existing alternatives lose meaning. Specify its truth table, assignment
capacity, score denominator and persistence. Require the same decisions and
source references after a native round trip. Test shared atoms, reversed
vectors, plane inversion and points exactly on each boundary.

### 2. Which hypotheses should a modeler keep?

Compare a single ligand, [aligned consensus](aligned_consensus_workflow.md),
[clique alternatives](aligned_clique_consensus_workflow.md) and
[rigid consensus](rigid_consensus_workflow.md) on matched prepared inputs.
Track distinct supporting compounds alongside the actual structures and
correspondences. Count repeated conformers of one molecule together when
estimating support across compounds. Preserve alternative arrangements when
an average would place a site where no member supplied a feature.

For a complex, distinguish a feature observed on a selected participant from
a [complementary projection](structure_based_workflow.md) inferred from a
receptor. Record which projection choices, recognition contexts and exclusions
produced each model. Compare supplied and [generated directions](public_cached_aromatic_n_generation.md)
only for supported chemistry. Report omitted or undefined directions. Reject
a consensus that requires combining incompatible receptor occurrences for a
single match.

### 3. Did the matching algorithm answer the question?

Keep [placed evaluation](placed_pose_workflow.md) independent of alignment.
In the [warped square control](rigid_strategy_comparison.md#objective-counterexample),
the lowest RMSD fit to four pairs satisfied zero sites. Fitting three anchors
satisfied three sites despite a higher RMSD over the same four pairs. This
matters when choosing an objective for refinement.

Compare pair-distance pruning, triplet seeds and greedy refinement against
exhaustive enumeration within each declared finite family. Reuse the
[six-family retrieval controls](../docs/content/validation/typed_retrieval.md)
for candidate recall before final evaluation. Include symmetry, repeated
kinds, collinear centers and equivalent input rotations. Count lost legal
assignments, duplicate solutions, fitted seeds, budget stops and elapsed
work separately. A completed discrete search only resolves its declared family.

For underdetermined queries, first expose which positional or angular
freedoms remain. A future feature alignment method needs explicit anchors,
a finite proposal rule and tests against known solutions. Preserve a usable
placed-pose path when a search method cannot run.

### 4. What does a score explain?

For each pose report the decision, its assignments and vetoes, then
`fit_value` (weighted coverage). Full coverage can coexist with rejection.
[`checked_pose_coverage`](../pharmacophoremt/screening/scoring.py) describes a
pose. A search that includes the supplied placement can depend on that
initial placement. [`seeded_hit`](seeded_ranking_workflow.md) tests only fitted
seeds. Its binary value cannot order two successful poses. A failure or
unresolved negative remains unscored. Preserve the criterion when grouping
structures into molecules and show the numbers tested, missing and tied.

First compare discrete coverage with continuous distance and angle residuals
on **the same eligible poses**. Keep each residual interpretable in its own
units and expose the assigned features. Normalize by declared tolerances only
under a specified comparison rule. Compare against simple orders and report
which cases change. Require an independent replication before proposing a new
public ranking method. Keep energy and affinity outside these quantities.

### 5. How important and how uncertain is a feature?

The [receptor contribution controls](../docs/content/validation/receptor_contribution.md#measured-outcomes)
already isolate donor and ring requirements in three regions. A 0.20 nm
exclusion vetoed one of the three intact controls despite full coverage.

Extend that analysis to screening. Remove one site at a time on fixed inputs.
Recompute assignments and report eligibility changes, rank gains and losses.
Removing an essential site relaxes a requirement. Changing a weight can alter
the assignment and the denominator. Report those effects separately. Include
a matched perturbation of the site position to check for incidental geometry.

Vary conformer coverage, receptor occurrence and tolerances one at a time.
Report how often support, assignments and decisions change. Compare within
compound and resample by compound or chemical series where justified. These
measure sensitivity to stated choices. A tolerance acquires a probabilistic
meaning only with a calibrated error model.

### How to judge a comparison

Use the [workflow survey](pharmacophore_library_workflow_survey.md) and
[tool registry](pharmacophore_tools_registry.md) to choose a shared subproblem.
[RDKit Pharm3D](../docs/content/validation/rdkit_bounds_comparison.md) tests
distance filtering against actual placement. [pmapper](../docs/content/validation/pmapper_controls.md)
exposes differences between bins and positional tolerance. The
[Pharmer case](../docs/content/validation/pharmer_p1.md) has native controls
only. Match feature definitions, units, input structures, symmetry, budgets
and success criteria before attributing a difference to an algorithm. Account
separately for preparation and search when comparing full workflows.

For activity studies declare label eligibility, leakage controls, series
splits, baselines and tie handling before model selection. Report all supplied
and evaluated counts, including unscored records. Select an endpoint such as
early enrichment, ROC AUC or BEDROC for the scientific question. Keep
[leave-one-out recall](testing_and_validation.md#current-scientific-evaluation-apis)
as a consistency check. A negative result can settle a comparison.

## Order of work and acceptance

The first two stages are the ownership review and scientific audit above.
Keep the existing [delivery criteria](roadmap.md#accepted-destination-a-mature-pre-10-0x)
and evaluate each stage on its own evidence.

**3. Measure the added information in a pharmacophore.** The
[fixed CDK2 comparison](pose_inspection_plan.md#decision-on-the-added-site--2026-12-27)
found two gains on one compound and eight losses against contacts first.
The [independent check](receptor_ensemble_screening.md#independent-reconstruction-and-exact-rank-failure)
reproduced all sets of five despite numerical changes in rank. Keep
the native score. The rule falls short of the requirement for a new panel.

**4. Make one complete task usable.** Start with a prepared ligand and a
small labelled collection. Build, edit and save a query, review constraints
and the search budget, screen, interrupt, resume, explain one match and one
rejection, account for failures, validate and export. Repeat from public
expert operations using the same effective plan. Verify identical scientific
records, tie handling and denominators on reopening. Distinguish a global
result list from a per-compound selection. Show which changes require a new
run. Inspect the same evidence in the PharmacophoreMT panel under Add-ons.

The [technical rehearsal](guided_expert_journey_receiving.md#edited-caffeine-results--2026-12-27)
passed for three prepared structures. Tightening the first site changed
aspirin's assigned atoms while preserving its hit. Saved inspection now
distinguishes an exhaustive zero without a fit, a fitted rejection and a
match. Preserve the query history and use the full report to explain a
change. Reference identity tested the counts only.

The [first-time participant task](pending_proposals/qualify_public_library_workflow.md)
covers the prepared-library portion. Record assistance, mistakes, recovery
and whether a newcomer can explain the outcome. Keep a repeated technical
run and that observation separate. Extend to observed complexes and receptor
hypotheses once the shared actions are understandable.

**5. Evaluate supplied BindingMT poses.** Three connections already have
bounded evidence.

* [`BindingSite.with_pharmacophore` and `load_pharmacophore`](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/bindingmt/core/site.py)
  support a saved association. The [regional case](archive/binding_site_regional_case.md)
  distinguishes site membership from the atoms required for recognition.
* [`build_interface_pharmacophore`](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/bindingmt/chemical_interfaces.py)
  uses `from_interaction_collection` for a selected participant in the
  [ionic control](binding_interface_native_handoff.md).
* [`read_site_ensemble`](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/bindingmt/site_ensemble.py)
  enabled the experimental [181L replay](receptor_ensemble_screening.md#bindingmt-01-consumer-receiving--2026-11-30).
  Joining by occurrence ID reproduced 192 outcomes. The reference was second
  in the manifest and each file used local structure index zero.

Start with annotation. The separate [181L docking archive](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md)
contains 70 poses from 28 calls and nine verified geometry bindings.
[Independent replay](receptor_ensemble_screening.md#fixed-181l-pose-results--2026-12-27)
confirmed eight matches and a missing essential site for the third
para-xylene pose in `p-xylene-r0-s197`. Only benzene has the registered
recovery endpoint. Its two evaluated poses already rank first. A
ranking comparison needs more than these selected records.

The [first-match comparison](receptor_ensemble_screening.md#benzene-filter-results--2026-12-27)
reconstructed all 29 benzene bindings through BindingMT. It preserved
the 13 first-pose recoveries and abstained in the remaining job.
Center distance alone explains the observed separation. Keep the
existing score and treat this as a check on receiving fixed poses.

The [1HSG and 1STP review](https://git.uibcdf.org/MolI/bindingmt/src/commit/41857c75ada5a2b4ad937f3b8d780cc0fd2c062d/devguide/validation/data/panel_diagnostics_2026-12-26/README.md)
found zero later-only recoveries in 24 trials under its own criterion.
The [5X72 challenge](../docs/content/validation/5x72_first_match.md)
found seven. All three rules selected them. Orientation reduced erroneous
choices on P69. The added exclusions left the first choices unchanged.
The panel had no successful first pose to lose.
Use trials with first, later-only and absent recovery to test the
three decisions separately. Keep all jobs in the source population
visible. A deliberately selected challenge can expose a failure but
cannot estimate a benefit in a new population. Freeze the hypothesis
independently of the reference pose, include a simple distance-only
control and retain the original endpoint for each study.

* Preserve the job, pose and receptor occurrence IDs, original rank and
  scores, partner state, atom map, units and aligned coordinates. Verify the
  geometry and chemistry required by the query before evaluating in place.
  [Pose conversion](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/bindingmt/core/results.py) leaves omitted
  hydrogens absent. Missing chemistry or an unverified map needs an explicit
  reason. Never realign a pose to improve its annotation.
* Require independent replay of the same assignments, decisions, vetoes and
  missing records. Then evaluate a filter with an explicit policy for missing
  evidence. A later ranking study needs comparable score definitions and an
  independent endpoint. Preserve the original order. BindingMT's `with_scores`
  takes new names and `rank_by` requires `ascending=False` for higher-is-better
  coverage. Keep geometric values and docking energies separate.
* [Constraints, guidance and guided sampling](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/devguide/MOLSYSSUITE_INTEGRATION.md#pharmacophoremt)
  are separate future BindingMT capabilities. Its [Vina protocol](https://git.uibcdf.org/MolI/bindingmt/src/commit/e4bba9a4a71d88288713f996245407b21928667d/bindingmt/core/protocol.py)
  rejects nonempty `constraints` or `search_guidance`. Each proposed use needs
  an explicit consumer and a backend that enforces the declared contract.

**6. Build receptor models for flexibility.** Start from a site and one
prepared receptor. Repeat the same construction over elastic samples
or molecular dynamics. Keep feature and steric decisions together per
structure and compare gains, losses and abstentions against the reference.
The [common 187L comparison](../docs/content/validation/flexible_receptors.md)
aligned five models from the same mapped protein. All five reference
points remained compatible. Larger motions and ligand access remain
open. The [literature review](dynamics_and_msm.md#literature-and-implementation-choices--2026-12-27)
separates potential receptor features from ligand observations.
The [flexible receptor plan](flexible_receptor_plan.md) defines a
descriptive workflow and the independent comparison needed to
recommend a change in screening. The companion [pharmacophore MSM study](pharmacophore_msm_plan.md)
asks whether transitions between pharmacophores reveal metastable
groups and whether their representatives improve on selection by
geometry or frequency alone. Use the [same geometric definitions](pharmacophore_space.md)
to ask which MD basin cores [elastic proposals reach](flexible_receptor_plan.md#can-elastic-modes-cover-the-md-basins).
Keep coverage, kinetics and screening utility as separate outcomes.

**Independent work.** Continue assay admission and the [public API audit](pending_proposals/review_python_ecosystem_policy_adoption.md)
on their own evidence. For scale, [feature reuse](feature_reuse_measurement.md#full-campaign-result--2026-12-02)
preserved results in 48 paired tests. It saved work time in 12 of 12
eight-query pairs and 8 of 24 single-query pairs. Measure build, storage,
read, invalidation, memory and query costs on a representative collection
before choosing an index. Molecular collection handling stays with MolSysMT.
The [longer-term directions](vision_and_scope.md#longer-term-directions)
retain their own prerequisites.
