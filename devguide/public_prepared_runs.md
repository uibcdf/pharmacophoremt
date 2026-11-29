# Public prepared screening runs and independent saved-result reading

Owners LMMV/dprada; 2026-11-07 UTC;
[#108](https://github.com/uibcdf/pharmacophoremt/issues/108), mature-0.x milestone2.
Source and bounded owned installed-wheel receiving pass. The
[prospective plan](evidence/public_prepared_runs_plan_20261107.json) was
[declared before execution](https://github.com/uibcdf/pharmacophoremt/issues/108#issuecomment-6702125074).
The executed evidence and actual counts are recorded below.

## One public task, separate scientific and saved-reading boundaries

The scientific API belongs to `pharmacophoremt.screening`:
`PreparedRunPlan`, `build_prepared_run_plan`, `resume_prepared_run` and
`PreparedScreeningRun`. A caller saves a native query and ordered three-key work
manifest, declares preparation/input compatibility, creates a run, consumes an
incremental result iterator, closes it and later reopens the same compatible run.
The friendly run class owns its store; it does not own the supplied readers.
Expert composition exposes the same native plan and publication operations.

`pharmacophoremt_results` is an independent companion package in the same
distribution. `ScreeningRunStore` owns transaction/publication and
`ScreeningRunView` owns read-only saved inspection. The public reader and
`python -m pharmacophoremt_results` use ArgDigest's standard contracts and
SMonitor, without importing the main PHMT, molecular, numerical or attribution
namespaces. Their private storage core remains standard-library-only.
This preserves meaningful historical reading without changing PHMT's intentional
application-preserving eager unit-policy initialization.

The [complete export contract](saved_result_exports.md) adds
`ScreeningRunView.to_jsonl(path)` and `.to_csv(path)`, with a detached original
configuration/byte-digest receipt and explicit pending counts. These methods use
the same complete saved view, including zero negatives and confirmed failures.
JSONL retains original native evidence; CSV projects scalar fields. A private
file is completed before exclusive publication; existing destinations are never
replaced. Export is separate from ranking and scientific resumption.
The [CLI contract](saved_result_cli.md) composes those same methods through
`--to-jsonl FILE`/`--to-csv FILE`, preserving the existing ranked inspection
syntax and explicit legacy admission. Source controls and bounded independent
installed reader/command receiving pass. This
does not clear complete source/governance or installed scientific gates.

The [criterion-independent progress increment](saved_run_progress.md) adds
`progress()` to the public store/view and CLI `--summary`, reusing the same scan.
Its102 selected source cases and57 same-wheel installed library bodies pass. Existing
criterion-specific summaries/ranks and scientific run contracts are unchanged.

## Explicit plan inspection — 2026-11-08 UTC

Public `PreparedRunPlan.describe()` returns two detached records: `query` with
the captured artifact's exact byte count/SHA-256, and `context` with the unchanged
complete original plan schema, producer declarations, expanded native settings
and runtime binding. Console repr is bounded to method/criterion and query
size/hash; raw query bytes and context are omitted. The same private projection
serves representation and the definition-owned ArgDigest/SMonitor method.

This inspection parses the captured context and hashes the captured bytes; it
does not reread the query file, reconstruct an evaluator, borrow prepared inputs,
compare the current runtime or earn scientific credit. Output is detached finite
JSON, not a new saved-plan schema. Cost depends on captured bytes/context; no
speed or large-context capacity claim is made. Context may contain private caller
metadata and does not gain disclosure authority through description.

The [inspection recipe](../docs/content/cookbook/prepared_run_plan_inspection.md)
uses real public query admission with no molecular system or fitting. Fields,
dataclass equality/hash/frozen behavior and native query/context/run schemas stay
unchanged. The old scientific construction/resume bodies are AST-identical.
The addition changes PHMT source identity: the existing conservative software
binding can therefore require a new linked run even with unchanged chemistry.
Independent historical reading remains separate.

[#150](archive/inspect_prepared_run_plans.md) retains the original
synthetic repr observation and [source](evidence/prepared_plan_inspection_source_20261108_summary.json)/[owned installed](evidence/prepared_plan_inspection_installed_20261108_summary.json)
receipts:25distinct selected source cases and the same22inspection/alias bodies
plus exact recipe from one wheel. Source and owned original runtime records
differ only in the PHMT source fingerprint from generated version data; no
producer metadata is normalized or old run implicitly rebound. Full supported
installed/public/platform and native#148
measurement remain separate. No provider/prefix/native artifact is changed.

The subsequent [full source checkpoint](plan_api_ci_checkpoint.md) now receives
exact27c1178/run42451906584/attempt1:2505full-suite cases pass in all eight
Linux/macOS arm64 Python3.11–3.14cells, with full native commands and coverage
verified. This includes the inspection/alias bodies and preserves the original
source/owned-wheel producers. It does not replace supported exact-file installed,
public-provider, biological, usability or molecular-performance qualification.

## Native prepared-run argument controls — 2026-11-28

The plan builder, `PreparedRunPlan.describe()` and `.new_evaluator()`, the
expert `resume_prepared_run()` function and the `PreparedScreeningRun`
constructor and operations for create, open, resume, results, attempts,
summary and ranking expose keyword-only `skip_digestion=False`. The existing
closed contracts use the shared boolean digester. A literal `True` bypasses
only the outer call's argument digestion. Native evaluator, writer, manifest
and runtime binding checks still apply. Child operations retain their usual
admission. Execution options in saved plans still refuse `skip_digestion`.
[Cookbook](../docs/content/cookbook/recoverable_prepared_screening.md#start-and-resume-a-run)

The focused baseline at `74c8e2d` recorded 14 failures caused by the missing
keyword and one pass. After the change, 157 selected source cases passed.
They cover all three plan methods, default and explicit modes, lazy input
borrowing, fresh and resumed work, original query and context bytes, and
rejection of incompatible query, context, manifest and software bindings.
The selection also includes the bounded Viewer worker and independent
saved-reader and export controls. Ruff lint and format checks passed.
The strict Sphinx build rendered the updated cookbook from the checkout.
It reported the existing editable metadata version `0.6.0`.

The run used Python 3.14.10 from `MolI_dev@3.14`, published Pytest Receptor
1.2.0, the ArgDigest checkout at `74b15e3`, the SMonitor checkout at `39b93d4`
with existing local changes, and the isolated MolSysMT `be9aadc06` and
MolSysViewer `8fbb17e` roots. It used one CPU, one numerical thread, `nice 10`
and idle I/O priority. The selected tests took 38.93 seconds and the 2 GiB
service peaked at 586.5 MiB with zero swap. The selected log and JUnit XML are
in `build/phmt-prepared-argument-controls-20261128/`. The wider [API audit](pending_proposals/review_python_ecosystem_policy_adoption.md)
and exact-head installed and full qualification remain open.

## Local prepared-worker boolean admission — 2026-11-28

The eight `LocalPreparedScreeningRun` entry points validate `skip_digestion`
through the shared screening boolean pipeline. Invalid controls such as
`1`, `"yes"` and `None` raise an argument error before capture, reopening,
worker management or result inspection. Literal `True` bypasses the local
pipeline. Request identity, execution opt-in, worker budgets and result
binding stay enforced by the local worker's existing operations. The
PharmacophoreMT panel still requires plan review before launch.

The baseline at `8a165bb` failed all 24 admission guards. The 187 selected
source cases passed after the change, including those guards and the headless
capture/reopen control with default and explicit digestion modes. The worker
regression refuses 33 confirmations even with `skip_digestion=True`, then
completes a valid rigid screening pass and opens the exact saved pose. The panel regression
also covers a refused launch, fresh review, a bounded pass, stop, reopen,
resume and export through the saved reader. [API audit](pending_proposals/review_python_ecosystem_policy_adoption.md#local-prepared-worker-boolean-admission--2026-11-28)

The source selection reused the development provider roots listed above and
took 39.54 seconds on one CPU and one numerical thread with `nice 10` and idle
I/O priority. The 2 GiB unit peaked at 644.6 MiB with zero swap. The baseline
log, final log and JUnit XML are in `build/phmt-local-worker-arguments-20261128/`.

## Independent reader argument control — 2026-11-28

The ten decorated `ScreeningRunView` operations expose keyword-only
`skip_digestion=False` for opening, work and source inspection, progress,
summary, ranking, iteration and JSONL/CSV export. The independent companion's
registry checks that the flag is a Python boolean and reports invalid values
with `PHMT-E201`. A literal `True` skips the selected method's argument
digestion. Callers using it supply canonical paths, filters and criteria.

Both modes verify the complete saved database at open, including unpublished
attempts and outcomes outside the requested ranking. Legacy files still
require `allow_legacy=True`. Ranked inspection enforces the saved criterion
and valid limits. JSONL and CSV exports retain exclusive publication and their
original receipt format. The reader and exporter keep their independent
standard-library storage layer and require no scientific imports.
[User recipe](../docs/content/cookbook/saved_run_analysis.md)

Five focused baseline cases failed at `bc17257` when the control was absent.
After the change, 260 selected source cases passed. The guarded subprocesses
obtained identical read projections and byte-identical CSV/JSONL files in
both modes, with matching receipts apart from their output paths. The
selection also exercised the saved-run CLI, cohort analysis and comparison,
and a prepared run reopened and exported through the panel.

The source selection used Python 3.14.10 in `MolI_dev@3.14`, Pytest Receptor
1.2.0, ArgDigest `81f1c55`, SMonitor `39b93d4` with existing local changes, and
the isolated MolSysMT `be9aadc06` and MolSysViewer `8fbb17e` roots. It took
32.78 seconds on one CPU and one numerical thread with `nice 10` and idle I/O.
The 2 GiB unit peaked at 431.9 MiB with zero swap. Logs and JUnit XML are in
`build/phmt-saved-reader-arguments-20261128/`. Full exact-candidate validation
is tracked in [Forgejo #41](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41).
Ruff, the developer report checks and strict Sphinx HTML passed. The build
used current source with the existing editable version metadata.

## Independent writer argument control — 2026-11-28

The 12 decorated `ScreeningRunStore` operations expose keyword-only
`skip_digestion=False`. They reuse the independent companion's boolean digester
and `PHMT-E201` diagnostics. A literal `True` bypasses argument digestion for
the selected call and expects canonical arguments. Writer admission still
requires exact query bytes, canonical context and the original ordered manifest
on reopening. Creation keeps exclusive destination ownership and a legacy
ledger remains read-only through the separate reader route.

The existing attempt transactions still distinguish started, staged and
confirmed work. Staging checks the work mapping and native result. A staged
payload stays pending until publication. Republishing the same attempt is
idempotent, and a competing outcome cannot replace a confirmed one.
[User recipe](../docs/content/cookbook/saved_run_analysis.md)

Three focused baseline cases failed at `9b53208` because the operations lacked
the keyword. After the change, 289 selected source cases passed. They cover
query, context and manifest mismatch before mutation, pending staged attempts,
publication conflicts and exclusive creation. A fresh subprocess blocked
scientific imports and verified equivalent creation, staging, reopening,
confirmation and inspection in both modes. The suite also exercised the
independent reader, exports, analysis and the panel's recovery path.

The selection used Python 3.14.10 in `MolI_dev@3.14`, Pytest Receptor 1.2.0,
ArgDigest `81f1c55`, SMonitor `39b93d4` with existing local changes, and the
isolated MolSysMT `be9aadc06` and MolSysViewer `8fbb17e` roots. It took 43.98 seconds
on one CPU and one numerical thread with `nice 10` and idle I/O. Peak memory
was 588.5 MiB under the 2 GiB service limit, with zero swap. Logs and JUnit XML
are in `build/phmt-saved-writer-arguments-20261128/`. Ruff, the developer report
checks and strict Sphinx HTML passed. The documentation used current source
with the existing editable version metadata.

## Canonical JSON argument control — 2026-11-28

The independent companion's `canonical_json()` accepts keyword-only
`skip_digestion=False`. It uses the same boolean admission and `PHMT-E201`
diagnostic as the reader and writer. In both modes the standard-library codec
produces compact UTF-8 text with sorted keys. It keeps valid numeric and unit
records and refuses nonfinite numbers, nonstring keys, unsupported values,
cycles and strings that cannot be encoded as UTF-8. The text and byte digests
remain compatible with existing saved evidence.

The companion exposes the control on all 23 decorated operations. Fresh
subprocess checks block scientific imports and exercise the writer, reader
and codec through their ordinary and explicit modes.

Four focused cases failed before the codec accepted the keyword at `bb770c4`.
The expanded selection uncovered five older regression cases still expecting
`skip_digestion` to be an unknown keyword in plan description or saved-work
inspection. Their updated assertions check exact results in both modes and
continue to reject undeclared keywords.

After those corrections, all 423 selected source cases passed in 63.64 seconds.
The selection used Python 3.14.10 from `MolI_dev@3.14`, Pytest Receptor 1.2.0,
ArgDigest `81f1c55`, SMonitor `39b93d4` with existing local changes and isolated
MolSysMT `be9aadc06` and MolSysViewer `8fbb17e` roots. It ran on one CPU and one
numerical thread at `nice 10` and idle I/O priority. The 2 GiB unit peaked at
590.4 MiB with zero swap. Original and final logs and JUnit XML are in
`build/phmt-canonical-json-arguments-20261128/`.

## Version and compatibility contracts

New public stores write `pharmacophoremt.screening-run@1`. The legacy
`pharmacophoremt.reference-ledger@1` remains an experimental historical format.
Public reading admits that format only with explicit `allow_legacy=True`;
public writing/resume must never implicitly convert it. Old support-store
entrypoints keep their legacy semantics through the one private implementation.
No previously saved query/context, attempt or outcome is rewritten by promotion.

Saved reading validates schema, checksums, mapping, every attempt and every
outcome, including evidence outside the requested top results. It retains
original query bytes, native fields, source multiplicity, producer versions and
attribution. It compares no current scientific provider, executes no stored
code or molecular calculation and records no new scientific credit. These
checks establish internal consistency, not authenticity or scientific validity.

The new public envelope enforces `seeded_hit@1`'s declared binary value:1 for
matched work and0 for not-matched work; failures remain unscored. This validates
the stored field without reconstructing fitted witnesses or importing scoring
providers. Even a checksum-valid conflicting score is refused. Explicit legacy
reading preserves the original experimental admission rules and values rather
than rewriting them to the newer format's contract.

Reexecution uses a separate `pharmacophoremt.prepared-run-plan@1` binding. Exact
query bytes, detached effective settings, six producer compatibility declarations,
interpreter/provider versions and location-independent PHMT/companion source
content determine compatibility. A code or byte-spelling change can conservatively
require a new linked run without implying changed chemistry. This is not an
automatic scientific-compatibility evaluator or complete native/provider closure.
Changed queries/settings and retries of terminal failures use new run identities.
The original run remains readable; `parent_run_id` is a provenance link.

The [linked-run recipe](../docs/content/cookbook/recoverable_prepared_screening.md#start-a-linked-run-after-a-software-change)
reads the saved query, effective settings and recorded runtime. For a fresh
run with the same intended work, it verifies the original query and manifest
hashes, compares reviewed declarations and builds a current plan. Both writer
routes replay the entire manifest under a new run ID. The
[cross-source exercise](archive/prepared_linked_run_after_software_change.md)
verifies this with an original run retained before a change to the companion.

Native JSON I/O and evaluators remain the authorities for query schemas, physical
units, options, geometry, scores, failure causes and actual attribution. The run
adapter stores their existing explicit native records without interpreting bare
numbers as quantities or normalizing producer versions. MolSysMT#624 retains
molecular collection/preparation/lifetime/snapshot ownership; supplied snapshot
identities remain producer declarations.

## Publication, interruption and source ownership

One exclusive writer owns a SQLite connection. Started attempts, staged evidence
and confirmed terminal publication remain separate transactions. Reexecution may
repeat unconfirmed work; confirmed outcomes, including failures, are immutable
and skipped. Confirmation occurs before an outcome is yielded. Consequently,
the resume iterator yields only new confirmations; `results()` is the complete
authoritative saved view. Appending iterator delivery to an external file is not
an exactly-once export protocol. Fresh exports must read the saved complete view.

Resume checks the complete binding before obtaining the source iterator, then
checks every encountered mapping against the ordered manifest, including work
already confirmed. Reordering, duplicates, unknown work and premature exhaustion
fail visibly while preserving confirmed progress. The caller reopens its source
from the beginning; no provider seek/replay capability is invented. Closing the
result iterator stops further pulls without explicitly closing borrowed readers.

The guided and expert reopen paths report the first mismatch through
`ScreeningRunError.extra['binding']` as `query`, `context`, or `manifest` in that
order. Admission still compares the exact query bytes, canonical context and
original manifest identities. A missing manifest retains its file access cause.
See the [restart recipe](../docs/content/cookbook/recoverable_prepared_screening.md#diagnose-a-refused-restart)
and [source report](archive/prepared_run_binding_diagnostics.md).

The read-only view owns a verified read transaction until close; close the writer
before opening it, and close the view before resuming. Observed ranks include
valid zero scores, exclude unscored failures and break ties by manifest ordinal.
They cover observed scored work only. Work completion may include failures and
does not imply chemical, conformer-search or biological completion.

SQLite transactions and controlled-process interruption do not by themselves
qualify power-loss, filesystem-fault, network-filesystem, distributed or multiwriter
durability. Per-input payload size, SQLite cache and caller accumulation remain
separate costs; bounded iteration/top-K retention is not a throughput claim.

## Source qualification checkpoint

The [final execution overlay](evidence/public_prepared_runs_execution_20261107_attempt3.json)
fixes40 source/control/recipe files.197 distinct local cases pass:82 scientific,
94 administrative,3 reporting and18 archive. This includes22 promoted recovery
controls,15 friendly scientific controls and21 new public-storage controls.
Ruff check/format, indexes and declared dependency routes pass. Recipe blocks,
fresh-process receiving and helper computations are not extra test cases.

Both public recipe blocks execute with the same three original PubChem3D
conformers/query. A first zero-score confirmation remains unchanged after close;
resume adds only the remaining two, with scores0/1/1 and one attempt per work.
Fresh guarded readers/CLI inspect the partial, complete and explicitly admitted
legacy views without scientific/provider imports. Legacy new-writer reopening
is refused. Original database/query/H5 bytes and all18 original pilot files
remain unchanged. The application-owned session retains12 attribution items/27
uses. The separate migrated pilot callback reproduces full native composition
and translation controls with12 items/34 uses and no network operations.

Original attempts are retained in `build/phmt-public-runs-20261107-w9c85754`:
administrative attempt1 has one package-namespace assertion failure out of92;
attempt2 passes82 scientific/92 administrative cases under its original bytes.
The pre-freeze binary-criterion review adds two regressions for the final core;
attempt3 passes82/94. Earlier native/source observations are preserved, never
rewritten or added to the distinct-case count. The earlier plan/snapshots retain
their hashes and authority only for their original source.

All heavy execution is serial, CPU19/quota100%, one backend thread, nice19/idle
I/O,512MiB cgroup and no swap. Final scientific peak451,026,944 bytes;
administration79,155,200, public recipe249,688,064 and migrated consumer244,723,712.
No OOM/max events occur. These are execution observations, not benchmarks.

## Installed and development receiving

Frozen producer: `ee5d9fae7a412b5276840cbec7289fdd95ddd375`.
The one wheel is `pharmacophoremt-0.4.0+134.gee5d9fa-py3-none-any.whl`,4512131
bytes, SHA-256 `df36ba5e2d8e726813d4ce16ae36ce9738ad897a3f25eb3a7f81f7b8c71aa6db`.
The [receipt/archive](evidence/public_prepared_runs_20261107_summary.json)
retains exact code, metadata, controls and scalar results. Original geometry,
queries, databases and full native/attribution bodies remain local.

Both public recipe blocks pass from this identical installed file, with target
and cwd under owned `/tmp/phmt-public-runs-20261107-njzjsmvy`, outside the checkout.
Every imported PHMT/companion file matches the wheel. Partial/complete/legacy
fresh readers and actual public module CLI load no scientific namespace; source
run reading preserves original runtime/versions. Installed reexecution of that
source-produced run is refused before a source iterator is available. Scores,
source mappings and all18 original files remain unchanged; installed peak is
256,139,264 bytes, with no OOM/max events.

Build peak is425,848,832 bytes under the same limits. A verified cached
versioningit2.3.0 build-only overlay satisfies the unchanged~=2.0 requirement;
the shared build-tool3.3.0 is not substituted or upgraded.

After that unchanged-prefix qualification, normal-prefix cold lookup showed the
old editable registration omitted the new top-level namespace. The canonical
no-deps/no-index editable refresh updates only this member's metadata and ignored
generated version cache to0.4.0+134.gee5d9fa. Other provider versions and the
MolSysMT native hash remain unchanged. A fresh isolated interpreter from `/tmp`
imports both packages normally, without source-path injection. All154 Python
files equal the qualified wheel; the location-independent runtime binding matches.
It reopens the installed complete run, produces zero new results/evaluations and
preserves all bytes. Refresh peak is149,254,144 bytes, without OOM/max events.
This distinct development receiving does not requalify the entire shared prefix.
The original source measurement retains its earlier generated-version/cache
identity; no producer metadata or source-produced outcomes are normalized.

Full supported
source/dependency/installed/public/platform/release gates remain under
#9/#10/#23/#95; biological studies and measured large-library performance retain
their independent plans. Original geometry and complete native database/export
bodies remain local under the existing publication scope. Released support-provider
receiving is now [measured separately](reader_public_provider_receiving.md):
the same unchanged wheel passes22 reader controls per cell with four public
provider combinations; corrected SMonitor0.22.1 also passes all application
diagnostic scenarios. This qualifies the reader's support closure, not the whole
PHMT distribution. Continue guided/expert usability and MolSysMT collection/source
operations under their separate contracts.
