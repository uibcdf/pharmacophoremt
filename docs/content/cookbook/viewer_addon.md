# Work with pharmacophores in MolSysViewer

PharmacophoreMT includes a MolSysViewer addon. Open the **Studio/Add-ons** card,
select **Add-ons**, then choose **PharmacophoreMT** on a loaded view or an empty
canvas. Use **Models** to open a native JSON model, inspect its
sites and control which representations appear in the scene. Opening a model
preserves the molecule already on screen. Imported geometry is displayed in
the coordinates in its file. Use a model already aligned with your system
when superposing them. The panel opens native model JSON files up to 4 MiB.
Reopening the same downloaded file in the same view selects its original
revision and reuses its overlay.

The Python examples require a MolSysViewer build that exports `View` and
a MolSysMT build that recognizes `molsysviewer.View`. A `Viewer` can hold
several views. Pass the individual `View` to `model.add_to_molsysviewer(view)`
to draw on that member, even when a different tab is active.

The panel-only window and the external canvas can stay open together. Each
window keeps its own model selection and site inspection. Rendering and
clearing addon figures affect the shared molecular view. You can close
either window and continue from the other one.

To center the camera on a site, open its model row and choose **Focus** next
to the site. Use **Show** on the site row first if its glyph is hidden.
**Manage scene overlays** also accepts a zero-based site index. From Python, call
`ph.scene.focus_site(overlay_id, site_index=0)`. Accurate sphere and ring
framing requires a MolSysViewer build that includes the
[shape focus correction](https://git.uibcdf.org/MolI/molsysviewer/commit/d738842d08dc5371e969032454535eac3495658a).

When MolSysViewer supports logical shape references, **Focus site**,
**Hide site** and **Show site** follow their registered figures through
Studio rename, Undo and Redo. If a figure stays deleted, use **Show** to
redraw the saved model. A new figure with the same tag keeps its own
identity. On earlier MolSysViewer builds, remove any conflicting restored
graphics in **Studio → Shapes** before showing the model again.
[Shape identity in MolSysViewer](https://git.uibcdf.org/MolI/molsysviewer/issues/375)

To display filled aromatic disks, open **Site evidence and display settings**
in the model row, check **Fill aromatic disks**, and choose **Apply display
settings**. Set **Site body opacity** to a value from 0
to 1, or leave it blank for the default. From Python, call
`ph.scene.show(model_id, fill_aromatic_disks=True, alpha=0.3)`.
The default display uses an oriented outline. Filled display requires
MolSysViewer's oriented aromatic glyph support.
[MolSysViewer #361](https://git.uibcdf.org/MolI/molsysviewer/issues/361)

Use the outline when you need the camera to show the full radius of a
large disk. [MolSysViewer #371](https://git.uibcdf.org/MolI/molsysviewer/issues/371)

Use **Add a site** to choose a chemical feature and geometry separately.
Enter coordinates with units, or anchor the center to a molecular selection.
Use **Curate a variant** to change a site's radius, weight or essential flag
and optionally name the new revision. The original remains available.
A Point uses a small marker whose size does
not affect matching.

On a prepared molecular system, enter a MolSysMT ligand selection or use
the active atom selection. In **Build** or **Evaluate**, review the atoms,
structure and chemical-state policy before running ligand modeling or
placed-pose evaluation. Choose a model revision before evaluating. The evaluation
shows assignments, unfilled essential sites and exclusion clashes. The panel
provides a Python recipe with the reviewed input options. **Last placed
evaluation** continues to identify the evaluated query when you select or
create another revision. From Python, `ph.screening.last_panel_evaluation()`
returns its model ID, native query SHA-256 and complete native report, along
with the source recipe when you captured a molecular snapshot.

For a receptor, choose a prepared region and review the donor and aromatic
offsets, matching radius and enumeration budget. Each returned hypothesis
gets its own revision. For a complex, select the ligand atoms and name the
MolSysMT interaction analyses already stored on the system. The complex
builder uses the analyses' recorded coverage and chemistry.

## Inspect a site from the canvas

On a MolSysViewer build with keyed glyph picking, select a **Model revision**
and choose **Show pickable site centers**. Click a center marker to see its
site index, feature, geometry, requirement and weight. Use **Hide** on any
overlay that covers the centers. If the Add-ons panel covers a marker,
collapse the panel, click the marker, then reopen it to read the result.
**Clear site centers** removes the markers.

The markers show saved centers and cylinder midpoints. Sites without a
center are omitted and each marker keeps its original site index. From
Python, `ph.scene.show_site_centers(model_id)` draws the same batch and
`ph.scene.last_picked_site()` returns the selected site's data.

## Place a site on a work plane

In **Add-ons → PharmacophoreMT → Add a site**, choose the feature, geometry
and its parameters. Open **Place on a work plane**, enter a point using the
chosen length unit and give the plane a nonzero normal. The default is the
XY plane through the origin. Choose the primary or an already open external
canvas, then select **Place on canvas**.

Minimize the Add-ons card if it covers the canvas. Restore it after
confirming to see the new revision.

Click or drag on the work plane and choose **Confirm point** in the canvas.
The position becomes the point, cylinder start or center of the chosen
geometry. Set the cylinder end, direction, normal and size in the form as
applicable. Select **Add to a new revision of selected model** to keep the
original model and add the site to a copy. **Cancel** or Escape discards the
preview. Changing the displayed structure or closing the canvas also ends
the gesture.

From Python, start after the chosen canvas is ready. `place_site()` returns
the live draft ID and `on_commit` receives the new model revision ID when
the user confirms.

```python
ph = view.addons.pharmacophoremt
revisions = []
draft = ph.models.place_site(
    "sphere", "hb acceptor", radius="0.15 nm",
    plane_point="[0, 0, 0.2] nm", plane_normal=[0, 0, 1],
    on_commit=revisions.append,
)
```

Only the originating view can confirm the draft. To cancel it from
Python, call `view.addons.manager.point_placement.cancel(draft)` on that
view. The work-plane controls require a MolSysViewer build with
the placement service. [MolSysViewer work-plane contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/8fbb17ebf67e2bb714e8d75b2f965af0cd999f15/docs/content/developer/addons.md#placing-a-point-on-a-work-plane)

## Open a saved BindingSite association

With BindingMT available in the Python environment, open **Open a
BindingSite association** in the PharmacophoreMT panel. Supply the saved
BindingSite JSON and the exact native hypothesis JSON used to create the
association. Each file can be up to 2 MiB. Choose **Open association** to
register the verified hypothesis as a model revision and read its original
region, expanded recognition context and retained projection.

Use **Show** next to the revision in **Models** to draw the saved coordinates.
Superpose them on a system in the same coordinate system. Reopening the
association in the same view selects its original revision. **Site evidence
and display settings** recovers the historical context for that revision. A fresh
molecular assessment is needed to establish applicability to a changed
structure or chemical state.

The Python addon accepts the same two documents and keeps the historical
record accessible through `describe()`.

```python
from pathlib import Path

ph = view.addons.pharmacophoremt
revision = ph.models.import_binding_site(
    Path("site-S1.json").read_bytes().decode("utf-8"),
    Path("hypothesis-H.json").read_bytes().decode("utf-8"),
)
history = ph.models.describe(revision)["binding_site"]
ph.scene.show(revision)
```

## Build consensus and inspect poses

In **Build**, choose **Ligand consensus** and enter one MolSysMT selection
per prepared ligand in the visible structure. The selections must be distinct.
Choose **Aligned to the first ligand** or **Aligned, alternative hypotheses**
when the ligand coordinates are already aligned. **Rigid consensus** fits the
ligands through the native solver. Review the support threshold, center tolerance and
calculation bounds before running. Each hypothesis has its own revision, and
**Site evidence and display settings** shows which ligands support the consensus sites.

To compare positions, choose a query revision and enter the candidate
selection under **Evaluate → Rigid fitting**. Leave the conformer list empty for the
current structure or enter up to eight zero-based structure indices for the same
reviewed atoms. The report retains the status of each structure and distinguishes
failed evaluations from unmatched poses. Choose **Original** or **Fitted**,
prepare the view, then open it in a destination offered by the host. A fitted
view is available when the selected result contains an alignment. The latest
fit stays available when reopening the PharmacophoreMT panel on the same view.

### Inspect a placed pose

Choose **Placed pose**, a query revision and the ligand selection in **Evaluate**.
Review and confirm **Review placed pose** to evaluate the ligand at its
current position. If you change the system, structure or selection after
reviewing, the panel asks you to review again before running the operation.
The previous evaluation remains available. Open **Inspect placed-pose evidence**
and choose **Assignments**, **Missing essential sites** or **Exclusion clashes**.
An assignment shows the original ligand atom indices and its recorded distance
in nanometers. A clash can make a pose unmatched even when its fit is 1.

Choose **Show evaluated query**, then **Focus** in a row to move the camera to
that query site. **Select** replaces the view's active atom selection with the
ligand atoms assigned to that row or the atom involved in its clash. The
inspector uses the evaluated revision even if you choose another revision in
the model selector. You can still read the report after switching structures.
Scene actions require the evaluated molecular system, structure and chemical
state. The native placed-pose report records distances and the assignment
outcome. Observed angles are unavailable in that report.

From Python, `ph.screening.last_panel_evaluation()` returns the complete
retained report and query identity.
`ph.screening.select_last_panel_evaluation_atoms("assignments", 0)`
selects the original atoms from the first assignment in that report.

## Compare two models site by site

Choose the reference by opening its row in **Models** and the
other model under **Compare models → Candidate**. Confirm that their coordinates
use the same coordinate system. You can enter a center distance tolerance with
units, such as `0.1 nm`. The default is `0.15 nm`. The native comparison uses positive
Point and Sphere sites in their supplied positions. [Comparison method](symmetric_model_comparison.md)

Browse **Matched pairs**, **Unpaired reference sites** or **Unpaired candidate
sites**. Matched rows show the two original site indices and their distance
in nanometers. Use **Show reference** or **Show candidate** to display its
overlay in the view. Then use **Focus** in the row to move the camera to
that site. The comparison remains available when reopening the panel
on the same view. Use `ph.models.last_panel_comparison()` for the two exact
revision IDs and the complete native report.

## Use the same view from Python

For a model you already have, `model.show()` opens a MolSysViewer view
with the model's sites. The view includes the linked molecular system
when the model has one. A detached model opens on an empty canvas. You
can pass a mapping from feature names to colors, for example
`model.show({"hb acceptor": "#112233"})`. Close the returned view when you
finish with it.

After a reviewed operation, **Copy Python recipe** copies its resolved
selection, structure index and operation settings. Evaluation and fit recipes also
include their original native query revision. Run the snippet in a notebook
with the original molecular system loaded in `view`.

### Capture the exact molecular source

In **Build** or **Evaluate**, open **Replay options** and enter a new `.h5msm`
path in **Save molecular snapshot** before reviewing the operation. The review lists the
resolved atom selection, original structure index and chemical state. **Run reviewed
operation** captures the complete molecular system, reads it back and runs
the native operation against that snapshot. Use **Download source recipe**
after success. Move the JSON and H5MSM together, or provide the relocated
H5MSM path when replaying.

Source recipes cover ligand, consensus, receptor and stored-observation
complex modeling, placed evaluation, and rigid or conformer fitting. They
retain the operation settings and the original native query for evaluation
and fitting. Structure scoring can capture the complete loaded source in
the same way.

Python callers can request the same capture from the current view:

```python
recipe, model = ph.recipes.capture_source(
    "ligand-source.h5msm", "from_ligand",
    options={"selection": [0, 1, 2], "structure_index": 0, "chemical_state": "reference"},
)
```

```python
from molsysviewer import View

view = View()
ph = view.addons.pharmacophoremt
site = ph.models.add_site(
    "disk", "aromatic ring",
    name="Aromatic site",
    center="[2, 4, 6] angstrom",
    normal=[0, 1, 0],
    radius="1.5 angstrom",
)
ph.scene.show(site)
ph.models.save(site, "aromatic-site.json")
```

On an existing view, pass an explicit ligand selection or select atoms in
the viewer. Detached modeling inputs can be supplied as native MolSysMT
objects.

```python
ph = view.addons.pharmacophoremt
query = ph.modeler.from_ligand(
    selection=ligand_selection,
    chemical_state="reference",
)
revision = ph.models.add(query)
ph.scene.show(revision)
pose = ph.screening.evaluate(revision, selection=ligand_selection)
ph.models.save(revision, "ligand-query.json")
```

Use `ph.modeler.from_ligands(selections=[first, second])` for aligned
selections from the view. For separately prepared systems, pass a list of
native ligand records with `ligand_id`, `molecular_system` and each record's
selection, structure index and chemical state. Choose `method="aligned_cliques"` or
`method="rigid"` to receive the corresponding native hypotheses and report.

```python
from IPython.display import display

inspection = ph.screening.evaluate_poses(revision, selection=candidate_selection)
handle = ph.scene.prepare_pose(inspection, pose="original")
presentations = view.addons.manager.presentations
original = presentations.get(handle)
display(original)
# Call presentations.close(handle) when finished.
```

Use `pose="fitted"` when the inspection contains a fitted system.
`ph.screening.last_studio_fit()` copies the latest report, query and captured
systems from the PharmacophoreMT panel for use in Python.

## Screen a local prepared library

Attach an ordered set of self-contained local H5MSM snapshots from Python.
Each record has a `path`, `work_key`, `source_key` and `occurrence_key`.
Supply the producer's compatibility declarations as described in the native
[prepared screening workflow](recoverable_prepared_screening.md).
Use a new directory under an existing parent for the run.

```python
plan = ph.screening.plan_prepared(
    revision,
    compatibility=compatibility,
    evaluation_options={"structure_index": 0, "chemical_state": "reference"},
)
run_id = ph.screening.attach_prepared(
    "my-screening-run",
    plan=plan,
    records=records,
    name="Prepared library",
    local_execution=True,
)
```

Set `local_execution=True` when the host's policy permits the local route.
On Linux it supports placed screening and rigid `seeded_hit` with at most
10,000 trials per input. The worker accepts up to 32 prepared snapshots of
8 MiB each and uses one CPU and one numerical thread. Larger runs and other
methods can use the native workflow in a qualified execution environment.

In **Prepared library screening**, choose the attached run and select
**Review plan**. Check the query, ordered work, score criterion and effective
options. Set **Confirmations this pass** to pause after a fixed number of
new confirmations, or leave it empty to process all pending work. Select
**Start or resume screening**. **Stop after current work** requests a stop
at the next confirmation boundary.
If a start attempt is refused, the message appears beside the run controls.
Select **Review plan** again before retrying.

The run directory retains the query, plan, ordered manifest, prepared input
copies and native SQLite database. After the worker closes, use **Inspect
saved progress** to see confirmed outcomes and their scores, including
unmatched outcomes scored zero. This makes the run available under **Saved
screening runs** in **Results**. Choose the run there to browse failures and
pending work by identity.

After changing views or kernels, choose **Reopen a prepared run** and enter
the existing folder on the Python host. Enable **Allow the bounded local
worker** if the host permits local execution. Review the saved plan before
resuming. The scientific runtime must match the saved plan to resume.

Once the worker closes, use **Export confirmed results** and enter a new
file path on the Python host. JSONL preserves the full native reports,
including failure diagnostics. CSV writes identifiers, status and score.
**Download export receipt** records the run identity, SHA-256, exported count
and pending count. Its JSON text preserves the Python host's configuration
encoding so the configuration digest can be reproduced. Keep the receipt with
the export when sharing a partial run.

In Python, `ph.screening.review_prepared(run_id)` returns the reviewed plan.
Pass `max_confirmations` to `ph.screening.start_prepared(run_id)` to limit a
pass. Use `ph.screening.prepared_progress(run_id)` to check whether the worker
is still active and `ph.screening.stop_prepared(run_id)` to request a stop.
Once the worker closes and `saved` is true, call
`ph.screening.inspect_prepared(run_id)` for the saved counts and a preview of
the first 20 confirmed outcomes in manifest order. To reopen and export from
Python, use the existing directory and a fresh destination.

```python
run_id = ph.screening.attach_prepared("my-screening-run", local_execution=True)
receipt = ph.screening.export_prepared(run_id, "outcomes.jsonl")
```

Use `ph.screening.inspect_saved(path)` to attach other native saved runs.

## Screen the received PubChem3D pilot

Use the complete local capsule from the [three-record PubChem3D case](../validation/pubchem3d_library_pilot.md).
Keep `snapshot-manifest.json` alongside the three `cid-*/prepared.h5msm`
files. The directory can move with its contents. The receiver verifies each
snapshot's hash and byte count as it captures the run and keeps the CID,
conformer ID and original SDF identity declared in the manifest.

```python
from pathlib import Path

capsule = Path("received-pubchem3d")
query = ph.models.open(capsule / "query.json", show=False)
run_id = ph.screening.attach_pubchem3d_pilot(
    "my-pubchem3d-run",
    capsule / "snapshot-manifest.json",
    query,
    local_execution=True,
)
```

In the PharmacophoreMT panel, expand **Prepared library screening** and review
**PubChem3D pilot**.
It uses rigid `seeded_hit` for structure 0 of the supplied reference state. The
review lists the exact three conformers. Saved inspection retains them in
the received order. To inspect a hit, choose **Inspect saved progress**, then
select **PubChem3D pilot** under **Results → Saved screening runs**. Follow the
[saved pose steps](#rank-observed-scores-and-open-a-saved-pose) using **Seeded hit**.
The addon delegates capture, execution and saved reading to
`LocalPreparedScreeningRun`. Use the [same workflow without MolSysViewer](recoverable_prepared_screening.md#run-in-a-bounded-local-process)
from a script or notebook. Automatic PubChem3D acquisition is a separate increment.

### Practice with a prepared PubChem3D run folder

Start in a fresh MolSysViewer view with the PharmacophoreMT addon enabled.
Use the run folder and JSONL destination provided by the facilitator.
Both paths are on the Python host.

1. Open **Studio/Add-ons → Add-ons → PharmacophoreMT → Screening** and
   expand **Prepared library screening**. Under **Reopen a prepared run**,
   enter the supplied path in **Run folder on Python host**, check
   **Allow the bounded local worker** and select **Reopen run**. Select
   **Review plan**. Note the query identity, ordered conformers, screening
   method and score criterion.
2. Set **Confirmations this pass** to `1` and select **Start or resume
   screening**. Wait for **Stopped** and note the confirmed and pending
   counts. Open a fresh view, reopen the same folder and check the counts
   again. Select **Review plan**, leave **Confirmations this pass** blank
   and resume. Wait for **Complete**.
3. Select **Inspect saved progress**, then choose **PubChem3D pilot** under
   **Results → Saved screening runs**. Rank the saved results and open the
   **Fitted** pose of a hit in an independent view. Record the work item,
   occurrence, score and status. [Ranking and pose controls](#rank-observed-scores-and-open-a-saved-pose)
4. Return to **Screening**. Under **Export confirmed results**, keep
   **JSONL · native reports**, enter the supplied destination and select
   **Write results**. Select **Download export receipt** and give both
   files to the facilitator. Find the same work item, occurrence, score
   and status in the JSONL.

## Browse saved screening work

Choose an attached run under **Saved screening runs**, then open
**Browse saved work items**. **Browse work** loads up to 20 work items
in their original manifest order. Use **Previous page** or **Next page**
and filter by saved status or exact source key. Select an item to inspect
its original work and occurrence identities, attempts and confirmed score
or failure. Pending work remains available for inspection while its
unpublished evidence stays in the native run.

For a saved rigid **Seeded hit** result, check how many seed trials
were pruned and how many poses were fitted. A first match may end
the search early. If no pose was fitted, the panel shows why coverage
is unavailable. For a fitted pose, review coverage, missing essential
sites, exclusion counts and up to 20 assignments with atom indices and
distances in nm. Export JSONL for the full native evidence. See
[why aspirin still matched](edited_caffeine_query.md) for a worked edit.

Attach a closed native run from Python with `ph.screening.inspect_saved()`
or reopen a saved project. The Python facade exposes the same operations:

```python
page = ph.screening.page_saved_work(attachment_id, limit=20, status="not_matched")
if page["records"]:
    key = page["records"][0]["work_key"]
    original = ph.screening.inspect_saved_work(attachment_id, key)
```

Use `next_offset` for the next page with the same filters. The panel
receives saved files up to 8 MiB. Python supports larger files, and the
native reader verifies the complete saved run on each open.

### Rank observed scores and open a saved pose

In **Browse saved work items**, **Ranking criterion** starts with the
supported criterion declared by the selected saved run. Choose the
appropriate criterion if the run lacks that declaration. Select
**Rank observed scores** to see the top 20 observed scores. The ranking
includes confirmed zeros and follows the original manifest order for ties.
The summary reports scored, failed and
pending totals. **Browse work** returns to manifest order and applies the
status and source filters.

Open **Inspect scores in a chart** and click a bar or activate it with
the keyboard. The chart lives in the PharmacophoreMT panel. Each bar
opens the evidence for its saved work item and occurrence. Tied scores
and zeros remain individually selectable. If pose geometry is unavailable,
the panel displays the saved score and explains the missing geometry.
If the attached file changes, rank its scores again before using the chart.

For local prepared runs, reopen the run directory through
`ph.screening.attach_prepared()` and attach its closed results through
`ph.screening.inspect_prepared()`. Select a chart bar or choose a work item
by its original key and select **Inspect work item**. When geometry is available, choose
**Original** or **Fitted**, select **Prepare saved pose view** and choose
a destination supported by the host. A fitted view uses the coordinates
stored by the original alignment. Both views include the saved query and
open independently of the current scene.

```python
job = ph.screening.attach_prepared("prepared-screening-run")
attachment = ph.screening.inspect_prepared(job)["attachment_id"]
ranking = ph.screening.rank_saved_work(
    attachment, score_method="seeded_hit@1", limit=20
)
if ranking["records"]:
    key = ranking["records"][0]["outcome"]["work_key"]
    inspection = ph.screening.inspect_saved_poses(attachment, key)
    if inspection["fitted"] is not None:
        handle = ph.scene.prepare_pose(inspection, pose="fitted")
```

Use `checked_pose_coverage@1` for a prepared placed-screening run under
that criterion. A placed evaluation with a result-bound molecular snapshot
can show the original pose. Rigid runs can additionally show a retained
fit. Changed or missing snapshots, standalone result files and older local
requests retain their scalar evidence. The inspection explains geometry
availability. Keep the complete local run directory for pose recovery.
With MolSysViewer's explicit chemical-state projection, an independent pose
uses the evaluated state's bonds and charges. Earlier MolSysViewer builds
require the reference state to open a pose. Its native evidence remains
available from the saved reader and Python.

### Open saved poses from a floating chart

With a MolSysViewer build that supports floating result plots, choose the
saved run, ranking criterion and **Original** or **Fitted** under
**Browse saved work items**. Select **Open floating score chart**. Click a
point or use the arrow keys and Enter. The point opens its exact pose in an
independent view. A result with unavailable geometry shows its saved score
and the reason. Opening a new saved-work chart replaces the existing one.
Closing the chart leaves already opened pose views available.

```python
card = ph.screening.plot_saved_work(
    attachment, score_method="seeded_hit@1", pose="fitted", limit=20
)
# When finished:
view.addons.manager.result_plots.close(card)
```

### Download and replay a saved operation

After browsing, ranking, or inspecting saved work, select **Download work
recipe**. After preparing a saved pose, the download also records your
choice of the original or fitted view. After comparing two runs, use
**Download comparison recipe** to retain the cohort, both input mappings,
score criterion and metric settings.

In **Replay a recipe**, choose the downloaded JSON and enter the asset
folder on the Python host. **Relocated files** lets you override an exact
file or directory location. Select **Replay recipe** to verify the assets
and display the result. A replayed model becomes part of the current view
when you select **Add and show replayed model**. The model retains its
captured coordinates. You can prepare an available pose as an independent
Viewer presentation.

The recipe records file names, SHA-256 values and native run and query
identities. A saved pose also records the prepared request and selected
snapshot identities. For Python replay, place the JSON next to its run
files, prepared directories or molecular snapshot to use the default
asset locations. Use the same API from a fresh workspace:

```python
from molsysviewer import View

with View() as receiving_view:
    ph = receiving_view.addons.pharmacophoremt
    replay = ph.recipes.replay_file("pharmacophoremt-work.json")
    if replay["status"] == "replayed":
        result = replay["result"]
    else:
        print(replay["assets"])
```

Use `paths={"run": "new-name.sqlite3"}` to supply an exact relocated copy.
Comparison roles are `baseline` and `comparison`. Use `prepared` for a
relocated pose directory. If the run is also renamed, supply its `run`
location. For a source recipe use `paths={"source": "moved.h5msm"}`.
Missing or changed files return diagnostics so you can retry
with the original bytes. For a replayed pose, pass `result` and its
`selected_pose` to `ph.scene.prepare_pose()` when you want a presentation.
If the recipe recorded both poses for inspection, choose a pose explicitly.

For a replayed ranking, select a bar in **Replayed ranked scores** to see
that work item's score and attempt details. Use **Download selected work
recipe** to save that exact selection. If you moved a prepared run, point
**Run file** at the verified SQLite file inside the relocated prepared
folder. The panel can then open any saved original or fitted pose in an
independent view. Preparing a pose also selects it for the downloaded recipe.

With floating result plots available, choose **Original** or **Fitted** for
the replayed chart and select **Open replayed floating score chart**. The
chart reads the verified run directly from the recipe. Selecting a point
checks the file again before opening the pose. Starting another replay in
the panel closes its previous chart and keeps any poses already opened.

```python
from pathlib import Path

card = ph.recipes.plot_saved_ranking(
    Path("ranking.json").read_text(encoding="utf-8"),
    paths={"run": "moved-screening-run/results.sqlite3"},
    pose="fitted",
)
```

For a replayed comparison, open **Inspect original samples** below its
metrics to select either side of the original cohort. The panel uses the
two file locations verified during replay. If you relocate a prepared
run, point the corresponding role at its SQLite file inside the relocated
prepared folder. A verified standalone SQLite file supplies the saved
score, status and attempt details. The associated prepared folder supplies
the original or fitted poses when its snapshots verify.

Python callers can capture the same recipe and result using
`ph.recipes.capture_saved()` or `ph.recipes.capture_comparison()`. Use
`json.dump()` to write the returned recipe or `ph.recipes.replay()` with a
recipe mapping or JSON text.

The panel accepts recipe JSON up to 4 MiB, saved runs up to 8 MiB each and
molecular snapshots up to 32 MiB, 4,096 atoms and 32 structures. Use Python
for larger files and sources. Source recipes retain the supported operation
profiles and their declared search bounds.

## Compare two saved screening runs

Attach two closed runs with `ph.screening.inspect_saved(path, name=...)`, or
attach closed prepared runs with `ph.screening.inspect_prepared(run_id)`. In
**Saved screening runs → Compare two saved runs**, choose a baseline, a
comparison and their shared score criterion. Upload a JSON file with the
labelled original cohort and the explicit work mapping for each run.

```json
{
  "cohort": [{"input_index": 10, "label": 1}, {"input_index": 3, "label": 0}],
  "baseline": {"input_mapping": [
    {"work_key": "baseline:active", "input_index": 10},
    {"work_key": "baseline:inactive", "input_index": 3}
  ]},
  "comparison": {"input_mapping": [
    {"work_key": "candidate:one", "input_index": 10},
    {"work_key": "candidate:two", "input_index": 3}
  ]},
  "ef_fractions": [0.5]
}
```

Use your independently supplied labels and map every declared work item in
each run. For an original sample unavailable before screening, declare its
`input_index`, `stage` and `reason` under that arm's `unscored` field. The panel
shows each arm's original, scored, pending, failed and upstream-unavailable
counts. It displays paired metrics for the samples scored in both arms and
the comparison-minus-baseline difference. A native zero remains a score.
An undefined metric is displayed as **Undefined**.

Open **Inspect original samples** to browse the cohort in its original
order. Select an entry in the **Baseline** or **Comparison** column to
inspect that side's saved work. The detail shows its original work, source
and occurrence keys, plus the available score and attempt counts. An
upstream-unavailable sample shows its recorded stage and reason. If the
selected run has changed, compare the runs again before inspecting that side.

For a result-bound prepared run with available geometry, choose **Original**
or **Fitted** and select **Prepare compared pose view**. The selected pose
opens independently of your current scene. Use **Download comparison
recipe** to save the exact original cohort and its two work mappings.

The panel reads the current closed run snapshots. Its limits are a 256 KiB
JSON file and 256 original samples. Each run may have up to 256 declared
items and occupy up to 8 MiB.
For the full report or larger runs, use `ph.screening.compare_saved()` in
Python. Its arm descriptors use the `attachment_id` returned by either
inspection method in place of `run_view`. The remaining fields and metric
settings follow the [native comparison recipe](saved_run_comparison.md).

```python
left = ph.screening.inspect_saved("baseline.sqlite3", name="Baseline")
right = ph.screening.inspect_saved("comparison.sqlite3", name="Comparison")
report = ph.screening.compare_saved(
    document["cohort"],
    dict(document["baseline"], attachment_id=left["attachment_id"],
         score_method="checked_pose_coverage"),
    dict(document["comparison"], attachment_id=right["attachment_id"],
         score_method="checked_pose_coverage"),
    ef_fractions=(0.5,),
)
```

Here `document` is the decoded JSON file from the panel example.

## Validate a prepared cohort

Open **Validate prepared ligands** in the PharmacophoreMT panel. Enter one
MolSysMT atom selection per complete ligand. These selections share the
displayed structure and reference chemical state and must be disjoint.

- **Retrospective** evaluates the selected query on the supplied active and
  decoy placements. Add at least one of each, up to eight total. The panel
  displays original and evaluated class counts, failures, per-input scores
  and the native AUC, BEDROC and enrichment factors.
  Enter a **Score threshold** from 0 to 1 to see which scored ligands meet
  or exceed it. The default is 0.5. The table displays failed evaluations as
  **Unscored** with their diagnostics. Use **Select atoms** to locate an input
  in the matching molecular system and structure. The threshold uses the
  scores already stored in the report.
- **Leave one out** uses three to five prepared active ligands with
  aligned coordinates. Confirm the alignment and choose the minimum consensus
  sites. The native tool builds aligned clique consensus on each training
  set and evaluates its first hypothesis on the held-out ligand. The report
  shows every round, including rounds with no hypothesis.
  Choose a **Held-out ligand** to see the training inputs and original atom
  indices. Expand **Inspect round pose evidence** for assignments, missing
  essential sites and exclusion clashes. **Select held-out atoms** locates
  the ligand in the evaluated structure. **Prepare round pose view** opens
  the evaluated placement and its hypothesis in an independent view through
  the host's notebook or window controls.

Select **Review validation** and check the structure and cohort before running.
The panel profile accepts sources of up to 256 atoms and 64 structures, and
ligand selections of up to 64 atoms. For broader jobs, use the Python API
under `ph.validation`. `capture_ligands` extracts approved selections from
the view. `retrospective` and `leave_one_out` also accept independently
prepared systems and explicit native evaluator factories. Read the latest
successful panel result in Python with `ph.validation.last_panel_report()`.
When the latest panel result is retrospective, use
`ph.validation.select_last_retrospective_ligand(input_index)` to select the
original atoms by zero-based input index, with actives followed by decoys.
For leave-one-out, `ph.validation.inspect_last_leave_one_out_round(input_index)`
returns the native round, its original input mapping and, for an evaluated
hypothesis, a detached inspection for `ph.scene.prepare_pose()`. Use
`ph.validation.select_last_leave_one_out_ligand(input_index)` to select the
original held-out atoms in the evaluated structure.
The native recipes explain [retrospective metrics](retrospective_validation.md)
and [leave-one-out recall](ligand_based_modeler.md#leave-one-ligand-out).

### Open retrospective poses at a score threshold

With floating result plots available, set **Score threshold** and select
**Plot scores at or above threshold**. Choose a point to open the original
evaluated ligand and query in an independent view. The chart keeps its chosen
threshold in the title. Open a new chart to use a different cutoff. At
threshold zero the chart includes measured zeros. Failed evaluations remain
in the table with their diagnostics. This also works after opening detached
validation evidence.

```python
card = ph.validation.plot_last_retrospective_scores(threshold=0.5)
result = ph.validation.inspect_last_retrospective_ligand(input_index=0)
```

The Python inspection uses the original input order, with actives followed
by decoys. It returns the native evaluation and, for a scored ligand, an
inspection for `ph.scene.prepare_pose()`.

### Open leave-one-out round fits

After running leave-one-out or opening its validation evidence, select
**Open floating round fits** on a Viewer build that supports result plots.
Choose a point with the mouse or keyboard to open the captured placement
and its first native hypothesis in an independent view. The chart uses
the recorded fit values, including zero. Use **Held-out ligand** for rounds
without a fit. Loading a new validation report closes the previous chart.

```python
card = ph.validation.plot_last_leave_one_out_rounds()
# When finished:
view.addons.manager.result_plots.close(card)
```

### Share the validation evidence

Use **Download validation evidence** to save the latest report as JSON.
The file contains the prepared ligand structures, original input mapping,
scores, diagnostics and native models. Use **Open validation evidence** in
another view to inspect the scores or open a retained leave-one-out pose.
Original atom indices still refer to the captured source. The detached pose
opens in its own view.

In Python, `ph.validation.export_panel_evidence()` returns the JSON text
and `ph.validation.open_panel_evidence(text)` opens it in the receiving
addon. The headless `pharmacophoremt.validation.from_evidence_json(text)`
returns the native models, report and prepared ligands. The profile
accepts evidence files up to 4 MiB with at most eight ligands.

(explore-frame-scores-in-a-floating-plot)=
## Explore structure scores in a floating plot

In **Add-ons → PharmacophoreMT → Evaluate → Structure scores**, select a model and
enter the candidate atom selection. Choose **Review structure scores** and then
**Run reviewed operation**. The analysis uses the same selected atoms in
every loaded structure. Click a point in the floating chart to show that
structure. Open **Inspect selected structure** and choose **Assignments**,
**Missing essential sites** or **Exclusion clashes**. The inspector uses the
retained evaluation for the displayed structure. Its assignment distances
are in nanometers. Choose **Show evaluated query**, then **Focus** to center
the camera on a query site. **Select** replaces the view's active selection
with the original atoms for an assignment or clash.

Checked pose coverage measures the matched sites. An exclusion clash can
still reject a pose with full coverage. The evaluated query stays associated
with the scores even if you choose a different model revision elsewhere in
the panel. Scene actions require the evaluated source, structure and
displayed chemical state.
If the panel covers the chart, use MolSysViewer's **Dock panel (Split)**
control and drag the chart by its title to place it beside the evaluation.

This route accepts 2–32 prepared structures, a displayed system of up to 256
atoms, 1–64 candidate atoms and a model with up to 64 sites. If any structure
cannot be scored, use the viewer's structure controls to inspect the retained
outcomes. The native chart requires a finite score for every loaded structure.
**Clear structure scores** removes this analysis and its associated card.

From Python, `ph.screening.plot_frame_scores(query_id, selection="all")`
opens the same card and returns the evaluation. Read the latest report with
`ph.screening.frame_score_report()`. The report belongs to the current view
session. After the molecular source changes, the panel marks the retained
report as historical. Run a new review to analyze the new source.
`ph.screening.select_scored_structure_atoms("assignments", 0)` selects the
original atoms from the first assignment of the structure currently shown.

For additional control over the figure, pass your own per-structure series to
MolSysViewer's public trajectory plot. Replace `query_id` and `selection`
with the model and candidate atom selection for the loaded structures.

```python
import molsysmt as msm
from pharmacophoremt.screening import get_screening_score

ph = view.addons.pharmacophoremt
selection = "all"
scores = [
    get_screening_score(
        ph.screening.evaluate(query_id, selection=selection, structure_index=index),
        score_method="checked_pose_coverage",
    )
    for index in range(msm.get(view.molsys, n_structures=True))
]
view.trajectory_plot.show(
    {"Checked pose coverage": scores}, title="Pharmacophore structure scores",
    y_label="coverage", tag="example-structure-scores",
)
```

Click a point to show its structure. MolSysViewer requires one finite
value per loaded structure. Keep failed or missing outcomes in the native
report. To plot a subset with valid scores, load those structures into a
separate view in the same order and pass the original structure indices as `x`.

(replay-an-exact-trajectory-analysis)=
### Replay exact structure scores

To make the analysis portable, enter a new H5MSM path under **Save molecular
snapshot for replay**, then use **Review structure scores** and **Run reviewed
operation**. The recipe stores the query, the structure index where the atom
selection was resolved, the selected indices, the chemical state and the
`checked_pose_coverage@1` criterion. The same selection is evaluated across
every structure of the exact captured source.

After capture or replay, choose **Prepare a view of scored structures** and one
of the destinations offered by the host. The independent view shows the query
and captured structures. Clicking a point on its chart shows the corresponding
structure. If some structures are unscored, browse them with the viewer's
structure controls and read their diagnostics in the PharmacophoreMT panel.
The independent view offers **Inspect selected structure** for scored poses.
This independent structure view uses the reference chemical state.

Python can evaluate structures directly with `ph.screening.score_frames()` or
recover the exact captured source with `ph.recipes.replay_file()`. Pass the
replayed `result` to `ph.scene.prepare_frame_scores()` to prepare the
independent presentation. The result includes the molecular source, query and
the native report for each structure.

## Save and reopen a screening project

Use **Add-ons → PharmacophoreMT → Save and reopen a project** to keep a native
query JSON and its closed screening result together. Enter the three paths on
the Python host and choose **Save project manifest**. Use the original query
file for that run, such as `query.json` in a local prepared run's directory.
The manifest records the run identifier, file names, sizes and SHA-256 hashes.
It leaves the native files in place and can travel with exact copies of them.

In a new or existing molecular view, enter the manifest path and choose
**Reopen project**. The add-on looks for both assets beside the manifest. If
you moved or renamed either asset, enter its new path. The add-on reports a
missing or changed file and waits for both to verify. A successful reopening
shows the query and selects the run in **Saved screening runs**, where you
can inspect progress. To reuse those files in Python:

```python
ph = view.addons.pharmacophoremt
ph.project.save(
    "project.json",
    query_path="query.json",
    run_path="results.sqlite3",
)
report = ph.project.open("project.json")
if report["status"] == "restored":
    model_id = report["model_id"]
    run_attachment = report["attachment_id"]
```

The panel reads query JSON up to 4 MiB and results up to 8 MiB. Use Python
for larger files. The project restores the query and read-only result
attachment, with the current scene still available. When additional screening
work changes the database, save a new manifest for the updated evidence.

### Reopen with a saved molecular scene

MolSysViewer saves the molecular system and visual scene in a separate
`.msv` session. For a displayed notebook view, capture its live camera and
structure using a later cell:

```python
await view.save_session_async("scene.msv")
```

To link that exact session to a project, enter its path in
**MolSysViewer session path (optional)** before choosing **Save project
manifest**. Set **Scene already contains the query overlay** if the
session includes those graphics. The manifest records that choice along
with the file's size and SHA-256.

To keep controlling graphics from the add-on, select their registered
overlay in **Query overlay to manage after reopening** when saving the
project. The add-on verifies that the overlay belongs to the saved query
revision and that the session contains its exact shapes. The saved
project can then attach those shapes as the query's overlay. In the new
view, use **Models** to hide or show a site by index or
remove the complete overlay. The underlying query stays available.
Python callers pass the overlay ID as `session_overlay_id` and can
use the returned `report["overlay_id"]` in the new view.

Choose **Reopen project** and a presentation destination to open the
verified scene, model and result in a new view. Leave the asset fields
blank to look beside the manifest. If you moved an asset, enter its new
path. An exact copy is accepted. In Python:

```python
ph.project.save(
    "linked-project.json",
    query_path="query.json",
    run_path="results.sqlite3",
    session_path="scene.msv",
    session_has_overlay=True,
)
restored, report = ph.project.open_session("linked-project.json")
if restored is not None:
    display(restored)
```

The panel limits the session archive and its declared expanded size to
32 MiB each. Use Python for larger sessions. The model and run attachment
IDs in a successful report belong to the returned view. The original
two-file project format continues to use `ph.project.open()`.

### Reopen a separate session and project

Open the session in a new view. If it already includes the query graphics,
check **Scene already contains the query overlay** before choosing
**Reopen project** in the PharmacophoreMT panel. The add-on attaches the
native model and run, and the existing graphics remain in the Viewer
scene. In Python:

```python
import molsysviewer as msv

view = msv.load_session("scene.msv")
ph = view.addons.pharmacophoremt
report = ph.project.open("project.json", show=False)
view
```

For a session saved before adding query graphics, use **Reopen project**
with the checkbox clear, or omit `show=False` in Python. The add-on draws
and manages one overlay for the reopened model. Keep the manifest, native
query, closed run and `.msv` file together to reproduce both parts of the
workflow.

Save selections you want to reuse as named Viewer selections. MolSysViewer
builds with the session-mount correction also preserve the restored active
selection when the Jupyter canvas mounts.
[MolSysViewer #364](https://git.uibcdf.org/MolI/molsysviewer/issues/364)

## Add a cached site batch directly

Use the native model's method to add its cached sites to an existing view in
one batch. Each selected site supplies a center, radius and primary feature.
MolSysViewer receives explicit length quantities and converts them to display
units. It validates the tag or chooses one when you omit it.

```python
model.add_to_molsysviewer(view, tag="cached-query")
```

The wrapper keeps its own `skip_digestion=False` argument. Literal `True` skips
that wrapper's argument processing for canonical inputs. The viewer validates
the batch in both modes.
