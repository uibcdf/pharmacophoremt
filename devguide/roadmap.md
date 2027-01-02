# Strategic roadmap

Development is paused as of 2027-01-02. Use the
[current checkpoint](checkpoint.md) and [pause handoff](pause_and_restart_20270102.md)
for resumption order, branch identity and retained data. The earlier
workspace transition is in the [November 20 handoff](pause_and_restart_20261120.md).
GitHub access remains prohibited.

The [ten decisions](ensemble_validation_sequence.md#measured-decisions)
separate the first molecular measurements from independent validation.

The [transfer sequence](fkbp_transfer_sequence.md#decisions) and
[core experiment](fkbp_core_sequence.md#decisions) separate short
returns from continuous visits. The [prediction comparison](fkbp_prediction_sequence.md#decisions)
finds no reproducible advantage large enough to replace the class
rate. Keep the empirical network. The [first guided motion](fkbp_elastic_sequence.md#decisions)
advances toward the Tyr82 opening while keeping the starting
pharmacophore class. The [matched side-chain comparison](fkbp_rotamer_sequence.md#decisions)
finds clear alternatives at different positions. The [coupled study](fkbp_coupled_sequence.md#decisions)
reproduces one open geometry after placing Tyr and Asp.
[Protected local relaxation](fkbp_local_minimization_sequence.md#decisions)
repairs the structure while retaining the matched point.
[Reserved replica controls](fkbp_protection_sequence.md#decisions)
support the full protection reference over the smaller R1 choice.
The [matched proposal comparison](fkbp_target_guidance_sequence.md#decisions)
recovers four of eight disclosed destinations with guided torsions.
The [receptor-only nomination](fkbp_receptor_nomination_sequence.md#decisions)
tests that freeze and misses all eight future openings at 0.05 nm.
The [matched Cα elastic comparison](fkbp_elastic_nomination_results.md)
finds no direct opening among 24 parents. Both four-angle
alternatives in the [covalent torsional comparison](archive/fkbp_torsional_study.md)
recover two openings at 0.05 nm and alert in every window.
Qualify [new trajectories](pending_proposals/fkbp_elastic_nomination_replication.md)
before testing them as prospective choices.
Use separate trajectories to replicate any claim
about kinetic behavior.

The [frozen choices](pending_proposals/fixed_pose_panel.md#committed-decisions--2026-12-31)
cover the real BindingMT handoff. Both filters abstain on the same
three searches and otherwise return rank one. After the separate
[reference delivery](pending_proposals/fixed_pose_panel.md#paired-result-after-disclosure--2026-12-31),
all methods recover 5/9. There are no later-only hits.

## Priorities after the scientific review — 2026-12-27

The [review](pharmacophore_strategy.md) and [capability map](capability_inventory.md#capability-review--2026-12-27)
apply the [accepted 0.x milestones](#accepted-destination-a-mature-pre-10-0x)
to the current source. PharmacophoreMT develops testable hypotheses,
feature alignment and interpretable screening. BindingMT owns docking.

| Priority | Next decision | Evidence needed |
| --- | --- | --- |
| 1. Classical modeling and validation | Keep the current score after the [fixed CDK2 comparison](../docs/content/validation/cdk2_fixed_sites.md). | The directed rule recovered four files against ten for contacts. Independent geometry preserved all five choices per list. [Exact ranks remain unresolved](receptor_ensemble_screening.md#independent-reconstruction-and-exact-rank-failure). |
| 2. Guided and expert workflows | Can a newcomer resume and explain the results without help? | The [edited query](guided_expert_journey_receiving.md#edited-caffeine-results--2026-12-27) gave matching native exports with different assignments from the original. Observe the [first-time task](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session) separately. |
| **3. BindingMT interoperability** | Can a fixed hypothesis recover a later pose without losing first-pose recoveries? | [181L](../docs/content/validation/181l_pose_annotations.md) retained 13 recoveries. [5X72](../docs/content/validation/5x72_first_match.md) gained seven using center distance alone. [Both new filters](../docs/content/validation/panel_choices.md) select no later rank. Zero losses on the nine returns. Seek a distinct panel with both opportunities. |
| **4. [Flexible receptor models](flexible_receptor_plan.md)** | Which features coexist, and does receptor flexibility improve screening? | The [187L exercise](../docs/content/cookbook/lysozyme_elastic_probes.ipynb) shows missing local exclusions. The [crystal test](dynamics_and_msm.md#crystal-contrast-result--2026-12-28) maps a change to Val111. The [zinc control and FKBP12 study](../docs/content/validation/fkbp12_ensemble.md) test stability and expose limited elastic coverage. Test screening at matched cost and false-positive rate. |

The two studies share a [definition of pharmacophore space](pharmacophore_space.md)
and [reference systems](flexible_receptor_plan.md#reference-systems-and-their-roles).
The [segmented replay](archive/pharmacophore_state_trajectory.md#measured-comparison)
and [balanced-pair experiment](archive/pharmacophore_basins.md#measured-comparison)
show what the three fine joint partitions retain. They give the same
result on clean data. [Perturbed models and selective gaps](archive/fkbp12_ensemble.md)
show grid sensitivity and missing exchanges. The first three FKBP12
replicas yield a reproducible empirical network. Freeze new tests
on fresh replicas before attempting a kinetic claim or measuring
[elastic coverage of supported basins](flexible_receptor_plan.md#can-elastic-modes-cover-the-md-basins).
Evaluate [compression and screening selection](flexible_receptor_plan.md#compression-and-selection)
under their own criteria.

For a bound ligand, the [hydration study](hydration_design_plan.md)
asks which contacts an extension would have to reproduce. The
[exchange control](../docs/content/validation/water_bridge_exchange.md)
separates occupancy, direct ligand contacts and complete paths. The
[galectin-3 exercise](../docs/content/cookbook/galectin_water_paths.ipynb)
identifies a simultaneous donor and acceptor requirement at one water.
The [structural comparison](../docs/content/validation/galectin_water_paths.md)
shows why the identity of a carboxylate oxygen matters. The
[continuous control](../docs/content/validation/galectin_contact_series.md)
under [#203](https://git.uibcdf.org/MolI/pharmacophoremt/issues/203)
recovered an interrupted Arg144 bridge despite unchanged ligand
roles and source indices. In the [map comparison](../docs/content/validation/galectin_hydration_sites.md)
the mediator stayed nearby at both negative samples but had no
assigned site. The [fixed-core exercise](../docs/content/validation/galectin_ligand_extension.md)
under [#206](https://git.uibcdf.org/MolI/pharmacophoremt/issues/206) found room for a methyl ether retaining the
water. An amide that matches the positional feature fails the
combined direction and overlap test. In [Hsp90α crystals](../docs/content/validation/hsp90_water_replacement.md),
two nitrile analogues occupy the original water site, yet fail
the proposed direction cutoff. A second water keeps its partners.
In [concanavalin A](../docs/content/validation/cona_water_retention.md)
the bridge survives a sugar extension in all four pockets.
The alignment changes how often the water falls inside the
original sphere. In [FKBP51](../docs/content/validation/fkbp51_methyl_water.md)
a methyl approaches the original oxygen from outside the
feature sphere. The closest water loses the path to Gln85 in
7APW. The [comparison](archive/hydration_comparison.md#measured-comparison)
with the timed galectin interval keeps position, contacts,
chemical roles and ambiguity separate. The [24 local coordinate sets](pending_proposals/fkbp51_starting_waters.md#local-coordinates--2026-12-31)
need chemistry and solvent qualification. Keep the
[structural controls](hydration_design_plan.md#delivery-sequence)
separate from design and energetic attribution. Pose generation belongs to
[BindingMT #129](https://git.uibcdf.org/MolI/bindingmt/issues/129). Affinity and kinetics need
independent evidence.

Continue assay qualification, provider-owned collections, measured reuse and
installed delivery under their existing criteria. These priorities reserve
no version or release date.

## Applied pilot after the pause — 2026-12-26

The [first applied notebook](../docs/content/cookbook/lysozyme_pose_selection.ipynb)
asks which five placed ligand structures to inspect in T4 lysozyme
L99A/M102Q. File order, ring centering and
[spatial diversity](../docs/content/cookbook/lysozyme_pose_diversity.ipynb)
all missed the seven close 3HUA placements. In the
[Gln102 experiment](../docs/content/cookbook/lysozyme_gln102.ipynb),
the distance preference recovers the closest placement. Requiring
the angle removes it. Substituting the [aligned 1LI2 oxygen](../docs/content/cookbook/lysozyme_oe1_position.ipynb)
brings two other close poses into the directional list.
[Rebuilding H11](../docs/content/cookbook/lysozyme_h11.ipynb) has no
effect on that selection. The [paired protein screen](../docs/content/cookbook/lysozyme_paired_receptors.ipynb)
retains both placements. The [short-contact comparison](../docs/content/cookbook/lysozyme_short_contacts.ipynb)
traces the 1.915 Å separation at index 26 to a carbon pair 3.542 Å
apart in the deposited 3HUA complex. The [full comparison](../docs/content/cookbook/lysozyme_carbon_distribution.ipynb)
finds a shorter carbon minimum than transferred JZ9 in all 96 original
placements in each receptor. The [geometry exchange](../docs/content/cookbook/lysozyme_shape_and_placement.ipynb)
preserves that gap even when the crystal ligand takes the generated
positions. The [center comparison](../docs/content/cookbook/lysozyme_ring_centers.ipynb)
separates the reference center from the original per-pose offsets.
Centering on JZ9 lengthens the minimum for all seven low-RMSD
placements while increasing the number of short contacts across
the full set. The [ring rotation scan](../docs/content/cookbook/lysozyme_ring_rotation.ipynb)
finds 110 of 360 angles at the JZ9 center and none at the phenol
center meeting both distance conditions in both proteins. At JZ9,
the 2 Å carbon comparison removes no angles in the shared window.

The [paired donor comparison](../docs/content/cookbook/lysozyme_paired_donors.ipynb)
recovers three close 3HUA placements in five choices. The 1LGU
preference recovers one. Both start with the closest pose. The two
extra recoveries enter through 1LI2 alone. In the
[priority control](../docs/content/cookbook/lysozyme_donor_priority.ipynb)
giving all qualifying contacts equal priority recovers four close
3HUA placements in five choices. Shared priority gives a lower first
RMSD in the original order. Only 3HUA has both a donor contact and
a crystal endpoint in that panel.

The [CDK2 transfer study](receptor_ensemble_screening.md#cdk2-results-and-replay--2026-12-26)
uses four further compounds and separate crystal structures. At one
and five choices the two orders recover the same compounds. Shared
priority moves the first NW1 recovery up one place and adds a pose
at 1.9993 Å. The [secondary acceptance control](receptor_ensemble_screening.md#secondary-acceptance-results-and-replay--2026-12-26)
reproduces the NW1 change with the clash tests alone. In 3HUA only
donor priority changes the choices. The [rotation scan](receptor_ensemble_screening.md#donor-identity-results-and-replay--2026-12-26)
finds 95 cases with different donors in the two proteins. Preferring
a shared atom leaves recovery unchanged in all four CDK2 compounds.
The larger search recovers OLO. At [96 placements per compound](receptor_ensemble_screening.md#fixed-budget-results-and-replay--2026-12-26),
turning the ligands at fixed ring centers recovers OLO twice, outside
the five choices. Combining both motions improves coverage before
inspection but recovers only CMG within five. [Breaking ties by distance](receptor_ensemble_screening.md#contact-tie-results-and-replay--2026-12-26)
increases the number of close poses inspected. Coverage stays at
nine of 16 files. [Removing contact priority](receptor_ensemble_screening.md#contact-priority-results-and-replay--2026-12-26)
reduces coverage to six files in file order and eight by separation.
Separation alone reaches turned OLO and NW1 with both motions while
missing CMG in every search. In the [six allocations](receptor_ensemble_screening.md#contact-split-results-and-replay--2026-12-26),
reserving one place for a pose without a contact under shared
priority and separation adds NW1 with both motions while retaining
all four CMG files. Coverage rises to ten files and close poses
fall from 18 to 16. On [twelve additional compounds](../docs/content/validation/cdk2_inspection_transfer.md)
both rules recover the same 11 poses in ten of 48 files. Generation
misses the 2 Å cutoff in 28 files. The [free fits](receptor_ensemble_screening.md#cdk2-conformer-results-and-replay--2026-12-26)
find at least two compatible conformers per compound. The [disk
and protein checks](receptor_ensemble_screening.md#cdk2-disk-and-protein-at-the-free-fits--2026-12-26)
leave a close fit for ten compounds, including all four missed
in every search. With [parallel rings](receptor_ensemble_screening.md#cdk2-parallel-ring-limits--2026-12-26),
increasing the center limit from 1.5 to 4 Å leaves the same
33 compatible conformers. 2A6 and N20 require a change in
orientation with these starting conformers.
At [96 placements](receptor_ensemble_screening.md#cdk2-tilt-at-96-placements--2026-12-26),
the sampled tilts lose three compounds in five choices at 1.5 Å
and change none at 4 Å. Moving only the center cannot reach 2 Å
for 2A6, N20 or 292 with these orientations. The [turn diagnostic](pose_inspection_plan.md#turn-comparison-protocol--2026-12-27)
finds 273 close minima. A [common angle for both proteins](receptor_ensemble_screening.md#cdk2-turns-at-frozen-centers--2026-12-27)
exists for 244 of these positions, including 292 at index 86
with either orientation at 1.5 Å. [Allowing both motions](receptor_ensemble_screening.md#cdk2-combined-motions--2026-12-27)
reaches 2 Å at 1,297 indices, including 869 beyond either
motion alone. With the current tilts, all twelve
compounds can clear both proteins within 2 Å at a 1.5 Å center
limit. This required crystal information. The [proposed center
and turn comparison](pose_inspection_plan.md#next-test-at-96-placements)
remains deferred. The [fixed-site study](receptor_ensemble_screening.md#fixed-cdk2-sites--2026-12-27)
keeps the native score unchanged.

[Measured comparison](receptor_ensemble_screening.md#five-pose-results-and-replay--2026-12-11) ·
[Diversity results](receptor_ensemble_screening.md#diversity-results-and-replay--2026-12-11) ·
[Contact geometry](receptor_ensemble_screening.md#gln102-results-and-replay--2026-12-11) ·
[OE1 position](receptor_ensemble_screening.md#oe1-position-results-and-replay--2026-12-11) ·
[Ligand hydrogen](receptor_ensemble_screening.md#h11-results-and-replay--2026-12-11) ·
[Paired exclusions](receptor_ensemble_screening.md#paired-exclusion-results-and-replay--2026-12-11) ·
[Short contacts](receptor_ensemble_screening.md#short-contact-results-and-replay--2026-12-12) ·
[Carbon distributions](receptor_ensemble_screening.md#carbon-distribution-results-and-replay--2026-12-12) ·
[Shape and placement](receptor_ensemble_screening.md#shape-and-placement-results-and-replay--2026-12-14) ·
[Ring centers](receptor_ensemble_screening.md#ring-center-results-and-replay--2026-12-14) ·
[Ring rotation](receptor_ensemble_screening.md#ring-rotation-results-and-replay--2026-12-26) ·
[Paired donor results](receptor_ensemble_screening.md#paired-donor-results-and-replay--2026-12-26) ·
[Donor priority](receptor_ensemble_screening.md#shared-donor-priority-results-and-replay--2026-12-26) ·
[Worked cases](../docs/content/showcase/index.md) ·
[Pause checkpoint](checkpoint.md#pause-and-applied-pilot--2026-12-05)

The [final legacy retirement](legacy_retirement_20261120.md) removes the old clone
and reconstructible temporary source dependencies under explicit authorization.
The active workspace is `MolI_dev@3.14`.

The internal 0.9.0 tag at `74d564f` delivers five fixes for pose decisions,
retrospective query identity and export fidelity. Full Linux/Python 3.14 source
and isolated wheel validation passed. Development now has a bundled native
query example and an explicit ZINC acquisition diagnostic. Both entry
points passed their checks from the isolated development wheel at `ed27a77`.
[0.9.0 plan and delivery](plan_0_9_0.md) ·
[Bundled query exercise](../docs/content/user/index.md#try-the-bundled-query) ·
[Installed-wheel receipt](evidence/first_use_installed_20261203.json)

## Addon acceptance after 0.7.0

The [View migration](viewer_addon_workflow.md#receiving-the-view-class--2026-12-25)
passed focused source checks with MolSysViewer `f91a6164` and MolSysMT
`4c120436`. Verify placement during a live tab switch and qualify the
installed pair before updating public compatibility claims.

PharmacophoreMT has registered Models, Build, Evaluate, Screening and Results
under the native Add-ons header. The shared panel styling follows Studio's
compact controls and row-level inspection. [Presentation redesign](viewer_addon_redesign_plan.md#studio-presentation-redesign--2026-11-30)

Attached and recipe-reopened rankings, leave-one-out fits and retrospective
scores at a chosen threshold use the floating card for independent results
from MolSysViewer `cdc5ee55`. MolSysViewer `65233aa3` supplies the experimental
contracts for logical identity across Undo and Redo and individual glyph
picks. The addon resolves the restored handles for registered overlays
and inspects the exact site selected in a batched center-marker display.
The addon uses the work-plane gesture from MolSysViewer `8fbb17e` to send
the confirmed position to native authoring. The internal `0.8.0` tag fixes
this source snapshot at `60d1e01`. Full source and local-wheel receiving
passed in the manual Linux/Python 3.14 turn. Product work continues with
prepared libraries. The analytical journey passed in Jupyter and Chrome,
from launch refusal through recovery, saved ranking, exact pose inspection
and native JSONL parity. Export receipts carry Python's canonical configuration
encoding through the download. The facilitator's checks for the original file
identities and the two independent run receipts passed an analytical rehearsal.
The December acquisition recovered the exact original PubChem3D SDFs and the
current provider prepared a separate capsule. Jupyter and Python independently
resumed the three-conformer run and produced identical JSONL. A fresh Jupyter
view also recovered the pending work and opened the exact saved aspirin fit.
The facilitator command now prepares the session and verifies both routes
against the selected capsule identities. It passed on the December reproduction.
The participant recipe begins with a prepared folder in an empty view.
The facilitator uses the same runtime as the notebook and records the
partial run, recovery, fitted pose and export on the session sheet.
The shared original capsule passed all five identity checks, and the
technical panel and Python runs produced identical exports. A separate
prepared run is ready for the first-time participant.
[Resume here](checkpoint.md#resume-here--2026-11-28) ·
[Manual qualification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#manual-source-and-wheel-receiving-for-080--2026-11-28) ·
[Candidate handoff](viewer_addon_redesign_plan.md#candidate-qualification-handoff) ·
[Live screening evidence](pending_proposals/qualify_public_library_workflow.md#live-recoverable-screening--2026-11-28) ·
[Receipt evidence](pending_proposals/qualify_public_library_workflow.md#prepared-export-receipt-identity--2026-11-29) ·
[PubChem3D source recovery](pending_proposals/qualify_public_library_workflow.md#recovering-the-original-pubchem3d-sources--2026-12-01) ·
[Fresh-view PubChem3D rehearsal](pending_proposals/qualify_public_library_workflow.md#fresh-view-pubchem3d-rehearsal--2026-12-01) ·
[Facilitator command rehearsal](pending_proposals/qualify_public_library_workflow.md#facilitator-command-rehearsal--2026-12-01) ·
[Session setup rehearsal](pending_proposals/qualify_public_library_workflow.md#participant-session-setup-rehearsal--2026-12-01) ·
[Original capsule receiving](pending_proposals/qualify_public_library_workflow.md#original-attempt3-receiving--2026-12-01) ·
[Library exercise](pending_proposals/qualify_public_library_workflow.md#first-time-user-exercise-preparation--2026-11-28)

The internal Linux/Python 3.14 checkpoint for `4154352` passed the source
suite, the focused L99A tests and seven controls on the exact owned wheel.
The tested wheel and December PubChem3D rehearsal evidence are available
to the maintainers in the shared data root.
[Candidate qualification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#manual-source-and-wheel-validation-for-4154352--2026-12-01) ·
[Shared receiving](checkpoint.md#shared-development-data--2026-12-01)

The native prepared-run API now exposes explicit argument controls for
planning, recovery and result inspection. Binding checks and independent
evaluator admission apply in both modes. The local worker validates its
boolean control while retaining its bounded execution and recovery contract.
The prepared-input iterator now exposes the control while preserving lazy
source access and independent evaluator admission. The independent reader
admits it while verifying stored evidence and preserving export semantics.
The independent writer preserves exact bindings and attempt transactions in
both modes. The canonical JSON codec admits the control with the same output
bytes and validation. The complete Linux/Python 3.14.10 suite on
`c9c282b` and the installed checks on its local development wheel passed
with fixed provider snapshots under Forgejo #41.
[Native contract and evidence](public_prepared_runs.md#native-prepared-run-argument-controls--2026-11-28) ·
[Local worker evidence](public_prepared_runs.md#local-prepared-worker-boolean-admission--2026-11-28) ·
[Iterator evidence](public_prepared_screening.md#explicit-argument-control--2026-11-28) ·
[Reader evidence](public_prepared_runs.md#independent-reader-argument-control--2026-11-28) ·
[Writer evidence](public_prepared_runs.md#independent-writer-argument-control--2026-11-28) ·
[Codec evidence](public_prepared_runs.md#canonical-json-argument-control--2026-11-28) ·
[Post-tag validation](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#manual-source-and-wheel-validation-for-c9c282b--2026-11-29)

The I/O dispatcher now exposes an explicit control at its own boundary.
The reader and MolSysMT paths preserve format options and diagnostics in
both modes. [Dispatcher evidence](native_io_argdigest_receiving.md#dispatcher-argument-control--2026-11-29)

Placed-pose evaluation uses an explicit angular conversion under application
unit policies. The retained H0/H1 case passed with pm/fs standards, with the
same saved criterion as the radians reference.
[Angle conversion](pose_argument_controls.md#angle-conversion-with-application-unit-policies--2026-11-29)

The receptor-ensemble work has an analytical control for a per-structure
positive match and steric veto. Independent receiving verified four archived
181L regions and reproduced the fixed-benzene geometric comparison.
The receptor ensemble candidate pool now has thirteen binders and 21
binding nondetections. Independent indole structures support local
expansion with an F helix closest to the intermediate reference. All 34
candidates have ordered receptor-independent placements and a checked
equal-budget assignment. Native replay of the archived benzene pilot matched
the independent geometry across all 192 decisions. The held-out protocol
records 19 candidates across 16 chemical series and fixes the evaluation and
analysis budgets. The analyzer passed controls for matched false-positive
rates, ties, unresolved outcomes and paired series uncertainty. The timed
native pilot preserved an in-flight match and exposed the missing poses.
The cohort executor verifies site-relative pose files and bound queries.
Its saved ledgers passed the complete and timed 181L controls through the
paired analyzer. The experimental BindingMT 0.1 export reproduced both
ledgers with the reference listed second and the queries bound by occurrence
ID. The five accessibility controls passed mapped receiving. The prepared
4W52 and 4W59 carriers passed state, map and exclusion checks with physical
access still unresolved. The paired comparison completed all 3,648
native decisions with identical binary calls. The ensemble had higher
ranking estimates with paired intervals that include zero. The envelope
development trial preserved nine binder hits in both arms and removed one
positive ensemble nondetection. The independent panel intake and the
Kamenik thermal identity review reserved nine binders from seven series.
The independent aromatic panel combines three binders with four
nondetections from Morton's original assay. All seven compound-level
calls remained positive with confinement in both the static and ensemble
arms. The observed indole poses from two recent complexes fit both the
holo and apo convex envelopes. In the deposited-pose comparison, Val111
exclusions veto all three Kamenik open poses in the closed and intermediate
primary references. The open-like `4W57` B alternate admits them and the
closed-like `4W59` B alternate vetoes them. In the paired generated-pose
comparison, receptor alternates left the binary calls unchanged and pose
recovery for the open controls was weak. Ring centering recovered more
geometric hits at the same budget, with identical hits for the open
ligands across primary receptor states. Aligning the aromatic normals
improved the accepted poses relative to their crystals. One `7LX6`
pose at 1.98 Å RMSD distinguished the open primary reference. The source
review found two remaining aromatic binders without an L99A pose reference.
The reviewed L99A nondetections span previously used series. The
L99A/M102Q pilot independently verified 1,152 decisions on six compounds.
The oriented arm improved the best accepted crystal RMSDs. Both arms
accepted at least one pose for each nondetection, and orientation
increased their match counts. Keep this as pose-recovery and
assay-specific evidence for the applied-pilot phase.
[Screening across receptor structures](receptor_ensemble_screening.md) ·
[Paired L99A result](receptor_ensemble_screening.md#paired-l99a-result--2026-12-01) ·
[Ligand confinement trial](receptor_ensemble_screening.md#ligand-confinement-development-trial--2026-12-01) ·
[Independent assay intake](receptor_ensemble_screening.md#independent-l99a-assay-intake--2026-12-01) ·
[Thermal identity review](receptor_ensemble_screening.md#kamenik-thermal-identity-review--2026-12-01) ·
[Nondetection cross-reference](receptor_ensemble_screening.md#graves-nondetection-cross-reference--2026-12-01) ·
[Morton primary assay review](receptor_ensemble_screening.md#morton-primary-assay-review--2026-12-04) ·
[Independent confirmation](receptor_ensemble_screening.md#independent-confirmation-of-ligand-confinement--2026-12-04) ·
[Crystallographic indole challenge](receptor_ensemble_screening.md#crystallographic-indole-pose-challenge--2026-12-04) ·
[Deposited poses across receptor states](receptor_ensemble_screening.md#deposited-poses-across-receptor-states--2026-12-04) ·
[Open poses and receptor alternates](receptor_ensemble_screening.md#open-crystal-poses-and-receptor-alternates--2026-12-04) ·
[Generated poses across receptor alternates](receptor_ensemble_screening.md#generated-poses-across-fixed-receptor-alternates--2026-12-05) ·
[Ring-centered placement](receptor_ensemble_screening.md#ring-centered-placement-with-fixed-orientations--2026-12-05) ·
[Aromatic ring orientation](receptor_ensemble_screening.md#aromatic-ring-orientation-at-fixed-centers--2026-12-05) ·
[Assay and crystal coverage](receptor_ensemble_screening.md#assay-and-crystal-coverage-for-new-l99a-series--2026-12-05) ·
[Independent polar-cavity panel](receptor_ensemble_screening.md#independent-l99am102q-panel--2026-12-05) ·
[Polar cavity placement results](receptor_ensemble_screening.md#polar-cavity-placement-results--2026-12-05) ·
[Confirmatory panel preparation](receptor_ensemble_screening.md#confirmatory-panel-preparation--2026-12-01) ·
[Confirmatory binding and execution](receptor_ensemble_screening.md#confirmatory-receptor-binding-and-paired-execution--2026-12-01) ·
[Checkpoint recovery](receptor_ensemble_screening.md#confirmatory-checkpoint-recovery--2026-12-01) ·
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)

The existing-view journey now verifies that replacing a source or changing
its structure requires a new review. The earlier evaluation remains readable,
and a fresh evaluation enables selection on the replacement.
[Source review](viewer_addon_workflow.md#review-again-after-the-molecular-source-changes)

The simultaneous panel-only and external canvas journey passed in
Jupyter, including closure, replacement and delayed reply isolation.
[Popup lifecycle](viewer_addon_workflow.md#use-the-addon-from-two-windows)

The Studio browser workflow qualified rename, delete and safe recovery
after Undo. The addon recovers bindings through the logical reference
delivered in [MolSysViewer #375](https://git.uibcdf.org/MolI/molsysviewer/issues/375).
[Studio workflow](viewer_addon_workflow.md#edit-addon-shapes-in-studio)

The Case H panel and Python addon now accept the saved Site together
with its exact native hypothesis. The browser receipt also covers the
linked `Pharmacophore.show()` route. Its separate source controls verify
the detached canvas, palette, geometry and shared missing-provider error.
Full-candidate coverage awaits the confirmed Ixtlilton turn.
[BindingSite panel](viewer_addon_workflow.md#open-the-saved-bindingsite-case-h) ·
[Show verification](archive/pharmacophore_show_viewer_dispatch.md) ·
[Turn status](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#ixtlilton-admission-recheck--2026-11-26)

Independent poses preserve the evaluated chemical state on Viewer
`44893ded`. The complete ERα and empty-canvas browser workflows passed
on that Viewer with MolSysMT `be9aadc06`. Offline wheels from that
Viewer and PharmacophoreMT `c39aa3f` passed the independent pose and
ERα replay checks, including the pose's rendered native Qt window.
Complete the candidate's source and installed qualification in
the remaining acceptance review.
[Acceptance review](viewer_addon_redesign_plan.md#acceptance-review-after-070) ·
[Pose chemistry](viewer_addon_workflow.md#display-an-evaluated-chemical-state)

## Inspect paired saved evidence

Browse the original cohort and select the work associated with either arm
of a comparison between attached runs or reopened from a recipe. Recover
its saved score, status and available poses through the exact run receipt.
Receive moved prepared folders through their verified result file.
[Replay evidence](viewer_addon_workflow.md#inspect-a-replayed-comparison) ·
[Attached comparisons](viewer_addon_workflow.md#inspect-either-side-of-a-saved-run-comparison)

## Select saved screening results by score

The PharmacophoreMT panel charts native ranked scores and selects the
saved work item behind each bar. An exact run receipt guards inspection
from attached results or a replayed ranking recipe. The existing
presentation service opens available saved poses. Threshold-based
inspection of native retrospective outcomes includes exact ligand
selection in the evaluated view. Leave-one-out rounds show native evidence
and open evaluated poses in independent views. Portable validation evidence
retains native models, input mappings and prepared snapshots. The selected
workflow passed with installed wheels and a native Qt software display.
Independent floating result selection uses MolSysViewer's plot service.
[Portable validation](viewer_addon_workflow.md#share-and-reopen-validation-evidence) ·
[Installed and Qt receiving](viewer_addon_workflow.md#installed-wheel-and-native-qt-receiving) ·
[Retrospective thresholds](viewer_addon_workflow.md#inspect-retrospective-outcomes-at-a-score-threshold) ·
[Leave-one-out rounds](viewer_addon_workflow.md#inspect-a-leave-one-out-round) ·
[Replayed rankings](viewer_addon_workflow.md#inspect-a-replayed-ranking) ·
[Panel chart](viewer_addon_workflow.md#inspect-ranked-scores-in-the-panel) ·
[MolSysViewer #362](https://git.uibcdf.org/MolI/molsysviewer/issues/362)

## Placed-pose and trajectory evidence

Inspect native assignments, missing essential sites and exclusion clashes
for the evaluated pose or the structure selected in the floating plot.
Link the evaluated query site and original ligand atoms to the matching
scene.
[Placed poses](viewer_addon_workflow.md#placed-pose-evidence) ·
[Structure scores](viewer_addon_workflow.md#inspect-the-structure-selected-in-the-score-plot)

## Site-by-site model comparison — 2026-11-25

Expose matched and unpaired positive centers, distances and exact revision
identity in the PharmacophoreMT panel. Use the native model comparison and
the existing Viewer overlay and focus operations for inspection.
[Workflow and evidence](viewer_addon_workflow.md#site-by-site-model-comparison--2026-11-25)

## Source checkpoint and overlay focus — 2026-11-25

Forgejo records `0.7.0` as an internal development tag at `04af3dd` under
Liliana's source-only decision. Complete source and installed qualification
remain pending. After the tag, the PharmacophoreMT panel exposes native Viewer
camera focus for a visible site through the same scene facade as Python.
[Tag decision](checkpoint.md#070-development-tag--2026-11-25) ·
[Overlay focus](viewer_addon_workflow.md#focus-a-site--2026-11-25)

## Filled aromatic disks — 2026-11-25

Expose the corrected native Viewer glyph through the PharmacophoreMT panel
and Python. Keep the outline as the default display and retain the chosen
shape representation when reopening linked projects. Individual style editing
and placement on the canvas use separate host contracts.
[Workflow and evidence](viewer_addon_workflow.md#filled-aromatic-disks--2026-11-25)

## Qt rendered trajectory receiving — 2026-11-25

Exercise the addon recipe, independent chart and visible frame seek in a
settled Qt window under Xvfb/Vulkan with software WebGL. MolSysViewer has
received the early-selection fix through its Echo and PharmacophoreMT probes.
Complete the source and installed gates for the tagged commit in the approved
Ixtlilton turn. The initial source probes and the restored
Python batch contract are in the
[qualification record](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#segmented-source-qualification--2026-11-25).
[Qt evidence](viewer_addon_workflow.md#qt-webgl-and-panel-receiving--2026-11-25)
· [MolSysViewer #369](https://git.uibcdf.org/MolI/molsysviewer/issues/369)

## Recoverable Viewer screening — 2026-11-25

Reconnect to the prior prepared request from a fresh view, review and resume
with the original work identity, and export confirmed native reports from
a closed writer. Preserve failed outcomes and the pending count in partial
exports. [Workflow and evidence](viewer_addon_workflow.md#recoverable-screening--2026-11-25)

## Existing complex and model revision identity — 2026-11-25

Keep placed-pose evidence tied to the evaluated native query while working
with separately named variants. Reopen native exports without duplicating
their managed overlays on the originating view. Use the prepared
ERα/estradiol control for the existing-complex journey. Verify shape-only
authoring, camera preservation and overlay ownership across the empty canvas
and both popup hosts.
[Complex evidence](viewer_addon_workflow.md#existing-erα-complex--2026-11-25) ·
[Empty canvas evidence](viewer_addon_workflow.md#empty-canvas--2026-11-25)

## Viewer saved work, ranking and poses — 2026-11-25

Browse bounded pages of declared work in original manifest order and
inspect native evidence by exact work key. Rank observed scores under one
versioned criterion. Open original and fitted saved poses when their exact
prepared input is bound to the native run. Download and replay exact saved
operation recipes for those results and paired comparisons. Capture the
exact native molecular source for reviewed modeling and fitting, and replay
both recipe profiles from the panel. Frame scores replay against the exact
captured trajectory and can open an independent receiving view. Qualify
the remaining host journeys from the addon redesign plan.
[Workflow and evidence](viewer_addon_workflow.md#source-capture-and-panel-replay--2026-11-25)

## Managed query overlays after Viewer replay — 2026-11-25

The v3 project validates the source query revision and exact archived
shapes. Reopening attaches their original Viewer handles to the new query
revision, with controls for site visibility and overlay removal.
[Workflow and evidence](viewer_addon_workflow.md#managed-query-overlays-after-reopening--2026-11-25)

## Viewer linked session projects — 2026-11-25

The optional v2 session reference pins a native Viewer archive to the query
and closed run. The panel and Python open all three in a fresh independent
view.
[Workflow and evidence](viewer_addon_workflow.md#linked-session-projects--2026-11-25)

## Viewer session and native project reopening — 2026-11-25

A native session can be restored into a fresh view before attaching the
verified project. The panel and Python can keep the existing graphics or draw
an addon-managed query overlay when the scene has none.
[Workflow and evidence](viewer_addon_workflow.md#session-and-project-reopening--2026-11-25)

## Viewer native project reopening — 2026-11-25

The PharmacophoreMT panel and Python save and reopen one native query and its
closed screening result. Model and run bytes are checked before restoration.
Missing and changed files can be replaced by exact copies.
[Workflow and evidence](viewer_addon_workflow.md#exact-native-project-reopening--2026-11-25)

## Viewer linked frame scores — 2026-11-24

The PharmacophoreMT panel reviews an explicit selection on a short prepared
trajectory and opens the native floating coverage plot. Navigation updates the
panel's pose evidence. Python can open the same chart and read the full reports.
[Workflow and evidence](viewer_addon_workflow.md#linked-frame-scores-in-the-addon--2026-11-24)

## Viewer cohort validation and frame scores — 2026-11-24

The PharmacophoreMT panel and Python facade receive native retrospective and
leave-one-out validation. The panel reviews bounded prepared selections in
the displayed system and retains the latest native report. A Python recipe
links actual pharmacophore scores to the public Viewer trajectory card.
[Workflow and evidence](viewer_addon_workflow.md#prepared-cohort-validation-and-frame-plots--2026-11-24)

## Viewer paired saved-run comparison — 2026-11-24

The PharmacophoreMT panel compares two attached runs using a supplied cohort,
explicit work mappings and the native comparison. It displays each arm's
coverage and paired metric differences. The Python facade returns the full
native report. Continue with retrospective and leave-one-out validation.
[Workflow and evidence](viewer_addon_workflow.md#paired-saved-run-comparison--2026-11-24)

## Headless prepared screening API — 2026-11-24

PharmacophoreMT now owns local worker execution, exact prepared-file capture
and the bounded PubChem3D preset through `LocalPreparedScreeningRun`. The addon
uses that API from the PharmacophoreMT panel and its view-scoped Python facade. Provider work
for acquisition and molecular collections remains with MolSysMT. The panel can
continue with native saved-run comparison and validation in parallel.
[Implementation and evidence](viewer_addon_workflow.md#headless-prepared-screening-api--2026-11-24)

## Viewer PubChem3D pilot — 2026-11-24

The panel and Python receive the three prepared conformers with verified snapshot
bytes and source identities. A bounded rigid `seeded_hit` run retains the
original work and occurrence keys through native interruption and recovery.
Continue with source acquisition, larger collection execution and validation.
The [addon redesign plan](viewer_addon_redesign_plan.md) continues after the
`0.7.0` development tag.
[Implementation and evidence](viewer_addon_workflow.md#pubchem3d-pilot-screening--2026-11-24)

## Viewer prepared library screening — 2026-11-24

The panel can review the native plan and run or resume local placed screening
through the bounded Linux worker. The native writer preserves confirmations
and the saved reader inspects the closed database. Continue with public-source
receiving, larger collection execution and fuller scientific result inspection.
[Implementation and evidence](viewer_addon_workflow.md#prepared-library-screening--2026-11-24)

## Viewer ligand consensus and pose inspection — 2026-11-24

The panel receives the aligned, aligned-clique and rigid consensus tools, and can
inspect original and fitted poses from a frame or prepared conformer run in an
independent Viewer result. The prepared library workstream continues through
acquisition and recoverable execution.
[Implementation and evidence](viewer_addon_workflow.md#consensus-and-independent-poses--2026-11-24)

## View-scoped MolSysViewer workspace — 2026-11-24

The panel and Python now share the native-model and manual authoring workflows,
reference-ligand construction and placed-pose evaluation. The workspace also
receives closed prepared-run progress snapshots. Continue the
[redesign plan](viewer_addon_redesign_plan.md) records the staged modeling
routes, pose presentation and recoverable execution from the panel.
[Implementation and evidence](viewer_addon_workflow.md#view-scoped-workspace--2026-11-24)

## Cached MolSysViewer overlay contract — 2026-11-24

The [cached overlay](archive/molsysviewer_cached_overlay_contract.md) preserves
units and forwards the original tag. The verified wire output retains the
physical values in angstroms. The
[addon redesign plan](viewer_addon_redesign_plan.md) connects manual authoring
and workflows over an existing view with the mature 0.x goals. Its first
implementation slice includes the repair to
[`Pharmacophore.show()`](https://git.uibcdf.org/MolI/pharmacophoremt/issues/193)
for models with a linked molecular system.

## Cached site selection and properties — 2026-11-24

The [cached site query](archive/pharmacophore_get_site_queries.md) fixes
NumPy selections and mixed directional output through its shared inspection
contract.

## Saved rigid consensus argument control — 2026-11-24

The [saved rigid summary](archive/rigid_consensus_summary_argument_control.md)
exposes its explicit argument control and rejects invalid hypothesis site
references in both modes. All exported validation entry points now expose
an explicit control.

## Retrospective evaluator option forwarding — 2026-11-24

The [retrospective run](archive/retrospective_evaluator_option_forwarding.md)
digests its cohorts, metric settings, failure policy and boolean control.
The selected evaluator receives its options intact and validates them itself.

## Leave-one-out argument controls — 2026-11-24

The [leave-one-out validator](archive/leave_one_out_argument_controls.md)
exposes independent argument controls for construction and execution.
Modeler and evaluator options retain their respective owners in each round.

## Retrospective validator constructor argument control — 2026-11-24

The [retrospective validator](archive/retrospective_validator_argument_control.md)
now exposes the constructor control and retains independent admission in
`run()` and the selected evaluator.

## Detached screening-result argument controls — 2026-11-23

The [detached batch summary and comparison](archive/batch_result_argument_controls.md)
expose explicit argument controls with the original scoring, accounting and
paired-subset rules.

## Prepared screening restart diagnostics — 2026-11-23

The first [screening recovery increment](archive/prepared_run_binding_diagnostics.md)
under [Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38) gives
both writer routes actionable query, context and manifest mismatch diagnostics.
The [linked-run exercise](archive/prepared_linked_run_after_software_change.md)
now reads a retained earlier run and creates two linked runs after a companion
source change. The [comparison exercise](archive/prepared_linked_run_comparison.md)
reads progress without labels and verifies the paired intersection with an
explicit cohort. The [saved-run argument controls](archive/saved_run_argument_controls.md)
now expose an explicit expert bypass for both operations while preserving
their scientific checks.

## Rigid ligand model argument controls — 2026-11-23

[Forgejo #37](https://git.uibcdf.org/MolI/pharmacophoremt/issues/37) adds explicit `skip_digestion=False` to
`from_rigid_ligands`. Existing native validators cover both modes and the public
children retain independent validation. Prepared records, strategies and budgets
are checked before feature extraction. Actual search exhaustion still raises
with `complete=False`. The [source checks](archive/rigid_model_argument_controls.md) complete the controls for
the ten inspected modeling functions. The wider API audit remains open.
Next review the prepared-input screening journey under historical #108.

## Aligned clique model argument controls — 2026-11-23

[Forgejo #36](https://git.uibcdf.org/MolI/pharmacophoremt/issues/36) adds explicit `skip_digestion=False`
for `from_aligned_ligand_cliques`, with native checks before extraction and
independent validation in public children. [Source evidence and scope](archive/aligned_clique_model_argument_controls.md)
cover both admission paths and the existing one-ligand case with support one.
Next `from_rigid_ligands`. Broader API adoption and full qualification remain open.

## Forgejo continuation — 2026-11-19

Liliana has resumed local work through Forgejo. The [current checkpoint](checkpoint.md)
and [transition record](forgejo_transition_20261119.md) control current action;
GitHub interaction remains prohibited. Legacy unpublished recovery/pause commits
are preserved together with Forgejo changes. New internal work uses full Forgejo
issue URLs; historical GitHub references retain their original identities.
After migration verification, continue `from_aligned_ligand_cliques`, then
`from_rigid_ligands`, under the still-partial #6 API inventory. The mature-0.x
plan remains. Dated increment/next statements below preserve historical scope.

The [2026-11-20 legacy cleanup](legacy_cleanup_20261120.md) removes reconstructible
old checkouts, generated docs and caches after explicit authorization; it preserves
the old root and scientific resources and changes no capability or API priority.

## Aligned consensus-hypothesis control received — 2026-11-15

[#238](hypothesis_argument_controls.md) receives 38a3ce2 and its exact private
wheel: [131/216/189/25-case source/owned groups](evidence/hypothesis_argument_controls_20261115.json),
561 distinct cases/context including131 new controls. All246 payloads/191 equal
bodies,173 target-only modules per group, actual SDK journals/retirement, strict
owned docs,27 primary distribution controls and relevant quality pass. Nine reused
native validators/shared count check precede discovery; the entire scientific
remainder, other helpers/functions/value contracts/decorators and default children
remain. Original baseline/reviewed probe and unreceived DATA512MiB rigid failure
remain; the same25-case group passes with DATA1GiB. Joint support, maximal/reused
occurrences, finite counts/failures, nm/pm source/report custody and capture pass.
#6/full gates remain; next from_aligned_ligand_cliques, then from_rigid_ligands.
Separate source-only [#239](https://github.com/uibcdf/pharmacophoremt/issues/239)
proposes early infeasibility admission without changing current counts.

## Aligned feature-clique controls received — 2026-11-15

[#236/#237](clique_argument_controls.md) receives 3a405bd and its exact private
wheel: [191/25/189/99-case source/owned groups](evidence/clique_argument_controls_20261115.json),
504 distinct cases/context including 115 admission/76 boundary controls. All
246 payloads/191 equal bodies, 173 target-only modules in every group, actual SDK
journals/retirement, strict owned docs, 27 current distribution controls and
relevant quality pass. Seven native validators keep budgets/geometry mandatory;
one explicit relative roundoff predicate corrects inclusive nominal nm/pm edges
without absolute allowance. Other scientific statements/helpers/functions/value
contracts remain. Original failures/guards and four corrected authored diagnostic
assertions retain their identities. #6/full supported/public gates remain;
next get_aligned_consensus_hypotheses, then two model constructors.

## Aligned-ligand model and reference diagnostics received — 2026-11-15

[#234/#235](aligned_model_argument_controls.md) receives 48696d6 and its exact
private wheel: [99/189/47/89-case source/owned groups](evidence/aligned_model_argument_controls_20261115.json),
424 distinct cases/context including 99 model/18 diagnostic controls. All 246
payloads/191 equal bodies, actual SDK journals/retirement, strict owned docs,
27 current distribution controls and relevant quality pass. Eight native
validators preserve the remaining model body/helpers and independent children.
Reference-index errors now name the owner while structure-index behavior stays.
Original guards/red runs, real nm/pm source/frame/state/model custody and actual
credit remain. Next get_aligned_feature_cliques; #6/full gates and prior resource/
metadata/recovery ownership stay separate.

## Aligned matching/site controls received — 2026-11-15

[#233](consensus_argument_controls.md) receives 694036d and its exact private
wheel: [172/17/25/123/159-case source/owned groups](evidence/consensus_argument_controls_20261115.json),
496 distinct cases/context including 172 controls, 246 payloads/191 equal bodies,
actual SDK journals/checking/retirement, strict owned docs and relevant quality.
Three/six reused native validators preserve both scientific bodies and remaining
module helpers/functions. Independent assignment/support/dispersion/orientation,
source/report custody and actual credit pass. Original guards are byte-equal;
the required-path-only correction passes 27 fresh distribution controls with
197 runtime/guard files unchanged; original artifact/run identities remain. The bounded modeling inventory
corrects #232's stale next pointer: extraction and reference constructors were
already received. Next from_aligned_ligands; #6/full supported/public gates,
#227 and prior incidents/recovery remain separate.

## Neighborhood/ranking public controls received — 2026-11-15

[#232](neighborhood_argument_controls.md) receives 2e0f340 and its exact private
wheel: [154/32/174-case source/owned groups](evidence/neighborhood_argument_controls_20261115.json),
360 distinct cases/context including 154 controls, 245 payloads/190 equal bodies,
171/172/172 target-only modules in the respective groups, actual SDK journals/checking/retirement, strict
owned docs and relevant quality. Two/three reused mandatory validators preserve
comparison/ranking bodies, defaults, costs/ties/duplicates/selection, unit/source/
report custody and actual credit. The original focused source group keeps its
identity; prior unchanged distribution evidence retains producer/scope. Both
explicit APIs are received locally; #6 and full supported/public gates remain
partial. Next audit from_feature_inventory; #227 and earlier incidents/recovery
retain their owners. No tag, publisher or speed claim.

## Rigid-proposal public control received — 2026-11-15

[#229](proposal_argument_controls.md) receives 140c6d2 and its exact private
wheel: [149/25/32/113-case source/owned groups](evidence/rigid_proposal_controls_20261115.json),
319 distinct cases/context including 149 controls, 245 payloads/190 equal
bodies and 172 target-only modules across the groups. Actual SDK journals/
retirement, strict owned docs and relevant quality pass. Eight reused mandatory
native validators preserve the unchanged finite-family scientific body, default
children, empty/selected/failed distinctions, reflected inputs and source custody.
[#230](archive/ranked_seed_installed_support.md) also receives the missing-fixture
repair with 27 fresh actual-stage distribution controls. Original failed attempts
and the brief preliminary overlap retain their identities. Next
audit neighborhood comparison/ranking admission under partial #6. Full supported/
public gates, #227 and earlier resource uncertainties retain their owners.

## Rigid-refinement public control received — 2026-11-15

[#228](refinement_argument_controls.md) receives 79ac7ce and its exact private
wheel: [159/131/123/136-case source/owned groups](evidence/rigid_refinement_controls_20261115.json),
549 distinct cases/context including 159 controls, 245 payloads/190 equal
bodies, 172 target-only PHMT modules per group, actual SDK journals/retirement, strict owned docs and
relevant quality. The unchanged focused group keeps its original identity.
Seven native validators and an earlier minimum scheduled bound retain the
per-attempt limit, greedy loop/step/rollback/best-state semantics, shared helpers
and independent children. Actual donor-policy oracles and nm/pm source/report/
session custody pass; original baseline/prototype evidence remains distinct.
Next audit get_rigid_feature_correspondences under partial #6. Full supported/
public gates, #227 and earlier resource uncertainties retain their own owners.

## Rigid-placement public control received — 2026-11-15

[#225](placement_argument_controls.md) receives 3f873ea and its exact private
wheel: [123/38/131/136-case source/owned groups](evidence/rigid_placement_controls_20261115.json),
428 distinct cases/context including 113 controls, 245 payloads/190 equal
bodies, 172 target-only PHMT modules per group, actual SDK journals/retirement, strict owned docs and
relevant quality. Six reused scientific validators and earlier scheduled
capacity preserve the remaining body/helpers/decorators and independent children.
Actual nm/pm proper fits retain duplicate alternatives, source/cache/report
custody and fit/rejection/failure meanings. Original baseline/prototype/authored
exception correction retain their identities. Next audit public refinement under
partial #6; complete supported/public gates, prior receptor-pilot recovery and
older staging uncertainty remain separately owned.

## Feature-pair public control received — 2026-11-15

[#224](feature_geometry_argument_controls.md) receives fbb09df and its exact
private wheel: [143/48/17/132-case source/owned groups](evidence/feature_pair_controls_20261115.json),
340 distinct cases/context including 83 new controls, 245 payloads/190 equal
bodies, 172 target-only PHMT modules per group and actual SDK journals/retirement. Strict owned docs and
relevant governance/Ruff pass. Closed local admission and three reused mandatory
scientific validators preserve pair identity, physical criteria, units, directed/
axis geometry, empty completion and actual cached custody/credit. Remaining
calculation/helpers/decorators and public placement/refinement callers stay
unchanged. Original baseline/prototype/snapshots keep their identities. Next audit
get_rigid_feature_placements under partial #6; complete supported/public gates
remain separate.

## Score control and prepared-plan repair received — 2026-11-15

[#222/#223](screening_score_argument_controls.md) receive 7b01bb5 and its exact
private wheel: [164/166/134-case source/owned groups](evidence/screening_score_controls_20261115.json),
464 distinct cases/context including 67 score/27 plan controls, 245 payloads/190
equal bodies, 172 target-only PHMT modules per group and actual pre-work SDK journals/retirement. Strict
owned docs and relevant governance/Ruff pass. Scoring preserves scientific bodies,
evidence meaning and saved-source custody/credit while adding closed local
admission. Two native default-projection exclusions restore prepared recipes;
validators/schema/binding and explicit/injected reserved-option refusal remain.
The original-artifact three-family failure and other original baselines/snapshots
retain their identities. Next audit evaluate_feature_correspondence public
admission under partial #6; complete supported/public gates remain separate.

## Selection and feature-pair bounds received — 2026-11-15

[#220/#221](selection_index_bounds.md) receive fdeb83e and its exact private
wheel: [272/177/69-case source/owned groups](evidence/selection_index_bounds_20261115.json),
518 distinct cases/context including 96 new controls, 245 payloads/190 equal
bodies, 172 target-only modules and actual pre-work SDK journals/retirement per
group. Strict owned docs and relevant governance/Ruff pass. Shared selection and
feature-pair normalization preserves identity/order/native authority; receptor
diagnostics name the actual argument. Scientific public bodies/signatures and
bypass policies remain unchanged. Original failures/snapshots and prior evidence
retain their identities. Next audit scoring admission under partial #6; complete
supported/source/installed/public/biological/scale gates remain separate.

## Alignment and index-bound controls received — 2026-11-14 local date

[#218/#219](alignment_argument_controls.md) receive source 7025b7d and exact
private wheel: [154/193/226-case source/owned groups](evidence/alignment_argument_controls_20261114.json),
573 distinct cases per context including 91 new controls, 245 payloads/190 equal
Python bodies, 171/172/172 target-only modules in the respective groups and actual SDK retirement for
accepted groups. Strict owned docs and relevant governance/Ruff pass. Native
mapping/geometry guards preserve the scientific remainder; unsigned correspondence
indices cannot wrap negative. Original failed/interrupted attempts and the
original unknown staging retirement remain explicit. Next audit actual selection
consumers and before-provider signed-conversion refusal under [#220](archive/selection_index_bounds.md),
then remaining scoring/API adoption. Broader #6 and full supported/public gates
remain separate.

## Correspondence controls received — 2026-11-14 local date

[#217](correspondence_argument_controls.md) receives d2facf4 and exact private
wheel `0.6.0+14.gd2facf4`: [194/266-case source/owned groups](evidence/correspondence_argument_controls_20261114.json),
460 distinct cases per context, including 65 new controls, 245 payloads/190 equal
Python bodies and 172 owned-target-only modules per group. Actual SDK support
retires separately; strict owned docs, 27 affected distribution controls and
relevant governance/Ruff checks pass. Native budget normalization is mandatory
even during bypass; seed order, complete/incomplete meaning, physical/numerical
pruning, child admission and scientific remainder are preserved. Original failed
attempts/snapshots and prior unchanged-tool evidence remain distinct. Next audit
public alignment admission/transform/axis/custody contracts under partial #6.
Full supported/public/platform/biological/scale gates remain separate.

## Prepared-conformer controls received — 2026-11-14 local date

[#216](conformer_argument_controls.md) receives f39c715 and its exact private
wheel: [165/307-case source/owned groups](evidence/conformer_argument_controls_20261114.json),
472 distinct cases per context, including 74 new controls, 244 payloads/189 equal
bodies and 171 owned-target-only modules. Actual SDK support retires per group;
strict owned docs and relevant governance/Ruff checks pass. The one mandatory
failure-policy guard preserves the scientific remainder, frame/state/failure/score
meaning and independent children. Original snapshots/failures and prior unchanged-
tool evidence stay distinct. Next audit public correspondence admission/budget
guards. Broader #6 and full supported/public/biological/scale gates remain open.

## Rigid-search controls received — 2026-11-14 local date

[#215](rigid_argument_controls.md) receives source 72490a6 and its exact private
wheel: [398 identical selected source/owned cases](evidence/rigid_argument_controls_20261114.json)
each, including 61 new controls, 244 payloads/189 equal bodies, 171 target-only
modules, actual SDK retirement and strict owned docs. Budget ownership, native
bodies, both ranking methods, default children, nm/pm and active attribution
remain. Unchanged tooling keeps its original 163-case evidence separately. Next
audit ConformerScreening explicit controls under partial #6. Full supported/
public and biological/scale gates remain separate; no tag, publisher or matrix.

## Placed-pose controls received — 2026-11-14 local date

[#214](pose_argument_controls.md) receives source 00b21a8 and its exact private
wheel: [355 identical selected source/owned cases](evidence/pose_argument_controls_20261114.json)
each, including 60 new controls, 244 payloads/189 equal bodies, 172 target-only
modules, actual SDK retirement and strict owned docs. Three independent controls,
forwarded-domain separation and reader-order dependency retain native scientific
bodies, child admission, nm/pm meaning and active attribution. Original failures
are preserved. Next audit RigidPoseSearch explicit controls under partial #6;
complete supported/public/biological/human/scale gates and stopped measurements
remain separate. No tag, publisher or remote matrix is selected.

## Placed-pose controls implemented — 2026-11-14 local date

[#214](pose_argument_controls.md) adds three explicit keyword-only controls to
PoseEvaluator while retaining scientific bodies and independent child admission.
Forwarded domains exclude controls; the shared database digester declares control
ordering before reader acquisition. All 60 new source controls pass, including
real nm/pm and active attribution. Original authored/prototype failures remain
recorded. The wider 355-case source selection also passes. Next receive exact
owned cases and strict docs. Broader
#6, other native classes and full supported/public gates remain separate; no
tag, publisher, remote matrix or stopped measurement follows.

## Screening-run facade control received — 2026-11-14 local date

[#213](screening_run_argument_controls.md) closes its bounded scope at 3050a78.
[Receiving](evidence/screening_run_controls_20261114.json) passes the same 230
source/owned cases each, including 52 new controls, 244 payloads/189 equal Python
bodies, actual SDK staging/retirement and strict owned docs. Keep the legacy
signature, run body and native post-reset admission; invalid facade controls now
refuse before entry. Next audit the native PoseEvaluator explicit-control family
under partial #6. Complete source/installed/public and biological/human/scale
gates remain separate; immutable 0.6.0 and stopped #148/#165 remain unchanged.

## Screening-run control implemented — 2026-11-14 local date

[#213](screening_run_argument_controls.md) adds definition-owned pipeline-only
ArgDigest admission for the existing facade skip control while preserving its
legacy signature, run body and native post-reset/materialization admission.
Invalid facade controls now refuse before entry; public child validation remains
independent. All 52 new controls pass after 19 original failures/33 preservation
passes. The wider 230-case source selection also passes. Next receive the exact
owned cases and strict docs. This
bounded slice continues toward 0.7.0 under partial #6; no tag/publication/matrix
or stopped #148/#165 execution follows.

## Cached screening exports received — 2026-11-14 local date

[#211/#212](screening_export_argument_controls.md) receive the exact 9fe608a
development wheel: [370 source/owned cases each](evidence/screening_export_controls_20261114.json),
41 minimum-Pandas cases, 243 payloads/188 source-equal Python bodies and actual
SDK support retirement. Public Pandas 2.3.3/3.1.1, ArgDigest 0.17.1 and PUW
0.28.1 are identified. Strict owned docs and administrative/governance/Ruff
checks pass. Both bounded reports are archived. Next review `run()` admission
with cache reset/delegation/failure timing retained before implementation.
Broader #6/#108 and full source/installed/public/biological/human/scale gates
remain separate. No new tag or publisher; immutable 0.6.0 is unchanged.

## Cached screening export controls implemented — 2026-11-14 local date

The first post-0.6.0 slice toward 0.7.0 implements
[#211](screening_export_argument_controls.md): two explicit keyword-only public
digestion controls, unchanged cached table/CSV operations, Pandas destination
ownership and legacy subclass delegation. #212 corrects the shared skip-control
argument label and curation alias while preserving accepted booleans. Source
receiving passes 41 new controls, a wider 370-case selection, 163 administrative
controls and whole-tree Ruff. Next receive the exact committed wheel with
authenticated public providers and strict docs. Both bounded issues remain
active; broader #6/#108, `run()` cache/evaluation admission, biological/human/
scale and public delivery remain separate. Immutable 0.6.0 is unchanged.

## 0.6.0 source milestone delivered — 2026-11-14 local date

[Delivery](evidence/release_060_tag_delivery_20261114.json) receives immutable
annotated 0.6.0 at qualified 327dcbb and successful exact-tag policy 43619324161.
[MolSysSuite #198](https://github.com/uibcdf/molsyssuite/issues/198) records the
source-only event. The 3,703-case eight-cell source matrix is reused; no new
scientific matrix, package, Release or hosted-doc publisher is invoked. Public
package 0.4.0 and original 0.5.0 remain unchanged. Next audit the remaining
prepared-native facade argument controls under #6, beginning with cached
VirtualScreening tables/CSV, while #108/provider/installed/public/biological/
human/scale work retains its own gates. #148/#165 remain stopped.

## Final 0.6.0 source preparation received — 2026-11-14 local date

[Qualification](evidence/source_060_final_review_qualification_20261114.json)
accepts 327dcbb / scheduled 43607484734 / attempt 1: all eight supported cells pass
3,703 cases, zero skips, 48 retained warnings and 128 exact qualified XML paths
each; reporting 3/18/9/163 and both administrative workflows pass. The existing
daily recovery is reused, with no scientific redispatch. [Preparation](evidence/release_060_final_preparation_20261114.json)
receives accumulated scope/migration/coverage, strict docs and a private canonical
0.6.0 probe. The [source-only proposal](release_0_6_0_source_cut.md) names the
exact tested target and remaining tag-decision/conformance/notice actions.
No public tag/package/Release is selected; #10/#23 full installed/public,
broader #6/#108, MolSysMT#624 and stopped #148/#165 remain separate.

## Pandas ownership received — 2026-11-13 local date

[#206](archive/pandas_dependency_ownership.md) is resolved at implementation
d4550f8. [Receiving](evidence/pandas_ownership_receiving_20261113.json) verifies
242 original wheel payloads/187 source-equal Python bodies and the same 95
cases with public Pandas 2.3.3 and 3.1.1 in separate installed processes outside
the checkout. Source minimum receiving passes 95; 163 administrative controls,
routes/generation/Ruff and reporting pass. Keep original failures/provider limits.
Next complete the 0.6.0 migration/coverage review and select one complete-source
checkpoint under #95/#9/#23. The e7d3e49 matrix does not cover this later metadata;
no tag, public artifact, platform-installed or full dependency closure follows.

## Pandas ownership implementation — 2026-11-13 local date

[#206](archive/pandas_dependency_ownership.md) declares hard direct
`pandas>=2.3.3` consistently in metadata, recipe, DepDigest and maintained
runtime/scientific profiles. Source receiving passes 95 existing controls with
the public minimum; 163 administrative controls and declared-route preflight
pass. Freeze the implementation and receive the exact owned wheel with public
2.3.3 and 3.1.1 before closing this bounded issue. No API/scientific/provider pin
change, full installed/public qualification or 0.6.0 candidate decision follows.

## Deferred tabular-engine assessment — 2026-11-13 local date

[#210](pending_proposals/evaluate_tabular_backends.md) records the maintainer's
request to evaluate Pandas alternatives against actual screening-analysis
workloads. [MolSysMT #749](https://github.com/uibcdf/molsysmt/issues/749) owns the
distinct molecular-storage assessment. Keep current Pandas contracts; measure
correctness, complete-workflow time and memory before choosing an optional
adapter or migration. Neither study blocks 0.6.0 or resolves #206. No benchmark
or alternative dependency is introduced.

## Complete controlled-source checkpoint — 2026-11-13 local date

[Terminal receiving](evidence/source_060_recovery_checkpoint_qualification_20261113_eralpha.json)
accepts e7d3e49 / source43520902352 / attempt1: eight Linux x86_64/macOS arm64 ×
Python 3.11–3.14 cells pass 3,703 cases, zero skips, 48 retained warnings and
128 exact qualified XML paths each. Reporting 3/18/9/162, frozen policy and
publication controls pass at that same source. #207 is resolved and
[archived](archive/controlled_h5msm1_acquisition.md); original failed runs remain
failed. Later documentary heads and installed/public/biological/scale gates
remain separate. Next resolve Pandas ownership #206, then complete the 0.6.0
scope/install review and prepare one candidate. No tag/publication is selected
by this receipt; broader #6/#108 and stopped #148/#165 remain independent.

## ERalpha-corrected source checkpoint executing — 2026-11-13

[Pending receiving](evidence/source_060_eralpha_pending_20261113.json) verifies
source e7d3e49 / CI43520902352 / policy43520910099 / publication43520918803,
attempt 1. Policy/publication/reporting pass and all eight scientific jobs have
runners. Complete results/XML remain pending. Observe the same handles and keep
original failures; no duplicate dispatch, accepted source or version/tag follows.
#209 is resolved for its bounded case; #207/#9/#23 retain full-source recovery.

## ERalpha controlled-provider receiving — 2026-11-13

[#209](archive/eralpha_controlled_provider_receiving.md) receives preserved
occupancy and actual chemical-reference credit without changing scientific
algorithms, pins, workflows or original fixtures. Two public recipes now agree
with the owner. [Receiving](evidence/eralpha_controlled_receiving_20261113.json)
passes 76 cases and 16 nm/pm blocks with all seven controlled provider revisions;
three negative controls protect credit completeness and roles. Source 91eed32 /
43472677149 remains rejected: five cells each pass 3,698 cases and fail the same
two stale expectations; three macOS cells cancel without scientific qualification.
Next freeze one corrected source and require a complete checkpoint under
#207/#9/#23 (3,703 collected cases; 128 expected XML paths, neither executed).
GH Run Receptor #86 owns the nonblocking multiple-cause visibility proposal.
No 0.6.0 tag/publication; #206, broader #6/#108 and stopped #148/#165 stay separate.

## Frozen corrected source requested — 2026-11-13

[Pending receiving](evidence/source_060_h5msm1_pending_20261113.json) retains
91eed32 / source43472677149 / policy43472685859 / publication43472695075,
all attempt1. Policy/publication/reporting pass; five scientific cells execute,
three macOS cells wait and full XML is pending. Preserve the original source
status, job states and handles; no duplicate request or accepted source/tag follows.
Next receive the same full matrix under#207/#9/#23. #208 is locally resolved;
#206 and stopped#148/#165 remain separate.

## Controlled H5MSM1.0 source recovery — 2026-11-13

The scheduled exact-head run43459510556/attempt1 at9b50fde fails: four Linux
scientific failures, four macOS cancellations and two administrative successes.
[#207](archive/controlled_h5msm1_acquisition.md) advances only the molecular
reader pin to the first explicit1.0 source, preserving original fixtures and
all science/workflow commands. [#208](archive/recognition_producer_oracle.md)
checks current recognition declarations separately from archived producers,
with three negative controls. Local receiving passes52 native/reference and
52 administrative/acquisition cases; it does not clear the full-source gate.
Next freeze/observe one corrected immutable checkpoint under#9/#23. #206 tracks
Pandas ownership separately; broader#6/#108/full installed/public gates remain.
The old c5e952c accepted matrix and original failed/cancelled runs retain their
identities. No0.6.0 tag/publication; #148/#165 stay stopped.

## Symmetric positive-center comparison received — 2026-11-13

[#205](symmetric_model_comparison.md) is received with [237 source/owned cases](evidence/symmetric_model_comparison_20261113.json)
each (56new),56 public-ArgDigest cases per context, public PUW 0.28.1/
Pytest Receptor1.2.2,18 guide blocks and242 payloads/187 equal runtime bodies.
Four contexts preserve all outputs of the same1296 independent finite workloads.
Explicit new maximum-cardinality overlap preserves the legacy default/loop.
Original diagnostic-oracle and owned-resource-cap attempts remain; unchanged
pose regressions pass14/14 at1GiB. No test overlay/provider workaround follows.
Next consolidate accumulated0.6 scope and exact-head source/installed/public
qualification;#108's public workflow drives remaining user/API acceptance.
Broader#6/full gates and stopped#148/#165 stay separate.

## Symmetric positive-center comparison in source — 2026-11-13

[#205](symmetric_model_comparison.md) adds the reusable report tool and explicit
scalar method, retaining the old default/loop. Positive Point/Sphere overlap has
finite quotas, original-index maps, declared numerical policy and actual optional
attribution. [Source proof](evidence/symmetric_model_comparison_source_20261113.json)
passes237 cases (56new), all1296 independently enumerated two-site workloads,
six guide blocks and13 quality operations. Original first-attempt oracle mistakes
remain recorded. Next freeze and receive the exact-owned/public-provider routes,
then consolidate0.6 scope/qualification and#108's public workflow. Broader#6/full
supported/public/scientific/scale and stopped#148/#165 stay separate.

## Cached inspection and public receiving complete — 2026-11-13 local date

[#204](cached_inspection_argument_controls.md) is received in its bounded scope:
[234 source/owned cases each](evidence/cached_inspection_controls_20261112.json),
65 public-ArgDigest controls per context, public PUW 0.28.1/Pytest Receptor1.2.2,
18 nm/pm guide blocks and240 payloads/185 equal runtime bodies. Exact f44e41b
runtime/tests and167 target-only observed modules verify; no test overlay or
source runtime fallback. Native guards/empty-table schema are improved while
original numerical loops and table object-cell ownership remain unchanged.
Next freeze#205's symmetric-method/compatibility contract and independent
oracles/budgets, reusing appropriate owned assignment tools. That scientific
method is unimplemented; broader#6/full gates and stopped#148/#165 stay separate.

## Cached inspection contracts in source — 2026-11-12 local date

[#204](cached_inspection_argument_controls.md) receives three explicit controls,
native model/center/threshold guards and consistent empty-table columns.
[Source evidence](evidence/cached_inspection_controls_source_20261112.json)
passes234 cases (65new), six nm/pm guide blocks and13 quality operations. The
original distance/greedy loops and table object cells retain their meanings.
[#205](archive/symmetric_model_comparison.md) separately owns the
executed asymmetric-score limitation and a future symmetric-method/compatibility
decision. Next freeze/receive the exact owned artifact/public providers, then
review that scientific contract. Broader#6/full gates and stopped#148/#165 stay
separate; the bounded150-callable inventory now has39 controls/123 plans.

## Cached curation and merge received — 2026-11-12 local date

[#203](curation_argument_controls.md) is received with [complete evidence](evidence/curation_argument_controls_20261112.json):
319 selected cases per source/owned context, 56 public-ArgDigest controls per
context, public PUW 0.28.1/Pytest Receptor 1.2.2, 18 nm/pm guide blocks and
240 payloads/185 equal runtime bodies. The unchanged c2ad4e6 artifact's original
four pm save/read assertion failures remain; the corrected unshipped test overlay
uses explicit-nm geometry tolerances and exact remaining records. Runtime source
and test overlay identities are separate; no provider/runtime repair follows.
Next review remaining object comparison/cached-accessor contracts under #6.
The 150-callable/36-control/120-plan inventory is bounded; full supported/public,
provider collection/human/biological/scale and stopped #148/#165 stay separate.

## Cached curation argument controls in source — 2026-11-12 local date

[#203](curation_argument_controls.md) receives explicit selection/copy/extraction/
merge controls and five defining closed contracts, preserving every scientific
function body and nested public admission. [Source evidence](evidence/curation_argument_controls_source_20261112.json)
passes319 cases (56 new), six nm/pm public recipe blocks and13 quality operations,
including strict docs and 27 distribution controls. Initial failed/harness/resource
and inherited-receptor attempts remain retained; final source pytest uses public
Pytest Receptor1.2.2. The150-callable inventory has36 explicit controls/120 plans.
Next freeze and receive the exact owned artifact/public providers. Broader#6,
full supported source/installed/public and stopped#148/#165 stay independent.

## Interaction controls and producer oracle received — 2026-11-12

[#200](interaction_query_argument_controls.md) and
[#201](native_handoff_producer_oracle.md) receive source148f3ba and its exact
private wheel:267 source/owned cases each,51 public-ArgDigest cases per context,
public PUW 0.28.1,24 public guide-block executions and240 verified payloads/185
equal runtime bodies. [Complete evidence](evidence/interaction_argument_controls_20261112.json)
retains original probes and the producer-oracle failure/correction on one
unchanged prior artifact. Native scientific bodies/defaults and frozen input
bytes retain their ownership; no speed or biological claim follows.

Next continue public object/curation facades, starting with merge, under#6.
The bounded inventory150callables/32explicit controls/119observed plans is not
complete API or effective-delegation qualification. Full supported/public,
provider#624, human/biological/scale and stopped#148/#165 remain separate.

## Native interaction argument controls — 2026-11-12 local date

[#200](interaction_query_argument_controls.md) extends the explicit control to
three public interaction/composition tools and establishes explicit True on the
collection's canonical internal calls. [Source proof](evidence/interaction_argument_controls_source_20261112.json)
passes267 cases, eight nm/pm guide blocks, strict docs and162 distribution checks.
Scientific bodies/default settings and native guards retain their meanings.
Next receive one exact owned artifact/public providers, then the object/curation
facades under#6. The150-callable reexport inventory remains bounded, with32
explicit controls and broader adoption still partial; full supported/public,
provider#624 and stopped#148/#165 keep their independent gates.

## Reference controls and installed support received — 2026-11-12

[#198](reference_query_argument_controls.md) and
[#199](installed_snapshot_test_support.md) receive source9158c71 and its exact
private wheel with272 source/owned cases each,37 actual public-ArgDigest cases
per context, public PUW 0.28.1, twelve guide-block executions and162 distribution
controls. [Original failures and complete receiving](evidence/reference_argument_controls_20261112.json)
remain distinct. The staging correction leaves all184 runtime bodies unchanged; its
correction declares existing input bytes rather than copying a source fallback.

Next continue explicit controls on the public observed-interaction/composition
family under#6, reviewing its actual contracts, nested canonical calls and
scientific guards before each migration. The150-callable bounded reexport audit
is orientation; repository-wide adoption is not complete. Full supported source,
installed/public, provider#624, human/biological/scale and stopped#148/#165 retain
separate gates. No0.6 tag or remote checkpoint is selected here.

## Reference-query argument contract — 2026-11-12 local date

[#198](reference_query_argument_controls.md) completes explicit controls on the
two native reference-query constructors while preserving scientific admission
and ordinary default behavior. [Source receiving](evidence/reference_argument_controls_source_20261112.json)
passes272 scoped cases, nm/pm public composition and strict docs. Liliana's public
ArgDigest/explicit-skip and selective internal-admission rule is recorded in
`AGENTS.md`; the bounded150-callable inventory does not certify full adoption.
Next receive the exact committed artifact/public argument provider, then continue
the remaining public-modeling controls under#6. Full source/installed/public,
provider#624 and stopped#148/#165 keep their separate scope.

## Native H0/H1 consumer inputs delivered — 2026-11-12 local date

The [bounded handoff](binding_interface_native_handoff.md) supplies authored
four-ion native sources/analyses, separate hypotheses, exact correspondence and
independent positive/negative expectations for BindingMT#112. Its
[receipt](evidence/binding_interface_native_handoff_20261112.json) receives twelve
new and105 existing cases, fresh nm/pm production, four native contexts and two
independent saved readers without originating calculation/credit. No BindingMT
adapter or cross-component execution is certified. Runtime bodies stay unchanged.

Next return to #6/#108's remaining user/API acceptance against the current
0.6 scope review and select the next bounded implementation gap. BindingMT owns
actual I0/H/I1 receiving when its implementation is available; the supplied
package needs no repeated provider run while waiting. Full later-head source and
installed/public gates, MolSysMT#624 and stopped#148/#165 remain separate.

## Retained-query screening continuation — 2026-11-12 UTC

The [public feature recipe](../docs/content/user/prepared_library_features.md)
now reaches fixed-frame screening, stop/resume and complete saved export through
existing public APIs. The [bounded receiving](prepared_feature_screening_journey.md)
retains fourteen nm/pm blocks, four scientific-import-blocked readers and 39 scoped
tests; original molecules/maps/bytes and repeated-occurrence meaning survive.
This closes a documentation/workflow connection under#108, not entirely cached
candidate screening or broader scientific/public delivery. Next supply the small
BindingMT H0/H1 native handoff; #6/#108 and provider#624 retain separate remaining
work. Source matrices, stopped#148/#165 and mature0.x gates below stay unchanged.

## Complete corrected-source checkpoint accepted — 2026-11-11 UTC

[Terminal receiving](evidence/source_060_recovery_checkpoint_qualification_20261111.json)
accepts c5e952c/43109007084/attempt1: all eight Linux/macOS arm64 Python3.11–3.14
cells pass3420cases/0skips/48retained warnings/127qualified XML paths each.
Reporting3/18/9/161, policy43109015680 and publication-controls43109024769 pass
required native steps. No controlled fork deprecation is observed; bounded
[#192](archive/interruption_process_isolation.md) and
[#197](archive/duplicate_ci_molsysmt_acquisition.md) are resolved and archived.
Original4766946 remains terminal failure; all earlier partial/pending/failure
receipts and later-head debt remain separate. The [updated scope review](release_0_6_0_scope_review.md)
and strict source/reused-owned release notes preserve the mature0.x staircase.

Next review remaining #6 support boundaries and #108 public workflow acceptance
to select a bounded implementation gap. MolSysMT#624 is rechecked open/unreceived;
full supported installed/public, human, biological and scale gates remain open
under their owners. #148/#165 remain stopped. No0.6.0 tag or publisher is selected.
The dated progression below remains original history.

## Real prepared-library features and acquisition recovery — 2026-11-11 UTC

[#108 receiving](prepared_library_feature_archive.md) composes current public
capture/archive/reconstruction/model tools over the same three original PubChem
snapshots: sixteen source/reused-owned nm/pm recipe blocks and four cold readers
pass, with complete geometry/maps/references and no repeated extraction. Native
geometry stays local; collection, human, biological and scale gates stay separate.

Original4766946CI cannot be accepted: macOS/Python3.11 fails a second identical
MolSysMT clone before scientific tests. [#197's correction](ci_molsysmt_acquisition.md)
removes only that duplicate, retains pins/SDK/science and mandatory verification,
and passes nine routes plus ten quality checks. The [corrected checkpoint](source_0_6_0_acquisition_recovery.md)
expects 3,420 cases/127 qualified paths; collection is not execution. Published
c5e952c now has [its own receiving](evidence/source_060_recovery_pending_20261111.json):
source43109007084/attempt1 runs eight scientific cells; policy43109015680 and
publication-controls43109024769 pass, as does reporting. No scientific cell or
complete source gate is accepted by that metadata receipt. The subsequent
[five-cell qualification](evidence/source_060_recovery_partial_20261111.json)
receives3420pass/0skip/48warnings/127qualified paths each and reporting3/18/9/161.
At23:01UTC native seven scientific jobs succeed and macOS/Python3.11 runs; two
additional3.12 successes still need XML receiving. The original run terminates
with failure. Observe the same handles; #192/#197 stay active, with no new
version/publication. The [updated scope review](release_0_6_0_scope_review.md)
receives additive-signature/static and strict source/owned documentation checks.
Earlier original-source
partial receiving below is retained history, not corrected-source evidence.

## Explicit feature argument controls — #6 (2026-11-11 UTC)

After the maintainer resumed development, the [bounded follow-up](feature_argument_controls.md)
adds two expert keyword-only controls while preserving ordinary normalization and
mandatory scientific checks. [Source/exact-owned receiving](evidence/feature_argument_controls_20261111.json)
passes535 distinct cases and31 public-ArgDigest 0.17.1 cases per context, sixteen
nm/pm guide blocks, strict docs and ten quality checks. This advances
classical/API coherence; broader #6, frozen4766946CI, installed/public, molecular
collections, independent humans, science and scale retain separate gates.

The original [frozen-source resumed receipt](evidence/source_060_resume_20261111.json)
receives three scientific cells at3,388 passes/127 qualified paths each, reporting,
conformance and publication controls. Five scientific cells remain; #192 stays
active. The later7192041 source is not relabelled as tested by4766946's matrix.

## Partial source receiving and public-feature exercise — 2026-11-11 UTC

[Partial receiving](evidence/source_060_partial_20261111.json) verifies frozen
4766946 on macOS arm64/Python 3.14.10: 3,388 pass/0 skip,48 warnings,127 qualified
coverage paths and no controlled fork deprecations. Reporting receives
3/18/8/161 controls. These job-only captures retain the overall run's pending
state. All remaining scientific/control gates must be received before accepting
the full checkpoint or closing #192; no request is duplicated.

The [public feature usability protocol](public_feature_usability_receiving.md)
and [participant card](../docs/content/user/feature_archive_exercise.md) now have
[24 technical task instances and six extra cold checks](evidence/public_feature_usability_20261111.json)
in source/reused-owned and nm/pm, with original inputs/references/lineage intact,
183 unchanged runtime bodies and strict full docs. Initial controller scope and
corrected runs remain separate. Human participants remain zero; actual independent
novice/API observations stay #108-owned. Full source/public/installed, MolSysMT#624,
biological/human/scale and stopped #148/#165 retain their separate gates. No new
version/tag/package/publication decision follows.

## Accumulated 0.6.0 source checkpoint requested — 2026-11-11 UTC

Frozen source 47669463e8047f33c77537c5d7e010199cb411fd is published with [skip ci].
The [contract](source_0_6_0_checkpoint.md) and
[preparation](evidence/source_060_preparation_20261111.json) receive ten quality
checks, strict source/reused-owned docs, 3,388 collected cases (zero local
scientific execution) and 127 expected qualified coverage paths. Exact workflow/
source/attempt identities are verified for source 43084105668, policy 43084115680
and publication-control 43084124337. First published-receptor inspection is
PENDING/exit 3. After approximately 20minutes, native readback still finds all
11 required jobs queued without assigned runners; no complete source/platform
checkpoint is accepted. The [pending receipt](evidence/source_060_pending_20261111.json)
retains actual times/states and own recovery controls. Stop only the bounded
local watcher; keep original remote runs, with no duplicate request/cancellation.
Later native readback at 19:33 UTC finds macOS/Python 3.14 in progress and ten other
required jobs queued; no test result or full checkpoint is accepted.

Three current user guides now link the available capture/reuse/writing routes;
five executable blocks and historical 0.5.0 claims stay unchanged. Exact prose
bytes pass strict source/reused-owned source-read previews. The earlier 241-line
checkpoint remains intact in [dated history](checkpoint_history_20261111.md).
Next inspect the same handles/attempt 1 and qualify complete terminal native steps,
counts/warnings and 127-path XML before accepting source or closing #192. #9/#95
stay pending. Full installed/public, MolSysMT#624 and biological/human/scale gates
remain separate; #148/#165 stay stopped. No 0.6.0 tag/package/publication selected.

## Source-owned feature capture received — #196 (2026-11-11 UTC)

The [capture contract](feature_capture_provenance.md) adds the separate
`modeler.capture_features` envelope and `FeatureInventoryPayload.from_capture`.
Source f722b45 and its exact owned wheel receive
[394 selected cases each](evidence/feature_capture_20261111.json), 238 verified
payloads/183 source-equal runtime bodies and all 175 loaded PHMT modules from the
target. Actual public PUW 0.28.1, effective completed/empty coverage, original
geometry/maps/frame/state/software/references, one extraction, fresh native
validation and no-new-credit persistence pass. Existing inventory/signatures and
wire schemas remain unchanged; volume capture remains complete and classical
encoding refuses it. Twelve nm/pm source/owned guide blocks and strict full docs
pass; first failures and finite resource limits remain original evidence.

[#196's report](archive/capture_feature_evaluation_provenance.md) is resolved;
#19's host failure formatting now respects application capture policy, while
#19/#6 broader adoption remains partial. The [0.6.0 accumulated scope review](release_0_6_0_scope_review.md)
finds no removed nonprivate declaration or changed existing declared signature
across the reviewed runtime paths. Next review release notes/migration/coverage
under #95 and select a deliberate exact-source checkpoint under #9. No candidate,
tag or publication is selected. Full hosted/public/platform, MolSysMT#624 and
biological/human/scale gates remain separate; #148/#165 stay stopped. Earlier
next-action statements below are historical.

## Native archive v2 received — #194/#195 (2026-11-11 UTC)

The [selected contract](native_feature_archive.md) and source implementation add
public native records, explicit bounded assembly, retained source/global-ordinal
lineage, guarded preservation and explicit subset rebasing through the existing
writer/publication/recovery. Historical v1 remains unchanged; mixed/cross-profile
migration refuses. Source c900da4 and its exact owned artifact receive
[312 selected cases each](evidence/native_feature_archive_20261111.json), 235
verified wheel payloads/180 runtime bodies, actual public quantity floor, nm/pm,
quotas, cold readers and real native publication interruption. Twelve native
guide blocks/eight prerequisites and strict full docs pass; initial fixtures and
their correction stay original. #194/#195's bounded profiles are resolved and
their reports archived. Next choose the source-owned effective evaluation
provenance contract under [#196](archive/capture_feature_evaluation_provenance.md).
Full/public/platform, molecular,
biological/human/scale and stopped #148/#165 retain their separate owners.

## Standalone native payload slice received — #195 (2026-11-11 UTC)

The [selected contract](native_feature_payload.md) and source producer preserve
complete captured classical inventories with explicit evaluation declarations,
sealed quantities, original selection/maps/frame/state/attribution and separate
serialization observations. Cold metadata and fresh native consumption use
distinct operations. Source 92d97fb and its exact owned wheel receive
[245 selected cases each](evidence/native_feature_payload_20261111.json), actual
public quantity lower-bound bytes, maximum admission and first activation under
application pm policy. Eight source/owned nm/pm guide blocks and strict full docs
pass; 232 wheel payloads/177 runtime bodies are verified. The initial task-launcher
spawn failure and correction stay retained.

Next define native-payload archive admission and original/
new ordinal/source lineage under #194/#195. No archive schema is changed by the
standalone producer. Full/public/platform, molecular collection and broader
scientific/human/scale gates stay independent; #148/#165 remain stopped.

## First writer-owned archive slice — #194 (2026-11-11 UTC)

[Whole-generation preservation/publication/recovery](public_feature_archive_store.md)
is received at aad1de5: [150 source/150 exact-owned cases](evidence/feature_archive_writer_20261111.json),
228 verified wheel payloads/173 runtime bodies, actual public quantity lower-bound
bytes, cold metadata/recovery and real before/after-replacement process termination.
Eight writer guide-block executions across nm/pm and source/owned and strict full
docs pass. Original first tests/cold-baseline correction and limits stay retained.

Next freeze the [#195 native payload/producer contract](archive/public_native_feature_payloads.md).
#194 stays partial for later arbitrary/subset assembly/integration. Source pins,
shared prefix, full public/platform, MolSysMT collection, human/biological/scale
and stopped #148/#165 retain their separate ownership.

## 0.6.0 native reuse and isolation — #193/#192 (2026-11-11 UTC)

The [native reconstruction contract](native_feature_reconstruction.md) selects
explicit compatibility admission of unchanged original study snapshots, with
fresh public quantity validation and complete source/work maps. The new API and
bounded batches pass 271 selected source/reader/isolation/geometry/model/unit
controls. Original public PyUnitWizard 0.28.1 supplies the qualified minimum;
metadata/recipe/generated environments align, with source pins/prefix unchanged.
[Spawned interruption guards](interruption_process_isolation.md) pass 103 source
controls with deprecation warnings treated as errors.

The [receipt](evidence/native_feature_reconstruction_20261111.json) now receives
271 source and 271 exact-owned cases, 224 wheel payloads/169 runtime bodies,
114 actual public-floor reader/native controls, both cold readers and executable
source/owned guides under nm/pm. Full strict docs pass. Original first failures
and limits stay recorded. Next freeze the [#194 public writer/recovery contract](archive/public_feature_archive_writing.md).
#192 remains active for supported hosted/minor/platform receiving; #9/#10/#23,
human/biological/scale work and MolSysMT#624 retain their owners; #148/#165 stopped.

## 0.5.0 source-only consolidation — #95 (2026-11-11 UTC)

Delivered annotated source tag **0.5.0** at `2bff5dcf454bc5230f473237a49939215a60aab2`.
The [source-cut contract](release_0_5_0_source_cut.md),
[qualification](evidence/release_050_candidate_qualification_20261111.json) and
[delivery](evidence/release_050_tag_delivery_20261111.json) receive all eight
source cells (3,088 passes/zero scientific skips/115 coverage paths each), exact
source and tag conformance, and the private canonical-version probe. The suite
notice is [MolSysSuite#182](https://github.com/uibcdf/molsyssuite/issues/182).
No GitHub Release or package/docs publication; later evidence-only main commits
remain distinct from the tested tag. Historical producers/receipts stay original.

Next, for **0.6.0**, [#193](archive/native_feature_reconstruction.md)
first fixes accepted formats, generation, quantities, lifetime and attribution
before implementing native reconstruction. Public writers/recovery are a later
slice; [#192](archive/interruption_process_isolation.md) separately
owns interruption-test isolation. Full installed/public delivery remains
#10/#23-owned; biological/human/scale gates and stopped #148/#165 retain their scope.

## Read-only feature archive implementation — #189 (2026-11-11 UTC)

The [public source API/format](feature_archive_format.md) and
[completed receipt/archive](evidence/feature_asset_view_20261111.json) receive
98 source and 98 installed selected controls, an exact owned wheel (221 payload
files/166 runtime Python bodies), two scientifically cold readers with seven
catalog errors, original-byte/reference/no-new-credit reading and the executable
user guide/download. All 26 distribution controls pass. Source and installed
provider contexts are explicitly distinct after sibling Python/native changes;
old captures and the historical source-only receipt remain unchanged. Initial
controller corrections and the pressure-interrupted/same-limit-resumed build
remain retained; no shared environment update or native scientific rerun occurred.

Next define explicit native reconstruction: accepted original formats, expected
generation, public quantity validation and retained original maps/attribution.
Public writers/recovery, human receiving, scale and full #9/#23 qualification stay
separate. MolSysMT#624 remains unreceived; #148/#165 remain stopped.

## Minimal public feature-asset API proposal — #188 (2026-11-11 UTC)

The [proposed surface](feature_asset_public_api.md) separates a cold same-
distribution feature reader, explicit native inventory reuse and later writer/
recovery qualification. It fixes generation/selection/page meaning and registered
argument/diagnostic ownership without exposing a new public namespace or promoting
study formats. The [receipt/archive](evidence/feature_asset_api_20261111.json)
receives a16-file source audit,76controls per source/exact-owned218 context
(44admission/32workflow), real six-category catalog emission and unchanged
application policy in two scientifically cold readers. Admitted nm/pm reuse
retains original maps/producers with no new credit. The initial69pass/four-failure
control assumptions and their correction remain preserved; no provider/runtime
was changed to accommodate them.

Next implement and qualify the proposed read-only feature-asset view under its
own public format/profile contract before adding public native reconstruction
or writers. Human receiving and full exact-head/public/platform/release gates
remain independent. MolSysMT#624 stays unreceived; QuantityRecord provisional;
persisted lookup/cost/scale and #148/#165 remain outside this increment.

## Guided/expert feature-store workflow — #187 (2026-11-10 UTC)

The [workflow exercise](feature_store_workflow.md) now composes shared inspection,
captured-feature reuse and publication recovery operations through a thin guided
session. The [receipt/archive](evidence/feature_store_workflow_20261110.json)
receives85controls per source/exact-owned218 context (32new/53store regression),
twelve exercise tasks per context under nm/pm, cold preview/recovery and real
attribution checks without new credit. Original global ordinals, literal keys,
whole inventories and pinned generation remain intact; no source/matching work
is executed. Explicit linked retries revalidate through the existing writer;
unknown original attempts remain unknown, and already-current/displaced
publications refuse guided retry. This is technical parity with zero human
participants, not a supported public API or a usability claim.

Next propose the minimal public feature-asset surface and its registered argument/
diagnostic boundaries, using the declared novice/expert tasks for independent
human receiving. Persisted lookup identity/cost, provider collection admission,
full exact-head/public/platform/release and biological gates remain separate;
#148/#165 stay stopped and MolSysMT#624 remains unreceived.

## Immutable feature-store study — #186 (2026-11-10 UTC)

The [bounded adapter](feature_store_study.md) now separates immutable original
feature bundles, explicit incomplete records, publication and detached reader
lifetime. The [receipt/archive](evidence/feature_store_20261110.json) receives
53 guards per source/exact-owned218 context, controlled before/after-replacement
SIGTERM/SIGKILL, cold metadata reads and reopened eleven-occurrence retrieval.
Both unit policies preserve all72 original analytical rows per context, full
maps/joins, original attribution and the earlier native/rational boundary
observations. Feature-bundle bytes are measured storage, not persisted-index cost.
The first alias-test collision and a refused sibling-file drift/controller
correction are retained; the final provider Python bodies remain unchanged.
No stable API, production backend, molecular collection or full-source-family
negative follows. Next qualify guided/expert lifecycle admission and recovery
before proposing a public surface; persisted lookup and wider costs remain
separate. MolSysMT#624 stays owner-bound; #148/#165 remain stopped and #9/#23
retain independent delivery gates.

## Persistent search-asset contract — #185 (2026-11-10 UTC)

[Identity/coverage/lifetime requirements](search_asset_identity_contract.md) and
[acceptance examples](search_asset_acceptance_examples.md) now separate stored
payloads, occurrence manifests, derived lookup, generations and query/run bindings.
The [receipt/archive](evidence/search_asset_contract_20261110.json) receives a
source audit and24primitive controls per source/exact-owned218 context, cold reads
of20originals without scientific imports and real-provider reads without new
credit. The initial canonical-format test assumption was corrected; original
failures remain and the existing reader/scientific runtime stay unchanged.
At this contract checkpoint, adapter publication/lifetime probes were still
unexecuted. The later#186 study receives the first bounded adapter; no public
API/format/index is selected. MolSysMT#624 and provisional quantity ownership stay separate;
full supported delivery and stopped #148/#165 retain their original gates.

## Equivalent proposal-cost calibration — #184 (2026-11-10 UTC)

[Declared native retrieval workloads](retrieval_cost_workloads.md) now receive
38 guards per source/exact-owned218 context, one preliminary calibration and
twelve primary paired samples, with every original mapping/join and actual
attribution retained. The [receipt/archive](evidence/retrieval_cost_20261110.json)
separates common reconstruction, build-plus-first and reused-batch costs. Every
index build-plus-first sample costs more (index/scan1.027–1.141); subsequent
batches favor index (scan/index2.100–2.307), with132scan/31index native calls.
No production default or universal crossover follows from eleven analytical work
occurrences. Persisted index size/native memory/process-cold costs remain unknown.
Next define backend-independent persisted-asset identity/lifetime requirements,
then broader query-mix/corpus and missing-cost gates. MolSysMT#624 stays open;
#148/#165 stay stopped and full supported/human/release gates remain separate.

## Partial developer-driver checkpoints — #183 (2026-11-10 UTC)

[Application-owned checkpoint receiving](retrieval_driver_checkpoints.md) now
retains real session credit with each scientific progress write in both opt-in
drivers. Eighteen source/exact-owned controls and complete ordinary24/typed72
rows per context preserve original science and complete attribution. Atomic local
replacement and explicit unavailable/stale/null credit cover termination/export
failures without signal handlers, resource weakening or restored historical credit.
The [receipt/archive](evidence/retrieval_checkpoints_20261110.json) keeps original
red controls and separates injected native prefixes from full experiments.
Next declare equivalent build/storage/cold/repeated-query costs before production
index selection; generic collection, human/current-head/platform/release gates
and stopped #148/#165 retain separate ownership.

Maintained 2026-11-10. Read [checkpoint](checkpoint.md), [capabilities](capability_inventory.md)
and [decisions](decisions_and_workstreams.md) first. The former detailed delivery
log/checklists remain in [roadmap history](roadmap_history_20261106.md); old
checkboxes record historical code, not current scientific/public qualification.

## Accepted destination: a mature pre-1.0 0.x

Liliana accepted the following staircase on 2026-11-07 and then resumed the work:
finish the pending increment and pursue a powerful, intuitive, scientifically
supported **0.x** product. The final minor number follows completed scope; it
may be 0.23, 0.40 or another 0.x. No final number, date, release freeze or automatic
1.0 transition is reserved. Milestones describe capabilities; versions group
useful delivered changes. One milestone may need several versions, and one
version may advance several milestones.

| Milestone | Usable result and acceptance | Current evidence and remaining work |
| --- | --- | --- |
| 1. Coherent classical core | Generation, composition, correspondence, alignment, evaluation and scoring preserve compatible feature, geometry, unit, identity and failure semantics. Public contracts and reproducible controls explain supported domains and incomplete answers. | Native routes and scoped controls exist in the [capability inventory](capability_inventory.md). The [feature-reuse subworkflow](feature_inventory_reuse.md) now has equal native evidence under its declared scope. Close remaining observed gaps before changing cache/search contracts. |
| 2. Complete public workflow | A user imports prepared data, builds/loads a query, inspects a plan, screens, resumes and exports through documented public operations. Guided and expert routes resolve to the same effective settings. | The [public iterator](public_prepared_screening.md) and [recoverable runs/independent reader](public_prepared_runs.md) pass their selected cases and source/owned installed recipes. Full guided/expert usability and supported installed/public gates remain open. |
| 3. Robust molecular collections | Provider-owned records, molecules, states, conformers and atom/source mappings have explicit resource, preparation, bounded iteration, snapshot and recovery contracts. | The fixed [PubChem3D case](pubchem3d_receiving_pilot.md) qualifies individual artifacts only. Receive the reusable boundary from [MolSysMT #624](https://github.com/uibcdf/molsysmt/issues/624); PHMT must not add a replacement molecular parser or collection. |
| 4. Progressively qualified public libraries | A common user journey supports selected sources and formats, with separately demonstrated discovery, download/import, preparation, screening and availability operations and their access conditions. | [Source assessments](public_library_registry.md) and the three-record pilot do not establish general connectors. Qualify each selected operation/source increment; the mature-release scope names the selected sources and remaining exclusions. |
| 5. Efficient repeated queries and screening | Reusable annotations, scans and indexes are compared on equivalent problems, including build/storage, cold/repeated-query cost, memory, invalidation and coverage. Acceleration addresses measured bottlenecks. | All 48 pairs in the [feature-reuse campaign](feature_reuse_measurement.md#full-campaign-result--2026-12-02) were equivalent. Eight-query reuse saved work wall time in every repeat. Measure complete persistence costs on a representative collection before selecting a cache or index. [Saved-progress reuse](saved_progress_reuse.md) retains its separate same-snapshot controls. |
| 6. Reproducible scientific validation and comparisons | Admitted retrospective data, leakage controls, simple references, uncertainty and complete failure denominators support reproducible evaluations. Comparisons explain equivalent or differing scientific problems. | Neither #103 biological study is complete; #66/#106 source/admission limits below remain binding. [Tool records](pharmacophore_tools_registry.md) distinguish documentary study from executed comparisons. Product increments can progress while these independent scientific gates remain open. |
| 7. Mature usable pre-1.0 0.x | The selected classical scope, guided/expert workflows, source operations, traceable results and measured performance form a coherent installed product. Documentation and compatibility match actual public delivery. | Freeze a candidate only after its declared scope and exact source, dependency, installed/public/platform gates are satisfied under #9/#10/#23/#95. Source prototypes and selected local tests alone cannot establish this milestone. |

User experience, documentation, validation and implementation advance in parallel
from the first increment. The staircase orders dependencies and acceptance, not
seven isolated development phases. Molecular-provider work retains its owner;
an unresolved provider feature does not stop independent PHMT contracts, examples,
user testing or result interpretation.

[#182 six-family retrieval](typed_retrieval_domain.md) receives four actual
native parents/captures, complete three/four-point queries and explicit donor/
aromatic query geometry.60guards and72complete primary rows pass per source/
exact-owned218context, with198strict rational checks and66candidate-band
observations. Native mappings/orientation answers agree; boundary disagreements
remain explicit. The [receipt](evidence/typed_retrieval_20261110.json) preserves
red/static/resource failures and exact original evidence. Ordinary source answers
use a truthful20+4row scientific composite after a global swap alarm, not a
rewritten complete workflow; source session attribution stays unknown under#183.
No stable public API/index, collection, cost/biological/platform/release gate
follows. Next receive partial checkpoint retention under#183before longer
measurement;148/165stops and MolSysMT#624 stay separate.

[#181 snapshot ingestion](snapshot_retrieval_ingestion.md) receives original
native snapshots through the finite candidate index: 41 selected guards and 24
complete query/width/unit-policy rows pass per source/exact-owned218 context,
with 72 independent rational checks and complete original work/feature/atom maps.
The [receipt](evidence/snapshot_retrieval_20261110.json) preserves the initial
unsafe-control assertion and corrected expectations with unchanged snapshots,
queries, tolerances, runtime/providers/native and resources. Six short/empty
inputs and repeated work remain explicit; changed byte/work bindings refuse stale
reuse and prefix work remains unknown. No molecular operation/new extraction or
original-workflow credit replay occurs. Next declare wider feature/numerical
receiving before equivalent cost measurements or production-index selection.
Public API/index, MolSysMT#624, human/platform/release and #148/#165 stops remain
separate; this is an unshipped bounded composition.

[#180 native-feature snapshots](feature_snapshot_prototype.md) receives bounded
capture, structural inspection and explicit quantity reconstruction. All 32 guards and
8 complete nm/pm rows pass per source/exact-owned218 context; two fresh readers each
inspect all 16 original snapshots with scientific imports blocked. Original maps,
empty coverage, attribution and producer labels survive. The [receipt/archive](evidence/feature_snapshot_prototype_20261110.json)
keeps every original failure and exact body/fixture/native identities. The 24-case
mapping marks three covered within the profile, 14 partial and seven deferred; it does not establish an
automatic compatibility detector, stable public snapshot API, production index
or generic molecular collection. Next qualify bounded ingestion into retrieval
against the exhaustive reference. MolSysMT#624, wider numerical/cost, human and
full supported delivery gates remain separate; #148/#165 remain stopped.

[#179 prepared-feature compatibility](prepared_feature_snapshot_contract.md)
receives the next design gate with24worked decisions, an exact nine-file source
review, unchanged159runtime identities and scoped MolSysMT#624 acceptance input.
It separates prepared parent, explicit requested/empty coverage, ordered features,
predicate/runtime, retrieval domain and plan/run compatibility. The current manual
public reuse guide is linked. The bounded prototype above follows this design;
public codec/preflight/index implementation and provider/human/wider numerical/
cost/public-platform gates retain separate acceptance.
No molecular or scientific calculation is executed by this design review.

The [#178 finite retrieval controls](retrieval_candidate_controls.md) receive
all27query/width combinations identically from source/unchanged owned218, with
96independent strict-interior mapping checks per context and13offline guards.
Original occurrence/mapping coverage, compatibility refusal and incomplete/unknown
work remain explicit. The neighboring-bin prototype preserves this finite family;
the exact-bin control loses candidates. The [public validation case](../docs/content/validation/retrieval_controls.md)
records workload counts without a speed claim. No production index is selected;
prepared-feature/provider compatibility, wider numerical and cost receiving stay
open under the mature0.x plan. No molecular operation is added.

The [#177 association correction](pair_distance_pruning.md#association-graph-correction--177-2026-11-10-utc)
advances milestone1 before using that route as the retrieval reference. Its
original binary/public-ion witness exposes11association failures; the corrected
source passes141selected cases with eight ordinary mappings preserved. The same141bodies and eight ordinary scientific results also pass from exact
5515e93 / owned218, with214payloads/159runtime bodies/148loaded origins verified. No physical-radius/final-matcher or dependency
change and no performance/biological qualification follows.

The [#175 pmapper analytical comparison](pmapper_analytical_controls.md) receives
eight original point cases and six cache/RNG observations identically from
source and unchanged owned214, advancing milestones 5/6. Exact-bin matching
cannot replace continuous-tolerance candidate admission without a qualified
neighborhood strategy. The original cache-mutation finding and independent
physical witnesses are public in the validation collection; full outputs,
failures and exact identities remain archived. The architecture now requires
fresh-versus-warm mutation equivalence and original occurrence coverage before
index adoption. No index, runtime dependency, speed or biological result follows.
The upstream report stays internal, unsubmitted; #148/#165 remain stopped.

The [#174 pmapper source review](pmapper_signature_review.md) advances the
comparative groundwork for milestones5/6: exact1.1.3source, binned/signature/
chirality/first-result semantics, cache lifetime and artifact-identity questions.
Its canonical eleventh tool record/index append is independently received.
No tool code is executed/adopted by this source study. #175separately owns
bounded analytical controls; no fingerprint/index or performance promise follows.

The [#173 reader version](reader_distribution_version.md) improves installed
context discovery through lazy ledger-free `--version`. All139selected source
cases, thirteen ordinary byte controls, strict docs and25distribution/local
checks pass. The same139bodies pass from bc084f9 / owned214with159guarded
children,24historical commands, thirteen ordinary byte controls and214payload/
159runtime identities verified; the real version agrees with its wheel. Its
metadata label does not certify source bodies or feature qualification.

The [#172 saved-inspection exercise](saved_inspection_usability.md) prepares
representative human receiving for milestone2 with downloadable synthetic data,
participant tasks, facilitator answers and an unfilled observation template.
The [technical receipt](evidence/saved_inspection_exercise_20261110.json) verifies
source/unchanged-owned208CLI/API parity and literal-key recovery on identical
40960-byte files, all159runtime/214payload identities and strict docs. Actual
human completion, confusion, assistance and timing remain unmeasured.

The [#170 saved-source inventory](saved_source_inventory.md) advances milestone2
with discoverable literal sources before selecting work. All134 selected source
cases and thirteen exact ordinary command-byte controls pass; strict docs pass.
The same134bodies pass in owned208with157guarded children,24historical documented
commands and all214payload/159runtime identities verified. The bounded bridge
resolves; [#171complete discovery-to-detail composition](archive/document_source_discovery_journey.md)
passes216parameter cases per source/unchanged-owned208context,42full details per
context and strict docs; original recipe/runtime/provider bytes stay intact.
Representative human-usability and broader public workflow gates stay open. No source connector, collection/index,
scale or human-usability qualification is implied.

The [accumulated source checkpoint](numerical_reader_ci_checkpoint.md#complete-source-receiving--2026-11-09-utc)
is now accepted at af408e7 / run42656135375: eight cells each pass2693cases with
zero reported skips/46warnings and108qualified XML paths. The
[terminal receipt](evidence/numerical_reader_ci_terminal_20261109.json) combines
seven original attempt1 executions and exactly one recovered macOS3.11 execution;
original failure/cancellation remains intact. Policy/publication controls pass
at that candidate. Later#170/#171/current-head source, complete supported/public
installed, representative human usability and all scientific/performance/release
gates retain separate acceptance.

The [chemical-library user guide](../docs/content/user/chemical_libraries.md)
now maps current source-operation coverage to the guided/expert screening and
saved-result lifecycle. Its documentation receiving does not establish a new
connector or representative human usability; those milestone gates stay open.
The [plan-inspection increment](archive/inspect_prepared_run_plans.md)
adds a compact representation and public detached description to that journey.
Selected source controls and the exact metadata-only recipe pass from source and
one owned wheel. The same22bodies, original query and recipe retain separate
source/owned runtime records; full supported gates stay open.

The [#148 hosted scope probe](feature_reuse_measurement.md#hosted-scope-probe-declared-2026-11-08-utc)
now receives actual512MiB/zero-swap/32-task/one-CPU controls and the fixed24MiB
smoke at9a0ed14/run42453432613/attempt1. It has no native or performance result.
Native provider/input context, authorized exact-input delivery, shared arm and
declared pilot remain prerequisites for timing; local failures are preserved.

The next [native fixture admission route](feature_reuse_measurement.md#native-fixture-admission-prepared-2026-11-08-utc)
is now prepared with the same scientific pins and common SDK, explicitly bounded
acquisition/native phases and all87original public-fixture guards. Local154case
administrative receiving also fixes the observed route inventory and wide-CSV
metadata memory defects, retaining full archived semantics and original failures.
Actual native receiving, measured arm and the private-input pilot remain separate;
[#153](archive/administrative_sqlite_lifetimes.md) now identifies and closes the
five fixture connections behind all 15 SQLite warnings. Original assertions
remain; 156 administrative cases pass under the unchanged local limit with no
unclosed-database warning. Production runtime code is unchanged.
The first native request at cdb9d45/run42460786720 fails before service entry;
[#154](archive/native_qualification_service_oom.md) corrects the unsupported
OOM assignment and private-root cleanup preparation. The original failure is
retained; actual native qualification remains pending under the same budget.
Recovery d95617d/run42461400749 receives actual bootstrap kernel controls and
cleanup, then package extraction fails at the unchanged 2GiB acquisition budget.
Inspect supported manager concurrency before a separate lower-consumption
attempt; the native guards, measured arm and original-input pilot remain pending.
The [serial acquisition correction](feature_reuse_measurement.md#serial-acquisition-prepared-2026-11-08-utc)
now fixes manager extraction/download concurrency to one and verifies effective
settings/binary identity before acquisition.46focused cases and the real
config-only helper pass; actual transaction/native behavior is still unmeasured.
Actual [serial-profile receiving](feature_reuse_measurement.md#serial-acquisition-limit-received-2026-11-08-utc)
at b1139d0/run42494894038 verifies manager/configuration but extraction still
fails at the unchanged memory/task envelope. Stop this manager route and obtain
a distinct reviewed acquisition strategy; no native/performance gate is cleared.

Each intermediate version must let a user complete a concrete public task or
substantially improve one. Its preparation names scope and acceptance, public
API/examples, appropriate scientific or technical evidence, checked installation,
compatibility and migration limits. A prototype resolves uncertainty; once the
evidence suffices, integrate, simplify or retire it with a recorded reason rather
than making another prototype the only delivered result.

Every implementation increment leaves [checkpoint](checkpoint.md) usable for the
next session: actual implementation state, evidence/source identities and limits,
unresolved gates, and the next concrete action. Update owning contracts and
workstreams as their facts change; keep historical measurements and failures
under their original identities. Plans and successful narrow checks are not
completion evidence for the staircase. Routine `[skip ci]` delivery and deliberate
full validation checkpoints retain their separate authority.

## Acceptance across the staircase

- **Usability:** representative novice and expert users complete named tasks
  with the documented public interfaces. Record help needed, obstacles and
  recovery from errors; compare guided and expert effective settings/results.
  A short example alone is not evidence of an intuitive user experience.
- **Library coverage:** maintain a source-by-operation matrix for discovery,
  acquisition, import, preparation, screening and updates/availability. Each
  cell names its demonstrated scope, access conditions, unsupported cases and
  evidence. One successful source operation does not qualify all operations.
- **Scale:** declare representative workload sizes, query mixes, hardware and
  resource budgets before performance measurements. Retain build/storage cost,
  cold/repeated-query cost, omissions and failures; a three-record pilot does
  not establish large-library capacity.
- **Continuity:** declare API and saved-result compatibility as contracts mature.
  Test supported old readers/results, explicit migrations and incompatible-run
  rejection. Preserve original evidence and distinguish relocatable identity
  from byte provenance and chemical equivalence.

Releases are selected from completed useful tasks, such as public prepared-input
screening/export, recoverable runs, a first qualified source, a broader source
set or measured repeated-query improvements. These are candidate increments,
not reserved version numbers. Each release independently meets its declared
installation/distribution gates; passing one task does not close its milestone.

## Immediate product increment

The [accumulated source checkpoint](numerical_reader_ci_checkpoint.md) audits34
commits after27c1178. The first1f6dfb0matrix fails its reporting inventory guard;
all scientific cells are cancelled and no new full source evidence is accepted.
Narrow#168Conda-inventory/#169cancellation corrections pass160administrative and
eight route/backlog cases respectively. [Final local receiving](evidence/numerical_reader_ci_recovery_20261109.json)
resolves these narrow fixes. Corrected candidate af408e7 /source42656135375
has reporting/policy/publication steps successful and scientific cells pending;
its [initial receipt](evidence/numerical_reader_ci_corrected_initial_20261109.json)
does not accept a full source gate. Inspect those exact handles, never redispatch.
MolSysSuite#177 owns the shared scenario extension.

[#167 source-specific inspection](archive/document_source_inspection_journey.md)
composes true intersection counts, a bounded prefix and original details in one
public view. The same 96 declared recipe parameter cases pass from source and
the unchanged owned203 reader, including literal/repeated source identities and
failed/pending/valid-zero distinctions. No runtime/API/provider change or new
wheel is needed. [Exact receiving](evidence/source_inspection_journey_20261109.json)
resolves the bounded composition: 192accepted executions,26original full details
per context, unchanged159runtime/214payload identities, strict full docs and local
checks. These parameter cases are not new unit tests or human-usability evidence.
The next quality step audits accumulated changes for a deliberate exact-candidate
source checkpoint under#9/#23; selected scopes retain their separate identities.

[#166 exact source selection](saved_work_selection.md#exact-source-selection--166-2026-11-09)
advances milestone2: select an original source and status intersection without
regrouping repeated work or rerunning science. The same120selected cases pass from
source bd164dd and one exact owned203 installed reader, with 131 guarded
children, 16 documented commands on four historical files and eight unchanged
ordinary outputs. [Exact receiving](evidence/work_source_selection_installed_20261109.json)
resolves this bounded bridge; full supported source/installed/public gates stay open. Provider collections remain MolSysMT#624-owned and no broader connector
or scale claim follows.

[#165 pinned r95 build](pharmer_r95_build_receiving.md) advances source/diagnostic
readiness for milestones1/6:66original files and15private dependency artifacts
are received; the legacy-ABI/SDF dependency probe passes. Both core/GCC collector
profiles reach the unchanged group512MiB monitor limit. No Pharmer binary or
engine result exists. Keep165partial, stop both compiler routes and receive a
distinct managed resource context; continue independent library/provider work.

[#164 external P1preparation](pharmer_p1_external_admission.md) freezes build/CLI/
resource/output admission and three real MolSysMT exports without changing runtime
code or external execution. The same17original source/existing-owned-wheel198cases (5new/12P1) and complete
three-case export driver pass. All214payload/159runtime files,14fixtures and
155loaded runtime origins verify without checkout fallback; preparation resolves. This advances comparison readiness for
milestones1/6, without qualifying the unavailable build, perception or native maps.

[#163 supported Pharmer field profile](pharmer_interoperability.md) advances
milestones1/2with explicit loss decisions and expert reports behind the guided
warning default. Inactive vectors now mean spheres; strict loss refusal precedes
construction. Source141cases pass (48new/93existing), retaining35original red
guards and actual public donor off/on outcomes. The same141original bodies, three ordinary profiles and complete P1driver pass
from exact b4b062a owned wheel198, with214payload/159runtime files,12fixtures and
155loaded runtime origins verified. The bounded source/installed bridge resolves. External engine,
full supported/public, biological and scale gates remain separate.

[#162 enabled-point import](pharmer_interoperability.md) advances query coherence
and guided/expert IO for milestones1/2. False points are omitted before geometry,
original point mappings survive persistence, missing flags default true and bad
flag types receive a structured refusal. All34 selected source cases pass and two
ordinary profiles retain byte-identical native JSON. The bundled19point file has
only10enabled constraints; its original bytes are preserved and existing expected
counts corrected. The same34original cases, two ordinary profiles
and complete P1driver also pass from exact0407e20 owned wheel196; the
[installed receipt](evidence/pharmer_enabled_installed_20261109.json) verifies
211payload files, nine fixtures and152loaded runtime origins. This resolves the
bounded defect. Broader constraint-field/loss admission is received separately under#163; no external engine,
general interoperability, biological or scale qualification is implied.

[#161 P1 analytical preparation](pharmer_p1_comparison.md) advances the explicit
comparison protocol for milestones1/6. One frozen three-site query and three
synthetic original sources have rational positive/permutation/negative oracles.
All29 final selected source cases pass (12new/17existing); the complete driver
passes with actual attribution. Prior legacy/resource and private receiving
failures retain their separate records. No PHMT runtime or dependency declaration changes occur;
the same 29 original cases and complete driver also pass around owned wheel192.
The [installed receipt](evidence/pharmer_p1_installed_20261109.json) verifies
211 payload files, eight case/driver fixtures and 152 loaded runtime origins.
The initial stale Sabueso finder is refused before science; current literal
mappings and actual provider source hashes are checked separately. This resolves
preparation and receives the PHMT side only; Pharmer execution remains unqualified
under#128. The enabled subset also exposed the separately measured disabled-import
defect#162.

[#160 numerical candidate admission](pair_distance_pruning.md) advances
milestone1. All116 selected source cases pass, including17new independent
boundary controls and99existing cases. Twelve ordinary outputs/counters retain
their pre-change values; real public molecular recognition/final evaluation
demonstrates the old discard and corrected admission. Final matching and physical
radii are unchanged. The [source receipt](evidence/pruning_slack_source_20261109.json)
preserves the explicitly revised local mapping/RSS profile and earlier failures.
The same116bodies pass from exact65991c3 owned wheel192; the
[installed receipt](evidence/pruning_slack_installed_20261109.json) retains
the root-dependent bookkeeping failure and successful separate postcheck,211
verified payload files,150loaded runtime origins and12unchanged ordinary outputs.
This resolves the bounded bridge; no#148/public/platform/biological or performance
qualification follows.

The [Pharmer query/pruning review](pharmer_query_pruning_review.md) receives24
official r95source files and declares12unexecuted comparison cases for
milestones1/5/6. Its [receipt](evidence/pharmer_query_review_20261109.json)
separates source observations from three independent PHMT arithmetic controls.
Those controls confirm a literal numerical-predicate mismatch, now owned by
[#160](archive/pair_distance_pruning_slack.md). Public/native reproduction,
implementation were pending at that study; the subsequent correction above
retains separate source/installed evidence. No competitor
execution, index/adapter, scale measurement or new dependency is delivered.

[#159 complete inspection recipe](archive/document_saved_inspection_journey.md)
connects existing counts, selection and detail in one caller-owned snapshot.
Forty parameter cases pass in each of current source and the unchanged owned188
reader; the [receipt](evidence/saved_inspection_journey_20261109.json) preserves
the four original files, one declared synthetic run, independent full-detail
oracles and opaque-key controls. Strict docs/Ruff pass; no runtime/API/dependency
change or new wheel is required. This receives the composed documentation under
milestone2, with actual human usability and full supported gates still open.
The pinned-checker dependency improvement is handed to MolSysSuite#176; its
original private-receiver failure and successful existing-QA route stay distinct.

[#158 saved-work selection](archive/select_saved_work_status.md)
advances milestone2: find exact failed/pending/native statuses through the public
iterator and paginated command, keeping global identities, selected-stream
offsets and confirmed/pending semantics. Source99selected cases (14new/85original),
four ordinary command-byte controls, strict docs and local governance pass in the
[source receipt](evidence/work_selection_source_20261108.json). The same99bodies
pass from the exact153ea50 owned wheel with93guarded children and eight documented
commands on four unchanged historical files in the
[installed receipt](evidence/work_selection_installed_20261108.json). The bounded
bridge resolves; full admission/count work, public-platform qualification
and molecular/scale gates remain separate.

The [CDPKit lifecycle source review](cdpkit_library_update_review.md) refines
milestones3/4 before choosing an update/index contract. Exact v1.3.0 source
separates duplicate/session policy, complete publication, imported/searchable
counts and copied-feature compatibility. Nine acceptance cases and owner-specific
requirements remain proposals under#108/MolSysMT#624. No collection implementation,
index/connector, executed comparison or scale claim follows. Reporting/index/link and source-integrity checks pass. Canonical research
publication/readback stays separately recorded under#128.

[#157 single-work inspection](archive/inspect_saved_work_item.md)
adds a public exact-key operation and command for original confirmed evidence,
failure or pending state. The final85case source selection includes16new guards
and69original reader/CLI/page/progress/export cases. Strict docs/local governance
pass. The same85 bodies also pass from exact3e45a58 owned installed receiving;
eight detail commands preserve four original historical files. The bounded bridge
resolves. No draft is disclosed as a
result, criterion inferred or molecular work repeated. This advances milestone2
inspection; human usability, full public/platform and scale gates remain open.
The earlier [#156 work pages](archive/inspect_declared_work_cli.md) retain their
own69case source/installed receiving and eight historical command observations.

[#155 numerical robustness](archive/bedroc_small_alpha.md) fixes undefined
or biased BEDROC values for valid tiny alpha, including saved-run summaries.
The source controls preserve the ordinary branch, original labels/denominators
and actual criterion credit.179selected cases/138ordinary exact-value controls
and strict docs pass. The same 179 bodies and 138 ordinary values pass from
the owned c8c4dfd wheel with verified origins and unchanged providers; the
bounded bridge resolves. This advances classical numerical consistency
independently of the blocked molecular benchmark and full public delivery.

The previously pending [feature-reuse experiment](feature_inventory_reuse.md) is
measured: 87 selected scientific cases, full native evidence equality for six
original-source/reference comparisons, and four executed public cookbook blocks.
It retains post-fit validation and distinguishes selected-prefix work from full
search. It adds no persistent cache/index or speedup claim.

The public gap audit selected a separate prepared-input iterator because the
existing facade owns global hit ranking and complete caches. `PreparedInput` and
`screen_prepared` now have one public runtime implementation, definition-owned
admission, structured diagnostics and actual per-evaluation attribution.89 source
controls and the query/prepared-file/export recipe pass. The identical owned wheel
also passes that recipe outside the checkout, as recorded in the
[public contract](public_prepared_screening.md). The separate
[public recovery/results task](public_prepared_runs.md) now passes197 selected
local cases, source/same-wheel installed interruption/resume/export, independent
guarded readers and the migrated original-input callback. Normal editable receiving
also passes with identical runtime code and no provider changes. The
[released-support reader receiving](reader_public_provider_receiving.md) now
measures four bounded cells and selects SMonitor>=0.22.1 from actual missing-error
observations on0.19. Guided/expert parity and query-error recovery are measured;
full source/installed/public gates remain separate.
Managed molecular collections
remain MolSysMT#624-owned; source work is not full milestone2 delivery.

The dated [pause record](evidence/reader_public_providers_20261107_checkpoint.json)
retains its pending-delivery state. Resumption verifies the saved source unchanged
and seals the [own/scalar receiving evidence](evidence/reader_public_providers_20261107_summary.json).
The [guided/expert comparison](guided_expert_journey_receiving.md) now preserves
full effective/native/export equality and fixes the observed cookbook query-error
retry trap in source and the same owned wheel. It is no human usability study.
The [complete-view exporter](saved_result_exports.md) passes15 export/21 reader
bodies from source and the same exact owned installed artifact. Four authentic
original saved databases retain full evidence/configuration and scalar projections.
The [CLI exporter](saved_result_cli.md) passes48 library command/reader/export
controls from the corrected suite location and one exact installed wheel. The
documented commands preserve original complete/partial/legacy evidence. Next
validate the accumulated public workflow at the
[declared exact-head checkpoint](accumulated_ci_checkpoint.md). Coverage now
includes the core and saved-results companion; guide-copy receiving remains
separate from the unchanged frozen policy caller and actual provider qualification.
The corrected selected local controls do not clear the complete source gate.
Later hosted administrative receiving at frozen4616c78 succeeds as recorded
below; the original local resource/guard failures remain preserved. The
public-support reader slice does not qualify a full PHMT dependency solve or
platform matrix.
No release or full supported gate is established by this reader increment.

The [criterion-independent progress increment](saved_run_progress.md) adds
public store/view `progress()` and CLI `--summary`, preserving explicit ranking
and legacy admission. Its102 selected source cases pass, and all57 library bodies
plus16 documented commands pass from one exact owned installed wheel. This
later runtime is not covered by the earlier frozen checkpoint, and its
exact-head debt remains #9-owned.

The accumulated [frozen4616c78 checkpoint](accumulated_ci_checkpoint.md) now has
complete native success: all eight source cells pass2259 tests each, reporting
(including131 administrative cases), policy and publication checks pass. Terminal
inspection separately exposes XML namespace identity#141; its source correction
passes111 selected cases and retains corrected-head hosted debt. Later progress/
case/control/runtime heads are not relabelled with those successful frozen runs.
Installed/public dependency, scientific/comparator, usability and mature-release
requirements remain separate.

## Bounded saved-reader performance baseline

[#144](archive/profile_saved_run_scaling.md) receives three synthetic
[inspection/export profiles](saved_run_scaling.md),75repeated samples and three
first-open observations with exact answers. Preserve original10000preparation
timeout and separate verified-copy public recovery. The guarded reusable recovery
route now passes22controls and the copied10000case, resolving#144; no cache/index,
speedup or molecular-throughput claim follows.

[#145](archive/reuse_saved_progress.md) now implements private progress
count reuse only within validated immutable saved views. Ten new guards pass,
preserving complete admission, detached outputs, connection/thread checks and
fresh writer progress. All130selected cases and its nine
[declared same-input pairs](saved_progress_reuse.md) pass. Repeated10000-record
progress medians fall from497.892380ms to0.103223ms in this synthetic reader
context; opening/first scan retain their cost. One exact owned wheel passes the
same67public reader/export/CLI/progress/reuse bodies and16documented commands on
four unchanged original databases. This resolves the bounded saved-progress
theme, separately from molecular throughput and full supported delivery.

## Current priority: classical consolidation

[#147 paired saved-run comparison](archive/compare_saved_screening_runs.md)
adds the missing direct comparison of verified runs with explicit original-cohort
mapping. It reuses the public run summary and one unchanged paired-statistics
tail; original batch schemas/formulas stay guarded. Missing-operation controls
are observed before implementation;301distinct selected source cases, the exact
recipe and strict full documentation pass. Exact owned installed receiving passes
the same256bodies/35guarded children and recipe, with real4item/13use attribution.
The bounded bridge is resolved, separate from frozen CI and supported/public gates.

The [saved-run accumulated source checkpoint](saved_run_ci_checkpoint.md)
accepts exact5c3cd64/attempt1 after#144/#145/#146:2430cases pass per eight
Linux/macOS Python3.11–3.14cells, with reporting/policy/publication governance
and native full-command/qualified-coverage facts verified. Later147runtime
now has the [next accumulated checkpoint](plan_api_ci_checkpoint.md) accepted
at27c1178 alongside150and148/149developer controls. Source42451906584/attempt1
passes2505full-suite cases in each of all eight Linux/macOS arm64
Python3.11–3.14cells, with zero reported skips/43warnings per cell. Reporting,
policy42451909669 and no-build publication governance42451913187 pass. Full
commands, acquisition, actual interpreters/architectures and all106-file XMLs
verify; Codecov steps succeed with public-server freshness unobserved. This
does not qualify the separate native512MiB context, private-input pilot, exact
owned installed/platform or release gates. Original local failures are retained.
[Current public-index revalidation](evidence/public_molsysmt_availability_20261108_summary.json)
still finds the original0.23.0main Linux artifact; modern public delivery awaits
an identified new file/owner notice, with no repeated solve or new version floor.
The later [Ixtlilton pilot](feature_reuse_measurement.md#native-pilot-result--2026-12-01)
verified native equality and positive fitting on the three original snapshots
with the current local development environment. The
[campaign driver](feature_reuse_measurement.md#campaign-verification-result--2026-12-01)
passed the original-input recovery check before the [full measurement](feature_reuse_measurement.md#full-campaign-result--2026-12-02)
received all 48 equivalent pairs. The original snapshots and campaign
outputs are retained in the shared development data.

[#146 saved-run cohort analysis](archive/summarize_saved_screening_run.md)
connects verified saved work to existing retrospective metrics without inventing
native batch indices. Manifest iteration and the shared-core public summary are
implemented;41focused and223selected cases plus the exact analytical recipe pass.
Original broader native/resource failure and existing MolSysMT#601 diagnostic
feedback remain explicit. Exact owned-wheel receiving passes223same bodies and
the recipe; its independent published-support reader passes75overlapping bodies
and16documented commands. Real optional attribution retains4items/12uses.
The bounded bridge is resolved; full hosted/public/platform gates remain open.
Existing#100contracts are
already received and are not repeated as a missing adoption.

The [#143 boundary-fixture correction](archive/analytical_upper_bound_platform.md)
replaces two nonexact synthetic endpoints with exactly representable geometry.
Fourteen focused guards and the ten-case driver pass locally; old results and
all eight interior cases remain. Corrected frozen8db2a53 hosted receiving now passes2357tests per cell across all
eight Linux/macOS Python3.11–3.14cells;#143 resolves its bounded fixture scope.
Production cutoffs and matching definitions are unchanged.

[Native Point inspection](native_geometry_inspection.md) now exposes its canonical
position as center and returns empty center arrays with three columns. The
source338-case selection passes, preserving original failures and native schema;
the same338 bodies pass from one exact owned wheel, resolving#142. This later correction is
later than failed489be12 and covered by the successful controlled8db2a53 source
checkpoint. Full installed/public delivery retains its separate gates.

The [RDKit projection increment](rdkit_projection.md) now provides explicit
sphere/radius exchange and detached field/loss/default reports with strict or
warning policies. It preserves the default target/reader assumptions and passes271
selected source controls, the existing analytical driver and the exact public
recipe. Same-artifact outside-checkout receiving now passes the same214 bodies,
one guarded child and the exact public recipe from the frozen1040dbb wheel.
The scoped#140 contract is resolved; the next accumulated source/coverage
checkpoint and full supported/public gates retain their own acceptance.
The source implementation does not qualify broader library connectors, installed/
public platforms or complete scientific/performance equivalence.

The first executed [Pharm3D bounds comparison](rdkit_bounds_comparison.md)
receives ten analytical cases/186 exhaustive assignments and106 selected source
cases. It supports explicit pair/fit tolerance, boundary and post-fit validation
contracts, with the discovered public projection gap owned by#140. This is no
chemical-perception, flexible-search, biological or timing comparison. The
unchanged production runtime and later case/control files retain their own
source identities and full exact-head debt under#9/#23.

The accepted longer-term objective under [#103](pending_proposals/qualify_receptor_screening_studies.md)
is a reproducible prepared-receptor-to-pharmacophore-to-screening workflow,
evaluated on ERalpha and a scientifically justified second receptor. A third
party should recover inputs/plans/models/results and understand assumptions,
sensitivity, failures and useful or negative results. Neither study is complete.

1. **Restore a qualified development context after migration.** Follow
   [onboarding](onboarding.md) and [migration](machine_migration.md); preserve
   historical source/native identities and create fresh receiving evidence.
   Destination receiving passes23 scoped controls; global closure still has the
   known TopoMT/Numba gap. This does not recreate the historical fixed-source CI
   context or clear source/installed/public gates.
2. **Admit data before models/scores.** Keep #66's fixed method/exposure gates.
   #106 prioritizes BRD4, not an accepted target/cohort. Its
   [original-method review](receptor_study2_primary_method.md) supplies a
   [prospective single-source capacity plan](evidence/brd4_activity_capacity_plan_20261106.json).
   Its [executed outcome](receptor_study2_label_capacity_receiving.md) stops
   AID1805333 at32 eligible weak SIDs against50 required. Record that source stop
   before a new dated nomination; necessary capacity never proves independent groups.
   Follow-on [lineage review](receptor_study2_source_lineage_review.md) identifies
   1795677 as coupled publication evidence. The [1797292 method review](receptor_study2_third_source_method_review.md)
   leaves original units/material unresolved; resolve those before activities.
   The [PDF/PCT recovery](receptor_study2_pdf_recovery.md) now qualifies receiving
   and bounded visual review, while the original unit/material gap persists.
   The [1797167 review](receptor_study2_fourth_source_method_review.md) supports
   AlphaLisa method context and original micromolar table units, while material
   and individual-row provenance remain pending. The
   [2061300 review](receptor_study2_fifth_source_method_review.md) now supports
   FP-derived Ki in nM and parent Ki/30 min wording; material/tracer/row authority
   stays pending. The [1798835 review](receptor_study2_sixth_source_method_review.md)
   supports original BD1 TR-FRET Ki in µM while material/probe Kd/row authority
   remains pending. The [last three reviews](receptor_study2_remaining_sources_review.md)
   now complete the fixed nine-lead list. Resolve original material, controls and
   experimental/predicted provenance before activity admission; source 1805218
   has a 134-record table conflicting with its introductory prose. Draft curator
   questions are prepared, not sent. Any review of the 19 unresolved-domain
   census records is a separate declaration; prior outcomes remain intact.
   That [metadata continuation](receptor_study2_unresolved_domain_receiving.md)
   now verifies all 19 identities; domain-to-column authority stays unresolved.
3. **Qualify molecular/preparation correspondence through providers.** MolSysMT
   owns identity/scaffolds/states/formats/H/water/geometry. Receive its actual
   #323/#375/#447 contracts, with precise owning requests for uncovered needs.
   Explicit cached profiles are useful source controls, not automatic receptor
   preparation or pocket discovery. No local molecular fallback is allowed.
4. **Freeze the complete first study.** Declare source rights/exposure/labels,
   grouping/splits, receptor/preparation assumptions, required feature families,
   hypothesis choices/budgets, comparators, metrics/uncertainty and all original/
   evaluated/failure denominators before evaluation. Keep construction/tuning
   apart from the evaluation population.
5. **Execute, interpret and reproduce.** Retain original positive/negative/failed
   outcomes, unsupported families and incomplete searches. Compare against
   declared simple references and preparation sensitivity; a favorable score is
   not required. Publish only rights-qualified frozen inputs and original
   evidence through the existing validation collection.
6. **Repeat on the second admitted receptor.** Justify data quality and scientific
   contrast; don't choose a system because observed PHMT outcomes are favorable.
   Retain target-specific assumptions and test what actually generalizes.

## Consolidation and intermediate releases

Current source has native modeling/composition/curation, placed and finite rigid
screening, retrospective metrics, persistence and optional attribution. Consult
the maintained inventory for method-level coverage and limitations. Product work
continues on #6 support contracts, #41/#74 ownership debt, format fidelity and
clear public/install contracts alongside #103 science.

#95 owns proposed0.5 scope review. Actual plan/latest Release remains0.4.0.
Before freezing a new candidate, receive supported public dependencies, exact
source gates and same-file installed/public platform evidence under #9/#10/#23.
Source snapshots or narrow selected tests do not satisfy those gates. Publication
and the later suite notice require actual qualified delivery; migration publishes
no package or tag.

The two-study objective does not automatically become a0.5 requirement. Use as
many0.x releases as needed, including0.10/0.11 and later minors. The accepted
destination here is the mature pre-1.0 0.x described above; the separate 1.0
decision follows later review of agreed scope and evidence. The addon remains
deferred #58.

## Later directions: prospective, not implemented promises

| Direction | Condition before adoption |
| --- | --- |
| Measured Rust/GPU/distributed acceleration | Reference-equivalent scientific controls and representative bottleneck measurements; molecular kernels stay with MolSysMT |
| Dynamics/ensembles/MSM pharmacophores | Explicit state/occupancy/time/uncertainty contracts; molecular trajectory operations stay provider-owned |
| Peptide/covalent/water/quantum modeling | Concrete scientific use case and owning-provider readiness, not generic placeholder APIs |
| Graph/AI/generative methods and3D fingerprints | Declared data/leakage/baselines and genuine validation after classical foundations |

[Classical design catalogue](classical_workflow.md), [modeling strategies](modeling_strategies.md),
[dynamics](dynamics_and_msm.md), [specialized ideas](specialized_modeling.md) and
[AI planning](ai_and_data_science.md) retain design context. Their pseudocode,
future formats and old direct-backend sketches are not current operational APIs
or exceptions to component ownership.

## Public-library product work — 2026-11-06

The user requests both retrospective validation and new-library screening, with
powerful and friendly public-library management. The [primary-source provider
research](public_library_support_research.md) proposes discovery, activity-reference,
repurposing, natural-product and benchmark support through a common reproducible
workflow. ZINC acquisition is unavailable and current batch screening
materializes inputs; no functioning multi-provider library service is claimed.
Prioritize bounded acquisition/import, manifest replay, provider-owned molecular
collection/preparation and incremental screening before advertising a connector.
Access agreements, 2D/3D states and actual end-to-end receiving remain explicit;
provider priorities are proposals, not a frozen API or release schedule.

[#108](pending_proposals/qualify_public_library_workflow.md) now owns this product
work. The [Discussions registry](https://github.com/uibcdf/pharmacophoremt/discussions/109)
retains resource assessments and dated revisit conditions under
[local registry guidance](public_library_registry.md); it does not replace
implementation issues or scientific admission.

The maintainer now requires the [comparative workflow survey](pharmacophore_library_workflow_survey.md)
before public-API design. It documents nine ecosystems and distinguishes source
collections, prepared variants, search assets, runs and grouped results. The next
design decision must compare incremental scans and reusable indexes, with a
friendly guided journey and deep public controls. Product power and performance
need scientific/resource evidence; quality takes precedence over delivery speed.

The [architecture proposal](public_library_architecture.md) now specifies that
lifecycle, identity/invalidation, guided/expert operation parity and explicit
commit/retry behavior. [Worked native controls](public_library_contract_examples.md)
separate existing evaluator semantics from proposed streaming/journal mechanisms.
The [unshipped incremental prototype](prepared_library_reference.md) now has a
separate [saved-query recovery experiment](prepared_library_recovery.md): ordered
manifest mapping, retained attempts, immutable confirmed outcomes and linked
repeat-query runs. Their original receipt records 48 selected scientific and 45
affected administrative passes; these historical counts do not qualify a later
head. Saved replay uses no molecular/citation provider. The later real-input case
below has its own execution identity. Provider collection/snapshot contracts,
public workflow integration and reusable-index decisions retain separate
acceptance; declarations alone do not authenticate prepared molecular content
or qualify production durability. Current actions are maintained in the resumed
increment above and [checkpoint](checkpoint.md).

The [fixed three-record PubChem3D case](pubchem3d_receiving_pilot.md) now supplies
the first bounded real-data receiving/import/snapshot/screening measurement.
It retains its initial public precision-keyword failure and corrected fixed-
float64 codec attempt. All original records are accounted for; no biological
labels or broad connector support follow. The missing reusable resource-owning
collection contract is handed to [MolSysMT #624](https://github.com/uibcdf/molsysmt/issues/624).
Broader source/format coverage and the guided/expert public workflow still need
qualification before index/performance claims.

The later quantity-report correction preserves that case's earlier evidence and
verifies explicit sealed coordinate records. [Read-only saved-run inspection](reference_run_inspection.md)
adds work/attempt coverage and bounded observed ranks, without current molecular
providers or new screening. Both remain scoped development evidence, not a
managed collection or a public workflow qualification.
