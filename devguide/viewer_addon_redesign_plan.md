# PharmacophoreMT addon redesign and implementation plan

Design for review, 2026-11-24.

## Studio presentation redesign — 2026-11-30

The baseline is `e0cd86d`. PharmacophoreMT registers **Models**, **Build**,
**Evaluate**, **Screening** and **Results** in the host header. The existing
`pharmacophore` panel ID remains the entry for Models. The active panel mounts
its task controls while the shared action adapter resolves their native
inputs and results. MolSysViewer supplies the tab navigation, dock and popup
containers. [Panel declaration](../molsysviewer_pharmacophoremt/addon.py)

Models opens native JSON and browses registered revisions by name. The active
row expands to a bounded sample of native sites, with controls for each site's
registered drawing. The companion disclosure retains exact site evidence,
including BindingSite provenance, and the advanced display settings. Loose
or caller-attached drawings keep their own controls and ownership. Build and
Evaluate reveal only the selected method's options and keep source review
and its pending action together. Screening holds the controls for a prepared
request. Results holds the saved work, comparisons, validation and replay.
[Cookbook](../docs/content/cookbook/viewer_addon.md)

The shared stylesheet inherits host typography, uses scoped containers and
lets fields and actions wrap at narrow widths. Input drafts and open
disclosures are retained in memory by view, document and task. The active
model selection follows the tasks in that document. Each mount acquires its
own review and presentation handles. Pending reviews, uploaded files and
unpresented views follow the widget lifetime. Durable results keep their
existing workspace ownership.

The focused source selection passed all 78 addon tests. Chrome 158 and
JupyterLab on Python 3.14.10 exercised all five tabs, opened a native query
on an empty canvas, focused and toggled one registered site after loading a
prepared molecule, submitted a reviewed placed-pose evaluation and recovered
the Build draft. The Models body fit the 320 px test container. A panel-only
popup mounted Models and Build and retained a separate draft from the notebook.
This used the local MolSysViewer checkout at `4f11fb4c` with its existing working changes
and `viewer.js` SHA-256
`bef63394af2750106a24d93aecec380feaa6ca22471eabdbe4982b88da6e0838`.
MolSysMT was `a8bf1f17a`. The tests used one CPU and one numerical thread.
The source selection took 46.83 s and peaked at 524,996 KiB RSS with a 3 GiB
per-process limit. The standard Sphinx build passed with `-W`. With `-n -W`,
both the baseline and the redesign reported the same 26 API type references.
The browser used a separate profile and loopback Jupyter server. Logs and
the live harness are in `build/phmt-addon-studio.GaCboPTF/`. Its `live-11.log`
records the successful browser run, and `models-popup.png` shows its Models tab.

## Product goal

The addon makes an existing MolSysViewer view a workspace for pharmacophore
visualization, authoring, modeling, screening and validation. Users can bring
their own models and draw sites directly. They can also work from the MolSys
already in the view and inspect intermediate and final results throughout a
workflow. An empty view can open and display a model by itself.

In the Studio/Add-ons card, select Add-ons and open PharmacophoreMT. Its panel
organizes the work by task. The Python API binds to the same view through
`view.addons.pharmacophoremt`. The target for a mature 0.x addon is
coverage of the supported end-to-end PharmacophoreMT workflows in both
interfaces. Both expose the choices that affect results, the effective inputs
and the evidence needed to reproduce a run. The Python API also exposes
composable steps and native objects so users can bring their own scripts,
inspect intermediate results or integrate another tool. [Roadmap](roadmap.md#accepted-destination-a-mature-pre-10-0x)

## Starting point

The distributed addon discovers one summary panel and renders one attached
model with spherical sites. It tracks the exact shapes it owns and already
distinguishes absent, empty and unreadable models. The separate cached batch
path received explicit length quantities and preserved caller tags in #192.
The linked-system `Pharmacophore.show()` entry point and addon browser receiving
have their own pending checks. [Minimal addon evidence](viewer_addon_workflow.md) ·
[Cached batch evidence](archive/molsysviewer_cached_overlay_contract.md) ·
[Forgejo #193](https://git.uibcdf.org/MolI/pharmacophoremt/issues/193) ·
[Browser receiving](pending_proposals/live_viewer_addon_browser.md)

The present MolSysViewer source supports workspaces on empty, shape-only and
molecular scenes and provides a state factory for view-scoped addon APIs.
The October host fixes covered both workspace access and first-shape framing.
Actual PharmacophoreMT/Jupyter receiving verified visible Render and Clear,
remounting, both popup types and preservation of a caller-owned sphere. Use
that evidence as the baseline and repeat the visible checks on the selected
redesign pair. [Host framing and PHMT receiving](https://git.uibcdf.org/MolI/molsysviewer/issues/229) ·
[Browser and notebook evidence](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/devguide/archive/shape_only_geometry_not_visible.md)

The other addons inform individual design choices. MolSysMT demonstrates a
task-oriented GUI backed by a broad scientific API. ElastNetMT demonstrates
separate model, overlay and export controls, and checks applicability before
reusing cached results. BindingMT keeps pose identity, list position, rank and
score distinct. TopoMT labels the index spaces used to link results to the
scene. [MolSysViewer addon API](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/developer/addons.md) ·
[Empty-view and popup contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/devguide/addon_panel_widget_contract.md) ·
[MolSysMT tools](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/devguide/molsysviewer_addon.md) ·
[ElastNetMT addon](https://git.uibcdf.org/MolI/elastnetmt/src/commit/512698191478d021fda41bf750ebd79e1c806ce1/devguide/elastnetmt_addon_follow_up.md) ·
[BindingMT pose display](https://git.uibcdf.org/MolI/bindingmt/src/commit/8e6dc1d424c6814a21d5da3e0c76bbfd496c1fe0/molsysviewer_bindingmt/_presentation.py) ·
[TopoMT index spaces](https://git.uibcdf.org/MolI/topomt/src/commit/04e71ad0a09f8352d8d3b2e051146a2481477a82/molsysviewer_topomt/index_spaces.py)

## Ownership and shared operations

PharmacophoreMT owns site semantics, scientific methods, scores and native
files. Its addon adapts those public tools to a view and coordinates the
workflow. MolSysMT owns molecular selection, preparation, state and index
mapping, and structural geometry. MolSysViewer owns interaction, shapes,
layers, rendering, window lifecycle and managed scene synchronization. Use
BindingMT for saved binding regions and their regional associations. Receive
TopoMT pockets and other companion results through their owning public
contracts when a concrete workflow needs them. [Suite responsibilities](../MOLSYSSUITE_GUIDE.md#component-responsibility-map) ·
[Viewer product boundary](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/devguide/core_and_addon_boundary.md)

Studio is MolSysViewer's native workspace in the Studio/Add-ons card.
PharmacophoreMT owns the body of its registered panel under Add-ons.
Use the public addon contract for rendering and interaction. The card and
its Studio workspace belong to MolSysViewer.
[Panel ownership contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/devguide/addon_panel_widget_contract.md#design-constraints)

Put reusable workflow operations in the public PharmacophoreMT API and
reuse the supported MolSysSuite provider APIs for their own operations.
Prepared artifact capture, local execution and verified saved reading work
from Python without a viewer. The addon owns view input selection, interaction,
review state and presentation. Receive molecular source acquisition and
preparation through the provider boundary. Use the same public entry points
from the PharmacophoreMT panel and independent scripts.

Register one API per view with the host's `state_factory`. Addon panels,
context-menu actions and Python call the same addon operations. Those
operations resolve explicit inputs, call the public scientific tool, return
its native result and project to the scene when requested. Keep the scientific
object, a view's model and result references, and each window's drafts and
widget state separate. Use stable model, revision, result and overlay
identities as needed. A display row or a shape tag can resolve a site through
its model revision and local index. Atom indices use their declared molecular
space and provider correspondence.

Keep discovery, per-view enablement and panel mounting explicit. The host
can create a registered addon's namespace lazily before its workspace is
enabled. Keep that factory free of rendering and computations. Distinguish
live-view operations from detached scientific calls and check view lifetime
when binding an action. Preserve established Python rendering calls without
requiring the user to open the addon panel. [View addon manager](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/addons.py#L1185)

Displaying a caller-owned model projects the fields supplied for that
operation. An explicit refresh can read later changes. Registering a model
for authoring creates an independent native revision of its scientific fields
through the public copy contract. That copy can retain a live molecular
reference, so record the source and structure separately any time they affect a
result. Use the model revision in an evaluation or run and keep that revision
available after edits. Bind edits to their reviewed base revision so a stale
panel or Python edit can be reviewed again before applying it. [Model copy and molecular reference ownership](live_reference_ownership.md#ownership-choices)

Use explicit wrappers where view context, presentation or orchestration adds
value. Preserve native return types, options, units, failure semantics and
attribution. Keep conversion in PyUnitWizard, diagnostics in SMonitor and
optional provider loading in the existing dependency boundary. Public addon
callables use ArgDigest with explicit `skip_digestion=False`. Bypassing argument
preprocessing on one call leaves scientific checks and independent provider
admission active. [Modular tools and ownership](../MOLSYSSUITE_GUIDE.md#modular-reusable-tools)

## Inputs from an existing view

Offer **Use this view's system** and **Use active selection** in molecular task
forms. Show the selected atoms, coordinate structure and effective chemical
state before calculating. Seed a new draft from the displayed structure and
selection when the user asks for them. Permit explicit overrides and multiple
caller-supplied sources when the method requires them. A linked Python
operation can read `view.molsys` through the host's public system-read boundary.
An empty view still accepts a saved model, standalone sites and independent
scientific inputs. Use `view.load_blocks` when the user chooses one of
several loaded source occurrences. Preserve its source identifier and the
resolved atom and structure correspondence. A region tag can change
independently of the molecular source. Distinguish a right-click target from
the active selection and from a saved selection. The panel's
`viewer.context` summary is useful for affordances. Resolve scientific
membership, structure and chemical state on the Python side. [Loaded sources](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/viewer/load.py#L36) ·
[Selection and context menu](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/user/viewer/context_menu.md)

Resolve and record the molecular source, atom selection, structure, chemical
state, units and applicable correspondence. Bind an addon panel draft to the values
it displayed for review. At submission, revalidate the target, revisions and
resolved values through the host's public read boundary. A changed selection,
structure or state requires another review or an explicit decision to use the
original verified input. Use independently owned or verifiable saved inputs
for long-running work. Before attaching source-based geometry, verify the
current scene against the input that actually produced the result. A suitable
provider map can associate it with another scene after explicit review.
Otherwise the result remains inspectable in its recorded context or an
independent view. Managed edits provide host notifications. Direct molecular
mutations require explicit reconciliation before reusing a bound result.
Observe `on_frame_change` and managed sync notifications to invalidate or
refresh drafts. Use the reported structure index as context and verify visible
geometry separately. Limit the managed read to resolving inputs or bounded
reads. Release it before long work on a verified independent input and
recheck applicability when presenting that result. [Live references](live_reference_ownership.md) ·
[Viewer read and synchronization API](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/developer/addons.md#coordinating-scientific-edits) ·
[Structure change callback](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/viewer/interaction.py#L161) ·
[Viewer panel state isolation](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/developer/addons.md#3-panel-state-isolation)

### Molecular readiness and preparation

Show the requested state policy and its resolved state separately. MolSysMT
can inspect the reference, an explicit state index or the association of a
chosen structure. Display an ambiguous reference or absent association as
such. Resolve a chemistry-dependent selection under the same state policy
and structure that the scientific operation will use. [Native selection](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/basic/select.py) ·
[State resolution](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/docs/content/user/tools/physchem/get_chemical_readiness.md#choosing-a-chemical-state)

Expose optional input inspection through the qualified provider's
`physchem.get_chemical_readiness` and `get_hydrogen_inventory`. Show relevant
coverage, missing or conflicting fields, indexed hydrogens and bonds crossing
the selection boundary. A report describes stored evidence. The chosen
PharmacophoreMT method still determines which inputs it admits. Offer
preparation as a separate MolSysMT operation when needed. Keep the prepared
result independent until the user selects it. Treat pH-based preparation and
fixed-state hydrogen materialization as distinct operations with their own
inputs, effects and engine requirements. [Chemistry coverage](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/docs/content/user/tools/physchem/get_chemical_readiness.md#reading-coverage-and-evidence) ·
[Hydrogen inventory](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/physchem/get_hydrogen_inventory.py) ·
[Hydrogen preparation modes](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/build/add_missing_hydrogens.py)

Keep the selected region, the recognition context and the retained sites
explicit. An extracted subset can cut covalent context. Use the intact
prepared source for recognition when the provider needs it. For hydrogen
bond site recognition, the provider matches the full graph and retains donor–H pairs with
both atoms selected. An explicit context expansion can include an already
present H while preserving the original region. When a workflow uses derived
inputs, compose admitted native map reports with `compose_atom_maps` and
retain the original reports. Generated atoms have no pre-generation source
identity. Check source, structure and state separately from atom-axis
correspondence. [Native extraction](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/basic/extract.py) ·
[Hydrogen-bond site recognition](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/interactions/hbonds/get_hbond_sites.py) ·
[Atom-map composition](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/basic/compose_atom_maps.py) ·
[Case H](archive/binding_site_regional_case.md)

## Site placement and scene display

Allow **Open pharmacophore** and **Add site** on an existing view and on an
empty canvas. Accept a native model, a supported file or independently supplied
sites. Attach external geometry in a declared coordinate system. If its mapping
to the current system is unknown, allow viewing the original coordinates as
independent geometry, or let the user supply an explicit association or
alignment. Place sites in a named overlay with independent visibility, color,
opacity, labels and focus controls. Support more than one model or draft in the
same view. Preserve the existing molecular scene, camera, selection and
unrelated overlays during ordinary add, update, hide and remove operations.
An explicit focus action can move the camera to a site or layer.

Choose chemical features and geometry through separate controls. Start with
Point, Sphere, SphereAndVector and Disk in the model editor. Qualify their
display on the selected host and keep a Point marker's display size separate
from matching options. When a model contains geometry without a qualified
projection, preserve its native fields for inspection and show which sites
are absent from the overlay. Add Cylinder and GaussianKernel with contracts
for their endpoints, radius or sigma. Qualify other public shapes individually.
Label a Gaussian contour and other approximate displays explicitly. Show
evaluator compatibility and export fidelity before using a model for
screening or converting its format. [Scientific constraints](native_constraint_semantics.md) ·
[Format fidelity](persistence_fidelity.md)

The placement editor offers three routes. Python accepts the same resolved
geometry and provenance and can construct a site without a canvas gesture.

| Placement | Interaction and required data |
| --- | --- |
| Molecular selection | Choose an atom, selection or explicit center rule on the visible structure. Use two selected points for a direction or three for a plane when the geometry requires it. Preserve the resolved geometry, source atom identities and structure. |
| Coordinates | Enter centers or endpoints with units, and a direction, normal and positive dimensions where applicable. The same route works without a molecule. |
| Free placement | Use a visible work plane or an explicit depth rule to place a point in space. Preview translation, orientation and size controls with editable coordinates before committing. Qualify the public host interaction for continuous placement and dragging. Raise a concrete gap with MolSysViewer if this requires a new general capability. |

For molecular anchors, use MolSysMT's `structure.get_center`, `get_vectors`
and `get_least_squares_plane` with the resolved indices and structure.
Pass the Cartesian no-imaging choice
explicitly where the tool takes a PBC option, consistent with native
PharmacophoreMT feature geometry. Keep endpoint order for directed vectors
and validate degeneracy for a plane. A fitted plane supplies geometry for a
user-chosen site. Aromatic recognition remains a separate chemical operation. [Native vectors](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/structure/get_vectors.py) ·
[Native planes](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/structure/get_least_squares_plane.py)

The reviewed `AddonToolModeSpec` is registered as metadata. The live addon
summary has no tool-mode dispatch, and the empty context-menu event supplies
screen coordinates. Treat free placement and dragging as a separate Viewer
integration. A reusable host capability would provide placement in molecular
coordinates under a declared plane or depth, scoped gesture handling in the
originating canvas, and cancel and cleanup on navigation or closure. Exercise
coordinate entry and molecular anchors independently of this work. [Addon tool-mode declaration](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/addons.py#L432) ·
[Live addon summary](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/viewer/panel_mode.py#L389) ·
[Context-menu payload](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/js/src/managers/viewer-controller.ts#L368)

Preview uses temporary graphics. Cancel discards those graphics. Confirm adds
the sites to a visual layer or saves an independent model revision with manual
origin and any anchor information. Use native constructors and composition
for new sites and native curation for radius, sigma, weight and essential
edits. Qualify a reusable PharmacophoreMT curation operation for replacing
site geometry or feature fields where the existing tools lack that contract.
Keeping a model revision also gives the user a way to recover from an edit
independently of scene undo. Use fixed coordinates as the initial hypothesis
placement policy. A trajectory-following overlay resolves the current
coordinates through the host under its declared display anchor rule. [Native curation](../pharmacophoremt/modeler/curation.py)

Render with public MolSysViewer shapes and layers, batching compatible
geometries. Dispatch by the native geometry, with its own direction, normal
or dimensions. MolSysViewer's corrected `add_interaction_sites()` mesh
draws a disk for an aromatic glyph with an explicit normal. The addon offers
that display by request and uses an oriented ring by default. The native Disk
defines matching and persistence. The panel identifies the chosen projection
and uses the host's opacity fields.
[MolSysViewer #361](https://git.uibcdf.org/MolI/molsysviewer/issues/361) ·
[Ring geometry](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/shapes/rings.py#L57)

Use `view.attributed_to("pharmacophoremt")` for owned scene objects and
retain their handles, distinct object and layer tags, and model revisions.
Attribution is informational. The user can rename, move or delete such
objects using MolSysViewer's native Studio controls. Undo can restore visual
state. Reconcile the addon's overlay list against current scene records before
updates and cleanup.
Preserve unrelated layer members. Keep model revision recovery as the
scientific undo path. Keep pointer previews transient. Viewer history can
coalesce repeated updates to the same object and operation while retaining
separate entries for distinct scene edits. Validate replacements before
submitting them and retain the previous complete representation where
staging is supported. Verify
failure behavior on the real host. If a draw fails after successful science,
retain the native result and retry only the visualization. [Scene ownership](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/tests/test_scene_object_owner.py) ·
[Scene history](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/scene_history.py#L80)

Select a site reliably from the model list and highlight its owned geometry
first. A batch's glyph label identifies a feature kind. Qualify round-trip
picking by stable site identity before enabling an edit from that pick.
MolSysViewer's triangle and tetrahedron paths already carry group-level
`entity_refs`, providing a precedent for a public per-glyph reference
contract. Request that capability from Viewer if a qualified batch path
needs it. [Glyph labels](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/js/src/shapes/index.ts#L1664) ·
[Shape pick payload](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/js/src/managers/viewer-controller.ts#L273) ·
[Public entity references](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/tests/shapes/test_shapes.py#L357)

## PharmacophoreMT panel under Add-ons

Begin with a searchable model list and direct open, add-site and build actions.
Keep the selected model and its source context visible while switching tasks.
Use progressive disclosure for scientific options. Keep a draft available after
failed validation and put the required correction next to the affected field.
Context-menu actions open a task with the selected target as a draft input.
Display enough settings to review meaningful defaults before submission. Show
why an operation is unavailable for the current inputs and how to supply the
missing prerequisite. Track each enabled workflow against its native method,
admitted inputs, host capabilities and matching Python and panel tests.

| Addon panel task | Public PharmacophoreMT work | What the user can inspect |
| --- | --- | --- |
| **Models and manual sites** | Native model readers, `InteractionSite` and public copy, composition and curation tools. | Several models, site shapes and constraints, visual filters, variants and source atoms. Link list selection to the scene and support the reverse link where the host supplies stable picking identity. |
| **Build from one ligand** | `modeler.get_features`, `from_feature_inventory` and `from_ligand` on a prepared ligand structure. | Recognized families, source atoms, chosen sites and the resulting model. |
| **Build a consensus** | `modeler.from_aligned_ligands`, `from_aligned_ligand_cliques` or `from_rigid_ligands` on prepared ligand records. | Accepted inputs, supporting ligands per site, alternative hypotheses and search limits. |
| **Build from a receptor or complex** | `modeler.from_receptor_projections`, `from_receptor_features` and exclusion tools for receptor features. Use `from_interactions` or `ComplexBasedModeler` for supplied or named observations. | Source features or observations, selected projections, omitted participants and explicit exclusions. |
| **Evaluate or compare** | `screening.PoseEvaluator`, `RigidPoseSearch`, `ConformerScreening` and `compare_pharmacophores` with the structures and geometry admitted by the method. | Original and candidate poses, assigned and unfilled sites, distances and angles where available, exclusion vetoes, score definition, limits and completion. |
| **Libraries and screening** | `screening.screen_prepared` for incremental results or a prepared run plan and `PreparedScreeningRun` for saved work. | Source and occurrence identities, preparation, query revision and settings, followed by progress, failures and recoverable checkpoints. |
| **Results and validation** | `ScreeningRunView`, public summary and comparison tools, `validation.RetrospectiveValidator` and `LeaveOneOutValidator`. | Bounded result pages, explicit ranking, saved pose geometry when available, and cohort metrics with evaluated denominators. |

For an associated BindingSite, distinguish original membership, expanded
recognition context and retained projections. Verify provenance and mapped
source atoms with Case H. Qualify capture and saved association within their
published bounds. Use the ordinary inventory workflow for other admitted
receptor inputs. [Modeling capabilities](capability_inventory.md#modeling-routes) ·
[Case H handoff](archive/binding_site_regional_case.md) ·
[BindingMT saved association](https://git.uibcdf.org/MolI/bindingmt/src/commit/8e6dc1d424c6814a21d5da3e0c76bbfd496c1fe0/devguide/binding_site_pharmacophore_association.md)

Start coverage with this table. For each task, record the supported method
and options, prerequisites, Python entry, panel steps, visual evidence,
save and replay behavior, and acceptance case. Mark partial coverage and its
owner in the plan or linked workstream. A workflow is ready in both interfaces
when each can make the same meaningful choices and reach the same native
scientific result, with a way to inspect and recover it. Demonstrate the first
two journeys early and gather user feedback while the navigation and forms are
still easy to change.

For a result with independent molecular coordinates, use
`view.addons.manager.presentations` on hosts that advertise a destination.
Prepare the result in the host-supplied view and present it on request.
Retain the scientific result if presentation fails, close discarded
unpresented views, and let the host manage the lifetime of presented
views. For conformer results indexed by the loaded structures, consider
`view.trajectory_plot` with the verified structure correspondence and retained
calculation details. Use result tables and cohort plots for rankings and
validation metrics whose axes are work items or thresholds. [Independent result views](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/developer/addons.md#presenting-an-independent-result-view) ·
[Trajectory plot](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/user/overlays/trajectory_plot.md)

## Python API

Keep the addon namespace discoverable with useful signatures, docstrings
and examples. Provide enough operations to reproduce all qualified panel tasks,
bring results produced directly by the scientific package, and show or inspect
intermediate results independently of how they were produced. The namespace
names below describe the proposed interface. Set exact signatures against the
host and native contracts during implementation.

| Proposed namespace | Main responsibilities |
| --- | --- |
| `scene` | Show native models, loose sites, feature inventories, projections, correspondences and accepted poses. Style, focus, update and remove addon-owned overlays. Present independent result views through the host when useful. |
| `models` and `io` | Register or retrieve native models and variants, inspect and curate sites, compare models, and read and write the qualified native or exchange formats. Keep visual-only operations available without registering an editable model first. |
| `modeler` | Expose the relevant native construction, feature recognition, consensus, projection and composition calls. Bind the primary view source when appropriate and accept additional explicit inputs. Return the native outputs for expert composition. |
| `screening` and `validation` | Expose pose evaluation, search, conformer evaluation, plan construction, recoverable runs, saved inspection, comparisons and validation at the native granularity. Separate calculating, reading an existing result and displaying it. |

Example of the proposed flow over an already open view.

```python
ph = view.addons.pharmacophoremt

ph.scene.show(existing_model)
ph.scene.add_sites(manual_sites, name="Sites to review")

query = ph.modeler.from_ligand(
    selection=ligand_selection,
    structure_index=view.current_structure_index,
    chemical_state="structure",
)
query_id = ph.models.add(query)
ph.scene.show(query_id)
```

Add display methods for each supported stage during the same increment as the
scientific workflow. For example, show the features used by a ligand builder,
then the query and its checked pose. Compare with a direct call to
`modeler.from_ligand` and `screening.PoseEvaluator` on the same input. [Reference ligand and placed pose](../docs/content/cookbook/reference_ligand.md)

## Long-running work and public libraries

Begin with local prepared inputs and existing saved runs. Reuse
`build_prepared_run_plan`, `PreparedScreeningRun` and `ScreeningRunView` for
review, execution, recovery and inspection. Use the existing source and
occurrence identities and show the difference among a confirmed result, a
valid zero, a failed or pending input and an incomplete search. A missing pose
asset can leave an inspectable result with unavailable geometry. Keep the
visible result list paged and fetch details only when selected. [Prepared runs](public_prepared_runs.md)

Place long calculations outside the widget action handler. Use a qualified
execution route with declared CPU, memory and concurrency limits. Give one
worker ownership of each run's writer. During execution, that worker publishes
bounded progress from confirmed work through the writer's public operations
between writes. Show when the update was produced. Use `ScreeningRunView`
for detailed saved inspection and complete exports after the writer closes.
Close that inspection connection before resuming. [Writer and reader lifetimes](public_prepared_runs.md#publication-interruption-and-source-ownership) ·
[Progress API](../docs/content/cookbook/recoverable_prepared_screening.md#read-progress-without-screening)

Keep the identity and ownership of a job independent of the panel that
launched it. Reopening a panel reconnects to its available progress or saved
run. A stop request takes effect at the next supported checkpoint, with a
visible stopping state until the writer has closed. Prevent a second resume
while the current writer owns the run. Resume when the query, manifest,
settings and source match the native plan. Preserve all confirmations,
including recorded failures. An intentional retry of confirmed work or a
change to the bound query, manifest or execution context requires a new run.
Record the relationship when continuing earlier work. Use the saved run for
authoritative export.

Reuse admitted feature inventories and their saved assets where the native
workflow supports it. Reuse depends on the original source, selection,
structure, chemistry and method. Verify interruption and recovery on a small
independent case before measuring scale. [Recoverable workflow](../docs/content/cookbook/recoverable_prepared_screening.md) ·
[Feature reuse](feature_inventory_reuse.md) ·
[Resource-aware execution](../MOLSYSSUITE_GUIDE.md#resource-aware-execution)

Receive each public library source against its own demonstrated capabilities.
Expose discovery, downloading, version and availability, import and
preparation, and scientific screening according to the supported source
contract. Maintain source record and conformer identities through the run.
The existing PubChem3D pilot is a bounded example. Track broader connectors
in the library workstream and reuse MolSysMT's molecular collection boundary as
it becomes available. [User workflow](../docs/content/user/chemical_libraries.md) ·
[Library registry](public_library_registry.md) ·
[Collection architecture](public_library_architecture.md)

## Interactive result plots

Use MolSysViewer's public `view.trajectory_plot` for native per-structure
evidence from the same loaded system. Start with checked pose coverage.
Keep score criterion, units, query revision, selection, source identity and
the original-to-loaded structure mapping available. A click selects the loaded
structure and can drive a focused assignment or exclusion inspection through the
public `on_frame_change` callback. Qualify the plotted data and confirmed Viewer
structure together. The plot accepts finite values for every loaded structure. A
separate subset view can carry the known structure mapping when evaluations are
missing. Keep failures and pending work in their original native results.
[Trajectory plot contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/user/overlays/trajectory_plot.md)

For chemical-library results and leave-one-out rounds, use result and pose
identities to open the corresponding independent molecular view. A ranked
result, original sample, threshold and loaded structure have different identities.
The leave-one-out inspector opens the retained first hypothesis against
the captured held-out ligand, with native evidence in the panel and original
atom selection in the evaluated source structure.
The floating chart uses finite native fit values, including evaluated
zeros, and resolves points by held-out input index. The round selector
includes every input, including rounds without a fitted value.
[Leave-one-out inspection](viewer_addon_workflow.md#inspect-a-leave-one-out-round) ·
[Floating round fits](viewer_addon_workflow.md#open-leave-one-out-round-fits-in-a-floating-chart)

The retrospective panel accepts a score threshold and exposes the native
outcomes behind the cut. It projects the original ligand atoms only in
the evaluated view and displays unsuccessful inputs with their diagnostics.
The floating chart opens a captured placement and evaluated query for any
scored input meeting the cutoff, including a measured zero when the cutoff
is zero. Imported reports use their embedded ligand snapshots.
ROC or enrichment selections can inspect a set of outcomes at a threshold.
[Retrospective thresholds](viewer_addon_workflow.md#inspect-retrospective-outcomes-at-a-score-threshold) ·
[Floating retrospective chart](viewer_addon_workflow.md#open-retrospective-poses-at-a-score-threshold)
The PharmacophoreMT panel offers a ranked score chart with exact saved work
identities for attached runs and replayed ranking recipes. It delegates
available independent poses to the public Viewer presentation service.
MolSysViewer `cdc5ee55` exposes an experimental floating card for independent
result series. The PharmacophoreMT panel and Python use it for attached runs
and recipe-reopened rankings. Pointer and keyboard events carry
an opaque key scoped to the card. PharmacophoreMT resolves the key against the
same saved run and prepares the requested pose for the Viewer presentation
service. Unavailable geometry keeps the native score, work identity and
availability reason.
[Ranked score chart](viewer_addon_workflow.md#inspect-ranked-scores-in-the-panel) ·
[Replayed ranking](viewer_addon_workflow.md#inspect-a-replayed-ranking) ·
[MolSysViewer #362](https://git.uibcdf.org/MolI/molsysviewer/issues/362) ·
[Provider API](https://git.uibcdf.org/MolI/molsysviewer/src/commit/cdc5ee558e928137f1d15a759482626a277225fd/docs/content/developer/addons.md#floating-plots-for-independent-results)

The attached-run journey exercises tied scores, unavailable geometry,
superseded activation and card closure. The replay route resolves relocated
files against the original recipe and opens an independent saved pose.
Both leave-one-out and retrospective threshold charts open independent
poses from live and imported validation evidence.
[Attached ranking workflow](viewer_addon_workflow.md#open-saved-results-in-a-floating-chart) ·
[Recipe ranking workflow](viewer_addon_workflow.md#open-a-floating-chart-from-a-ranking-recipe)

Attached and replayed comparisons open evidence for either arm by original
input index. A replay verifies the selected SQLite file again before reading
the mapped work. A moved prepared folder can also supply the saved pose to
an independent Viewer presentation.
[Sample inspection](viewer_addon_workflow.md#inspect-a-replayed-comparison)

## Saving and reopening work

The validation panel downloads and opens evidence with the native report,
ordered input mapping, native models and embedded prepared ligand snapshots.
The portable document supplies independent pose views and original source
identities.
[Validation evidence](viewer_addon_workflow.md#share-and-reopen-validation-evidence)

Use existing readers and writers for native models, feature inventories and
screening runs. Validate each qualified import or export profile, including the
native JSON, YAML and SDF paths and the admitted Pharmer or LigandScout
exchange profiles. Explain any field loss before export. MolSysViewer's Studio
file picker is private to its molecular loading flow. Start with explicit
Python-host paths or previously supplied native objects. Make file location
clear in the form. Qualify a shared host picker or bounded user file import
separately if required. [Persistence fidelity](persistence_fidelity.md) ·
[Studio file selection](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/devguide/studio_interaction_contract.md#card-and-navigation)

Use Viewer state for the visual scene, an optional Viewer session for the
scene plus molecules, and native PharmacophoreMT assets for scientific work.
Use live async capture when a saved scene must match the current rendered
camera and displayed structure. Static HTML is a visual result. Live authoring and execution
require a supported Python host. Opening a native model in a view preserves
its molecular system, camera, selection and other graphics. Reopening the
same saved revision reuses its existing projection in that view. Add a
second copy through an explicit action. Restoring a full Viewer state or
session is a separate operation in a new view or with explicit confirmation
to replace the current scene.

A versioned addon project manifest can reference these artifacts and keep
model revisions, source correspondence, results, view choices and scientific
parameters together. Reopening validates assets before attaching them and
restores each projection once, whether rebound from the saved scene or
redrawn from a native model. Preserve unresolved references when assets are
missing. Access referenced files and run new calculations through explicit
operations. [Viewer state and live capture](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/user/export/state.md#capturing-the-live-canvas) ·
[Viewer session](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/user/export/session.md) ·
[Host state and export scope](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/docs/content/developer/addons.md#reference-implementation)

Provide **Copy Python recipe** or export an equivalent operation description
for each complete addon panel workflow. Derive it from the actual choices used by
the shared operation, including selections, structure, state, units, score,
method, limits and referenced artifacts. Replaying a recipe is an explicit
user action. Deliver simple recipe replay with the first workflows. Extend
it to a portable project when the native model, source and run references can
be checked together. Users can open results from either interface. Preserve
the reference to an older model or run after edits.

## Reimplementation and migration

Retain the `molsysviewer_pharmacophoremt` import package and discovery entry
point. Keep the scientific package usable without importing MolSysViewer.
Introduce the view-scoped API and render adapters behind the addon. Route
`Pharmacophore.add_to_molsysviewer()` and the MolSysViewer route of
`Pharmacophore.show()` through the same adapters. Preserve supported positional
calls, returns, tags and unit behavior while migrating. Keep any existing
backend-specific route explicit and covered by its own checks. Resolve #193
with real linked and standalone cases. Current `molsysmt.view` accepts an
explicit `viewer="MolSysViewer"` for both and has no `standardize` parameter.
Match each overlay to its selected backend. Qualify compatibility wrappers for the
existing addon render and clear entry points before removing any parallel
path. [Forgejo #193](https://git.uibcdf.org/MolI/pharmacophoremt/issues/193) ·
[MolSysMT view factory](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/basic/view.py#L8) ·
[Working compatibility control](archive/molsysviewer_cached_overlay_contract.md)

Update package discovery and the declared installed resource inventory as
each increment adds runtime files. Verify the first migrated compatibility
and discovery paths in a clean installed smoke test, including the addon
root and the scientific core without the optional viewer. The broader host
and supported package matrix qualifies the scope selected for release. [Installed resource inventory](../devtools/conda-build/resources.toml)

Implement task widgets through the public `AddonPanelWidget` lifecycle. Use
bounded detached data for messages, scoped styles and accessible keyboard and
canvas controls. Preserve drafts on recoverable failures. Detach handlers on
unmount and reject stale responses after a view, endpoint or reviewed input
changes. Scene changes and their acknowledgements use the host's APIs. Keep
per-window panel ownership and shared view state consistent across the
notebook, canvas and supported popup or desktop hosts. Panel messages are
addressed to the owning mounted widget. Read shared state on remount and
refresh other live panels explicitly when needed. During pending or failed
molecular synchronization, expose only qualified declared read-only panel
actions and bounded status. Defer actions that use the old scene until
reconciliation. Disable and close tear down the addon's owned view resources.
Saved models, result files and confirmed run outcomes remain available for
reopening. [Panel lifecycle and endpoint ownership](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/devguide/addon_panel_widget_contract.md#independent-window-ownership) ·
[Read-only panel actions](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/tests/test_addon_read_only_actions.py)

## Delivery stages and acceptance

Each increment delivers a usable workflow or a measured integration contract.
Carry the same core observations from source tests to live UI and installed
receiving where applicable.

| Stage | Deliverable | Acceptance |
| --- | --- | --- |
| **1. Baseline and host contract** | Map native workflows to host capabilities on the selected pair. Reproduce #193 and exercise discovery, empty and loaded scenes, endpoint lifecycle, shape transfer and physical units. | Record the exact compatibility baseline and verify initial geometry with the real addon. Record the visible render profile for each first-workflow geometry and the gaps that need host work. |
| **2. Existing-view workflow** | Adopt one renderer and view-scoped API. Open models, author sites, build from a reference ligand, inspect a placed pose, edit variants and save them. Migrate the compatibility entry points. | Complete the existing-complex and empty-canvas journeys below in the PharmacophoreMT panel and Python. Replay the first recipe and run the installed discovery smoke test. Use both journeys for the early usability demo. |
| **3. Extended authoring and model building** | Broaden geometry coverage and add aligned and rigid consensus, receptor projections and exclusions, complex modeling and regional receiving. Receive free placement, dragging and stable site picking as their host contracts are qualified. | Check geometry, units, directions and normals, alternatives and original provenance. Reproduce placements made with canvas gestures through Python once gestures are supported. Verify nonidentity atom mapping and evaluated-empty recognition using Case H. |
| **4. Evaluation and comparison** | Expose rigid search, conformer evaluation, model comparison and independent result presentation with inspection by site and pose. | Exercise positive, negative and incomplete outcomes. Verify exact pose identity, score semantics, original and fitted coordinates, veto explanations and a missing geometry control. |
| **5. Screening, libraries and validation** | Deliver plan review, progress, interruption, resume and inspection on prepared collections. Add paired-run, retrospective and leave-one-out analysis. Receive selected public sources in their own increments. | The PharmacophoreMT panel and Python commit equivalent work and results. An interrupted run retains confirmations and resumes outstanding work. Reopening the panel recovers progress. Check exclusive writer ownership, saved reader handoff, and export with failures and pending counts intact. |
| **6. Reproducibility, usability and delivery** | Qualify workspace replay, recipe export, representative large result pages, documentation and installation. Obtain user feedback on visualization only, modeling from an existing view, and recoverable screening. | Reopen saved models and runs from a new process with exact meanings and recoverable missing assets. Check live notebook and selected desktop and popup hosts, clean installed packages, and the declared public provider versions and geometry profiles. Record remaining experimental scopes. |

- **Existing complex.** Superpose an external model, place a manual site using
  the molecule or explicit coordinates, and build a query from the visible
  ligand. Inspect the recognized features, including an aromatic Disk, and
  explain a placed-pose result. Check the Disk's orientation if displayed and
  report any site without a qualified projection. Save an edited variant and
  reopen it twice in the same view. Check that its overlay appears once and
  that the evaluated model revision, the original molecular scene and
  caller-owned graphics are preserved. Change the displayed structure between
  preview and confirmation to exercise the review guard. Check state
  resolution on an input whose reference and structure-associated states differ.
  Simulate a render failure after a completed evaluation and recover only the
  overlay.
- **Empty canvas.** Open a saved model, add a loose site by coordinates, and
  hide and remove addon layers. Remount the panel and verify that its controls
  reflect the owned models and current representations. Preserve an unrelated
  shape throughout the sequence. Assert visible geometry and that adding
  another site preserves a deliberately chosen camera. Repeat drawing and
  teardown in the canvas popup and the independent Studio/Add-ons window.

Check numerical parity first with the small reference-ligand control. The
archived prepared ERα fragment offers a reproducible complex with a placed EST
ligand for the molecular journey. Pin the exact files, selections and expected
results during stage 1. [Reference ligand control](../docs/content/cookbook/reference_ligand.md#executable-example) ·
[Prepared complex](prepared_receptor_workflow.md#input-identity-and-ownership)

The first workflows use coordinates, molecular anchors and model-list
selection. Free placement, dragging and stable picking of individual sites
in a batch advance alongside those workflows. The same applies to a filled
Disk and per-site opacity. Construction, comparison and saved-run readers can
progress as soon as their own inputs and host contracts are ready. Close each
increment with exact-source checks for its scope, evidence links, tested limits
and the next action in the developer checkpoint. Choose 0.x versions based
on the delivered scope and the existing mature-series roadmap.

## Acceptance review after 0.7.0

The review started from PharmacophoreMT `2172012` on 2026-11-26. The
stages have the following receiving evidence and remaining work for the
next development candidate.

| Stage | Received | Remaining scope |
| --- | --- | --- |
| Baseline and existing-view work | Linked `Pharmacophore.show()`, empty-canvas and complete prepared ERα browser journeys passed on Viewer `44893ded` and MolSysMT `be9aadc06`. The linked and detached source controls verify palette, geometry and a consistent missing-viewer diagnostic. | Carry the checked routes into the selected candidate's complete validation. [PharmacophoreMT #193](archive/pharmacophore_show_viewer_dispatch.md) · [Empty canvas](viewer_addon_workflow.md#recheck-on-the-state-projection-provider) · [ERα](viewer_addon_workflow.md#erα-recheck-on-the-state-projection-provider) |
| Molecular source review | The panel rejects confirmation after a structure change or system replacement, retains the earlier evaluation and accepts a fresh review of the current source. | Carry the tested workflow into the selected candidate's validation. [Source review](viewer_addon_workflow.md#review-again-after-the-molecular-source-changes) |
| Studio shape history | Registered overlays use the public live reference for Undo and Redo. The same tag can identify a different figure with its own reference. Linked sessions verify their archived figures and acquire new references. | Carry the history journey into exact-candidate qualification. [Studio workflow](viewer_addon_workflow.md#edit-addon-shapes-in-studio) · [MolSysViewer #375](https://git.uibcdf.org/MolI/molsysviewer/issues/375) |
| Window lifecycle | A live panel-only window and a canvas popup keep independent inspections. Closing either releases its widgets, a delayed response from the closed panel is discarded, and the remaining window can act. | Carry the tested lifecycle into the selected candidate's validation. [Popup lifecycle](viewer_addon_workflow.md#use-the-addon-from-two-windows) |
| Floating result chart | The panel and Python open independent Viewer cards from attached and recipe-reopened rankings, leave-one-out rounds and retrospective threshold outcomes. | Carry the verified journeys into full source and installed candidate qualification. [Floating ranking](viewer_addon_workflow.md#open-saved-results-in-a-floating-chart) · [Floating round fits](viewer_addon_workflow.md#open-leave-one-out-round-fits-in-a-floating-chart) · [Floating retrospective chart](viewer_addon_workflow.md#open-retrospective-poses-at-a-score-threshold) |
| Authoring and modeling | Explicit coordinates, molecular anchors, oriented disks, aligned, aligned-clique and rigid consensus, per-site picking and confirmed placement on a work plane are available. The Case H Python and panel paths preserve the region, context and retained projection. | Carry work-plane authoring into exact-candidate qualification. The canvas previews position; assess in-canvas orientation and sizing in a separate usability review. [Case H panel](viewer_addon_workflow.md#open-the-saved-bindingsite-case-h) · [Site picking](viewer_addon_workflow.md#pick-site-centers-in-the-canvas) · [Placement](viewer_addon_workflow.md#place-a-site-on-a-work-plane) |
| Evaluation and comparison | Placed and fitted pose inspection, site-level comparison, saved ranking and comparison replay. The exact local wheels pass the public Python route and native Qt rendering of the evaluated state in an independent pose. | Carry pose and evidence inspection into installed qualification for the selected candidate. [Pose chemistry](viewer_addon_workflow.md#display-an-evaluated-chemical-state) |
| Screening and validation | Prepared screening has interrupt, recover and export evidence. The three-record PubChem3D pilot, paired-run metrics, retrospective thresholds and leave-one-out evidence are available. | Broader acquisition and collection handling remain provider work. [MolSysMT #646](https://git.uibcdf.org/MolI/molsysmt/issues/646) · [MolSysMT #664](https://git.uibcdf.org/MolI/molsysmt/issues/664) |
| Reproducibility and delivery | Portable validation passed scoped source, browser, installed-wheel and Qt receiving on the recorded revisions. | Combine the exact candidate, provider and artifact receipts, and complete the scheduled source and installed checks. [Portable validation](viewer_addon_workflow.md#share-and-reopen-validation-evidence) · [Forgejo #41](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41) |

The experimental result card from #362 is integrated for both saved-run
ranking routes, leave-one-out rounds and retrospective threshold outcomes.
Viewer `65233aa3` includes #375's experimental `Shape.reference` and
`view.shapes.resolve()` for logical shape identity across Undo
and Redo. Its tests distinguish a restored shape from a new shape with the
same label and check a second shape reconstructed by Undo. For #366, the
first delivery enables stable picks of individual glyphs within a batch
and is present in the same revision.
The second #366 delivery supplies an explicit plane and a preview with
physical units. PharmacophoreMT commits the model change on confirmation.
[Independent result card](https://git.uibcdf.org/MolI/molsysviewer/issues/362) ·
[Logical shape reference](https://git.uibcdf.org/MolI/molsysviewer/issues/375) ·
[Canvas selection and placement](https://git.uibcdf.org/MolI/molsysviewer/issues/366)

The addon receives the logical reference on the two-model Studio history
case. The restored figure, its untouched witness and the new same-tag
figure each exercise a distinct ownership check. The site-center batch
receives the exact glyph key and opens the site from the registered model
revision.
[Site-center picking](viewer_addon_workflow.md#pick-site-centers-in-the-canvas)
[Viewer handoff](https://git.uibcdf.org/MolI/molsysviewer/src/commit/65233aa3515f57fa6cebcc07036ab70ab8d9d2cd/devguide/checkpoints.md#shape-identity-across-undo-and-redo)

Viewer `8fbb17e` supplies `view.addons.manager.point_placement`. The addon
declares a plane in molecular coordinates with length units, retains the
chosen model revision while the preview moves and passes the confirmed
position to native site authoring. This first workflow defines direction
and size in the form or Python before arming the canvas.
[Placement evidence](viewer_addon_workflow.md#place-a-site-on-a-work-plane) ·
[Work-plane placement contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/8fbb17ebf67e2bb714e8d75b2f965af0cd999f15/docs/content/developer/addons.md#placing-a-point-on-a-work-plane)

Viewer #367 delivered explicit chemical-state projection in `44893ded`.
Viewer #369 is closed and has a separate Qt startup receiving receipt.
The exact local wheels received and rendered an independent projected
pose in native Qt and replayed the ERα variant and recipe. Complete the
selected candidate's full source and installed qualification before
the next tag decision, once the operator confirms the Ixtlilton turn.
[Installed checks](viewer_addon_workflow.md#installed-pose-and-erα-receiving)

### Candidate qualification handoff

The post-0.7.0 review started from the work-plane implementation `61a08ad`.
The internal `0.8.0` tag at `60d1e01` passed the complete manual Linux
source suite and five local-wheel controls in Ixtlilton.
[Qualification receipt](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#manual-source-and-wheel-receiving-for-080--2026-11-28)

For each subsequent candidate, record its exact scope and evidence.
Record the chosen PharmacophoreMT commit and the exact Viewer and MolSysMT
source and installed inputs under Forgejo #41. The scoped placement receipt
uses Viewer `8fbb17e` and MolSysMT `be9aadc06`. Keep each earlier receipt tied
to the revision and execution surface that produced it.
[Placement receipts](viewer_addon_workflow.md#place-a-site-on-a-work-plane) ·
[Qualification tracker](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41)

Use the acceptance table above to prepare the candidate runs:

- Cover model import, source review, exact glyph selection, shape history
  and placement in the primary and external canvas. Include cancellation
  and preservation of the original model and molecular source. The work-plane
  scope previews position, with orientation and size configured in the form
  or Python. Keep any further canvas editing in the usability review.
- Cover saved and replayed results, independent pose rendering, portable
  validation and recovery of prepared screening. Exercise the corresponding
  installed workflows in Jupyter and native Qt where the table calls for them.
- Check the queued Ixtlilton request before scheduling full execution.
  The earlier request identified `04af3dd`, the source behind `0.7.0`.
  Agree the exact target and window with the operator. Record source suite,
  installed artifact and dependency evidence against that target.
  [Site request](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1) ·
  [Recovery and qualification record](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#ixtlilton-admission-recheck--2026-11-26)

## Verification that applies across stages

- Compare the effective Python and addon panel requests with direct native calls.
  Check the returned model or report and its provenance independently of the
  visible glyphs. Use explicit physical units and declared numerical tolerances.
- Check rendering of distinct shape types and overlapping models, the selected
  and generated site-to-atom maps, repeated render and clear, source replacement,
  structure and state changes, failed edits, and empty scenes. Include two sites of
  the same feature kind and check the picked identity when that path is offered.
  Move, rename, delete and undo a scene layer or shape through native Studio,
  then verify that the addon refreshes its state and preserves unrelated
  objects. Close one popup while keeping the others usable and discard its
  late replies.
- Use real browser and widget communication for critical user journeys.
  Verify keyboard operation, an understandable empty state and recovery from
  rejected input. Source, Python transport, visible browser and installed
  observations retain their own evidence.
- Test native round trips, missing and changed asset handling, recipe replay,
  and recovery after closing and reopening the view. Retain the original
  query revision and completeness of every saved run.
- Check entry-point discovery and both import orders outside editable
  checkouts. Confirm declared widget and visualization resources are in
  supported build artifacts, and import the scientific core independently of
  the optional viewer. Run the existing source, installed and release gates
  for the corresponding scope. Use the shared resource policy for any build,
  browser suite or calculation that needs it. [Testing and validation](testing_and_validation.md)

The first implementation task is to record linked-model and empty-view
behavior on the current provider pair, then select the renderer and view-state
contract that meets stage 2. Where a qualified public tool is missing, preserve
the use case and evidence in the owning component's tracker before extending
the boundary. [Cross-component guidance](../MOLSYSSUITE_GUIDE.md#shared-stewardship-across-components)
