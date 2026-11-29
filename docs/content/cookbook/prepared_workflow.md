# Carry a prepared hypothesis through curation, saving and screening

This source-checkout recipe uses the public frozen CCD EST fixture. Its ideal
coordinates provide workflow controls, not an experimental binding pose or
activity labels. MolSysMT owns molecular preparation and translations;
PharmacophoreMT owns the declared query and its constraints.

## Construct and curate independently

```python
from devtools.prepared_ccd_ligands import prepare_case
from pharmacophoremt.modeler import (
    from_feature_inventory, extract_pharmacophore, edit_pharmacophore,
    get_interaction_site_indices,
)

prepared = prepare_case('EST', features=['hydrophobicity', 'aromatic ring'])
source = prepared['molecular_system']
original = from_feature_inventory(prepared['inventory'], radius='.02 nm')
rings = get_interaction_site_indices(original, feature_names='aromatic ring')
hydrophobic = get_interaction_site_indices(original, feature_names='hydrophobicity')
assert len(rings) == 1 and len(hydrophobic) == 9
selected = extract_pharmacophore(original, site_indices=rings + hydrophobic)
optional = edit_pharmacophore(selected, site_indices=range(1, 10), essential=False)
narrow = edit_pharmacophore(optional, site_indices=0, weight=3)
wide = edit_pharmacophore(narrow, site_indices=0, radius='.1 nm')
assert wide.score is None and narrow.interaction_sites[0].essential
```

The ring is mandatory and contributes weight three; nine hydrophobic sites are
optional with weight one. The alternative changes only ring radius. These choices
must precede evaluation and are retained in curation history. They are not learned
from activity labels. No hydrogen-bond direction operations are requested.

## Persist the query, then screen declared placements

```python
import molsysmt as msm
from pathlib import Path
from tempfile import TemporaryDirectory
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.io import to_sdf, load_sdf
from pharmacophoremt.screening import VirtualScreening

near = msm.structure.translate(source, translation='[0,0,.05] nm', in_place=False)
far = msm.structure.translate(source, translation='[0,0,2] nm', in_place=False)
unprepared = msm.convert(
    msm.convert('smiles:CCC', to_form='rdkit.Mol'), to_form='molsysmt.MolSys')
with TemporaryDirectory() as directory:
    path = Path(directory) / 'hypothesis.sdf'
    with puw.context(standard_units=['pm', 'fs', 'degrees']):
        to_sdf(wide, path)
    with puw.context(standard_units=['angstrom', 'ps', 'radians']):
        restored = load_sdf(path)
        screen = VirtualScreening(restored, screening_method='placed', min_fit_value=.2)
        hits = screen.run([near, source, far, unprepared, source], on_error='record')
assert [hit['input_index'] for hit in hits] == [1, 4, 0]
assert [row['status'] for row in screen.evaluations] == [
    'matched', 'matched', 'not_matched', 'failed', 'matched']
assert [row['fit_value'] for row in screen.evaluations] == [.25, 1., 0., None, 1.]
assert hits[0]['mol'] is source and hits[1]['mol'] is source
```

The small displacement leaves only the wide aromatic constraint matched, giving
coverage `3/(3+9)`. The original pose scores one. The far placement scores zero;
the unprepared molecule fails and has no score. Tied hits retain input order.
Repeating the original reference tests ties, not independent molecular support.
Placed screening performs no alignment: the far placement could be recoverable
under a separately chosen rigid-search method.

This SDF stores virtual pharmacophore sites with the versioned native model
payload. Exporting molecular hits is a separate MolSysMT workflow. Use
`screen.to_dataframe()`/`to_csv()` for ranked scalar hits and `evaluations` for
the complete input/failure denominator.

Both scalar exports accept keyword-only `skip_digestion=False`. Ordinary calls
keep that default; expert callers with canonical arguments can use `True` for
that operation. This does not run screening again or change cached scientific
evidence. CSV paths and open file-like objects reach Pandas unchanged, retaining
its I/O errors. A CSV bypass does not disable the public table call's own
admission or replace an application's table override.

`screen.run()` also validates its `skip_digestion` boolean. Prefer the keyword;
the older second positional form remains accepted. Invalid facade controls leave
previous results and borrowed input untouched. Native option and evaluation
failures retain the entered-run behavior: both result caches are cleared first.
An explicit True bypass applies to the facade only; the native evaluator still
checks its own options and scientific inputs.

Direct `PoseEvaluator` construction, `evaluate()` and `run()` each expose their
own keyword-only `skip_digestion=False`. Keep the default for normal use. An
expert bypass applies to that operation; batch evaluation and feature extraction
keep their own admission and native scientific checks. Invalid batch controls
are rejected before acquiring the input reader.

`RigidPoseSearch` exposes the same independent controls on construction,
`evaluate()` and `run()`. Keep normal digestion unless inputs are canonical.
Its correspondence, alignment and placed-pose children retain their own checks;
invalid budgets cannot enter enumeration, and incomplete searches retain explicit
failed/unscored evidence under both ranking methods.

`ConformerScreening` provides the same three controls. A bypass keeps the explicit
raise/record failure policy and the search child's default checks. Requested frame
order still breaks ties; recorded frame failures remain visible even when another
frame proves the maximum score. Partial unresolved evidence remains unscored.

The standalone cached-inventory tool `screening.get_correspondences()` also
accepts keyword-only `skip_digestion=False`. Keep the default for ordinary calls.
An expert bypass still requires a positive integer `max_trials` and leaves the
query evaluator's admission active. The budget counts raw triplet products,
including rejected products; an empty incomplete result does not prove that no
correspondence exists. This operation proposes seeds without fitting a pose or
reading the molecular system again.

`screening.align_to_pharmacophore()` exposes the same independent control. Keep
normal digestion for user-supplied arguments. Even during expert bypass, mappings
need at least three valid nonnegative integer pairs and non-collinear source and
target anchors. Molecular fitting still uses MolSysMT's CPU/double route and
returns a copy; selection, frame and cached-inventory axes must agree. Large
unsigned indices cannot wrap into negative indices. A cached inventory remains
the caller's responsibility: matching axis labels do not authenticate its origin.

For native JSON/YAML, PHMT-owned schema/envelope refusals carry `PHMT-E108`
and remain `ValueError` instances. The existing nonstring `io.load()` filename
refusal carries `PHMT-E109` and remains a `TypeError`. Scientific value checks
retain their existing codes. Use the code and context instead of matching a
whole rendered message. Parser, filesystem and molecular-provider exceptions
keep their original contracts; molecular inputs continue through MolSysMT.

`io.load(file_name, *, skip_digestion=False, **kwargs)` exposes a control for
the dispatcher. Keep the default for ordinary use. Both modes require a string
path and leave the selected reader or MolSysMT responsible for validating its
own options.

## Inspect the complete qualification

Native JSON/YAML call admission uses ArgDigest >=0.17.1. Unknown keywords raise
TypeError-compatible ArgDigest diagnostics (ARG-ERR-CONTRACT-001), and the closed
codec signatures reject unsupported skip controls. Raw path/descriptor values
reach Python open unchanged; native physical/schema validation remains active.
The [receiving record](https://github.com/uibcdf/pharmacophoremt/blob/main/devguide/native_io_argdigest_receiving.md)
distinguishes focused source compatibility from installed/public qualification.

```bash
python -m devtools.prepared_workflow --output /tmp/prepared-workflow.json
python -m pytest -q tests/test_prepared_workflow.py
```

The opt-in driver checks narrow/wide hypotheses and an independent steric veto,
all three codecs, fresh readers, two unit policies, source immutability and actual
attribution on/off. The [validation case](../validation/prepared_workflow.md)
links original outputs and limits. This demonstrates a prepared chain available
while MolSysMT #375 remains pending; it does not establish biological prediction.
