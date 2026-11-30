---
summary: Review PharmacophoreMT Python ecosystem policy adoption.
issue: uibcdf/pharmacophoremt#6
status: partial
opened: 2026-09-27
closed:
verification: measured
area: [governance, tooling]
guard: tests/test_contracts.py
normative: devguide/support_library_boundaries.md
blocked_by: []
supersedes: []
---

# Review Python ecosystem policy adoption

## Pose angle conversion with application units — 2026-11-29

The shared direction-tolerance guard converts explicitly to radians through
PyUnitWizard. The native constructor uses the same guard during a bypass.
The retained H0/H1 case preserves its decision, angular criterion and
application unit policy in both modes.
[Contract and evidence](../pose_argument_controls.md#angle-conversion-with-application-unit-policies--2026-11-29) ·
[Forgejo #176](https://git.uibcdf.org/MolI/pharmacophoremt/issues/176)

## Native I/O dispatcher argument control — 2026-11-29

The [dispatcher increment](../native_io_argdigest_receiving.md#dispatcher-argument-control--2026-11-29)
gives `io.load()` a keyword-only control and a definition-owned delegating
contract. The facade admits its boolean and string path. The chosen reader
admits the remaining options. The 312-case source selection covers the
dispatcher, direct readers, diagnostics and the prepared workflow.
Broader public API adoption remains partial.

## Canonical JSON argument control — 2026-11-28

The [codec increment](../public_prepared_runs.md#canonical-json-argument-control--2026-11-28)
extends the companion's existing boolean control to `canonical_json()`.
All 23 decorated companion operations expose the control. The codec guards
verify exact UTF-8 bytes and reject invalid data in both modes. The
[complete pinned run](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#complete-rerun-with-fixed-providers)
qualified this post-tag scope at `c9c282b` under
[Forgejo #41](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41).
Broader component adoption remains partial.

## Independent saved-writer argument control — 2026-11-28

The [writer increment](../public_prepared_runs.md#independent-writer-argument-control--2026-11-28)
exposes the control on its 12 decorated operations. Exact reopen binding and
attempt publication remain enforced in both modes. See the subsequent
[codec increment](#canonical-json-argument-control--2026-11-28).

## Independent saved-reader argument control — 2026-11-28

The ten decorated `ScreeningRunView` read and export operations expose the
explicit keyword-only control. The
[reader evidence](../public_prepared_runs.md#independent-reader-argument-control--2026-11-28)
covers whole-file verification, explicit legacy admission, ranking and
exclusive export in both modes, with scientific imports blocked in the fresh
reader probes. See the subsequent [writer increment](#independent-saved-writer-argument-control--2026-11-28).

## Prepared-input iterator argument control — 2026-11-28

The [prepared-input iterator](../public_prepared_screening.md#explicit-argument-control--2026-11-28)
admits keyword-only `skip_digestion=False`. Controls cover early refusal,
independent evaluator admission, one-entry pulls and native failure records.
See the subsequent [saved reader increment](#independent-saved-reader-argument-control--2026-11-28).

## Local prepared-worker boolean admission — 2026-11-28

`LocalPreparedScreeningRun` now validates the existing `skip_digestion`
parameter at its eight decorated entry points. The
[local worker evidence](../public_prepared_runs.md#local-prepared-worker-boolean-admission--2026-11-28)
records early refusal, native execution limits and the panel recovery case.
See the subsequent [iterator increment](#prepared-input-iterator-argument-control--2026-11-28).

## Native prepared-run argument controls — 2026-11-28

The [native prepared-run increment](../public_prepared_runs.md#native-prepared-run-argument-controls--2026-11-28)
adds the explicit keyword-only control to plan building and inspection,
run creation and reopen, guided and expert resumption, and result inspection.
All 157 selected source cases passed, including refusal of binding changes
with ordinary digestion and with bypass. See the subsequent
[local worker increment](#local-prepared-worker-boolean-admission--2026-11-28).

## Cached MolSysViewer overlay contract — 2026-11-24

[Forgejo #192](https://git.uibcdf.org/MolI/pharmacophoremt/issues/192) establishes
closed wrapper admission and preserves the viewer's tag and unit contracts.
The [report](../archive/molsysviewer_cached_overlay_contract.md) records the
Python transport checks. The subsequent
[viewer dispatch report](../archive/pharmacophore_show_viewer_dispatch.md)
records the verified linked and detached `Pharmacophore.show()` routes
under [Forgejo #193](https://git.uibcdf.org/MolI/pharmacophoremt/issues/193).

## Cached site selection and properties — 2026-11-24

[Forgejo #191](https://git.uibcdf.org/MolI/pharmacophoremt/issues/191) fixes
the site selection and direction queries in `Pharmacophore.get()`. The
[report](../archive/pharmacophore_get_site_queries.md) records positional
compatibility, new argument checks and the cached viewer integration.

## Saved rigid consensus argument control — 2026-11-24

[Forgejo #190](https://git.uibcdf.org/MolI/pharmacophoremt/issues/190) adds
the closed control for `summarize_rigid_consensus()` and rejects corrupt site
references in saved evidence. The [report](../archive/rigid_consensus_summary_argument_control.md)
records saved-report parity and an inspection of the exported validation
controls.

## Retrospective evaluator option forwarding — 2026-11-24

[Forgejo #189](https://git.uibcdf.org/MolI/pharmacophoremt/issues/189) fixes
the ordinary-path evaluator option rewrite and normalization in
`RetrospectiveValidator.run()`. The [report](../archive/retrospective_evaluator_option_forwarding.md)
records the independent argument checks and source verification.

## Leave-one-out argument controls — 2026-11-24

[Forgejo #188](https://git.uibcdf.org/MolI/pharmacophoremt/issues/188) completes
the `LeaveOneOutValidator` constructor and run declarations. The
[verification report](../archive/leave_one_out_argument_controls.md) covers
the default and bypass controls and the evaluator's independent argument
validation.

## Retrospective validator constructor argument control — 2026-11-24

[Forgejo #187](https://git.uibcdf.org/MolI/pharmacophoremt/issues/187) completes
the explicit constructor control for `RetrospectiveValidator`. Evaluator and
score selection retain the same checks, and `run()` retains independent
argument admission. The [verification report](../archive/retrospective_validator_argument_control.md)
records the scope.

## Detached screening-result argument controls — 2026-11-23

[Forgejo #186](https://git.uibcdf.org/MolI/pharmacophoremt/issues/186) completes
explicit `skip_digestion=False` for `summarize_screening_results` and
`compare_screening_results`. Their scientific admission and independent arm
summaries are preserved. The [source and retained replay report](../archive/batch_result_argument_controls.md)
records both modes.

## Saved screening-run argument controls — 2026-11-23

[Forgejo #185](https://git.uibcdf.org/MolI/pharmacophoremt/issues/185) completes
the explicit control for `summarize_screening_run` and `compare_screening_runs`.
Both retain their scientific admission and call the ordinary child boundaries.
The [verification report](../archive/saved_run_argument_controls.md) covers
the retained original/linked pair and both public operations.

## Explicit local pause — 2026-11-15

Liliana requested a pause and no origin interaction. The [local restart handoff](../pause_and_restart_20261115.md)
controls current work; no remote query/update or implementation is authorized
by the older recovery steps below until the human confirms restored access
and asks to resume. Keep this issue's partial status and pending evidence;
no remote issue mutation is attempted for pause preparation. Local recovery
commit ea46c95 and the pause commit remain unpublished after delivered f1f283e.

## Aligned consensus-hypothesis control received — 2026-11-15

[#238](../hypothesis_argument_controls.md) receives 38a3ce2 and its exact private
wheel: [131/216/189/25-case source/owned groups](../evidence/hypothesis_argument_controls_20261115.json),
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

[#236/#237](../clique_argument_controls.md) receives 3a405bd and its exact private
wheel: [191/25/189/99-case source/owned groups](../evidence/clique_argument_controls_20261115.json),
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

[#234/#235](../aligned_model_argument_controls.md) receives 48696d6 and its exact
private wheel: [99/189/47/89-case source/owned groups](../evidence/aligned_model_argument_controls_20261115.json),
424 distinct cases/context including 99 model/18 diagnostic controls. All 246
payloads/191 equal bodies, actual SDK journals/retirement, strict owned docs,
27 current distribution controls and relevant quality pass. Eight native
validators preserve the remaining model body/helpers and independent children.
Reference-index errors now name the owner while structure-index behavior stays.
Original guards/red runs, real nm/pm source/frame/state/model custody and actual
credit remain. Next get_aligned_feature_cliques; #6/full gates and prior resource/
metadata/recovery ownership stay separate.

## Aligned matching/site controls received — 2026-11-15

[#233](../consensus_argument_controls.md) receives 694036d and its exact private
wheel: [172/17/25/123/159-case source/owned groups](../evidence/consensus_argument_controls_20261115.json),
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

[#232](../neighborhood_argument_controls.md) receives 2e0f340 and its exact private
wheel: [154/32/174-case source/owned groups](../evidence/neighborhood_argument_controls_20261115.json),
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

[#229](../proposal_argument_controls.md) receives 140c6d2 and its exact private
wheel: [149/25/32/113-case source/owned groups](../evidence/rigid_proposal_controls_20261115.json),
319 distinct cases/context including 149 controls, 245 payloads/190 equal
bodies and 172 target-only modules across the groups. Actual SDK journals/
retirement, strict owned docs and relevant quality pass. Eight reused mandatory
native validators preserve the unchanged finite-family scientific body, default
children, empty/selected/failed distinctions, reflected inputs and source custody.
[#230](../archive/ranked_seed_installed_support.md) also receives the fixture
repair with 27 fresh distribution controls. Original failed attempts and the brief
preliminary overlap retain their identities. Next
audit neighborhood comparison/ranking admission under partial #6. Full supported/
public gates, #227 and earlier resource uncertainties retain their owners.

## Rigid-refinement public receiving — 2026-11-15

[#228](../refinement_argument_controls.md) receives 79ac7ce and its exact private
wheel: [159/131/123/136-case source/owned groups](../evidence/rigid_refinement_controls_20261115.json),
549 distinct cases/context including 159 controls. Closed local admission keeps
seven native validators and an earlier minimum scheduled bound; per-attempt
limits, greedy policy/step/rollback/best-state code and shared helpers remain
unchanged. Native empty/failure distinctions, frozen donor-policy oracles and
real cached/extraction nm/pm frame/state/selection/report/session custody pass.
Payload/body/origin proof, actual SDK retirement, strict docs and relevant quality
pass. Original focused source identity is reused; baseline/prototype evidence
remains original. #6 stays partial; bounded proposal admission is next. Complete
source/installed/public and #227/prior resource recovery remain separately owned.

## Rigid-placement public receiving — 2026-11-15

[#225](../placement_argument_controls.md) receives 3f873ea and its exact private
wheel: [123/38/131/136-case source/owned groups](../evidence/rigid_placement_controls_20261115.json),
428 distinct cases/context including 113 controls. Closed local admission keeps
six reused native scientific validators and an earlier scheduled-fit bound;
remaining body/helpers/decorators and five public child calls retain their own
admission. Real cached/extraction nm/pm fits and active application credit preserve
duplicates, selection/frame/state, other atoms/frames, units and detached reports.
Payload/body/origin proof, actual SDK retirement, strict docs and relevant quality
pass. Original baseline/prototype/authored guard correction stays distinct. #6
remains partial; public refinement is next. Full supported/source/installed/public
and prior receptor-pilot recovery retain their original gates/owners.

## Feature-pair public receiving — 2026-11-15

[#224](../feature_geometry_argument_controls.md) receives fbb09df and its exact
private wheel with identical [143/48/17/132-case source/owned groups](../evidence/feature_pair_controls_20261115.json):
340 distinct cases/context including 83 controls. Closed local admission keeps
three existing scientific validators mandatory, including evaluated-empty input;
the remaining geometry/helpers/decorators and public child admission stay intact.
Payload/body/origin proof, actual SDK retirement, strict docs and relevant quality
pass. Real cached nm/pm custody and application-owned new-only/reused/empty credit
pass. Original baseline/prototype evidence retains its identity. #6 remains
partial; get_rigid_feature_placements admission is next, with full supported/
source/installed/public/platform/biological/scale gates separately owned.

## Prepared-conformer public receiving — 2026-11-14 local date

[#216](../conformer_argument_controls.md) receives f39c715 and its exact private
wheel with the same [165/307-case source/owned groups](../evidence/conformer_argument_controls_20261114.json),
472 distinct cases including 74 new controls. All 244 payloads/189 equal bodies,
171 owned-target-only modules, actual SDK retirement per group, strict owned docs
and relevant governance/Ruff checks pass. One mandatory failure-policy guard
retains the scientific remainder and independent children. Real nm/pm, states,
frame/failure/score accounting, attribution and custody pass. Prior unchanged-tool
evidence keeps its original scope. #6 stays partial; audit correspondence next.

## Rigid-search public receiving — 2026-11-14 local date

[#215](../rigid_argument_controls.md) receives source 72490a6 and its exact
private wheel: [398 identical selected source/owned cases](../evidence/rigid_argument_controls_20261114.json),
61 new controls, 244 payloads/189 equal bodies, 171 target-only modules, actual
SDK retirement, strict owned docs and relevant governance/Ruff checks. Three
independent controls retain default children and native budget/ranking/scientific
bodies. Real nm/pm and attribution pass; original guard snapshots/failures and
prior unchanged-tool evidence stay distinct. #6 remains partial; audit
ConformerScreening next. Full source/installed/public gates keep their scope.

## Placed-pose public receiving — 2026-11-14

[#214](../pose_argument_controls.md) receives source 00b21a8 and its exact private
wheel: [355 identical selected source/owned cases](../evidence/pose_argument_controls_20261114.json)
each, including 60 new controls, 244 payloads/189 equal bodies, 172 target-only
modules, actual SDK retirement and strict owned docs. Reader-order dependency,
local controls and forwarded domains use the published provider without an
argument-engine fork. Native bodies, child admission, real nm/pm and active
attribution remain. Original authored/baseline/prototype failures are retained.
#6 stays partial; next audit RigidPoseSearch. Full supported source/installed/
public and biological/scale qualification keep their own gates and provider limits.

## Placed-pose control implementation — 2026-11-14

[#214](../pose_argument_controls.md) adds explicit keyword-only controls to
PoseEvaluator construction/evaluate/run, retaining scientific bodies and child
admission. A shared database dependency orders the boolean before reader
acquisition; forwarded domains exclude operation-local controls. All 60 new
source controls and the wider 355-case selection pass with real nm/pm and active
attribution. Exact owned receiving and strict docs remain pending. #6 stays
partial; no provider edit/floor,
new tag, publisher or remote matrix follows.

## Screening-run facade receiving — 2026-11-14

[#213](../screening_run_argument_controls.md) receives source 3050a78 and its
exact private development wheel: [230 identical selected source/owned cases](../evidence/screening_run_controls_20261114.json)
each, including 52 new controls, 244 payloads/189 source-equal bodies, 171
owned-target-only modules and actual SDK staging/retirement. Strict owned docs,
163 administrative and relevant governance/Ruff checks pass. The public provider's
pipeline-only contract retains the original positional signature/run body and
native post-reset admission. Invalid facade controls now refuse before entry.
Original red outputs remain. #6 stays partial; next audit PoseEvaluator explicit
controls without weakening scientific guards or native batch ownership. Full
source/installed/public qualification retains its own debt and provider limits.

## Screening-run control implementation — 2026-11-14

[#213](../screening_run_argument_controls.md) preserves the existing run signature
and body while adopting public ArgDigest pipeline-only processing for the facade
skip control. Native admission remains after reset and materialization. Source
passes all 52 new controls and the wider 230-case selection; the baseline has
19 failures/33 preservation passes.
Exact owned receiving and strict docs are pending. #6 remains partial;
no new provider floor, scientific method, public artifact or remote matrix follows.

## Cached screening export receiving — 2026-11-14

[#211/#212](../screening_export_argument_controls.md) receive two explicit public
controls and the host-owned skip-control diagnostic correction at 9fe608a. The
[receipt](../evidence/screening_export_controls_20261114.json) records the same
370 source/owned selected cases each, 41 minimum-Pandas cases, public ArgDigest
0.17.1/PUW 0.28.1/Pandas 2.3.3 and 3.1.1, actual SDK staging/retirement and strict
owned docs. Wheel verification receives 243 payloads/188 equal Python bodies and
175 owned-target-only loaded modules. Original failures and controlled native/
provider limits remain explicit. #6 stays partial. Next review `run()` admission
without moving validation ahead of its existing cache reset or inventing a domain
on a derived method value. Other public APIs/legacy mappings retain separate
review; full supported source/installed/public and biological/scale stay distinct.

## Interaction/producer-oracle receiving — 2026-11-12

[#200](../interaction_query_argument_controls.md) receives three explicit public
controls and canonical internal child calls with native science retained.
[#201](../native_handoff_producer_oracle.md) corrects the H0/H1 producer-version
oracle without modifying runtime or original inputs. [Measured receiving](../evidence/interaction_argument_controls_20261112.json)
passes267 source/owned cases each,51 public-ArgDigest cases per context, public
PUW0.28.1,24 guide-block executions and240 verified payloads/185 equal bodies.
The old artifact's failure and corrected-test proof remain distinct. #6 remains
partial for public object/curation facades and broader support/qualification.

## Interaction/composition source controls — 2026-11-12

[#200](../interaction_query_argument_controls.md) implements the next three-entry
slice of the public-control rule. Existing native checks remain active and the
collection producer explicitly bypasses only its established child argument
contracts. [Source proof](../evidence/interaction_argument_controls_source_20261112.json)
passes51 new/216 existing cases, eight nm/pm guide blocks, strict docs and162
distribution controls. Exact-owned/public-provider receiving follows the source
freeze. The bounded150-callable inventory observes32 explicit controls/119 plans;
effective delegation and complete adoption remain unqualified. #6 stays partial.

## Reference constructor and support-staging receiving — 2026-11-12

[#198](../reference_query_argument_controls.md) receives both explicit reference
constructor controls; [#199](../installed_snapshot_test_support.md) fixes the
missing five-file test-support graph exposed by actual owned staging. The
[combined receipt](../evidence/reference_argument_controls_20261112.json) passes
272 source/owned cases each,37 public-ArgDigest cases per context, public
PUW0.28.1, twelve guide blocks,239 verified payloads/184 equal runtime bodies
and162 distribution controls. All original failures remain distinct. No new
ArgDigest/provider defect was established. #6 remains partial; next review the
public observed-interaction/composition family and the remaining inventory.

## Reference construction and public-control rule — 2026-11-12

Liliana's explicit instruction requires ArgDigest and an exposed skip control on
public callable APIs; private helpers may avoid repeating established digestion.
The root instructions now retain that action. [#198's contract](../reference_query_argument_controls.md)
adds the two reference-query controls with definition-owned closed contracts and
the existing native validator retained during bypass. [Source receiving](../evidence/reference_argument_controls_source_20261112.json)
passes37 new/235 existing cases, nm/pm public examples and strict docs. Exact-owned
and public-provider receiving follow a source freeze. Default invalid-inventory
admission was refuted, not fixed. The150-callable bounded reexport inventory
observes29 explicit controls/119 digestion plans; delegation/inheritance and
complete export coverage remain review work. #6 stays partial.

## Accumulated support slice receives full source — 2026-11-11 UTC

The [terminal receipt](../evidence/source_060_recovery_checkpoint_qualification_20261111.json)
accepts c5e952c/43109007084/attempt1: all eight supported source cells pass3420cases
each with zero skips/48retained warnings/127qualified XML paths. The two additive
expert controls keep their original535-case source/owned and31-case public-
ArgDigest evidence, now included in the accumulated source gate. Broader #6 and
full public/installed provider closure remain partial. No provider/prefix mutation,
floor change, tag or public publisher is selected by this receiving increment.

## Explicit feature argument controls — 2026-11-11 UTC

The [bounded contract](../feature_argument_controls.md) receives the #196
follow-up for explicit keyword-only `skip_digestion=False` on `get_features` and
`FeatureInventoryPayload.from_inventory`. The original provider performs bypass;
native science/profile admission remains mandatory. The
[source/exact-owned receipt](../evidence/feature_argument_controls_20261111.json)
receives535 selected cases and31 actual public-ArgDigest0.17.1 cases per context,
238 payloads/183 runtime bodies,175 target-only modules, public PUW0.28.1,
sixteen guide-block executions and strict docs. First failures remain retained.
This remains one bounded #6 increment;
the umbrella stays partial and #82 remains resolved. Frozen4766946CI and later
source/public/platform debt retain their own identities.
## Independent-reader released support receiving — 2026-11-07

The [receiving contract](../reader_public_provider_receiving.md) and
[receipt](../evidence/reader_public_providers_20261107_summary.json) measure four
source-free public-payload cells with the same frozen PHMT wheel.22 reader
controls per cell and three authentic original saved runs pass; actual SMonitor
0.19 diagnostic loss justifies>=0.22.1. All six runtime declarations and both
controlled source routes/pins/hashes align with the published correction. The
reader's basic ArgDigest/DepDigest closure is separately verified, including
legitimately lazy unloaded DepDigest; no global DepDigest floor is inferred.
Original control failures and all eight old-provider diagnostic failures remain.
#6 stays partial; full source/installed/public/platform receiving and other
support boundaries retain their separate gates. Next guided/expert usability
under #108, with central consumer-impact/graph handoff in MolSysSuite#163.

**Reported:** 2026-09-27, under the inventory coordinated by
`uibcdf/molsyssuite#56`. Source inspection used
`7df2496b1341527a0ae504e29ffd267fd43194dd` on `origin/main`.

## Source admission reviewed without migration — 2026-11-05

[#101 contract](../molecular_source_admission.md) refutes the suspected legacy
source overwrite. Public ArgDigest0.17.1 keeps unknown closed-signature extras
separate from standardizer input; direct system/mol_sys names are refused.
Only model() declares source aliases.153 public-prefix controls pass,89 new;
runtime/scientific/provider behavior stays unchanged. No speculative alias
expansion, redundant domain, suppression or new support-adoption claim. #6 stays
partial; [original receipt](../evidence/molecular_source_admission_20261105_summary.json)
retains the incorrect initial hypothesis and actual measured contract.

## Saved-result/retrospective adoption — 2026-11-05

[#100 contract](../retrospective_result_contracts.md) and
[receipt](../evidence/retrospective_contracts_20261105_summary.json) receive four
definition-owned ArgDigest contracts. Retrospective run stays explicitly open
because native evaluator selection is instance state; existing native domains
own option membership. Existing PHMT settings validation now refuses colliding
EF report keys before cohort materialization/evaluation, including bypass.
168 unique selected controls pass; metric/scoring/cohort/failure semantics and
provider ownership remain. #6 stays partial; no floor/pin/provider/release change.

## Native screening adoption — 2026-11-05

[#99](https://github.com/uibcdf/pharmacophoremt/issues/99) adds nine
definition-owned contracts and three native run domains derived from evaluate
signatures through public ArgDigest 0.17.1. Empty/nonempty unknown-option refusal
now precedes native iterable consumption; scientific ASTs, batch failure/ID
accounting and facade cache order remain. [Contract](../native_batch_contracts.md),
[receipt](../evidence/native_batch_contracts_20261105_summary.json): 206 unique
selected passes, 45 new, public-prefix and controlled modern-source scopes
distinct. No provider edit or floor/pin change. #6 remains partial; saved-result/
retrospective public contracts and full source/installed/public gates remain.

## Native I/O receiving gated by published provider issues — 2026-11-04

[#82](https://github.com/uibcdf/pharmacophoremt/issues/82) is blocked by
[ArgDigest #47](https://github.com/uibcdf/argdigest/issues/47), literal keyword
loss/explicit source overwrite including current model dispatch, and
[#48](https://github.com/uibcdf/argdigest/issues/48), TypeError-compatible
closed-signature refusal. Both exact reviewed drafts are published with explicit
user authorization. [Readiness](../native_io_admission_readiness.md) and
[original evidence](../evidence/native_io_admission_readiness_20261104_summary.json)
retain failing candidate probes separately from 260 passing legacy controls,
including 41 new. No runtime/provider edit or local workaround; provider-owned
correction/publication and receiving remain pending. #6 stays partial. Molecular
work stays with MolSysMT. Independent development-only sensitivity can proceed.

## Native I/O diagnostics and declarations — 2026-11-04

[#81](https://github.com/uibcdf/pharmacophoremt/issues/81), [contract](../native_io_diagnostics.md)
and [receipt](../evidence/native_io_diagnostics_20261104_summary.json) record 243
passing selected cases, including 45 new guards. Owned native refusals now carry
PHMT-E108/E109 with ValueError/TypeError inheritance, typed context and rendered
catalog messages. Original parser/filesystem/molecular-provider errors and
PHMT-E102 scientific validation remain. All six attempt identities are stable;
exact exception types/wording change explicitly. No science or molecular engine.

Mandatory nglview classification is aligned. Native YAML's existing direct import
is explicitly required as PyYAML>=5.1 in metadata/recipe and three regenerated
ordinary environments (actual executed 6.0.3; no installed-floor/public claim).
SDK/source pins and borrowed prefixes remain unchanged; three scientific
environment selectors also adopt the same minimum. #6 stays partial for broader ArgDigest/batch/admission and
minimum-provider/public receiving. Next native I/O contracts; preserve molecular
delegation and current option/path/error behavior, then resume sensitivity work.

## Nested constructor contracts received — 2026-11-04

[Contract](../nested_facade_contracts.md) and [receipt](../evidence/nested_facade_contracts_20261104_summary.json)
qualify definition-owned method domains for LigandBasedModeler/VirtualScreening,
derived from their actual native endpoint signatures. Unknown options fail before
consuming input/native construction; valid methods, defaults, forwarding, units,
subclasses and scientific bypass checks remain. #78 fixes leaked VirtualScreening
skip controls with an explicit local parameter. No new aliases or molecular registry.

167 focused cases pass (39 new), with three retained intentional unknown-run-option
warnings. Source/native/metadata identities stay stable in all three attempts.
The two old min_sites/min_support expectations now require earlier refusal. #6
remains partial; run's instance-state dispatch/cache reset stays unchanged and
batch/evaluation declarations/public-provider delivery remain separate work.
No provider source/prefix/floor/pin or scientific algorithm changes.

## Scoped model dispatch receiving — 2026-11-04

[Receipt](../evidence/model_dispatch_contract_20261104_summary.json): 290 focused controls pass with public ArgDigest
0.17.0; all six before/after source/native/metadata comparisons remain stable.
The method domain derives PHMT keyword names from endpoint signatures. Scoped
aliases refuse ambiguous source names; explicit skip controls and narrower native
checks remain. Eight legacy warning guards now enforce early refusal. Source-only
receiving; no dependency/public/installed or scientific-definition promotion.
#6 remains partial. See the [capability map](../capability_inventory.md) and
checkpoint for nested-facade/persistence follow-up. All attempts are retained.

## Loader boundary follow-up — 2026-11-04

#73 is fixed; [77 focused checks](../evidence/native_loader_dispatch_20261104_summary.json) pass. Reader-owned closed
signatures refuse extra pharmacophore options. Molecular options and original
exceptions remain MolSysMT-owned. No additional domain/alias registry or dependency
change is needed for this facade. #6 remains partial; next review an actual
method-dependent dispatcher and publish the current capability inventory.
Earlier next-step statements below describe their original checkpoints.

## Scoped geometry adoption and loader follow-up — 2026-11-04

#6 adopts scoped public ArgDigest contracts for Point, Sphere, SphereAndVector
and Disk. Each defining module owns its constructor's signature through
`DigestConfig(contract_owner="definition")`; application subclasses and mixins
keep that identity while refusal messages retain the runtime class. Existing
value digesters, normalization hook, optional type checks, PyUnitWizard policy
and `skip_digestion` remain active. Closed signatures need no extra Domain or
AliasTable: no shape-specific aliases are supported or introduced, and center
and position stay distinct. Other callables keep their existing configuration.

The [receipt](../evidence/native_geometry_contract_receiving_20261104_summary.json) retains the exact published ArgDigest 0.17.0 Conda file
(SHA-256 9c35fa297b5a85dc65ac49ccd108f60f08dbeac4f745d6c369a767c0a0b3a3e1),
source/test/metadata overlays on b0a8f7e and every attempt. Corrected guards fail
four owner checks and pass 40 behavior checks on original production code.
One initial wrapper-attribute test mistake and its correction remain visible.
The final full source suite passes **1093 actual test items** in 1401.42 s,
with zero failures/errors/skips; original warnings and XML counters are retained.
The 85-control scope also passes separately with public 0.17.0 and the normal
0.17.0+5 development provider. All five source/native/metadata identity checks
remain true. This is Linux/Python 3.14.7 source receiving with extracted public
ArgDigest and inherited scientific dependencies, not a clean public installation,
all-minor/platform matrix or hosted qualification.

ArgDigest **>=0.17.0** is now explicit in metadata, Conda recipe and generated
ordinary environments. Both controlled CI manifests/inventory use the published
source c7128f09b2fe064b6c5603d1077dbd2cec52223d, replacing 0.15.0 source
5c6711e. Other provider pins, scientific commands, SDK and frozen workflow
pins are unchanged. The new private module is in the package resource inventory.
Eight environment/22 distribution checks and declaration/generation checks pass.
Initial generation correctly refused stale input hashes before their reviewed
update; this attempt is retained. The borrowed prefix is unchanged. The sibling
ArgDigest clone is clean but six commits behind its remote and remains untouched.

The raw JUnit aggregate says 1110 tests while its actual testcase elements and
receptor say 1093; the existing #71 counter discrepancy is preserved. Twenty-one
warnings in seven original groups remain visible. After that measured full run,
the new #73 queue entry required a one-line reporting-test issue inventory update;
its initial failure and three passing final reporting controls are separate
closeout evidence, not another full-suite run.

**#6 remains partial. Next fix [#73](https://github.com/uibcdf/pharmacophoremt/issues/73):**
real native JSON/YAML `io.load` calls silently discard unknown options, whereas
the direct readers refuse them. Preserve valid format contracts and delegate
molecular conversion/options to MolSysMT; do not copy its option registry or
engine. Then review method-dependent model dispatcher domains and real aliases.
Public 0.17.0 Beartype absence still succeeds with ERROR + WARNING; ArgDigest #46
remains owner. #41 (review 2026-11-11), #19/#22, #23/#10, hosted #9, workspace #82,
#60 and #66 retain their independent gates. Molecular operations remain MolSysMT;
no release/addon or central adoption-state change. Owners LMMV/dprada, temporary
capsule /tmp/phmt6-geometry-20261104-2f7oq6kg, review 2026-11-18.

## Source-boundary review and diagnostic fix — 2026-11-04

#6 remains **partial**. The [current boundary contract](../support_library_boundaries.md)
and [receipt](../evidence/support_boundary_review_20261104_summary.json) separate
actual source receiving from central states and published/installed qualification.
The measured source is cbdee9a plus the exact retained runtime/test overlay.

The review found and fixes [#72](https://github.com/uibcdf/pharmacophoremt/issues/72):
unexpected failures in host warning construction/emission were silently erased.
Normal catalog emission and promotion of the exact host warning remain unchanged.
Unexpected failures now retain tracking/diagnostic context in the detached failed
payload and a plain JSON stderr fallback; if output fails too, its error remains
in the payload. Science, original scientific exceptions and application sessions
are preserved. No SMonitor/provider or molecular implementation is copied.
Five new guards fail on original code. Final source passes **44 controls** in
17.87 s (26 attribution, 18 contracts), zero failures/errors/skips; ten existing
intentional attribution-failure warnings retain their original five groups.
Intermediate attempts, exact patches, native/source identities and metadata are
retained; qualified and verification phases preserve their full identities.

Fresh conditional Sphere/JSON length probes exercise real OpenMM, Astropy and
unyt inputs under an application unyt policy and preserve import policy/values.
This supplies bounded source evidence for MolSysSuite #127, not public/all-minor
receiving or a new mass/translation API. Optional Beartype absence still succeeds
but emits DEP-ERR-MISS-001 plus ARG-WARN-TYPECHECK-001; the reproduced observation
is handed to [ArgDigest #46](https://github.com/uibcdf/argdigest/issues/46), without
consumer suppression or a mandatory Beartype dependency.

The existing clean immutable SDK validates declared routes and generated
environments, with eight environment-tool and 22 distribution controls passing.
Initial default-path launches lacked .molsyssuite and are unqualified; the
supported PHARMACOPHOREMT_SUITE_ROOT override reuses the original #69 SDK without
changing its pin or checkout. Local GHR is actually 1.0.0 and accepts the four-rule
configuration; guide recommendation 1.4.0 is not an installed upgrade. Current
source environment pins and old hosted records keep their own identities.

Modern explicit ArgDigest FUNCTION_SOURCE/DOMAIN_SOURCE/NORMALIZATION_SOURCE
configuration is still absent. Existing value checks/scoped curation registry do
not establish full two-axis adoption. **Next migrate a bounded native geometry
family** to function/domain and alias declarations, preserving supported inputs,
units, error/skip behavior and compatibility. Public closure #23/#10, hosted #9,
workspace #82, #19/#22 wider gates and #41 public/legacy migration remain separate.
No provider/prefix/policy/central registry/dependency-floor/release/addon change.
No new full suite is claimed. Owned /tmp/phmt6-review-20261104-wsgvlcbl/, LMMV/dprada,
review 2026-11-18; no local process remains after checkpoint. Original historical
findings and evidence below retain their original scope.

## What

The MolSysSuite registry marked both support-library and developer-tool reviews
`pending`. They have different outcomes. Developer-tool use is supported by
exact hosted evidence; support-library integration still has user-facing gaps.

## How

The support-library review is **partial**. `pyproject.toml` declares ArgDigest
and PyUnitWizard, and public modeling, site, shape, screening, and validation
paths use ArgDigest with SMonitor signals. Quantity paths use PyUnitWizard;
`_pyunitwizard.py` initializes shared defaults only when no policy is active.
However, the package imports SMonitor directly, including at package import,
without declaring it as a direct runtime dependency. Its `CODES` mapping remains
keyed by exception class names instead of code strings, so the three catalog
diagnostics cannot render their authored messages; that defect is already
tracked in `uibcdf/pharmacophoremt#2`.

`_depdigest.py` defines optional dependency mappings but no runtime path imports
DepDigest. In particular, `Pharmacophore.show()` imports optional MolSysViewer
directly when no molecular system is attached. Review that path for a
user-facing availability explanation and test it with MolSysViewer absent.
The remaining unit and argument boundaries need focused tests under a
non-default unit policy and representative invalid public inputs before an
`adopted` claim.

The developer-tool review is **adopted** for this source revision. Both hosted
test environments pin Pytest Receptor `0.6.0`, and `.github/workflows/CI.yaml`
selects `--receptor=ci` in each of its six Python/OS cells. Exact-commit CI run
`36310571253` passed all six jobs. A previous local `--receptor=llm` run of 23
tests is recorded under `uibcdf/pharmacophoremt#5`. Published GH Run Receptor
`1.0.0` was used first to inspect CI run `36310571253` and suite-policy run
`36310571699`; both returned `PASS` with GitHub conclusion `success`.

Commands for the hosted inspection:

```bash
gh run-receptor inspect 36310571253 --repo uibcdf/pharmacophoremt --receptor=llm
gh run-receptor inspect 36310571699 --repo uibcdf/pharmacophoremt --receptor=llm
```

Next, resolve `uibcdf/pharmacophoremt#2`, declare SMonitor directly, review
the optional MolSysViewer path with DepDigest, and add focused boundary tests.
Keep the developer-tool evidence current when changing its CI environments or
run-inspection route. Update the central inventory only from verified results.

## Why

The existing CI proves that tests and the conformance workflow pass for this
commit. It does not prove that every emitted diagnostic renders or that an
optional dependency failure tells the user what to install. The two policy
states must therefore be recorded separately.

## What was refuted

The architecture guide describes DepDigest-backed optional dependencies, but
source inspection found only a configuration file and a direct optional
MolSysViewer import. A green six-cell CI matrix did not close the SMonitor
catalog defect; `CODES` still has the shape recorded in
`uibcdf/pharmacophoremt#2`.

## Resolution

### 2026-10-02 local implementation review

The local working tree now declares SMonitor and DepDigest directly, repairs
the catalog under `uibcdf/pharmacophoremt#2`, and guards optional viewer
construction with DepDigest. `tests/test_contracts.py` covers real catalog
rendering, missing MolSysViewer, exception reconstruction, invalid physical
inputs and preservation of a non-default unit policy. The native placed-pose
route uses explicit quantities and retains provider attribution. Its experimental
dependency pins and verification limits are documented in
`../placed_pose_workflow.md`.

Native application-level Ackredit participation is now implemented under #19,
using public capture, application-owned sessions and detached result references.
The real-provider guard is `tests/test_attribution.py`; its controlled Ackredit
revision and distribution limits are recorded in the owning report and cookbook.

The support-library review remains partial: legacy molecular paths and clean
published dependency closure are not established by these local guards. The CI source pins changed to support
the new tests; prior hosted results above do not validate this working tree.
No suite inventory adoption update is claimed.

Open for support-library work. The developer-tool review is adopted on the
evidence above; reassess it if maintained CI routes or published tool pins
change. Link the eventual support-library guards and final suite inventory
state when closing this issue.


## Current bounded support-library review — 2026-10-13

The 2026-09-27 findings and 2026-10-02 limitations above retain their original
source scope. At current source `e912093`, metadata directly declares ArgDigest,
PyUnitWizard, SMonitor and DepDigest. #2/#48 and the legacy facade/utility migrations
have their own archived resolutions; they are not reopened by this review.

The updated attribution and contract selection passes all 39 controls with public
providers on Linux/Python 3.14.8 and separately with routine development Python
3.14.7. Existing assertions observe authored SMonitor messages, host error codes
and reconstruction, invalid arguments, detached/persisted quantity records and
preserved non-default application units. The new viewer-absence control uses a
fresh process and an import finder that makes MolSysViewer unavailable, rather
than mocking DepDigest's availability answer. Import remains lazy and the actual
DepDigest boundary raises PHMT-E001 with its installation hint before any viewer
loads. This controlled absence test does not certify browser rendering or a
physically uninstalled provider's dependency closure.

Real Ackredit failure now crosses the molecular provider under both ordinary and
strict warning policies, preserving scientific outcomes, original exceptions,
application session and diagnostic evidence. See #19 and the
[original receipt](../evidence/public_attribution_review_20261013_summary.json).
The remaining molecular donor-H migration in #41 belongs to MolSysMT #375; no
molecular operation is reproduced in this review.

| Review | Executed evidence | Remaining limit |
| --- | --- | --- |
| ArgDigest | Invalid public input controls with real ArgDigest/Beartype | Not exhaustive argument/API coverage |
| PyUnitWizard | Fresh-process non-default policy and native persistence | No new interchange schema or all-provider unit audit |
| SMonitor | Authored catalog messages, reconstruction and actual cross-provider warning events | Provider diagnostic fallback internals stay with their owner |
| DepDigest | Direct declaration, lazy viewer creation and fresh-process controlled absence | Public 0.14.0 compatibility is observed; declared-registry adoption is separate and unnecessary for these current callers |
| Ackredit | Real capture, reused/portable records, absence and global tracking failures | PHMT public artifact and all-minor public receiving remain #19/#10/#23 |
| Developer tools | Actual accepted shared verifier checks eleven `e912093` hosted jobs | New test guards need their own next-head CI; #9's current PR receiving remains independent |

Support-library adoption remains **partial**, developer-tool adoption retains its
existing reviewed state. The original claim that only source-provider tests exist
is superseded by #55 and this bounded public receiving result; it is not replaced
by a full installed/public delivery claim. Central MolSysSuite #56 receives the
linked checkpoint; its registry is not edited in this component. No automatic
new dependency floor, source pin, public extra or policy adoption is introduced.

## Public 0.4.0 receiving observation — 2026-10-23

The [delivery receipt](../evidence/conda_040_delivery_20261023_summary.json)
qualifies the real Conda archive on eight installed cells with the declared test
tools, plus a separate normal public Linux/Python 3.14.9 receiving smoke. That
fresh environment contains ArgDigest 0.17.0, SMonitor 0.22.0, DepDigest 0.15.1 and
PyUnitWizard 0.28.1; it does not add the scientific test extras. Cached model
construction, native JSON recovery, units and payload origins pass.

With optional Beartype absent, stderr emits both a required-library error message
and the explicit type-check-disabled warning while the product controls succeed.
Retain this nonblocking diagnostic observation for ArgDigest/DepDigest owner
review under #6; it does not establish incorrect scientific output or justify a
local suppression/implementation, new dependency floor or broad support-adoption
closure. The two corrected one-off audit-script scope mistakes are documented
as consumer instrumentation failures, not provider regressions. #6 remains partial.

## New feature-capture contracts and legacy bypass boundary — 2026-11-11 UTC

#196 registers the two new public signatures with standard boolean
`skip_digestion=False` controls. A literal internal True bypasses only argument
digestion; native/capture validation remains mandatory. Existing get_features and
from_inventory signatures lack that explicit parameter. Ordinary public digestion
is retained to preserve those old signatures; no decorator unwrapping or alternate
bypass is introduced. Adding the legacy parameter needs a separately received
compatibility change under this still-partial adoption theme. ArgDigest correctly
forwards a bypass flag to the declared function; this is PHMT adoption debt, not
an upstream provider defect. The initial unsupported-flag attempt and correction
are retained in #196's evidence.

The [#196 source/owned receipt](../evidence/feature_capture_20261111.json) receives
this bounded correction/adoption with 394 cases per context, including all 28
attribution controls and both new poisoned-text policies. Public quantity-floor,
exact-owned origins and original no-new-credit references pass; the broader
partial theme and supported/public gates remain separate.
