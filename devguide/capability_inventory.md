# Current capability inventory

Development resumed on 2026-11-23 in `MolI_dev@3.14` through Forgejo. The
[current checkpoint](checkpoint.md) records the next action. The earlier workspace
transition is in the [November 20 handoff](pause_and_restart_20261120.md). GitHub access remains prohibited.

## Capability review — 2026-12-27

This map covers development source `3436eff`. **Established** means a reusable
operation with controls for the stated inputs. **Partial** identifies a usable
subset with a known gap. **Experimental** identifies a study or handoff with
limited evidence. **Pending** identifies a goal. **Delegate** identifies where
a general capability would belong. [Installed and public versions](../README.md)
have separate evidence. The dated entries below describe their own revisions.

| User task | Status and entry point | Limit that affects the answer |
| --- | --- | --- |
| Define, curate, save and reopen a hypothesis | Established · [native sites](native_constraint_semantics.md), [curation](pharmacophore_curation_workflow.md), [schema](native_schema.md) | Check evaluator support for each shape and the [fidelity report](persistence_fidelity.md) for exchange. |
| Describe a prepared ligand or observed contacts | Established · [model builders](../pharmacophoremt/modeler/__init__.py) including `from_ligand`, `from_interactions` and `from_interaction_collection` | Preserve the selected participant, recognized chemistry, source atoms and observation identity. |
| Infer common features from ligands | Partial · [aligned consensus](aligned_consensus_workflow.md), [cliques](aligned_clique_consensus_workflow.md), [rigid consensus](rigid_consensus_workflow.md) | Support depends on alignment, conformer set and finite search. Evaluate competing models separately. |
| Propose complementary sites from a receptor | Partial · [explicit projections](structure_based_workflow.md), [cached generation](public_receptor_generation.md), [exclusions](receptor_generation_exclusions.md) | A supplied projection and a direction supported by a generator have different provenance. Selection of a useful hypothesis remains open. |
| Model a flexible receptor | Pilot · [one model per structure](../docs/content/validation/flexible_receptors.md) | Receptor generation on four 181L occurrences. The three 187L MD frames support explicit geometric probes. Chemical qualification and comparative screening remain open. |
| Explain a supplied pose | Established · [`PoseEvaluator`](placed_pose_workflow.md), [5X72](../docs/content/validation/5x72_first_match.md) | Coordinates stay fixed. Inspect assignments, missing essential sites and vetoes separately from coverage. |
| Align features or screen supplied conformers | Partial · [rigid search](rigid_search_workflow.md), [refinement](rigid_refinement_workflow.md), [molecular ranking](seeded_ranking_workflow.md) | The triplet route requires three non-collinear essential centers. Exhaustion without a proved result leaves the score unresolved. |
| Run, interrupt, resume and read prepared work | Established · [`PreparedInput` and `screen_prepared`](public_prepared_screening.md), [plans and runs](public_prepared_runs.md) | Work records can repeat a compound. Preserve identities and denominators when grouping or interpreting ranks. |
| Reuse features or start from a public library | Partial · [retained features](prepared_feature_screening_journey.md), [local prepared inputs](../docs/content/user/chemical_libraries.md) | Three prepared PubChem3D records support a bounded example. General acquisition and index selection remain open. |
| Inspect and edit with Python and MolSysViewer | Partial · [PharmacophoreMT panel under Add-ons](viewer_addon_workflow.md), [edited caffeine task](guided_expert_journey_receiving.md#edited-caffeine-results--2026-12-27) | A browser edit, interrupted screening and saved inspection agree with Python for three prepared structures. First-time use and broad installed coverage remain open. |
| Evaluate a labelled cohort | Established · [metrics and validators](testing_and_validation.md#current-scientific-evaluation-apis) | Ties, failure handling, selection and exposure determine what can be inferred. |
| Validate receptor-based screening on ERα and BRD4 BD1 | Pending · [study admission](pending_proposals/qualify_receptor_screening_studies.md) | Resolve source, assay and cohort eligibility before testing a frozen method. |
| Annotate and filter fixed BindingMT poses | Experimental · [181L results](../docs/content/validation/181l_pose_annotations.md), [replay](receptor_ensemble_screening.md#benzene-filter-results--2026-12-27) | All 29 benzene poses and seven para-xylene poses verified. The filter retained 13 first-pose recoveries and abstained once. The other 34 para-xylene poses remain unassessed. |
| Compare receptor occurrences or prioritize placed structures | Experimental · [181L receiving](receptor_ensemble_screening.md#bindingmt-01-consumer-receiving--2026-11-30), [CDK2 transfer](../docs/content/validation/cdk2_inspection_transfer.md), [fixed donor site](../docs/content/validation/cdk2_fixed_sites.md) | The directed site reduced recovery on this panel. Five-choice rules remain study evidence. No general binding score follows. |
| Generalize receptor-relative pose generation or physical refinement | Delegate to BindingMT · [ownership and interfaces](pharmacophore_strategy.md#where-a-new-operation-belongs) | Keep retrospective controls reproducible here. Route new docking methods to their owner. |

The [scientific review](pharmacophore_strategy.md) sets priorities across these
tasks. The [accepted 0.x plan](roadmap.md#accepted-destination-a-mature-pre-10-0x)
retains the product and delivery criteria.

## Applied use at the December 5 checkpoint

The [capability report](../docs/content/about/what.md) describes the current
modeling, evaluation, prepared-library, persistence and Viewer workflows.
The [worked cases](../docs/content/showcase/index.md) link those workflows
to specific inputs and recorded outcomes, including ideal CCD ligands,
observed ERα structures, a Tox21 assay, three prepared PubChem3D records
and T4 lysozyme variants. They also link analytical controls and measured
retrieval, feature-reuse and saved-run costs. See the
[pause checkpoint](checkpoint.md#pause-and-applied-pilot--2026-12-05)
for the conditions on the next applied case.

## MolSysViewer addon after 0.7.0 — 2026-11-28

The PharmacophoreMT panel and Python addon support saved model display,
site selection by glyph, and confirmed work-plane authoring. Screening and
validation evidence can select exact results in floating cards and open
available poses in independent views. The addon reopens saved runs,
portable validation and verified BindingSite associations. The workflow
receipts record source, browser and selected installed cases on their exact
provider revisions. The next qualification covers a single selected
post-0.7.0 candidate across its declared workflows.
[Addon workflows](viewer_addon_workflow.md) ·
[Acceptance scope](viewer_addon_redesign_plan.md#acceptance-review-after-070) ·
[Resume here](checkpoint.md#resume-here--2026-11-28)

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

## Forgejo continuation and post-0.6.0 controls — 2026-11-19

Local work resumes via Forgejo under the [checkpoint](checkpoint.md) and
[transition record](forgejo_transition_20261119.md); GitHub remains unavailable
and must not be probed. Migration changes development continuity and report URLs,
not scientific capability. At the migration checkpoint, [#238](hypothesis_argument_controls.md) was the
latest completed increment, with 561 selected cases per context.

## 0.6.0 source tag delivered — 2026-11-14 local date

[Delivery](evidence/release_060_tag_delivery_20261114.json) records immutable
annotated 0.6.0 at qualified 327dcbb and successful exact-tag conformance. The
source release adds the native-feature lifecycle, symmetric comparison and
further argument controls described in the [source-cut record](release_0_6_0_source_cut.md).
This is a source-only milestone; public package 0.4.0, complete installed/public,
broader #6/#108 and biological/human/scale acceptance stay distinct. The prepared-native facade controls mentioned in the original tag handoff
have subsequent receiving; use the current checkpoint for pending controls. The central
event notice is [MolSysSuite #198](https://github.com/uibcdf/molsyssuite/issues/198).

## Final accumulated source qualified — 2026-11-14 local date

[Qualification](evidence/source_060_final_review_qualification_20261114.json)
accepts 327dcbb at scheduled 43607484734: all eight supported cells pass 3,703
cases, zero skips, 48 retained warnings and 128 exact qualified XML paths each;
reporting 3/18/9/163 and both administrative workflows pass. This includes
resolved Pandas ownership #206 and reuses the scheduled full execution.
[Preparation](evidence/release_060_final_preparation_20261114.json) receives the
coherent native-feature/comparison/argument-control scope, strict docs and a
private canonical 0.6.0 version/reader/CLI probe. The [source-only proposal](release_0_6_0_source_cut.md)
fixes the qualified target, with public tag/route selection still separate.
Public delivery remains 0.4.0; complete installed/public, biological/human/scale,
broader #6/#108 and stopped #148/#165 obligations remain independent.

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

The [complete interaction-control receiving](evidence/interaction_argument_controls_20261112.json)
adds267 exact-owned cases, actual public-provider controls and the producer
oracle correction#201 to the source slice below. This remains bounded API/support
receiving, with broader public adoption still partial under#6.

The [interaction argument-control increment](interaction_query_argument_controls.md)
adds explicit controls to three existing tools with267 source cases and nm/pm
recipes. Child scientific guards and definitions remain unchanged; the collection
uses known canonical internal calls. Broader public API adoption stays partial#6.

The [final reference-control receiving](evidence/reference_argument_controls_20261112.json)
adds the same272-case exact-owned evidence, actual public-provider controls and
the real staged fixture-data correction#199 to the source slice below. This
remains bounded API/support receiving, with broader#6 adoption pending.

The [reference-query control increment](reference_query_argument_controls.md)
adds explicit keyword-only skip controls to `from_feature_inventory`/`from_ligand`,
retaining native semantics.272 selected source cases and nm/pm composition pass;
the broader public-argument rule and remaining adoption stay under#6.

The [2026-11-12 H0/H1 analytical handoff](binding_interface_native_handoff.md)
adds native consumer inputs and117 scoped receiving cases for the existing
observed-interaction/composition/constraint tools. It changes no runtime API and
does not establish a BindingMT adapter or executed cross-component integration.

Reviewed 2026-11-04 against source base `1c6a03479bd0514a5d5988a8134b8359bca837b9`
and the scoped dispatcher contract overlay recorded in
[the receiving receipt](evidence/model_dispatch_contract_20261104_summary.json).
Owner: LMMV/dprada; audit items 2–3 and [#6](https://github.com/uibcdf/pharmacophoremt/issues/6).
This is a maintained product map, not a release, full API reference or predictive
validation certificate. Update the affected row when an entry point, scientific
contract or qualification boundary changes.

**Available** means an executable public route with named controls in its stated
scope. **Partial** means useful implementation with an explicit compatibility,
scientific or delivery limit. **Planned** means no qualified operational route is
identified here. Availability never implies experimental predictive accuracy.
Historical receipts retain their original revisions/environments; this review
executes only the selected dispatcher/compatibility controls.

The later [0.5.0 source cut](release_0_5_0_source_cut.md) qualifies the complete
controlled source suite at 2bff5dc (eight cells, 3,088 passes each), without a
new public package or a biological prediction claim. Later main commits and
the next [0.6.0 reconstruction proposal](archive/native_feature_reconstruction.md)
retain separate identities and qualification.

## Modeling routes

The later [#6 feature argument controls](feature_argument_controls.md) add
keyword-only `skip_digestion=False` to the existing extractor and native inventory
encoder. Default/False preserve their normal contracts; deliberate True requires
canonical inputs and keeps native/profile checks. [Source/exact-owned receiving](evidence/feature_argument_controls_20261111.json)
passes535 cases and31 actual public-ArgDigest0.17.1 controls per context, with
sixteen source/owned nm/pm guide blocks and strict docs. Full supported/public
receiving remains separate. Original #196 signature-preservation
claims below retain their earlier scope.

The [source-owned capture contract](feature_capture_provenance.md), #196, adds
`modeler.capture_features` and `FeatureInventoryPayload.from_capture`. Effective
requested/evaluated-empty coverage and observed original software are retained
separately from the unchanged native inventory and later serialization. The [receipt](evidence/feature_capture_20261111.json) receives 394 selected source/
exact-owned cases each, actual public PUW 0.28.1, 238 wheel payloads/183 source-equal
runtime bodies, twelve source/owned nm/pm guide blocks and strict full docs. Native
volume capture stays complete and classical persistence refuses it. Broader
qualification remains independent; the [0.6.0 scope review](release_0_6_0_scope_review.md)
selects no candidate or new tag.

The [native-v2 archive integration](native_feature_archive.md), #194/#195, adds
public record factories, explicit assembly, retained source/global-ordinal lineage
and guarded subset rebasing through the existing publication/recovery. Source
and its exact owned artifact receive
[312 selected controls each](evidence/native_feature_archive_20261111.json),
235 wheel payloads/180 runtime bodies, actual public PyUnitWizard 0.28.1,
source/owned nm/pm examples and strict full docs. Historical v1 remains original; no
cross-profile conversion, collection or molecular authentication is introduced.

The [standalone native payload producer](native_feature_payload.md), #195, is
implemented in development source: complete captured classical inventories,
explicit evaluated-empty/unobserved distinction, original maps/frame/state/
references, sealed quantities, cold metadata and fresh native reads. The
[receipt](evidence/native_feature_payload_20261111.json) receives 245 selected
source and exact-owned cases each under the actual public quantity floor,
including nondefault/first-activation policy and maximum admission. Source/owned
examples under nm/pm and strict full docs pass; 177 runtime bodies are source-equal.
Its later native-v2 integration above retains separate receiving; this adds no
collection, molecular authentication or public package.

Development after #193 also receives the
[first writer-owned archive](public_feature_archive_store.md): whole-generation
preservation, immutable candidates, expected-current publication and retained
attempt/linked recovery. The [source/owned receipt](evidence/feature_archive_writer_20261111.json)
receives 150 cases per context and executable guides. Later native-v2 admission/
assembly is received separately above; no new public artifact,
collection, source authentication or broad performance claim follows.

Development after source tag 0.5.0 adds
[`screening.reuse_feature_inventories`](native_feature_reconstruction.md), with
explicit historical profile admission, fresh quantity/native geometry validation
and full original inventories. [Source/owned and public-floor receiving](evidence/native_feature_reconstruction_20261111.json)
passes in the declared scope; full supported delivery remains independent. This
operation performs no molecular extraction or query/source authentication.

The package-level `pharmacophoremt.model` is a facade. Method names below are
exact strings; there is no automatic method selection or implicit preparation.
Every molecular input, selection, recognition, geometry or transformation belongs
to MolSysMT. Cached observations must correspond to the unchanged prepared source;
a user declaration alone cannot authenticate that identity.

[Published ArgDigest 0.17.1 receiving](native_io_argdigest_receiving.md), #82,
now protects literal keyword/source identity and activates four closed native
codec contracts with TypeError-compatible diagnostics. ArgDigest >=0.17.1 is
required; broader #6 and installed/public dependency closure remain separate.

| Public route | State and input contract | Output and scientific limit | Owning controls / contract |
| --- | --- | --- | --- |
| `model(..., method="reference-ligand")`; `modeler.from_ligand`, `from_feature_inventory` | Available for prepared ligand or cached native inventory | One query; feature presence does not establish binding importance | [Workflow](reference_ligand_workflow.md), [tests](../tests/test_reference_ligand.py) |
| `method="interaction-based"`; `modeler.from_interactions` | Available for supplied native observations and explicit ligand selection | One query from cross-boundary observations; contacts are not interaction energies | [Tests](../tests/test_pose_evaluation.py), [ionic](../tests/test_ionic_interactions.py), [aromatic](../tests/test_aromatic_interactions.py) |
| `method="interaction-collection"`; `modeler.from_interaction_collection` | Available for named compatible analyses on one prepared source/frame | One composed query; source maps, duplicate policy and observation coverage matter | [Workflow](interaction_composition_workflow.md), [tests](../tests/test_interaction_composition.py) |
| `method="complex-based"` (default); `ComplexBasedModeler` | Available as explicit cached-collection facade; requires ligand selection and collection | One query for one frame; list for multiple requested frames. No automatic complex preparation/detection | [Workflow](complex_based_workflow.md), [tests](../tests/test_complex_based_facade.py) |
| `method="structure-based"`; `StructureBasedModeler`, `from_receptor_projections` | Available for cached receptor inventory and caller-declared projections | One hypothesis in the cached frame, optional explicit exclusions. No pocket discovery or inferred optimal ligand pose | [Workflow](structure_based_workflow.md), [tests](../tests/test_receptor_projections.py) |
| `modeler.from_receptor_features` | Available in development source for explicit donor/aromatic generation and the experimental cached-carbonyl and aromatic-N profiles, with physical distance/radius choices, finite budgets and optional cached exclusions | Separate hypotheses, exact completion/omissions and independent zero-weight exclusions; experimental acceptors require native MolSysMT directions and explicit structure position/orientation. Aromatic-N receiving admits the provider's defined models2/3, not unsupported carboxylates. Cache consistency does not authenticate source. No molecular operation, pruning, ranking or biological qualification | [Original contract](public_receptor_generation.md), [carbonyl contract](public_cached_carbonyl_generation.md), [aromatic-N contract](public_cached_aromatic_n_generation.md), [exclusions](receptor_generation_exclusions.md), [carbonyl controls](../tests/test_cached_carbonyl_generation.py), [aromatic-N controls](../tests/test_cached_aromatic_n_generation.py), [replay case](../docs/content/validation/public_carbonyl_generation.md) |
| `method="ligand-based"`; `LigandBasedModeler` | Available with explicit `consensus_method="rigid"` or `"aligned_cliques"` and prepared ligand records | List of models, possibly empty. Legacy conformer-generation options accept only inert defaults; no implicit chemical preparation | [Tests](../tests/test_ligand_based_facade.py), [workflow](prepared_consensus_workflow.md) |
| `modeler.from_aligned_ligands` | Available as a direct tool, outside the generic facade's six method names | Reference-based consensus in a declared shared frame; reference dependence remains | [Workflow](aligned_consensus_workflow.md), [tests](../tests/test_aligned_consensus.py) |
| `modeler.from_aligned_ligand_cliques`, `from_rigid_ligands` | Available as direct tools with explicit support/search budgets | Joint-support hypotheses; rigid fits delegated to MolSysMT, no exhaustive conformational optimum | [Aligned workflow](aligned_clique_consensus_workflow.md), [rigid workflow](rigid_consensus_workflow.md) |
| `modeler.compose_pharmacophores`, `copy_pharmacophore`, `extract_pharmacophore`, `edit_pharmacophore` | Available for native hypotheses with declared source/frame relations | Composition and curation; no molecular copying engine. [Live-reference ownership is qualified under #60](live_reference_ownership.md) | [Composition tests](../tests/test_interaction_composition.py), [curation tests](../tests/test_curation.py) |

## Matching, evaluation and supporting surfaces

The [prepared-library feature recipe](../docs/content/user/prepared_library_features.md)
now composes existing capture/archive/native-reconstruction/model routes over
three original PubChem3D prepared snapshots. [Source/reused-owned receiving](evidence/prepared_library_features_20261111.json)
passes sixteen nm/pm blocks and four cold readers, retaining complete original
evidence without re-extraction. This adds no connector, collection, matcher/index,
new scoring result or activity/scale/human qualification.

| Public surface | State and demonstrated scope | Explicit limit / remaining work |
| --- | --- | --- |
| `screening.PoseEvaluator` | Available: fixed-pose typed-record one-to-one assignment, any-of Point/Sphere kinds, essential sites, weights, directions and exclusions; [contract/#79 controls](native_constraint_semantics.md) | Disk uses declared center/axis matching, not physical disk intersection. Geometry compatibility is not binding affinity |
| `RigidPoseSearch`; modular correspondence, placement, ranking and refinement tools | Available: finite rigid proposals with provider-owned fits; [search](../tests/test_rigid_search.py), [modular](../tests/test_modular_rigid_tools.py), [refinement](../tests/test_rigid_refinement.py) controls | `seeded_hit` is discrete search success; incomplete budget/coverage stays explicit. No global continuous optimum or docking engine |
| `ConformerScreening`, `VirtualScreening` | Available for explicitly supplied prepared frames and selected evaluation method; [conformer](../tests/test_conformer_screening.py), [facade](../tests/test_virtual_screening.py) controls | No hidden conformer generation. Failed evaluations remain unscored, not valid negatives; inert legacy parameters are not active algorithms |
| `screening.PreparedInput`, `screen_prepared` | Development source and bounded owned-wheel receiving: all-outcome incremental native evaluation with explicit work/source/occurrence maps; [contract/evidence](public_prepared_screening.md), [recipe](../docs/content/cookbook/prepared_incremental_screening.md), [controls](../tests/test_public_prepared_screening.py) | Preflight before source iteration; caller-owned readers; encounter order is not a global ranking. Public recovery/journal/collections and full supported installed/public/platform qualification remain separate |
| `screening.PreparedScreeningRun`, plan/expert resume; independent `pharmacophoremt_results` | [Versioned saved runs](public_prepared_runs.md), confirmed progress, interruption/resume, complete export and independent inspection;197 selected local cases, source/same-wheel owned installed recipes and normal editable receiving pass | Bounded Linux/Python3.14/source providers. New-format writing, explicit legacy reading and conservative binding are distinct; no snapshot authentication, cross-version scientific equivalence, multiwriter/power-loss or full public-platform claim |
| `validation.enrichment_factor`, `roc_auc`, `bedroc`; `RetrospectiveValidator` | Available: native tie-aware metrics and declared-label evaluation; [metric](../tests/test_validation_metrics.py), [retrospective](../tests/test_retrospective.py) controls | Metrics alone establish neither label validity nor external prediction. Independent protocol, leakage controls, baselines and uncertainty remain audit items 10–15/#66 |
| `validation.summarize_screening_run`, `compare_screening_runs`; `ScreeningRunView.work_items()` | [Single-run](saved_run_analysis.md) and [paired-run](saved_run_comparison.md) original-cohort analysis retain native evidence and separate pending/failure/upstream counts. #147 passes301distinct selected source cases and the same256original bodies/recipe in one owned installed artifact | Both complete arm summaries are materialized. Paired metrics use only common scored original samples, including zero scores; full source/public/platform, label/independence and biological qualification remain separate |
| `validation.LeaveOneOutValidator` | Partial: explicit modeler/evaluator orchestration and [native status/recall controls](../tests/test_virtual_screening.py) | Selects the first hypothesis; recall is internal self-consistency, not independent prediction. Grouping, model selection and leakage review remain necessary before a predictive claim |
| `Pharmacophore`, feature/shape objects | Available as native representation; Point/Sphere/SphereAndVector/Disk have [contract controls](../tests/test_native_geometry_contracts.py) | An exported shape class does not imply support by every matcher/serializer. Extension registration and richer relations remain planned |
| JSON/YAML; annotated SDF; RDKit/LigandScout/Pharmer translators | Partial across formats: implemented routes with [dispatch](../tests/test_io_dispatch.py), [SDF](../tests/test_io_sdf.py), [RDKit](../tests/test_io_rdkit.py), [LigandScout](../tests/test_io_ligandscout.py), [Pharmer](../tests/test_io_pharmer.py) controls | [First field/schema matrix](persistence_fidelity.md) records #75 reader validation and [#76 native schema/writer qualification](native_schema.md). Direct RDKit SDF container use is migration debt under #74 / MolSysMT #215. Generic `.sdf` loading is molecular MolSysMT conversion; annotated pharmacophore SDF uses `load_sdf` explicitly |
| `io.from_pharmer`, constructor and IO facade | [Supported Pharmer profile](pharmer_interoperability.md): enabled-point omission, vector activation and explicit warn/raise/ignore losses; same141source/exact owned wheel198cases pass with three ordinary profiles and complete P1driver | Required compatible fields only; optional/negated/size/unknown/settings meaning is reported rather than invented. Molecular delegation remains MolSysMT. External engine/export/perception/search equivalence and full supported delivery remain separate |
| Native Point center inspection | [Source/owned-wheel correction #142](native_geometry_inspection.md): canonical center alias, ordinary center/distance queries and empty (N,3) output | The same 338 library bodies pass in source and one owned Linux/Python3.14 wheel; full supported gates remain separate |
| `io.to_rdkit`, `io.load_rdkit` | [Source/owned-wheel projection](rdkit_projection.md): default point/fixed-radius routes, explicit sphere/radius exchange and detached field/loss/default reports | Same214 bodies pass in one owned Linux/Python3.14 wheel; public/full-platform gates remain separate. Field retention does not imply matching/embedding equivalence or pair-bound inversion |
| `attribution`, `attribution_report` | Partial delivery: optional scientific provenance and detached records implemented; [controls](../tests/test_attribution.py) | #19/#23 retain public-provider/installed qualification; recorded branches are distinct from reviewed literature |
| MolSysViewer rendering/addon | Partial integration with existing source payload/render paths | Browser acceptance remains #58; addon is deferred by maintainer priority, not represented as absent code |
| Public package/platform support | Separate delivery axis under #10/#23 | Existing public 0.4.0 and its exact installed receipts do not qualify every later source commit or all provider combinations |

The [public feature exercise](public_feature_usability_receiving.md) prepares
novice/API-user receiving:24 technical task instances plus six cold checks pass
in source/reused-owned and nm/pm, with unchanged 183 runtime bodies and strict docs.
Human participants remain zero; the [unfilled sheet](templates/feature_archive_observation.md)
keeps actual completion/assistance/timing observations separate from automated
readiness. The broader #108 usability gate remains open.

## Planned capabilities and provider boundaries

The generation roadmap remains prospective. `.h5phmt`, general dynamical/MSM
pharmacophores, covalent/peptide/water-specific workflows, AI methods and native
accelerated/distributed backends have no qualified public route in this inventory.
Do not present the layouts in [I/O planning](io_and_formats.md) or advanced roadmap
chapters as implemented functionality. `Modeler` is an abstract scaffold, not a
seventh working method.

MolSysMT owns molecular preparation, chemistry, inspection and general molecular
calculations. Its missing capabilities go to its issue board (#323 and other
bounded receiving gates retain their original scope); PHMT must not fill them
with local molecular routines. Pocket analysis belongs to TopoMT, docking to
BindingMT and molecular rendering to MolSysViewer. Check the specific provider
contract and evidence for each integration.

## Dispatcher contract and next checks

The scoped ArgDigest declaration reads admitted keyword names from the actual
PHMT endpoint signatures. It keys on `method`, adds the builder's frame argument
for complex/structure routes, and admits the union of the two ligand consensus
routes. The ligand facade still enforces its narrower `consensus_method` contract
and compatibility restrictions. This is PHMT option routing, not a molecular
option registry. Adding an endpoint parameter updates admission automatically;
a new method still requires an explicit scientific route and tests.

`system` and `mol_sys` are the existing aliases of `molecular_system` at this
facade. Declared normalization rejects simultaneous names instead of silently
overwriting an input. It is scoped here; other callers retain their current hook.
Unknown keywords now raise ArgDigest `UnknownArgumentError` before endpoint work.
Unknown methods retain their existing `ArgumentError`; with explicit digestion
bypass the dispatcher retains `NotImplementedError`. Mandatory scientific checks
inside the builders are unchanged. `skip_digestion=True` is a deliberate internal
bypass, not a claim that arbitrary calls have been validated.

The [new contract guards](../tests/test_model_dispatch_contract.py) use endpoint
spies to verify boundary order/identity; existing real molecular workflow tests
provide the separate compatibility controls. They do not test predictive utility.

Current follow-up (2026-11-06): native persistence, ownership, merge, constraint
semantics and facade contracts retain their separately qualified source scopes.
The [receptor sensitivity matrix](receptor_sensitivity_protocol.md),
[prepared-source extension](prepared_receptor_sensitivity_protocol.md) and
[cached-generation pilot](receptor_hypothesis_pilot_protocol.md) remain analytical
or preparation controls, not biological studies. Cached exclusions are already
implemented under [#88](receptor_generation_exclusions.md), and the explicit
[aromatic-N profile](public_cached_aromatic_n_generation.md) is received under
#105 with250 unique selected passing controls. These counts retain their own
original producers and must not be added across overlapping selections.

Next scientific work is the separately declared source/cohort and preparation
admission under [#103](pending_proposals/qualify_receptor_screening_studies.md),
including #66's original ERalpha methods and #106's BRD4 qualification. Required
carboxylate/environmental-H and molecular/grouping gaps stay with MolSysMT
#375/#323/#447; optional pocket receiving stays with TopoMT #101. Broader #6
contracts, SDF ownership #74/MolSysMT #215 and public source/installed/package
qualification remain independent. The [checkpoint](checkpoint.md) identifies
the current next action; the dated sections below preserve their earlier scope.

## Persistence review — 2026-11-04

See [field/schema and ownership review](persistence_fidelity.md): #75 reader
validation is fixed with 207 focused checks; #74 explicitly tracks unqualified
SDF-container ownership until a public MolSysMT record/property API is received.

## Native schema/writer receiving — 2026-11-04

[#76 native contract](native_schema.md) records tagged JSON/YAML schema/field
admission, legacy compatibility and validation/encoding before destination opening.
265 focused controls pass. SDF private payload/container unchanged, with #74 /
MolSysMT #215 still pending. Remaining format-specific fidelity is separate.

## Ownership receiving — 2026-11-04

#60's [contract](live_reference_ownership.md) qualifies existing independent native
curation data, intentional live molecular references and explicit public MolSysMT
eager copies. 199 focused source controls pass, with no runtime/provider/floor
change or installed claim. Legacy Pharmacophore.merge remains separate #77.

## Merge facade received — 2026-11-04

[#77 contract](pharmacophore_merge.md) migrates legacy merge onto the existing
public keep-policy composer. Metadata from both components is retained;
independent sites and explicit frame/provenance/score behavior replace the old
shared-site/empty-metadata result. Molecular source remains an intentional live
reference; no molecular copying or new scientific composition method is added.

## Nested constructor receiving — 2026-11-04

[#6/#78 contract](nested_facade_contracts.md) records method-specific native
constructor admission and explicit local VirtualScreening skip controls. 167 source
controls pass; methods/scoring/cache/scientific constraints remain. Broader batch/
public provider/installed receiving stays separate. No molecular options registry
or new scientific backend is introduced.

## Native constraint interpretation — 2026-11-04

[#79 contract](native_constraint_semantics.md) makes any-of feature lists and
unique typed-record capacity explicit. Shared atom membership across distinct
roles is permitted; donor-H identity was already retained. 368 focused controls
pass, including 40 new semantics/provenance/persistence cases. Result criteria
are additive; the assignment algorithm, defaults and molecular provider are
unchanged. Audit 8–9 remains partial outside this bounded native slice.

## Consensus support/redundancy receiving — 2026-11-04

[#80 review](consensus_support_review.md) compares native reference, aligned-clique
and pivot-rigid methods with 126 selected passing controls (28 new). Reference
support is per site; clique/rigid hypotheses require common supporters, with rigid
scope per layout. Known input repetition changes counts/means, not unit weights.
No runtime/helper/provider or dependency source changes. Existing independent
oracles stay green; broader audit 8–9/13 and biological balancing remain partial.
Next define bounded development-only sensitivity/ablation (12) without holdout use.

## Native diagnostic receiving — 2026-11-04

[#81 contract](native_io_diagnostics.md) and
[receipt](evidence/native_io_diagnostics_20261104_summary.json) add coded owned
native I/O refusals (PHMT-E108/E109) while preserving ValueError/TypeError catch
compatibility, data admission and original parser/provider/filesystem errors.
243 selected cases pass; exact concrete types/wording migrate explicitly.
#6 dependency declarations align nglview and the existing direct PyYAML codec.
No native schema, scientific algorithm, molecular/SDF implementation or installed/
public qualification change; broader ArgDigest admission remains separate.

## Native batch admission consolidated — 2026-11-05

[#99](https://github.com/uibcdf/pharmacophoremt/issues/99) qualifies a bounded
item 3/#6 contract improvement: unknown/wrong-method/literal kwargs options fail
before native input consumption even for empty batches. Nine definition-owned
ArgDigest contracts preserve scientific ASTs, method-specific frames, pose IDs,
failure causes and facade cache order. [Contract](native_batch_contracts.md) and
[receipt](evidence/native_batch_contracts_20261105_summary.json) retain original
failures/two corrected scoring fixtures and 206 unique passing final selectors
(45 new), with public-prefix/modern-source scopes kept separate. Serial one-CPU/
1-GiB/no-swap/low-priority resource limits are verified from actual processes.
No scientific model, molecular implementation, provider/floor or release change.
Item 3/#6 remains partial: next review saved-result/retrospective admission;
provider delivery, broader science and #9/#10/#23 full gates remain separate.
