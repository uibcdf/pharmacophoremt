# Guided and expert prepared-run journey receiving

**2026-12-31 recheck.** The original click receipt has a different
run context from the current checkout. Exact context checks remain
mandatory. The exercise now names the differing section and explains
how to use the original environment or create a fresh run. Fresh
start, resume and check processes reproduced the panel and expert
agreement. A fourth process matched the new exports and summary.
This recheck used the automated panel path. The [participant session](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session)
remains open. See the [run record](ensemble_validation_sequence.md#measured-decisions).

Owners LMMV/dprada; 2026-11-07 UTC; [#108](https://github.com/uibcdf/pharmacophoremt/issues/108).
The [receipt](evidence/guided_expert_journey_20261107_summary.json) records a
controlled public workflow comparison and its concrete error-recovery correction.
It advances mature-0.x milestone 2; it is not a human usability study.

## Edited caffeine query protocol — 2026-12-27

[Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38)
continues the original prepared-run exercise. This is a technical
rehearsal. Leave the original participant folder and
[observation procedure](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session)
untouched.

1. Authenticate all five original `attempt3` inputs against the
   [postcheck](evidence/pubchem3d_pilot_quantity_postcheck_plan_20261107.json).
   Rebuild the three essential acceptor spheres from CID 2519, reference
   state, structure index 0. Require the original site records including
   atom indices 0, 1 and 5 and radii 0.15 nm. Preserve the original query
   bytes separately from today's model and attribution.
2. Keep the rebuilt query and create a variant named `Caffeine anchor`.
   Change only the radius of site index 0 to 0.05 nm. Save both revisions.
   Require the Python and panel edits to agree on the native JSON including
   the edit history. A pilot construction check passed that comparison.
   Use an independent view to reopen the edited query.
3. Compare the unedited control and the variant with native rigid
   `seeded_hit`, 10,000 trials per input, structure index 0 and reference
   state. Record failures. The previous control in manifest order was
   0, 1, 1. Expect CID 1983 to lack a third acceptor and CID 2519 to keep
   the three identical sites. In the earlier CID 2244 hit, site 0 was
   0.11833 nm from atom 0. That assignment in that pose must fail the
   tighter radius. Test whether another pose or assignment can pass.
4. Use the PharmacophoreMT panel under Add-ons for the edited run and
   public Python operations for a separate expert run. Check query bytes,
   full effective plans and ordered work. Stop after one confirmation.
   Require a fresh process to recover two pending entries, then resume
   without repeating the first. Verify that a stale query cannot resume
   this run. Inspect saved assignments and the evidence for a zero.
   Compare native reports, ranks with ties in manifest order, full JSONL
   and scalar CSV. Preserve distinct run IDs.
5. Exercise validation separately with a **reference identity** label.
   Only CID 2519 supplied this query. Map each original index explicitly.
   Track all three inputs through partial and complete counts. A separate
   run capped at one trial tests terminal budget failures and null scores.
   These labels test bookkeeping only. They carry no activity information.

Use the [shared data workflow](validation_collection.md#shared-validation-data-on-ixtlilton)
and a fresh output directory. Retain molecular data and native reports
outside Git. Keep evidence for panel actions, browser rendering and
first-time user observation distinct.

## Edited caffeine results — 2026-12-27

**The edit changed the fit, even though it preserved every score.**
The [worked example](../docs/content/cookbook/edited_caffeine_query.md)
uses the [protocol](#edited-caffeine-query-protocol--2026-12-27)
committed in `2630e77` before screening. The new model reproduced all
three original site records. The edited model kept the centers, atom
provenance and other sites. Only the first radius changed from 0.15 to
0.05 nm. The saved history retained the original. Indices start at zero.

| CID | Score for both queries | What the saved reports showed |
| --- | ---: | --- |
| 1983 | 0 | Two acceptors, atoms 0 and 1. All eight seed trials were pruned. There was no fitted pose or coverage value. |
| 2244 | 1 | Aspirin changed from atoms 0, 1, 3 to 1, 0, 3 in site order. Atom 0 was 0.11833 nm from site 0 in the original matched pose. Atom 1 was 0.01437 nm away in the new fit. |
| 2519 | 1 | The reference matched atoms 0, 1 and 5 in both runs. |

For aspirin both searches considered 64 seeds. The original pruned 40
and proposed 24, with a match on fit two. The variant pruned 56 and
proposed eight, with a match on fit three. Both stopped at the first
match. For each hit the driver checked acceptor membership and recomputed
all three distances from the saved aligned atom coordinates in nm.
Each distance agreed within 1e-12 nm and lay inside its own sphere.

The ranked work ordinals were 1, 2, 0. Manifest order resolved the tie.
There was one supplied conformer per compound. The unedited and edited
CSV files were identical. Inspect the native JSONL to see the change
in assignments. This example tests query sensitivity and resumption.
It supplies no assay result or estimate of enrichment.

### Reopen, validate and export

The [driver](../devtools/edited_caffeine.py) built and edited models via
Python and a real MolSysViewer `View` with the PharmacophoreMT panel under
Add-ons. It reopened the download and used the local worker. A separate
expert run built a plan from the declared compatibility and explicit
options. It checked query bytes, effective context and ordered manifest
against the panel plan. It used `ScreeningRunStore` and
`resume_prepared_run`. A restart with the unedited query failed the
store's query binding check.

Both routes stopped after CID 1983. On reopening the same two work
keys were pending. Both routes retained the first result and finished
with exactly three started, staged and committed attempts per run.
The unedited control and a separate one-trial control used
`PreparedScreeningRun`. The latter returned three terminal
`search_budget` failures, zero ranked records, null scores in JSONL
and blanks in CSV.

For all four stores `summarize_screening_run` used an explicit map
from original index to work key. Labels 0, 0, 1 mark only which
compound supplied the query. At the stop one result was scored and two
were pending. All three were scored after resume. In the one-trial
control all three were unscored and accounted for as failures.
The [first-time task](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session)
remains independent. Its folder was left untouched.

### What the browser verified

The [probe](../devtools/viewer_addon_browser_probe.mjs) used six controls
with the [fixture](../devtools/viewer_addon_browser_fixture.ipynb) in
JupyterLab 4.6.6 and headless Chrome 159.0.8154.58. It uploaded the
rebuilt source, edited through **Curate a variant** and downloaded the
native JSON. Its SHA-256 matched the query already attached to the
independent prepared job. It stopped after one confirmation, reopened
the folder in a fresh `View`, compared the plan hashes, resumed and
inspected both chart selections. The [panel](viewer_addon_workflow.md#explain-a-saved-seeded-hit--2026-12-27)
displayed the exhaustive zero and the first match with assigned atoms.
The fitted notebook view reproduced all 21 aspirin atoms with maximum
coordinate difference 0 nm. The source view remained empty. No page
errors occurred. Python, the panel handlers, the browser export and a
direct read of the browser store produced identical full JSONL.

This was a real browser session with widget communications on
authenticated loopback. A fresh view shares a kernel. The three Python
commands below tested separate processes. The prepared job in the
fixture used copies of the original manifest and three H5MSM files
alongside the edited query. The browser checked the downloaded edit
against that plan before launch. Validation and the budget control ran
in Python.

### Why attribution matters for this comparison

An early attempt enabled optional PharmacophoreMT attribution in the
expert process and left the new worker at its default. Only
`native_result.attribution` differed on the first confirmation.
The first browser probe also timed out looking for the earlier host tab.
The probe now recognizes the host's Add-ons card and opens the
PharmacophoreMT panel.

With matched scoring settings, `3b7c29e` produced equal native exports
and five passing controls on an already edited query. Extending that
test to the actual browser edit revealed a second mismatch. The scripted
edit inherited the building context while the later widget action used
the default. The only difference in the query was `metadata.attribution`.
The reports carried that difference in `native_result.model_metadata.attribution`.

Revision `6d90cf8` captures the source construction and validation in
their own contexts. Both edits and both scoring routes use the normal
interactive defaults. Ackredit sessions and detached phase reports
remain available. All byte comparisons below include the entire file.
Different attribution settings require separate query identities.

### Reproduction and retained files

Use a private fresh folder on Linux and the [shared data workflow](validation_collection.md#shared-validation-data-on-ixtlilton).
The original input directory is
`phmt-pubchem3d-receiving-20261107-wmmlnn0j/attempt3`. Every command
checks the lengths and SHA-256 digests of all five files against the
[historical inventory](evidence/pubchem3d_pilot_quantity_postcheck_plan_20261107.json)
before and after use. See the [pilot](../docs/content/validation/pubchem3d_library_pilot.md)
for data provenance. Keep the input separate from the rebuilt model.

```bash
export PHROOT=/fast_data_2/MolI/pharmacophoremt/local_data
export CAP="$PHROOT/phmt-pubchem3d-receiving-20261107-wmmlnn0j/attempt3"
export Q="$PHROOT/phmt-edited-caffeine-20261227.pUyshAng"
sha256sum "$Q/SHA256SUMS"
(cd "$Q" && sha256sum --quiet --check SHA256SUMS)

# From the source root, with the selected interpreter and one thread.
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1 NUMBA_NUM_THREADS=1
scratch=$(mktemp -d)
python -B -m devtools.edited_caffeine check "$CAP" "$Q/click/run" --destination "$scratch/readback"
diff -qr "$scratch/readback" "$Q/click/run/verified"

# To create new run IDs, give all three processes the same fresh path.
python -B -m devtools.edited_caffeine start "$CAP" "$scratch/new"
python -B -m devtools.edited_caffeine resume "$CAP" "$scratch/new"
python -B -m devtools.edited_caffeine check "$CAP" "$scratch/new"
```

On Ixtlilton, `phmt-edited-caffeine-20261227.pUyshAng/SHA256SUMS`
has SHA-256 `93d06386360ebcbc95129f563a61da9474902b678b3c5ce1ea6329049911cdc2`.
All 118 files passed readback and group access checks. The original edit
with optional attribution is in `run/` at `3b7c29e6ebd64ffc675e627efafb4d306a022e2a`.
The final edit is in `click/run/` at `6d90cf8e9f20ffc855c5e51bb6672c2656f55c70`.
Both directories preserve distinct IDs for the panel, expert, original
and one-trial control in `verified/summary.json`. The extra browser jobs
have their own IDs in `browser/summary.json`. The closeout readback
reproduced every file in the final `verified/` directory.

| File or comparison | SHA-256 |
| --- | --- |
| Original snapshot manifest | `f1cbd7a82b346f9a5708887152ae8379991e265544a00336b1457226abd565ff` |
| Original received query | `cd0a6a33ca3981429a030a8f96a6ed94825dfece847467a72043b4cda116273d` |
| Rebuilt source in both runs | `f1de5508c483880a04575264411954c90ed94df3372e4b954af0be1db3e8ed37` |
| First edit, optional credits included | `01f21e33a536227bf67e8bfcd9aaf6ad1187ad11c1b7a9db01977e7c601ed834` |
| First summary | `942fca6f67b9b8f8b28742a541b493b28bf44744896fe058ef29cbf508d782bb` |
| Final edit from Python and browser, 84,457 bytes | `d49294bdc1e9d57ce6203447e5c34ef2d2a3db8053e4e8914607aeb6ad97892b` |
| Final summary | `156246c154bd89fa3f0b99e64bc9c4483c975893d05c4296d7c84bcf52a56fcb` |
| Final edited JSONL, 117,188 bytes | `78bcb8e9231853bc5dcc6f4a1f5bcc5729b73877f61b3ce41f092b82bc218ea7` |
| Original and edited CSV, 385 bytes | `9e4b1af7cf211ae5bafb4d0f9388eeb6ff27cf7bb1923c1f4595ae074bb3f9d5` |

`README.txt` and `environment.txt` give the commands, dependency
revisions, native binary and JS hashes. `diagnostic/` retains the failed
wrapper and attribution checks. The final detached Ackredit reports
contained 8 items and 26 uses for start, 6 and 14 for resume, 4 and 12
for check. `credits.py` verified the item references and rendered BibTeX
in `bibliography.txt`. Browser summaries and the two saved-work captures
exclude authentication and profile data.

The [local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#edited-caffeine-task--2026-12-27)
record resource bounds and two failed discovery tests in the shared
environment. Repeat after changes to model history, rigid seeding,
attribution, serialization, saved runs or the Viewer. The PharmacophoreMT
maintainers should review atom identity and full reports before
accepting any new digest.

## Public task and observed barrier

The guided [cookbook](../docs/content/cookbook/recoverable_prepared_screening.md)
uses `PreparedScreeningRun`. The expert route composes public
`ScreeningRunStore` and `resume_prepared_run` with an independently built plan.
Both use the same three original prepared PubChem3D artifacts, saved caffeine
query, explicit compatibility declarations, rigid seeded-hit method, a budget of 10000 trials
and state/frame 0. No new acquisition, preparation or threshold selection.

The baseline demonstrates equal complete effective contexts/query bytes, full
native outcomes, observed ranks and JSONL/CSV bytes after interruption/resume.
Separate run IDs remain separate journal identities. Scores remain 0/1/1; a valid
zero nonmatch is the first confirmation, followed by two new confirmations.

It also reproduces a guided recovery trap: a missing query consumes all three
metadata rows and creates a manifest before query admission fails. A corrected
query then encounters `FileExistsError` at that same manifest destination.
The expert route admits its plan first and has no such metadata/file effect.

The cookbook now calls its existing public plan builder before manifest creation
and metadata traversal. Revised source and the same previously qualified owned
wheel each refuse the missing query with zero metadata pulls and no manifest/run
output, then successfully use those destinations for the corrected query.
Full settings/native/ranking/export equality with the completed expert reference
remains. Manifest-write/export failures retain their separately documented partial
file behavior; no atomic-publication or general source-recovery claim is added.

## Execution evidence and retained failures

The [prospective plan](evidence/guided_expert_journey_plan_20261107.json) was
[declared before execution](https://github.com/uibcdf/pharmacophoremt/issues/108#issuecomment-6703534288).
The [first overlay](evidence/guided_expert_journey_execution_20261107.json)
corrects an unexecuted attribution-field assumption from source inspection.
The [continuation](evidence/guided_expert_journey_execution_20261107_attempt2.json)
and [revised-recipe overlay](evidence/guided_expert_journey_execution_20261107_attempt3.json)
retain their distinct source/recipe identities. An incorrectly transcribed hash
in the declaration comment was [corrected before revised execution](https://github.com/uibcdf/pharmacophoremt/issues/108#issuecomment-6703600689).

| Phase | Query failure / metadata | Corrected query | Full parity |
| --- | --- | --- | --- |
| Original guided baseline | Leaves manifest; consumes 3 rows; valid retry blocked | Completed separately with fresh destinations | Original completed guided results retained |
| Expert baseline continuation | Plan admission precedes metadata/output | Partial/resume completes | Full settings/native/ranks/export bytes agree |
| Revised guided source | No manifest/run; consumes 0 rows | Same-destination retry and resume complete | Agrees with completed expert reference |
| Revised guided installed wheel | No manifest/run; consumes 0 rows | Same-destination retry and resume complete | Agrees with completed expert reference |

The first baseline completes the guided scientific work and then fails a harness
assertion requiring global Ackredit absence. The continuation reads that existing
run and executes only the unfinished expert route; it does not recompute the
guided results. Original source/log/failure receipt remain. All later phases
preserve the same native bodies and actual producer versions without normalization.
Authentic closed partial database copies are retained for this new case. They
do not replace the absent older historical partial files.

A separate cold import probe observes Ackredit absent after host imports, query
planning and prepared-file reading, then loaded by MolSysMT's actual recognition
attribution boundary. PHMT's default capture adds no top-level native attribution
field; it does not globally govern nested providers. MolSysMT retains its own
bibliography and provider behavior. The public activation/session clarification
request is [MolSysMT#292](https://github.com/uibcdf/molsysmt/issues/292#issuecomment-6703588216).
No provider flag, private implementation, optional dependency or session policy is
patched or suppressed. This observation establishes no scientific-result defect.

## Actual receiving scope

Package/runtime Python files and the MolSysMT native binary remain unchanged.
The same owned wheel, SHA-256
`df36ba5e2d8e726813d4ce16ae36ce9738ad897a3f25eb3a7f81f7b8c71aa6db`,
is used without rebuilding; 208 installed wheel payload files are reverified.
Installed recipe imports both PHMT namespaces from the owned `/tmp` target and
runs outside the checkout, with the same recorded scientific source providers.
This is bounded Linux/Python3.14 receiving, not a new PHMT artifact, complete
public dependency installation, supported platform matrix or release gate.

Heavy runs are serial: CPU 19/quota 100%, one backend thread, nice 19/idle I/O,
512 MiB/no swap/tasks 32 with pressure checks. Measured successful peaks:
231,198,720 bytes for the expert continuation, 231,829,504 for revised source,
231,448,576 for installed. No OOM/max events. The first failed harness did not
capture its terminal peak; no replacement value is invented. These observations
are not throughput or memory-efficiency benchmarks.

Whole original input/native/legacy-file identities remain unchanged. Full
query/database/native/attribution bodies stay local in
`build/phmt-guided-expert-20261107-ipd_7x6x`; only own controls/scalar/hash evidence
is archived. Repeated routes, the diagnostic probe and the same three artifacts
are not new independent compounds or extra distinct scientific tests.

The recipe correction uses existing public operations and adds no API, runtime,
dependency, schema or scoring change. Human usability, broader source operations,
MolSysMT#624 collections, both biological studies and representative scale remain
open. Next deliver public complete-view JSONL/scalar-CSV export so routine users
can reuse the existing result semantics without recreating their field projection.
