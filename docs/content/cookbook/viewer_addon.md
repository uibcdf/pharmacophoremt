# Work with pharmacophores in MolSysViewer

PharmacophoreMT includes a MolSysViewer addon. Open **Studio → Add-ons →
PharmacophoreMT** on a loaded view or an empty canvas. Use **Models and
overlays** to open a native JSON model, inspect its sites and control which
representations appear in the scene. Opening a model preserves the molecule
already on screen. Imported geometry is displayed in the coordinates in its
file, so use a model already aligned with your system when superposing them.

Use **Add a site** to choose a chemical feature and geometry separately.
Enter coordinates with units, or anchor the center to a molecular selection.
Use **Curate a variant** to change a site's radius, weight or essential flag
and keep the original revision available. A Disk appears as an oriented
outline. A Point uses a small marker whose size does not affect matching.

On a prepared molecular system, enter a MolSysMT ligand selection or use
the active atom selection. Under **Build and evaluate**, review the atoms,
frame and state policy before running ligand modeling or placed-pose
evaluation. Choose a model revision before evaluating. The evaluation
shows assignments, unfilled essential sites and exclusion clashes. The panel
provides a Python recipe with the reviewed input options.

For a receptor, choose a prepared region and review the donor and aromatic
offsets, matching radius and enumeration budget. Each returned hypothesis
gets its own revision. For a complex, select the ligand atoms and name the
MolSysMT interaction analyses already stored on the system. The complex
builder uses the analyses' recorded coverage and chemistry.

## Build consensus and inspect poses

In **Build and evaluate → Ligand consensus**, enter one MolSysMT selection
per prepared ligand in the visible structure. The selections must be distinct.
Choose **Aligned to the first ligand** or **Aligned, alternative hypotheses**
when all ligands already share a frame. **Rigid consensus** fits the ligands
through the native solver. Review the support threshold, center tolerance and
calculation bounds before running. Each hypothesis has its own revision, and
**Inspect sites** shows which ligands support the consensus sites.

To compare positions, choose a query revision and enter the candidate
selection under **Fit a ligand pose**. Leave the conformer list empty for the
current frame or enter up to eight zero-based frame indices for the same
reviewed atoms. The report retains the per-frame status and distinguishes
failed evaluations from unmatched poses. Choose **Original** or **Fitted**,
prepare the view, then open it in a destination offered by the host. A fitted
view is available when the selected result contains an alignment. The latest
fit stays available when reopening Studio on the same view.

## Use the same view from Python

```python
from molsysviewer import MolSysView

view = MolSysView()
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
selection, frame and chemical state. Choose `method="aligned_cliques"` or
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
`ph.screening.last_studio_fit()` copies the latest Studio report, query and
captured systems for use in Python.

Run library screening through the
[prepared screening workflow](recoverable_prepared_screening.md).
After its writer closes, call
`ph.screening.inspect_saved("screening.sqlite3")` to make a detached progress
snapshot available under **Saved screening runs**. Repeating the call
refreshes the snapshot after additional work is confirmed.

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
