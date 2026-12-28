# MolSysViewer addon workflow

## Explain a saved seeded hit — 2026-12-27

Under Add-ons, open the **PharmacophoreMT panel** and choose
**Results → Saved screening runs**. Select a work key or a bar in
the score chart. For a saved rigid `seeded_hit@1` the panel shows
the seed counts, stop reason and whether a pose was fitted. For a fit
it shows coverage, missing essential sites, exclusion clashes and a
preview of up to 20 assignments with atom indices and distances in nm.
The [tests](../tests/test_saved_seed_details.py) include a hit with
coverage 0.75, a fitted negative and incomplete evidence. The inspector
reads saved records without launching a new search.

In the [browser check](guided_expert_journey_receiving.md#edited-caffeine-results--2026-12-27)
the downloaded edit matched the planned query. After reopening, the
chart exposed an exhaustive zero and an aspirin hit. The 21 atoms in
the fitted view reproduced the saved coordinates. See the
[worked example](../docs/content/cookbook/edited_caffeine_query.md)
for both routes and their attribution settings.

## Receiving the View class — 2026-12-25

Starting from PharmacophoreMT `1afc18c5a08e0e78744c8a91280f2a1b1d623531`,
the [optional constructor](../pharmacophoremt/_private/viewer.py) now
imports `View` lazily for an empty canvas. Linked models still use
`msm.view(..., viewer="MolSysViewer")`. Both paths return a `View` with
MolSysMT form `molsysviewer.View` and DepDigest key `molsysviewer_View`.
The old class and mapping have no compatibility aliases. A `Viewer` owns
the collection. The [cookbook](../docs/content/cookbook/viewer_addon.md)
and browser inputs use the new constructor.

The focused run used these editable sources on Ixtlilton.

| Provider | Tested revision |
| --- | --- |
| MolSysViewer | `f91a6164a9f23205e59bba85f8cd427e498fc652` |
| MolSysMT | `4c120436103b1086668e751b2431c5b71cadd73a` |

The [addon tests](../tests/test_molsysviewer_pharmacophoremt_addon.py)
exercise both construction paths, the palette, ligand modeling, lifecycle,
discovery in both import orders and drawing on a supplied inactive member.
In a two-member collection, the second view ignores the first view's
placement ID while holding its own draft. Explicit cancellation on the
first view rejects a late confirmation. Confirming the second draft
creates exactly one revision there. These Python controls inject canvas
events. They leave automatic cancellation during a live tab switch and
browser rendering for the next frontend check.

All 13 selected cases passed in `MolI_dev@3.14` with Python 3.14.10 and
Pytest Receptor `1.2.3+6.g4687c72`, including two missing-provider checks.
The run used CPU 8, one numerical thread, nice 19, idle I/O, a 3 GiB
per-process address-space limit and a 180 s timeout. Optional beartype
checks were unavailable. Node checked the browser probe syntax and Python
compiled the fixture cell. Ruff, the strict documentation build, the report
index, six reporting tests and 18 archive tests passed. Repeat the addon
selection from the checkout root.

```bash
python -B -m pytest --receptor=llm \
  tests/test_molsysviewer_pharmacophoremt_addon.py tests/test_contracts.py \
  -k "show_draws_cached_sites or linked_show_and_native_ligand or \
      existing_view_receives_overlay or canvas_placement or \
      lifecycle_records_runtime_on_view or installed_entry_point_discovers or \
      fresh_process_import_order or show_reports_missing_optional_viewer or \
      show_with_unavailable_viewer"
```

Retain the historical public test pin `0.24.0` and controlled source pin
`ca7ebea60d530a7a0c65cb4d0ccea7b4288f3352` for their original runs.
Those inputs predate the rename. The proposed 1.0.0 floors for the
integrated pair depend on both releases carrying the verified contract.
MolSysViewer remains optional. Verify the installed pair and review the
active dependency routes before a new public compatibility claim.

## Open saved results in a floating chart

For an attached run, choose the criterion and pose type under **Browse saved
work items**, then select **Open floating score chart**. The Python entry point
is `ph.screening.plot_saved_work(attachment_id, score_method=..., pose=...)`.
It returns a MolSysViewer card ID. The panel uses the first 20 observed scores
and admits saved results up to 8 MiB. Python accepts a limit from 1 to 128 and
an optional file-size limit. The in-panel chart serves older providers and
offers per-result recipes.
[Cookbook](../docs/content/cookbook/viewer_addon.md#open-saved-poses-from-a-floating-chart)

MolSysViewer owns presentation, keyboard navigation and card lifetime.
PharmacophoreMT associates each point with its native work key in the saved
ranking. Selecting a point verifies the same result file before reading the
requested pose or the availability reason. A new card on the source view
replaces the previous saved-work card. Closing the card retires its callback,
and a pose that has already opened retains its own lifetime.
[Viewer contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/cdc5ee558e928137f1d15a759482626a277225fd/docs/content/developer/addons.md#floating-plots-for-independent-results)

The `floating_saved_ranking` Jupyter probe opened a card from the panel
and collapsed the panel. Pointer and keyboard opened the separate original
poses for two tied occurrences. Their saved coordinates differ, and both
rendered as independent views. Python then replaced the card with the ranking
from a standalone copy of the result database. A point retained score 1 and
explained that result-bound prepared snapshots were unavailable. The retired
point had no effect. Closing the replacement removed its card and kept the
already presented pose, current structure, source coordinates and caller glyph.

Chromium `158.0.8127.36` passed with zero page errors on
PharmacophoreMT `aaec71a` plus the scoped patch, MolSysViewer `cdc5ee55` and
MolSysMT `be9aadc06`. Peak sampled browser-family RSS was 2,563 MiB, using
one logical CPU and one numerical thread with a monitored 3 GiB threshold.
The live receipt SHA-256 is
`a2a632b5d45c93d8c11285a87afbcd80dff05a143ff0410f40d0610ae4121c8f`.
[Browser probe](../devtools/viewer_addon_browser_probe.mjs)

The source suite passed 155 addon and saved-run comparison cases on
`cdc5ee55`. It checks an unavailable fitted pose with a confirmed zero
score, rejects a byte-changed SQLite file, and ignores backend activations
for replaced or closed cards. Two controls passed on the earlier Viewer
`44893ded` for capability detection and the existing in-panel ranking.
Both used Python 3.14.10 in `MolI_dev@3.14`, one CPU, one numerical thread
and a 3 GiB process address-space limit. Peak pytest RSS was 511,552 KiB
and 307,208 KiB respectively. The current run retained one legacy H5MSM
deprecation warning. Receptor run `5843cb597a884189a0d285617097378a`
has event digest
`48000dc4f4012d7067f48e406880f0d837d30a0c0996c027bb041d66dc7c8232`.
The earlier provider run `20da30f84381412eb08a028c3de55a04` has event digest
`4c35fdfc742a49b648826080eae6102fdbc8497a08c8d8d21573cfb5d6cd067c`.

## Open a floating chart from a ranking recipe

Replay a saved ranking in the PharmacophoreMT panel, choose the desired
pose type and open the replayed floating chart. From Python, use
`ph.recipes.plot_saved_ranking(recipe, paths={"run": …}, pose="fitted")`.
Both paths recover the ranking from the verified recipe location. Each
activation verifies the result file again and recovers the requested pose
from its bound prepared snapshot. The receiving workspace needs only the
recipe and its exact assets. The point can also report the saved score when
the run has no supported pose.

The attached and replayed ranking paths share one saved-work card on the
source view. Opening a new card replaces the previous one. Submitting a
new recipe or unmounting the panel closes the card owned by that replay.
Already presented poses retain their independent lifetimes.
[Cookbook](../docs/content/cookbook/viewer_addon.md#download-and-replay-a-saved-operation)

The `floating_replayed_ranking` Jupyter probe moved the complete prepared
run and loaded its recipe into a source view with zero saved-run
attachments. Keyboard selection among tied scores opened the exact fit for
the second occurrence. The probe verified the rendered independent view,
its coordinates and the empty attachment list. After changing the SQLite
bytes in the temporary test input, selection showed the recipe identity
diagnostic. Repeating the replay retired the old card and kept the
presented pose, source structure and caller glyph.

Chromium `158.0.8127.36` passed with zero page errors on PharmacophoreMT
`7630500` plus the scoped patch, Viewer `cdc5ee55` and MolSysMT `be9aadc06`.
Peak sampled process-family RSS was 2,557 MiB using one logical CPU, one
numerical thread and a monitored 3 GiB stop threshold. The receipt SHA-256 is
`5dd2421158235b2d12faaf7d232912137fc974f737fcb98436a1cbc4666de83e`.
[Browser probe](../devtools/viewer_addon_browser_probe.mjs)

All 155 scoped addon and saved-run comparison cases passed with Viewer
`cdc5ee55`. The recipe control exercises the Python entry point, panel
replacement, scalar feedback, identity rejection and retirement of the
failed replay's card. Two compatibility cases passed with Viewer `44893ded`.
Both runs used Python 3.14.10 in `MolI_dev@3.14`, one logical CPU, one
numerical thread and a 3 GiB process address-space limit. Peak pytest RSS
was 511,220 KiB and 307,548 KiB respectively. The current run retained one
legacy H5MSM deprecation warning. Receptor run
`3dd1df075c604fbc93ac202098110188` has event digest
`de964848d95b64b3adaa696d69799ae5defcf93642e53392a01461170581ba31`.
The compatibility run `b0276f5dd5bd4ddb9d2530d4871eefad` has event digest
`fe29e3c58728a82e2a1b5c1b2d2134954caed1c9eb26ec5f158d2527c5f76fe7`.

## Open leave-one-out round fits in a floating chart

The panel's **Open floating round fits** and
`ph.validation.plot_last_leave_one_out_rounds()` share the latest panel or
reopened leave-one-out evidence. The independent Viewer card plots finite
native fits in input order. Its key identifies the held-out input. It
opens the captured placement with the first hypothesis evaluated in that
round. Rounds without a fit remain inspectable under **Held-out ligand**.
The panel reports how many entries the graph omits and disables the graph
when all rounds have no fit.

Storing a new validation report closes the previous leave-one-out card.
Already presented poses retain their independent lifetimes. The chart
reads captured geometry and can be used after changing the source view's
displayed structure or reopening detached evidence.
[Cookbook](../docs/content/cookbook/viewer_addon.md#open-leave-one-out-round-fits)

The `floating_loo_rounds` Jupyter probe selected the second of three tied
fits by keyboard and verified the retained hypothesis, original input
indices and rendered coordinates. The Python route reopened an imported
round from structure 0 while the source displayed structure 1. Reopening
the evidence retired the old card and preserved the pose it had opened.
A new mixed cohort plotted one measured zero at zero-based held-out input 2
and kept the two rounds without hypotheses in the selector.

Chromium `158.0.8127.36` passed with zero page errors on PharmacophoreMT
`e19ff6b` plus the scoped patch, Viewer `cdc5ee55` and MolSysMT `be9aadc06`.
Peak sampled process-family RSS was 2,328 MiB on one logical CPU and one
numerical thread with a monitored 3 GiB threshold. The receipt SHA-256 is
`34c5c63d608e11225cc0396d6de742069395b2c15e5044d38216b2a2cb603510`.
[Browser probe](../devtools/viewer_addon_browser_probe.mjs)

The addon, validation metrics, retrospective contracts and saved-run
comparison suites passed 239 cases with Viewer `cdc5ee55`. The source
control opened the placement at the zero fit, rejected a retired card,
released an unpresented pose on close and refused to plot an all-unscored
cohort. The existing validation control passed on Viewer `44893ded`.
Both runs used Python 3.14.10 in `MolI_dev@3.14`, one logical CPU, one
numerical thread and a 3 GiB process address-space limit. Peak pytest RSS
was 512,424 KiB and 361,256 KiB respectively. The current run retained one
legacy H5MSM deprecation warning. Receptor run
`b9cc81e12f3d42f29731c2a306b1ce3c` has event digest
`438361a9683351ca55045223c4074d236086c9006db8276a4dc4f693ec03ea6a`.
The compatibility run `a669a66e67ad4828978f96be5070ec02` has event digest
`3786dd86c5f91adb0626c11787c4879f6618c368012ce18705df6e350d8c2515`.

## Open retrospective poses at a score threshold

The **Plot scores at or above threshold** action and
`ph.validation.plot_last_retrospective_scores()` use the retained
retrospective report and its exact ligand and query snapshots. All points
with a native score greater than or equal to the cutoff are included in
original input order. The card title records the active cutoff. A new chart
replaces that validation card. A new report retires it and keeps any
presented poses available.

The table provides diagnostics for failed inputs, including at a threshold
of zero. `ph.validation.inspect_last_retrospective_ligand(input_index)`
can read the native evaluation for any input. Scored inputs have a
detached pose inspection. The independent view uses the captured structure
and evaluated query. The source view keeps its displayed structure and
atom selection when opening poses from live or imported evidence.
[Cookbook](../docs/content/cookbook/viewer_addon.md#open-retrospective-poses-at-a-score-threshold)

The `floating_retrospective` Jupyter probe showed two tied active inputs at
threshold 1 and selected the third original input by keyboard. Editing the
panel threshold kept the already opened card's cutoff.
The probe then reopened detached evidence while the source displayed
structure 1. At threshold 0 it opened the zero-scoring decoy with its saved
structure 0 coordinates. It kept the failed input out of the chart, retained
the caller's glyph and blocked any new evaluation during inspection.

Chromium `158.0.8127.36` passed with zero page errors on PharmacophoreMT
`3f8436c` plus the scoped patch, Viewer `cdc5ee55` and MolSysMT `be9aadc06`.
Peak sampled process-family RSS was 2,347 MiB using one logical CPU, one
numerical thread and a monitored 3 GiB threshold. The receipt SHA-256 is
`e40827d516fae97cd586a381d6442eb23faced924f12ab2df9dfe8fa35986046`.
[Browser probe](../devtools/viewer_addon_browser_probe.mjs)

The scoped source suite passed 239 cases on Viewer `cdc5ee55`. Controls
cover the native zero score, detached query copying, cutoff endpoints,
invalid thresholds and rejection of a superseded report token. The existing
validation control passed on Viewer `44893ded`. Both runs used Python
3.14.10 in `MolI_dev@3.14`, one logical CPU, one numerical thread and a
3 GiB process address-space limit. Peak pytest RSS was 512,192 KiB and
362,156 KiB respectively. The current run retained one legacy H5MSM
deprecation warning. Receptor run `ffc286c96bac47b3b0f8265410fdcb45` has digest
`40a62aa71871936f8ac277c1e845c32ab7eb601f20c1b6fd95f96fb19262738d`.
The compatibility run `6ed8a67fd5434eca9d643af7fec4be97` has digest
`335993cc5e0d70d202511a38694c10af3685b3a4bb69ac1317e1c3188a8934a9`.

## Review again after the molecular source changes

When confirmation is rejected, **Build and evaluate** shows the diagnostic in
its result area and disables **Run reviewed operation**. Ask for a new review
to use the current source. **Inspect placed-pose evidence** can still read the
previous evaluation. Scene actions check that the evaluated source is active.
[Cookbook](../docs/content/cookbook/viewer_addon.md#inspect-a-placed-pose)

The `source_replacement` Jupyter scenario reviews and evaluates a three-atom
source through the panel. It then changes its displayed structure through the
Viewer Python API and attempts to confirm an earlier review. After returning
to structure 0 and reviewing again, it replaces the molecular system through
the same public API. The replacement also displays structure 0. Both stale
confirmations show the diagnostic in the result area and leave the first
native report intact. The old assignment remains readable and its **Select**
action refuses to change the atom selection on the replacement. A new review
evaluates its four atoms and selects atom 1 from the new assignment. The two
native evaluations use the same query hash.
[Executable browser probe](../devtools/viewer_addon_browser_probe.mjs)

Chromium `158.0.8127.36` passed with zero page errors on PharmacophoreMT
`59f2f74` plus the scoped patch, MolSysViewer `44893ded` and MolSysMT
`be9aadc06`. Peak sampled browser-family RSS was 2,300 MiB on one logical CPU
with one numerical thread and a monitored 3 GiB stop threshold. The receipt
SHA-256 is
`ec55be71e9ea23498e250fdf83ea87d656cff4efc329620909225cf1dc47afa7`.
The existing source test extended to require a local diagnostic reproduced
the missing `result` field on `59f2f74`. Receptor run
`fe56a83384204edb94d86b67c95ae59e` has event digest
`eb602b78c4dcf700d4672ab810da2a1a4f0d55b3a693c715a10cf0a6fe17aa7e`.

The corrected checkout passed 228 source cases covering the addon, native
pose evaluation, pose argument controls and saved-run comparison. Python
3.14.10 in `MolI_dev@3.14` ran the tests in 56.85 seconds with one logical
CPU, one numerical thread and a 3 GiB process address-space limit. Peak
pytest RSS was 598,152 KiB. A legacy H5MSM deprecation warning was retained.
Receptor run `a80ea017736343048c551b9ea1647729` has event digest
`0e304280ec9aa9f810794582b65cb650f992e5f5db1752dd3ea3524209915a0f`.
The strict Sphinx HTML build passed and rendered the updated cookbook with
notebook execution disabled. It loaded missing documentation extensions
from cached Conda packages through a temporary `PYTHONPATH`.

## Use the addon from two windows

The `host_popups` Jupyter scenario opens a panel-only window and an
external canvas together. Each selects and inspects a different native
model on the same owning view. Rendering from the panel-only window
adds two glyphs. Closing that window unregisters its widget and frame
listener. The still-open canvas clears the addon glyphs while keeping
the caller's sphere.

The test saves an actual **Inspect sites** reply from the first
panel-only widget and delays delivery until after closing its window
and opening a replacement. It calls the original routed sender. The
retired widget sends no update to either live window. The canvas keeps
its chosen model's inspection, and the replacement panel can inspect
another model after the canvas closes. The closing checks verify that
both popup widget registrations are gone and the caller's sphere remains.

Live Jupyter with Chromium 158.0.8127.36 passed on 2026-11-26 with
PharmacophoreMT `3abc370` and the browser probe patch, MolSysViewer
`44893ded` and MolSysMT `be9aadc06`. There were zero page errors. Peak
sampled process-family RSS was 2,505 MiB on one logical CPU and one
numerical thread with a monitored 3 GiB stop threshold. The browser
receipt SHA-256 is
`f65215f9d3db6a37a7607f5090e9e1fbfae21d2db7c993cba0256191df985b49`,
and the browser probe patch SHA-256 is
`76b10d131da3032dbe4e9f7dc9c36fdee025517ec04b744f67d24fdc296dd2be`.

Six focused addon source controls passed in 8.71 seconds, covering
mounting, linked display, independent presentations and addon disable.
The run used `MolI_dev@3.14`, one logical CPU, one numerical thread and
a 3 GiB per-process address-space limit. Peak RSS was 491,864 KiB.
One existing legacy H5MSM warning was retained. Receptor run
`eece038780384ca988b9aabad25acca3` has event digest
`ff7289fff5ac36e794509a1759b15a6e6074ba35b9a7d5a6d79e0ef6cb16dc9d`.

## Edit addon shapes in Studio

Viewer `65233aa3` lets the addon follow registered figures across rename,
deletion, **Undo** and **Redo**. Focus, visibility, redraw and removal resolve
the live reference before using a figure. A different figure with the
same label stays outside the existing overlay. A missing recorded figure
can be redrawn from its registered model. Linked sessions verify the
saved query and archived figures, then record the references assigned
to their new handles.
[Viewer contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/65233aa3515f57fa6cebcc07036ab70ab8d9d2cd/docs/content/developer/addons.md#tracking-shapes-through-scene-history)

The `studio_shape_history` Jupyter control exercised Studio rename and
deletion and the actual canvas Undo and Redo actions. Undo restored the
renamed figure and rebuilt the second model's handle. Addon focus and
visibility followed the restored handles. A different figure with the
same tag, owner and group stayed in the scene when the addon redrew and
removed its own overlay. The caller-owned marker also stayed present.

Chromium `158.0.8127.36` passed with zero page errors on PharmacophoreMT
`e18b93d` plus the scoped patch, Viewer `65233aa3` and MolSysMT `be9aadc06`.
Peak sampled process-family RSS was 2,247 MiB on one logical CPU and one
numerical thread with a monitored 3 GiB threshold. The receipt SHA-256 is
`7be655dd8c9e0c8bb5767002316be8c1552a974e5112ec2b10500e8620837f7e`.
[Browser probe](../devtools/viewer_addon_browser_probe.mjs)

The scoped source suite passed 173 cases with Viewer `65233aa3`. The
controls verify focus on both restored handles, the same-tag replacement,
and new references for verified linked-session shapes. Three compatibility
cases passed with Viewer `44893ded`. The first source run passed 171 cases
and failed two compatibility-render controls because the lightweight
test view lacked the `closed` property used by the Viewer resolver. The
fixture fix passed both controls before the full scoped rerun.

Both final runs used Python 3.14.10 in `MolI_dev@3.14`, one logical CPU,
one numerical thread and a 3 GiB process address-space limit. Peak pytest
RSS was 512,180 KiB and 373,140 KiB respectively. The current run retained
one legacy H5MSM deprecation warning. Receptor run
`72c0f2a094a445fda7cb8e690290e89f` has event digest
`e936c437d677368946d58d53c3ee43cb8d6cde1ed244b439238a07640c58b69f`.
The compatibility run `2a3458c018cb4b04a55ce26bbe6ae1f1` has event digest
`5079c3ccb04099837bf74c9bbf754edd2e59b2354ed04c597fe9a7b07310f69e`.

### Earlier Viewer workflow

Studio renaming preserves the live shape handle so addon actions still
address the selected site. Scene **Undo** restores an entire Viewer
snapshot and retires the old handles, including handles for a second
overlay whose geometry was unchanged. The Viewer owner, original and
last known tags, and associated layer groups can identify a possible
conflict. They are insufficient to validate the identity of a replacement.
The addon refuses to focus, change visibility, remove or redraw the
affected registered graphics while that conflict exists. Remove the
affected graphics in Studio and use **Show** to draw the saved revision
again. The request for a public restoration identity is
[MolSysViewer #375](https://git.uibcdf.org/MolI/molsysviewer/issues/375).

Before the guard, the native Python probe restored a shape with **Undo**
and calling `scene.show()` created a second visible graphic for the same
registered model. The regression confirms both replaced handles, checks
that a rejected action leaves the exported scene and redo history intact,
and verifies that a redraw after manual removal preserves the other
model and caller-owned figure.

The live `studio_shape_history` Jupyter scenario on 2026-11-26 opened
two native models on a loaded view. It used **Studio → Shapes** to rename
and delete the first graphic and the canvas menu's **Undo** to restore
it. **Focus site** followed the rename. After Undo, the addon reported
the conflicting graphic and prevented a duplicate. Removing the
restored first graphic in Studio and showing its model drew a new figure
with the second model and caller control still present. Chromium
158.0.8127.36 recorded no page errors on MolSysViewer `44893ded` and
MolSysMT `be9aadc06`. Peak sampled process-family RSS was 2,312 MiB on
one allowed CPU and one numerical thread with a monitored 3 GiB stop
threshold. The browser receipt SHA-256 is
`fd0dcd6180163c1571a7af91e5d2d12c6f194a722f34b0d81f4d70be77c86d5f`.

The addon, saved-run comparison and contract modules passed 172 cases
in 54.33 seconds with Python 3.14.10 in `MolI_dev@3.14` and one
existing legacy H5MSM warning. Peak process RSS was 511,452 KiB on one
allowed CPU and one numerical thread with a 3 GiB address-space limit.
Receptor run `aa3b57febfe740ad974549e59a51e05b` has event digest
`e1490634e7735d6b5cc59b0472c9be1884e01bf10eb965e61d725c1578c32248`.
The code, browser and source test patch against `9a1367c` has SHA-256
`0124a4856788aad03e22be1c6d18986a76cd0ee91c2628b43ce1e9bd4163eee8`.

## Pick site centers in the canvas

Choose **Show pickable site centers** for a registered revision. The addon
draws a separate marker batch with a logical shape reference. Each glyph
key identifies the original zero-based site index, even when a site with
no displayable center is omitted. A cylinder uses its midpoint. Use
**Hide** when the model overlay covers a center marker or collapse the
panel if it covers the marker.

The panel and Python receive the same selection.
`ph.scene.show_site_centers(model_id)` returns the batch reference.
`ph.scene.last_picked_site()` returns detached data from the exact model
revision. `ph.scene.clear_site_centers()` removes the batch and detaches
its click listener. Replacing the batch or disabling the addon also
retires that binding. A new shape with a different reference cannot
change the inspected site. In a restored live history figure, the Viewer
validates the fresh renderer before the addon hears the click.
[Cookbook](../docs/content/cookbook/viewer_addon.md#inspect-a-site-from-the-canvas) ·
[Viewer picking contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/65233aa3515f57fa6cebcc07036ab70ab8d9d2cd/docs/content/developer/addons.md#picking-individual-interaction-sites)

Live `site_center_picking` in Jupyter and Chromium `158.0.8127.36`
clicked both same-feature centers in the notebook and selected the first
center again in the external canvas. The panel recovered the original
index and weight. The old renderer's delayed event was rejected after
replacing the batch. Clearing the batch preserved the caller's figure.
The run used PharmacophoreMT `8d97611` plus the scoped changes, Viewer
`65233aa3` and MolSysMT `be9aadc06`. There were zero page errors. With one
logical CPU, one numerical thread and a monitored 3 GiB aggregate limit,
peak sampled RSS was 2,515 MiB. Receipt SHA-256
`6a650560cb08ef0ab71e3f34804f781048bdb0e0458fbfaa09dc797aca19bc45`.
[Browser probe](../devtools/viewer_addon_browser_probe.mjs)

The scoped Python 3.14.10 run passed 174 addon, contract and comparison
cases with MolSysViewer `65233aa3` and MolSysMT `be9aadc06`. The picking
control checks two sites of the same feature, Undo with a fresh renderer,
a cylinder midpoint, delayed clicks, clearing and addon disable. The run
took 48.72 seconds with one logical CPU, one numerical thread, low CPU and
I/O priority and a 3 GiB process address-space limit. Peak pytest RSS was
511,980 KiB. It retained one legacy H5MSM deprecation warning. Receptor run
`5fad2463cc054e149764c4d0a9ebc24d` has event digest
`01b3745a93b57ac5ab2b307b95ba0a518c88566e96599fb5c92efcd5adc7ad8e`.
Two compatibility cases passed on Viewer `44893ded`. Receptor run
`695fa27705ab4967ac5b6cc04e104338` has event digest
`b0e3325d5e9344f1b27f3ae35037fb5cd05725e5b70a5774d614083da5433d67`.
The strict Sphinx HTML build rendered the cookbook section with notebook
execution disabled.

## Place a site on a work plane

**Add a site** in the PharmacophoreMT panel and `ph.models.place_site()` in
Python use the same live service from Viewer `8fbb17e`. The addon validates
the selected feature and geometry options before arming. The canvas
controls the temporary marker and returns a length quantity on confirmation.
The addon passes it to `ph.models.add_site()` as the point position, the
cylinder start or the center. The remaining options and the chosen model
revision are retained when the gesture is armed. The original revision
stays available and the panel displays the new one on confirmation.

The host retires the draft on confirmation, cancellation, replacement,
structure change or canvas closure. Programmatic callers receive the live
ID for cancellation and can receive the confirmed revision through
`on_commit`. Geometry parameters other than position are set before arming.
[Cookbook](../docs/content/cookbook/viewer_addon.md#place-a-site-on-a-work-plane) ·
[Provider contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/8fbb17ebf67e2bb714e8d75b2f965af0cd999f15/docs/content/developer/addons.md#placing-a-point-on-a-work-plane)

Live `site_placement` in Jupyter and Chromium `158.0.8127.36` placed a
sphere through the addon panel on a canvas without a molecular system.
It dragged the preview, confirmed the sphere and checked its plane and
radius in nanometers. The Python route then placed a cylinder start in
the external canvas on a loaded structure and extended the exact original
revision. Cancel, canvas closure and structure navigation each left the
revision count and source coordinates unchanged.

PharmacophoreMT `6a3b238` plus the scoped changes passed with Viewer
`8fbb17e` and MolSysMT `be9aadc06`. There were zero page errors. The probe
used one logical CPU, one numerical thread and a monitored 3 GiB aggregate
limit, with peak sampled RSS of 2,529 MiB. Receipt SHA-256
`d0282417dce836dba990e7a09b909d123953cf1dffbcb7bf826a4b047c31cc0a`.
[Browser probe](../devtools/viewer_addon_browser_probe.mjs)

Python 3.14.10 in `MolI_dev@3.14` passed 176 scoped addon, contract and
saved-run comparison cases on the same provider revisions. The placement
control matches manual authoring across explicit angstrom, nm and pm
units, changes the active policy at confirmation, preserves the original
revision and rejects delayed or repeated confirmation. The full scoped
run took 55.94 seconds with one logical CPU, one numerical thread and a
3 GiB address-space limit. Peak pytest RSS was 537,268 KiB and the two
warnings were legacy H5MSM notices. Receptor run
`889df14104a64091b047133eb58cb05a` has event digest
`f3806bff631c051e4828fe9c3c6381cb93e20c6368f9c7879191c8898326e1f2`.
Four compatibility cases passed on Viewer `44893ded`. Receptor run
`ebc5ffb2ede34d25b170d7ce31e6c038` has event digest
`0a2fbc7f01afaf73e3f6d9df387da8cf9f850f75a652d4646e49d2fec70f106e`.
The strict Sphinx HTML build rendered the placement cookbook with
notebook execution disabled.

## Open the saved BindingSite Case H

The panel's **Open a BindingSite association** task accepts the saved Site
and its exact native hypothesis as two explicitly selected JSON files.
`ph.models.import_binding_site()` uses BindingMT's public Site reader
and `load_pharmacophore()` to check the association. BindingMT is an
optional dependency and imports on this route. The addon registers the
native hypothesis as a model revision. **Show** draws its saved coordinates
on request. **Inspect sites** and `ph.models.describe()` recover the
detached historical provenance. A current molecular assessment has its own
workflow. [User workflow](../docs/content/cookbook/viewer_addon.md#open-a-saved-bindingsite-association) ·
[Case H handoff](archive/binding_site_regional_case.md)

The live `binding_site` scenario on 2026-11-26 started with a linked
`Pharmacophore.show("pharmacophoremt")` call and the three-atom water
source. It prepared S1 through BindingMT and blocked feature recognition
before opening it in the panel. The controls refused a valid JSON
hypothesis whose bytes differed by one newline, verified membership
`[1]`, recognition context `[0, 1, 2]` and retained donor `[1, 0]`, then
displayed the complementary acceptor at `[0.28, 0, 0] nm` with radius
`0.02 nm`. Remounting retained the association and the exact native
geometry. The parent molecular identity, pre-existing linked overlay
and caller-owned sphere stayed in the scene.

Chromium 158.0.8127.36 in Jupyter reported no page errors on Viewer
`44893ded`, MolSysMT `be9aadc06` and BindingMT `c25e01e`. The initial
test confused the linked overlay handle with a registered model revision.
The corrected test checks both independently. Peak sampled process-family
RSS was 2,177 MiB on one allowed CPU and one numerical thread within a
monitored 3 GiB stop threshold. The browser receipt SHA-256 is
`6ca8f50ef123dce5a3452ccb4fb957790732621f8150a3d9bb5789d4aa6e0d1e`,
and the rendered capture SHA-256 is
`661a856063c3bf6fa8ad837d560a1c5693da69b58f4d9daf68bb0306ed22950e`.
[Linked `show()` tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/193)

The addon, Case H, reference-ligand and receptor-projection modules
passed 147 source cases in 48.76 seconds on Python 3.14.10 in
`MolI_dev@3.14`, with one existing legacy H5MSM warning. Peak process
RSS was 511,924 KiB under the same CPU/thread limits and a 3 GiB
per-process address-space limit. Pytest Receptor run
`367ed65398fb47a9a0261dfe5884be98` has event digest
`0e17934c1b8eaf79aeb711f911ac18ac39431c5c8b7307778f5035964c3e3513`.

## Display an evaluated chemical state

Independent original and fitted poses open with the exact evaluated state
when MolSysViewer exposes its explicit projection contract. For a
structure-associated choice, the addon resolves the state of the saved
structure in the detached pose. Live atom and query evidence checks the
state actually displayed by the Viewer. The parent view retains its own
chemical graph and structure. Reference poses use the legacy load route;
earlier hosts require an upgrade for an alternate state.
[MolSysViewer #367](https://git.uibcdf.org/MolI/molsysviewer/issues/367) ·
[Provider contract](https://git.uibcdf.org/MolI/molsysviewer/src/commit/44893ded22ee6e81eccbadbc93dad411b38c9819/devguide/archive/explicit_chemical_state_projection.md)

The receiving test retains a nonidentity atom subset. It checks both
pose coordinates, the alternate bond and formal charge in the JSON and
binary projections, the live-evidence state guard, and the unchanged
parent scene. The addon, saved-run comparison and public prepared-run
modules passed 174 source cases in 55.82 seconds on Python 3.14.10,
Viewer `44893ded` and MolSysMT `be9aadc06`, with one existing legacy
H5MSM warning. Receptor run `81af307af17a41108a40b0c6c1c22ac5` has
event digest
`acd97d2236e939492d4386f7ef371c8589e42578fe3cb508f535f99061cc0a2e`.
Three focused controls also passed on Viewer `040156a1`, including
legacy refusal of an alternate state. The runs used one allowed CPU,
one numerical thread and a 3 GiB per-process address-space limit. Peak
RSS was 511,624 KiB on the newer provider and 345,236 KiB on the older
provider.

### Installed pose and ERα receiving

The two wheels were built offline from clean local checkouts and
installed into a disposable target. The two addon import orders used
the installed modules and entry point. Each used the public
`screening.evaluate_poses()` and `scene.prepare_pose()` routes to evaluate
structure 1 with its associated chemical state and present atoms
`[1, 2, 3]` in an independent view. The child retained state 1 and the
exact coordinates. The parent retained state 0, structure 0 and its
caller-owned sphere. The fixture uses two complete chemical graphs
converted from RDKit. Earlier setup attempts with an empty appended
state were refused by native recognition because their graph metadata
were incomplete.

The installed addon also reopened the browser's 14-site ERα variant
twice with stable revision and glyphs. It replayed the original
44-atom pose from the browser's captured source and obtained a fit
of 1.0 and 14 assignments. The wheel contained all 246 declared
PharmacophoreMT resources, and the Viewer wheel contained its widget
runtime. The serial checks peaked at 418,064 KiB on one allowed CPU
and one numerical thread with a 3 GiB process address-space limit.
[ERα browser receipt](#erα-recheck-on-the-state-projection-provider)

| Wheel | Source | SHA-256 |
| --- | --- | --- |
| `pharmacophoremt-0.7.0+15.gc39aa3f-py3-none-any.whl` | `c39aa3fa467a0c301c80849a834f50c19e9d5f7d` | `bf9dc480db27793fbd440796aee2d92700f534f8e7b7af4d55004c80d482a916` |
| `molsysviewer-0.24.0+517.g44893ded-py3-none-any.whl` | `44893ded22ee6e81eccbadbc93dad411b38c9819` | `02d82885b8dc22ce1c8b7b42a0505f3a0ecf3a244b726e0079b5eb862058f77a` |

Qt 6.11.2 on these same wheels drew the independently prepared pose
and its query overlay in a native window. The probe used the public
addon Python API and the desktop host presentation service. For this
three-atom fixture, the probe lowered the child view's array-reference
threshold so the native Qt transport could be checked. The transmitted
charge was `[0, 0, -1]` and the only projected bond was `[0, 2]`.
The original view retained its reference state, structure and sphere
after the child closed. The probe used authenticated Xvfb and
Vulkan/SwiftShader on one allowed CPU and one numerical thread. Peak
observed Qt process-family RSS was 1,639 MiB with a monitored 3 GiB
stop threshold. The final assertion completed after 33.018 seconds.
The receipt SHA-256 is
`2172aebdd731d89effbe45744bc89da19178115c1b58afd3366a39f1c3f7c956`,
and the rendered pose capture SHA-256 is
`064b92550a14c7a4b6adcc0b3550fea91026e593b483e465cb71f79eb80c343d`.

## Share and reopen validation evidence

The validation panel exports and opens `pharmacophoremt.validation-evidence@1`
for retrospective and aligned leave-one-out placed-pose cohorts. One JSON
document carries the report, ordered original atom groups and prepared
H5MSM ligand snapshots. A receiving panel reads the stored evidence and can
prepare an independent pose for an evaluated leave-one-out round. The
original atom indices describe the captured source. Source atom selection
is available in the live cohort's source view.
[User workflow](../docs/content/cookbook/viewer_addon.md#share-the-validation-evidence)

The headless `pharmacophoremt.validation.as_evidence_json(record)` accepts
the fields below. `from_evidence_json(text)` returns the corresponding
native models and molecular systems, and the native retrospective arrays.
The body and each snapshot have SHA-256 integrity checks. An invalid file
leaves the prior successful panel result available.

| Field | Meaning |
| --- | --- |
| `method` | `retrospective` or `loo` |
| `structure_index`, `chemical_state` | Original structure index and `reference` state |
| `ligand_atom_indices`, `active_count` | Disjoint source atom groups in input order, with actives before decoys |
| `prepared` | One exact, single-structure ligand per atom group in the same order |
| `query` | The native retrospective model, or `None` for leave-one-out |
| `modeler_kwargs`, `report` | Native construction options and completed report, including each retained round hypothesis |

The bounded profile admits up to eight ligands, 64 atoms and 256 KiB of
H5MSM per ligand, and 4 MiB for the whole document. Undefined single-class
AUC and BEDROC are JSON `null` and become native NaN values on reading.

The selected addon, native persistence and validation modules passed 322
tests in 59.47 seconds. The tests covered altered document and snapshot
digests, a single evaluated class, absent hypotheses and recovery of the
exact pose in an empty receiving viewer. A fresh Python process
opened both browser documents without importing MolSysViewer. The checks
used Python 3.14.10 in `MolI_dev@3.14`, MolSysViewer `040156a1` and
MolSysMT `be9aadc06`. Pytest peaked at 598,936 KiB with one CPU, one
numerical thread and a 3 GiB per-process address-space limit. Receptor
run `a23571787464449bb251b0ca5a467657` has event digest
`2c6bbf18270e71c07ba47abdbbfce0ad29f01ac86e5d6c4c4e0fee10c55e674a`.
The tested Python patch against `196c433` has SHA-256
`2201582a798d9a0e28583bd0ea4f4a039ef523d23cb98259c1c4ea1e41941c16`.

The `cohort_validation` Jupyter probe passed seven controls in Chromium
`158.0.8127.36` with zero page errors. The browser downloaded both documents,
reopened the retrospective zero and failure, and restored the original
atoms and independent pose for leave-one-out input 1. A changed report
was refused. The files occupied 735,703 and 704,028 bytes. The process
family peaked at 2,418 MiB on one logical CPU and one numerical thread
with a monitored 3 GiB stop limit. The live receipt SHA-256 is
`bdca6eafb96c3e4825ec0ee8a14c8534bb02134f28f0e72568b66a3cce286758`.

### Installed wheel and native Qt receiving

The offline receiving run built two wheels from clean local checkouts and
installed them into a disposable target. The remaining dependencies came
from `MolI_dev@3.14`, with MolSysMT at `be9aadc06`. Both wheel imports were
verified from the target. The PharmacophoreMT wheel contained all 246
declared resources and the validator codec. Three fresh processes read
both browser artifacts through the core reader and the two addon import
orders. The addon returned identical JSON bytes and exact pose coordinates.

| Wheel | Source | SHA-256 |
| --- | --- | --- |
| `pharmacophoremt-0.7.0+13.g6c009e6-py3-none-any.whl` | `6c009e670fa291e2801ea831edb1c674b259adc1` | `18d9cdec2604f504aa07691116818e8a923838b6f146c9c3ff2ff8de7c0b1d89` |
| `molsysviewer-0.24.0+514.g040156a1-py3-none-any.whl` | `040156a1dfc6bbf20a76fa5d304d71b478db4a1b` | `9eb58d9d11e8b77a013f461d1e508600e4a64e53e81127a438469c1f59d1488e` |

The installed Qt 6.11.2 journey used Linux `xcb`, authenticated Xvfb and
the Vulkan/SwiftShader profile described below. The probe opens each
artifact through the panel's HTML file input and supplies a fixed path
to the native save dialog. It recovered the retrospective zero at threshold
zero and kept the failed input unscored. The independent window drew the
three-atom held-out ligand and its one-site hypothesis at the exact captured
coordinates. Closing the child retained the empty source view and its
caller-owned sphere. Qt downloaded 704,028 bytes identical to the
leave-one-out input, with SHA-256
`2a42b0204b899ba2c563ed38576d19e19c1187b5c68f5dcf442b929dcf40ee6c`.

Run `devtools/viewer_addon_qt_probe.py RETROSPECTIVE_JSON LOO_JSON OUTPUT_DIR
--validation-evidence` with the installed wheels and the software display
profile. The receiving test used one logical CPU and one numerical thread.
The monitored Qt family peaked at 1,935 MiB, with 21 MiB separately observed
for Xvfb. The last assertion ran at 103.259 seconds and the process exited
in 112.48 seconds. The disposable X server exited and its authentication
file was removed. The Qt receipt SHA-256 is
`7acfa08e5f73823230ffe6d66b5735bd73218507d4fe0e4860f49fee1b0a69dd`.
The native pose capture SHA-256 is
`9d5257875d885ca691bbbbf387e4ba99018bac5ac791b8a0895fca09c317ea78`.

## Inspect a leave-one-out round

After a successful leave-one-out validation, **Held-out ligand** opens a
round by its original input index. The panel shows the training cohort,
original atom indices, source structure and the selected native hypothesis.
The evidence tables use the placed evaluator's assignments, missing
essential sites and exclusion clashes. Their atom indices refer to the
extracted held-out ligand. **Select held-out atoms** resolves the original
indices in the evaluated source system, revision and structure.
[User workflow](../docs/content/cookbook/viewer_addon.md#validate-a-prepared-cohort)

`ph.validation.inspect_last_leave_one_out_round()` returns a detached native
round, its original input mapping and an inspection usable with
`ph.scene.prepare_pose()`. For rounds with an evaluated model, the original
placement comes from the captured ligand and the query from the native round.
MolSysViewer hosts the independent view. A round without a hypothesis still
reports the training and held-out inputs and offers original atom selection.

The addon, native screening, retrospective, saved-run comparison and
validation metrics tests passed 274 cases in 55.80 seconds. The tests
checked detached round inspection, exact atom and geometry identity,
old round tokens and release of an unpresented view on round change.
The run used Python 3.14.10 in `MolI_dev@3.14`, MolSysViewer `040156a1`
and MolSysMT `be9aadc06`. Peak RSS was 595,112 KiB on one logical CPU
and one numerical thread with a 3 GiB per-process address-space limit.
Receptor run `6a4d999fd7bb4361ad2dd079ac1d259b` has event digest
`9f92810534636da9dd624d00df94340330284c0d09e883f17683d071dd087149`.
The tested Python patch against `46333c5` has SHA-256
`e585b25cda245067d0783f4d108306836458ed66c4e3d4f0443e386c2c77c2ff`.

The `cohort_validation` Jupyter probe passed in Chromium `158.0.8127.36`
with six controls and zero page errors after the scenario adopted the
public Viewer route to open Add-ons. The first attempt stopped at panel
navigation. The completed run opened held-out ligand 2 with source atoms
`[3, 4, 5]`, verified the retained model and exact coordinates in the child
view, and exercised the empty-hypothesis outcome. Process-family RSS peaked
at 2,333 MiB on one logical CPU and one numerical thread with a monitored
3 GiB stop limit. The live receipt SHA-256 is
`d48696b627d13602db55c9638f1a76732fa61be223270cb22f673815a1388285`.

## Inspect retrospective outcomes at a score threshold

The PharmacophoreMT panel classifies the retained native scores at a user
threshold from 0 to 1, inclusive. Scores equal to the cutoff pass. A valid
zero passes at threshold zero. Each input retains its active or decoy class
and native evaluation outcome. Failed inputs appear as unscored with their
cause. Counts use the evaluated denominators for each class. The threshold
reads the scores already stored in the native report.
[User workflow](../docs/content/cookbook/viewer_addon.md#validate-a-prepared-cohort)

**Select atoms** and `ph.validation.select_last_retrospective_ligand()`
use the same original input indices. The selection uses the captured
system revision and displayed structure. The panel retains the latest
successful report across remounts and takes the threshold controls out of
view after a successful leave-one-out run.

The addon, native retrospective, retrospective contract, saved-run
comparison and validation metric modules passed 241 tests in 46.83 seconds.
The checks covered a recorded recognition failure, a valid zero, the exact
input-to-atom mapping, a stale report token and a different displayed
structure. The run used Python 3.14.10 in `MolI_dev@3.14`, MolSysViewer
`040156a1` and MolSysMT `be9aadc06`. Peak RSS was 594,272 KiB on one CPU
and one numerical thread with a 3 GiB per-process address-space limit.
Receptor run `3349f3ae667c4a82a0e620531742261b` has event digest
`5146f281fe4d64db21c7a3a73b568ffff888a65cd05cbb0338e05e78bc16585d`.
The tested Python patch against `1935416` has SHA-256
`e854c3206c0ef09f96bb40ad6fa60e948d19ca5cf122c8390ed89bc3ca4ed265`.

The `cohort_validation` Jupyter probe passed in Chromium `158.0.8127.36`
with zero page errors. It checked threshold 1 with tied scores, threshold 0
with a scored zero and a failed input, and the empty-field diagnostic.
Keyboard selection resolved the decoy to source atoms `[9, 10, 11]`, and the
panel refused atom selection on a different structure. The probe also
completed leave-one-out and exercised the existing floating structure plot.
It used one CPU and one numerical thread with a monitored 3 GiB process-family
limit. Aggregate RSS peaked at 2,258 MiB. The live receipt SHA-256 is
`5410be0b815310c27b482777328acd7465258dfbf9f4330c5030738a0e2d2cd8`.
The final table cell wrapping was reviewed statically after this probe.

## Inspect a replayed ranking

The PharmacophoreMT panel restores the score chart when it replays a
ranking recipe. Native order, tied work keys, zero scores and the failed
and pending counts are retained. Pointer and keyboard selection read the
chosen work from the original or explicitly relocated SQLite file. The
panel rechecks the saved file receipt before each read. The live ranking
and the replay keep independent selections.
[User workflow](../docs/content/cookbook/viewer_addon.md#download-and-replay-a-saved-operation)

A result-bound prepared folder supplies its verified original and fitted
poses for independent Viewer presentations. A standalone SQLite file
supplies native score and attempt evidence. The selected work recipe uses
the exact run receipt and, for poses, the exact prepared request and
molecular snapshot. Preparing a pose records the requested pose in that
recipe. Replay keeps the run detached, and pose presentation uses its own
view.

The addon, saved-run comparison and public prepared-run modules passed
173 cases in 52.06 seconds. Tests recovered a zero score, rejected edited
SQLite bytes and out-of-chart work keys, released an unpresented pose on
selection change and replayed the exported fitted-pose recipe. The run
used Python 3.14.10 in `MolI_dev@3.14`, MolSysViewer `040156a1` and
MolSysMT `be9aadc06`, with one logical CPU, one numerical thread and a 3 GiB
per-process address-space limit. Peak process RSS was 507,712 KiB.
Receptor run `fe72f68b7c9246faa24deb7367e26983` has event digest
`8198c87acebe9f19bb5807d92d7a4c9a2bc0748acf48a520eb19e9ae43065bbc`.
The tested Python patch against `51a150c` has SHA-256
`6ed615ec371c3407e02c3cda60610e31f574ed9b22af0e08feebf0bd66bfd941`.

The `ranked_saved_pose` Jupyter probe passed in Chromium `158.0.8127.36`
with zero page errors. A downloaded ranking recipe reopened the relocated
prepared run. Pointer and keyboard selected different occurrences with
the same score of 1 in the replay chart. The live chart retained its
selection. The selected fit opened in an independent notebook view and
its three atom positions matched the retained fit. The downloaded pose
recipe identified the relocated folder and the exact work key. Aggregate
RSS peaked at 2,473 MiB on one logical CPU and one numerical thread with
a monitored 3 GiB process-family limit. The live receipt SHA-256 is
`0684f652d39ebf6480f5db5cabe3e1ce691d7141c9bc25b683023a782051d6fa`.

## Inspect a replayed comparison

The same sample inspector is available below the metrics of a replayed
comparison. It retains the two resolved file locations from the verified
recipe replay and rechecks the selected run's exact receipt before reading
its work. Live and replayed comparisons each keep their own sample selection
and unpresented pose handles. The Python replay result remains detached
under the existing public return contract.
[User workflow](../docs/content/cookbook/viewer_addon.md#download-and-replay-a-saved-operation)

For a captured prepared-run reference, pose recovery checks the prepared
request next to the verified SQLite file against its native run identity,
query, manifest and context. Native pose recovery then verifies the selected
input snapshot. Moving the whole prepared folder preserves this route.
A standalone SQLite file supplies scalar evidence. An invalid folder or
input snapshot supplies a geometry-availability diagnostic.

The source run passed 173 addon, saved-run comparison and public prepared-run
tests in 47.62 seconds with Python 3.14.10 in `MolI_dev@3.14`, MolSysViewer
`040156a1` and MolSysMT `be9aadc06`. It covers malformed prepared requests,
changed molecular snapshots and the exact fitted coordinates recovered from
a moved folder. Peak RSS was 507,656 KiB on one logical CPU with one numerical
thread and a 3 GiB per-process address-space limit. Receptor run
`5f3f7455d0054c3b88e884749e058072` has event digest
`5da312e9dc652da685920f7508b6e408bd4d1ff436a321e7a03cf577cce6a617`.
The tested Python patch against `bc2b650` has SHA-256
`913efcb6cf8f34567d33d4efc03b4f0948b4edb1f726a0c9faf46523ac557d34`.

Chromium `158.0.8127.36` passed both Jupyter probes with zero page errors.
`saved_run_comparison` received a relocated SQLite file, resolved its saved
score and rejected that file after a byte change. The other replayed arm
and the live comparison remained accessible. `ranked_saved_pose` opened
the saved fit of baseline input `49`, work `second`, occurrence
`repeated:second`, structure `0` in an independent notebook view. Its
three atom positions matched the saved fit. The source view and attachment
count were preserved. The probes used one logical CPU, one numerical
thread and a monitored 3 GiB process-family limit. Observed aggregate
peak RSS was 2,122 MiB and 2,536 MiB, respectively. The live receipt
SHA-256 values are
`703786729bac1c358b7b8c2af69ce41006c237edd14ef46bef5c3a292d7f800b`
and `e71ed0e16c35b8b27cc269b77a3e484dac7dd41a8230ff129c04650cb089051b`.

## Inspect either side of a saved-run comparison

**Inspect original samples** displays the original cohort in pages of
20. Both arms show the native score and status for each input. Selecting
a cell binds the current comparison, arm and original input to the
retained native work mapping. The panel reads the matching saved run
through its exact comparison receipt. Work identity, source, occurrence
and attempts come from that reader. Upstream-unavailable entries use
their declared causes from the comparison.
[User workflow](../docs/content/cookbook/viewer_addon.md#compare-two-saved-screening-runs)

When a selected work item has a result-bound prepared snapshot, its
original pose and any retained fit use the independent Viewer
presentation service. Selecting another sample releases unpresented
handles for the previous selection. The comparison overview and each
arm's scalar status distinguish pending work, confirmed failures and
upstream unavailability. A zero remains a confirmed score. Input indices
travel as decimal text in the panel, and the complete comparison recipe
is serialized by Python to retain exact JSON integers.

All 68 addon tests and 80 saved-run comparison tests passed in 43.25
seconds with Python 3.14.10 in `MolI_dev@3.14`, MolSysViewer `040156a1`
and MolSysMT `be9aadc06`. Controls check the exact work key on each arm,
the rejection of a changed run while its counterpart remains available,
and the saved fitted coordinates in an independent view. Selecting the
other arm releases its predecessor's unpresented pose handle. Pytest
peaked at 495 MiB on one CPU and one numerical thread with a 3 GiB
per-process address-space limit. Receptor run
`8b4c268cc9e241f59d650f99618c3e98` has event digest
`4127d886dc4d5bdd668cf97480405ffcdcea98a380364ebd85e791e86f0fd108`.

The `saved_run_comparison` Jupyter probe passed in Chromium `158.0.8127.36`
with zero page errors. Pointer and keyboard actions opened different
native work keys for the same original sample. The probe checked the
confirmed zero, pending work, native failure and upstream cause, then
navigated a 21-sample cohort across two pages. The exact index
`1152921504606846979` survived UI dispatch and the downloaded JSON.
Replay retained the common-subset AUC delta of −1. An incomplete mapping
cleared the previous metrics and sample controls. Peak process-tree RSS
was 2,119 MiB on one CPU with a monitored 3 GiB limit. The live receipt
SHA-256 is
`0ce42222134155b7c582ef4d4691f38decb73e2d09df18719c59cc1d95682014`.

## Inspect ranked scores in the panel

The ranked score chart renders the native top 20 observed scores with a
common scale from 0 to 1. Native rank order and ties are retained. Pointer
and keyboard selection open the saved work item by key within the current
ranking. The same inspection route produces scalar evidence, an exact saved
recipe and available original or fitted poses. Failed and pending entries
remain visible through their counts and the manifest-order work browser.
[Rank and inspect saved results](../docs/content/cookbook/viewer_addon.md#rank-observed-scores-and-open-a-saved-pose)

The chart retains the attachment, ranked work keys and exact run receipt.
Inspection verifies that receipt before reading any pose. A new ranking or
manifest browse supersedes the previous chart. A selected result whose
prepared geometry is unavailable retains its score and original identity.
Opening a pose delegates to the independent Viewer presentation service.

The public plot in MolSysViewer `2a58c31d` consumes one finite value per
loaded structure and seeks by its position. Its original observation rows
preserve producer metadata. A floating card that reports the opaque
result key to an addon is still open. The ranked chart uses the
PharmacophoreMT panel's existing action channel.
[Viewer plot source](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/molsysviewer/trajectory_plot.py) ·
[MolSysViewer #362](https://git.uibcdf.org/MolI/molsysviewer/issues/362)

All 67 addon tests and 80 saved-run comparison tests passed in 39.89
seconds with Python 3.14.10 in `MolI_dev@3.14`, MolSysViewer `040156a1`
and MolSysMT `be9aadc06`. Controls cover an observed zero with unavailable
geometry, a work key outside the ranking, a superseded chart and a valid
SQLite rewrite with a changed byte digest. Pytest peaked at 495 MiB on one
CPU and one numerical thread with a 3 GiB process address-space limit.
Receptor run `96edb96c040247b488b172f9f5f51655` has event digest
`311a7da6692d033e957b2392e07342064956a2c63ce2aac7233a5f4e116ee00d`.

The `ranked_saved_pose` Jupyter probe passed in Chromium `158.0.8127.36`
with zero page errors. It clicked the first of two tied results with
distinct prepared geometries, then selected the second by keyboard.
The panel selected `repeated:second`, showed the saved fit in an
independent notebook view and downloaded its exact pose recipe. The
source view kept its caller-owned marker. Peak browser-family RSS was
2,479 MiB on one CPU with a monitored 3 GiB limit. The live receipt
SHA-256 is
`232c8c739b3b3acf82538d2033e1077592129a2e96fa62c6c0377e9493f845f3`.

## Inspect the structure selected in the score plot

The PharmacophoreMT panel shares the placed-pose inspector with structure
scores. The public MolSysViewer structure-change callback supplies the
selection context. **Inspect selected structure** reads the current
structure's retained native assignments, distances, missing essential sites
and clash atoms in bounded pages. Navigation and row actions reuse the
native evaluation. Unscored structures show the failure stage and reason.
[User workflow](../docs/content/cookbook/viewer_addon.md#explore-frame-scores-in-a-floating-plot)

Actions are bound to the score run and structure index. Showing and focusing
the query and selecting atoms require the original synchronized source and a
matching chemical state. Registered inputs use the evaluated revision. The
analysis takes a copy of a caller-owned query and registers that copy when
the user explicitly shows it. A recipe's independent view registers its own
copy of the exact query. The latest standalone placed evaluation keeps its
own identity and evidence. Python uses
`ph.screening.frame_score_report()` for the full series and
`ph.screening.select_scored_structure_atoms()` for the displayed structure.

All 66 addon tests, 14 native pose tests and 60 pose argument-control cases
passed in 49.12 seconds with Python 3.14.10 in `MolI_dev@3.14`,
MolSysViewer `040156a1` and MolSysMT `be9aadc06`. The controls forbid
reevaluation during inspection and exercise stale row actions, an altered
caller query, source replacement, chemical-state mismatch, an unscored
structure and a replayed independent view. Pytest peaked at 579 MiB on one
CPU and one numerical thread with a 3 GiB per-process address-space limit.
Receptor run `171653baeae6406d9985890d7cab7e50` has event digest
`467d2053e1a76dc0a6de5303a5e401a9631b7290b4038f32245870d438ae8b34`.

The `linked_frame_scores` Jupyter probe passed in Chromium
`158.0.8127.36` with zero page errors. Clicking structure 1 showed zero
coverage and its missing essential site. Clicking structure 2 showed fit 1,
a recorded distance of 0.02 nm and an exclusion clash. The inspector
selected original atom 2 and moved the camera to the exclusion site at
`[3.2, 0, 0] Å` after a different model was selected. Remounting restored the
current structure evidence. Clearing removed the addon card and the caller's
sphere survived the inspection. Peak aggregate RSS was 2,171 MiB on one CPU
with a monitored 3 GiB limit. The live receipt SHA-256 is
`6938b8fda92a38efc91e6a1bfeccf261e7373cbb7a76f1e4bc8fb281b1194810`.

## Structure terminology

Panel labels, score charts, diagnostics and the cookbook follow MolSysMT's
general structure axis, including independent conformers and ensembles.
The panel uses the existing Python methods, recipe fields and Viewer callbacks.
Model comparison asks whether both coordinate systems are the same.
[MolSysMT data conventions](https://git.uibcdf.org/MolI/molsysmt/src/branch/main/AGENTS.md#data-conventions)

All 65 addon tests passed with Python 3.14 in `MolI_dev@3.14`,
MolSysViewer `040156a1` and MolSysMT `be9aadc06`. The tests include
structure labels for placed poses and conformer ensembles, linked score
reports and replay of the existing recipe format. The run used one logical
CPU and one numerical thread with a 3 GiB process address-space limit.
Receptor run `2b2645639077464b972073fe38385eab` has event digest
`9aabdbf174ff1af5c82569a16fe2a8102dc98f8b1d285e90d6a15a5671b7ddfb`.

## Placed-pose evidence

The PharmacophoreMT panel paginates the latest successful placed evaluation
in groups of 20 assignments, missing essential sites or exclusion clashes.
It reads the native report and uses the original query revision and atom
indices. Distances are displayed in nanometers. The native evaluator uses
angular criteria when applicable and retains the assignment outcome and
distance. Observed angles are unavailable in the report. A clash can veto
a fully assigned pose.
[User workflow](../docs/content/cookbook/viewer_addon.md#inspect-a-placed-pose)

The view retains the report when the panel closes or the displayed structure
changes. Page navigation can read historical evidence. Scene actions require the
original synchronized system, structure and a compatible chemical state. A
new successful evaluation supersedes controls for the previous report.
`ph.screening.last_panel_evaluation()` returns the complete native report
with its exact query identity.
`ph.screening.select_last_panel_evaluation_atoms()` replaces the host's
active selection using the original indices from an assignment or clash.
The panel uses the same facade. It passes atom lists with default digestion
to MolSysViewer's public selection method. The explicit `"Indices"` syntax
is tracked by the provider. [MolSysViewer #372](https://git.uibcdf.org/MolI/molsysviewer/issues/372)

All 65 addon tests, 14 native pose tests and 60 pose argument-control cases
passed in 47.57 seconds with Python 3.14.10 in `MolI_dev@3.14`,
MolSysViewer `040156a1` and MolSysMT `be9aadc06`. The three-structure propane
control distinguishes a match, a missing essential site and an exclusion
clash with fit 1. It checks native distances and atom indices, the original
query after changing the selected revision, and refusal after changing the
structure, replacing the source or evaluating a different chemical state from
the one displayed. The run used one logical CPU, one numerical thread
and a 3 GiB per-process address-space limit. Peak pytest RSS was 578 MiB.
Receptor run `dfce47ade5e74659bde597bb97c7b9a3` has event digest
`274a4609d544a140835798d7e91fcb3515187e0a4d90a44b37dc3ecf3c13d5cb`.

The Chromium `158.0.8127.36` Jupyter probe opened the same prepared
4,047-atom ERα complex and reused the archived estradiol query. It showed
14 assignments for the 44-atom ligand. After selecting the distinct
observed-interface revision in the selector, the inspector showed the
evaluated query, selected the six original aromatic atoms and focused its
site 13. The request and rendered camera target were both
`[102.81333, 16.71633, 24.51950] Å`. The source coordinates and caller-owned
shape were preserved. The browser reported zero page errors and peaked at
2,377 MiB across its process tree on one CPU. The probe monitored a 3 GiB
limit. The live receipt SHA-256 is
`9d2bacd2a1591cffa45232a23fb4112bf2a204204116eb6ba6945778821f8406`.

## Site-by-site model comparison — 2026-11-25

The PharmacophoreMT panel uses the existing `Models.compare()` facade with
two explicit revisions, a confirmed common Cartesian coordinate system and the
chosen center distance tolerance. It presents 20 rows at a time for matched pairs,
unpaired reference sites or unpaired candidate sites. Pair distances are
decoded from the native quantity records for display in nanometers. The
complete native report is retained by the view and is available through
`ph.models.last_panel_comparison()` with both original revision IDs.
[User workflow](../docs/content/cookbook/viewer_addon.md#compare-two-models-site-by-site)

The display and focus actions resolve the original revision and site index
recorded in the comparison. The panel displays the model through the existing
scene facade and delegates the focus of a visible glyph to MolSysViewer.
Displaying a model recovers its projection after a glyph is removed. A later
comparison supersedes the earlier panel controls. Reopening the panel on the
same view restores the latest successful comparison.

The 64 addon, 52 native comparison and four comparison attribution cases
passed with Python 3.14.10 in `MolI_dev@3.14`, MolSysViewer `040156a1` and
MolSysMT `be9aadc06`. The small comparison has 21 pairs, a zero distance,
nonzero distances and an unpaired site on each side. Checks cover page
boundaries, exact revision focus, report custody, stale controls and a caller's
unrelated shape. Execution took 47.46 seconds on one CPU and one numerical
thread with a 3 GiB per-process address-space limit. Receptor run
`2ce0f2eb94f5404db8f65b5499d9bdb1` has event digest
`0753ecf56844f27f62189690fc235028f65a7f270243053e5f4ae0e2e16663e2`.

The `model_comparison` Jupyter scenario passed in Chromium `158.0.8127.36`
with zero page errors. It compared 21 pairs, paged to the last pair,
switched the current model selection, and focused the original candidate's
site at `[100.4, 0, 0] Å`. Both the Viewer message and the rendered camera
reported that target. The panel kept keyboard focus when switching between
the two unpaired groups and retained the caller's unrelated shape. The
browser process tree peaked at 2,242 MiB on one CPU with a monitored 3 GiB
limit. The live receipt SHA-256 is
`806da00743e95fd8c36fa5b406ee3948daafda68e2db82d906bfd74ee87358c3`.

## Filled aromatic disks — 2026-11-25

The **Fill aromatic disks** choice passes the native center, radius and
normal of each aromatic Disk to MolSysViewer's interaction-site renderer.
**Site body opacity** supplies the alpha for the selected overlay. Python
uses `ph.scene.show(model_id, fill_aromatic_disks=True, alpha=0.3)`.
The default outline keeps the original display available on older hosts.
An aromatic Sphere remains spherical. A Disk without an aromatic feature
uses its oriented outline. [User workflow](../docs/content/cookbook/viewer_addon.md)

The linked project records the actual outline or filled profile and digest
of the Viewer shape. Reopening verifies the shape operation for the
recorded profile and then adopts the exact saved handle. Native model JSON
retains the original scientific geometry and features.
[Viewer renderer correction](https://git.uibcdf.org/MolI/molsysviewer/issues/361)

All 63 addon tests passed in `MolI_dev@3.14` with MolSysViewer
`040156a1dfc6bbf20a76fa5d304d71b478db4a1b` and MolSysMT `be9aadc06` in
37.56 seconds on one CPU and one numerical thread. The checks cover
exact orientations and physical units, panel/Python parity, refusal of an
invalid style before replacing the overlay, and session reopen for both
styles. A manifest that claims the other disk profile is refused.
Receptor run `2caa3909b46e4301befc7f730e4ee219` has event digest
`869b76ce2a940fd34bba49806128efd1f7649c31ab295576e88daad32cc98b91`.
The three focused wire and session controls also passed with the earlier
local Viewer checkout `2a58c31d`.

The `empty_canvas` Jupyter probe with `PHMT_BROWSER_FILLED_DISKS=1`
passed in Chromium `158.0.8127.36` with MolSysViewer `040156a1`. It drew an
outline and a filled disk with the same face-on camera and opacity of 0.3.
The center patch changed from background RGB `(252, 251, 249)` to disk
RGB `(243, 230, 179)`. The model bytes and a caller-owned shape were
verified in the same browser session. The run reported zero page errors
and peaked at 2,177 MiB across the monitored process tree on one CPU.
The live receipt SHA-256 is
`224b740375447a15dd516559ab228b03b1292160d711042995c79c17e9e8da04`.

The host focuses a filled disk on its center. A 15 Å radius disk received a
6 Å framing radius in the native camera message. Use the outline for a
full-extent focus while the provider corrects the filled glyph bound.
[MolSysViewer #371](https://git.uibcdf.org/MolI/molsysviewer/issues/371)

## Focus a site — 2026-11-25

Select an overlay and enter a zero-based site index in **Models and overlays**.
**Focus site** and `ph.scene.focus_site(overlay_id, site_index)` delegate to the
same native Viewer shape operation. The facade resolves the currently owned
primary glyph, including a renamed glyph. A hidden or removed primary glyph
cannot receive focus. A remaining direction marker or a caller's replacement
with the same tag leaves the camera alone.
[User workflow](../docs/content/cookbook/viewer_addon.md)

The addon source suite passed all 61 cases with MolSysViewer
`6819fc33cf9c3bff660cfc3769b187c9a2f45e16` and MolSysMT `be9aadc06`
in `MolI_dev@3.14`. The test covers both entry points, visibility, a renamed
glyph, tag reuse and preservation of the model and caller's shape. The
provider source was selected through a temporary import path in the existing
Conda environment. All 61 cases ran in 38.71 seconds on one CPU and one
numerical thread. The only reported warning was the existing legacy H5MSM
demo warning. Receptor run `516a4c3a3003471db72fbd587a9f6808` has event
digest `d6bb14a379a7ce210dbd481d81d006e6be93b864db0a6e0c1b73633a27fb5eec`.
[Viewer focus fix](https://git.uibcdf.org/MolI/molsysviewer/issues/365)

The live Jupyter `empty_canvas` scenario in Chromium `158.0.8127.36` passed
three controls with zero page errors. Clicking **Focus site** on an authored
ring moved the rendered camera target to `[2, 4, 6] Å`. Hiding the site
produced the local instruction to show it before focusing. The original
camera preservation, remount and popup checks also passed. The browser
process tree peaked at 2,642 MiB with one CPU and a 3 GiB monitored limit.
The successful probe used a short temporary path for the Chromium socket.
The live receipt SHA-256 is
`6e6d3fb1e48d12207d279c28775078fb9740bf7c96ce86d2790b0f95544ab0fe`.

A direct wire check under the pm/fs unit policy verified the sphere and ring
centers `[10, 20, 30]` and `[20, 30, 40] Å` with framing radii `7` and
`8.24 Å`. The native duration was 249 ms for a 250 ms request under the fs
policy. A separate Viewer-only control reproduced 250 ms under ps and 249 ms
under fs. [MolSysViewer #370](https://git.uibcdf.org/MolI/molsysviewer/issues/370)

## Qt WebGL and panel receiving — 2026-11-25

Qt 6.11.2 in `MolI_dev@3.14` can create a WebGL 2 context under
authenticated Xvfb on this workstation. The tested diagnostic uses `xcb`,
ANGLE's Vulkan backend and the Vulkan SwiftShader ICD supplied by the local
Chrome installation. The minimal Qt window read back the expected RGBA
pixel `[64, 128, 191, 255]` and identified the SwiftShader renderer. The
same display lacked GLX, so the standard `--use-angle=swiftshader` trial
did not create the context here. MolSysViewer already uses that standard
trial in its [experimental Qt diagnostics](https://git.uibcdf.org/MolI/molsysviewer/src/commit/2a58c31d1eb6a190401d6b77f86d6e738992526e/.github/workflows/CI_qt_experimental.yaml).

The successful software profile used these settings with an isolated
`DISPLAY` and `XAUTHORITY` and the declared numerical thread limits.

```bash
export QT_QPA_PLATFORM=xcb
export VK_DRIVER_FILES=/opt/google/chrome/vk_swiftshader_icd.json
export QTWEBENGINE_CHROMIUM_FLAGS='--use-gl=angle --use-angle=vulkan --disable-gpu-compositing --enable-unsafe-swiftshader --ignore-gpu-blocklist'
```

This uses the installed Chrome ICD as a diagnostic dependency. It qualifies
the software context on the tested host. Native-GPU and published Qt package
qualification retain their own evidence requirements.

The rendered `viewer_addon_qt_probe.py` journey passed with PharmacophoreMT
`1d84582`, MolSysViewer `2a58c31d` and MolSysMT `be9aadc06`. It waits for
the parent scene and its controls to finish drawing before selecting the
addon. The panel replayed the retained H5MSM recipe and opened an independent
native result window. Clicking the middle value of `[1, 0, 1]` selected
index 1, and the visible chart confirmed `Structure 2 of 3`, `index 1` and
coverage 0. The source stayed at index 2 with its caller-owned sphere.
The child closed independently. Both windows were captured after the child
displayed the selected frame. The run took 55 seconds and peaked at
1,876 MiB in the monitored process family. It used two allowed logical CPUs
for WebEngine, one numerical thread and a monitored 3 GiB family limit.

With early selection during initial rendering, an independent minimal Echo
addon reproduced the panel lifetime defect. Qt delivered the action to the
native channel while the frontend still displayed the button and the Python
registry had no active panel. The owner has both the failing trace and the
passing settled-scene sequence. [MolSysViewer #369](https://git.uibcdf.org/MolI/molsysviewer/issues/369)

MolSysViewer corrected the mount ownership race in `6819fc33`. Its team
received both Echo timings and repeated the live PharmacophoreMT probe at
`3da4e33` under the explicit Vulkan/SwiftShader profile. The host now
documents both software WebGL profiles and a pixel preflight for addon
authors. [Provider receiving](https://git.uibcdf.org/MolI/molsysviewer/issues/369) ·
[Addon validation guide](https://git.uibcdf.org/MolI/molsysviewer/src/commit/6819fc33cf9c3bff660cfc3769b187c9a2f45e16/docs/content/developer/addon_validation.md)

## Recoverable screening — 2026-11-25

**Reopen a prepared run** attaches the exact existing directory to a fresh
view and reconnects the panel to its persisted progress. The local worker
requires explicit opt-in and a fresh plan review. **Inspect saved progress**
selects the resulting saved-run attachment for paging by exact work key.

**Export confirmed results** and `ph.screening.export_prepared()` open the
same verified native reader used for inspection. The worker lease guards
the reader for the duration of the export. Native JSONL retains complete
confirmed outcomes and failure diagnostics. CSV retains identifiers,
status and scores. The native receipt identifies the run and output bytes
and preserves the pending count for partial exports. The panel offers that
receipt as a JSON download.
[User workflow](../docs/content/cookbook/viewer_addon.md#screen-a-local-prepared-library)

The selected source suite passed 262 cases against MolSysViewer `2a58c31d`
and MolSysMT `be9aadc06`. It verified that a closed reader can be reopened
for export and returns the same CSV hash as the direct native exporter. It
also refused a second worker, rejected export while the writer held its lease,
and left the requested destination absent. Reopening from the panel defaults
to inspection, with local execution available by explicit opt-in. Peak test
process RSS was 577 MiB on one CPU and one numerical thread with a 3 GiB
address-space cap. The Dialanine demo emitted its existing H5MSM warning.

The `recoverable_screening` scenario passed in Chromium 158.0.8127.36 with
zero page errors. It used four prepared propane occurrences under one source
key with exact work and occurrence identities. After the initial two
confirmations, the scenario started the worker again and used the Stop button
before the next confirmation. The 32,363-byte partial export contained one
match and one native source failure for a missing frame. Its receipt recorded
two pending items, whose exact identities were visible in the saved-work page.
The fresh view reopened the directory with the same run ID, query hash and
manifest hash. Resumption ended with two matches, one valid zero-score
negative and one retained failure. The native reader reported four attempts
for four confirmations. The 95,436-byte final export matched the direct
native JSONL export byte for byte and contained the unchanged first two
outcomes. Peak aggregate browser-family RSS was 2,257 MiB with a monitored
3 GiB family limit. The worker peaked at 405 MiB RSS with one CPU, one numerical
thread, 2 GiB address space, 60 CPU seconds, 180 wall seconds and 128 MiB per file.

The [November 28 probe](pending_proposals/qualify_public_library_workflow.md#live-recoverable-screening--2026-11-28)
also exercised the inline launch refusal, ranking with the saved criterion and
opening the selected original pose in an independent view after recovery.

An offline wheel verified both addon import orders and all 246 declared
resources. A fresh installed process opened the completed directory after
relocation with local execution disabled, paged the original failure and
exported the four outcomes with the same bytes and native configuration.
Peak process RSS was 283 MiB on one allowed CPU with a 3 GiB address-space
cap. The wheel used the archive fallback version `1+unknown` and the local
provider environment. [Candidate qualification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md)

## Existing ERα complex — 2026-11-25

The prepared ERα/estradiol control reuses the fixed archived molecular system
and its stored interactions from [the receptor workflow](prepared_receptor_workflow.md).
The uncompressed input SHA-256 is
`a42ef9868578ba16c62d52a1267d24160b973dca0d50dbc804ca46b6b2fe316a`.
The observed interface supplies an external six-site overlay. The native
ligand builder recognizes 14 sites from the 44 EST atoms in the 4,047-atom
complex. The placed-pose control returns a fit of 1.0 with 14 assignments.

A variant can have a distinct name. Opening a file whose native JSON matches
an export in the same view reuses that revision and its managed geometry.
The panel accepts native model, project query and recipe JSON up to 4 MiB.
The native ligand query from this control includes approximately 1.4 MiB of
JSON with provenance. The panel can retain the native evidence, registered
model ID and native query hash through `ph.screening.last_panel_evaluation()`.
When the evaluation captures H5MSM, its receipt includes the portable source
recipe. Selecting a different revision after review requires another review.
[User workflow](../docs/content/cookbook/viewer_addon.md)

The selected source suite passed 262 cases, including exact reopening on
both export routes, query and frame review invalidation, and retry after a
render failure without losing the native result. It emitted the existing
legacy H5MSM warning from the Dialanine demo. Peak process RSS was 577 MiB
on one allowed CPU and one numerical thread with a 3 GiB address-space cap.

The `eralpha_complex` browser scenario passed in Chromium 158.0.8127.36
against MolSysViewer `2a58c31d` and MolSysMT `be9aadc06`. It opened the
observed interface, placed a site at the EST selection center and checked
the displayed Disk normal against the native query. The placed report's 14
assignments matched the direct evaluator. Reopening the 1,902,346-byte
variant twice preserved its revision and glyph tags, the molecule's
coordinate hash, frame and caller-owned sphere. Replaying the downloaded
recipe while the variant was selected used the captured H5MSM and the
original query. The browser reported zero page errors. Aggregate peak RSS was
2,703 MiB with one allowed CPU, one numerical thread and a monitored 3 GiB
process-family limit.

An offline wheel verified both import orders and all 246 declared resources.
An isolated process exercised the scientific core with the optional Viewer
unavailable. A fresh installed addon reopened the browser's variant twice
with stable geometry and replayed the original 44-atom pose from its captured
source with 14 assignments and a fit of 1.0. The local wheel used the archive
fallback version `1+unknown` and the existing provider environment, which
reports optional `beartype` checks as disabled. Peak process RSS was 407 MiB.
The [full qualification report](pending_bugs/full_ci_routes_and_skipped_push_recovery.md)
tracks candidate-level evidence.

### ERα recheck on the state-projection provider

On 2026-11-26, the full `eralpha_complex` browser scenario passed on
Viewer `44893ded` and MolSysMT `be9aadc06`. The external overlay,
EST-anchored site and native disk normal were preserved. A placed
evaluation gave a fit of 1.0 with all 14 assignments matching the
direct native call. The panel reopened the 1,902,346-byte variant twice
with stable revision and glyph identities, and replayed the original
recipe against its captured source. Chromium 158.0.8127.36 reported no
page errors. Peak aggregate RSS was 2,780 MiB on one allowed CPU and one
numerical thread with a monitored 3 GiB process-family stop threshold.
The browser receipt SHA-256 is
`8bc4acdf522400642dccb15b083ee9cbb887a57d564b038fab62b59351461bb4`.

## Empty canvas — 2026-11-25

The `empty_canvas` browser scenario opens a native two-sphere model on a
view without a molecular system and adds an oriented aromatic Disk by
coordinates in angstroms. Canvas captures with the panel closed show both
imported spheres, the new disk and an unrelated caller-owned sphere.
The authored site retains its center and normal, and adding it preserves
the deliberately chosen camera position and target. A remount restores the
model and overlay lists and preserves the hidden disk. Removing the disk
overlay keeps both model revisions available.

The panel-only popup redrew the same authored disk. The canvas popup removed
its overlay from the shared scene and retained the imported geometry and
the caller-owned sphere. Chromium 158.0.8127.36 reported zero page errors.
Aggregate peak RSS was 2,521 MiB on one allowed CPU and one numerical thread
with a monitored 3 GiB process-family limit.

### Recheck on the state-projection provider

On 2026-11-26, the full empty-canvas journey passed with Viewer
`44893ded` and MolSysMT `be9aadc06`. An initial attempt observed an
intermediate focus target. The probe now allows up to 16 seconds for the
same 0.01 Å tolerance. The repeat returned exactly `[2, 4, 6]` and
passed the hidden-site, remount and two-popup controls with zero page
errors in Chromium 158.0.8127.36. The browser receipt SHA-256 is
`ace24fb59f67f7447f00a1bf75ceca5d8808921034c8cc2a81bc153910cb7dc7`.
Peak aggregate RSS was 2,474 MiB with one allowed CPU, one numerical
thread, low CPU and I/O priority and a monitored 3 GiB process-family
stop threshold.

## Portable trajectory scores — 2026-11-25

`ph.screening.score_frames()` computes detached checked pose coverage and
native evidence on an explicit molecular system or the loaded source. The
selection resolves once in the declared structure. The live plot and portable
recipe share the same native evaluation. The portable recipe verifies
the query and complete H5MSM source before replay and retains the
verified source SHA-256 in the score report and chart context.

`ph.scene.prepare_frame_scores()` hands the retained report and structures
to the public independent presentation service. The child owns the score
card, structure-change events and molecular scene. A complete scored series opens a chart
that shows the selected structure in the child view. Incomplete series retain
diagnostics for each structure. Opening the child and navigating its
structures reuse the result. The Viewer scene uses reference-state
chemistry, including when the native evaluation selected another state.
[User workflow](../docs/content/cookbook/viewer_addon.md#replay-an-exact-trajectory-analysis)

The selected source suite passed 260 cases with MolSysViewer `2a58c31d`
and MolSysMT `be9aadc06`. The controls cover detached frame scoring,
capture in a nonzero selection frame, relocation, independent presentation
without reevaluation and a failed frame retained without a numerical score.
The Dialanine demo emits its existing legacy H5MSM warning. Peak process
RSS was 577 MiB on one allowed CPU and one numerical thread, with a 3 GiB
address-space cap.

The live Jupyter controls passed in Chromium 158 with zero page errors.
Reopening the moved H5MSM in an independent result window retained scores
`[1, 0, 1]`. Clicking the zero selected child frame 1 while the parent
remained at frame 2. The same run rendered glyphs from the panel-only
popup and cleared them from the canvas popup while retaining the caller's
sphere. The separate live trajectory control also passed its card movement,
frame seek, remount, and clear steps. Peak aggregate browser-family RSS was
2,682 MiB for the combined run and 2,152 MiB for the live control. Each used
one CPU and a monitored 3 GiB family limit.

The Qt 6.11.2 ownership probe replayed the browser-authored trajectory,
created a native result with a separate Qt channel, held parent frame 2
while moving the child to frame 1, and released the child independently.
Peak process RSS was 525 MiB on one CPU. The initial isolated Xvfb run lacked
GLX, and the offscreen software run failed to initialize Mol* WebGL. The later
[Vulkan software receiving](#qt-webgl-and-panel-receiving--2026-11-25)
exercises the rendered trajectory on the same host.
The [Qt probe](../devtools/viewer_addon_qt_probe.py) retains the rendered
journey and the separate ownership mode.

An offline wheel verified addon discovery and all 246 declared resources.
A fresh installed process replayed the browser-authored recipe with the
relocated trajectory, then prepared and closed its independent view. Peak
process RSS was 312 MiB. Full candidate qualification remains under the
[exact-head recovery report](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

## Source capture and panel replay — 2026-11-25

**Replay a recipe** receives either supported JSON profile and verifies the
referenced assets on the Python host. The panel shows verified, missing
and changed files and accepts relocated copies. Saved work, ranking,
comparison and pose results use their native reports. Independent pose
presentation and adding a model to the receiving scene are explicit actions.

For reviewed modeling, placed evaluation and rigid or conformer fitting,
the optional H5MSM path captures the current synchronized molecular system
with its original atom and structure axes, chemistry and named analyses.
The operation runs on a reloaded copy before publishing the new snapshot.
The `pharmacophoremt.viewer-source-recipe@1` document records the resolved
options, file identity and native query, when used. Replay verifies and
reads a private copy of the snapshot and calls the existing addon API with
the explicit molecular system. Model placement uses captured coordinates.
The native H5MSM provider owns the supported domain round trips.

The interactive route uses bounded JSON, run and snapshot sizes, a 4,096-atom
and 32-structure source limit, and the reviewed search profiles. Python supports
larger source files within the same operation profiles. Score plots remain
bound to the loaded structures.
[User workflow](../docs/content/cookbook/viewer_addon.md#capture-the-exact-molecular-source)

The selected source suite passed 259 cases with MolSysViewer `2a58c31d`
and MolSysMT `be9aadc06`. Controls include an original selection and fitted
coordinates, retained named complex observations, consensus, an occupied
output path and cleanup after a failed capture. Replay also checked an
explicit model insertion, a saved comparison and an independent pose.
Peak process RSS was 566 MiB on one allowed CPU and one numerical thread,
with a 3 GiB address-space cap.

The live `source_recipe` and `saved_work_pages` scenarios passed in
Chromium 158 with zero page errors. The first captured a reviewed ligand
build, diagnosed the missing snapshot after relocation, replayed the exact
file and added the replayed model explicitly. The second reopened a moved
saved run and retained its zero score and pending coverage. Peak browser-family
RSS was 2,175 MiB and 2,178 MiB respectively, with one allowed CPU and a
monitored 3 GiB family limit.

An offline wheel verified addon discovery and all 246 declared resources.
A fresh installed process replayed both browser-authored JSON profiles
with relocated files and retained the saved ranking zero. Peak process
RSS was 312 MiB. Full candidate qualification remains under the
[exact-head recovery report](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

## Portable saved operation recipes — 2026-11-25

`ph.recipes` captures a saved operation and its result from the same open
verified reader. The JSON format `pharmacophoremt.viewer-recipe@1` records
the operation, its complete options, and file names, SHA-256, byte counts,
native run IDs and query SHA-256 values for the referenced runs. A comparison
includes the entire labelled cohort, both explicit mappings, optional causes
and metadata, and metric settings. A pose includes the prepared request and
selected input receipt and can record the original/fitted choice.

The panel offers downloads for saved work results and paired comparisons.
An inspected item with unavailable geometry can still export its exact
scalar evidence. Chooser changes clear stale downloads. A receiving Python
workspace verifies the full original identities before replay, allows
explicit relocated paths and returns unresolved asset diagnostics for
invalid inputs. Replay returns detached evidence. Use the owning addon
operations to attach runs, view replayed geometry or launch authorized work.

The panel also offers **Copy Python recipe** for reviewed operations on
the molecular view. Evaluation and fit snippets embed the native query
JSON so their query survives a new workspace or revision changes. Replay
currently expects the original molecular source to be loaded separately.
[User workflow](../docs/content/cookbook/viewer_addon.md#download-and-replay-a-saved-operation)

The selected source suite passed 258 cases against MolSysViewer `2a58c31d`
and MolSysMT `be9aadc06`. The controls replayed a reviewed evaluation in a
fresh view, reopened a renamed exact run and a relocated prepared directory,
and refused a same-size changed database, swapped comparison arm, unsafe
relative name and changed prepared snapshot. Peak process RSS was 565 MiB
with one allowed CPU, one numerical thread and a 3 GiB address-space cap.

The live `saved_work_pages`, `saved_run_comparison` and `ranked_saved_pose`
scenarios passed through Jupyter in Chromium 158 with zero page errors.
Downloads preserved a ranked zero, a selected scalar item, the paired AUC
delta and the exact fitted pose choice. The ranking and comparison recipes
replayed in separate workspaces. The aggregate browser-family RSS peaked
at 2,170 MiB, 2,089 MiB and 2,507 MiB respectively, with one allowed CPU
and a monitored 3 GiB family limit.

An offline wheel verified discovery and all 246 declared resources. A
fresh installed process replayed the ranking and exact fitted coordinates
after relocating the prepared run. The downloaded pose recipe also opened
in the installed addon using the relocated directory. Peak process RSS
was 310 MiB. Full candidate qualification remains in the
[exact-head recovery report](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

## Ranking and exact saved poses — 2026-11-25

`rank_saved_work()` delegates to the saved run reader with the selected
versioned criterion. The panel shows up to 20 observed results and reports
scored, failed and pending counts. Confirmed zero scores remain in the
ranking, and ties follow manifest order. The selected work and occurrence
identities lead back to the original native outcome and attempts.

New local prepared requests keep a nonce and bind their original ordered
input SHA-256 values to the native run ID. `read_pose_input()` verifies
the captured H5MSM bytes and returns a detached molecular input with its
work identity and file receipt. The addon verifies native run and work
membership, reads the exact saved query, and uses the recorded atom/frame
indices and alignment coordinates. Placed and rigid original poses and
retained rigid fits can open in independent host presentations. Version 1
local requests still resume and rank. Scalar evidence remains readable
for standalone databases and when an input snapshot is missing or changed.
[User workflow](../docs/content/cookbook/viewer_addon.md#rank-observed-scores-and-open-a-saved-pose)

The host version used in this run projected reference-state chemistry.
The addon kept the detached pose and its evaluated state available in
Python and rejected a presentation when the displayed chemistry differed.
[Current pose projection](#display-an-evaluated-chemical-state)

The selected source suite passed 257 cases with MolSysViewer `2a58c31d`
and MolSysMT `be9aadc06`. The controls covered placed and fitted poses,
native ranking and ties, older local requests, missing and altered input
bytes, a rewritten input manifest, and alternate chemical-state refusal.
Execution used one allowed CPU and one numerical thread. Peak process RSS
was 564 MiB under a 3 GiB address-space cap.

The live `ranked_saved_pose` and `saved_work_pages` scenarios passed in
Chromium 158 with zero page errors. The first selected the second of two
tied scores and showed the exact saved fit and query in a new notebook
canvas. The source view retained its independent marker. The other
verified confirmed zeros, failures, pending work, and bidirectional pages.
Peak browser-family RSS was 2,393 MiB and 2,179 MiB respectively with one
allowed CPU and a monitored 3 GiB family limit.

An offline wheel verified addon discovery and all 246 declared resources.
A fresh installed process reopened a relocated copy of the closed rigid run,
ranked both occurrences and recovered the exact original and fitted
coordinates of the second. Peak process RSS was 310 MiB. Full candidate
qualification remains under the [exact-head recovery report](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).

## Saved work pages in the addon — 2026-11-25

The Python facade and panel browse native work in original manifest order.
The panel receives up to 20 mappings per page and applies the native saved
status and exact source key filters. Selection uses the original work key
and returns the native outcome and attempts. A valid zero is displayed with
its score method. A failed item retains its diagnostic, and a staged item
remains pending without exposing its unpublished outcome.

Browsing, inspection and paired comparison use the same closed-run reader
and verify a project-bound attachment against its original run checksum.
The panel admits native result files up to 8 MiB. The visible page limits
retained rows. The full native file is verified on each open.
[User workflow](../docs/content/cookbook/viewer_addon.md#browse-saved-screening-work)

The selected source suite passed 226 cases with MolSysViewer `2a58c31d`
and MolSysMT `be9aadc06`. The browsing control verified page boundaries,
intersecting literal source and status filters, a confirmed zero, a failed
item, a staged pending item and unchanged database bytes. Checks used
one allowed CPU and one numerical thread. Peak process RSS was 564 MiB
under a 3 GiB address-space cap.

The live `PHMT_BROWSER_SCENARIO=saved_work_pages` run passed in Chromium
158 with zero page errors. The panel navigated a 23-work-item run in
both directions, inspected a pending item on page two, and intersected
source and status filters to inspect the confirmed zero and the failed
outcome. Peak browser-family RSS was 2,177 MiB on one allowed CPU with
a monitored 3 GiB family limit.

An offline wheel verified all 246 declared resources and addon discovery.
A fresh installed process reopened a linked project and read its pending
work page and original work detail. Peak process RSS was 347 MiB.

## Managed query overlays after reopening — 2026-11-25

The optional v3 binding records the exact native query file checksum and
the tag, site index, projection profile and fingerprint of each shape.
Saving verifies the registered model against the native query and reads
the exact archived session through MolSysViewer before writing the manifest.
Reopening checks the full set of drawable sites and the attributed scene
records before attaching their live handles. The add-on retains archived
visibility and leaves other geometry in the same scene. The existing v1
and v2 profiles still open. The panel and Python can set visibility for
one entire site projection or remove the selected overlay.
[User workflow](../docs/content/cookbook/viewer_addon.md#reopen-with-a-saved-molecular-scene)

The selected source suite passed 170 cases against MolSysViewer `2a58c31d`
and MolSysMT `be9aadc06`. The regression verified a renamed and hidden
direction marker, an oriented disk, two independently registered models
and an unrelated Viewer marker. It rejected a different query, a stale
archive and a changed shape fingerprint. It exercised site visibility and
removal from the restored panel. Execution used one allowed CPU and one
numerical thread with a 3 GiB address-space cap. Peak process RSS was 562 MiB.

The live `PHMT_BROWSER_SCENARIO=workspace_bound_overlay` run passed in
Chromium 158 with zero page errors. The panel saved the binding, opened
a relocated exact session, and hid one site, hid and showed the overlay,
then removed it from the new view. The source shapes and unrelated
marker remained. Peak browser-family RSS was 2,374 MiB with one allowed
CPU and a monitored 3 GiB family limit.

An offline wheel verified all 246 declared resources. A separate installed
process rebound the original glyph and controlled its visibility and
removal, keeping the unrelated marker. Peak process RSS was 347 MiB.

An independent Viewer control found a tenfold sphere focus error and a
ring focus fallback to scene center. The [focus workflow](#focus-a-site--2026-11-25)
receives the repair. Direct canvas placement still depends on the Viewer
gesture and picking contract.
[MolSysViewer #365](https://git.uibcdf.org/MolI/molsysviewer/issues/365) ·
[MolSysViewer #366](https://git.uibcdf.org/MolI/molsysviewer/issues/366)

## Linked session projects — 2026-11-25

The project writer emits v2 when the caller supplies a native `.msv`
archive. The reference stores its name, byte size, SHA-256 and the author's
query-overlay choice. The v1 format and Python attachment API retain their
existing behavior. The panel uses the public host presentation service
and Python returns a separate View with the project attached. The add-on
verifies all required files, then hands a private exact copy of the archive
to the native Viewer loader. A missing or changed archive retains enough
reference information for retry with an exact relocated copy. The native
loader validates its own session content. The original view is preserved.
On the panel route the archive and its declared expanded content each
have a 32 MiB size limit. Python accepts caller-defined limits.

Archived query graphics stay in the Viewer scene when the author declares
they are present. The add-on draws one managed overlay in the other
profile. Associating individual archived shapes with the native model
remains a separate increment.
[User workflow](../docs/content/cookbook/viewer_addon.md#reopen-with-a-saved-molecular-scene)

The selected source suite passed 169 cases with MolSysViewer `2a58c31d`
and MolSysMT `be9aadc06`. The new control distinguished missing, changed
and over-limit sessions, reopened an exact relocated copy, and verified
the archived scene and unchanged source view through Python and the panel.
Unmounting released an unpresented child. Checks ran in `MolI_dev@3.14`
on one allowed CPU with one numerical thread. Peak process RSS was 563 MiB
under a 3 GiB address-space cap.

The live Jupyter scenario `PHMT_BROWSER_SCENARIO=workspace_linked_session`
passed in Chromium 158 with zero page errors. The panel saved the link,
diagnosed an absent archive and opened the exact relocated copy below
the source output. The source and receiver retained the same three
shape tags, and the receiver held the verified project and its saved run.
Peak browser-family RSS was 2,202 MiB on one allowed CPU with a monitored
3 GiB family limit.

An offline wheel verified all 246 declared resources and addon discovery.
Separate installed Python processes saved the linked project, detected a
missing archive, and opened the exact relocated copy in a new view. Peak
process RSS was 346 MiB on one allowed CPU.

## Session and project reopening — 2026-11-25

MolSysViewer writes and reloads the experimental `.msv` molecular session.
PharmacophoreMT reopens the existing native project against the new view.
When the session already carries the query graphics, the panel's
**Scene already contains the query overlay** control forwards `show=False`
to the same project API used from Python. The native model and run become
available in the addon while the restored graphics stay in the Viewer
scene. A separate session captured without the query graphics receives a
single managed overlay on ordinary reopen. The project manifest remains
v1 and tracks its two scientific files. The session is opened separately.
[User workflow](../docs/content/cookbook/viewer_addon.md#reopen-with-a-saved-molecular-scene)

The source suite passed 168 cases with MolSysViewer `2a58c31d` and
MolSysMT `be9aadc06`. A two-frame native session restored coordinates,
the second frame, a saved camera, active and persistent selections, the
query projection and an unrelated marker. Opening the exact project
twice preserved the complete exported scene and returned the same model
and run attachment. A session saved without the query received one
managed projection, which could be removed independently. Tests ran in
`MolI_dev@3.14` with one CPU and one numerical thread under a 3 GiB
address-space cap. Peak process RSS was 561 MiB.

The live Jupyter scenario `PHMT_BROWSER_SCENARIO=workspace_session`
passed in Chromium 158 with zero page errors. It used native asynchronous
capture and opened the project from the mounted receiver's Add-ons panel.
The receiver kept the second frame, the acknowledged live camera, the
named selection and the three original shapes. The project selected the
query and attached the run with its one confirmed outcome. The active
selection was restored in Python and cleared at widget mount before
any project action. The project preserved the mounted scene.
[MolSysViewer #364](https://git.uibcdf.org/MolI/molsysviewer/issues/364)
Peak browser-family RSS was 2,207 MiB with one allowed CPU and a monitored
3 GiB family limit.

An offline wheel verified all 246 declared resources and the addon entry
point. Separate installed processes wrote and reopened the scene and
project. Reopening through the Python facade and the panel action kept the
entire saved scene and one copy of its graphics. Peak process RSS was
348 MiB on one allowed CPU under a 3 GiB address-space cap.

## Exact native project reopening — 2026-11-25

The v1 project records the native query JSON and its closed public-format
results database. It uses file names, byte sizes, SHA-256 digests and the
native run identifier. The public run reader verifies stored evidence and
supplies the original query hash. The panel and Python reopen both assets
only after matching the manifest and native binding. Both asset locations
can be supplied explicitly to recover a moved project. Missing and changed
files produce separate remediation messages. The operation preserves the
displayed molecular system and unrelated shapes. Repeated reopening keeps
the same overlay and project attachment. Comparing a project-bound run
rechecks its exact database bytes, even when its native configuration is
unchanged. This increment initially limited query JSON to 1 MiB and results
to 8 MiB. Python can use larger files. The manifest covers one query and one
run.
[User workflow](../docs/content/cookbook/viewer_addon.md#save-and-reopen-a-screening-project)

The selected source suite passed 167 cases against MolSysViewer `2a58c31d`
and MolSysMT `be9aadc06`. The new control opened a project in a fresh
view, exercised size limits and rejected invalid file references. It
restored exact relocated copies without duplicating overlays and refused
a later native-valid database edit even though its configuration still
matched. The checks used `MolI_dev@3.14`, one allowed CPU, one numerical
thread and a 3 GiB address-space cap. Peak process RSS was 561 MiB.

The live `PHMT_BROWSER_SCENARIO=workspace_project` Jupyter run verified
both cases in Chromium 158. A missing query and changed database produced
separate diagnostics without attaching either asset. Supplying exact
copies at new paths selected the query and showed the original progress
with one confirmed non-match. There were zero page errors. Peak aggregate
family RSS was 2,176 MiB on one allowed CPU with a monitored 3 GiB RSS limit.
The fixture opens the shared card through the public Viewer
`set_panel_mode("addons")` route. The older `"workbench"` examples failed
argument digestion during qualification.
[MolSysViewer #363](https://git.uibcdf.org/MolI/molsysviewer/issues/363)

An offline wheel verified all 246 declared resources and the addon entry
point. Separate installed Python processes saved and reopened the project,
then recovered from a missing query by using an exact copy at a new path.
Peak process RSS was 284 MiB under a 3 GiB address-space cap on one allowed CPU.

## Linked frame scores in the addon — 2026-11-24

The panel under Add-ons and the Python facade review one atom selection in a
prepared structure and retain its resolved atom indices for every structure.
The adapter delegates checked placement to `PoseEvaluator` and coverage
extraction to `get_screening_score`. The panel limits the job to 2–32 structures,
256 displayed atoms, 64 candidate atoms and 64 query sites. The native
MolSysViewer chart receives complete finite series and records the query
digest, selection, chemical state and score method as observations when
supported. Its public `on_frame_change` callback refreshes the existing pose summary.
The panel observer is released on unmount and the retained session evidence
is available when the panel reopens. Any unscored structure blocks the chart
while keeping its native failure stage and reason available in the panel and
Python report. The report is marked historical when the view source changes.
`clear_frame_scores()` removes the addon's own card and report.
[User workflow](../docs/content/cookbook/viewer_addon.md#explore-frame-scores-in-a-floating-plot)

The selected source suite passed 173 cases. The new control verified the
complete series `[1, 0, 1]`, a full-coverage pose with an exclusion clash,
navigation through retained results and a failed series `[1, null, 1]`.
It also exercised panel teardown and remount, historical evidence after
source replacement and independent card ownership. The tests ran in
`MolI_dev@3.14` on one allowed CPU with one numerical thread and a 3 GiB
address-space cap. Peak process RSS was 561 MiB. The provider checkouts
were MolSysViewer `2a58c31d` and MolSysMT `be9aadc06`.

The live Jupyter scenario `PHMT_BROWSER_SCENARIO=linked_frame_scores` ran
in Chromium 158. The operator docked the panel, moved the chart beside it,
clicked the middle sample and saw the zero-coverage report and missing
essential site in the mounted panel. The report was restored on remount and
clearing removed the card. Chromium reported zero page errors, with a peak
aggregate browser-family RSS of 2,146 MiB on one allowed CPU. An offline wheel
verified all 246 declared resources, discovered the addon after a Viewer-first
import and created and cleared the same three-frame plot. The cold wheel
check peaked at 319 MiB RSS on one allowed CPU with a 3 GiB address-space cap.

## Prepared cohort validation and frame plots — 2026-11-24

The PharmacophoreMT panel reviews complete, distinct ligand selections from
the displayed system. MolSysMT extracts one structure of each ligand without
preparing or aligning molecules. The view-scoped Python adapter calls the
public `RetrospectiveValidator` and `LeaveOneOutValidator` and returns the
native reports. The panel uses placed evaluation and records failures in the
retrospective route. Its leave-one-out route uses aligned clique consensus
and the native first-hypothesis convention. The latest successful report
and resolved inputs stay available through `validation.last_panel_report()`.
Retrospective cohorts admit up to eight ligands and leave-one-out three to
five. The panel uses the reference chemical state and limits the source to
256 atoms and 64 structures and each selection to 64 atoms. The Python API accepts
independent prepared molecules and explicit native tools for broader workflows.
[User workflow](../docs/content/cookbook/viewer_addon.md#validate-a-prepared-cohort)

The selected source suite passed 230 cases. The adapter control matched the
native retrospective scores and AUC, recovered a valid zero-score decoy,
refused a mismatched reviewed model and verified all three held-out rounds.
The suite ran in `MolI_dev@3.14` with one allowed CPU, one numerical thread
and a 3 GiB address-space cap. Maximum process RSS was 561 MiB.

The [structure score recipe](../docs/content/cookbook/viewer_addon.md#explore-frame-scores-in-a-floating-plot)
passes native scores to MolSysViewer's public trajectory card. Plot samples
have the loaded structure axis. Independent molecules and validation rounds
retain their own result identities. See the
[interactive plot plan](viewer_addon_redesign_plan.md#interactive-result-plots).

The live Jupyter scenario `PHMT_BROWSER_SCENARIO=cohort_validation` passed
all three controls in Chromium 158. The native retrospective evaluated four
ligands with AUC 1 and a zero-score decoy. Leave-one-out retrieved three of
three held-out ligands and retained the native rounds. The floating card drew
coverage scores `[1,0,1]`. Clicking the middle sample changed the authority
frame to index 1 and delivered index 1 through the public frame-change
callback. There were zero page errors. Browser-family RSS peaked at 2,210 MiB
under a monitored 3 GiB threshold on one allowed CPU. A disposable offline
wheel included all 246 declared resources and reproduced the native cohort
results in a cold installed addon.

## Paired saved-run comparison — 2026-11-24

The PharmacophoreMT panel under Add-ons can compare two attached closed runs.
The caller supplies an independently labelled original cohort, explicit
work mappings and one common score criterion. The panel shows full coverage
for each arm and paired metrics with a comparison-minus-baseline difference.
The Python facade, `screening.compare_saved`, calls the public native
`compare_screening_runs` and returns its complete detached report. It verifies
the saved identities when reopening and closes both readers after the call.
Panel requests are bounded to 256 originals, a 256 KiB cohort file and 256
declared items and 8 MiB per run. Larger inputs can use the Python API.
[User workflow](../docs/content/cookbook/viewer_addon.md#compare-two-saved-screening-runs) ·
[Native comparison](../docs/content/cookbook/saved_run_comparison.md)

The selected source suite passed 221 cases. An adapter control compared its
full output to the native operation, preserved valid zero scores, and kept
pending, failed and upstream-unavailable work separate. It also checked an
incomplete mapping, refused an active native writer and verified unchanged
database bytes. It used one logical CPU and one numerical thread in
`MolI_dev@3.14` with a 3 GiB address-space limit and 454 MiB peak process RSS.

The live Jupyter scenario `PHMT_BROWSER_SCENARIO=saved_run_comparison` passed
both controls in Chromium 158. It displayed two common scores, asymmetric
arm coverage and the expected AUC difference of `-1`. Uploading an incomplete
mapping replaced the old tables with the native error. There were zero page
errors. Aggregate browser-process RSS peaked at 2,062 MiB under a monitored
3 GiB threshold on one logical CPU. A disposable local wheel contained all
246 declared resources and reproduced the native scores and AUC difference
from a cold installed addon, preserving both input databases.

## Headless prepared screening API — 2026-11-24

`pharmacophoremt.screening.LocalPreparedScreeningRun` now owns local prepared
artifact capture, the offline PubChem3D preset, worker lifecycle and verified
native readback. The viewer facade resolves the selected model, calls the
public runner and connects it to a View. The PharmacophoreMT panel keeps its existing review,
start, resume and inspect controls. `PreparedScreeningRun` and
`ScreeningRunView` still define the execution and persistence semantics.
[Native recipe](../docs/content/cookbook/recoverable_prepared_screening.md#run-in-a-bounded-local-process)

A standalone process and its worker blocked imports of MolSysViewer and the
addon. They accepted the original three prepared PubChem3D snapshots and the
exact original caffeine query file. A new client recovered the first committed
zero and evaluated the two remaining conformers with scores of 1.0. The new
public API also read a complete run created by the prior addon worker. The
request format remains readable. Resumption still checks the original exact
software binding, so an unfinished run created before this source change
requires its originating runtime or a newly reviewed linked run.

The selected suite passed 205 cases. The independent pilot used one allowed
CPU, one numerical thread and the existing worker limits of 2 GiB address
space, 60 CPU seconds, 180 elapsed seconds and 128 MiB per file. Peak worker RSS
was 345 MiB. Bounded public acquisition and reusable prepared collections are
tracked in [MolSysMT #664](https://git.uibcdf.org/MolI/molsysmt/issues/664) and
[MolSysMT #646](https://git.uibcdf.org/MolI/molsysmt/issues/646), respectively.

The same three-conformer Jupyter scenario passed in Chromium 158 after the
move. The PharmacophoreMT panel remounted with one saved work item, resumed the other two and
displayed all three original outcomes. Both controls passed with zero page
errors. The worker reached 365 MiB peak RSS, and aggregate process RSS peaked
at 2,494 MiB under a 3 GiB monitored stop threshold on one logical CPU.

An additional isolated source test verifies capture and reattachment while
both Viewer imports are blocked. All 27 distribution contract tests passed.
A disposable wheel with the fallback version and existing development
dependencies included the 246 declared resources. Both addon discovery orders
passed, and a cold installed run reproduced the three confirmations while
MolSysViewer and the addon were blocked in the parent and worker.

## PubChem3D pilot screening — 2026-11-24

`screening.attach_pubchem3d_pilot` receives the fixed three-conformer capsule
through its prepared snapshot manifest. It verifies the original selection and
order and resolves the prepared H5MSM files next to the manifest. This supports
relocation from the previous checkout. The run capture verifies each prepared
file's expected size and SHA-256 against the bytes it saves. The native plan
retains the manifest and receiving-plan hashes plus each CID, conformer ID,
snapshot identity and declared upstream SDF identity. The original SDFs remain
producer-owned. The PharmacophoreMT panel can review the exact work keys before launch and inspect
them alongside the native scores after the writer closes.

The Linux worker admits rigid `seeded_hit` with up to 10,000 trials per input
alongside placed evaluation. The existing worker limits still apply. The pilot
uses frame 0 in the supplied reference chemical state. General acquisition and
preparation receiving, broader rigid methods, and managed execution remain
separate work. [User workflow](../docs/content/cookbook/viewer_addon.md#screen-the-received-pubchem3d-pilot) ·
[Original pilot](pubchem3d_receiving_pilot.md) ·
[Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38)

An offline `MolI_dev@3.14` control used the three original, private `attempt3`
snapshots and loaded the saved caffeine query before capturing the new run.
The first pass confirmed CID 1983 as a zero-score nonmatch. A fresh View
attached the same request, preserved that result and confirmed only the two
pending conformers. CIDs 2244 and 2519 each scored 1.0, giving three committed
attempts and zero pending. These are rigid geometric observations of the
original three records. Actual worker limits were one allowed CPU, 2 GiB
address space, 60 CPU seconds, 180 elapsed seconds and 128 MiB per file. The
worker reached 357 MiB peak RSS.

The selected source suite passed 205 cases, including rejection of a changed
snapshot, reversed order or incomplete selection. The live Jupyter scenario
`PHMT_BROWSER_SCENARIO=pubchem3d_pilot` uses `PHMT_PUBCHEM3D_MANIFEST` to point
to the retained private manifest. Chromium 158 reviewed all three conformer
keys, recovered the first confirmation after remounting, resumed the two
remaining items and displayed all three keys with their outcomes. Both
controls passed with zero page errors. The worker reached 365 MiB peak RSS.
Aggregate process RSS peaked at 2,424 MiB with one allowed CPU and a monitored
3 GiB browser-process stop threshold. The provider checkouts were MolSysViewer
`2a58c31d` and MolSysMT `be9aadc06`.

The [December fresh-view rehearsal](pending_proposals/qualify_public_library_workflow.md#fresh-view-pubchem3d-rehearsal--2026-12-01)
extends that scenario to reopen the run by its folder, verify a downloaded
receipt and open the fitted pose from the saved ranking. It uses the separately
prepared December capsule with the same three recovered conformer sources.

The distribution inventory now includes the pilot receiver and the existing
retrospective and Viewer overlay digestion modules. All 27 distribution
contract tests passed with the pinned local MolSysSuite SDK `1c248b6`. A
disposable offline wheel with the fallback version received all 246 declared
resources. Both cold import orders discovered the addon, and the installed
core exercised native JSON with the optional Viewer unavailable. The separate
installed worker reproduced the three pilot outcomes after stopping and resuming.
The wheel used the existing development dependencies.

## Prepared library screening — 2026-11-24

The addon panel workflow receives a native `PreparedRunPlan` and an ordered local
H5MSM collection declared in Python. It presents the captured query/manifest
identities, method, score, effective settings, and output location before
launch. The request binds the exact query and recipe and hashes each copied
input. The worker stages the checked manifest and inputs privately before native
evaluation, publishes an initialized database at the reserved destination and
uses `PreparedScreeningRun` for native confirmations and compact progress.
One worker lock protects the request, and the native SQLite writer enforces
database exclusivity. A stop request belongs to one launch and takes effect
at a work boundary. Confirmed failures and zero scores remain terminal.

The opt-in local worker receives placed screening on Linux. The initial scope
is 32 self-contained H5MSM snapshots of at most 8 MiB each. Launch uses one
allowed logical CPU, single-thread numerical settings, reduced CPU priority,
at most 2 GiB of virtual address space, 60 CPU seconds, 180 elapsed seconds
and 128 MiB per worker file. It respects tighter inherited process limits and
checks the shared memory reserve at launch and at work boundaries. A kernel
can launch one worker at a time. Local execution uses a filesystem that
supports advisory file locking and exclusive hard links for publication. These
controls bound this worker, while scheduler admission and resource reservation
remain the host's responsibility. Input copies and database files remain
caller-owned run artifacts.

The process is independent of a mounted panel. Reattachment uses the same
directory and native compatibility checks. Inspecting saved outcomes waits
for the writer to release ownership and verifies the saved query, context
and manifest before opening the reader. The progress view includes a bounded
preview of confirmed outcomes in manifest order. Authoritative export uses
the native saved reader. Public acquisition, scheduler-backed execution and
larger result browsers are subsequent increments.
[User workflow](../docs/content/cookbook/viewer_addon.md#screen-a-local-prepared-library)

The selected `MolI_dev@3.14` source suite passed 196 cases covering the addon,
prepared library reference and recovery, saved-plan inspection, writer controls
and prepared screening. The live `PHMT_BROWSER_SCENARIO=prepared_run` scenario
uses a two-pose analytical control. Chromium 158 confirmed one pose, remounted
the addon panel, recovered its saved progress, resumed the pending pose and inspected
both outcomes in the closed database. The negative outcome retained its zero
score. Both controls passed with zero page errors. The run used one allowed
CPU and one numerical thread. The scientific worker reached 404 MiB peak RSS.
The browser process family peaked at 2,405 MiB aggregate RSS under the
monitored 3 GiB stop threshold.

A disposable offline wheel used the development dependencies and the fallback
version. It received all 243 declared resources. Both cold import orders
discovered and exercised the addon. The installed core round-tripped native
JSON with MolSysViewer unavailable. A separate installed worker processed a
prepared pose and returned a native score of 1.0. This verifies local installed
behavior with the existing dependency environment.

## Consensus and independent poses — 2026-11-24

Two or more distinct prepared ligand selections in the visible structure can
feed reference-anchored aligned, aligned-clique or rigid consensus.
The notebook API also accepts native prepared ligand records with independent
systems, structures and states. The addon panel reports the selected method and its bounds,
keeps each hypothesis as a separate revision and exposes its site support.

The pose inspector evaluates the declared selection on the displayed structure or a
bounded list of prepared conformers. `screening.evaluate_poses` returns the
native report with query and selected-atom snapshots. The fitted snapshot uses
the recorded physical coordinates reordered to the provider's extracted atom
axis. An unresolved ensemble retains its report. Unavailable geometry and
capture failures keep their own status. `scene.prepare_pose` uses the public
MolSysViewer presentation service, which initializes and owns an independent
result View. Each panel releases its unpresented views on unmount. The latest
addon panel inspection stays available through `screening.last_studio_fit()`.

The focused suite passed 138 source cases in `MolI_dev@3.14`. It covers all
three consensus routes, site support, a permuted atom selection, native
matched and unmatched outcomes, independent view preparation and cleanup,
and the original coordinates of the winning prepared conformer. The provider
checkouts were MolSysViewer `2a58c31d` and MolSysMT `be9aadc0`.

The live `PHMT_BROWSER_SCENARIO=consensus_pose` scenario in Jupyter builds an
aligned consensus from two prepared selections and evaluates a third through
the prepared-conformer route. It presents the fitted pose with the query,
remounts the addon panel with the presented view still open and recovers the original
pose from the retained inspection. Chromium 158 observed five consensus sites
and a fitted eight-atom child with six shape objects while the original View
retained its 24 atoms. The three controls completed with no page errors.
The run used one allowed CPU and single-thread backend settings.
Aggregate browser-process RSS peaked at 2,395 MiB under a 3 GiB monitored
stop threshold. [User workflow](../docs/content/cookbook/viewer_addon.md#build-consensus-and-inspect-poses)

## View-scoped workspace — 2026-11-24

`view.addons.pharmacophoremt` now owns model revisions and overlay handles for
one view. The addon panel uses the same Python operations for native JSON, manual sites,
curation, model comparison, reference-ligand construction, bounded donor and
aromatic receptor projections, complex models from stored observations, and
placed-pose evaluation. Confirming a molecular task checks the reviewed source identity,
managed revision, current frame and active selection. Native model revisions
remain available when a display action fails. A view can also inspect a
detached snapshot of a closed prepared screening run.

The new renderer handles point markers, spheres, directed spheres, oriented
disk outlines, cylinders and one-sigma Gaussian contours. It records omitted
geometries. Filled disks and per-site opacity in the legacy batch remain a
provider issue. Model reopening reuses existing shapes for the same saved JSON
content. It preserves the molecule and caller-owned graphics.
[`show()` compatibility fix](https://git.uibcdf.org/MolI/pharmacophoremt/issues/193) ·
[Viewer batch gap](https://git.uibcdf.org/MolI/molsysviewer/issues/361) ·
[User workflow](../docs/content/cookbook/viewer_addon.md)

The current browser scenario uses a fresh notebook and the existing provider
launcher. Set `PHMT_BROWSER_SCENARIO=workspace` to exercise authoring a disk,
opening the same model twice and preserving independent shapes. With a
prepared ligand loaded in the fixture, the scenario also builds a reference
query and evaluates the original pose through the addon panel.

The selected source suite passed 80 cases in `MolI_dev@3.14`, including
the addon, native I/O, reference ligand, prepared-run recovery and regional
binding-site controls. The provider checkouts were MolSysViewer `2a58c31d`
and MolSysMT `be9aadc0`. Chromium 158 in live Jupyter passed the empty-canvas
and prepared aromatic ligand journeys with no page errors. Reopening the
same native model twice retained one overlay and the caller's shape.
The linked journey built a query from the displayed ligand and returned a
matched result on its original pose.

A local wheel from a disposable non-editable source copy received all
242 declared resources. Both fresh import orders discovered and exercised
the addon. The installed core imported and round-tripped native JSON with
MolSysViewer unavailable. The smoke wheel used the development dependencies
and the fallback version because the copy had no Git history. It establishes
local package discovery only.

Runs used one allowed CPU, single-thread numeric settings and reduced priority.
The selected source run reached about 441 MiB maximum RSS. The live linked
browser process family reached about 2.2 GiB aggregate RSS, monitored against
a 3 GiB stop threshold. Full browser compatibility and the public delivery
matrix remain for later qualification.

## Original minimal addon

Owned by [PharmacophoreMT #56](https://github.com/uibcdf/pharmacophoremt/issues/56).
The `pharmacophoremt` distribution includes the top-level
`molsysviewer_pharmacophoremt` package and a module entry point in
`molsysviewer.addons`. Its spec uses the installed toolkit version and package
identity. MolSysViewer remains optional for importing the scientific core.

### Original tools and ownership

`pharmacophore_payload(model)` reads cached native sites and returns explicit
shape names, feature counts and lengths in nm. It performs no molecular
preparation, recognition, selection or placement. Those operations belong to
MolSysMT; pharmacophoric hypothesis construction belongs to PharmacophoreMT.

`render_pharmacophore_elements(view, model)` accepts spherical sites only.
Every site's shape, center and strictly positive radius must pass the existing
native contracts before the scene changes. Unsupported shapes and invalid cached
values raise `ArgumentError`; points, Gaussians and directional shapes are not
approximated as spheres. Explicit PyUnitWizard quantities pass to the public
MolSysViewer shape API, which owns viewer units, color normalization and rendering.
The local palette expresses pharmacophoric feature colors.

Successful additions are recorded in the view's addon runtime.
`clear_pharmacophore_elements(view)` clears those exact tags through the public
provider API, preserves unrelated tags and returns the cleared count. Rendering
again replaces the previous addon shapes; disabling the addon clears them.
The configured prefix (default `pharmt-site`) is reserved for this addon within
the view. Provider failure propagates; successfully added or uncleared tags remain
recorded for cleanup/retry. Replacement is not transactional.

The existing workspace exposes one summary panel and one context action. The
panel reads the attached cached model, requests a refresh after its frontend
listener is ready, and offers Render/Clear actions. Failed rendering, clearing or
payload reading yields an error state; a failed clear does not record success.
The summary distinguishes absent input ("No pharmacophore loaded."), a valid
empty model ("No interaction sites.") and a failed payload read ("Unable to
read pharmacophore."). The state carries `has_pharmacophore` and
`payload_error` separately from the action status: an unsuccessful Clear on
a valid empty model must retain its empty summary. A successful Clear retains
any payload-read error instead of resetting its status to idle. Render stays disabled for
absent, empty and unreadable input; Clear remains available to clean owned tags.
The module uses the anywidget default object export and returns a cleanup
callback that removes its exact custom-message and button listeners. The host
owns widget transport and invokes that callback on panel teardown. These use
the existing [AFM lifecycle](https://anywidget.dev/en/afm/) without requiring
newer signal/composition APIs or raising dependency floors.
Workbench sections, export helpers and shape adapters are undeclared until they
have implementations. The bulk `Pharmacophore.show()` route has a separate
contract and is not qualified by this addon review.

Specs and widgets are imported from the public `molsysviewer.addons` module to
avoid discovery during partial addon initialization. The generic root-export
discovery issue is tracked in
[MolSysViewer #233](https://github.com/uibcdf/molsysviewer/issues/233).

## Executed qualification

The [original receipt](evidence/minimal_viewer_addon_20261013_summary.json)
records an exploratory wheel/sdist built from `ad2e426` plus the preserved source
overlay. Normal noneditable wheel installation outside both consumer/provider
checkouts passes 22 addon controls on public Linux x86_64/Python 3.14.8 with
MolSysViewer 0.24.0. The same selection passes on development Python 3.14.7.
These versions are observations, not new compatibility minima.

Controls exercise metadata entry-point discovery, both fresh-process import
orders, lifecycle, real host panel resolution, cached summaries, provider sphere
messages, exact-tag cleanup/retry, unsupported geometry, zero-radius rejection
and a nondefault unit policy with independent nm-to-angstrom expected values.
The wheel contains all 179 declared runtime resources including seven addon
Python files, and the sdist preserves the addon source. A separate sdist-derived
wheel builds successfully. Core import also succeeds when viewer imports are
deliberately blocked; this does not physically uninstall its dependency closure.

The delivered all-root guard from MolSysSuite
`948d0267de8fa43c542ab7eba28b9f8b7fbf095e` checks loaded core/addon origins before
and after the installed controls. An independent deliberate source-shadow control
fails for the secondary addon root. Only shared developer-tool code is staged
for that guard; normal scientific imports come from the installed environment.
The existing publication workflow pins remain unchanged. Before full candidate
qualification, adopt a reviewed shared helper with all-root protection and resolve
scientific test-helper isolation through MolSysSuite #117 under local #10/#23.

This review does not publish a release, execute a Conda receiving matrix, qualify
browser DOM/WebGL rendering or establish biological discrimination. Browser
interaction, visible geometry and session behavior are the next viewer gate.

## 2026-10-13 live browser continuation

The [live review receipt](evidence/live_viewer_addon_20261013_summary.json) advances
#58 to a partial development result. Nine real Jupyter/anywidget/Chrome controls
pass with the native molecular demo and existing development providers. The
panel mounts, initial counts arrive, Render/Clear reach Python, repeated renders
replace owned shapes, remounting recovers the summary, unsupported points preserve
the scene with an error, provider cleanup failures remain retryable, an empty model
disables rendering, and disable clears owned tags. Screenshots show the native
geometry after the public `view.camera.reset()` operation.

The same cached input in a shape-only `MolSysView()` executes but retains the
welcome card and hides the addon workspace. [MolSysViewer #240](https://github.com/uibcdf/molsysviewer/issues/240)
owns that host prerequisite; #58 remains partial. Do not build a dummy molecular
system or a local host workaround to conceal it. The real provider observation
uses development commit `c046fca173f501c6e259761ef8f3d6b1825f17e8`, Python 3.14.7,
JupyterLab 4.6.4, anywidget 0.11.0 and Chrome 155.0.8059.39 with the provider's
WebGL-checked headless launcher and ANGLE/SwiftShader configuration. Browser page
errors are absent in the passing case. This is separate from the public wheel
proof, hardware/Qt observation, public browser receiving and session persistence.

The existing named-render anywidget warning and empty-versus-absent model feedback
are tracked in local #59; no listener leak was demonstrated. The unrelated live
host operation warning is tracked in [MolSysViewer #239](https://github.com/uibcdf/molsysviewer/issues/239).

### Repeat the opt-in scenario

Use the canonical development Python and a reviewed MolSysViewer checkout with
its declared Node test tools installed. Keep provider implementation unchanged;
when qualifying a rebuilt runtime, use its own build commands and retain the
source/lock identity, generated overlay, version and artifact bytes.
Copy `devtools/viewer_addon_browser_fixture.ipynb` to `addon.ipynb` under an owned
temporary Jupyter notebook root. Start JupyterLab on loopback with that root,
the canonical kernel and task-owned config/data/runtime directories. Keep its
authentication enabled. Put the local port/token in a private
`connection.json` in the task workspace; never publish credentials or kernel
connection files. The archived setup/config source documents the original launch.

Build the existing provider browser helper into the temporary workspace, using
its installed esbuild, and make its Node dependencies resolvable there:

```bash
"$PHMT_VIEWER_SOURCE/molsysviewer/js/node_modules/.bin/esbuild" \
  "$PHMT_VIEWER_SOURCE/molsysviewer/js/tests/e2e/e2e-browser.ts" \
  --bundle --platform=node --format=esm --external:playwright \
  --outfile="$PHMT_BROWSER_WORKSPACE/e2e-browser.mjs"
ln -s "$PHMT_VIEWER_SOURCE/molsysviewer/js/node_modules" \
  "$PHMT_BROWSER_WORKSPACE/node_modules"
PHMT_BROWSER_HELPER="$PHMT_BROWSER_WORKSPACE/e2e-browser.mjs" \
  node devtools/viewer_addon_browser_probe.mjs
```

`PHMT_BROWSER_WORKSPACE` names the owned workspace containing `connection.json`;
`PHMT_VIEWER_SOURCE` names the provider checkout. Export the former for the Node
process. The probe creates an isolated Jupyter frontend workspace per run, uses
real visible controls and writes `live-controls.json`, original PNG captures and
failure diagnostics there. Its process exits unsuccessfully on a failed control;
a retained failure is not a passing result. It uses no mocked widget transport
or external molecular downloads. Do not enable the provider's explicit skip flag
when collecting qualification evidence.

For the shape-only reproduction on current sources, change only the view
construction in a temporary notebook copy to `mv.View()` and set
`PHMT_BROWSER_NOTEBOOK` to that copy's
basename. Preserve both runs independently. The fixture's model and molecule are
analytical scene controls, not extracted or biologically validated pharmacophores.
The nine controls do not execute save/restore, every platform or public providers.
Stop the owned Jupyter server/kernels and remove temporary data after archiving
results. Human feedback can then assess the visible panel; it does not replace
an unexecuted technical gate.

The executed development provider was subsequently found to be 102 commits behind
upstream. The [bounded upstream inspection](evidence/live_viewer_addon_20261013_upstream_check.json)
records the same molecular-structure premise in current source
`76c8cee1b2f00821820e05975609262844b27224`. It supports the owning issue while
keeping source inspection separate from browser execution. Qualify an updated
provider before generalizing the older run to current/public runtime or asking for
human acceptance of the current interface. The original measured archive remains
unchanged.

## 2026-10-13 installed current-provider continuation

The [current-provider receipt](evidence/current_viewer_addon_20261013_summary.json)
repeats the scenario with installed source `76c8cee1`, built through the
provider's `npm ci` and `npm run build:runtime`. A separate Conda receiving
prefix uses public MolSysMT 0.23.0 and Python 3.14.8; PHMT and the viewer are
normal noneditable wheel installations. Both PHMT package roots and scientific
providers load from that prefix, and `pip check` passes. The generated runtime
overlay yields the native version `0.24.0+83.g76c8cee1.dirty`; the archive keeps
both original wheel files and the exact generated bundle hash. This does not
qualify a published MolSysViewer artifact or broaden the platform matrix.

Nine molecular-scene controls pass without page errors in the final configuration.
The molecular-free fixture still retains the welcome card and hides the addon
workspace; #240 is now freshly reproduced on the current runtime. #58 remains
partial. The #239 operation warning also persists.

For this configuration, the receiving kernel is explicitly registered with its
own interpreter. The maintained probe reveals auto-hidden controls through the
provider's visible keyboard hotspot before activating panel mode. Preserve
fixtures as whole notebook source strings or line arrays according to their
actual representation; verify the shape-only construction before running.
The receiving environment includes public beartype 0.22.9 after observed import
diagnostics. Its task-owned Jupyter configuration disables only
`@jupyterlab/debugger-extension`, following captured JupyterLab exceptions in
the initial run; the failed debugger-enabled result is retained separately.
Do not infer debugger-enabled compatibility from the final passing run.

Current lock audit findings are reported in MolSysViewer #242. The review does
not change provider dependency code or add a PHMT host/molecular workaround.

## 2026-10-13 panel feedback and teardown

Local #59 is resolved by the summary and lifecycle contract above. The
[fresh panel receipt](evidence/viewer_panel_feedback_20261013_final_summary.json)
records 14 real Jupyter/Chrome controls and preserves the earlier 12-control
run separately. It verifies empty/absent/unreadable messages, action-error versus
payload-error feedback, disabled rendering, repeated mounts, error recovery,
unrelated-tag preservation and detached buttons that cannot dispatch actions.
The panel's named-render anywidget deprecation warning is absent in the final
run; page errors are absent.

This is development Python 3.14.7 with anywidget 0.11.0, JupyterLab 4.6.4 and the
existing development viewer `c046fca1`, not the current installed-provider
receipt above. The exact source overlay and input hashes identify the modified
panel. The task-owned Jupyter configuration disables its debugger extension,
as in the earlier current-provider run. Native addon controls pass 23 tests.
No generic host or molecular operation is implemented or modified. This local
panel qualification does not close #58/#240, execute session persistence or
replace full installed/public delivery gates.
