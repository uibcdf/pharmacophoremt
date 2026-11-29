# Save, interrupt and resume prepared screening

This development-source recipe extends
[incremental prepared screening](prepared_incremental_screening.md) with a saved
run. It uses public PHMT/MolSysMT operations and an independent saved-result
reader. Selected source controls and one bounded owned-wheel receiving pass;
full supported installed/public qualification remains pending. Use a qualified
installation context and your own authorized,
unchanged prepared artifacts.

## Supply prepared inputs

Supply `records` with `path`, `work_key`, `source_key` and `occurrence_key`, a
native saved `query_path`, and fresh `manifest_path`, `run_path`, `jsonl_path`
and `csv_path` destinations. Supply `compatibility` with explicit JSON values
for all six boundaries: `prepared_snapshot`, `preparation`, `features`, `index`,
`grouping` and `numerical`. `index` may be `None` when no index is used. These
are declarations from the qualified producer, not molecular authentication.
Here `records` is a re-iterable sequence of metadata: manifest creation and each
reopened molecular pass traverse it separately. A one-pass source needs its own
explicit reopen operation. An occurrence, state or conformer is not automatically
an independent compound.

The example chooses native rigid `seeded_hit` search with a finite10000-trial
budget and frame/state0. Keep query, prepared data and settings unchanged while
consuming. The application owns reader and optional attribution lifetimes.

## Run in a bounded local process

`LocalPreparedScreeningRun` captures a native plan and an ordered sequence of
prepared H5MSM records for a bounded Linux worker. Each record supplies a
`path`, `work_key`, `source_key` and `occurrence_key`. Include `sha256` and
`bytes` together to check a declared snapshot identity during capture.
The API is also usable from scripts and notebooks without a viewer.

For the retained [PubChem3D pilot](../validation/pubchem3d_library_pilot.md),
pass its prepared snapshot manifest and an exact native query file.

```python
from pharmacophoremt.screening import LocalPreparedScreeningRun

run = LocalPreparedScreeningRun.from_pubchem3d_pilot(
    "my-pubchem3d-run",
    "received-pubchem3d/snapshot-manifest.json",
    "received-pubchem3d/query.json",
    local_execution=True,
)
plan = run.review()
```

Call `run.start(max_confirmations=1)` for a first pass, then check
`run.progress()` from a later cell or command. Use `run.stop()` to request a
stop at a confirmation boundary. Reopen the same directory with
`LocalPreparedScreeningRun("my-pubchem3d-run", local_execution=True)` and call
`start()` to resume outstanding work. After the worker exits, use
`with run.open_results() as reader:` to inspect the saved native evidence.
Enable local execution when the host permits this route. Resume requires the
same native software binding. Saved inspection also works for earlier bindings.

New local requests bind the ordered snapshot SHA-256 values to the native
run ID. Call `run.read_pose_input(work_key)` to recover one detached MolSys
and its file receipt from a new request. Use `run.open_results()` to confirm
the result identity and compare the original work mappings before using the
snapshot with an outcome. The viewer addon does this automatically for its
[saved pose views](viewer_addon.md#rank-observed-scores-and-open-a-saved-pose).
Version 1 local requests retain their resume and result inspection operations.

## Start and resume a run

Use the [plan inspection recipe](prepared_run_plan_inspection.md) to review exact
query identity and captured settings before creating the run. `plan.describe()`
returns detached data; interactive plan display omits query/context payloads.

The native plan builder, plan inspection and reconstruction, and the
`PreparedScreeningRun` create, open, resume and result operations accept
keyword-only `skip_digestion=False`. Use the default for ordinary calls.
The control applies to the call that receives it. Saved plan and run binding
checks still apply when it is `True`, and the evaluator validates its own
options independently.

```python
import json
from contextlib import closing
from pathlib import Path

import molsysmt as msm
from pharmacophoremt.screening import (
    PreparedInput, PreparedScreeningRun, build_prepared_run_plan,
)
from pharmacophoremt_results import ScreeningRunView


def prepared_entries(records):
    for record in records:
        yield PreparedInput(
            **{key: record[key] for key in (
                'work_key', 'source_key', 'occurrence_key',
            )},
            molecular_system=msm.h5msm.read(str(record['path'])),
        )


def plan_for(query_path, compatibility):
    return build_prepared_run_plan(
        str(query_path), screening_method='rigid', score_method='seeded_hit',
        compatibility=compatibility,
        constructor_options={'search_method': 'seeded_hit', 'max_trials': 10000},
        evaluation_options={'structure_index': 0, 'chemical_state': 0},
        on_error='record',
    )


def start_partial_run(records, query_path, compatibility, manifest_path, run_path):
    # Admit the query/settings before consuming metadata or creating the manifest.
    plan = plan_for(query_path, compatibility)
    # The producer retains the exact manifest for a later compatible restart.
    with Path(manifest_path).open('x', encoding='utf-8') as manifest:
        for record in records:
            mapping = {key: record[key] for key in (
                'work_key', 'source_key', 'occurrence_key',
            )}
            manifest.write(json.dumps(mapping, sort_keys=True, separators=(',', ':')) + '\n')
    with PreparedScreeningRun.create(
        str(run_path), plan=plan, manifest_path=str(manifest_path),
        run_id='prepared-screening:example:1',
    ) as run:
        entries = prepared_entries(records)
        with closing(entries), closing(run.resume(entries)) as outcomes:
            first = next(outcomes, None)
    # A controlled stop: any confirmed first outcome is already saved.
    with ScreeningRunView.open(str(run_path)) as view:
        return view.summary(score_method='seeded_hit@1')


def resume_and_export(
    records, query_path, compatibility, manifest_path, run_path,
    jsonl_path, csv_path,
):
    plan = plan_for(query_path, compatibility)
    newly_confirmed = 0
    with PreparedScreeningRun.open(
        str(run_path), plan=plan, manifest_path=str(manifest_path),
    ) as run:
        entries = prepared_entries(records)  # Replay the declared sequence.
        with closing(entries), closing(run.resume(entries)) as outcomes:
            for outcome in outcomes:
                newly_confirmed += 1
    # Export the authoritative complete view, including earlier confirmations.
    with ScreeningRunView.open(str(run_path)) as view:
        summary = view.summary(score_method='seeded_hit@1')
        exports = {
            'jsonl': view.to_jsonl(jsonl_path),
            'csv': view.to_csv(csv_path),
        }
    return {'newly_confirmed': newly_confirmed, 'saved': summary, 'exports': exports}
```

```python
partial = start_partial_run(
    records, query_path, compatibility, manifest_path, run_path,
)
summary = resume_and_export(
    records, query_path, compatibility, manifest_path, run_path,
    jsonl_path, csv_path,
)
```

To continue an existing run in another session, define the functions and call
only `resume_and_export` with the same compatible query, manifest, declarations
and prepared sequence. Creation and export refuse existing destinations. Each
export publishes a complete file after writing; the two exports are separate
operations. If the second fails, the first remains complete. Inspect its returned
receipt or use a fresh destination for a later export; do not resume science just
to export saved results. The database retains query bytes and attempt history.

Export needs an existing output directory and filesystem support for exclusive
hard links. Before publication, failure leaves no new destination and attempts to
remove its private staging file. After publication, a cleanup failure raises
`ScreeningRunError` with `published=True`, `receipt` and `temporary_path` in
`error.extra`; the destination is complete. Cleanup failures remain visible.
Receipts retain original configuration, actual bytes/SHA-256 and pending counts.
Use fresh export destinations rather than appending generator deliveries.

Query and setting admission precede manifest creation and metadata traversal.
A missing or invalid query leaves those destinations available for a corrected
retry. A failure after manifest writing starts can still leave a partial file;
inspect that file and use a fresh destination when needed.

For expert composition, `ScreeningRunStore` receives `plan.query_bytes`,
`plan.context` and the same ordered manifest, and `resume_prepared_run` consumes
the prepared entries. `PreparedScreeningRun` composes those public operations.
Both routes expose the same effective settings and native evidence; separate
run identifiers retain their own journal identities.

The resume iterator yields only new confirmations. A stop after commit but before
delivery can hide a result from that iterator's consumer; saved `results()` still
recovers it. Confirmed failures remain unscored and are not retried in that run.
Changed settings, queries or a deliberate failure retry require a new run identity,
optionally linked with `parent_run_id`, retaining the original evidence.

### Diagnose a refused restart

Both `PreparedScreeningRun.open()` and `ScreeningRunStore.open()` report a saved
binding mismatch as `ScreeningRunError` (`PHMT-E201`). The message names the first
mismatch in the order below. In Python, read `error.extra.get('binding')` for the
same distinction.

| `binding` | What to check |
| --- | --- |
| `query` | Use the original native query bytes. `ScreeningRunView.query_bytes` provides the saved artifact. |
| `context` | Compare the plan description with `ScreeningRunView.configuration['context']`. Check the effective settings, compatibility declarations and runtime identity. |
| `manifest` | Use the original ordered JSONL manifest, including its exact bytes. A reformatted copy changes its file identity. |

A missing manifest is a file access error. The saved outcomes remain readable
after either refusal. With the original compatible inputs, resumption evaluates
only the work that still needs confirmation.

### Start a linked run after a software change

When the software binding changes, use `ScreeningRunView` to inspect the
original run. Its saved progress and outcomes remain available. If you need
results under the current software, review the preparation and compatibility
declarations against your original inputs and build a current plan.

For this example, keep the same query, ordered manifest, prepared records and
reviewed settings. Supply `original_run_path`, a fresh `new_run_path` and a
distinct `new_run_id`. Use `query_path` and `manifest_path` for the original
artifacts. If you need to restore the query file, read `original.query_bytes`
while the saved view is open. Set `reviewed_compatibility` to the producer
declarations you verified for these records.

```python
from hashlib import file_digest
from pharmacophoremt_results import canonical_json

with ScreeningRunView.open(str(original_run_path)) as original:
    saved = original.configuration
    original_progress = original.progress()

parent_run_id = saved['run_id']
if new_run_id == parent_run_id:
    raise ValueError('Choose a different run ID for the linked run.')

with Path(manifest_path).open('rb') as manifest:
    if file_digest(manifest, 'sha256').hexdigest() != saved['manifest_sha256']:
        raise ValueError('Supply the original ordered manifest bytes.')

saved_context = saved['context']
plan = build_prepared_run_plan(
    str(query_path), compatibility=reviewed_compatibility,
    **saved_context['execution'],
)
description = plan.describe()
if description['query']['sha256'] != saved['query_sha256']:
    raise ValueError('Supply the original query bytes.')
for field in ('execution', 'compatibility'):
    if canonical_json(description['context'][field]) != canonical_json(saved_context[field]):
        raise ValueError(f'Review the current {field} against the saved context.')
```

Inspect `original_progress` and compare the saved and current `runtime` records.
The hash checks identify the original files. Keep the replay source and its
prepared contents consistent with the verified declarations. Choose one of the
two writer routes below with the fresh destination.

For the guided route, create the child and replay the declared inputs from
the start.

```python
with PreparedScreeningRun.create(
    str(new_run_path), plan=plan, manifest_path=str(manifest_path),
    run_id=new_run_id, parent_run_id=parent_run_id,
) as run:
    with closing(prepared_entries(records)) as entries:
        with closing(run.resume(entries)) as outcomes:
            newly_confirmed = sum(1 for _ in outcomes)
```

For the expert route, supply the same plan and manifest to the store and use
`resume_prepared_run` to evaluate the inputs.

```python
from pharmacophoremt.screening import resume_prepared_run
from pharmacophoremt_results import ScreeningRunStore

with ScreeningRunStore.create(
    str(new_run_path), query_bytes=plan.query_bytes, context=plan.context,
    manifest_path=str(manifest_path), run_id=new_run_id, parent_run_id=parent_run_id,
) as store:
    with closing(prepared_entries(records)) as entries:
        with closing(resume_prepared_run(store, entries, plan=plan)) as outcomes:
            newly_confirmed = sum(1 for _ in outcomes)
```

Each new run starts with the full declared workload. `parent_run_id` records
the provenance link and prior confirmations stay in the original run. After
closing the writer, open the child with `ScreeningRunView` to inspect its own
progress and parent ID in `configuration`.

Use the [saved comparison recipe](saved_run_comparison.md#compare-an-archived-run-with-its-linked-run)
to inspect both runs' progress and compare scores on an explicit labelled cohort.

## Read progress without screening

Check saved progress without choosing a ranking criterion or loading the main
scientific package:

```bash
python -m pharmacophoremt_results RUN.sqlite3 --summary
```

The JSON response separates confirmed, failed and pending work, and retained
attempts. Staged unconfirmed evidence remains pending. Completion includes
confirmed failures and refers to declared work items, not independent compounds
or biological coverage. In Python, use `view.progress()` on an open
`ScreeningRunView`; a writer offers the same `progress()` between writes.
Close the writer before opening a read view. Opening verifies all saved evidence;
the first progress call scans confirmed outcomes. Further calls on that same
read-only view reuse detached counts. Close and reopen the view to inspect a
later writer state. Writer progress remains fresh between writes.

## Inspect declared work in pages

Inspect the original work/source/occurrence mappings, including pending and
unpublished entries, without choosing a score or loading the scientific package:

```bash
python -m pharmacophoremt_results RUN.sqlite3 --work-items
python -m pharmacophoremt_results RUN.sqlite3 --work-items --limit 10 --offset 10
```

Each JSON page uses `pharmacophoremt.screening-work-page@1`. `records` retains
manifest order and the original `manifest_ordinal`, `work_key`, `source_key` and
`occurrence_key`. The response also includes the original `run_id`, `run_format`,
ordered-work checksum `work_sha256`, `declared_work`, selected `offset`/`limit`
and `next_offset`. Use `next_offset` for the next page; `null` means no later work.
The default page has at most ten records. `--limit` must be positive and
`--offset` nonnegative; an offset beyond the end returns an empty page.

These are declared mappings, not ranked hits or per-item status results. Use
`--summary` for progress counts and the exports below for confirmed outcomes.
Repeated source/occurrence keys remain distinct work; they do not establish
chemical identity or independent compounds. No query, context or native payload
is included. Reading still verifies the entire saved run; offset traversal is
linear and retained page memory grows with the requested limit. Pagination does
not establish large-library performance. Legacy files require `--allow-legacy`.
Work inspection cannot be combined with scoring, summary or outcome-export flags;
`--offset` applies only to this mode. Admission/iteration/close failures exit2
without success JSON, preserving the original database.

For one exact work key, including its original confirmed evidence or explicit
pending state, use [saved input detail](saved_work_inspection.md). This is also
available through the public `view.work_item(work_key)` operation.
That recipe also shows `--work-items --status failed` or `--status pending` to
locate selected work before inspecting a key; its offsets address the selected
stream and original manifest ordinals remain intact.

## Inspect and export the saved view

To inspect observed ranks, choose the original scoring criterion explicitly:

```bash
python -m pharmacophoremt_results RUN.sqlite3 --score-method seeded_hit@1 --limit 10
```

Export all confirmed results directly from the command line:

```bash
python -m pharmacophoremt_results RUN.sqlite3 --to-jsonl outcomes.jsonl
python -m pharmacophoremt_results RUN.sqlite3 --to-csv outcomes.csv
```

These commands use the same public methods as the Python example below and print
their export receipt as JSON. Export includes negatives and failures, with
pending counts in the receipt; it takes no ranking criterion or limit. Combining
export with `--score-method`, `--limit` or both output formats is refused. Summary
also refuses ranking options and cannot be combined with export. Legacy
files still require explicit `--allow-legacy`.

Handled errors exit2 without a success response. If a complete file was published
before cleanup or view-close failed, stderr also carries a JSON line with
`published: true`, the receipt, catalog code and any remaining temporary path.
Inspect that completed file and receipt before retrying; fresh destinations are
never overwritten. Original configuration in the receipt remains caller-owned.

Exporting an existing run needs only the saved database and fresh output paths;
it does not require reopening its molecular inputs or resuming science:

```python
from pharmacophoremt_results import ScreeningRunView

with ScreeningRunView.open(run_path) as view:
    native_receipt = view.to_jsonl(jsonl_path)
    table_receipt = view.to_csv(csv_path)
```

The companion requires the declared ArgDigest/SMonitor support dependencies,
without loading molecular/numerical or attribution providers. It reads stored
evidence and creates no new scientific credit. The command emits scalar observed
results; full `results()` and `query_bytes` can contain geometry and remain under
the caller's storage/export authority. Legacy experimental runs require explicit
`allow_legacy=True` in the reader or `--allow-legacy` in the command; public
resume never implicitly migrates them.

Observed rankings cover scored work only, with manifest-order ties. Valid negative
scores are zero; terminal failures are `None`, exported as JSON null/empty CSV
cells. Work completion can include failures. Native search budgets and coverage
remain inspectable; geometric evidence does not establish biological activity.

Reexecution checks exact saved query/settings and conservative software identity.
Relocation of identical code/data is separate from a code change. A refused
software binding does not imply changed chemistry. Reading preserves original
versions and does not require original producer versions or molecular files.
Managed collections, scientific cross-version compatibility and platform/power-loss
durability retain their separate qualification.
