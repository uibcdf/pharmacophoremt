# Decisions and active workstreams

Development resumed on 2026-11-23 in `MolI_dev@3.14` through Forgejo. The
[current checkpoint](checkpoint.md) records the next action. The earlier workspace
transition is in the [November 20 handoff](pause_and_restart_20261120.md). GitHub access remains prohibited.

The [final legacy retirement](legacy_retirement_20261120.md) removes the old clone
and reconstructible temporary source dependencies under explicit authorization.
The active workspace is `MolI_dev@3.14`.

## Pharmacophore alignment and docking — 2026-12-27

Keep correspondence, rigid feature alignment and evaluation of supplied
poses in PharmacophoreMT. BindingMT owns the search for bound configurations
and any docking use of a pharmacophore. The [design review](pharmacophore_strategy.md)
records the current handoffs and the evidence needed for annotation,
filtering and scoring.

The CDK2 crystal-guided fits establish geometric possibilities. Changing how
we sample would also change which poses a hypothesis can select. Defer the
proposed sampling change and [compare hypotheses on the same poses](pose_inspection_plan.md#comparing-hypotheses-on-fixed-cdk2-poses).
Preserve the original inputs, orders and outcomes.

## Cached MolSysViewer overlay contract — 2026-11-24

The [overlay adapter](archive/molsysviewer_cached_overlay_contract.md) hands
the public viewer one batch of cached site quantities. The viewer owns tag
admission, display-unit conversion and scene registration. Python transport
checks exercise those boundaries with the active source provider.

## Cached site selection and properties — 2026-11-24

The [site query](archive/pharmacophore_get_site_queries.md) preserves explicit
index order, repeats, negative offsets and live site and feature references.
Cached quantities retain nm and direction output uses stored vectors when
available. `get()` owns selection and requested-property checks in both modes.

## Saved rigid consensus argument control — 2026-11-24

The [rigid consensus summary](archive/rigid_consensus_summary_argument_control.md)
uses an explicit closed ArgDigest contract. Existing completion and count
checks apply in both modes, and hypothesis site references must name distinct
candidates within each layout. Summary reading retains detached evidence.

## Retrospective evaluator option forwarding — 2026-11-24

The [retrospective run](archive/retrospective_evaluator_option_forwarding.md)
uses its definition-owned contract with the existing digesters for its own
parameters. Evaluator-specific options are forwarded unchanged. Native
admission and the established metric and failure rules still apply.

## Leave-one-out argument controls — 2026-11-24

The [leave-one-out validator](archive/leave_one_out_argument_controls.md)
owns the constructor's closed signature and the run's input and boolean checks.
The factory may supply a native evaluator subclass with its own options.
Each round delegates those options intact and reads its native status.

## Retrospective validator constructor argument control — 2026-11-24

The [constructor](archive/retrospective_validator_argument_control.md) explicitly
admits `skip_digestion=False` through the existing definition-owned contract.
The constructor keeps the native evaluator and scoring checks. The run-time
control and evaluator option forwarding retain their own calling convention.

## Detached screening-result argument controls — 2026-11-23

The [detached batch operations](archive/batch_result_argument_controls.md) use
their closed definition-owned contracts and expose keyword-only
`skip_digestion=False`. The body retains scientific admission, including
unavailability, native failures and paired scoring. Each arm summary admits
its arguments independently of the comparison control.

## Prepared screening restart diagnostics — 2026-11-23

The saved store owns exact query, canonical context and manifest checks. It
reports the first mismatched binding through the existing companion diagnostic,
shared by the two writer routes. File access errors retain their causes.
See [Forgejo #142](https://git.uibcdf.org/MolI/pharmacophoremt/issues/142)
and the [archived evidence](archive/prepared_run_binding_diagnostics.md).
The [linked-run exercise](archive/prepared_linked_run_after_software_change.md)
keeps the original evidence available under the saved reader and uses the
existing `parent_run_id` for fresh results in both writer routes.
The [comparison exercise](archive/prepared_linked_run_comparison.md) keeps
each producer context and completion separately visible, with paired metrics
on the common scored originals under the existing comparison contract.
The [saved-run argument controls](archive/saved_run_argument_controls.md) add
explicit keyword-only `skip_digestion=False`; comparison retains separate
ordinary argument admission in each arm summary.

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

## Alignment and shared index receiving complete — 2026-11-14 local date

[#218/#219](alignment_argument_controls.md) receive 7025b7d through identical
serial [154/193/226-case source/owned groups](evidence/alignment_argument_controls_20261114.json):
573 distinct cases including 91 new controls, 245 payloads/190 equal bodies,
171/172/172 target-only modules in the respective groups and actual SDK retirement for accepted groups.
Strict owned docs and relevant governance/Ruff pass. Mapping/anchor guards and
safe unsigned conversion preserve default child admission and scientific bodies.
Original failed/interrupted attempts, staging uncertainty and prior evidence
retain separate identities. Next public selection audit is #220-owned; broader
#6 and supported/public/source qualification stay separate.

## Correspondence receiving complete — 2026-11-14 local date

[#217](correspondence_argument_controls.md) receives d2facf4 through identical
serial [194/266-case source/owned groups](evidence/correspondence_argument_controls_20261114.json):
460 distinct cases including 65 new controls, 245 payloads/190 equal bodies,
171/172/172 target-only modules in the respective groups, actual SDK retirement and strict owned docs.
All 27 affected distribution controls and relevant governance/Ruff checks pass.
One local skip control and mandatory native budget guard preserve bounded
scientific enumeration and independent query admission. Original snapshots,
failed attempts and prior unchanged-tool evidence keep their identities. Next
audit public alignment; broader #6 and complete supported/public gates stay open.

## Prepared-conformer receiving complete — 2026-11-14 local date

[#216](conformer_argument_controls.md) receives f39c715 through the same serial
[165/307-case source/owned groups](evidence/conformer_argument_controls_20261114.json):
472 distinct cases including 74 new controls, 244 payloads/189 equal bodies,
171 target-only modules, actual SDK retirement per group and strict owned docs.
Independent controls and one native policy guard retain frame/state/failure/score
accounting. Original snapshots and prior unchanged-tool evidence remain distinct.
Next audit public correspondence/budget guards under partial #6.

## Rigid-search receiving complete — 2026-11-14 local date

[#215](rigid_argument_controls.md) receives 72490a6 with the same
[398 selected source/owned cases](evidence/rigid_argument_controls_20261114.json),
61 new controls, 244 payloads/189 equal bodies, 171 target-only modules, actual
SDK retirement and strict owned docs. Native bodies/budgets/checked-seeded meaning
and independent children retain their contracts. Original failures/snapshots and
prior unchanged-tool evidence stay distinct. Next audit ConformerScreening with
frame/failure/score accounting retained. Broader #6 and qualification stay open.

## Placed-pose receiving complete — 2026-11-14 local date

[#214](pose_argument_controls.md) receives 00b21a8 with the same
[355 selected source/owned cases](evidence/pose_argument_controls_20261114.json),
60 new controls, 244 payloads/189 equal bodies, 172 target-only modules, actual
SDK retirement and strict owned docs. The three public controls remain local;
reader admission uses the provider's declared dependency ordering. Native
scientific bodies, nm/pm meaning, active attribution and child admission retain
their contracts. Next audit RigidPoseSearch explicit controls. Broader #6 and
full-source/installed/public/biological/scale gates remain separate.

## Placed-pose argument controls — 2026-11-14 local date

[#214](pose_argument_controls.md) adopts three operation-local controls without
changing scientific bodies or forwarding bypass. A shared digester dependency
orders the control before reader acquisition, and forwarded domains exclude it.
All 60 new controls and the wider 355-case source selection pass; exact owned
receiving and strict docs are pending. Preserve original red/prototype outputs
and partial #6. No new tag,
public artifact, remote matrix or stopped measurement is selected.

## Screening-run receiving complete — 2026-11-14 local date

[#213](screening_run_argument_controls.md) receives 3050a78 with the
[same 230 selected source/owned cases](evidence/screening_run_controls_20261114.json),
244 payloads/189 equal bodies, 171 owned-target-only modules, actual SDK support
retirement and strict owned docs. Original 19 failures/33 preservation passes
remain recorded. Next audit native PoseEvaluator constructor/evaluate/run explicit
controls, preserving scientific guards and native batch ownership. #6 remains
partial; later-head full CI/public qualification and stopped measurements stay
separate. No source tag or publisher is selected.

## Screening-run admission selected — 2026-11-14 local date

[#213](screening_run_argument_controls.md) uses public ArgDigest pipeline-only
processing for the facade-owned boolean; raw native options retain their owner's
post-reset admission. Keep the positional control and original execution body.
The 52 new controls and wider 230-case source selection pass (19 original
failures/33 preservation passes).
Exact owned receiving and strict docs follow. Broader #6 and full
source/installed/public acceptance stay separate; no new tag or publisher.

## Cached screening export receiving complete — 2026-11-14 local date

[#211/#212](screening_export_argument_controls.md) close their bounded source/
owned scope at 9fe608a. [Receiving](evidence/screening_export_controls_20261114.json)
passes 370 identical selected cases per source/owned context, 41 minimum-Pandas
cases, exact 243-payload/188-body verification, actual SDK staging/retirement and
strict owned docs. Keep original red runs, controlled native/provider limits
and broader partial #6 visible. Review `run()` cache-reset/evaluation admission
next; do not infer a new source/tag/package or scientific scale qualification.

## Cached screening export admission — 2026-11-14 local date

[#211/#212](screening_export_argument_controls.md) implement two explicit public
controls and the host-owned skip diagnostic correction under partial #6. Preserve
the original formatting/export bodies, backend destination validation, cached
evidence and subclass delegation. Source 41/370 selected tests, 163 administrative
controls and Ruff pass; exact committed owned receiving and strict docs are next.
This is the first bounded slice toward 0.7.0. No tag, remote matrix, publisher or
stopped measurement is requested. `run()` admission remains separately designed.

## 0.6.0 source-only milestone delivered — 2026-11-14 local date

[Delivery](evidence/release_060_tag_delivery_20261114.json) receives annotated
0.6.0 object 529fb2d at the qualified 327dcbb source, bound original receipt and
successful actual-tag policy 43619324161. [Suite notice #198](https://github.com/uibcdf/molsyssuite/issues/198)
is delivered; central adoption remains separately owned. No package, Release,
hosted-doc publisher or scientific matrix is requested. The next candidate slice
is the remaining prepared-native facade argument adoption under #6, first cached
VirtualScreening table/CSV methods. Broader #108/provider/installed/public and
biological/human/scale work stays separate; #148/#165 remain stopped.

## Final 0.6.0 source review complete — 2026-11-14 local date

[Native receiving](evidence/source_060_final_review_qualification_20261114.json)
accepts 327dcbb at existing scheduled 43607484734: all eight cells pass 3,703 cases
with zero skips and 128 qualified XML paths; reporting 3/18/9/163 and both policy
and publication controls pass. No scientific
matrix request or rerun is made. [Preparation](evidence/release_060_final_preparation_20261114.json)
receives coherent scope/migration, strict docs and a private canonical 0.6.0
version/reader/CLI probe. The [proposed source-only cut](release_0_6_0_source_cut.md)
fixes the tested target; actual version/route selection and tag delivery remain
separate under #95. #206 is resolved; #210/MolSysMT#749 remain deferred. No public
artifact, complete installed/public qualification, biological/human/scale claim
or stopped #148/#165 execution follows.

## Pandas ownership resolved — 2026-11-13 local date

[#206](archive/pandas_dependency_ownership.md) receives the exact d4550f8
development wheel with direct hard Pandas ownership. [Receiving](evidence/pandas_ownership_receiving_20261113.json)
checks 242 payloads/187 source-equal bodies after the same 95-case selection with
public Pandas 2.3.3 and 3.1.1 outside the checkout. Source minimum and 163
administrative controls also pass. No scientific/API/pin/shared-prefix change,
full installed/public qualification or 0.6.0 candidate decision follows.
Next complete #95's candidate review and one deliberate #9/#23 checkpoint;
#210/MolSysMT#749 remain deferred, and stopped #148/#165 remain stopped.

## Direct Pandas ownership — 2026-11-13 local date

[#206](archive/pandas_dependency_ownership.md) implements the required
`pandas>=2.3.3` boundary across package/Conda/DepDigest/profile declarations.
Source minimum receiving passes 95 tests; 163 administrative controls and
declared-route preflight pass. Exact owned-wheel receiving with public 2.3.3
and 3.1.1 is next. This third-party provider is outside the central member
graph. Existing APIs, science, controlled pins and public artifacts retain
their identities; the bounded ownership issue remains active for receiving.

## Deferred tabular-engine study — 2026-11-13 local date

[#210](pending_proposals/evaluate_tabular_backends.md) retains a future
Pandas/alternative comparison for PHMT result analysis, cross-linked with the
provider-owned native-table study [MolSysMT #749](https://github.com/uibcdf/molsysmt/issues/749).
No backend or migration is selected; preserving existing Pandas behavior and
measuring representative bounded workflows precede any implementation decision.
This study is independent of current #206 and the 0.6.0 candidate gates.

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

## Symmetric comparison and compatibility received — 2026-11-13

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

## Explicit symmetric comparison contract and source evidence — 2026-11-13

[#205](symmetric_model_comparison.md) adds the reusable report tool and explicit
scalar method, retaining the old default/loop. Positive Point/Sphere overlap has
finite quotas, original-index maps, declared numerical policy and actual optional
attribution. [Source proof](evidence/symmetric_model_comparison_source_20261113.json)
passes237 cases (56new), all1296 independently enumerated two-site workloads,
six guide blocks and13 quality operations. Original first-attempt oracle mistakes
remain recorded. Next freeze and receive the exact-owned/public-provider routes,
then consolidate0.6 scope/qualification and#108's public workflow. Broader#6/full
supported/public/scientific/scale and stopped#148/#165 stay separate.

## Cached inspection received; symmetric comparison remains open — 2026-11-13 local date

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

## Cached inspection and ordered comparison scope — 2026-11-12 local date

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

## Cached curation receiving and oracle correction — 2026-11-12 local date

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

## Cached curation public contract — 2026-11-12 local date

[#203](curation_argument_controls.md) receives explicit selection/copy/extraction/
merge controls and five defining closed contracts, preserving every scientific
function body and nested public admission. [Source evidence](evidence/curation_argument_controls_source_20261112.json)
passes319 cases (56 new), six nm/pm public recipe blocks and13 quality operations,
including strict docs and 27 distribution controls. Initial failed/harness/resource
and inherited-receptor attempts remain retained; final source pytest uses public
Pytest Receptor1.2.2. The150-callable inventory has36 explicit controls/120 plans.
Next freeze and receive the exact owned artifact/public providers. Broader#6,
full supported source/installed/public and stopped#148/#165 stay independent.

## Interaction/public controls received — 2026-11-12

The [#200/#201 receipt](evidence/interaction_argument_controls_20261112.json)
receives267 cases per source/owned context,51 actual public-ArgDigest controls
per context, public PUW 0.28.1,24 guide blocks and240 payloads/185 equal runtime
bodies. #201 separates newly executed versus historical PHMT producers while
preserving exact other metadata and source inputs. First failure and intermediate
oracle attempts remain explicit. Continue object/curation controls under#6;
broader API/public/scientific qualification stays partial and separately owned.

## Native interaction argument adoption — 2026-11-12

[#200's contract](interaction_query_argument_controls.md) adds three explicit
public controls and known canonical internal True calls, preserving existing
native checks and scientific bodies. [Source receiving](evidence/interaction_argument_controls_source_20261112.json)
passes267 cases, nm/pm public recipes and strict docs. Exact-owned/public-provider
receiving is next; broad public/object adoption remains#6 work. No source-data,
molecular provider, scientific algorithm or performance claim changes.

## Reference controls and real installed staging received — 2026-11-12

[#198](reference_query_argument_controls.md) and
[#199](installed_snapshot_test_support.md) are received in their bounded scopes:
272 cases per source/owned context,37 public-ArgDigest controls per context,
public PUW 0.28.1, twelve recipe blocks and162 distribution controls. The
[receipt](evidence/reference_argument_controls_20261112.json) preserves the first
artifact's real missing-data failure and corrected source/wheel identities.
No runtime body changes in the staging correction or provider workarounds occur.
Continue public interaction/composition controls under#6 using the accepted
public/internal rule, without claiming complete migration from this slice.

## Public argument control rule and reference constructors — 2026-11-12

Liliana requires ArgDigest plus an explicit skip control on public callable APIs;
internal helpers may avoid repeated digestion of established canonical inputs.
`AGENTS.md` records the action. [#198](reference_query_argument_controls.md) receives
the bounded reference-construction slice with272 source cases and nm/pm public
examples; exact-owned receiving remains the immediate next action. The current
public reexport inventory distinguishes direct observations from effective
delegation and complete adoption. #6 remains partial; no wholesale private-loop
decoration, molecular implementation or performance claim is selected.

## Native interface consumer handoff — 2026-11-12 local date

The [H0/H1 contract](binding_interface_native_handoff.md) and frozen authored
inputs now deliver the small consumer case offered to BindingMT#112. Native
MolSysMT observation scope/custody and PHMT hypothesis semantics stay in their
owners. [Measured source receiving](evidence/binding_interface_native_handoff_20261112.json)
passes117 scoped cases, nm/pm production/receiving and two cold saved readers;
all initial controller/resource failures remain recorded. Actual BindingMT
integration/adoption remains unexecuted, and no runtime/shared schema changes.

Return next to the remaining #6/#108 public workflow/API acceptance. Supplied
inputs are ready for BindingMT's later I0/H/I1 tests; no new PISA, provider run,
benchmark, environment update, source matrix or release is selected. Broader
MolSysMT#624, scientific/human/scale, installed/public and stopped#148/#165 keep
their original owners and gates.

## Retained-query screening workflow — 2026-11-12 UTC

[#108's bounded journey](prepared_feature_screening_journey.md) connects current
native feature reconstruction/query construction with prepared fixed-frame
screening, stop/resume and independent saved export. Four original work positions
remain three molecules; candidate recognition still executes. Fourteen nm/pm
blocks, four cold Python/CLI readers and 39 existing scoped tests pass. No runtime
API/provider change, full cached evaluator or broad scientific qualification is
claimed. Next prepare the promised BindingMT H0/H1 native input/expectation
handoff; broader#6/#108, provider#624 and stopped#148/#165 retain their scope.

## Corrected controlled-source gate complete — 2026-11-11 UTC

The [terminal native receipt](evidence/source_060_recovery_checkpoint_qualification_20261111.json)
accepts frozen c5e952c with all eight supported source cells at3420passes/0skips,
48retained warnings/127qualified XML paths each, reporting3/18/9/161 and both
control workflows successful. Single-source acquisition and installed-context
verification execute in every cell; no controlled fork deprecation is observed.
[#192](archive/interruption_process_isolation.md) and
[#197](archive/duplicate_ci_molsysmt_acquisition.md) are resolved/archived in their
declared scopes. The old source remains terminal failure; earlier pending/partial
receipts are not rewritten and later documentary heads retain separate debt.

Next inspect remaining #6 support boundaries and #108 workflow acceptance for the
next implementation slice. Provider#624 remains open/unreceived; full supported
installed/public, biological/human/scale and stopped #148/#165 remain separate.
No version/tag/public artifact or hosted-docs publisher is selected. Earlier
dated next actions below describe their original stage.

## Real-source feature lifecycle and failed-source recovery — 2026-11-11 UTC

The [#108 real-input continuation](prepared_library_feature_archive.md) receives
sixteen source/reused-owned nm/pm public blocks and four cold readers over the
same three PubChem snapshots. Original maps/geometry/references, evaluated-empty
coverage, duplicate identity and pinned/rebased generations survive; no fitting,
score, benchmark or new extraction during saved reuse is run. Runtime stays equal
to owned7192041; full public/collection/human/biological/scale gates stay separate.

Frozen4766946's macOS/Python3.11 cell fails acquisition before science. Its second
identical MolSysMT clone is removed under [#197](ci_molsysmt_acquisition.md), with
all other workflow structure/pins/SDK/science unchanged and mandatory verification
retained. Nine route controls/ten quality checks pass; current guide equality and
3,420 collected cases/127 expected paths prepare a [corrected source checkpoint](source_0_6_0_acquisition_recovery.md).
Published c5e952c now has [independent attempt1 receiving](evidence/source_060_recovery_pending_20261111.json):
source43109007084 has reporting success/eight running scientific cells;
policy43109015680 and publication-controls43109024769 pass required native steps.
No corrected scientific cell/full source gate is accepted by this metadata receipt.
The [later five-cell receipt](evidence/source_060_recovery_partial_20261111.json)
receives3420passes/0skips/48warnings/127qualified XML paths each and reporting
3/18/9/161. Seven native scientific jobs succeed at23:01UTC, with macOS/Python3.11
still running; the two additional3.12 cells remain unqualified by that receipt.
Original43084105668 is terminal failure. The [extended scope review](release_0_6_0_scope_review.md)
receives static additive-signature checks and strict source/reused-owned docs,
preserving the original endpoint and historical release notes.
Do not accept the older matrix, close#192/#197 or duplicate original jobs. Later
documentation heads retain separate debt. No tag or package/public documentation
publisher is selected. #148/#165 remain stopped.

## Explicit feature argument controls — #6 (2026-11-11 UTC)

The maintainer resumed development after discussion. The
[two-control contract](feature_argument_controls.md) extends existing signatures
additively, retains ordinary normalization and native/profile checks, and changes
no molecular or wire owner. [Source/exact-owned receiving](evidence/feature_argument_controls_20261111.json)
passes535 distinct cases and31 actual public-ArgDigest 0.17.1 controls per context,
sixteen nm/pm guide blocks, strict docs and ten quality checks. All238 payloads,
183 source-equal runtime bodies and175 target-only modules verify; first failures
remain original. Broader #6 and all separate
source/platform/public/scientific gates remain open as appropriate.

Original [4766946 receiving](evidence/source_060_resume_20261111.json) now verifies
three scientific cells,3,388 passes/127 qualified paths each, reporting and both
control workflows. Five source cells remain unreceived; #192 stays active and
this later API source has separate full-source coverage debt.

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

Handoff reviewed 2026-11-07 UTC. Use the [checkpoint](checkpoint.md) for current
actions and [roadmap](roadmap.md) for order. Owning contracts/issues and original
evidence retain finer-grained authority than this orientation page.

## Decisions to retain

| Decision | Reason and consequence | Authority |
| --- | --- | --- |
| General molecular tools stay in MolSysMT | Chemistry/formats/preparation/geometry must serve other consumers; request missing tools in their owner | [Suite map](../MOLSYSSUITE_GUIDE.md#component-responsibility-map), [capabilities](capability_inventory.md) |
| Explicit native methods replace defective legacy automation | Prepared inputs and chosen rigid/aligned/cached methods prevent hidden scientific substitutions | [Ligand transition](ligand_based_workflow.md), #18; [structure workflow](structure_based_workflow.md), #44 |
| Hypotheses and completeness remain inspectable | Preserve alternatives, omissions, finite budgets and failures instead of silently switching methods | [Generation](public_receptor_generation.md), [semantics](native_constraint_semantics.md) |
| Cache consistency is not authenticated provenance | State/frame/unit/selection checks cannot prove the cache came from its claimed source | [Provenance](native_provenance_persistence.md), #89 |
| Separate analytical, preparation, biological and performance evidence | Correct geometry or a successful build cannot establish predictive power | [Collection](validation_collection.md), [audit](audit_20261104.md), [addendum](audit_20261104_review.md) |
| No mandatory favorable EF/AUC/LOO outcome | Scientific quality comes from declared labels, comparators, leakage controls, uncertainty and honest negative/inconclusive results | [Two-study objective](pending_proposals/qualify_receptor_screening_studies.md), #103 |
| The active destination is a mature pre-1.0 0.x | Liliana accepts seven capability milestones and as many useful intermediate versions as needed (2026-11-07). The final minor may be0.23,0.40 or another0.x; versions group delivered work, and the1.0 decision is separate and later | [Accepted staircase](roadmap.md#accepted-destination-a-mature-pre-10-0x), [readiness](release_0_5_0_readiness.md), #95 |
| Every implementation increment leaves a usable developer-guide checkpoint | Liliana requires actual implementation/evidence/limits and the next concrete action to remain recoverable from devguide. Update the owning contract/workstream with changed facts and preserve historical measurements; a plan or narrow green check is not completion evidence | Maintainer instruction2026-11-07, [checkpoint](checkpoint.md), [local instructions](../AGENTS.md) |
| Each intermediate release solves a usable public task | Guided use, detailed public composition, documentation and checked installation grow together. Integrate, simplify or retire prototypes after their decision evidence is sufficient; validation and product work proceed in parallel | [Milestone acceptance](roadmap.md#accepted-destination-a-mature-pre-10-0x), #108/#95 |
| Addon work is deferred | Source/payload code exists; live-browser qualification remains separate | #58, [viewer planning](visualization_strategies.md) |
| Principal-maintainer delivery uses direct commit/push and deliberate CI checkpoints | Liliana explicitly authorizes this route and requests `[skip ci]` for routine/small commits (2026-11-06); batch pushes and retain scope-appropriate local checks, with pending exact-head evidence under #9 | [Local instructions](../AGENTS.md#principal-maintainer-delivery-instructions), [checkpoint policy](../MOLSYSSUITE_GUIDE.md#direct-pushes-and-validation-checkpoints), #9 |
| Controlled source is distinct from public delivery | A passing subset/provider source cannot qualify a public package or full installed/platform matrix | [Public receiving](public_dependency_receiving.md), #10/#23/#95 |

## Current workstreams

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

2026-11-10: [#175 pmapper analytical controls](pmapper_analytical_controls.md)
receive eight fixed point cases and six cache/RNG observations identically from
source and unchanged owned214. Same-bin impossibility, cross-bin feasibility,
reflection and duplicate occurrence controls separate scientific stages. One
mutable-cache invalidation defect is reproduced through two public mutation
routes; `cache_equivalence_passed=false` stays separate from expected-observation
agreement. All 159 runtime bodies, 214 installed payloads, 4,593 provider Python
files and 146 loaded PHMT module origins verify. Complete actual attribution,
original startup refusals and unchanged bodies are archived. The public case and
canonical Discussion follow-up are received. No runtime/index/dependency or
performance/biological qualification follows; the upstream draft is internal.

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

2026-11-09: [#163 supported Pharmer profile](pharmer_interoperability.md) adds
warn/raise/ignore, detached reports and persisted loss audit, while retaining
#162 omission and correcting inactive vectors. Source141selected cases pass
(48new/93existing);35original red guards are preserved. Actual public donor
evaluation confirms off/on behavior. The same141original bodies, three ordinary profiles and complete P1driver also
pass from exact b4b062a owned wheel198:214payload/159runtime files,12fixtures and
155loaded runtime origins verify. The bounded bridge resolves; external engine
qualification remains separate.

2026-11-09: [#162 enabled-point import](pharmer_interoperability.md) now omits
disabled points before parsing, defaults missing flags to true and rejects other
types with the existing catalog diagnostic. Filtered-only metadata records dense
site/original-point mapping; native persistence preserves it. All34 selected source
cases pass,22new/12P1, and two ordinary profiles retain exact native JSON bytes.
The unchanged example has ten enabled of19original points; legacy count assertions
are corrected. Original red/unit-control identities and the full-attachment
resource gate stay separate. The same34original cases, two ordinary
profiles and complete P1driver pass from exact0407e20 owned wheel196, with211
verified payload files, nine fixtures and152loaded runtime origins. The bounded
source/installed bridge resolves. The supported scientific import/admission profile is received separately under#163; no external engine
execution or general field-equivalence claim follows.

2026-11-09: [#161 P1 preparation](pharmer_p1_comparison.md) freezes an exact
three-site query, two proper-motion/permutation positives and a provably
impossible stretch. All29 final selected source cases pass,12new/17existing,
including enabled/disabled attribution; the driver retains three correct answers
and actual nine-item/22-use attribution. The original legacy-scope memory refusal,
private whole-file native hashing failure and extra-metadata comparison error
remain recorded. Recovery preserves frozen inputs, runtime and budgets; actual
current provider metadata is pinned separately. The same
29 original cases and complete driver pass around owned wheel192; 152 loaded
runtime origins and eight fixture files verify. The initial stale Sabueso finder
refusal and current provider mappings retain separate identities. Preparation#161
resolves; actual Pharmer perception/search
is unexecuted and separately gated. Public disabled-point loss is recorded in
[#162](archive/pharmer_disabled_points.md), outside P1's enabled subset.

2026-11-09: [#160 numerical candidate admission](pair_distance_pruning.md)
corrects PHMT's pair filter conservatively without changing final matching or
physical radii. All116 selected source cases pass,12ordinary outputs/counters
remain identical, and the original public ion body fails with the old module
and passes with the corrected one. Source evidence preserves the explicit
DATA512/AS1GiB/observed-group-RSS512 local profile and prior mapping failures;
this does not qualify#148. The same116bodies pass from exact65991c3 owned
wheel192; the [installed receipt](evidence/pruning_slack_installed_20261109.json)
retains the original post-suite path-comparison failure and successful separate
metadata/origin/native postcheck. Twelve ordinary outputs remain equal;211payload
files and150loaded runtime origins verify. The bounded#160bridge resolves.

2026-11-09: [Pharmer query/pruning review](pharmer_query_pruning_review.md)
authenticates24official standalone r95files and retains12unexecuted comparator
cases. Query meaning, candidate filtering, final acceptance, scoring, numerical
representation and limits remain distinct. Three stdlib/Fraction controls confirm
PHMT's literal site/pair allowance mismatch under#160. The original study leaves
public/native reproduction/correction/guard/installed receiving pending; the
subsequent correction above has separate evidence. Canonical
Discussion#131 publication is separately recorded in#128. No competitor,
molecular, benchmark, index/adapter or dependency-adoption result follows.

2026-11-09: [#159 complete inspection journey](archive/document_saved_inspection_journey.md)
executes public progress/status/detail together in one snapshot.40distinct
parameter cases pass from source and the unchanged owned188reader,80accepted
executions with five unchanged files and30original full details per context.
Eight accepted fresh commands include the expected two ambiguous-key refusals;
explicit equals values retain opaque/zero-match identities. Strict docs/Ruff pass.
No runtime/API/dependency change or new wheel is introduced. The initial private
SDK-checker dependency-admission failure is preserved; only failed installed
receiving repeats using the existing QA route. MolSysSuite#176 receives the
nonblocking tool improvement. Full supported/biological/scale gates remain open.

2026-11-10: [#174 pmapper review](pmapper_signature_review.md) verifies ten
original1.1.3source files at2f77e648 and adds canonical Discussion176with an
independent exact record/index readback. Binned graph/hash matching, first result,
chirality, mutable cache and lossy persistence are separate from PHMT physical
geometry and original source identity. No tool execution/adoption occurs here;
#175declares a separately frozen analytical experiment before import.

2026-11-10: [#173 reader distribution identity](reader_distribution_version.md)
adds lazy ledger-free `--version`, with139selected source cases passing. Only
explicit version requests read metadata; scientific imports, existing API/output
and provider floors remain unchanged. Thirteen ordinary byte controls, strict
docs and25distribution/local checks pass. The
[installed receipt](evidence/reader_version_installed_20261110.json) receives
the same139bodies from bc084f9 / owned214with159guarded children,24historical
commands and214payload/159runtime identities verified. The actual version
response agrees with its wheel. This resolves the bounded CLI bridge. Installed metadata is not source/body
or capability qualification.

2026-11-10: [#172 inspection exercise](saved_inspection_usability.md) delivers
public synthetic setup, participant/facilitator sheets and unfilled observations.
The [receipt](evidence/saved_inspection_exercise_20261110.json) receives identical
40960-byte source/owned208fixtures, ten documented commands and one expert body
per context, plus corrected-key CLI recovery,26guarded children and strict docs.
No new runtime/provider/artifact or human-usability acceptance follows. Actual
representative participants remain a separately open#108gate.

2026-11-09: [complete source receiving](numerical_reader_ci_checkpoint.md#complete-source-receiving--2026-11-09-utc)
accepts exact af408e7 / source42656135375:2693passes/zero reported skips/46warnings
and108qualified XML paths in all eight Linux/macOS Python3.11–3.14 cells. The
[terminal receipt](evidence/numerical_reader_ci_terminal_20261109.json) combines
seven original attempt1 executions and one recovered attempt2 macOS3.11 cell;
original failure/cancellation and reissued inventory identities stay distinct.
Frozen policy/publication controls pass at the same candidate. This updates the
full-source gate only; later#170/#171/current head and complete public/installed,
human/scientific/performance/release acceptance remain separate.

2026-11-09: [#171complete discovery and inspection](archive/document_source_discovery_journey.md)
composes public source inventory, source/status count and original detail in one
snapshot. All216declared recipe parameter cases pass per source/unchanged-owned208
context, with42full original details per context. The
[receipt](evidence/source_discovery_journey_20261109.json) receives432executions,
all159runtime/214payload identities, original blocks, strict docs and local
reporting/archive checks. Empty/missing sources and repeated/pending/zero states
retain their original distinctions. No new runtime/API/wheel or human-usability
qualification follows. Nonblocking compact runner-acquisition hint feedback is
owned by [GH Run Receptor#82](https://github.com/uibcdf/gh-run-receptor/issues/82).

2026-11-09: [#170 source inventory](saved_source_inventory.md) exposes exact
original source labels/first ordinals/all-declared-work counts in public API and
CLI. The source134cases (14new/120existing), thirteen ordinary byte controls and
strict docs pass. The same134bodies pass from adbecee / owned208with157guarded
children,24historical documented commands and214payload/159runtime identities
verified. The [installed receipt](evidence/source_inventory_installed_20261109.json)
resolves this bounded bridge;#171composition is received above. Full-file
admission and SQLite grouping costs remain explicit; no chemical equivalence,
source connector, index, performance or scientific claim follows.

2026-11-09: the [seven-cell source receipt](evidence/numerical_reader_ci_seven_cells_20261109.json)
qualifies all seven original full commands/interpreter architectures and108XML
paths per cell, with2693passes/zero reported skips/46warnings. It binds reused
attempt2inventory IDs to original attempt1execution timestamps. Reporting
3/18/8/160counts and nine Git af408e7configuration identities verify. The eighth
actual execution and full-source gate remain pending; later#170/#171are separate.

2026-11-09: af408e7 source42656135375/attempt1 ends failure: seven cells execute
2693passing cases/46warnings; macOS3.11 is cancelled with no runner/steps and
native acquisition/capacity annotations. A separately declared job-specific
recovery uses the same SHA/ref; attempt2 acquires a runner. Earlier seven
executions retain their timestamps/attempt1 evidence even though GitHub's latest
inventory reissues job IDs. Full qualification awaits the eighth actual command,
108path coverage and native terminal readback. No automatic repeat on capacity
failure; original failures and full27c1178 acceptance remain intact.

2026-11-09: [accumulated source audit](numerical_reader_ci_checkpoint.md) freezes
1f6dfb0after34commits with seven unchanged inputs/guide heads. Source reporting
fails the real three-module Conda declaration omission#168; ordinary cancellation
is ineffective under `always()`, motivating#169and one owned force-cancel. Both
administrative gates succeed at the original head, while the source gate stays
unqualified. Local160administrative/eight route controls pass after the respective
corrections and final local distribution/preflight checks pass. The
[receipt](evidence/numerical_reader_ci_recovery_20261109.json) resolves the narrow
fixes. Corrected af408e7/source42656135375/attempt1 has reporting and both
administrative gates successful while scientific cells remain pending; the
[initial receipt](evidence/numerical_reader_ci_corrected_initial_20261109.json)
accepts no full-source/scientific count or coverage yet. Preserve and inspect
these handles without redispatch. Shared cancellation-scenario
support is handed to MolSysSuite#177 without a local evaluator fork.

2026-11-09: [#167 source-specific recipe](archive/document_source_inspection_journey.md)
executes the complete single-view count/prefix/detail journey through existing
public tools. All 96 declared parameter cases pass in both source and unchanged
owned203 contexts; 26 full original details are checked per context. Strict docs
pass. The [executed receipt](evidence/source_inspection_journey_20261109.json)
resolves this composition, with all159runtime/214wheel payload identities and
the original recipe/commands unchanged. No runtime/API/wheel/provider change or
new unit-test count is credited.

2026-11-09: [#166 exact source selection](saved_work_selection.md#exact-source-selection--166-2026-11-09)
adds source/status intersections on original work mappings through the owned
reader and CLI. The same120selected source/owned203 installed cases and eight unchanged
original command outputs pass. The [installed receipt](evidence/work_source_selection_installed_20261109.json)
retains 131 guarded children, 16 documented commands on four historical files
and all214wheel payload/159runtime identities. The bounded bridge resolves. Provider collections
remain MolSysMT#624-owned; neither a connector nor scale qualification follows.

2026-11-08: [#158 saved-work status selection](archive/select_saved_work_status.md)
adds a public metadata-only iterator filter and independent command. Four exact
statuses preserve original manifest positions, pending drafts and valid-zero
distinctions. Source99bodies (14new/85original), four unchanged ordinary outputs,
strict docs and local governance pass. The same99bodies pass from exact153ea50
owned installed receiving, with93guarded children/eight documented commands on
four unchanged historical files. The bounded bridge resolves. No collection,
scoring, molecular acquisition or performance claim
follows; filtered offsets belong to one verified snapshot.

2026-11-08: [CDPKit lifecycle study](cdpkit_library_update_review.md) authenticates
ten source blobs at v1.3.0/a8c7985 and refines earlier update/duplicate uncertainty.
Nine unexecuted cases distinguish provider collection policy from PHMT feature/
search-asset compatibility. This is documentary/source receiving under#128, not
an engine adoption, runtime/collection implementation or scientific benchmark.
Reporting/index/link and source-integrity checks pass; canonical publication
readback is separately owned by#128. The original outdated #140 report link is
corrected without changing its archived evidence.

2026-11-08: [#157 single-work detail](archive/inspect_saved_work_item.md)
adds the public exact-key reader and command. Confirmed match/zero/failure and
pending work retain original evidence/status/attempt meanings; drafts stay hidden.
The final85source case scope includes16new and69original controls. Strict docs/
local governance pass. The same85 bodies pass from exact3e45a58 owned installed
receiving;72guarded children and eight documented commands preserve four original
historical files. The bounded bridge resolves. No molecular,
scale, biological or full public delivery claim follows.

2026-11-08: [#156 bounded work inspection](archive/inspect_declared_work_cli.md)
exposes original manifest mappings, including unconfirmed work, through a
paginated independent command. Source69 selected controls, strict full docs and
local governance pass. The same69 original bodies also pass from the exact
5d77c9c owned wheel;59guarded children and eight documented commands on four
unchanged historical databases verify. The bounded installed bridge resolves.
Complete verification and original reader/ranking/export behavior stay intact;
no molecular calculation, new acquisition route or scale claim follows.

2026-11-08: [#155 BEDROC precision](archive/bedroc_small_alpha.md) corrects
underflow for valid tiny alpha using the existing ROC-AUC limit. Six original
failures/23 passes become 179 selected numerical/saved-analysis passes; 138
ordinary outputs and the original exponential AST remain unchanged. Strict
documentation passes. The same 179 bodies/138 exact ordinary values also pass
from the owned 0.4.0+181.gc8c4dfd wheel outside checkout, with runtime/fixture/
provider identities verified. The bounded bridge resolves; no molecular,
biological, supported public-platform or performance claim follows.

2026-11-08: [serial acquisition terminal receiving](feature_reuse_measurement.md#serial-acquisition-limit-received-2026-11-08-utc)
at b1139d0/run42494894038 verifies actual manager identity/effective1/1settings,
but extraction still fails within the unchanged memory/task envelope. No native
case executes. Stop the exhausted profiles and hand the measured limit to the
environment/resource owners; independent product work remains active.

2026-11-08: [serial acquisition](feature_reuse_measurement.md#serial-acquisition-prepared-2026-11-08-utc)
is prepared through the same SDK, with effective extraction/download settings
of one and early official-manager identity checks.46focused cases/21admission
guards and a real config-only consumer probe pass; actual transaction/native
receiving remains pending. Resource budgets, pins and original failures remain.

2026-11-08: [#153 fixture lifetimes](archive/administrative_sqlite_lifetimes.md)
are corrected after tracing 15 warnings to five owned connections. Original
transactions/assertions remain; 42 selected and 156 full administrative cases
pass under unchanged local limits, without SQLite warnings. Separately,
[native admission recovery](feature_reuse_measurement.md#bootstrap-admission-and-transaction-limit-2026-11-08-utc)
receives actual bootstrap kernel controls/cleanup at d95617d/run42461400749,
resolving #154. Package extraction then exceeds the unchanged acquisition
budget; the whole run fails and molecular tests remain skipped. Inspect manager
concurrency before further requests; retain both failures and all original inputs.

2026-11-08: the first native request at cdb9d45/run42460786720 fails before
service admission; no molecular case executes. The
[#154 correction](archive/native_qualification_service_oom.md) uses supported
OOMPolicy=kill and prepares only the private manager root for cleanup. The
original failure and unchanged resource/scientific declaration remain explicit;
real hosted recovery is pending.

2026-11-08: [native fixture admission](feature_reuse_measurement.md#native-fixture-admission-prepared-2026-11-08-utc)
is implemented as a fixed manual workflow/common-SDK client, with2GiB acquisition
separate from512MiB native87-case scope. Local154administrative cases/16admission
guards pass; actual hosted native execution remains pending. #151workflow
classification and#152complete-CSV memory defects are resolved without data or
budget changes; original failures and#153SQLite warnings remain visible. No
measured arm, original-input pilot or molecular performance is inferred.

2026-11-08: [#148 hosted scope qualification](feature_reuse_measurement.md#hosted-scope-probe-declared-2026-11-08-utc)
receives exact9a0ed14/run42453432613/attempt1 using standard systemd controls in
one managed VM. The fixed512MiB/zero-swap/32-task/one-CPU kernel limits, actual
affinity/priorities and parent/child membership verify; the24MiB smoke passes.
Its cumulative peak at held-payload samples is separate from lifetime/RSS or
performance evidence. Native context, authorized input handoff, shared arm and
two-arm pilot remain pending. No shared-workstation control/provider is changed.

2026-11-08: the [next accumulated source checkpoint](plan_api_ci_checkpoint.md)
accepts27c1178 for147/150and148/149developer controls with unchanged acquisition,
workflows and policy. Source42451906584/attempt1 passes2505full-suite cases in
each of all eight Linux/macOS arm64 Python3.11–3.14cells, with zero reported
skips/43warnings per cell. Reporting, policy42451909669 and no-build publication
governance42451913187 succeed. Full commands, acquisition, architecture/interpreter
and all106-file XMLs verify. Original initial/frozen runs retain their identities;
no redispatch occurs. Public/installed delivery, native measurements, biology and
mature0.x gates remain separate. Next qualify the existing87public-fixture
native controls inside a newly verified512MiB scope before a measured shared arm.

2026-11-08: [#150 plan inspection](archive/inspect_prepared_run_plans.md)
adds `PreparedRunPlan.describe()` and compact repr, with22selected source cases
and the exact public metadata-only recipe passing. Fields/schemas and15existing
construction/resume bodies remain unchanged. One owned wheel passes the same22
bodies/recipe with150loaded runtime modules verified; the bounded bridge resolves.
Original source/owned version-file fingerprints remain distinct, and changed
source identity still affects conservative reexecution binding.

2026-11-08: the [chemical-library user guide](../docs/content/user/chemical_libraries.md)
connects the source-operation matrix and guided/expert plan/run/resume/inspect/
export routes. Existing executable examples are unchanged; strict rendering and
the corrected link retain their own receipt. No named connector, new calculation,
human-usability or installed/public qualification is inferred.
The actual-link audit also resolves[#149](archive/docs_contributor_footer.md),
with four template guards and82real footer targets verified.

2026-11-08: [#148 molecular feature-reuse measurement](feature_reuse_measurement.md)
declares48balanced pairs with charged inventory build cost and a separate
two-arm pilot.22offline guards and three original snapshot hash checks pass.
Native driver, safe route and measurements remain pending. The original native/
DATA failure is not retried or enlarged; independent#108coverage work continues.

2026-11-08: [#147 paired saved-run comparison](archive/compare_saved_screening_runs.md)
is implemented after31missing-operation failures/one positive old-batch control.
It reuses the existing public summary and exact old paired tail, with32initial
focused passes and256distinct selected passes including33new guards. The exact
public recipe, strict docs and administrative checks pass:301distinct selected
cases overall. Exact owned installed receiving passes the same256bodies/35guarded
children and recipe; real optional attribution retains4items/13uses. The bounded
bridge resolves; original fixture/Ruff/old-plan harness failures are preserved.

2026-11-08: [accumulated source checkpoint](saved_run_ci_checkpoint.md) accepts
frozen5c3cd64/attempt1 for#144/#145/#146. Source42436392248 passes2430cases per
eight Linux/macOS Python3.11–3.14cells, with reporting/policy42436396390 and
publication governance42436399981successful. Native full commands, interpreter/
architecture/acquisition and106-file qualified coverage are verified. Later147
is outside that frozen scope and has separate27c1178 receiving above; no existing
run is restarted/relabelled.

2026-11-08: [public provider revalidation](evidence/public_molsysmt_availability_20261108_summary.json)
still identifies the same0.23.0main artifact and older missing-modern-API gate.
Actual Linux/macOSarm64 release/index rows verify;1.0.0remains staging-only.
No provider execution/solve/floor change occurs. Wait for an identified supported
new main file/owner handoff before repeating public receiving; independent product
and measured molecular-reuse work retain their own next actions.

2026-11-08: [saved-run cohort analysis](saved_run_analysis.md) under#146 passes
268selected source cases, one exact analytical recipe and strict source/Sphinx
rendering. It reuses existing metrics and preserves native evidence; pending,
native failure and upstream unavailability remain separate. Exact installed
receiving passes223same bodies/the recipe and75overlapping independent-reader
bodies/16commands, with4actual attribution items/12uses. The original broader
local native/resource failure stays under#9/#23,
with older-provider diagnostic evidence reported to existing MolSysMT#601.

2026-11-08: [immutable saved-progress reuse](saved_progress_reuse.md) resolves#145
with175selected source cases, nine declared pairs and67same-body owned installed
cases. Repeated10000-record progress medians497.892380→0.103223ms apply only to
an already-open synthetic snapshot; first admission/scan and full supported gates
retain their cost/scope. [Checkpoint](checkpoint.md) owns the next concrete action.

| Lane | Actual state | Next evidence |
| --- | --- | --- |
| Mature pre-1.0 0.x staircase | Public runs/released-reader support, guided/expert parity and API/CLI complete exports received in bounded contexts | Deliberate exact-head validation of accumulated changes; retain every unresolved gate in [roadmap](roadmap.md) and [checkpoint](checkpoint.md) |
| #103 receptor-to-screening studies | Objective accepted; neither full biological study is complete | Admit original methods/data/cohort/preparation, freeze receptor/comparator/evaluation and execute |
| #66 ERalpha binding | Frozen source pools/exposure persist; original Sun2006, Xin2023, Gungor2006 and Scott2023 methods unresolved | New authorized access lead; don't repeat exhausted routes or alter frozen queries/thresholds |
| #106 second-target admission | Nine fixed leads reviewed; capacity/coupled outcomes and seven held sources remain separate | Resolve original material/data/curation authority; further unresolved-domain review needs a new declaration; no activities admitted |
| #108 public-library workflow | Public runs, reader support, guided/expert parity, exports/progress, single/paired analysis and plan inspection received in bounded source/owned installed contexts;af408e7 full source accepted | Broader human usability/source operations and [MolSysMT #624](https://github.com/uibcdf/molsysmt/issues/624) remain; no blanket connector/index/durability/biological promise |
| #142 native inspection | Resolved: Point center alias and empty-coordinate shape corrected; same338 source/owned-wheel bodies and two isolated children pass | Full supported source/installed/public gates remain separate |
| #143 analytical boundary | Resolved: original fixture exactness defect preserved; revision2/14guards/ten-case driver and frozen8db2a53 full2357-case/eight-cell source gate pass | Later helpers/tests and full installed/public/platform delivery retain separate#9/#23 scope |
| #144 saved-reader performance | Resolved: three reader cells/75baseline samples and reusable copied-fixture recovery received with22guards | Preserve failed original preparation; extra25samples stay separate. Review shared scan cost before any cache/index/molecular throughput claim |
| #148 molecular feature-reuse performance | The [fixed campaign](feature_reuse_measurement.md#full-campaign-result--2026-12-02) measured 48 equivalent pairs across three original snapshots. Reuse saved work time in all eight-query pairs. | Keep in-memory reuse. Assess persistence in a representative collection with build, storage, retrieval and invalidation costs. |
| #128 tool-study registry | Dedicated public index, [executed Pharm3D](rdkit_bounds_comparison.md) and [pmapper analytical comparisons](pmapper_analytical_controls.md), plus nine documentary families | Public RDKit fields are received in source/one owned wheel under resolved#140; corrected8db2a53 source passes all eight cells under resolved#143, preserving failed489be12. Broader comparison/biological gates remain |
| Molecular providers | #105 receives native aromatic-N; carboxylate, constrained H refinement and grouping retain specific gaps | MolSysMT#375/#323/#447; supported provider operations, no local replacement |
| #95 intermediate release | Proposed0.5 reviewed; actual plan/tag/Release0.4.0 | Public provider capability and exact source/installed/public gates before a freeze |
| #9/#10/#23 CI/support/distribution | [Frozen af408e7](numerical_reader_ci_checkpoint.md) passes all8 source cells/2693cases each plus reporting/policy/publication controls; later9a0ed14 OS probe has its separate manual receiving | Full installed/public/package and later-head gates stay separate; no repeated frozen run |
| #6/#41/#74 ecosystem debt | Partial support adoption; bounded old-provider donor compatibility and SDF container migration remain | Receive owning provider contracts; annotated-SDF delegation is MolSysMT#215 |
| #43 historical resources | Some `/tmp` producers/papers are absent; tracked support is intact | [Migration inventory](machine_migration.md): distinguish reconstruction from original recovery |

TopoMT pockets are optional for cached hypotheses. See the [BindingMT
integration review](pharmacophore_strategy.md#order-of-work-and-acceptance)
for existing handoffs and future work. Dynamics, MSM, AI and accelerated or
distributed methods retain their own prerequisites. The [support boundaries](support_library_boundaries.md)
record adoption of the canonical library guides.

## Resume science deliberately

Migration alone does not execute a scientific plan. Deliberate resumption now
received #106's declared single-AID capacity, after verifying the published plan
and unchanged source identities. Strong IC50≤0.5 versus weak IC50>5 micromolar
remain assay-specific reported potencies, not general inactivity or independent
molecules. AID1805333 stops:32 eligible weak SIDs cannot meet50 per class. Preserve
the91 missing relations rather than assuming equality, and record the stop before
a new source nomination. A passing later raw count would still need MolSysMT
chemical/state/series grouping, preparation, and complete PHMT material/exposure/
interference admission before receptor/comparator choices and scores are frozen.
Do not pool patents, tune on outcomes, relax labels or replace failures. Both
studies remain open until the complete declared evidence actually exists.

The [follow-on review](receptor_study2_source_lineage_review.md) records shared
publication evidence for AID 1795677 without transferring the earlier class
counts or asserting molecular equivalence. AID 1797292's original method is now
received, but original table units and material/species are unresolved; a failed
PDF receiving attempt does not qualify a page or authorize unit/species transfer.
A [separate recovery](receptor_study2_pdf_recovery.md) now verifies the complete
PDF and bounded visual review; original table-unit and actual material authority
still require source clarification before activities.
The [fourth-source review](receptor_study2_fourth_source_method_review.md) reuses
the originalUS9763922 HTML and verifies fresh1797167 metadata. Its exact AlphaLisa
method correspondence and explicit FormulaII table units are positive documentary
evidence; experimental material and individual-row mapping remain unresolved.
The [2061300 review](receptor_study2_fifth_source_method_review.md) now supports
original FP-derived inhibitor Ki in nM, distinct from tracer Kd. The incorporated
PCT states Ki/30 min; historical metadata hashes support a dated correction
of our old "KD title" description without changing original KO/US `30 mM` bytes.
Material, tracer and individual-row authority remain pending. The
[1798835 review](receptor_study2_sixth_source_method_review.md) now supports the
BD1 K57–E168 TR-FRET Ki column in µM and preserves the separate BD2/cellular
contexts and literal BD2 boundary conflict. Actual material, probe Kd/calculation
and row authority remain pending; unrelated curator annotations do not fill them.
The [last three reviews](receptor_study2_remaining_sources_review.md) now cover
1805218/1805772/1804941. Source 1805218 has conflicting predicted/experimental
prose and a 134-record numeric table; no three-record capacity bound follows.
Actual material/controls/curation and source-specific interval transfer remain
pending. All nine fixed leads have bounded outcomes, with no newly admitted
activities. Draft authority questions remain unsent; 19 unresolved-domain records
are not silently excluded or promoted.

## Public libraries and complete unresolved metadata receiving — 2026-11-06

The [19-source receiving](receptor_study2_unresolved_domain_receiving.md) verifies
all source identities/fields in one response; all remain domain-unresolved and
the nine earlier outcomes stay intact. No new activity cohort is admitted.
The user also requests both retrospective validation and new-library screening.
[Provider research](public_library_support_research.md) proposes a common library
workflow and records access/3D/implementation limits. It is a product design
input, not implemented library support, new scoring or retrospective acceptance.
Generic molecular collection reading/preparation remains MolSysMT-owned.
