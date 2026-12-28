---
summary: Qualify reproducible public-library acquisition, preparation and pharmacophore screening.
issue: uibcdf/pharmacophoremt#108
status: active
opened: 2026-11-06
closed:
verification: measured
area: [data, screening, usability]
guard:
normative: devguide/public_library_registry.md
blocked_by: []
supersedes: []
---

# Public-library acquisition and screening

[Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38) holds the
partial recovery of the original thread and the next prepared-input screening
increment. The broader workflow remains tracked by this proposal.

## Edited query rehearsal — 2026-12-27

The [technical results](../guided_expert_journey_receiving.md#edited-caffeine-results--2026-12-27)
extend the same three inputs through editing a model. The
[worked example](../../docs/content/cookbook/edited_caffeine_query.md)
uses an isolated run. The guided and expert routes explained a zero and
a changed assignment despite tied scores, resumed from the same boundary
and exported the same native records. The one-trial control accounted
for all three inputs as failed. Labels mark query origin only.

Keep the [participant procedure](#observe-the-participant-session) on
its original files. The facilitator should withhold the worked solution
until after the session. First-time interpretation and recovery still
need an independent observation.

## Original attempt3 receiving — 2026-12-01

The authorized shared copy is readable from the development checkout on
Ixtlilton. The caffeine query, snapshot manifest and three prepared H5MSM
files matched the historical byte counts and SHA-256 digests. The
[facilitator command](../../devtools/pubchem3d_exercise.py) admitted them
as `attempt3` in its default mode.

In a technical run with the original files, the panel handlers confirmed
one result and reopened the same run in a fresh MolSysViewer view with
two pending. Resuming confirmed all three. Saved inspection returned the
fitted pose for CID 2244, occurrence `selected:1`, with score 1. The
independent Python run reopened with CID 2244 and CID 2519 pending.
Each run finished with three committed attempts. The ordered scores
were `0, 1, 1`. Both routes wrote identical 53,289-byte JSONL with
SHA-256 `bac507f6a40dab260141ca273801046177fec044abc4525f86d568862bdbdd05`.
The panel receipt matched the native receipt after path normalization.

The technical run used the isolated `4154352` source with Python 3.14.10,
MolSysViewer `8fbb17e` and MolSysMT `be9aadc06`. The bounded sequence took
34.97 seconds and peaked at 356,944 KiB RSS, with one logical CPU, one
numerical thread and a per-process 3 GiB address-space limit. The Viewer
logged the existing ElastNetMT auto-enable warning.

The group-readable and writable session is in
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-pubchem3d-attempt3-20261201.9kdOwl/`.
The relocated technical runs passed the same export comparison. The
separate `participant/panel` directory has no worker progress or results
database. The notebook startup cell opened a view with the pinned Jupyter
kernel and closed it without starting the run. The first-time session
and its observations remain pending.
[Receiving receipt](../evidence/pubchem3d_attempt3_receiving_20261201.json) ·
[Participant procedure](#verify-the-capsule-and-compare-the-two-runs) ·
[Session sheet](#observe-the-participant-session)

## Shared December rehearsal

The December reproduction and its retained evidence are available to
`moli-users` under `/fast_data_2/MolI/pharmacophoremt/local_data/`.
The five capsule files are in
`phmt-pubchem3d-source-recovery-20261201/recovered-pilot/`.
The selected browser outputs are in
`phmt-pubchem3d-fresh-view-20261201/pubchem3d_pilot/`, including the
probe, measured controls, screenshot, export and saved native run.

The facilitator comparison reopened from
`phmt-pubchem3d-facilitator-20261201.xpDiHM/pair/` and the session setup
comparison reopened from `phmt-pubchem3d-session-20261201.2PfhjS/`.
Both reproduced their saved 69,146-byte JSONL and native receipt
comparisons from those shared paths using `compare --rehearsal`.
The `attempt3` participant session remains ready in its own folder.
[Shared receiving inventory](../evidence/shared_development_receiving_20261201.json)

## Participant session setup rehearsal — 2026-12-01

The historical capsule is readable from the shared project data root at
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-pubchem3d-receiving-20261107-wmmlnn0j/attempt3/`.
The query, manifest and three prepared snapshots match the SHA-256 values
of the November originals. The first-time participant run remains pending.
[Shared-data checkpoint](../checkpoint.md#shared-development-data--2026-12-01)

The [prepared-folder exercise](../../docs/content/cookbook/viewer_addon.md#practice-with-a-prepared-pubchem3d-run-folder)
starts in an empty view with a facilitator-prepared directory. The
[session sheet](#observe-the-participant-session) records which steps the
participant completes, the counts before and after reopening and any help
they need.

The first rehearsal used `python -B -m` from the working checkout. That
resolved an old generated PharmacophoreMT version, `0.6.0+43.gdbabe6d`,
while the isolated view loaded `0.8.0+52.g4154352`. The worker refused
the changed software binding before it wrote results. The facilitator
procedure now uses the notebook's interpreter and invokes the script by
path in isolated mode. The shell and notebook import probe identifies
the actual code and version before capture.

The corrected rehearsal used Python 3.14.10, PharmacophoreMT `4154352`,
MolSysViewer `8fbb17e`, MolSysMT `be9aadc06` and the December reproduction.
The first panel opened the prepared directory before a results database
existed. Its worker stopped with one confirmation and two pending. The
second view reopened the same run and completed with three confirmations.
Saved inspection returned the fitted pose for CID 2244, occurrence
`selected:1`, with status `matched` and score 1. The independent Python
reference and panel produced the same 69,146-byte JSONL, with SHA-256
`0edfa7b3778553b05b277ca5ce219bffbd9ca4b6e87a62812e84b59c50f9096a`.
The panel receipt matched the native receipt. The panel run ended in
`c0faf2d15e9c5bc0ee949545fefa399989a03ca0b17e085a6beee42827773fb5` and the
Python run in `e5334e873e892707233cfdaa2e12fb82b11f21cbcd1a4da9c4557f5d7dd08e56`.

The Python panel-handler rehearsal took 21.84 seconds and peaked at
356,520 KiB RSS with a single logical CPU and numerical thread and a 3 GiB
per-process address-space limit. The local ElastNetMT auto-enable hook
logged a compatibility warning with the pinned Viewer. PharmacophoreMT
attached and completed both passes. The strict Sphinx HTML build passed.
The two local workspaces `build/phmt-pubchem3d-session-20261201.kSrKeK/`
and `build/phmt-pubchem3d-session-20261201.2PfhjS/` retain the initial
refusal and corrected rehearsal. The technical rehearsal leaves the
first-time participant observations and original `attempt3` run pending.

## Facilitator command rehearsal — 2026-12-01

The [facilitator command](../../devtools/pubchem3d_exercise.py) replaces the
inline verification snippets with `prepare`, `reference` and `compare`. The
default reads the historical identities of all five `attempt3` files before
creating a run. The explicit `--rehearsal` flag selects the frozen December
reproduction and identifies it in the result.

The rehearsal prepared a fresh panel directory and created an independent
Python reference. The reference preserved one confirmation, reopened with
CID 2244 and CID 2519 pending and completed with three attempts. Comparing
it with the retained fresh-view browser run gave scores `0, 1, 1` and a
byte-identical 69,146-byte JSONL. The browser receipt matched the direct
native receipt after normalizing the path. The reference took 8.00 seconds
with one allowed CPU, one numerical thread and a 3 GiB address-space limit.

Eight refusal controls covered admitting the reproduction as `attempt3`,
same-size edits to query and snapshot, a missing manifest, an edited JSONL,
the numeric change from `0.0` to `0` in a receipt, a receipt belonging to
another run with identical JSONL, and supplying the panel as its own
Python reference. The preflight refusals left the panel destination absent.
Twenty-four focused receiving, export and addon checks passed in the isolated
development environment. Six report checks passed.
The local workspace `build/phmt-pubchem3d-facilitator-20261201.xpDiHM/`
retains the native runs, comparison and control outputs.
[Facilitator receipt](../evidence/pubchem3d_facilitator_20261201.json) ·
[Participant procedure](#verify-the-capsule-and-compare-the-two-runs)

## Fresh-view PubChem3D rehearsal — 2026-12-01

The maintained `pubchem3d_pilot` browser scenario uses the separately prepared
December capsule. It captures the exact caffeine query file, reviews the three
ordered conformers and stops at one confirmation. The probe closes that
molecular view, creates a fresh one, and uses **Reopen a prepared run** with
the worker enabled. The same run ID, query and work-manifest digests are
retained. The reopened panel shows two pending items and ends with all three
confirmed and exactly three attempts. The ordered scores are `0, 1, 1`.

After export, the probe explicitly selects **PubChem3D pilot** under
**Results → Saved screening runs** before ranking with `seeded_hit@1`.
The zero remains visible. Selecting CID 2244 (aspirin, `selected:1`, structure
0) opens the fitted pose in an independent notebook view and leaves the main
view without a molecular system. All 21 atom coordinates agree with the
saved alignment, with a maximum absolute difference of 0 nm at the declared
1e-12 nm tolerance. The panel's JSONL matches the direct saved-reader export
and the earlier independent Python reference byte for byte. The downloaded
receipt matches the direct saved-reader receipt after normalizing only the
export path.

The live probe passed four controls with zero page errors in JupyterLab 4.6.6
and Chrome 158.0.8127.88. It took 78.65 seconds, with one allowed CPU, one
numerical thread and idle I/O priority. The 3 GiB service peaked at
1,379,770,368 bytes and 125 tasks, with zero swap. The first two probe attempts
reached export and recorded the same JSONL. They stopped before pose selection
while the browser script was being aligned with the documented run selector.
The task workspace `build/phmt-pubchem3d-fresh-view-20261201/` retains those
attempts and the passing probe, configuration, native outputs and sanitized
logs. [Fresh-view receipt](../evidence/pubchem3d_fresh_view_20261201.json) ·
[Opt-in browser procedure](../viewer_addon_workflow.md#repeat-the-opt-in-scenario)

The separate recoverable-screening scenario now visits Screening and Results
explicitly and selects the saved run before browsing or ranking. Its four
analytical controls passed with zero page errors, including the saved failure,
the zero score, both exports and the original-pose presentation.
Four focused addon source checks and the strict Sphinx HTML build passed.

At the time of the browser rehearsal, the participant exercise still awaited
a readable copy of the original `attempt3` capsule and a first-time participant.
The shared location now supplies the verified original files.

## Recovering the original PubChem3D sources — 2026-12-01

Six bounded sequential requests to NLM PubChem returned HTTP 200. The three
ordered conformer lists have the original hashes and selected first IDs. Each
current SDF has the original length and a different timestamp in its OEChem
header. The [offline recovery command](../../devtools/recover_pubchem3d_pilot_sources.py)
restores only the ten timestamp digits in a separate copy. The resulting three
SHA-256 digests match the 2026-11-07 archive exactly. The acquisition files stay
untouched. Changing a byte outside the header and updating its declared input
digest causes the command to refuse recovery before publishing an output.
[Source and preparation receipt](../evidence/pubchem3d_source_recovery_20261201.json) ·
[PUG-REST specification](https://pubchem.ncbi.nlm.nih.gov/pcfe/docs/markdown/pug-rest.md) ·
[Throttling policy](https://pubchem.ncbi.nlm.nih.gov/pcfe/docs/markdown/dynamic-request-throttling.md)

Use the frozen receiving plan and the fresh acquisition manifest to rebuild
the source set and prepare a new capsule through the existing receiver. The
[original archive](../evidence/pubchem3d_pilot_20261107_public.json.gz) retains
the case-specific `capsule/receive_declared.py` acquisition recipe. The working
files for this reproduction are under
`build/phmt-pubchem3d-source-recovery-20261201/`.

```bash
python -B -m devtools.recover_pubchem3d_pilot_sources \
    "$acquisition" "$recovered_sources"
python -B -m phmt_test_support.pubchem3d_receiving_pilot \
    devguide/evidence/pubchem3d_pilot_plan_20261107.json \
    "$recovered_sources/acquisition.json" "$new_capsule"
```

The current provider prepared the three records from both acquisitions. The
chemical and coordinate inventories before preparation, after preparation and
after H5MSM readback agree across the two runs. The commands above also
reproduced the preparation inventories and outcomes in a fresh directory.
Both source variants resumed after one
confirmed item and reported `not_matched`, `matched` and `matched` in CID
order, with `seeded_hit@1` scores of 0, 1 and 1. The caffeine self and
translated-self controls passed. These are observations on three fixed
computed conformers with a caffeine query. The recovered-source run took
13.80 seconds and peaked at 378,484 KiB RSS with Python 3.14.10 and MolSysMT
`be9aadc06`. It used one CPU and one numerical thread with a 3 GiB
address-space limit, `nice 10` and idle I/O priority.

The five files in the newly prepared capsule each have a different identity
from November's `attempt3` capsule. The shared-data checkpoint records the
verified copy of the originals.

The automated rehearsal used the new capsule in JupyterLab and Chrome
158.0.8127.88 with MolSysViewer `8fbb17eb`. The panel reviewed the three work
keys, stopped at one confirmation, recovered the two pending items after
remounting and displayed all three outcomes. An independent Python run
reopened after one confirmation and resumed the same two items. Both runs
bound the same query bytes, ordered work manifest and execution context.
Each recorded three starts, three staged attempts and three commits. The
panel's 69,146-byte JSONL matched both native exports byte for byte. The
downloaded panel receipt also matched its native configuration digest.

The live browser probe took 58.09 seconds on CPU 7 with one numerical
thread and idle I/O priority. The service peaked at 1,360,461,824 bytes and
125 tasks under the 3 GiB and 160-task limits, with zero swap and zero page
errors. Setup retries corrected the Chrome wrapper permissions and socket
path, then enforced CPU affinity before the notebook loaded. The local
workspace retains the probe, notebook, native runs and sanitized logs.
Fourteen focused receiving, quantity and addon checks passed in the isolated
development environment. Full validation remains under Forgejo #41.
The first-time participant exercise still awaits an authorized `attempt3`
copy and a participant. This rehearsal remounted the panel in the same view
and inspected saved outcomes. The participant task calls for a fresh view
and inspection of an available saved pose.

## Prepared export receipt identity — 2026-11-29

Both retained analytical JSONL downloads match their declared output digests.
The configurations in the two earlier downloaded receipts both re-encode to
`cc96df1da344c3967b439cc7ee4ecc724d19671b0da836ef7e0d28c6d7c2d2db`.
The native receipts declare
`9160d61963973de8ffec8c95bf3bf0834819980a4b66c845ae4c7e591f33141a`.
The panel had serialized the parsed receipt object in JavaScript, which can
rewrite integral floats such as `0.0` as `0`. Ordinary Python dictionary
equality treats those numbers as equal, so the earlier comparison missed the
changed configuration encoding. The earlier files retain their original bytes.

The panel sends canonical JSON text from the Python host for the browser to
download. The headless exporter still returns a structured receipt. The
browser probe recomputes the configuration SHA-256 from each downloaded file
and checks it against its receipt. The facilitator's comparison also checks
canonical encodings after accounting for the distinct export path.
[Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38)

JupyterLab 4.6.6 and Chrome 158.0.8127.36 passed all four analytical controls
with zero page errors. The new run
`local:148c9efe49c6d3da1e1faa3db112dcd4d1a4577dc8bb8dbec8a503b7c222bb5e`
closed with four attempts and confirmed outcomes. Both the partial and complete
downloads reproduce the declared configuration SHA-256
`a1279d73c345fb1e0003dccfd2c0f248b7f23978a5e11bb04500bde0f3c1a4b1`.
The final JSONL matches the direct saved-reader export byte for byte, with
SHA-256 `8a1fe00d856e979f791a3580963b7762debef2e14d5290c7c1f38fccd0c8c03d`.
Its independent pose and saved criterion also passed the existing checks.

The run used `e4c7713` with the receipt transport change and extended browser
probe, Python 3.14.10 and the isolated MolSysViewer `8fbb17e` and MolSysMT
`be9aadc06` roots. The probe SHA-256 is
`11abcb2d3e1cab47382cd919f6a0c638a9f5b6d722966e6102a3db10ef7cc8d0`.
The 3 GiB unit used one CPU and one numerical thread, took 149.23 seconds,
and peaked at 1,388,056,576 bytes and 124 tasks with zero swap. Sixteen focused
addon and export cases also passed. The two new receipts, outputs and sanitized
browser evidence are in `build/phmt-canonical-json-arguments-20261128/browser/`.
Replay of the original PubChem3D case remains pending.

## Live recoverable screening — 2026-11-28

The `recoverable_screening` probe passed through real JupyterLab widget comms
and Chrome's WebGL2 renderer with zero page errors. It used the four analytical
propane occurrences in the [notebook fixture](../../devtools/viewer_addon_browser_fixture.ipynb)
with `structure_index=1`. The run ID was
`local:8a9e31aa2eb5815951046607511224406eda1c956ff4eceab45a2c388e460a48`.

- A limit of 33 caused an inline launch refusal. A fresh review cleared the
  status and enabled a valid retry. Stop preserved two confirmed results
  (one match and one source failure) and two pending entries. The partial
  JSONL contained 32,363 bytes.
- A fresh view reopened the same run, query and manifest identities. It resumed
  the two pending entries and finished with two matches, one valid zero-score
  negative and the retained failure. The native reader recorded four starts,
  four staged attempts and four commits. The panel's 95,436-byte final JSONL
  retained the first two records and matched the direct native export byte for
  byte, with SHA-256
  `8a1fe00d856e979f791a3580963b7762debef2e14d5290c7c1f38fccd0c8c03d`.
- The recovered ranking selected `checked_pose_coverage@1` from the saved
  declaration and showed three scored entries, including the zero. Selecting
  the second tied hit opened the original pose for `work:repeat-match`,
  `occurrence:repeat-match`, structure 1 in an independent notebook view. Its
  coordinates were `[[0, 0, 0], [0.15, 0, 0], [0.30, 0, 0]]` nm. The source view
  still had an empty molecular scene.

The run used PharmacophoreMT `68e4c6954208b7cb193ed62d92f92af688e7a093`
with the extended [probe](../../devtools/viewer_addon_browser_probe.mjs)
(SHA-256 `0916d7d549e7edac624eba838261c770ac3011abcc5dee378ea1b6eb9e71af0d`),
MolSysViewer `8fbb17ebf67e2bb714e8d75b2f965af0cd999f15` and MolSysMT
`be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44`. It used Python 3.14.10 from
`MolI_dev@3.14`, JupyterLab 4.6.6, anywidget 0.11.0, Node 24.22.1,
Playwright 1.57.0 and Chrome 158.0.8127.36 with SwiftShader. The
[opt-in launch procedure](../viewer_addon_workflow.md#repeat-the-opt-in-scenario)
used an authenticated loopback server and a task-owned Chrome profile.
The run finished in 179 seconds at `nice 10` and idle I/O priority, bound to
one logical CPU and one numerical thread. The 3 GiB cgroup peaked at
1,372,348,416 bytes with zero swap and 123 of 128 tasks. The worker peaked
at 417,980 KiB RSS under its 2 GiB address-space limit.

The first two setup attempts stopped before the notebook ran. The first used
an unsupported Jupyter log-level spelling. The second needed an explicit
loopback exception in Chrome's host resolver rules. The local archive
`build/phmt-jupyter-recovery-20261128/` preserves the sanitized receipts,
exported bytes, screenshot and startup diagnostics. The original PubChem3D
replay and participant exercise below remain pending.

## First-time user exercise preparation — 2026-11-28

Use the conserved caffeine query and the original three prepared PubChem3D
snapshots in a new run directory. The capsule requires the saved query,
`snapshot-manifest.json` and the three original `cid-*/prepared.h5msm` files.
The original custody location was outside this workspace's read access at
the time of preparation. The shared copy now passes file identity checks.
[Original receiving](#original-attempt3-receiving--2026-12-01)

Give the participant the
[prepared-folder exercise](../../docs/content/cookbook/viewer_addon.md#practice-with-a-prepared-pubchem3d-run-folder)
and the task below. Use the
[facilitator commands](#verify-the-capsule-and-compare-the-two-runs) for
the independent Python reference on the same inputs in a separate destination.

1. Review the query, ordered conformers, screening method and score criterion.
2. Confirm one item, reopen the saved run from a fresh view and inspect its
   confirmed and pending counts. Resume the pending work.
3. Inspect one saved hit and its available pose. Export the confirmed JSONL
   and identify the work item, score and status in the exported results.

Record the observed workflow on the
[session sheet](#observe-the-participant-session). The retained case expects
CIDs 1983, 2244 and 2519 in that order, scores 0, 1 and 1, and three committed
attempts at completion. Document a reproducible gap and an acceptance
criterion in Forgejo #38 before changing the workflow.

Five focused source controls passed in 23.84 seconds at `60d1e01` with
Python 3.14.10, MolSysViewer `d9f5c1fece647744bb11d3acc07d6072e11fd82b` and
MolSysMT `b8208fe8dafcef58795870b156d80de8072ebd1b`. The Viewer editable
checkout included local changes in `molsysviewer/colors.py` and
`tests/test_color_layers.py`. The
[addon controls](../../tests/test_molsysviewer_pharmacophoremt_addon.py)
checked manifest identity and order using dummy bytes, review and recovery
with analytical H5MSM inputs, and exact saved pose inspection. The
[Python reopening](../../tests/test_public_prepared_runs.py) and
[saved export](../../tests/test_public_run_exports.py) controls checked
confirmed work and exports. Execution used one CPU, one numerical thread
and a 3 GiB per-process address-space limit. The live replay with the original
PubChem3D files and participant observations remain pending. The later
[`c9c282b` validation](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#complete-rerun-with-fixed-providers)
passed the complete Linux source suite and local-wheel controls.

### Verify the capsule and compare the two runs

Use the [facilitator command](../../devtools/pubchem3d_exercise.py) from the
checkout. Set `exercise_python` to the executable used by the notebook kernel
in `MolI_dev@3.14` or its isolated development environment. Read the kernel
executable from `sys.executable`. Run the Python statements below in the
notebook as well and check that both sessions load the same PharmacophoreMT
and MolSysMT code. Running the script by path in isolated mode keeps the
working directory from taking precedence over those imports.

```bash
"$exercise_python" -IB - <<'PY'
import molsysmt
import pharmacophoremt

print(pharmacophoremt.__version__)
print(pharmacophoremt.__file__)
print(molsysmt.__file__)
PY
```

Set `capsule` to the authorized copy of `attempt3` and `exercise` to an
existing private output folder. The command checks all five files against the
[original postcheck record](../evidence/pubchem3d_pilot_quantity_postcheck_plan_20261107.json)
before opening a native run or creating its directory.

```bash
"$exercise_python" -IB devtools/pubchem3d_exercise.py prepare "$capsule" "$exercise"
```

The command prints the `panel_directory` and the reviewed run ID. Give
the participant the absolute path to that directory and the absolute path
to `panel.jsonl` under the exercise folder. They use **Reopen a prepared
run** to open the folder before its first launch and again after the
first confirmation. Save their downloaded receipt as
`exercise/panel-receipt.json`.

On the [current View sources](../viewer_addon_workflow.md#receiving-the-view-class--2026-12-25),
the facilitator can start each notebook view with the following cell.
Close the first view after the worker has stopped, then run the cell
again for the fresh view. Leave the prepared folder unselected for the
participant to open.

```python
from IPython.display import display
from molsysviewer import View

view = View()
view.addons.enable("pharmacophoremt")
display(view)
```

After the panel run closes, execute and verify the independent Python run.
The `reference` command confirms one item, reopens, reports the two pending
work keys and completes in `exercise/python`. The `compare` command reads the
saved runs without starting either worker.

```bash
"$exercise_python" -IB devtools/pubchem3d_exercise.py reference "$capsule" "$exercise"
"$exercise_python" -IB devtools/pubchem3d_exercise.py compare "$capsule" "$exercise"
```

The comparison requires distinct run IDs and equal captured query, ordered
work manifest and execution context. It checks the saved status and score of
each occurrence and counts started, staged and committed attempts. It compares
both native JSONL files and the participant's JSONL byte for byte. The
participant's receipt must match the native receipt in canonical JSON after
normalizing the export path. Save the scalar command outputs with the session
observations. A technical pass leaves the observations to the facilitator.

Use `--rehearsal` on all three commands to run against the frozen December
reproduction. This flag selects its separate recorded file identities and tags
the result `reproduction`. Omit it for the original participant exercise.
See the [command rehearsal](#facilitator-command-rehearsal--2026-12-01).

The earlier inline checks passed a rehearsal with an analytical substitute
and its own five-file identity record. The retained PubChem3D record refused
the substitute before capture. The Python panel handlers and headless route each confirmed
one entry, reopened and resumed to three committed attempts. They kept distinct
run IDs and the same ordered scores `0, 1, 1`. Negative controls rejected a
same-length query edit, a changed JSONL byte sequence and a changed export
receipt. The run used `df80272` with Python 3.14.10, MolSysViewer `8fbb17e` and MolSysMT
`be9aadc06`. It took 18.14 seconds on one CPU and one numerical thread, with
`nice 10`, idle I/O priority, a 2 GiB service limit and 529.8 MiB peak memory.
The local receipt and rehearsal driver are in
`build/phmt-pubchem3d-exercise-rehearsal-20261128/`.
Original PubChem3D execution and participant observations remain pending.

### Observe the participant session

Record the date, capsule identity, tested revision, provider versions,
viewer host and prior experience with the screening workflow. Copy the
following sheet to the private exercise folder. Record the first action
that required help, the visible label or message, and what enabled recovery.
Leave observations blank for tasks the participant did not reach.

| Task | Observed result | Help, label or message and recovery |
| --- | --- | --- |
| Find and review the prepared run | Run ID, query identity, ordered work and score criterion | |
| Start with one confirmation | Stopped phase and confirmed/pending counts | |
| Open a fresh view and resume | Reopened run ID and counts, then final counts | |
| Find and open a fitted hit | Work item, occurrence, score, status and where the pose opened | |
| Export and identify the same result | JSONL and receipt paths, and the row identified | |

Keep the participant's observations with the two runs and the scalar
comparison output. The completed exports verify the final saved outcomes.
The observations document the stopped pass, fresh-view reopening and
where the workflow needed assistance.

## Prepared worker launch feedback — 2026-11-28

The panel control reproduced a launch refusal before any native results were
created. A confirmation limit of 33 spent the one-use review token and hid
the launch controls. The native validation message appeared in the panel
footer, away from the controls needed for recovery.

The prepared-library task now displays the refusal beside the start controls
for the selected run. A new plan review clears the status and enables a
valid retry. The
[panel regression](../../tests/test_molsysviewer_pharmacophoremt_addon.py)
checks the refusal and fresh review before the existing interruption, reopen,
pose inspection and export journey. The native worker still validates the
limit and the panel consumes its review token at launch.

The baseline panel test failed as expected and five focused source controls
passed after the change in 18.24 seconds, with repository fixtures and the
editable provider context reported above. A local Chrome 158.0.8127.36 DOM
probe with simulated widget messages checked inline status, retry, persistence
through progress updates and isolation after switching runs. Ruff and the
browser probe's JavaScript syntax check passed. The strict Sphinx HTML build
rendered the updated cookbook. The opt-in Jupyter scenario now includes the
rejection and retry. See the [live run above](#live-recoverable-screening--2026-11-28).
Replay with the original capsule and the participant exercise remain pending.

## Saved run ranking criterion — 2026-11-28

The prepared-run fixture declared `checked_pose_coverage` in its saved
execution context. The baseline attachment message supplied the run's ID
and label, leaving the ranking control blank or carrying a choice from
the previous run. The focused test failed on the missing method.

The panel now takes the versioned ranking choice from the saved execution
declaration when it selects a run. This includes the handoff from
**Inspect saved progress**. A refresh retains an explicit selection for the
same run and declaration. Switching to a run without a supported declaration
clears the previous choice. Each action supplies its criterion explicitly
to the existing native ranking method. No additional read of the run file
is needed to populate the selector.
[Cookbook](../../docs/content/cookbook/viewer_addon.md#rank-observed-scores-and-open-a-saved-pose) ·
[Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38)

Twenty-seven focused source cases passed in 19.47 seconds on `4a49faa`
with the change, Python 3.14.10 and the isolated MolSysViewer `8fbb17e`
and MolSysMT `be9aadc06` provider roots from the manual CI. The two
[panel controls](../../tests/test_molsysviewer_pharmacophoremt_addon.py)
exercise declared checked coverage and seeded hit. A Chrome 158.0.8127.36
DOM probe with simulated widget messages checked exact criterion submission,
manual selection on refresh, switching runs, and missing and unsupported
declarations. Ruff and the strict Sphinx build passed. The
[live Jupyter run above](#live-recoverable-screening--2026-11-28) verifies the
criterion after reopening and inspecting saved progress. The participant
exercise with the original capsule remains pending.

## Provider receiving — 2026-11-24

[MolSysMT #664](https://git.uibcdf.org/MolI/molsysmt/issues/664) requests
bounded original-byte PubChem3D acquisition with CID/conformer identities
and per-record status. Its output feeds the distinct [MolSysMT collection and preparation proposal](https://git.uibcdf.org/MolI/molsysmt/issues/646).
The current three prepared snapshots qualify the headless and addon
screening routes. [Workflow and evidence](../viewer_addon_workflow.md#headless-prepared-screening-api--2026-11-24)

## Saved screening-run argument controls — 2026-11-23

[Forgejo #185](https://git.uibcdf.org/MolI/pharmacophoremt/issues/185) adds
the explicit expert control to saved summary and comparison. Default and
bypass calls retain the existing scientific checks and detached schemas. The
[verification report](../archive/saved_run_argument_controls.md) verifies full
output parity on the retained original and linked pairs.

## Comparing original and linked screening runs — 2026-11-23

[Forgejo #184](https://git.uibcdf.org/MolI/pharmacophoremt/issues/184) verifies
label-free provenance and progress inspection and the paired comparison with
synthetic external labels. The original has one evaluated item and one pending
item. Each linked run has two evaluated items. The one-item scored intersection
leaves paired AUC and BEDROC deltas undefined. See the
[verification report](../archive/prepared_linked_run_comparison.md).

## Linked screening runs after a software change — 2026-11-23

[Forgejo #183](https://git.uibcdf.org/MolI/pharmacophoremt/issues/183) exercises
the exact new cookbook blocks on a retained partial run. A verified change in
the companion source makes the original binding incompatible with reexecution.
Independent reading remains available. Guided and expert child runs confirm the
same two work items and preserve the original files. See the
[verification report](../archive/prepared_linked_run_after_software_change.md).

## Prepared screening restart diagnostics — 2026-11-23

[Forgejo #142](https://git.uibcdf.org/MolI/pharmacophoremt/issues/142) identifies
the first incompatible query, runtime/execution context or manifest in both
public reopen routes. The [source report](../archive/prepared_run_binding_diagnostics.md)
records preservation of confirmed evidence and resumption of only the pending
work after supplying matching inputs. The broader compatibility, usability and
installed/public gates remain with this workstream.

## Native interface consumer inputs — 2026-11-12 local date

The [H0/H1 handoff](../binding_interface_native_handoff.md) delivers the small
native source/analysis/expectation case offered to BindingMT#112, as a consumer
continuation. [Receiving](../evidence/binding_interface_native_handoff_20261112.json)
passes12 new/105 existing cases, fresh nm/pm production, four selected native
contexts and two cold saved readers. Exact labels/occurrences, complete source
context and constraint decisions are preserved. Authored synthetic inputs are
public under the repository license. No new molecular collection, public runtime
API, BindingMT adapter or cross-component adoption is claimed. This umbrella
remains active for its broader collection/product/scientific/human/scale scope.

## Retained-query screening continuation — 2026-11-12 UTC

The [bounded contract](../prepared_feature_screening_journey.md) and extended
[public recipe](../../docs/content/user/prepared_library_features.md) connect
archived query features with native fixed-frame screening, stop/resume and saved
export through existing tools. [Receiving](../evidence/prepared_feature_screening_20261112.json)
records fourteen nm/pm blocks and four cold Python/CLI readers, one-plus-three
confirmed work, refused incorrect input hash and zero new evaluations on complete
replay. Four work items remain three original molecules. Query reuse does not
remove candidate reading/recognition. Scoped existing tests pass 39 cases and
strict docs pass; source execution is not new owned/public/platform receiving.
Original bytes/geometry stay local and the earlier no-scoring receipt is intact.
#108 stays active for its broader collection/product/scientific/human/scale work.

## Prepared-library native archive continuation — 2026-11-11 UTC

The [public recipe](../../docs/content/user/prepared_library_features.md) and
[contract](../prepared_library_feature_archive.md) connect capture, native
payload/archive, cold coverage, explicit reconstruction and model construction
over the same three original PubChem3D H5MSM artifacts. [Receiving](../evidence/prepared_library_features_20261111.json)
passes sixteen source/reused-owned nm/pm blocks and four cold readers, original
geometry/maps/references, duplicate identity and pinned/rebased generations.
The same512MiB envelope admits the one-record probe and all full contexts;
source/owned runtime stays equal. Native geometry stays local; no acquisition,
preparation, fit/search/score, benchmark or human/biological/scale claim follows.

Original4766946CI separately fails a redundant second MolSysMT clone before
science; [#197 recovery](../ci_molsysmt_acquisition.md) retains original failure
and all pins/scientific assertions. MolSysMT#624 stays open/unreceived and
#148/#165 stay stopped. This advance does not complete this umbrella.

## Reuse captured native features — 2026-11-11 UTC

[#193](../archive/native_feature_reconstruction.md) receives explicit compatibility
reconstruction, full maps/quantities/provenance and bounded batches: 271 selected
source/owned cases each, actual public PyUnitWizard lower-bound receiving, cold
inspection and executable user examples. The [receipt](../evidence/native_feature_reconstruction_20261111.json)
retains original captures and limits. [#194](../archive/public_feature_archive_writing.md)
now owns public writing/publication/recovery. Molecular collection/lifetime/source
mapping remains MolSysMT#624-owned and open at this receiving; no general connector
or compound-library scale qualification follows from feature reuse.

## Complete source-specific inspection — 2026-11-09 UTC

[#167](../archive/document_source_inspection_journey.md) composes true source/status counts,
a bounded prefix and exact original details in one public view. All 96 declared
parameter cases pass from source and the unchanged owned203 reader over four
historical files and one mixed-source interrupted fixture. These are executed
recipe cases, not new unit tests; 26 full original details are checked per
context. The [executed receipt](../evidence/source_inspection_journey_20261109.json)
resolves the bounded composition with strict full docs/navigation and local
checks; all159runtime/214wheel payload identities and the original recipe/commands
remain unchanged. Full supported/scientific/usability gates remain separate.

## Exact original source selection — 2026-11-09 UTC

[#166](../archive/select_saved_work_by_source.md) adds source/status intersections to the
saved-work API and CLI, preserving original repeated work/global ordinals and
full-file admission. The same120selected source/owned203 installed cases, 131 guarded children,
16 documented commands on four historical files and eight original command byte
controls pass. [Exact installed receiving](../evidence/work_source_selection_installed_20261109.json)
resolves this bounded increment; full supported gates remain open. MolSysMT#624 still has
two consumer comments and no provider API delivery at this receiving. No PHMT
molecular-collection substitute, new connector or scale qualification follows.

## Prepared-plan inspection — 2026-11-08 UTC

[#150](../archive/inspect_prepared_run_plans.md) replaces payload-heavy interactive display
with a compact method/criterion/query-identity repr and adds detached public
`describe()`. The [recipe](../../docs/content/cookbook/prepared_run_plan_inspection.md)
inspects exact bytes and captured settings before run creation.22selected source
cases and the exact recipe pass without molecular inputs or fitting; source
identity still affects execution binding. Exact owned installed receiving
now passes the same22bodies and exact recipe from one wheel outside checkout.
Source/owned original fingerprints are preserved; no schema, provider,
source-connector, full supported or biological qualification follows.

## User-facing library workflow — 2026-11-08 UTC

The [user guide](../../docs/content/user/chemical_libraries.md) now gives an
explicit source-by-operation matrix and routes for incremental/recoverable
screening, independent saved inspection/export and public expert composition.
The user/cookbook entry points link it; four headings make the existing recovery
recipe navigable without changing executable blocks. The
[documentation receipt](../evidence/library_user_guide_20261108_summary.json)
retains the initial unresolved RST-fragment link and corrected strict rendering,
code-block identity and actual resource observations. This is source documentation
receiving, not new source/provider integration or representative human usability.
The real rendered-link audit also resolves[#149](../archive/docs_contributor_footer.md):
the contributor footer delegates to Sphinx's path function. Four guards and all82
rendered contributor links verify, with original failures retained.

## Molecular measurement declaration — 2026-11-08 UTC

[#148](measure_molecular_feature_reuse.md) now owns the prospective native
fresh/reused measurement:48balanced pairs, explicit inventory build cost and full
native-evidence equality.22offline declaration guards pass and three original
snapshot hashes verify. Native driver/safe execution route/pilot/timing remain
pending. No original exhausted native case is retried; continue independent
source-operation/public-workflow coverage while that route is unavailable.

## Paired saved-run comparison — 2026-11-08 UTC

[#147](../archive/compare_saved_screening_runs.md) adds direct comparison of two verified
saved runs on their explicitly mapped common scored originals. Full arm evidence
and missing/failure denominators remain intact. Implementation/focused controls
reuse existing public summary and paired metric core;301distinct selected source
cases, the exact recipe and strict full docs pass. Exact owned installed receiving
passes the same256bodies/35children and recipe with4actual attribution items/13uses,
resolving the bounded bridge. Frozen5c3cd64CI
is now accepted for144/145/146with2430cases per eight source cells;147is later
and retains full-source debt. No general collection, labels or biological claim follows.

## Current public-provider gate — 2026-11-08 UTC

[Exact current main-label/index verification](../evidence/public_molsysmt_availability_20261108_summary.json)
finds the original0.23.0main Linux artifact/hash and the macOSarm64coordinate.
Noarch has no MolSysMT entry;1.0.0is staging-only. Existing missing-modern-API
receiving retains its older source/artifact identity. A new supported main file/
owner delivery notice triggers another public solve; no unchanged prefix is
recreated and no local molecular substitute or speculative floor is introduced.

## Saved-run cohort analysis — 2026-11-08 UTC

[#146](../archive/summarize_saved_screening_run.md) implements public manifest iteration and
direct saved-run analysis without synthesizing batch indices. The
[source receipt](../evidence/saved_run_analysis_source_20261108_summary.json)
passes268distinct cases and the exact analytical recipe, preserving pending,
native-failed and upstream-unavailable denominators. Original broader native/
resource failure and existing MolSysMT#601 diagnostic feedback remain explicit.
Exact owned installed receiving passes223same bodies/the recipe and75overlapping
published-support reader bodies/16commands, resolving the bounded bridge.
No general connector, admitted
activity labels, human usability or mature0.x qualification follows.

## Guided/expert journey receiving — 2026-11-07 UTC

[Actual public-route receiving](../guided_expert_journey_receiving.md) compares
the same original three prepared inputs/query through the guided run class and
expert public store/resume composition. Complete effective contexts, full native
rows, observed ranks and export bytes agree. The cookbook now admits the query
before manifest creation/metadata traversal, resolving the measured missing-query
retry trap. Revised source and the same owned installed wheel pass; the initial
failed harness and completed guided outcomes remain preserved without repeated
guided computation. Native MolSysMT attribution-policy clarification is handed
to its existing #292. No runtime/API/schema/scoring change, human usability,
general-library or biological claim. Complete saved exports have since been
received under the linked contract below. All remaining acceptance criteria keep
their authority.

## What

The [CLI increment](../saved_result_cli.md) now composes the public exporter with
`--to-jsonl FILE`/`--to-csv FILE`, retaining ranked inspection, explicit legacy
admission and truthful publication-failure context. All12 command/15 export/21
reader controls pass in the actual library suite and independently installed
wheel. Their test methods move unchanged into `tests/` so thin governance does
not require runtime providers. The [receipt](../evidence/saved_result_cli_20261107_summary.json)
retains the incomplete full administrative attempt and qualified narrower scope.
MolSysMT#624 is still open at the current read-only observation and has no
delivered collection contract received here; no molecular collection is forked.

The user requests both retrospective validation and new-library screening, with
powerful, friendly public-library management. The
[provider research](../public_library_support_research.md) proposes complementary
discovery, activity-reference, drug, natural-product and benchmark resources.
The [Discussions index](https://github.com/uibcdf/pharmacophoremt/discussions/109)
is the public registry; this issue owns actionable product work, separately from
#103/#66/#106's scientific source and receptor admission.

## How and ownership

Before fixing the API, the maintainer explicitly requests comparison with how
established pharmacophore tools use chemical libraries. The
[workflow survey](../pharmacophore_library_workflow_survey.md) now separates
preparation, reusable search assets, query execution, maintenance and hit triage.
It compares nine ecosystems using official documentation/source and original
papers; no competitor or new PHMT screening workflow was executed.

The reaffirmed product targets are powerful, measured capabilities, an intuitive
guided route and a coherent, detailed public API. Quality takes precedence over
a delivery deadline. A bounded iterator is one execution candidate alongside
reusable prepared/indexed assets; neither its interface nor an index format is
accepted by identifying the current memory gap. First record lifecycle/identity,
user/expert journeys, provider boundaries and acceptance experiments, then choose
a bounded implementation slice.

Qualify the journey from task/collection selection through a bounded subset,
immutable acquisition or authorized import, explicit molecular preparation,
declared pharmacophore screening, source-linked export and reproducible recovery.
Keep provider discovery/download/import/preparation/screening/availability coverage
explicit instead of assigning blanket support to a provider name.

MolSysMT owns molecular collections, formats, identity, states, conformers,
scaffolds and geometry. PHMT owns pharmacophore orchestration, screening/results
and scientific interpretation. Missing general molecular operations need an owning
provider issue and supported contract; no retired molecular reader or local
preparation fallback is recreated here.

## What is inspected and what remains

The [architecture proposal](../public_library_architecture.md) now specifies
source/prepared/search-asset/query/run identities, guided/expert operation parity,
invalidation and a single-writer journal policy. A committed terminal failure
stays authoritative in that run; retrying it creates a linked new run, while
resume handles uncommitted/interrupted work. It does not claim that current
native writers provide transactional checkpoints.

[Worked native examples](../public_library_contract_examples.md) ground that
design in explicit status/score/coverage/witness expectations. The separately
[declared control selection](../evidence/public_library_native_contract_plan_20261106.json)
checks existing native behavior; it is not an implemented iterator/journal,
public-library receiving or biological validation. The first
[incremental prepared-input prototype](../prepared_library_reference.md) now
composes the existing native tools before choosing an index strategy. Its
[separate analytical receipt](../evidence/public_library_incremental_support_20261107_summary.json)
owns the new lazy-consumption/source-mapping/evidence controls. It adds no public
API, molecular snapshot or provider receiving qualification. The separately
[declared recovery experiment](../prepared_library_recovery.md) adds a saved-query
recipe and ordered work manifest, retained attempts and single-owner SQLite
publication. It distinguishes confirmed results from generator delivery and keeps
terminal failures authoritative. Its analytical controls do not authenticate
live molecular inputs or qualify power-loss/distributed/platform durability.

The [first fixed real-structure pilot](../pubchem3d_receiving_pilot.md) now receives
three PubChem computed conformers, prepares them through public MolSysMT, verifies
native persistence and executes a declared caffeine-acceptor query with recovery.
The initial precision-keyword dispatch failure remains separate from its corrected
public-codec attempt. This is finite-file case evidence, not a managed public
connector or biological validation. The provider-owned reusable collection need is
handed to [MolSysMT #624](https://github.com/uibcdf/molsysmt/issues/624).

The dated [quantity-report correction](../pubchem3d_receiving_pilot.md#quantity-report-correction-2026-11-07-utc)
adds sealed coordinate records, five non-default-policy guards and a fresh run
of the same originals. Nine report inventories and the unchanged full native
results pass a separate read-only verification; the first post-run verifier
failure remains retained. This does not enlarge the chemical sample or qualify
the pending general collection boundary.

The [read-only inspection increment](../reference_run_inspection.md) exposes
confirmed/scored/failed/pending work and bounded observed rankings through the
same stdlib ledger. Its standalone scalar command and detailed source-only view
preserve original producer/native evidence without current molecular providers,
source access or recalculation. Historical reading of the unchanged PubChem3D
database is separate from the new analytical guards. No grouping, compound
independence, reusable index or new public API is inferred.

The [fresh/reused feature experiment](../feature_inventory_reuse.md) now compares
full native correspondence, explicit-placement and checked-pose evidence across
the same three original artifacts and two distinct acceptor references. All six
comparisons agree and the public composition recipe executes without its helper.
Only a mapping prefix is fitted in the real case; omitted work does not become
a compound negative. Fewer outer extraction requests establish no speedup or
full-search/cache/index equivalence.

The selected [public prepared-input task](../public_prepared_screening.md) is now
implemented with one runtime, exact legacy aliases, definition-owned admission
and lazy native evaluation.89 source controls and both public query/files/export
recipe blocks pass.24 distribution,3 reporting and18 archive cases also pass;
Ruff, indexes and declared dependency routes pass. The same public recipe also
passes from one frozen owned wheel, installed and run outside the checkout under
Linux/Python3.14 with recorded source providers. Its
[receipt](../evidence/public_prepared_20261107_summary.json) preserves actual
versions and artifact identity. Public recovery/results, MolSysMT#624 collections
and full supported installed/public/platform delivery retain separate acceptance.

At source `0925d97a7d9d219cb8caabfc1dba0ce1bee66b7f`, the ZINC downloader
calculates tranche bins but performs no HTTP acquisition; virtual screening
materializes its full input iterable. Prepared-native evaluators do not constitute
a qualified arbitrary-public-library workflow. The research records official
provider documentation and access limitations, not acquisition/preparation evidence.

The registry records proposed priorities and initial assessments for 17 resources.
No provider is qualified for blanket managed-library support. The three-record
PubChem3D case has only its explicitly measured receiving/import/scoring scope.
DrugBank's automatic-acquisition route is deferred
under the observed download pause, with a specific revisit trigger. Enamine's
applicable agreement/access requirements remain an explicit assessment item.
The registry research did not download or prepare a chemical dataset or run a
screening score. Native and incremental analytical fixture controls are separately
declared executions, not screening of a newly acquired public collection.

## Alternatives and limits

Do not equate a public page with unrestricted computational use or redistribution,
an SDF with a prepared conformer ensemble, a catalog snapshot with current stock,
or a generated decoy with a measured inactive. Do not turn failed preparation into
a negative score. Provider priorities remain proposals, not release commitments.

## Acceptance criteria

1. Maintain the category, public index, source-specific records, intake template
   and dated dispositions under the [registry guidance](../public_library_registry.md).
2. Select a bounded first provider/subset with explicit data rights, original IDs,
   actual access, molecular preparation requirements and immutable manifest.
3. Qualify acquisition/import, replay and interrupted recovery with original-byte
   hashes and transparent rate-limit/failure accounting.
4. Receive supported molecular-provider contracts; retain record → molecule →
   state → conformer correspondence through bounded incremental screening.
5. Demonstrate source-linked hit export and reproducible run recovery. Preserve
   negatives, unsupported inputs and failures, with actual denominators.
6. Keep retrospective endpoints, grouping/leakage, splits and prospective-library
   claims separately qualified; registry delivery does not complete #103.

The first implementation provider and release scope remain to be selected from
the evidence. Future bounded integrations can use linked issues when accepted.

## Public recovery/results implementation — 2026-11-07 UTC

The [declared public task](../public_prepared_runs.md) now has a scientific
create/open/resume facade and a separately importable result companion, using
one private stdlib storage core. New public writing is versioned; historical
experimental reading requires explicit admission and implies no migration.
ArgDigest/SMonitor remain at public boundaries, while independent reading loads
no main-PHMT, molecular, numerical or attribution namespace.197 distinct local
cases, both source recipe blocks and the migrated original-input callback pass.
The first administrative namespace failure and subsequent pre-freeze binary-score
review remain under separate original plans/attempts. Same-file owned installed
receiving and normal editable receiving now pass. The current source runtime
matches all154 qualified-wheel Python files and reopens the complete installed
run with no new evaluation or byte changes. A cold normal-prefix import works
after refreshing only owning-member editable metadata and ignored version cache;
other provider versions/native artifacts remain unchanged. The next scoped
receiving result is recorded below; no narrow result clears full supported
source/installed/public/platform or biological gates.

## Released support-provider receiving — 2026-11-07 UTC

The [independent-reader receiving](../reader_public_provider_receiving.md) now
checks the same frozen wheel against four exact public-payload combinations.
All22 reader controls per cell and three authentic original saved runs pass.
SMonitor0.19 loses coded error observations in four of five cold scenarios;
0.22.1 passes all five with both DepDigest0.11.0/0.15.2. This justifies the new
SMonitor>=0.22.1 runtime declarations and exact published controlled source pin,
without changing the shared prefix, scientific runtime or another provider pin.
Original control failures and all actual old-provider failures are retained.
The reader's support closure is separate from a complete PHMT installation or
supported platform gate. Next compare guided/expert public journeys on the same
retained inputs and deliver a solution to a measured usability gap. Molecular
collection/source ownership, biological validation and scale retain their gates.

## Guided use and complete saved exports — 2026-11-07 UTC

The [guided/expert journey](../guided_expert_journey_receiving.md) measures equal
effective settings, full native evidence, ranks and exports on the same original
inputs. Cookbook query admission now precedes manifest creation, allowing a
corrected same-destination retry without metadata consumption. The retained
provider-attribution observation belongs to MolSysMT#292; no downstream policy
override is introduced.

The [public export contract](../saved_result_exports.md) replaces manual cookbook
projection with `ScreeningRunView.to_jsonl(path)`/`.to_csv(path)`. All15 export/21
reader controls pass from source and one exact owned wheel. Receipts retain original
configuration, exact output hashes and pending counts; private staging protects
existing and concurrent destinations. Original failed launch/lint and actual
resource-limit gaps are retained. Four authentic original saved databases retain
full native/configuration equality and scalar projections in isolated installed
receiving with published support providers. The [receipt](../evidence/saved_result_exports_20261107_summary.json)
preserves the original verifier/finalizer failures and continuations.
CLI export through these same methods has since been received under the linked
contract above; next qualify accumulated changes at an exact-head checkpoint.
This is not complete collection management, predictive
validation, performance qualification or completion of milestone2/#108.

2026-11-09: [#170](../archive/browse_saved_sources.md) receives literal-source
discovery in the saved-reader API/CLI,134same source/owned208bodies,24documented
historical commands and thirteen original output-byte controls. It advances
inspection discoverability only; full source operations, collections, connectors,
human usability and supported delivery remain separately open. #171 now composes
discovery, source/status selection and details in one snapshot:216declared recipe
parameter cases pass per source/unchanged-owned208context with42complete original
details checked in each. The [executed receipt](../evidence/source_discovery_journey_20261109.json)
resolves this bounded task, retaining broader source/usability/provider gates.

The [#172 exercise kit](../saved_inspection_usability.md) is technically received
from source and unchanged owned208: identical synthetic data, CLI/API tasks,
literal-key recovery and downloadable script/navigation. Actual novice/expert
observations remain unexecuted; the kit does not close this usability gate.

[#173 reader version](../reader_distribution_version.md) now identifies installed
distribution metadata without a run/scientific import. Same139source/owned214
bodies pass; actual version/wheel agreement and all ordinary output bytes verify.
This improves exercise/setup context discovery, not source-body qualification.

## Prepared-feature contract — 2026-11-10 UTC

[#179](../prepared_feature_snapshot_contract.md) receives the declared design
gate after#178: verified prepared parent, explicit extraction/empty coverage,
ordered feature evidence and separate predicate/asset/plan compatibility.
Twenty-four worked acceptance decisions and the current manual reuse guide link
to an exact source/AST audit;159runtime bodies remain unchanged. MolSysMT#624
receives scoped parent/map/relocation/mutation/failed-refresh acceptance input
with independent comment readback. Its provider contract remains unreceived.
No public snapshot codec, automatic preflight, molecular collection or index is
implemented here; no scientific study/provider/source environment is rerun or
modified. The next gate is a bounded capture/inspection prototype with its own
source/exact-owned receiving and preserved native quantity/provenance semantics.

## Native-feature snapshot receiving — 2026-11-10 UTC

[#180](../feature_snapshot_prototype.md) now receives the bounded prototype:
32guards and eight complete nm/pm rows pass per source/unchanged-owned218context.
Two fresh readers each inspect all16original snapshots with scientific imports
blocked, preserving original producer/attribution and empty-family coverage.
The [24-case mapping](../examples/feature_snapshot_prototype_coverage.json) keeps
3covered-in-profile/14partial/7deferred; parent trust remains caller-declared,
not authenticated. The [original evidence](../evidence/feature_snapshot_prototype_20261110.json)
retains failed preparation/control attempts and exact bodies/native/fixtures.
Next qualify bounded retrieval ingestion. Public snapshot/preflight/index,
MolSysMT#624 collection/lifetime, representative humans and full supported
delivery remain open; #108 is not complete and #148/#165 remain stopped.

## Frozen snapshot ingestion — 2026-11-10 UTC

[#181](../snapshot_retrieval_ingestion.md) receives the bounded composition of
original native snapshots and the existing finite index.41selected guards and
24complete rows pass per source/exact-owned218context, with72independent rational
mapping checks. Original work/feature/atom maps, repeated/short/empty records,
full provenance and unknown prefix work survive. Changed byte/work bindings refuse
stale reuse even when centers/counts stay equal. The [receipt](../evidence/snapshot_retrieval_20261110.json)
retains the failed control expectation/diagnosis and complete corrected outputs;
original snapshots/queries/tolerances/runtime/providers/resources stay unchanged.
No molecular operation/new extraction, public stable API/index, generic collection,
performance/activity/human/platform/release gate follows. Next receive wider
feature/numerical controls before equivalent cost measurements and production
selection. #108 remains active and #148/#165 remain stopped.

## Six-family receiving and interruption evidence — 2026-11-10 UTC

[#182](../typed_retrieval_domain.md) receives all six classical families and
full-three/four query cardinality:60guards/72primary rows per source/owned218,
198strict rational checks and66separate boundary observations. Native full-query
mappings and supplied-pair orientation answers agree; no molecular operation or
new original credit occurs during frozen-feature retrieval. The [receipt](../evidence/typed_retrieval_20261110.json)
preserves all original data and the global-swap interruption. Ordinary source
answers are a20+4scientific composite, installed24rows complete; original source
session attribution remains unknown, owned by#183. Receive that partial-driver
retention before longer cost work. #108 remains active: no stable public API/index,
provider collection, biological/human/platform/release gate;148/165stopped.

## Partial developer-driver checkpoints — #183 (2026-11-10 UTC)

[Application-owned checkpoint receiving](../retrieval_driver_checkpoints.md) now
retains real session credit with each scientific progress write in both opt-in
drivers. Eighteen source/exact-owned controls and complete ordinary24/typed72
rows per context preserve original science and complete attribution. Atomic local
replacement and explicit unavailable/stale/null credit cover termination/export
failures without signal handlers, resource weakening or restored historical credit.
The [receipt/archive](../evidence/retrieval_checkpoints_20261110.json) keeps original
red controls and separates injected native prefixes from full experiments.
Next declare equivalent build/storage/cold/repeated-query costs before production
index selection; generic collection, human/current-head/platform/release gates
and stopped #148/#165 retain separate ownership.

## Equivalent proposal-cost calibration — #184 (2026-11-10 UTC)

[Declared native retrieval workloads](../retrieval_cost_workloads.md) now receive
38 guards per source/exact-owned218 context, one preliminary calibration and
twelve primary paired samples, with every original mapping/join and actual
attribution retained. The [receipt/archive](../evidence/retrieval_cost_20261110.json)
separates common reconstruction, build-plus-first and reused-batch costs. Every
index build-plus-first sample costs more (index/scan1.027–1.141); subsequent
batches favor index (scan/index2.100–2.307), with132scan/31index native calls.
No production default or universal crossover follows from eleven analytical work
occurrences. Persisted index size/native memory/process-cold costs remain unknown.
Next define backend-independent persisted-asset identity/lifetime requirements,
then broader query-mix/corpus and missing-cost gates. MolSysMT#624 stays open;
#148/#165 stay stopped and full supported/human/release gates remain separate.

## Persistent search-asset contract — #185 (2026-11-10 UTC)

[Identity/coverage/lifetime requirements](../search_asset_identity_contract.md) and
[acceptance examples](../search_asset_acceptance_examples.md) now separate stored
payloads, occurrence manifests, derived lookup, generations and query/run bindings.
The [receipt/archive](../evidence/search_asset_contract_20261110.json) receives a
source audit and24primitive controls per source/exact-owned218 context, cold reads
of20originals without scientific imports and real-provider reads without new
credit. The initial canonical-format test assumption was corrected; original
failures remain and the existing reader/scientific runtime stay unchanged.
At this contract checkpoint, adapter publication/lifetime probes were still
unexecuted. The later#186 study receives the first bounded adapter; no public
API/format/index is selected. MolSysMT#624 and provisional quantity ownership stay separate;
full supported delivery and stopped #148/#165 retain their original gates.

## Immutable feature-store study — #186 (2026-11-10 UTC)

The [bounded adapter](../feature_store_study.md) now separates immutable original
feature bundles, explicit incomplete records, publication and detached reader
lifetime. The [receipt/archive](../evidence/feature_store_20261110.json) receives
53 guards per source/exact-owned218 context, controlled before/after-replacement
SIGTERM/SIGKILL, cold metadata reads and reopened eleven-occurrence retrieval.
Both unit policies preserve all72 original analytical rows per context, full
maps/joins, original attribution and the earlier native/rational boundary
observations. Feature-bundle bytes are measured storage, not persisted-index cost.
The first alias-test collision and a refused sibling-file drift/controller
correction are retained; the final provider Python bodies remain unchanged.
No stable API, production backend, molecular collection or full-source-family
negative follows. Next qualify guided/expert lifecycle admission and recovery
before proposing a public surface; persisted lookup and wider costs remain
separate. MolSysMT#624 stays owner-bound; #148/#165 remain stopped and #9/#23
retain independent delivery gates.

## Guided/expert feature-store workflow — #187 (2026-11-10 UTC)

The [workflow exercise](../feature_store_workflow.md) now composes shared inspection,
captured-feature reuse and publication recovery operations through a thin guided
session. The [receipt/archive](../evidence/feature_store_workflow_20261110.json)
receives85controls per source/exact-owned218 context (32new/53store regression),
twelve exercise tasks per context under nm/pm, cold preview/recovery and real
attribution checks without new credit. Original global ordinals, literal keys,
whole inventories and pinned generation remain intact; no source/matching work
is executed. Explicit linked retries revalidate through the existing writer;
unknown original attempts remain unknown, and already-current/displaced
publications refuse guided retry. This is technical parity with zero human
participants, not a supported public API or a usability claim.

Next propose the minimal public feature-asset surface and its registered argument/
diagnostic boundaries, using the declared novice/expert tasks for independent
human receiving. Persisted lookup identity/cost, provider collection admission,
full exact-head/public/platform/release and biological gates remain separate;
#148/#165 stay stopped and MolSysMT#624 remains unreceived.

## Minimal public feature-asset API proposal — #188 (2026-11-11 UTC)

The [proposed surface](../feature_asset_public_api.md) separates a cold same-
distribution feature reader, explicit native inventory reuse and later writer/
recovery qualification. It fixes generation/selection/page meaning and registered
argument/diagnostic ownership without exposing a new public namespace or promoting
study formats. The [receipt/archive](../evidence/feature_asset_api_20261111.json)
receives a16-file source audit,76controls per source/exact-owned218 context
(44admission/32workflow), real six-category catalog emission and unchanged
application policy in two scientifically cold readers. Admitted nm/pm reuse
retains original maps/producers with no new credit. The initial69pass/four-failure
control assumptions and their correction remain preserved; no provider/runtime
was changed to accommodate them.

Next implement and qualify the proposed read-only feature-asset view under its
own public format/profile contract before adding public native reconstruction
or writers. Human receiving and full exact-head/public/platform/release gates
remain independent. MolSysMT#624 stays unreceived; QuantityRecord provisional;
persisted lookup/cost/scale and #148/#165 remain outside this increment.

## Public feature-lifecycle human kit prepared — 2026-11-11 UTC

The [prospective protocol](../public_feature_usability_receiving.md) freezes six
tasks on the original public analytical archive and current public APIs. The
[receipt](../evidence/public_feature_usability_20261111.json) receives 24 task
instances across source/reused-owned and nm/pm, six extra scientifically cold
checks, independent native-generation/key audit, original byte/reference/lineage
preservation and actual attribution with no new credit on saved persistence.
All 183 runtime bodies remain unchanged and 175 loaded modules per context come
from its target. Public PUW 0.28.1, strict full docs and ten quality checks pass.
The first controller's metadata-before-unit-scope execution is retained and
corrected before qualified receiving. Human participants remain zero; the sheet
is unfilled. Next actual independent novice/API sessions and owning barrier
reports; technical readiness does not close the usability gate. Full source,
installed/public/provider/biological/scale and stopped #148/#165 remain separate.
