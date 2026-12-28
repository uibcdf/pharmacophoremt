# Why did aspirin still match after tightening a site?

The original caffeine query and a stricter variant give the same three
scores. Yet the aspirin fit changes. This development-source exercise
shows how to recover that difference from a saved run.

Use an authorized local copy of the [prepared PubChem3D pilot](../validation/pubchem3d_library_pilot.md).
Keep its manifest, original query and three H5MSM files together.
The data stay outside the package. Use fresh output paths for each run.

## Build a reference and change one radius

The reference conformer for caffeine (CID 2519) supplies three essential
hydrogen-bond acceptors. Each starts with radius 0.15 nm. Make site
index 0 stricter without changing its center or the other two sites.

```python
from pathlib import Path

import molsysmt as msm
import pharmacophoremt as phmt

capsule = Path("received-pubchem3d")
source = msm.h5msm.read(str(capsule / "cid-2519/prepared.h5msm"))
with phmt.attribution():
    original = phmt.modeler.from_ligand(
        source, features=["hb acceptor"], radius="0.15 nm",
        structure_index=0, chemical_state="reference",
    )
edited = phmt.modeler.edit_pharmacophore(
    original, site_indices=[0], radius="0.05 nm", name="Caffeine anchor",
)
phmt.io.to_json(original, "original.json")
phmt.io.to_json(edited, "variant.json")
reopened = phmt.io.load_json("variant.json")
assert phmt.io.as_json(reopened) == phmt.io.as_json(edited)
```

With Ackredit installed, the context above saves credits for building
the original. Keep the edit outside that context to match the default
panel action. Optional credits are part of the saved JSON. They can
change its digest even when the sites match.

To make the same edit in MolSysViewer, enable the addon and register
the original model.

```python
from IPython.display import display
from molsysviewer import View

view = View()
view.addons.enable("pharmacophoremt")
ph = view.addons.pharmacophoremt
base = ph.models.open("original.json")
display(view)
```

Under **Add-ons**, open the **PharmacophoreMT panel**. Select the original
revision. In **Curate a variant**, enter `Caffeine anchor`, site index
`0` and new radius `0.05` nm. Leave weight empty and essential set to
**Keep**. Select **Create variant**, then **Download JSON** for the
new revision. You can find the button in **Site evidence and display settings**. Save it as `download.json`. Keep the original.

## Screen, stop and reopen

Use the same ordered manifest for both revisions. The following cell
registers the variant for the bounded Linux worker in the current view.
Use a separate directory for the original.

```python
saved = Path("download.json")
assert saved.read_bytes() == Path("variant.json").read_bytes()
revision = ph.models.open(saved, show=False)
job = ph.screening.attach_pubchem3d_pilot(
    "edited-run", capsule / "snapshot-manifest.json", revision,
    max_trials=10_000, local_execution=True,
)
plan = ph.screening.review_prepared(job)
print(plan["query"], plan["context"]["execution"])
```

In **Prepared library screening**, choose **Review plan**. Check the
query digest and the three work keys. The plan uses rigid `seeded_hit`
with 10,000 trials per conformer, reference state and structure index 0.
Set **Confirmations this pass** to `1` and start. Wait for **Stopped**.
CID 1983 has a confirmed zero. Two entries remain pending.

In a fresh view use **Reopen a prepared run** with the same folder.
Enable the bounded worker, review the plan again and resume with the
confirmation limit empty. Once complete, inspect saved progress and
export both JSONL and CSV to new paths. A changed query or budget needs
a new run. Reopening an existing run uses its saved query.

For the Python route, use the [prepared-run recipe](recoverable_prepared_screening.md).
Match the effective plan including `chemical_state="reference"`. The
[worked driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/edited_caffeine.py)
builds that plan and uses `ScreeningRunStore` and `resume_prepared_run`
in separate Python processes. It also tests a refused restart with the
old query.

## Read the evidence behind a score

In **Results → Saved screening runs**, select **Browse saved work
items** and rank observed scores by **Seeded hit**. Choose a bar in
**Inspect scores in a chart** or inspect the corresponding work key.
The saved details show the seed budget, fitted count and available
site assignments. The same records are accessible from Python.

```python
from pharmacophoremt.screening import LocalPreparedScreeningRun
from pharmacophoremt import pyunitwizard as puw

with LocalPreparedScreeningRun("edited-run").open_results() as reader:
    print(reader.progress()["counts"])
    for row in reader.results():
        report = row["native_result"]
        print(row["source_key"], row["ranking_score"], report["status"])
        if report["status"] == "failed":
            print(report["error"])
            continue
        print(report["search"])
        for assignment in report.get("assignments", []):
            distance = puw.QuantityRecord.from_dict(
                assignment["distance"]
            ).to_quantity(field="distance", unit="nm")
            print(assignment["site_index"], assignment["atom_indices"],
                  puw.get_value(distance, to_unit="nm"), "nm")
```

| CID | Score in both runs | Explanation |
| --- | ---: | --- |
| 1983 | 0 | Two acceptors for three essential sites. All eight seed trials were pruned. No fitted pose exists. |
| 2244 (aspirin) | 1 | The tighter site receives a different atom. The search finds a match on its third fit. |
| 2519 (caffeine) | 1 | Atoms 0, 1 and 5 still match their reference sites. |

For aspirin the assigned atom indices changed from **0, 1, 3** to
**1, 0, 3** in site order. At site 0 the original distance of
0.11833 nm exceeds the new radius. The new distance is 0.01437 nm.
A rigid search can find another fit when the original pose fails.
The binary score records whether a match was found. It does not tell
you which atoms support it.

The two hits tie. Aspirin comes first because it precedes caffeine
in the manifest. This ranking is global across scored work. Here each
CID happens to have one supplied structure. With more conformers you
need an explicit rule to select one result per compound.

## Check the denominator

The [technical exercise](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/guided_expert_journey_receiving.md#edited-caffeine-results--2026-12-27)
labels only the query source as positive. That label checks bookkeeping
and gives no evidence of biological activity. Declare the expected
identities before looking at scores. You can run this cell after
the first stop and again when the worker closes.

```python
keys = [
    "pubchem:1983:conformer:000007BF00000001:structure:0",
    "pubchem:2244:conformer:000008C400000001:structure:0",
    "pubchem:2519:conformer:000009D700000001:structure:0",
]
cohort = [{"input_index": i, "label": int(i == 2)} for i in range(3)]
mapping = [{"input_index": i, "work_key": key} for i, key in enumerate(keys)]
with LocalPreparedScreeningRun("edited-run").open_results() as reader:
    summary = phmt.validation.summarize_screening_run(
        reader, cohort, input_mapping=mapping, score_method="seeded_hit",
        source_metadata={"label": "query source identity only"},
    )
for field in ("n_total", "n_evaluated", "n_pending_work", "n_native_failed"):
    print(field, summary[field])
```

The exercise also runs a separate control with `max_trials=1`. It
exhausts its budget on all three entries.

| Saved state | Scored | Pending | Failed |
| --- | ---: | ---: | ---: |
| First confirmation | 1 | 2 | 0 |
| Resumed and complete | 3 | 0 | 0 |
| Separate one-trial control | 0 | 0 | 3 |

A completed run can include failures. Their score is null in JSONL
and blank in CSV. The zero for CID 1983 is a scored negative. Use
JSONL to investigate an assignment or failure. The two successful
queries produced identical CSV tables.
