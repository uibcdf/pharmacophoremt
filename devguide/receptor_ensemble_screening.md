# Screening placed poses across receptor structures

The first [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
control checks steric and complementary features in a common coordinate system
using a deterministic analytical ensemble. It uses the native feature,
exclusion, query generation and placed-pose operations.

The [flexible receptor plan](flexible_receptor_plan.md) connects these
controls to receptor modeling. Its [screening proposal](flexible_receptor_plan.md#d-decide-whether-flexibility-helps-screening)
requires a new independent panel. The comparisons below retain their
original protocols and results.

## A later pose in 5X72 — protocol 2026-12-27

[BindingMT's ROOT-order study](https://git.uibcdf.org/MolI/bindingmt/src/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e/devguide/validation/5x72_root_order_workflow.md)
contains 24 protein-only searches with 99 returned poses. The published
outcomes motivated selection. No first pose recovered and seven P59
searches had later recoveries. This retrospective diagnostic can measure
gains and abstentions. It cannot establish preservation of early successes.

1. Keep both ligands, both atom orders, seeds 7, 42 and 2026, and efforts
   1 and 8. Verify all source digests, captured inputs, order maps, native
   records, ranks and scores. Use the mapped 24 heavy atoms. Omit the one
   written hydrogen. Exclude repeated sham runs and all occupied runs from
   the endpoint.
2. For each ligand take the **first** occupied pose in the separate
   occupancy (P59) or reciprocal (P69) study with native order, seed 7
   and effort 8. Freeze its central aromatic ring (zero-based source
   indices 9 through 14). Neither test poses nor the searched ligand's
   experimental geometry set the query. The companion is present at its
   experimental site in the anchor search. This is a same-system control.
3. Require any aromatic ring within 0.40 nm of the anchor. Compare a
   sphere, a disk with a 30° unsigned normal tolerance and the same disk
   with one 0.12 nm exclusion per experimental companion heavy atom.
   The disk with exclusions is the primary rule. Check centers, plane
   axes, clashes and decisions independently under two length policies.
4. Select the first match in native order before reading recovery labels.
   Count an abstention as no recovery. Refuse missing or inconsistent
   evidence. Verify the stored inclusive 2.5 Å positional RMSD criterion
   on 24 corresponding atoms without alignment or symmetry correction.
   Report per-job choices and gains, losses, misses and abstentions by
   ligand. Keep all original ranks and the public score unchanged.

The [offline driver](../devtools/compare_5x72_filter.py) writes native
reports and a [job table](evidence/5x72_first_match_20261227.csv).
A blank selection denotes abstention. The [analytical tests](../devtools/tests/scientific/test_receptor_pilots.py)
check aromatic orientation and the separate exclusion veto.

## 5X72 results — 2026-12-27

[Case interpretation](../docs/content/validation/5x72_first_match.md)
· [Original choices](evidence/5x72_first_match_20261227.csv)
· [Frozen protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/8cb6226fa33ae8307b069ea36f5f20601a2cd5a6/devguide/receptor_ensemble_screening.md#a-later-pose-in-5x72--protocol-2026-12-27)

All seven later recoveries were selected. One had native rank three
and six had rank four. The primary rule recovered seven, lost zero,
retained zero and left 17 without recovery. The last group includes
nine choices outside the cutoff and eight abstentions. No inputs were
unresolved. Zero jobs had a successful first pose to put at risk.

| Ligand | Rule | Matched poses | Jobs with recovery | Outside limit | Abstained |
| --- | --- | ---: | ---: | ---: | ---: |
| P59 | Center | 12/50 | 7 | 3 | 2 |
| P59 | Disk | 12/50 | 7 | 3 | 2 |
| P59 | Disk and exclusions | 11/50 | 7 | 3 | 2 |
| P69 | Center | 29/49 | 0 | 11 | 1 |
| P69 | Disk | 6/49 | 0 | 6 | 6 |
| P69 | Disk and exclusions | 6/49 | 0 | 6 | 6 |

Orientation reduced incorrect P69 choices by five. Exclusions vetoed
one otherwise eligible P59 pose without changing which pose came first.
The archived whole-ligand RMSDs of the anchor poses were 0.783 Å for
[P59](https://git.uibcdf.org/MolI/bindingmt/src/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e/devguide/validation/5x72_occupancy_workflow.md)
and 5.530 Å for [P69](https://git.uibcdf.org/MolI/bindingmt/src/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e/devguide/validation/5x72_reciprocal_workflow.md).
These values describe the prespecified anchors after selection. Keep
the poor P69 anchor and the failed choices visible. A new panel needs
an independent hypothesis and successful first and later choices as
well as misses. The [181L study](#benzene-filter-results--2026-12-27)
uses a different endpoint and cannot supply the missing first successes
for this comparison. Keep the public score unchanged.

### Evidence for 5X72

Use the [BindingMT source](https://git.uibcdf.org/MolI/bindingmt/src/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e/bmt_test_support/synthesize_5x72_controls.py)
and its original data under `devguide/validation/data/`. Each archive
is named `audit_2026-10-09.json.gz`. The control uses the internal
source files in place. No new molecular inputs are distributed.

| Directory | SHA-256 |
| --- | --- |
| 5x72_root_order | `2129d7eed2b73bcf90737b2a6c722e3b8e9269abeba0ca3b1444df51f046634e` |
| 5x72_occupancy | `5f698db8afee0df5d4323e30991d7f9061cc6ddd783d09fdeec148dc45e9db20` |
| 5x72_reciprocal | `323a5cb7a826368eb4914219c3a29c2fdf440956a792f9ebf7812e2cc228083d` |

The [template reader](https://git.uibcdf.org/MolI/bindingmt/src/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e/bmt_test_support/qualify_chemical_templates.py)
checks each explicit-H SDF. Compare all 39 elements and original
coordinates to the archived snapshot, then use only the 24 heavy
atoms for aromatic recognition. Recover coordinates in source order
through the appropriate archived permutation. The written hydrogen
has zero-based source index 29 in both orders. Verify all captured
receptor and ligand digests, native round trips and original pose
order for the 24 test results and two anchor results. All three
six-carbon rings must be identified in every evaluated pose.

The independent calculation uses the minimum eigenvector of each
centered ring scatter matrix, absolute normal dot products and all
24 × 24 heavy-atom distances to the companion. Reject uncertain
boundaries within 1e-12 nm or 1e-10 in cosine. Compare positional
RMSDs within 1e-10 Å. The per-job choices precede the recovery
readout. Each policy gave 297 decisions with identical assignments,
scores and vetoes on readback. These repeated searches on two ligands
have no activity endpoint, general ranking or performance claim.

### Replay of the two receptor controls

[Committed drivers](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6439b79c1ebad814d74c51e484099b43fcbc16b5/devtools)
· [Flexible receptor controls](dynamics_and_msm.md#local-changes-in-the-two-receptor-series--2026-12-27)
· [Shared data root](validation_collection.md#shared-validation-data-on-ixtlilton)

The run directory is `phmt-receptor-controls-20261227.ZxNXNDnO/`.
The 50 files include native JSON, two sets of 297 reports, the source
identities, commands, diagnostic for [MolSysMT #799](https://git.uibcdf.org/MolI/molsysmt/issues/799),
test output and separate Ackredit captures. Each geometry capture has
eight items and 20 uses. The filter has 11 items and 15 uses per
policy. Input provenance comes from the source records above. The
initial manifest included itself. The corrected manifest excludes
that file and all 50 content checks passed.

| File in the run directory | SHA-256 |
| --- | --- |
| SHA256SUMS | `aa245dc495e2c69fc0d569da271d7a7562bddc98e1639631eb5f14d368fb013d` |
| proof-geometry-nm/geometry.csv | `024fc76216ed40f1603f51cbdcb56423834217b91a6137e9cb5b8ea76ca8c470` |
| proof-filter-nm/choices.csv | `1029c646c50efbd2d4c80de209efe647dacf0158f6513d47fc47aa2094abf83a` |

Use the source revision `6439b79c1ebad814d74c51e484099b43fcbc16b5`
and `MolI_dev@3.14` on Ixtlilton. The second command group needs a new
scratch path. Inspect the CPU mask before using the archived CPU 18
limit. Follow the [scratch procedure](validation_collection.md#run-scratch-and-cleanup).

```bash
run=/fast_data_2/MolI/pharmacophoremt/local_data/phmt-receptor-controls-20261227.ZxNXNDnO
(cd "$run" && sha256sum SHA256SUMS && sha256sum --check --quiet SHA256SUMS)
python -B "$run/readback.py"

work=$(mktemp -d)
bash "$run/reproduce.sh" "$work/replay"
```

Verify the manifest digest against the table before executing the
scripts. `readback.py` inspects the saved data only. The second
reconstruction with `reproduce.sh` repeated both policies with fresh
provider exports. All files in the four scientific output directories
were byte-identical to their own policy counterparts.

The initial editable MolSysMT binary lacked `read_tpr_header`.
For both pilots we exported [MolSysMT 942c8483](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/molsysmt)
and [BindingMT 20b6f686](https://git.uibcdf.org/MolI/bindingmt/src/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e/bindingmt).
MolSysMT used the ABI3 extension from
`qualification/chemical-interactions-42-43-20261222-6b3d4bc76/producer/molsysmt-0.25.0+39.g6b3d4bc76-cp311-abi3-linux_x86_64.whl`
under `/fast_data_2/MolI/molsysmt/local_data/`.
The wheel SHA-256 was
`ce04d4d272330b82c7b239644468e523a752c3d272575ccb6fb38e995ace13b6`
and the binary SHA-256 was
`ccc6c90705b87ffd1a0d453fcbbbc0ad92e3221216a751e582ede35831b81fdf`.
The Rust sources and toolchain matched. The original shared environment
remained unchanged. Runtime version strings in `versions.txt` and the
native captures include MolSysMT `0+unknown` and older editable
distribution metadata. Use the source hashes for identity.

[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
owns these controls. Repeat under a new run identity after a change
to the case inputs, reader, chemistry, mappings, matching or projections.
The [local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#receptor-geometry-and-5x72--2026-12-27)
leave full qualification pending.

## First retained benzene pose — protocol 2026-12-27

For [PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194),
does the first pose passing the frozen 181L query preserve recovery
compared with inspecting the first returned pose? The original recovery
labels and two positive first-pose annotations are already known.
This is a retrospective filter check on one development ligand.

1. Fix the population to the 29 returned benzene poses from 14 distinct
   jobs in the [original study](#annotating-fixed-bindingmt-poses--protocol-2026-12-27).
   Count each shared job once. Keep all native ranks, scores, seeds and
   occurrence IDs. Para-xylene stays outside the endpoint.
2. Accept geometry only through BindingMT. Use a verified companion or
   replay its preparation and pose storage operations on the authenticated
   inputs. Require the original captured PDBQT digests, ordered atom maps,
   chemical states, coordinates and native result records. Verify every
   supplied binding and reproduce the two previously mapped decisions.
   Apply the original aromatic disk and exclusions without fitting,
   tuning, rescoring or docking. Require the same independent geometry
   checks and two length policies as in the annotation pilot.
3. Within each job compare native rank one with the first `matched` pose
   in the original order. Use only the stored symmetry-aware positional
   RMSD with the registered inclusive 2.5 Å cutoff to read out recovery.
   Select before consulting that label. A complete job with no match
   abstains and contributes no recovery. Report abstentions separately.
4. A missing binding needs an explicit reason. Keep the pose unassessed
   and mark the entire job unresolved even if an earlier pose matched.
   Keep the native baseline for all 14 jobs. Report the paired counts on
   complete jobs and the number unresolved out of 14. Refuse corrupted,
   reordered, inconsistent or missing source records. Do not substitute
   a failed verification for a negative decision.
5. Count jobs with recovery retained, lost, gained or absent in both
   selections. Also report selected ranks, the number of poses retained
   and the recovery labels among accepted and rejected poses. These
   are descriptive counts. A loss rules out using this filter to
   preserve recovery on this set. A tie gives no reason to change the
   default. The observed benzene informed both site and box, so even
   a gain cannot validate ranking, enrichment or generalization.

## Benzene filter results — 2026-12-27

[Protocol commit](https://git.uibcdf.org/MolI/pharmacophoremt/commit/64d6c6a91afc0e44427d6f67840a9f308beb8193)
· [Consumer code](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/71b67bdec728b448175bfe0c4e21d751ce4741ed/devtools/compare_181l_filter.py)
· [Pose table](evidence/181l_benzene_filter_20261227.csv)
· [Interpretation](../docs/content/validation/181l_pose_annotations.md)
· [BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103)

The original study alone left all 14 benzene jobs unresolved, including
the two with a verified first pose. The companion supplied every binding
without changing a pose. Both length policies reproduced the original
annotations, including the seven para-xylene poses. Of the original 70
poses, 36 now have verified geometry and 34 para-xylene poses remain
unassessed. Only the benzene jobs enter this comparison.

| Selection | Recovered | Selected a miss | Abstained | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| Native rank one | 13 | 1 | 0 | 0 |
| First match | 13 | 0 | 1 | 0 |

There were 13 retained recoveries, zero losses, zero gains and one
job where neither rule recovered the reference. In `benzene-r2-s17`
both poses missed the disk. Their symmetry-aware RMSDs of 9.024 and
9.047 Å exceed the registered 2.5 Å limit. All other first poses matched.

Of 29 benzene poses, 24 matched and all 24 met the registered criterion.
The five rejections missed it. The largest center distance among matches
was 0.09458 nm and the smallest among misses was 0.89764 nm. The
0.40 nm limit alone explains the split on these data. Four misses also
exceeded 30 degrees and none triggered an exclusion. This distance check
is descriptive. Keep the public score unchanged. The observed benzene
supplied both the site and the box, and there were no jobs with a
recovered pose only at a later rank.

### Receiving the companion

At [BindingMT 41857c75](https://git.uibcdf.org/MolI/bindingmt/commit/41857c75ada5a2b4ad937f3b8d780cc0fd2c062d)
the site reader requests the stored coordinates in nm. Direct reads in
nm and angstrom reproduced the original [ledger and native reports](#reproducing-the-annotation)
byte for byte under their respective policies. The local override was
removed. Use the historical driver for the original workaround.

The [preparation driver](../devtools/prepare_181l_bindings.py) calls the
[original input recipe](https://git.uibcdf.org/MolI/bindingmt/src/commit/41857c75ada5a2b4ad937f3b8d780cc0fd2c062d/devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03/run_comparison.py)
and [pose writer](https://git.uibcdf.org/MolI/bindingmt/src/commit/41857c75ada5a2b4ad937f3b8d780cc0fd2c062d/devguide/validation/data/site_ensemble_181l/docking_pair_2026-12-03/run_pair.py).
The recipe prepares both deposited ligands and the four receptors. It
checks the submitted PDBQT digests, carrier identities and ordered site
maps before writing the benzene snapshots. BindingMT reads back the
complete result and verifies each ligand binding. The annotation driver
checks the original carbon order, state, receptor site, coordinates
and chemistry. The independent plane and exclusion checks run on every
evaluated pose. No original score, rank, pose ID or occurrence changed.

As in the source preparation, adding terminal atoms drops occupancy
and B factors. Merging the partners drops the two mechanics assignment
reports on their original atom axes. See [MolSysMT #674](https://git.uibcdf.org/MolI/molsysmt/issues/674).
The geometry check requires neither report. Retain the source inputs for
preparation provenance. No energy calculation ran on the merged systems.

### Replaying the filter

Use the [annotation environment and inputs](#reproducing-the-annotation)
with the same definitions of `data`, `cohort`, `inputs` and a fresh `out`.
The December 3 preparation imports Vina and checks its version. The
[BindingMT candidate](https://git.uibcdf.org/MolI/bindingmt/src/commit/41857c75ada5a2b4ad937f3b8d780cc0fd2c062d/devguide/validation/data/candidate_2026-12-26/README.md)
supplies Vina 1.2.7 for Python 3.14. Only the preparation process uses
that import path. Both annotation processes and the comparison run in
the ordinary development environment without Vina.

```bash
candidate=/fast_data_2/MolI/bindingmt/local_data/source-candidate-3611a93c-20261226
engine="$candidate/inputs/engine/lib"
(
    cd "$candidate"
    grep -F 'inputs/engine/' SHA256SUMS | sha256sum --check --quiet -
)
PYTHONPATH="$inputs:../bindingmt:$engine/python3.14/site-packages" \
LD_LIBRARY_PATH="$engine${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
python -B -m devtools.prepare_181l_bindings "$cohort" "$out/benzene.h5bdm"
for u in nm angstrom; do
    python -B -m devtools.annotate_181l_poses "$inputs" "$cohort" "$out/original-$u" --unit "$u"
    python -B -m devtools.annotate_181l_poses "$inputs" "$cohort" "$out/$u" --unit "$u" \
        --benzene-study "$out/benzene.h5bdm"
done
for prefix in original- ""; do
    python -B -m devtools.compare_181l_filter "$out/original-nm/ledger.jsonl" \
        "$out/${prefix}nm" "$out/${prefix}angstrom" "$out/${prefix}filter.csv"
done
cmp "$out/filter.csv" devguide/evidence/181l_benzene_filter_20261227.csv
```

### Evidence for the filter

Source `71b67bdec728b448175bfe0c4e21d751ce4741ed` repeated the full
preparation, direct original readback and companion evaluation.
Under the [shared data root](validation_collection.md#shared-validation-data-on-ixtlilton)
use `phmt-181l-benzene-filter-20261227.BjP8FGPY/`.
All 89 files in its manifest passed verification. The directory contains
both reconstructions, detached attribution and the original and final
filter tables. The paths below refer to the committed run.

| Evidence | SHA-256 |
| --- | --- |
| SHA256SUMS | `0d672b55a2641bdead0d1c3e9d7def6407acf3dee8f01dc6a7692cac13380305` |
| committed/benzene.h5bdm | `6a2a55e7cdac0640a22597bd26e28326d99f2a9b9fa228389b8e37163aae9757` |
| committed/nm/ledger.jsonl and committed/angstrom/ledger.jsonl | `92ec0844a75e17f12627b738698d674823693a3390e248b682aeea087d5e81fe` |
| committed/filter.csv | `99648f4538560165a637e745dafce2eec0152365b797166b30012c4cb1a6bb57` |

After verifying the manifest digest, run `sha256sum --check --quiet SHA256SUMS`
in that directory. The archived `check_companions.py` reads both H5BDM
files through BindingMT. All 14 native result assets were identical.
The 14 H5MSM assets differed only in creation timestamps and the
manifest reflected their new digests. Keep each companion's own hash.

Both runs yielded identical ledgers, tables, attribution and native
reports for each unit policy. Between policies the maximum differences
in ring centers and assignment distances were 4.44e-16 and 9.71e-17 nm.
The archived `readback.py` independently checked the table and all
36 detached reports in both policies. Each workflow retained eight
references and twelve uses. Both rendered the same BibTeX.

Repeat the [local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#benzene-filter--2026-12-27)
and full annotation after changes to either reader, preparation, pose
maps, units or geometry. The [filter tests](../devtools/tests/scientific/test_181l_filter.py)
exercise later recovery, loss, abstention, unsupported decisions,
incomplete jobs and the original 29-pose order. The next comparison
needs a [case with a later recovery](pharmacophore_strategy.md#order-of-work-and-acceptance).

## Annotating fixed BindingMT poses — protocol 2026-12-27

[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
extends the [0.1 receiving exercise](#bindingmt-01-consumer-receiving--2026-11-30)
to the [registered 181L comparison](https://git.uibcdf.org/MolI/bindingmt/src/commit/27aa8d0e19ddab075490b8edfb9b95203c2d62b7/devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md).
This tests whether a pharmacophore decision can be explained on exactly
the pose that BindingMT returned. It leaves docking, ranking and the
registered recovery criterion with BindingMT.

Before scoring, fix the following choices.

1. Authenticate the original ZIP (`dca79ba19939147e63fd2bd8f455429d0f1ce1a7bb49a37639e6dec90d16c42b`),
   H5BDM (`44b295ff8915f9b89f3464017fb16a0decc2917b59be01cdd155db21a3bf50b2`)
   and preparation receipt (`d0662d7f801ac76230653c60b287c06cd3cfbc4e6cc69dcb0f4eea50fac66403`).
   Count each of the 28 distinct jobs once, including shared jobs.
   Preserve the 70 poses in registered job and native pose order. Keep
   job ID and pose ID together, both state IDs, seed, arm membership,
   original rank, scores with their definitions and coordinate provenance.
2. Use only the four named entries and their nine verified geometry
   bindings. Separate the four additional benzene poses in named jobs
   from the other 57 poses outside the entries. All 61 remain unassessed.
   Keep BindingMT's symmetry-aware recovery for benzene as context only.
   Leave para-xylene recovery unassessed.
3. Verify the [frozen queries and occurrence maps](evidence/receptor_ensemble_bindingmt_01_receiving_20261130.json)
   by occurrence ID. Check all 35 exclusion centers against mapped
   receptor atoms in each bound structure within 1e-13 nm. Check ligand
   coordinates, ordered carbon identities, state, connectivity and stored
   aromatic chemistry. Require exactly the C1–C6 ring. Retain the two
   extra carbons of para-xylene for exclusions. The query needs no hydrogen
   directions. Refuse inconsistent inputs before accepting a decision.
4. Run `PoseEvaluator` at the bound structure and chemical state with
   the unchanged essential aromatic disk (0.40 nm center limit,
   unoriented axis within 30 degrees) and 35 strict 0.12 nm exclusions.
   Never align, fit to the query, replace coordinates, add hydrogens or
   generate new poses. Record assignments, coverage, missing essential
   sites and every veto separately from docking scores.
5. Reconstruct the decisions independently from the native pose coordinates,
   the six identified carbons and the serialized query. Check distances
   to 1e-12 nm and unsigned normal cosines to 1e-10. Flag ambiguous
   boundaries. Require identical assignments, decisions, clashes and
   missing records on a fresh run with angstrom as the application unit.
   Retain a per-pose ledger and the full native evidence outside Git.

This selection can test interoperability. It cannot establish a filter,
a benefit in ranking, chemical activity or transfer to another site.

## Fixed 181L pose results — 2026-12-27

**Eight matches, one missing essential site, 61 unassessed.** The
[case](../docs/content/validation/181l_pose_annotations.md) and
[70-row table](evidence/181l_annotations_20261227.csv) follow the
[protocol](#annotating-fixed-bindingmt-poses--protocol-2026-12-27)
registered at `8cddbadd85fd79c598db95237ccc3dc3b0382950`.
This is a development exercise in reading a fixed external result.
PharmacophoreMT maintainers own the comparison under
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
BindingMT owns acquisition, preparation, docking, original ranking and
the benzene recovery assessment under [#103](https://git.uibcdf.org/MolI/bindingmt/issues/103).

### Population and decision

The [provider's reader](https://git.uibcdf.org/MolI/bindingmt/src/commit/27aa8d0e19ddab075490b8edfb9b95203c2d62b7/devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03/study_receiving.py)
verified all 28 jobs, their captured input pairs, all 70 returned poses,
four named entries, nine geometry bindings and the original summary.
Only the BindingMT version differed from the December 3 readback.
The table preserves native job order and original rank. The shared
jobs appear once. A pose ID is unique only within a job.

| Ligand | Distinct jobs | Original poses | Outside named jobs | In named jobs without a binding | Evaluated | Matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 181L benzene | 14 | 29 | 23 | 4 | 2 | 2 |
| 187L para-xylene | 14 | 41 | 34 | 0 | 7 | 6 |

The third native pose in `p-xylene-r0-s197` failed both the disk center
and axis tests, at 1.224246 nm and 69.651°. Its carbon ring was present.
Site 0 remained unassigned and coverage was zero. All eight matches
had unit coverage. No pose triggered an exclusion. Unassessed rows have
a null annotation in the ledger. The CSV has a reason and blank geometry
and coverage for each one.

The two mapped benzene poses were already ranked first in their jobs.
Their symmetry-aware positional RMSDs were 1.0322 and 1.0334 Å under
the original 2.5 Å rule. The same observed benzene defined the query
and helped define the docking box. Para-xylene has no registered recovery
endpoint here. Neither a filter nor a ranking improvement follows.
The [request to BindingMT](https://git.uibcdf.org/MolI/bindingmt/issues/103)
asks for verified geometry bindings for the remaining 27 benzene poses
from the original jobs, with a reason for each unresolved pose. Retain
every unverified record. Define the per-job comparison and missing-data
policy before inspecting filter outcomes.

### Independent checks and unit policy

The [driver](../devtools/annotate_181l_poses.py) joined the four queries
by the full receptor occurrence ID. The exported order was /1, /0, /2,
/3. Three of the four occurrences have named jobs. Local receptor
structure index 0 and the bound pose's structure index are separate.
BindingMT verified the ordered ligand identities and coordinates.
The consumer also checked preparation hashes, the 35 source-to-written
atom pairs, their exclusion coordinates, ligand atom names, element,
formal charge, connectivity, aromaticity and the selected chemical state.
For each call the full bound structure had exactly equal coordinates
before and after evaluation. No docking backend was invoked.

The [geometry control](../devtools/check_181l_pose_geometry.py) used
the original pose arrays, serialized queries and atom maps. A symmetric
eigendecomposition on the centered ring coordinates checked MolSysMT's
SVD plane. All nine results agreed on assignment, distance, orientation,
missing sites, coverage, clashes and decision within the declared
tolerances. No ambiguous boundary was encountered. The
[synthetic controls](../devtools/tests/scientific/test_181l_annotations.py)
include a substituent-only veto, opposite normal, degenerate plane,
changed assignment, displaced receptor and duplicate job/pose pair.

Direct reading with angstrom as application length failed at
`read_site_ensemble` on the first member. Extracting the carrier back
to nm changed 24 of 420 coordinate components across the four occurrences
by at most 4.44e-16 nm. The provider compares these values for exact
equality. The original ZIP reproduced the failure without importing
PharmacophoreMT. The reproduction was posted to
[BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103).
All nine H5BDM bindings passed directly under both policies.

The [original driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/75f431f55e47e2e2ee0650e5330739fd522ece29/devtools/annotate_181l_poses.py)
scoped only the experimental ensemble read to nm. It restored the
caller's policy before loading the query evaluators and annotating
the poses. Two fresh processes produced byte-identical
ledgers, CSV tables and detached workflow attribution. The full native
reports retain policy-specific quantity records. After decoding those
records, maximum absolute differences were 4.44e-16 nm for the ring
centers and 5.55e-17 nm for assigned distances. All other fields outside
the checked length records matched exactly. Each of the nine reports
and the enclosing Ackredit workflow retained eight items and twelve uses.
The readback rendered the same BibTeX under both policies.

### Reproducing the annotation

Use [BindingMT's December 3 comparison](https://git.uibcdf.org/MolI/bindingmt/src/commit/27aa8d0e19ddab075490b8edfb9b95203c2d62b7/devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md)
and the unchanged [0.1 cohort](evidence/receptor_ensemble_bindingmt_01_receiving_20261130.json).
The latter is `phmt-bindingmt-01.VRjeXioH/` under the
[shared data root](validation_collection.md#shared-validation-data-on-ixtlilton).
Its `cohort.json` SHA-256 is
`e922fd6af5e72c9f1b9d5a8217b410d29a294f6b700302b75a784b325eed9d91`.
Use authorized local data. The structures and full pose records stay
outside this repository.

From the source root, with the selected interpreter and workstation
limits, use fresh output directories.

```bash
data=/fast_data_2/MolI/pharmacophoremt/local_data
inputs=../bindingmt/devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03
cohort="$data/phmt-bindingmt-01.VRjeXioH"
out=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export RAYON_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMBA_NUM_THREADS=1
python -B -m devtools.annotate_181l_poses "$inputs" "$cohort" "$out/nm" --unit nm
python -B -m devtools.annotate_181l_poses "$inputs" "$cohort" "$out/angstrom" --unit angstrom
python -B -m devtools.check_181l_pose_geometry "$out/nm" "$out/angstrom"
python -B -m devtools.export_181l_annotations "$out/nm/ledger.jsonl" "$out/poses.csv"
cmp "$out/poses.csv" devguide/evidence/181l_annotations_20261227.csv
```

The two runs at `75f431f55e47e2e2ee0650e5330739fd522ece29` reproduced
their respective rehearsals byte for byte. The archive is
`phmt-181l-bindingmt-annotations-20261227.yewFSyQw/` under the same
shared root. All 38 files passed checksum and group access checks.
Verify the manifest digest, then run `sha256sum --check --quiet SHA256SUMS`
inside that directory. See `README.txt`, `environment.txt`, `inputs.sha256`
and `projection.sha256` for commands, runtime origins, binary and source
hashes. The [exporter](../devtools/export_181l_annotations.py) and
[table tests](../devtools/tests/scientific/test_181l_table.py) accompany
the subsequent documentation commit.

| Evidence | SHA-256 |
| --- | --- |
| Shared SHA256SUMS | `73db24e8ca734753b78e8fa24840e0386252d58c20fa596a10579c9f87728a64` |
| Ledger in either run | `c1f3df08c259044bbd49659162bc2d810690b68f17ab6f237aa94c51bbcc5468` |
| Native nm reports | `93b37996e2ffae9859d60522e081daad6d292faabc318171c467191d27e2518a` |
| Native angstrom reports | `83c68fe4f3c9b31aea1b449a6355a07f6150335a2ffdc5c4075b7f0f356b1475` |
| Review CSV | `1d52c02f110e837b48ae4f5704a30dd83ba96bc357086cccda211f0b341ee42e` |

Repeat these [checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fixed-181l-poses--2026-12-27)
when geometry bindings, query identities, recognition, units or
evaluation change. The [direct readback](#benzene-filter-results--2026-12-27)
supersedes the temporary unit workaround.

## Declared analytical control

Use `[2H]O.[He].[He]` with identical atom mapping in both structures.
Build the ensemble with the native MolSysMT fixture, with atom
indices 0 for deuterium, 1 for oxygen and 2 and 3 for the steric atoms. The
coordinate system is common by construction. All coordinates are in nm and
vary only along x. Both structures use the reference chemical state.

| Structure index | Donor O | Donor D | Steric atom 2 | Steric atom 3 |
| --- | ---: | ---: | ---: | ---: |
| 0, open | 0.00 | 0.10 | 2.00 | 3.00 |
| 1, closed | 1.00 | 1.10 | 0.30 | 1.30 |

Extract the donor and heavy-atom inventories for each structure independently.
Place the complementary acceptor 0.30 nm along the donor direction, with
matching radius 0.05 nm and a fixed exclusion radius of 0.10 nm. This yields
one hypothesis per structure. Check that cross-structure inventory pairing
raises, and persist and reload each query independently before evaluation.

Evaluate two placed poses of the same carbonyl. The acceptor lies at x=0.30
or 1.30 nm, with the carbon 0.12 nm along y. The independent decisions are
derived from the distances to each complementary site and exclusion sphere.

| Pose | Open structure | Closed structure | Supporting structures |
| --- | --- | --- | --- |
| At x=0.30 nm | Required acceptor is within tolerance and exclusions are clear | Required acceptor misses and the pose clashes | 0 |
| At x=1.30 nm | Required acceptor misses and exclusions are clear | Required acceptor matches and clashes at the acceptor | None |

For these complete placed-pose controls, score 1 if any **individual**
structure returns a native match and 0 otherwise. A full positive-site fit
may coexist with a steric clash. Keep each outcome and the supporting
structure indices. The score follows whole-query decisions, with a shared
coordinate system and a separate query for each structure.

The [regression guard](../tests/test_public_receptor_generation.py) uses the expected
centers to 1e-12 nm and asserts the exact identity, match, fit and clash
records. Save the models and verify their structure, state and attribution
on reopening. The synthetic geometry tests the screening contract. BindingMT
[#103](https://git.uibcdf.org/MolI/bindingmt/issues/103) owns receiving the
mapped 181L structures and site; a held-out compound dataset and a declared
retrospective protocol are required for the enrichment stage.

## Analytical result — 2026-11-29

The native receptor builder refused cross-structure inventory pairing. Both
queries reopened with their source structure and state, exclusion construction
record and Ackredit payload. The four evaluations preserved the supporting
structure and the pose identity. The two aggregate scores were 1 and 0. The
second pose had a positive fit of 1 in the closed structure, with a clash
against its steric atom 3.

The focused Receptor run `35fd6e34b1c84f898914787d809402f7` passed. The
initial harness run `351becfd20e64c42b45786ea6200aa3a` expected the source
attribution payload before enabling PharmacophoreMT attribution. The passing
harness enables it inside the application-owned Ackredit session.

The wider source selection passed all 152 receptor-generation, exclusion,
placed-pose and BindingMT handoff cases. Receptor run
`5c0969564a3a4266b15be46be3b3df67` and JUnit agree.

The source worktree started at `4a55184`. Testing used Python 3.14.10 in
`MolI_dev@3.14`, fixed MolSysMT `be9aadc06`, PyUnitWizard `e26492d6`,
ArgDigest `81f1c55` and Ackredit `a95a95bee`. It used one CPU and one
numerical thread, with a 3 GiB per-process address-space limit. Both saved
queries, JUnit and Receptor records are retained in
`build/phmt-receptor-ensemble.m62xFU/`.

| Focused run artifact | SHA-256 |
| --- | --- |
| `receptor-0.json` | `c089b4d110992fd666f0083fe5e2710976afd2aa500dcc1000e9fd5a44fdc9e5` |
| `receptor-1.json` | `ecfdcc8f8b302e00e02e01a956289cdfc2b9f3c366609aefafda00b0e82c2877` |

## Independent receiving of the archived 181L pilot — 2026-11-29

The archived ElastNetMT pilot contains the 181L reference and three sampled
structures, a native BindingSite and four resolved regions. The receiver
verified 19 pilot files and the screen ledger by SHA-256. The screen report
references the exact pilot report and input query hashes. The bundled 181L
PDB also matched the source hash declared by the site. The receiver reopened
the 4 × 1,441 atom coordinates, checked the atom maps and source site identity,
and rebuilt the 35 excluded-volume spheres for each receptor structure. Each
sphere matched the center and radius of its saved query. The six benzene atoms
retain their coordinates across the four structures within `1e-13 nm`.
[ElastNetMT pilot](https://git.uibcdf.org/MolI/elastnetmt/src/commit/b61276ffaa2601f633024c8e9718cff8abf22666/devguide/anm_sampling_plan.md#181l-archive-site-projection-and-exclusion-pilot)

All four observed benzene controls matched. Each receptor's shifted control
retained fitted coverage 1 and was refused by one exclusion clash. An
independent geometric calculation reproduced the archived 512 decisions per
arm and the group aggregation. Native rechecks evaluated poses 39 and 242
against every structure. The supporting indices were `[0, 2]` for 39 and
`[2, 3]` for 242.

| Archived comparison | Static | Ensemble | Matched in both | Static only | Ensemble only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Assigned pose decisions | 204 | 203 | 200 | 4 | 3 |
| Groups with any complete match | 81 | 81 | 80 | 1 | 1 |

The archive uses 512 evaluations in each arm and one assigned receiver
structure per pose in the ensemble arm. Each group of four covers all four
structures. This is a fixed-benzene geometric pilot. The compound benchmark
needs receptor-independent pose generation, a declared aggregation and
cutoff, and held-out experimental labels. The general mapped-ensemble export
continues under [BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103).

The receiver used Linux/Python 3.14.10 in `MolI_dev@3.14`, with
PharmacophoreMT source rooted at `e436f76`, MolSysMT `be9aadc06` and
PyUnitWizard `e26492d6`. BindingMT came from its local `9442a721` wheel,
SHA-256 `876db21e70d82e5cad7392bc48b225bd55b23fec44327fefb5ed798d08d23e71`.
The ElastNetMT reader used `b61276f` with the verified Rust binary from its
local qualification. One CPU, one numerical thread and a 3 GiB
per-process limit were used. The measured replay took 5.23 s and peaked
at 288,660 KiB RSS. Repeating with an angstrom policy produced identical JSON.
Adding one byte to a copied query file triggered the checksum refusal.

The verified archives, reader preflight and raw output are in
`build/phmt-181l-receiving.vMMbr7/`. Replay with the task-owned interpreter:

```bash
run=build/phmt-181l-receiving.vMMbr7
"$run/venv/bin/python" -IB devtools/receive_181l_site_pilot.py "$run/pilot" "$run/screen"
```

[Receiver](../devtools/receive_181l_site_pilot.py) ·
[Measured receipt](evidence/receptor_ensemble_181l_receiving_20261129.json)

## L99A compound panel admission — 2026-11-29

The Shoichet Lab model-systems page links a workbook of experimentally
tested compounds. Its first worksheet refers to the apolar T4 lysozyme L99A
cavity used in 181L. The source lists binders and compounds whose binding was
undetectable under the experimental conditions. The rows cite several
studies. Keep the assay, method and conditions attached to each compound.
For example, Graves et al. describe thermal measurements at 1–10 mM for
potential ligands. Their discussion describes the detection limits imposed by
solubility and spectral interference. [Shoichet Lab workbook source](https://bkslab.org/projects/model_systems#table_data) ·
[Graves et al. (2005)](https://doi.org/10.1021/jm0491187)

The audit reads rows 5–72 and 81–149 from the frozen L99A sheet. All 137
SMILES parsed with RDKit. All have distinct canonical isomeric SMILES.
Rows 117 and 118 are stereoisomers and share a canonical SMILES when the
stereochemistry is omitted. Both have the source label `binding_not_detected`.
Normalized ZINC IDs are distinct when available. Row 83 has a usable SMILES
and no ZINC ID. The row-level ledger preserves the original fields, including
source references and missing values. The counts describe the candidate panel
at data intake, before experimental-label review or pose preparation.

| Label assigned by the source | Rows |
| --- | ---: |
| Binder | 68 |
| Binding undetectable under the reported conditions | 69 |

Kamenik et al. independently confirmed 18 binders among 33 candidates selected
from a docking screen, using thermal shifts at 100 µM and crystallography.
Thirteen binders have deposited structures. Use the confirmed ligands as a
possible external positive panel after identity and overlap checks. Keep the
other 15 candidates inconclusive for the binding endpoint unless compound-level
evidence supports a different assignment. The accessible article provides
identifiers for the 18 confirmed ligands. The supplemental PDF could not be
retrieved from the publisher, PMC or Europe PMC in this run. The Kamenik
panel's previous docking selection limits interpretation to that cohort.
[Kamenik et al. (2021), Table 1 and Methods](https://doi.org/10.1073/pnas.2106195118)

### Before screening

1. Freeze a row-level review of the L99A endpoint with chemical identity,
   assay source, conditions and label. Resolve inconsistent identifiers and
   records that lack label support before assigning the test denominator.
   Keep uncertain measurements in the ledger as inconclusive. Record all
   exclusions, including any preparation failures.
2. Keep ligands used to define receptor geometry, site placement or parameter
   settings in the controls. Declare the chemical-series grouping and keep
   control and held-out series disjoint. Group the two audited stereoisomers
   together for splitting and uncertainty estimates. For an external panel,
   compare chemical identity and series with the development inputs.
3. After the mapped export is received, freeze the accepted receptor models,
   positive/exclusion settings, pose-generation seeds, ranking and operating
   cutoffs before evaluating held-out compounds. Generate candidate poses in
   one aligned coordinate system without using a particular receptor
   structure or a test ligand's experimental pose. Reuse the candidate list
   in both arms. Match the number of native pose–query evaluations per
   ligand and declare the assignment schedule and runtime budget in advance.
   Any supplementary comparison that evaluates all poses against every
   receptor also reports its extra evaluations.
4. Only a complete native match in one receptor structure supports that
   ligand. A fully evaluated schedule with no match yields a screening
   negative. A schedule interrupted before it resolves a hit or completes
   remains unresolved. Keep the supporting structure indices, budget and
   failures per ligand. Report early enrichment with tie-aware ranks,
   recovered active series at the same declared false-positive rate,
   discordant ligand pairs and paired uncertainty grouped by series.
   Use only reviewed assay-negative records in the false-positive
   denominator and report unresolved outcomes alongside the paired scores.

The [intake driver](../devtools/audit_l99a_compound_panel.py) and its
[receipt](evidence/receptor_ensemble_l99a_labels_20261129.json) identify the
workbook retrieved on 2026-11-29. Its original bytes and
`candidate-rows.json` are in `build/phmt-181l-labels.WgtveXGN/`. The laboratory
page gives no redistribution terms for the workbook. The repository retains
its source link, hash and aggregate audit. The driver refuses a workbook
whose checksum differs from the frozen copy.

```bash
run=build/phmt-181l-labels.WgtveXGN
build/phmt-181l-receiving.vMMbr7/venv/bin/python -IB \
  devtools/audit_l99a_compound_panel.py "$run/shoichet-model-systems.xlsx"
```

The local audit used Linux, Python 3.14.10 and RDKit 2026.09.2 in
`MolI_dev@3.14`. It took 0.63 s and peaked at 51,892 KiB RSS with one
logical CPU, one numerical thread and a 3 GiB per-process address-space
limit. A repeat produced identical ledger and receipt bytes. A copy with an
extra byte was refused before the ledger was written. This increment concerns
chemical identity and source labels.
Compound preparation, comparative screening and enrichment measurements
remain pending under [PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).

## L99A experimental label review — 2026-11-29

The [cross-reference driver](../devtools/reconcile_l99a_compound_labels.py)
read Table S1 of Xie et al. directly from the ACS supplement. The table
contains 70 entries listed as active and 71 as inactive. The workbook and
the supplement draw on overlapping experimental studies. Their agreement
checks transcription and molecular identity across two compilations of
the same upstream observations. The cross-reference uses
canonical isomeric SMILES. A normalized name identifies an item to review
when structural identity could not be established. The comparison uses the
reported experimental classes and leaves out predicted energies and scores.
[Xie et al., experimental endpoints](https://pmc.ncbi.nlm.nih.gov/articles/PMC5612505/) ·
[ACS supplement](https://doi.org/10.1021/acs.jctc.6b01183.s001)

| Workbook outcome | Binder | Binding not detected |
| --- | ---: | ---: |
| Exact structure and source label agree | 63 | 63 |
| Name matches and identity needs review | 2 | 2 |
| No exact structure or name match | 3 | 4 |

For the 126 exact structure matches, the reported classes all agree. Three
SMILES in Table S1 fail parsing. A fourth SMILES maps the name
3-fluorobenzonitrile to a structure without fluorine. Two workbook entries
each match multiple Table S1 rows. Table S1 encodes D-camphor and DL-camphor
without specified stereochemistry and lists 2-fluoroaniline twice.
The [receipt](evidence/receptor_ensemble_l99a_label_review_20261129.json)
records the row numbers. The local comparison retains the reported names,
structures and labels so that uncertain entries can be checked against the
original experiments.

Mobley et al. provide direct evidence for five workbook entries. The four
positives and one nondetection below follow the experimental column of
Table 4. The thienopyridine identity also matches PubChem CID 9224. This
nondetection is bounded to the reported buffer and tested concentration.
The table and methods both identify 1,2-benzenedithiol in the authors'
article. The thermal results for the first three positives also have
isothermal titration calorimetry at 283 K and crystallographic support in
the same paper. [Mobley et al., Tables 4–5 and §4.2.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC2104542/) ·
[PubChem CID 9224](https://pubchem.ncbi.nlm.nih.gov/compound/9224)

| Workbook row | Compound | Thermal shift (°C) | pH | Thermal readout | Evidence for the label |
| ---: | --- | ---: | ---: | --- | --- |
| 8 | 1-Methylpyrrole | +2.20 | 5.4 | Fluorescence | Binder, 2OU0 and calorimetry |
| 12 | 1,2-Dichlorobenzene | +2.90 | 5.4 | Circular dichroism | Binder, 2OTY and calorimetry |
| 58 | N-Methylaniline | +1.00 | 6.8 | Circular dichroism | Binder, 2OTZ and calorimetry |
| 10 | 1,2-Benzenedithiol | +2.50 | 3.0 | Fluorescence | Binder by thermal shift |
| 81 | Thieno[2,3-c]pyridine | −0.40 | 6.8 | Circular dichroism | Binding not detected at 2.5 mM, in 50 mM KCl and 38% (v/v) ethylene glycol |

Reserve the complete eight-member series from Merski et al. for geometry
controls because the 181L work uses its benzene, n-butylbenzene and
n-hexylbenzene complexes to calibrate the receptor. A connectivity check
found all eight ligands in the workbook. The reserve applies to sec-butylbenzene
with unspecified stereochemistry as well. Complete the leakage review
against the receptor structures used in the final benchmark. The current five
directly reviewed labels are suitable assay anchors. They provide only one
experimentally supported negative, which leaves the held-out false-positive
denominator to be established. The next review can use the L99A ligand and
decoy structure drawings in Tables S2 and S4 of Graves et al.
[Merski et al., PDB 4W52–4W59](https://pmc.ncbi.nlm.nih.gov/articles/PMC4413287/) ·
[Graves et al., ACS supplement](https://doi.org/10.1021/jm0491187.s001)

The original supplements, the Mobley article and the comparison ledger
`label-review-rows.json` are under `build/phmt-l99a-review.puFNPHI1/`.
The ACS supplements were acquired on 2026-11-29 and carry CC BY-NC 4.0.
The Xie SHA-256 is in the receipt. The Graves supplement SHA-256 is
`f73ec338e42c0460497a55ac13c2c402a8e190c94d3637f6e6b24300aadc63f3`.
The Mobley article was acquired from the coauthor's laboratory page and has
SHA-256 `cc67c7e21c5ff249d127d8ab1f79efafb06b854f3f4d6fc73c11922875de908b`.
[Chodera Lab publication entry](https://www.choderalab.org/publications/2014/4/26/predicting-absolute-ligand-binding-free-energies-to-a-simple-model-site)

```bash
run=build/phmt-l99a-review.puFNPHI1
PYTHONPATH="$run/pypdf-7.2.0-py3-none-any.whl" \
  build/phmt-181l-receiving.vMMbr7/venv/bin/python -PB \
  devtools/reconcile_l99a_compound_labels.py \
  build/phmt-181l-labels.WgtveXGN/candidate-rows.json "$run/ct6b01183_si_001.pdf"
```

The audit ran on Linux with Python 3.14.10, RDKit 2026.09.2 and pypdf
7.2.0. The task-owned wheel has SHA-256
`5edb9b033dd55cecead9303370e6854c1a3b979669bde1c46024cde0228405b1`.
One logical CPU, one numerical thread and a 3 GiB per-process address-space
limit were used. The successful audit took 1.23 s and peaked at 77,376 KiB RSS.
A repeat reproduced the receipt and ledger bytes. Modified copies of both
inputs were refused. A controlled opposite-label pair was recorded as a
label conflict.

## Primary L99A assay panel — 2026-11-29

Graves et al. explicitly report eight newly tested L99A compounds from
Table 3, items 5–10, 13 and 19. Table 5 contributes twelve compounds from
the L99A column. The authors report undetectable binding for both sets.
Visual review matched the twenty primary diagrams to Table S4. The verifier
checks each transcribed structure against the frozen workbook. The compounds
account for workbook rows 122–141. Table 5 draws on two
protein variants. The cross-reference uses only the apolar L99A column.
[Graves et al., Tables 3 and 5 and Experimental Section](https://pmc.ncbi.nlm.nih.gov/articles/PMC1557646/) ·
[Table S4, ACS supplement](https://doi.org/10.1021/jm0491187.s001)

The primary drawing for row 123 verifies the fluorine and its position
relative to the nitrile. That resolves the identity discrepancy reported in
the Xie cross-reference. Row 138 is pterin. Its Table 5 and S4 drawings
depict the lactam, and the workbook uses the hydroxy tautomer. RDKit
canonicalization verifies the same parent compound. Preserve both
representations and record the chemical state chosen during preparation.
The other nineteen Graves compounds match as exact canonical structures.
[Graves et al., Tables 3 and 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC1557646/) ·
[PubChem pterin](https://pubchem.ncbi.nlm.nih.gov/compound/135398660)

| Directly reviewed study | Binders | Binding not detected |
| --- | ---: | ---: |
| Graves et al. (2005) | 0 | 20 |
| Mobley et al. (2007) | 4 | 1 |
| Combined assay panel | 4 | 21 |

The four positives are the Mobley measurements documented above. The
Graves study measured thermal denaturation for neutral compounds within
the study's reported range of 1–10 mM. The study gives compound-specific
buffers and reports at least two measurements per compound. The receipt
retains the reported pH for each compound. Exact compound-level assay
concentrations in the Graves study remain unavailable. The Mobley
nondetection remains a separate assay observation at 2.5 mM. The twenty-one
nondetections are candidates for the false-positive denominator. In a
complete 21-negative evaluation, one false positive would change the rate
by about 4.8 percentage points. The negative set is enriched for prior
docking hits by design and refers to the reported assay conditions.

The panel contains 25 distinct compounds. It excludes the eight reserved
Merski geometry controls. This evidence defines a reproducible assay panel
for development. The held-out benchmark still needs the final receptor
inputs and leakage review. Broaden the reviewed binder evidence before
comparing chemotype recovery. Use the original docking selection only
as provenance and generate fresh poses for each arm of the comparison.

The [assay manifest](evidence/receptor_ensemble_l99a_assay_anchors_20261129.json)
records the source rows, identities, experimental labels and archived diagram
URLs and hashes. The [verifier](../devtools/verify_l99a_assay_anchors.py)
checks the drawings' archive, both papers, the workbook intake, structure
assignments and unique panel membership. It reads the reserved control
rows from the earlier label review and checks for overlap.
The original Graves HTML and twenty diagrams are in
`build/phmt-l99a-graves.4OHQXigg/`. The retained HTML was retrieved from
PubMed Central on 2026-11-29. The PDF supplement and the Mobley article
remain in `build/phmt-l99a-review.puFNPHI1/`.

```bash
build/phmt-181l-receiving.vMMbr7/venv/bin/python -IB \
  devtools/verify_l99a_assay_anchors.py \
  build/phmt-181l-labels.WgtveXGN/candidate-rows.json \
  devguide/evidence/receptor_ensemble_l99a_label_review_20261129.json \
  build/phmt-l99a-graves.4OHQXigg build/phmt-l99a-review.puFNPHI1
```

The measured verification used Python 3.14.10 and RDKit 2026.09.2 in
`MolI_dev@3.14`, one logical CPU, one numerical thread and a 3 GiB
per-process address-space limit. It took 0.22 s and peaked at 53,700 KiB RSS.
Table S4 was rendered locally with pypdfium2 5.15.2.
Replay reproduced the manifest byte for byte. The verifier refused a changed
diagram, a changed review receipt, the fluorine-free structure for row 123
and an unrelated structure for row 138.

## Kamenik positive-panel expansion — 2026-11-29

Table 1 reports 18 binders from 33 candidates previously selected by
docking. Thirteen have deposited X-ray complexes. The audit checked the
accession, article DOI, L99A mutation and modeled ligand for each complex.
It checked two wwPDB Chemical Component Dictionary SMILES for each ligand
against the deposited InChIKey. The dictionary describes chemical identity.
The coordinates serve as evidence of the deposited complex and are
reserved from candidate pose generation. [Kamenik et al., Table 1 and Figure 4](https://doi.org/10.1073/pnas.2106195118) ·
[wwPDB Chemical Component Dictionary](https://west.wwpdb.org/data/ccd)

The label for 1-phenylpyrrole comes from differential scanning fluorimetry
at 100 µM with a reported shift of +0.92 °C. PubChem maps the tested
`ZINC01519708` to CID 12480. The other four thermal-only rows, 6, 7, 8
and 15, were unresolved in that receiving pass. The article's fifteen
unconfirmed candidates carry no assay-negative label in the panel.
[Kamenik et al., Table 1 and Methods](https://doi.org/10.1073/pnas.2106195118) ·
[PubChem CID 12480](https://pubchem.ncbi.nlm.nih.gov/compound/12480) ·
[Subsequent thermal identity review](#kamenik-thermal-identity-review--2026-12-01)

The 14 verified identities are distinct. None has an exact InChIKey match
in the 137-compound workbook or the primary assay panel derived from it.
Reserve the following six cases before using the remaining compounds for
comparative screening:

- `7LOF` and `7LX7` were checked against the modeled F helix and site
  geometry. The upstream probe-size study also used the other two open
  complexes, `7LX6` and `7LOJ`. These four remain geometry controls for the
  downstream comparison. [ElastNetMT 181L geometry](https://git.uibcdf.org/MolI/elastnetmt/src/commit/c4384bb7c0000dd018f828e07648e0cc2d9d5c18/devguide/anm_sampling_plan.md#fitted-mixtures-and-held-out-crystal-structures)
- `7LX9` and `7LXA` carry acyclic hydrocarbon side chains on benzene.
  Keep them with the Merski control series to avoid testing close
  analogues of the receptor geometry controls. [Merski et al.](https://doi.org/10.1073/pnas.1500806112)

| Added candidate evidence | Compounds |
| --- | ---: |
| Closed cavity in the crystal | 4 |
| Intermediate cavity in the crystal | 3 |
| Thermal shift, cavity state unmeasured | 1 |

The eight additions bring the proposed pool to 12 binders and 21 binding
nondetections. Crystal assignments support candidate selection and
independent geometric checks. The open state still needs ligands whose
identities and complex structures are disjoint from the geometry controls.
The final chemical-series review depends on which structures and site
models are delivered. The pool joins selected compounds from several
experiments, with assay conditions retained per source. Its composition
does not estimate enrichment across the original docking library.

The [audit driver](../devtools/audit_l99a_kamenik_binders.py) reads the
earlier workbook ledger and assay manifest. The
[receipt](evidence/receptor_ensemble_l99a_positive_expansion_20261129.json)
records the source-to-identity mapping, original URLs and SHA-256 hashes for
the 13 complexes, 13 dictionary files and PubChem responses acquired on
2026-11-29. The original files are under
`build/phmt-l99a-kamenik.LcgaaLg2/`. The wwPDB archive policy dedicates its
data files to the public domain under CC0 1.0. [wwPDB Usage Policies](https://www.wwpdb.org/about/usage-policies)

```bash
build/phmt-181l-receiving.vMMbr7/venv/bin/python -IB \
  devtools/audit_l99a_kamenik_binders.py build/phmt-l99a-kamenik.LcgaaLg2 \
  build/phmt-181l-labels.WgtveXGN/candidate-rows.json \
  devguide/evidence/receptor_ensemble_l99a_assay_anchors_20261129.json
```

The local audit used Python 3.14.10, Gemmi 0.7.5 and RDKit 2026.09.2.
It took 0.39 s and peaked at 58,588 KiB RSS with one logical CPU, one
numerical thread and a 3 GiB per-process address-space limit.
Replay reproduced the receipt byte for byte. The audit refused an altered
PDB citation, mismatched CCD identity and altered PubChem response.

## Independent indole geometry check — 2026-11-29

Spiliopoulou et al. measured L99A in the apo state and after 1 s and 10 s
of indole soaking. The deposits contain an apo structure (`9R4F`) and two
complexes (`9R4G`, `9R4H`). The study describes an expansion of the cavity
with movement of the F helix. The indole CCD also matches workbook row 50
and the historical complex `185L`. Those structures support one distinct
binder. The resulting candidate pool has **13 binders and 21 compounds
without detectable binding**. Preserve the indole ring series across
the eventual chemical-series split. The reviewed Graves assay includes
3-(methoxymethyl)-1H-indole, workbook row 136, as a nondetection.
[Spiliopoulou et al., Figure 6](https://doi.org/10.1038/s42004-025-01784-9) ·
[9R4G](https://www.rcsb.org/structure/9R4G) ·
[9R4H](https://www.rcsb.org/structure/9R4H) ·
[185L](https://www.rcsb.org/structure/185L)

Use the [existing MolSysMT alignment procedure](https://git.uibcdf.org/MolI/elastnetmt/src/commit/c4384bb7c0000dd018f828e07648e0cc2d9d5c18/devguide/anm_sampling_plan.md#experimental-calibration-of-the-181l-cavity)
with chain A and alternate location A in each crystal. Select the 149 common
Cα atoms outside the F helix by residue number and identity. Align to
`4W52` on those atoms, then measure the F-helix RMSD over residues 107–115
against the closed `4W52`, intermediate `4W57` and open `4W59` references.
The reported Ala99–Ala112 Cα distance is invariant to the alignment.
[Merski et al.](https://doi.org/10.1073/pnas.1500806112)

| Crystal | Ala99–Ala112 Cα (Å) | RMSD to closed (Å) | RMSD to intermediate (Å) | RMSD to open (Å) |
| --- | ---: | ---: | ---: | ---: |
| 9R4F, apo | 10.515 | 0.225 | 1.892 | 2.593 |
| 9R4G, indole at 1 s | 12.276 | 1.594 | 0.690 | 1.895 |
| 9R4H, indole at 10 s | 12.282 | 1.691 | 0.703 | 1.947 |
| 185L, historical indole | 11.342 | 0.913 | 1.269 | 2.263 |

The matched indole complexes expand the Cα separation by 1.761 and 1.767 Å
and are closest to the intermediate reference in this comparison. The
historical indole complex is closest to the closed reference. The structural
observations apply to their crystallization and soaking conditions. The
nearest reference describes the backbone in this metric. Solvent
connectivity and the recovery of verified binders by screening remain
unmeasured. The two time points keep a single compound-level label.

A follow-up preprint reports an open F-helix state in indole-bound
structures. Individual holdings queries on 2026-11-29 reported `HPUB`
for all ten accessions `29NF`–`29NO`. The coordinate downloads returned
HTTP 404. Revisit the deposited models after release before adding
open-state evidence. The Kamenik thermal identity search in that pass
encountered HTTP 403 on the public legacy ZINC records and the preprint PDF.
[Serial-crystallography preprint](https://doi.org/10.64898/2026.03.26.714466) ·
[wwPDB publication hold policy](https://www.wwpdb.org/documentation/journals) ·
[Subsequent thermal identity review](#kamenik-thermal-identity-review--2026-12-01)

The [geometry driver](../devtools/audit_l99a_indole_geometry.py) and its
[receipt](evidence/receptor_ensemble_l99a_indole_geometry_20261129.json)
record the source files, cavity-reference distances and the earlier panel
hashes. The original wwPDB coordinates, CCD, individual holdings replies
and follow-up preprint are in `build/phmt-l99a-open.9Ls3V6m4/`.
The preprint SHA-256 is
`58f1dd2ef94280427ee7f837f336e8160754351d53cae38ed24b7060ee4f110a`.
The coordinate and CCD files are wwPDB archive data under CC0 1.0. The
preprint carries CC BY-NC-ND 4.0.
[wwPDB usage policy](https://www.wwpdb.org/about/usage-policies) ·
[Preprint archive](https://pure.mpg.de/rest/items/item_3702724_1/component/file_3702725/content)

```bash
build/phmt-181l-receiving.vMMbr7/venv/bin/python -IB \
  devtools/audit_l99a_indole_geometry.py build/phmt-l99a-open.9Ls3V6m4 \
  build/phmt-181l-labels.WgtveXGN/candidate-rows.json \
  devguide/evidence/receptor_ensemble_l99a_assay_anchors_20261129.json \
  devguide/evidence/receptor_ensemble_l99a_positive_expansion_20261129.json
```

The audit used Linux, Python 3.14.10, MolSysMT `be9aadc06`, PyUnitWizard
`4b68ca4`, Gemmi 0.7.5 and RDKit 2026.09.2. It used one logical CPU, one
numerical thread and a 3 GiB per-process address-space limit. The
measured audit took 5.12 s and peaked at 325,364 KiB RSS.
Replay produced identical output under the default units and an
angstrom/femtosecond policy. An independent Gemmi and NumPy calculation
matched the distances and RMSDs within `1e-6 Å`. The driver refused a changed
holdings receipt.

## Receptor-independent candidate poses — 2026-11-29

The preparation driver consumes the three frozen assay and identity
receipts. The panel has 13 binders and 21 binding nondetections.
Each compound uses its audited chemical graph with explicit hydrogens.
For pterin, the input uses the lactam drawn in the Graves primary source.
The assay receipt retains the workbook hydroxy tautomer alongside it.
The 34 prepared graphs have zero formal charge in this chosen
representation. This policy supplies one declared chemical state per
compound. The source assays retain their own conditions.

RDKit ETKDGv3 generates up to four starting conformers per compound. The
seed derives from the compound's InChIKey and a fixed seed value, with
one thread, explicit chirality enforcement, 100 embedding attempts per
conformer and RMSD pruning disabled. The driver records the returned
conformer count and preserves an unresolved embedding failure in the
ledger. The generator receives neither receptor coordinates nor
experimental ligand coordinates. [RDKit distance geometry](https://www.rdkit.org/docs/source/rdkit.Chem.rdDistGeom.html)

Each conformer is centered on the arithmetic centroid of its heavy
atoms. Every compound uses the same 96 placements, with conformer
indices cycled in order. NumPy PCG64 seed `20261129` supplies quaternion
orientations and offsets. The first four centroids sit at the origin.
The remaining centroids sample a ball of radius 1.5 Å. SciPy turns the
quaternions into proper rotations. The receipt keeps the seed, schedule
hash and occurrence ordering. [SciPy rotations](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.from_quat.html)

The resulting coordinates are expressed in a site-relative Cartesian
system. The origin represents the common site anchor to be resolved in
the mapped export. Apply one verified rigid transformation to the whole
bundle before screening the static and ensemble queries. Use the same
transformed poses in both arms. The 96 placements are a fixed development
budget. The held-out protocol still needs the final mapped inputs, explicit
assignment of native pose–query evaluations and the ranking and cutoff
declaration.

All 34 compounds produced four conformers and 96 saved structures.
MolSysMT wrote and reopened 34 native `.h5msm` files with **3,264 poses**.
The reader reproduced structure IDs and coordinates in order, the expected
heavy-atom centroids and each conformer's bond lengths within `1e-10 Å`.
The round trip preserved the canonical isomeric SMILES of each prepared
state.

The [driver](../devtools/prepare_l99a_candidate_poses.py) and
[scientific receipt](evidence/receptor_ensemble_l99a_candidate_poses_20261129.json)
preserve the input hashes and coordinate digests rounded to `1e-10 Å`.
The local bundle in `build/phmt-l99a-poses.gMcO0LbE/panel/` contains the
native files, full placement schedule, portable Ackredit capture and
`files.json` with SHA-256 for that particular archive. Native HDF5
serialization may produce different file bytes on a repeat. The scientific
receipt checks the normalized coordinates and ordered chemistry.

```bash
build/phmt-181l-receiving.vMMbr7/venv/bin/python -IB \
  devtools/prepare_l99a_candidate_poses.py build/l99a-candidate-poses
```

The measured preparation used Linux/Python 3.14.10, MolSysMT
`be9aadc06`, RDKit 2026.09.2, NumPy 2.5.5 and SciPy 1.18.1.
It took 13.17 s and peaked at 241,876 KiB RSS with one logical CPU, one
numerical thread and a 3 GiB per-process address-space limit.
A full replay under an angstrom/femtosecond policy reproduced the
scientific receipt byte for byte. All 74 file hashes verified across the
two bundles. PharmacophoreMT's native ligand feature extraction returned
the same participant sets for structures 0 and 95 of each compound.
The driver refused to overwrite an existing bundle.

## Matched pose and query schedule — 2026-11-29

The plan enumerates the same 96 saved structure indices in both arms
for every compound. The static arm assigns all 96 placements to its
single reference query. The ensemble arm assigns each placement to one
accepted query. A four-structure plan assigns 24 poses per query, including
six from each conformer and one of the four centered poses. With 34
compounds the budget is **3,264 planned evaluations per arm**.

The assignment uses the InChIKey and seed `194`. It allocates each
conformer's placements as evenly as possible to the available query slots.
Remainders rotate across successive conformers. The assignment distributes
the centered placements across available slots before shuffling the
remaining placements. Each arm consumes its assigned poses in their
original order. The planner reads the frozen pose receipt and verifies its
hash. Its decisions use pose identities and conformer counts.

The ranking score is the number of complete native matches divided
by the number of planned evaluations. A complete match earns credit only
when the same native query returns `matched`. An earlier match resolves
the binary hit status. The ranking score resolves when all planned
evaluations resolve. The result keeps failed and missing indices
separately, exposes the supporting slots and gives the score range that
the unresolved decisions could still produce. The execution ledger will
record elapsed time per compound and arm. Freeze the final handling of a
time limit and the operating cutoffs before the held-out run.

This is a schedule for the prepared panel and four pilot slots. The slot
numbers refer to each arm independently. For the comparison, bind the
static slot to the prepared reference and the ensemble slots to verified
structure, chemical-state and query identities in deterministic order.
Use one verified transformation to the common site coordinates.

The [planner](../devtools/plan_l99a_pose_queries.py) and
[receipt](evidence/receptor_ensemble_l99a_pose_query_plan_20261129.json)
identify the full assignment in
`build/phmt-l99a-schedule.neHlpRW0/plan-4.json`.
Four focused checks cover exact balance, uneven slot counts, incomplete
decisions, duplicate or wrong-slot rows and the archived native veto.
For diagnostic benzene poses 39 and 242, the archived static query matches
only the first while slots 1 and 2 match only the second. The rejected
pose in each arm retains fit 1 and a clash. Each complete two-pose score
is 0.5. This control uses previously measured native decisions.

```bash
python -IB devtools/plan_l99a_pose_queries.py 4 --plan-output build/l99a-plan-4.json
python -B -m unittest discover -s devtools/tests -p test_l99a_pose_query_plan.py
```

The planner used Python 3.14.10 in `MolI_dev@3.14`. Generation took
0.10 s and peaked at 21,772 KiB RSS with one logical CPU and a 3 GiB
per-process address-space limit. A repeat reproduced the complete
assignment and receipt byte for byte. BindingMT #103 still owns the mapped
ensemble required for evaluating the held-out panel.

## Native replay of the matched budget — 2026-11-30

The development replay uses the first 96 translations in the verified 181L
archive, in archived order. Both arms receive the same placed benzene
structure at each index. The static arm uses archived query 0 throughout.
For the ensemble, seed `194` and identity `181L:benzene:archived` distribute
the translations of one conformer evenly across the four archived query slots.
Each slot retains the archived query hash and the mapped site, region,
structure and chemical-state identities. The ledger records the assigned query
for every native `PoseEvaluator` call and checks that the placement retains the
expected coordinates and that the source benzene remains intact.

| Arm | Native evaluations | Evaluations per query slot | Matched poses | Match fraction |
| --- | ---: | --- | ---: | ---: |
| Static | 96 | `[96, 0, 0, 0]` | 16 | 16/96 |
| Ensemble | 96 | `[24, 24, 24, 24]` | 14 | 14/96 |

All 192 native statuses, fit values, missing essential sites and clash counts
matched direct distance calculations for the assigned query. Both arms matched
14 of the same translations, and only the static arm matched two others.
The complete ledger contains zero failed or missing evaluations. The run
checks geometry and evaluation accounting on one benzene conformer. The
prepared panel remains unevaluated. BindingMT #103 owns the mapped export
needed to verify the common site transformation and bind the receptor queries.
Freeze the held-out cohort, cutoffs and time-limit policy before its execution.

The replay used the [archived 181L inputs](#independent-receiving-of-the-archived-181l-pilot--2026-11-29)
and Python 3.14.10 via their task-owned interpreter backed by `MolI_dev@3.14`.
The source base was `e2f683c` with the receiving helper extraction and new
driver in this increment. MolSysMT `be9aadc06`, PyUnitWizard `e26492d`,
ArgDigest `39e10ff`, SMonitor `39b93d4`, Ackredit `a95a95b`, BindingMT
`9442a721` and ElastNetMT `b61276f` were used. Native matching used NumPy
2.5.5 and SciPy 1.18.1. Driver and receiver SHA-256 values were
`69f990cf7f1f5af47b49cfb83723041626054fbbb33b4f19e44cc91a99367600` and
`44b65dee46deecfdb2fd3b0ffc855e2ac2c377e1c56a03011b3307c9a210e917`.

| Unit policy | Whole-process elapsed (s) | Peak RSS (KiB) | Static evaluator (s) | Ensemble evaluator (s) |
| --- | ---: | ---: | ---: | ---: |
| Default | 9.27 | 275,488 | 2.337 | 2.407 |
| Angstrom and femtosecond | 9.41 | 275,772 | 2.322 | 2.389 |

Both runs used one logical CPU, one numerical thread, low CPU and I/O priority,
a 3 GiB per-process address-space limit and a 60 s process limit on a Linux
7.0.0 workstation with an Intel Xeon E5-2630 v4. Times describe this replay.
The angstrom run reproduced the receipt, ledger and attribution byte for byte.
The earlier receiving command also reproduced its own receipt byte for byte.
A deliberate invalid molecular source produced a ledger row with its native
error code and stage. The summary marked its score unresolved.
Raw logs and timing samples are in `build/phmt-l99a-native.6IQMho1V/`.

```bash
run=build/phmt-181l-receiving.vMMbr7
"$run/venv/bin/python" -IB -m devtools.replay_l99a_native_pilot \
    "$run/pilot" "$run/screen" build/l99a-native-replay
```

[Replay driver](../devtools/replay_l99a_native_pilot.py) ·
[Measured receipt](evidence/receptor_ensemble_l99a_native_pilot_20261130.json) ·
[Decision ledger](evidence/receptor_ensemble_l99a_native_pilot_decisions_20261130.json.gz) ·
[Captured attribution](evidence/receptor_ensemble_l99a_native_pilot_attribution_20261130.json)

## Held-out cohort and comparison protocol — 2026-11-30

The cohort rule groups compounds by exact RDKit Bemis–Murcko scaffold,
retaining atom and bond types. It removes stereochemistry before selecting
a canonical tautomer for grouping. Acyclic compounds use the entire resulting
canonical graph. The rule leaves the prepared chemical states unchanged.
The development references are the eight Merski compounds, six previously
reserved Kamenik compounds and indole from the geometry check. Any candidate
sharing a reference's series stays in development regardless of assay label.
[Bemis and Murcko](https://pubmed.ncbi.nlm.nih.gov/8709122/) ·
[RDKit implementation](https://www.rdkit.org/docs/source/rdkit.Chem.Scaffolds.MurckoScaffold.html)

| Partition | Binders | Binding not detected | Series |
| --- | ---: | ---: | ---: |
| Development from the prepared pool | 9 | 6 | 2 |
| Candidate test cohort | 4 | 15 | 16 |

The two overlapping series are the single benzene scaffold and indole.
The latter includes the indole binder and the Graves nondetection for
3-(methoxymethyl)-1H-indole. The receipt identifies each candidate's assay
evidence, chemical state, exact series key and any matching geometry controls.
The cohort is small. Each binder accounts for 25 percentage points of observed
binder recovery and each nondetection for about 6.7 points of false-positive
rate. Different exact scaffolds can still be chemically related. Interpret
the comparison within this reviewed assay panel.

### Execution and analysis rules

- **Budget.** Evaluate 96 placements in archived structure-index order per
  compound per arm, with one assigned query per placement. That is 1,824
  evaluations per arm for the current candidate cohort. After shared pose
  placement and query construction, accumulate elapsed wall time for native
  calls separately by compound and arm. Check the 30 s dispatch limit before
  each call. Keep the result of an in-flight call that finishes after it. Preserve
  any later undispatched poses as missing. Keep attempted failures separately.
  Continue after a match within the same budget.
- **Fixed hit and rank.** An observed complete native match makes the binary
  hit positive. Mark an exhausted, failure-free schedule with zero matches
  negative. Keep remaining cases unresolved. Rank complete schedules by
  their number of whole-query matches divided by 96. Preserve ranking bounds
  for incomplete schedules. Keep the full cohort denominators for the binary
  binder-recovery and false-positive rates, with lower and upper bounds from
  unresolved compounds. Report discordant compound IDs by assay label for
  pairs with two resolved binary calls and count unresolved pairs.
- **Ranking and recovery at comparable false-positive rates.** Use the existing
  tie-aware `enrichment_factor` in the top `ceil(0.20 × N)` ranks. The current
  full cohort gives four ranks. For the matched-rate analysis, require a
  positive match count and use the smaller of 10% and the two arms' false-positive
  rates when accepting all their positive scores. Descend by score and use the
  same independent inclusion probability for each entry in the cutoff tie.
  Choose that probability to use the remaining false-positive allowance. Report
  the achieved rate, expected binder recovery and expected active-series
  recovery. In the partial tie, an as-yet unrecovered series with `m` binders
  and common inclusion probability `p` receives expected recovery
  `1 - (1 - p)^m`. This interpolation is an analysis rule. The fixed native-hit
  cutoff remains one whole-query match.
- **Paired uncertainty.** Report ranking and matched-rate metrics on the full
  cohort when both arms complete. If either arm has incomplete ranks, show
  any metric on the jointly complete compounds with their own denominators
  as a secondary result. A subset needs both labels to estimate comparisons.
  Resample whole scaffold series with replacement in 2,000 paired draws with
  seed `20261130`. Use the same sampled compounds in both arms, recompute the
  matched rate in each draw and report the percentile 95% intervals for
  ensemble-minus-static differences in enrichment and binder recovery.
  Retain the count of resamples missing an assay class.

Before execution, receive the mapped receptor export from BindingMT #103.
Review the ligands behind every receptor or setting used for development and
apply the same series rule to any additional controls. Record any further
exclusions with their input evidence. Freeze the accepted query identities,
positive and exclusion settings, static reference slot, ensemble order and
one common site transformation. The receipt records the current cohort before
that receptor-dependent review. No candidate was screened in this increment.

The [planner](../devtools/plan_l99a_held_out.py) verifies six source hashes,
including the [source ledger](#l99a-compound-panel-admission--2026-11-29)
and the [matched schedule](#matched-pose-and-query-schedule--2026-11-29).
The proposed cohort and declared cutoffs are in the
[protocol receipt](evidence/receptor_ensemble_l99a_held_out_protocol_20261130.json).
Python 3.14.10 and RDKit 2026.09.2 in `MolI_dev@3.14` reproduced that receipt
byte for byte. The first run took 0.49 s and peaked at 77,148 KiB RSS with
one CPU, one numerical thread and a 3 GiB per-process limit. The driver
refused a modified workbook ledger before generating a protocol. Six
cohort and assignment tests and 44 existing validation-metric cases passed.
The 19 candidate pose files matched their recorded SHA-256 digests.

```bash
python -IB devtools/plan_l99a_held_out.py \
    build/phmt-181l-labels.WgtveXGN/candidate-rows.json
python -B -m unittest discover -s devtools/tests -p 'test_l99a*.py'
```

## Paired analysis of native decisions — 2026-11-30

The analysis reads the frozen protocol and three input files. The run's
cohort file binds the protocol and placement plan by their SHA-256 values.
Its compound list can contain only members from the proposed test partition.
The analyzer regenerates the placement plan for the stated ensemble size and
checks the decoded plans for equality. Each pose decision must belong to the
bound member, arm, structure index and assigned query slot.

| File | Analysis fields |
| --- | --- |
| `cohort.json` | `protocol_sha256`, `plan_sha256`, `compound_ids` |
| `plan.json` | Schedule written by `plan_l99a_pose_queries.py --plan-output` |
| `native-decisions.json` | `cohort_sha256`, `compounds` keyed by compound ID and then by `static` or `ensemble` |

Each arm's rows use `pose_structure_index`, `query_slot` and `status` from
the native replay ledger. A compound, arm or placement with no row remains
unattempted. Failed rows remain distinct from missing rows. The analyzer
emits the four input hashes, per-compound outcomes and score bounds, full
denominator binary rates, and the jointly complete ranking comparison.
It reports the matched false-positive rate and expected recovery by chemical
series. The paired bootstrap reports usable and single-class draws as well
as the intervals for ensemble-minus-static differences.

The analytical controls cover the cutoff tie, identical arms, a shared
false-positive rate of zero, failure and interruption, and changed bound
inputs. At a 10% matched rate, a tie containing two binders from one series
and one nondetection grants each a 0.2 inclusion probability. The measured
expectations are 0.4 binders and 0.36 recovered series. Identical arms have
zero-width paired difference intervals. The compound panel awaits the
mapped receptor export and bound queries. The timed dispatch policy still
needs to be exercised in the run that produces the native decisions.

```bash
python -B -m devtools.analyze_l99a_screen cohort.json plan.json native-decisions.json
python -B -m unittest discover -s devtools/tests -p 'test_l99a*.py'
```

The task-owned Python 3.14.10 interpreter backed by `MolI_dev@3.14` passed
all 11 L99A controls, including five for the analysis. The process took
2.46 s and peaked at 161,992 KiB RSS with one CPU, one numerical thread and
a 3 GiB per-process limit. Logs are in `build/phmt-l99a-analysis.i0HlGw54/`.
[Analyzer](../devtools/analyze_l99a_screen.py) ·
[Analytical controls](../devtools/tests/test_l99a_screen_analysis.py)

## Timed dispatch on native 181L poses — 2026-11-30

The dispatcher keeps a separate clock for each arm of a compound. It checks
the frozen 30 s limit before starting each native call and records a call
that crosses the limit once it returns. It uses the same prepared poses in
both arms. Shared placement and geometry checks run outside the call timers.
The ledger preserves any failed calls with their diagnostics. Unstarted poses
have no decision row and the analyzer reports them as missing.

With the default monotonic clock, the archived benzene pilot completed all
96 calls per arm. The receipt, decision ledger and attribution matched the
previously archived full replay byte for byte. A second control passed real
native evaluations through the dispatcher with a deterministic simulated clock.
It charged 1.5 s to each of the first 15 static calls, 8 s to the next static
call and 0.5 s to each ensemble call. Evaluation results and geometry checks
came from the archived poses and queries.

| Arm | Completed calls | Last completed pose index | Simulated native seconds | Missing poses | Failed poses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Static | 16 | 15 | 30.5 | 80 | 0 |
| Ensemble | 60 | 59 | 30.0 | 36 | 0 |

The 76 returned decisions were exact prefixes of the complete ledger. Both
arms retained a match from their last call. The analyzer reported a positive
binary hit in both arms and incomplete ranking scores. A separate analytical
control passed a failed source call through dispatch and confirmed that it
remains distinct from a missing pose. All 13 L99A tests passed.

The full and partial runs took 10.11 s and 6.96 s in actual process time and
peaked at 275,944 and 275,524 KiB RSS, respectively. Both used one CPU, one
numerical thread, low CPU and I/O priority, and a 3 GiB per-process limit.
They used the same Python 3.14.10 task-owned environment as the
[native replay](#native-replay-of-the-matched-budget--2026-11-30).
The timed-control script, logs, native ledger and analysis are in
`build/phmt-l99a-dispatch.faTLk1m1/`.

```bash
run=build/phmt-181l-receiving.vMMbr7
"$run/venv/bin/python" -IB -m devtools.replay_l99a_native_pilot \
    "$run/pilot" "$run/screen" build/l99a-dispatch-replay
"$run/venv/bin/python" -IB -m unittest discover -s devtools/tests -p 'test_l99a*.py'
```

To repeat the boundary control, call `replay()` on the same archive with
`allow_partial=True` and inject a clock returning the start and end timestamps
for each duration in `[1.5, 0.5] * 15 + [8, 0.5] + [0.5] * 44` in order.
Pass the resulting ledger to `analyze()` under the archive's benzene identity
and the same four-slot schedule. The timed cohort run still needs the mapped
export, verified common transform, bound queries and final ligand review.

[Dispatcher](../devtools/l99a_pose_dispatch.py) ·
[Timed control receipt](evidence/receptor_ensemble_l99a_timed_dispatch_20261130.json)

## Common site transformation and query binding — 2026-11-30

The receiving control starts with the first 96 archived placements of
benzene. It encodes them in a site-relative coordinate system using the
inverse of a declared, non-identity proper rotation and translation. The
translation is the centroid of the 35 reference exclusion centers for this
control. Those centers are traceable to the prepared receptor's mapped atoms.
The driver writes and reopens the site-relative `.h5msm` series. It verifies
the forward transform against the ordered landmarks before using MolSysMT to
apply it to the entire series. The source coordinates and structure IDs are
preserved. The timed dispatcher receives the same placed poses in both arms.

The archived BindingSite, resolved regions and prepared receptor ensemble
bind each query slot to its exact structure and chemical state, with hashes
for the saved receptor ensemble, region and query. The static arm uses the
reference slot. Each ensemble slot keeps the geometry of its own receptor.
A swapped query was refused at the region check, and a query with a changed
chemical-state declaration was refused at the exclusion check.

Both the default and angstrom/femtosecond unit policies restored all 96
placements. The largest absolute coordinate-component error across both
runs was `4.45e-16 nm` rounded up. The 192 native decisions agreed with the
independent geometry and reproduced the archived ledger byte for byte.
There were 16 static matches and 14 ensemble matches. The archived replay
command reproduced its own receipt byte for byte after the dispatcher
helper was extracted. The 16 L99A tests include refusal of a reflection,
multiple transforms, collinear landmarks and a row swap in the landmarks.

The controlled run used Python 3.14.10, MolSysMT `be9aadc06`, PyUnitWizard
`e26492d`, BindingMT `9442a721` and ElastNetMT `b61276f` in the task-owned
181L environment. The recorded default and alternative-unit processes took
10.44 s and 10.37 s with peak RSS of 375,268 and 375,352 KiB, respectively. Both ran
on one logical CPU with one numerical thread, low CPU and I/O priority and
a 3 GiB per-process limit. A default-policy repeat reproduced the scientific
receipt values and generated its own `.h5msm` file digest. Raw runs and the query-rejection probe
are in `build/phmt-l99a-transform.7ZmK9aQ4/`.

```bash
run=build/phmt-181l-receiving.vMMbr7
"$run/venv/bin/python" -IB -m devtools.replay_l99a_site_transform \
    "$run/pilot" "$run/screen" build/l99a-transform-replay
```

The control uses archived development geometry. Receiving the mapped export
from BindingMT #103 will establish the authoritative transform, receptor
occurrences and ligand review for the candidate cohort.
[Placement helper](../devtools/l99a_site_placement.py) ·
[Replay driver](../devtools/replay_l99a_site_transform.py) ·
[Transform receipt](evidence/receptor_ensemble_l99a_site_transform_20261130.json)

## Native cohort execution — 2026-11-30

The executor opens the reviewed cohort and the exact placement plan. It
verifies each native pose file's SHA-256, ordered structure IDs and
coordinate digest. The query checks bind every slot to the saved region,
receptor structure and chemical state. The static slot must refer to the
declared reference structure. The region records must cover the same
BindingSite and the query's exclusions must use that region's structure
and state.

Extend the analyzer's `cohort.json` with these fields after reviewing the
mapped receptor export and receptor-development ligands.

| Field | Source and meaning |
| --- | --- |
| `pose_sha256` | Map from each admitted plan row's `source_file` basename to its SHA-256 in the prepared pose bundle |
| `site_content_sha256` | BindingSite content digest from the resolved region records |
| `reference_structure_index` | Prepared receptor structure used in the plan's static slot |
| `query_slots` | Ordered rows with `query_slot`, `structure_index`, `chemical_state_index`, `query_file`, `query_sha256`, `region_file` and `region_sha256`. Use basenames from the query directory. |
| `site_transform` | One proper `rotation`, a positive `tolerance_nm`, and length records for `translation`, `relative_landmarks` and `receptor_landmarks`. Use PyUnitWizard quantity-record fields `l99a_site_transform.<name>` and preserve the correspondence order. |

The executor places each pose series once and uses those same poses in both
arms. It checks each arm's 30 s limit before starting the next native call.
The ledger carries the cohort hash and is replaced atomically after each
compound, including when its arms reach their limits. A process interruption
leaves the last saved compound boundary. The analyzer reports absent rows
as missing. `timing.json` records native time by arm and shared preparation
time. `attribution.json` records the completed execution's attribution.

```bash
python -IB -m devtools.run_l99a_screen \
    cohort.json plan.json pose-directory query-directory new-run-directory
python -IB -m devtools.analyze_l99a_screen \
    cohort.json plan.json new-run-directory/native-decisions.json
```

The archived 181L benzene control exercised the same file checks, placement,
dispatcher and ledger reader. The full ledger reproduced all 192 archived
native outcomes, with 16 static matches and 14 ensemble matches. With a
simulated clock and real native calls, the static arm reached 30.5 s after
16 attempts and the ensemble reached 30 s after 60. The analyzer retained the
final match in both arms, counted 80 and 36 missing poses respectively, and
left both ranking scores unresolved.

The preflight verified all 34 frozen candidate files and rejected changed
pose bytes, a mismatched coordinate digest, a query for the wrong region,
and an incorrect static reference. The held-out entry point refused the
control's development schedule. Native evaluation was limited to the
archived benzene control.

The complete and timed replay took 13.83 s together and peaked at 373,840
KiB RSS in the same Python 3.14.10 task-owned environment as the common
transform control. The run used one logical CPU, one numerical thread,
low CPU and I/O priority and a 3 GiB per-process address-space limit. All
16 focused L99A tests passed. The earlier native pilot reproduced its
original receipt byte for byte. Raw logs and both ledgers are in
`build/phmt-l99a-cohort.eUhPveA8/`.

```bash
run=build/phmt-181l-receiving.vMMbr7
"$run/venv/bin/python" -IB -m devtools.replay_l99a_cohort_control \
    "$run/pilot" build/phmt-l99a-transform.7ZmK9aQ4/confirmed \
    build/l99a-cohort-control
```

The candidate comparison awaits the mapped export from BindingMT #103.
Review the final receptor geometry and the proposed cohort's independence
before creating its cohort file.
[Executor](../devtools/run_l99a_screen.py) ·
[181L control](../devtools/replay_l99a_cohort_control.py) ·
[Cohort execution receipt](evidence/receptor_ensemble_l99a_cohort_execution_20261130.json) ·
[BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103)

## BindingMT 181L pilot readback — 2026-11-30

PharmacophoreMT reopened a relocated copy of the 181L handoff ZIP from
BindingMT `0c60ddcc`. The ZIP matched SHA-256
`3749d5acafd7c6b86248686283d6f9ed1eb8752202b4d57f31fe839d0d18f1a4`.
The BindingMT reader verified the manifest, four H5MSM files, resolved
regions, chemical states and ordered atom maps. The consumer used the
coordinates read from the reference H5MSM to check the centroid and
recover all 35 ordered reference landmarks with the shipped transform.
The translation was `[2.4839914285714273, 0.6929914285714288, 0.3505085714285714] nm`
with the archived Cartesian axes preserved. The maximum landmark error
was `5.56e-17 nm` rounded up, within `1e-13 nm`.

The verification linked `receptor-000` through `receptor-003` to
`query-000.json` through `query-003.json` by occurrence ID and the hash
of the original region. Each H5MSM uses local structure index `0` and
chemical-state index `0`. The receipt preserves the distinct archived
structure indices and the hashes of the prepared receptor, both region
records and the matching archived query. Reconstructing 35 exclusions
per prepared receptor yielded exact agreement for the 140 centers and radii.
Applying the common transform to 96 archived benzene placements
reproduced the complete 192-decision ledger byte for byte.

The package names `181L:BNZ` as a development ligand. The confirmation
covers one reference and three archived ANM structures. Accessibility is
unassessed for these occurrences, and the reusable export and open/closed
controls remain in BindingMT #103. The held-out comparison awaits the
final receptor and development-ligand review. At this readback checkpoint,
the executor still expected distinct structure indices in a shared
molecular system.

The readback used the task-owned Python 3.14.10 environment on
PharmacophoreMT `6b1b147`. The BindingMT reader took 10.26 s with
446,952 KiB peak RSS. The consumer replay took 12.72 s with 411,528 KiB
peak RSS. Both used one logical CPU, one numerical thread, low CPU and
I/O priority and a 3 GiB address-space limit. The relocated package,
commands, raw receipts and ledger are retained under
`build/phmt-bindingmt-103.Id6PUAUr/`.
[BindingMT handoff](https://git.uibcdf.org/MolI/bindingmt/src/commit/0c60ddcc34f6000c98794ed939b33694057a1ed1/devguide/pending_proposals/export_binding_site_ensembles.md) ·
[Readback receipt](evidence/receptor_ensemble_bindingmt_181l_readback_20261130.json) ·
[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)

## Execution with separate receptor files — 2026-11-30

For the mapped 181L layout the cohort declares `reference_occurrence_id` and
adds `receptor_occurrence` to each query slot. The binding contains the
occurrence `id`, its `directory` basename under the query directory,
and the `sha256` of that directory's `occurrence.json`. The slot's
`structure_index` and `chemical_state_index` still identify the source
of its archived query. The occurrence record supplies the prepared
receptor's local structure and state indices. Query and archived region
files remain alongside the occurrence directories.

The executor checks the occurrence ID and archived region and verifies
the prepared receptor and region hashes. It reads the local chemical
state from the H5MSM and checks the ordered site map and exclusion centers
against the archived query. The static slot must use the reference
occurrence. Its mapped coordinates must match the declared receptor
landmarks of the common transform. Shared-system cohorts use
`reference_structure_index` and distinct structure indices directly.

The executor accepted the original BindingMT 181L ZIP with four local
structure indices of zero. Both arms reproduced the archived decisions for
96 placements, including 16 static matches and 14 ensemble matches.
With a simulated clock and real native calls, the analyzer read 16 static
and 60 ensemble attempts. It retained the last match in each arm and
reported 80 and 36 missing poses, respectively. The shared-system replay
reproduced both of its earlier ledger hashes exactly. The mapped and
shared-system ledgers have different cohort hashes.

Admission refused a repeated occurrence ID, the wrong static reference,
exchanged occurrences, shifted reference landmarks, a wrong local chemical
state and altered receptor bytes. All 18 focused L99A tests passed. The
mapped full and timed runs took 19.08 s together and peaked at 447,988 KiB
RSS. The shared-system runs took 13.56 s and peaked at 374,748 KiB.
Both used the Python 3.14.10 task-owned environment with one logical CPU,
one numerical thread, low CPU and I/O priority and a 3 GiB address-space
limit. Raw evidence remains under `build/phmt-l99a-occurrence.mSjsTKSC/`.

```bash
run=build/phmt-181l-receiving.vMMbr7
"$run/venv/bin/python" -IB -m devtools.replay_l99a_cohort_control \
    "$run/pilot" build/phmt-l99a-transform.7ZmK9aQ4/confirmed \
    build/l99a-occurrence-control \
    --bindingmt-zip build/phmt-bindingmt-103.Id6PUAUr/bindingmt-103-181l-site-ensemble.zip
```

This receipt covers the pilot layout from BindingMT #103. The reusable
export and mapped open and closed accessibility controls remain pending
there. The held-out comparison awaits those inputs and the final
receptor-development ligand review.
[Executor](../devtools/run_l99a_screen.py) ·
[Occurrence execution receipt](evidence/receptor_ensemble_l99a_occurrence_execution_20261130.json) ·
[BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103)

## BindingMT 0.1 consumer receiving — 2026-11-30

PharmacophoreMT reopened a relocated copy of the experimental 0.1 ZIP
from BindingMT `60cced01`. The ZIP matched SHA-256
`2456d893ee28d083ecd4f9c8959a23e11db3d113a0e4ab078b0f75cc9679795c`.
The consumer used `bindingmt.read_site_ensemble` with the pinned manifest
SHA-256 and `experimental=True` to verify the prepared receptors, regions,
site maps and shared transform. The transform matched the preceding
mapped control. The manifest lists the occurrence suffixes in order
`/1, /0, /2, /3`. The static reference is `/0`, selected through
`reference_occurrence_id`. Every saved H5MSM uses local structure and
chemical-state indices `0`.

The consumer indexed the manifest's members by `id` and looked up each
already reviewed query's occurrence ID. The execution order remained
`/0, /1, /2, /3` for the frozen assignment. A position-based join failed
the static reference check before dispatch.

The full ledger reproduced all 192 archived native outcomes, including
16 static and 14 ensemble matches. A clock-simulated run with real native
calls reproduced the earlier partial decisions and the analyzer reported
80 static and 36 ensemble poses missing. The complete ledger and cohort
hashes matched the producer's separate 0.1 replay. Evaluation covered
archived development benzene. The mapped open and closed accessibility
controls remain in BindingMT #103, and the held-out comparison remains
pending.

The two runs took 20.44 s together and peaked at 444,836 KiB RSS on
Python 3.14.10, PharmacophoreMT `7011064`, and MolSysMT `be9aadc06`.
They used one logical CPU, one numerical thread, low CPU and I/O priority
and a 3 GiB virtual memory limit. The copied ZIP, consumer driver and raw
ledgers remain under `build/phmt-bindingmt-01.VRjeXioH/`.
[BindingMT 0.1 contract](https://git.uibcdf.org/MolI/bindingmt/src/commit/60cced01ff914687aba7670aa81789b09688620f/devguide/pending_proposals/export_binding_site_ensembles.md#reusable-export-01) ·
[Consumer receipt](evidence/receptor_ensemble_bindingmt_01_receiving_20261130.json) ·
[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)

## BindingMT accessibility controls — 2026-11-30

The accessibility handoff from BindingMT `aaad8570` links five controls
to the verified experimental 0.1 reference occurrence and BindingSite
content digest. The consumer verified the ZIP and the original manifest
bytes against the producer's receipt, reopened the observed H5MSM
carriers and projected the same 35 ordered reference atoms onto each
crystal. The saved results were joined by occurrence ID with reverse
manifest traversal. Exchanging the two crystal observations failed the
comparison.

| Occurrence | Verified receiving result |
| --- | --- |
| `181l-accessibility/4W52/A/0` | The saved DFND component has zero exterior links at both 0.14 and 0.10 nm. Physical access is unresolved. |
| `181l-accessibility/4W59/A/0` | The saved DFND component has one exterior link at both probes. Physical access is unresolved. |
| `181l-accessibility/4W52/A/0/missing-member` | Complete projection refused the omitted correspondence. Partial projection retained 34 site atoms and physical access is unassessed. |
| `topomt/closed_shell/origin` | The saved wall-coverage certificate gives a free, enclosed origin at 0.14 nm. |
| `topomt/shell_with_opening/origin` | The saved ray certificate gives a free origin connected to the exterior at 0.14 nm. |

Receiving checked the saved DFND observations and synthetic certificates
with their original scope. BindingMT's preparation records for both
observed crystals report an explicit bond-order conflict. The crystal
controls remain geometry-only. Prepared receptor admission requires
MolSysMT review of the chemical preparation and an observed-to-prepared
atom map. The held-out comparison remains pending.

The receiving process took 7.49 s and peaked at 392,432 KiB RSS with
Python 3.14.10, MolSysMT `be9aadc06` and BindingMT `aaad8570`. It used
one logical CPU, one numerical thread, low CPU and I/O priority and a
3 GiB address-space limit. The relocated ZIP, driver and raw receipt
remain under `build/phmt-bindingmt-access.ZDAEPp4r/`.
[Producer manifest](https://git.uibcdf.org/MolI/bindingmt/src/commit/aaad8570974da057782da1de718f7192625e819d/devguide/validation/data/site_ensemble_181l/expected_accessibility_2026-11-30.json) ·
[Consumer receipt](evidence/receptor_ensemble_bindingmt_accessibility_receiving_20261130.json) ·
[BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103)

## Prepared crystals and development-ligand review — 2026-12-01

The prepared handoff from BindingMT `d23fea52` binds the original observed
manifest and all five occurrence IDs. PharmacophoreMT rechecked the ZIP,
the prepared and observed manifests, the reference occurrence and the
original observations. Each of the two prepared H5MSM files reopened at
local structure index `0` and chemical-state index `0`. The declared
template uses HIE histidines, an ammonium N-terminus and a carboxylate
C-terminus.

For each crystal, the observed-to-prepared and inverse maps preserved all
observed atom names, elements, group and chain IDs and coordinates.
The consumer located the retained arginine CZ–NH1 and CZ–NH2 pairs on the
observed axis by group and atom names, then used the atom map to verify their
explicit bond orders in the prepared H5MSM. Complete BindingSite projection
recovered the same 35 ordered reference atoms. Native feature extraction
and exclusion construction placed a sphere of radius `0.12 nm` at each
mapped atom, using the radius fixed in the archived 181L pilot.

| Occurrence | Retained atoms | Added heavy atoms | Added hydrogens | Preserved arginine bonds checked | Exclusions |
| --- | ---: | ---: | ---: | ---: | ---: |
| `181l-accessibility/4W52/A/0` | 1,287 | 19 | 1,328 | 22 | 35 |
| `181l-accessibility/4W59/A/0` | 1,295 | 11 | 1,328 | 26 | 35 |

Physical access remains unresolved at the scope of the two observed
crystal DFND records. The prepared carriers and exclusion reports support
query construction. The receiving run evaluated zero held-out candidates.

The development audit kept the frozen protocol's 15 geometry references
and its original series rule. It reviewed 181L benzene and the deposited
ligands for 4W52 (`BNZ`), alignment-only 4W57 (`N4B`, n-butylbenzene)
and 4W59 (`3GZ`, n-hexylbenzene). The three checked crystal ligands map
to the benzene scaffold already reserved for development. The current
package adds no identity or series overlap with the 19 prospective test
compounds, which include four binders and 15 assay nondetections across
16 series. Bind these reviewed members only after freezing the receptor
list and complete positive and exclusion query settings.

The consumer used Python 3.14.10, MolSysMT `be9aadc06` and an isolated
BindingMT `d23fea52` source snapshot. The complete run took 9.92 s and
peaked at 471,204 KiB RSS.
It used one CPU, one numerical thread, low CPU and I/O priority and a
3 GiB address-space limit. The relocated ZIP, consumer driver, mapped
prepared regions, exclusion reports and raw receipt remain under
`build/phmt-l99a-prepared.w8MnCjN5/pinned/`.
[Prepared handoff](https://git.uibcdf.org/MolI/bindingmt/src/commit/d23fea52d3f3622ee4b97a25c8944513a9d314d0/devguide/pending_proposals/export_binding_site_ensembles.md#prepared-crystal-manifests--2026-12-01) ·
[Prepared consumer receipt](evidence/receptor_ensemble_l99a_prepared_crystals_receiving_20261201.json) ·
[MolSysMT #702](https://git.uibcdf.org/MolI/molsysmt/issues/702)

## Frozen inputs for the paired comparison — 2026-12-01

The primary ensemble contains the four prepared 181L pilot occurrences
in reference-first archived order, followed by prepared 4W52 and 4W59.
The static arm uses the 181L reference alone. Both arms use one shared
aromatic disk, copied from the essential positive site of the original
181L reference query. Each receptor contributes 35 mapped heavy-atom
exclusions of radius `0.12 nm` in its own prepared state. This defines a
paired retrospective test of a fixed aromatic-site hypothesis.

BindingMT exported the six prepared carriers and resolved regions into
one checked manifest. The executor accepted each query on the prepared
region's local structure and state, resolved the static reference by
occurrence ID and verified the mapped exclusion centers and anchor before
dispatch. All six saved positive-site records equal the archived disk.
The first four queries reproduce the archived exclusion geometry.

The planned test has 19 compounds across 16 series and uses the frozen
protocol's 96 matched evaluations and 30 s dispatch limit per arm and
compound. The ensemble schedule gives each slot 16 poses per compound.
The freeze receipt fixes the cohort, plan, pose files, reference, regions,
queries and common transform before test evaluation. The prepared
crystal input records retain unresolved physical access.

The freeze took 24.84 s and peaked at 464,784 KiB RSS with one logical CPU,
one numerical thread and a 3 GiB address-space limit. The checked inputs
remain in `build/phmt-l99a-compare.625pCEmQ/frozen/`.
[Input builder](../devtools/freeze_l99a_comparison.py) ·
[Frozen input receipt](evidence/receptor_ensemble_l99a_frozen_inputs_20261201.json)

## Paired L99A result — 2026-12-01

The archived aromatic-site hypothesis completed all 1,824 planned calls
per arm on the 19 evaluated compounds. No call failed or remained missing.
The native match accounting and query schedule were checked against the
saved ledger. The analysis uses four assay binders and 15 compounds with
binding undetected across 16 chemical series.

| Outcome | Static 181L | Six-receptor ensemble |
| --- | ---: | ---: |
| Matched poses | 83 | 79 |
| Binders with a native hit | 4 of 4 | 4 of 4 |
| Assay nondetections with a native hit | 14 of 15 | 14 of 15 |
| Enrichment factor in the first four ranks with ties | 0.594 | 1.188 |
| Expected binder recovery at matched 10% false-positive rate | 0% | 18.75% |

Binary calls were identical for all 19 compounds. At the rank cutoff
with a matched 10% false-positive rate, tie interpolation gives both
arms 1.5 expected false positives and yields 0.75 expected recovered
binders for the ensemble. The paired bootstrap retained 1,975 of 2,000
draws. The 95% intervals for the ensemble-minus-static differences were
`[0, 1.80]` for enrichment and `[0, 0.524]` for binder recovery. Both
intervals include zero. The simple aromatic hypothesis gave a binary
false-positive rate of 93.3% in both arms.

The executor used the frozen inputs committed at `9fce658` and finished
in 108.13 s. No compound or arm reached its 30 s native call limit.
The highest individual accumulations were 2.737 s for static and 2.542 s
for ensemble, rounded up. Peak execution RSS was 397,392 KiB. The
declared analyzer finished in 3.20 s. Both processes used the Python
3.14.10 task-owned environment, one logical CPU, one numerical thread,
low CPU and I/O priority and a 3 GiB address-space limit. The native
ledger, paired analysis, attribution and timings remain in
`build/phmt-l99a-compare.625pCEmQ/`.

The result measures this fixed query and reviewed assay panel. It
preserves unresolved physical access for the crystal structures.
Use the frozen comparison as a baseline for subsequent development.
[Frozen inputs](evidence/receptor_ensemble_l99a_frozen_inputs_20261201.json) ·
[Paired result and per-compound counts](evidence/receptor_ensemble_l99a_paired_result_20261201.json)

## Ligand confinement development trial — 2026-12-01

The diagnostic reopens only the original native matches to recover the
assigned aromatic ring and its center distance from the query site. It
reports the number of ligand heavy atoms outside the convex hull of the
35 mapped exclusion centers and the maximum signed face offset. These
are geometry measurements on the completed comparison.

The development trial keeps the six receptor queries, matched assignments,
common transform, 96 placements and 30 s per-arm dispatch limit. As a
second decision on each native match, it requires every ligand heavy-atom
center to lie inside or on the convex hull of the assigned receptor's
35 mapped exclusion centers. Positive signed face offsets above
`1e-13 nm` fail this check. That tolerance is numerical. The hull is a
geometric confinement rule and carries no physical accessibility claim.
A single native call supplies both decisions and timing includes the
additional geometric check.

The development partition contains nine assay binders and six
nondetections. Advance the rule only if both arms complete, every
baseline binder hit remains a hit in its own arm, and at least one arm
has fewer positive calls on assay nondetections. Choose the geometry
and acceptance conditions before recovering the old matched poses.
Evaluation of the new decision rule uses development members. A
confirmatory comparison requires independent compounds and frozen rules.
[Trial driver](../devtools/evaluate_l99a_development_geometry.py)

### Diagnostic and development result

The diagnostic reproduced all 162 original native matches and recovered
their assigned rings. Ring-center distances overlap between assay groups
in each arm. Among the saved static matches, a heavy atom lay beyond a
hull face in 8 of 16 binder poses and in 13 of 67 nondetection poses.
The ensemble counts were 11 of 19 and 10 of 60, respectively.
These are pose counts from the completed comparison.

The development trial completed all 1,440 scheduled calls in each arm
without failures or missing rows. The confinement rule preserved all nine
binder hits in both arms. The ensemble lost one positive nondetection,
workbook row 136, which had one native matching pose. The static binary
calls stayed the same.

| Development endpoint | Static baseline | Static with envelope | Ensemble baseline | Ensemble with envelope |
| --- | ---: | ---: | ---: | ---: |
| Binders called positive | 9/9 | 9/9 | 9/9 | 9/9 |
| Nondetections called positive | 5/6 | 5/6 | 6/6 | 5/6 |
| Native or confinement-filtered pose matches | 56 | 45 | 61 | 49 |

The rule met the declared development criterion. The change affects one
nondetection in a development panel drawn from two chemical series. The
current prepared pool of 34 compounds is allocated to development and
the completed comparison. A confirmatory panel requires additional assay
binders and explicit nondetections from independent series. Keep the
original 19-compound comparison as a diagnostic baseline.

A source preflight checked the one L99A nondetection in Su et al.,
Table V, and the seven explicit L99A nondetections in Wei et al.,
Table 2. Seven belong to the benzene series used for development. The
remaining row belongs to the pyrrole series already in the completed
comparison. These two tables contribute zero independently eligible
nondetections.
[Su et al., Table V](https://sulab.org/pdf/Su_2000.pdf#page=10) ·
[Wei et al., Table 2](https://doi.org/10.1016/S0022-2836(02)00777-5)

On Python 3.14.10 with MolSysMT `be9aadc06` and BindingMT `d23fea52`,
the diagnostic took 15.60 s and peaked at 396,268 KiB RSS. The development
trial took 85.26 s and peaked at 395,712 KiB. Both runs used one logical
CPU, one numerical thread, low CPU and I/O priority and a 3 GiB
address-space limit. All 20 focused L99A tests passed. Pose geometry,
paired decisions and attribution remain under
`build/phmt-l99a-envelope.6zGi5rpp/`.
[Development and diagnostic receipt](evidence/receptor_ensemble_l99a_confinement_development_20261201.json)

## Independent L99A assay intake — 2026-12-01

Applying the frozen typed-scaffold rule to the 137 workbook entries
left 23 reported binders and 20 reported nondetections in series
disjoint from the existing geometry controls, development subset and
completed comparison. The intake also checked exact InChIKeys against
the previously evaluated compounds. These counts summarize candidates
for experimental review.

Eight binders across six independent series have direct evidence. Five
ligand identities match the wwPDB chemical components for deposited
X-ray complexes. The audit checked the modeled ligand, the L99A
substitution and retention of Met102 in each deposit. Lee et al. also
report ITC for the parent and B-ethyl azaborines in the apolar cavity.
The B-ethyl structure 5JWS carries the additional substitutions R12G and
I137R. Three further ligands have positive thermal shifts in the primary
tables. Benzofuran and indene are the two verified compounds whose
workbook structures contain atoms recognized as aromatic by the current
RDKit representation.
[Morton and Matthews, crystallography](https://doi.org/10.1021/bi00027a007) ·
[Liu et al.](https://doi.org/10.1002/anie.200903390) ·
[Lee et al., Table 1](https://doi.org/10.1021/jacs.6b06566) ·
[Su et al., Table V](https://sulab.org/pdf/Su_2000.pdf#page=10) ·
[Graves et al., Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC2752715/#T1)

All 20 candidate nondetections cite Morton et al. The original assay
tables were unavailable through the consulted publisher and library
routes. Among those rows, 19 have exact structure and label agreement
with the Xie compilation. Both compilations trace back to the underlying
experiments. The four rows with aromatic structures merit first review
for the fixed aromatic hypothesis. They cover three series and all four
match the Xie transcription. They are furan, 2,5-dimethylfuran,
2,1-benzoxazole and azulene. Verify the original experimental row,
endpoint and assay conditions before admission.
[Morton, Baase and Matthews, original binding survey](https://doi.org/10.1021/bi00027a006) ·
[Xie et al., Table S1](https://doi.org/10.1021/acs.jctc.6b01183.s001)

The MolSysMT aromatic-participant check used the workbook chemical states
with explicit hydrogens and zero coordinate structures. It found rings in
benzofuran (six and five atoms), indene (six), furan and 2,5-dimethylfuran
(five each), 2,1-benzoxazole (six and five), and azulene (a ten-atom
perimeter). The three azaborines have no ring participants under the
stored-aromatic-bond definition for these inputs. This topology diagnostic
establishes representation coverage. The original assay labels retain
their review status.

The positive candidates are reserved. Confirmatory admission and pose
evaluation await compound-level nondetection evidence. The diagnostic
and development results keep their original scope. The exact
compilations, archived structures and CCD records were checked with
Python 3.14.10, RDKit 2026.09.2 and Gemmi 0.7.5. Raw source records and
the reproducing checks are in `build/phmt-l99a-independent.BkrTX0od/`.
[Independent intake receipt](evidence/receptor_ensemble_l99a_independent_assay_intake_20261201.json)

## Kamenik thermal identity review — 2026-12-01

The lab-hosted final article supplies the chemical drawings and ZINC IDs
for the four remaining thermal-only positives. Transcribed isomeric
structures agree with the canonical graph and InChIKey from the PubChem
Compound records. PubChem corroborates the chemical identities from the
drawings. The assay linkage comes from Table 1, which displays the ZINC
ID and structure together. The paper reports differential scanning
fluorimetry at 100 µM with a shift greater than 0.9 °C for a
thermal-only binder.
[Kamenik et al., Figure 3 and Table 1](https://files.docking.org/bkslab/publications/kamenik_2021.pdf#page=5) ·
[PubChem compound records](https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/519073,19089,252325,6424797/property/InChIKey,SMILES,MolecularFormula,IUPACName/JSON)

| Table row | ZINC ID | PubChem CID | Table ΔTm (°C) | Figure ΔTm (°C, approximate) | Series decision |
| --- | --- | ---: | ---: | ---: | --- |
| 6 | ZINC02512480 | 519073 | 2.0 | 2.0 | Thiophene, shared with geometry control 7LOF |
| 7 | ZINC01574322 | 19089 | 5.5 | 1.0 | Benzene, used in development and geometry controls |
| 8 | ZINC01692469 | 252325 | 1.0 | 5.5 | Benzene, used in development and geometry controls |
| 15 | ZINC33947720 | 6424797 | 1.4 | 1.4 | Unique dipyrrolylmethane series, reserve for independent review |

The table and figure appear to exchange the shifts for rows 7 and 8.
Both are above the paper's positive threshold in both presentations.
Preserve both reported values and leave the compound-specific numeric
assignments unresolved. Row 15 expands the positive reserve to nine
compounds across seven series. No exact InChIKey from these four rows
occurs in the workbook or the earlier evaluated panel.

The recovered preprint includes its supplementary figures and tables.
Those pages provide simulation and crystallography evidence for the
reported cases. The 15 unconfirmed compounds still lack a usable list
with identities and per-compound nondetection measurements. The priority
nondetections from Morton et al. still await their original assay tables.
The independent screen remains pending.
[Kamenik et al., preprint and supplement](https://scispace.com/pdf/energy-penalties-enhance-flexible-receptor-docking-in-a-1dx53lc8a6.pdf#page=24) ·
[Morton et al. survey](https://doi.org/10.1021/bi00027a006)

The [identity review driver](../devtools/audit_l99a_kamenik_thermal.py)
verifies the article, PubChem properties and frozen ledgers by SHA-256,
recomputes the isomeric identities and applies the existing series rule.
It ran in 0.38 s with peak RSS of 77,868 KiB on Python 3.14.10 and RDKit
2026.09.2. The run used logical CPU 7, one numerical thread, low CPU and
I/O priority and a 3 GiB address-space limit. Article pages and the raw
PubChem records remain in `build/phmt-l99a-source-recovery/`.
[Thermal review receipt](evidence/receptor_ensemble_l99a_kamenik_thermal_review_20261201.json)

```bash
python -m devtools.audit_l99a_kamenik_thermal \
  build/phmt-l99a-source-recovery/kamenik-lab.pdf \
  build/phmt-l99a-source-recovery/pubchem-properties.json \
  build/phmt-181l-labels.WgtveXGN/candidate-rows.json
```

## Graves nondetection cross-reference — 2026-12-01

Table S4 of Graves et al. lists chemically identified, experimentally
tested decoys for the apolar L99A cavity. Cross-referencing the entire
provisional intake recovered 17 exact structures. For the two workbook
enantiomers of methylenebicycloheptane and the camphor row, the review
checked connectivity. The supplement provides one methylenebicycloheptane
drawing and two camphor drawings. Keep the stereochemical correspondence
open for those rows.
[Graves et al., Table S4](https://doi.org/10.1021/jm0491187.s001)

| Priority compound | Workbook row | Graves Table S4 | Graves Table 3 |
| --- | ---: | ---: | ---: |
| Furan | 89 | 15 | — |
| 2,5-Dimethylfuran | 100 | 16 | 24 |
| 2,1-Benzoxazole | 102 | 23 | 18 |
| Azulene | 115 | 19 | 25 |

The article identifies the new Table 3 experiments by row and states
which Table 5 predictions were tested. All 20 direct Graves nondetections
already appear in the frozen protocol. Six were in development and
14 were in the completed comparison. The four priority compounds are
historical entries in Table S4. Their original assay conditions remain
unverified. The panel still needs admitted nondetections before running
confirmation. Publisher and bibliographic checks located the Morton
article record, with the experimental tables still unavailable in the
consulted copies.
[Graves et al., Results and Tables 3 and 5](https://files.docking.org/bkslab/publications/graves_jmc_2005.pdf#page=4) ·
[Morton et al., publisher record](https://pubs.acs.org/doi/10.1021/bi00027a006)

RCSB returned `HPUB` for all ten indole accessions `29NF`–`29NO`
on 2026-12-01. The response for each entry identified update `2026_47`.
The original replies remain in `build/phmt-l99a-graves2005/`.
[RCSB holdings status example](https://data.rcsb.org/rest/v1/holdings/status/29NF) ·
[Indole structural preprint](https://doi.org/10.64898/2026.03.26.714466)

The [audit driver](../devtools/audit_l99a_graves_nondetections.py) verifies
the PDF and ledger hashes, recomputes structural matches and checks each
direct Graves assay against the previous protocol. It ran in 0.40 s and
peaked at 77,888 KiB RSS with Python 3.14.10 and RDKit 2026.09.2. The run
used logical CPU 7, one numerical thread, low CPU and I/O priority and a
3 GiB address-space limit.
[Nondetection review receipt](evidence/receptor_ensemble_l99a_graves_nondetection_review_20261201.json)

```bash
python -m devtools.audit_l99a_graves_nondetections \
  build/phmt-l99a-graves2005/graves-jmc-2005.pdf \
  build/phmt-l99a-review.puFNPHI1/jm0491187_si_001.pdf \
  build/phmt-181l-labels.WgtveXGN/candidate-rows.json
```

## Confirmatory panel preparation — 2026-12-01

Once compound-level review is complete, record the admitted panel in a
JSON object with schema `pharmacophoremt.dev.l99a_confirmatory_panel@1`
and a `compounds` array in the intended processing order. Each compound
records `identity`, isomeric `smiles`, `inchikey`, `label` and an
`evidence` object with `source`, `locator` and `experimental_context`.
The source and locator identify the primary experiment and row. The
context records the endpoint and reported conditions. Use `binder` and
`binding_not_detected` as the reviewed labels.

Freeze the manifest bytes and pass their SHA-256 to the preparation driver.
The driver recomputes each InChIKey and the typed series, refuses repeats
and overlap with the prior comparison, development and geometry-control
series, and requires both label classes. It retains the evidence,
manifest digest and prior protocol digest in the preparation receipt.
The evidence references carry the scientific review. The loader verifies
their presence and binds the reviewed records by checksum.

Use the resulting receipt and its SHA-256 to construct the assignment
plan for the six receptor queries. This preserves the 96-placement
schedule and assignment seed. The planner refuses an incomplete pose
receipt before publishing a plan, so a failed preparation cannot
silently reduce the compound denominator.

```bash
python -m devtools.prepare_l99a_candidate_poses confirmatory-poses \
  --panel panel.json --panel-sha256 "$panel_sha256"
python -m devtools.plan_l99a_pose_queries 6 \
  --pose-receipt confirmatory-poses/receipt.json \
  --pose-receipt-sha256 "$receipt_sha256" \
  --plan-output confirmatory-plan.json
```

Panel admission still awaits the compound-level Morton assay evidence.
The confirmatory comparison consumes the prepared panel and plan through
the [frozen receptor binding](#confirmatory-receptor-binding-and-paired-execution--2026-12-01).
[Panel receiver](../devtools/plan_l99a_held_out.py) ·
[Pose preparation driver](../devtools/prepare_l99a_candidate_poses.py) ·
[Assignment planner](../devtools/plan_l99a_pose_queries.py)

The analytical control used cyclopropane and cyclobutane with synthetic
labels. The two native H5MSM files reopened through the screening
reader with the recorded 192 structures and exact coordinate digests.
The six-slot plan allocated 16 poses per compound to each slot and
192 total evaluations per arm. The check stopped before evaluation.
A changed manifest digest was refused before creating the output bundle.
Replaying the historical path reproduced the 34-compound preparation
receipt and placement schedule byte for byte. The previous six-slot
assignment plan also matched in full.

All 22 focused L99A tests passed on Python 3.14.10 with MolSysMT
`be9aadc06` and RDKit 2026.09.2. The synthetic and historical
preparations took 3.46 s and 11.78 s, with peak RSS of 286,308 KiB and
286,628 KiB. Both used logical CPU 7, one numerical thread, low CPU and
I/O priority and a 3 GiB address-space limit. The input manifest,
original runs and JUnit are in
`build/phmt-l99a-confirmatory-receiving-20261201/`.

| Synthetic control file | SHA-256 |
| --- | --- |
| Panel manifest | `8911a06fed8da3a28c96f94ab3281b5ae04e50495dedc09cf1fbc5c60eab61fb` |
| Pose receipt | `99d89c3c6b3ddd1d0966f0fc97a2f8d929065a9221a3d9d3fb1e2db963198eac` |
| Six-slot plan | `adb2db5678d25f07d0138b65eae906e26f526309c619fd52486321f437aba0c9` |

## Confirmatory receptor binding and paired execution — 2026-12-01

The [confirmation driver](../devtools/run_l99a_confirmation.py)
combines the reviewed manifest and its prepared poses with the original
six receptor queries. It reopens the mapped receptor structures and
chemical states, checks the common coordinate transform, and recomputes
the assignments from the exact pose receipt. It binds each prepared row
to the reviewed compound and evidence, and verifies the pose file hashes
and original placement settings before dispatch.

Each arm and compound retains 96 assignments and a 30 s native dispatch
limit. The static arm uses the reference, and the ensemble arm uses the
assigned occurrence for each pose. Each native evaluation contributes
the baseline status and, for a match, the status after checking that all
heavy-atom centers lie inside the convex hull of the 35 mapped exclusion
centers. The tolerance is `1e-13 nm`. The confirmatory criterion uses
the development decision rule declared before execution. Both arms must
complete, each baseline binder hit must remain a hit in its arm, and
at least one arm must call fewer assay nondetections positive. The
report keeps the exact denominators and unresolved calls for each mode.

```bash
python -m devtools.run_l99a_confirmation frozen-comparison panel.json \
  confirmatory-poses confirmatory-plan.json confirmatory-run \
  --panel-sha256 "$panel_sha256"
```

The command writes the input binding to `cohort.json` before dispatch,
saves completed compound measurements in `paired.json` and writes the
binary comparison, timings and attribution to `report.json`. The
ledger references the exact cohort, and the report records both hashes.
A timed arm retains its completed calls. An interruption between
compounds leaves the previously saved ledger available.

The native control used oxazole and isoxazole with synthetic labels.
All 384 calls completed and preserved the receptor and pose assignments
in their expected order. The test measured the paired outcomes for each
native hit. The control produced no confinement veto. A replay of
development compound `workbook:136` reproduced all 192 archived
decision rows, including its ensemble veto at pose index 44. The
driver also refused an edited assignment and changed panel provenance
before creating output. All 23 focused L99A tests passed. The real
confirmatory panel still awaits the Morton assay evidence.

The native control used Python 3.14.10 and MolSysMT `be9aadc06`.
It ran in 17.02 s with peak RSS of 408,232 KiB, logical CPU 7, one
numerical thread, low CPU and I/O priority and a 3 GiB address-space
limit. The inputs, rejection logs, binding check, output and focused
suite JUnit are in `build/phmt-l99a-confirmation-20261201/`.

| Synthetic execution artifact | SHA-256 |
| --- | --- |
| Input binding | `dd081e41c82cd1f38f1bfafc2f74cd90b310b6dd8bb50a2fbe951fe4606865c5` |
| Paired ledger | `75b80fc11bc91d4d6fe0c949b4fb4d969cca39a03808ed9ee5d819e188afec3e` |
| Report | `84dd991075219ecbe37f74a70359c06428e32ae97d7e393172e2ed53ffecb196` |

## Confirmatory checkpoint recovery — 2026-12-01

The confirmation driver saves the paired decisions, elapsed times and
attribution for each dispatched compound together in `paired.json`. A
controlled stop can set `--max-compounds 1`. Resume with the same panel, pose
files, plan, receptors and output directory and add `--resume`. The driver
verifies the saved checksum, cohort, runtime identity and completed compound
order before it dispatches pending compounds. A second writer is refused.
A resume of a finalized checkpoint returns its existing report.

The checkpoint commits at the compound boundary. After interruption during a
compound, resumption executes that compound from its first assignment. A
compound whose arm reached the time limit keeps the calls already recorded and
continues to contribute its saved unresolved outcomes to the final report.
An uninterrupted run keeps the original report and attribution shape. A
resumed run records `pharmacophoremt.dev.l99a_confirmatory_result@2` and
composes the original binding and per-compound captures as an Ackredit
bundle. The historical ledgers stay readable through their existing reader.
Resumption requires a ledger written with the new checkpoint fields.

The frozen two-compound synthetic control ran uninterrupted and in two
separate invocations, with one compound saved in the first invocation. The
resumed run preserved that compound's original decisions, timings and
attribution. The two finished runs reproduced the 384 archived decisions
and the same confirmation summary. The regression checks cover interruption
inside a compound, changed checkpoint bytes, runtime mismatch, an unexpected
compound order and concurrent writer refusal. All 26 focused L99A tests
passed. A second resume returned the existing report and left both saved
files byte-identical. Runs used one allowed logical CPU and one numerical
thread with a 3 GiB address-space limit and idle I/O priority. Local run
files are in `build/phmt-l99a-confirmation-resume.yUzGaF/`.
[Recovery evidence](evidence/receptor_ensemble_l99a_confirmation_resume_20261201.json)

## Morton assay follow-up — 2026-12-01

Malmstrom and Watowich's Table 4 reports furan and azulene as nondetections.
Their description of the screening set attributes those thermal-shift
classifications to Morton et al. (reference 39). The original compound
rows and assay conditions are still required for these two compounds,
2,5-dimethylfuran and 2,1-benzoxazole. The available abstract and publisher
record establish the study identity. The requested article is
*Biochemistry* 34(27), pages 8564–8575, DOI
`10.1021/bi00027a006`. An authorized copy of the original table and the
associated methods can be used to complete the label review.
[Malmstrom and Watowich, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3145410/#T4) ·
[Morton et al., publisher record](https://pubs.acs.org/doi/10.1021/bi00027a006)

On December 3 the publisher still required access to view the PDF. PubMed
provided the abstract. The original table rows and associated methods remain
pending for all four compounds.
[ACS article](https://pubs.acs.org/doi/10.1021/bi00027a006) ·
[PubMed record](https://pubmed.ncbi.nlm.nih.gov/7612598/)

A single RCSB holdings query returned all ten indole accessions `29NF`–`29NO`
with `HPUB`, update `2026_47`. The follow-up geometry check remains pending
their release. The confirmatory phenotype labels remain pending the original
assay evidence.
[RCSB holdings query](https://data.rcsb.org/rest/v1/holdings/status?ids=29NF,29NG,29NH,29NI,29NJ,29NK,29NL,29NM,29NN,29NO)

## Morton primary assay review — 2026-12-04

The maintainer supplied access to the original 12-page PDF from Nauta.
The reviewed copy had SHA-256
`03d4603409fb5cf91af83997bc0c1ee11f5f04e1a2b73bf40b54f04de565ed8f`.
Table 1(b), printed page 8566, confirms the four priority workbook rows as
binding nondetections in the L99A thermal-shift assay.
[Morton, Baase and Matthews, 1995](https://doi.org/10.1021/bi00027a006)

| Workbook row | Name in Morton Table 1(b) | Series |
| ---: | --- | --- |
| 89 | Furan | Furan |
| 100 | 2,5-Dimethylfuran | Furan |
| 102 | 2,1-Benzisoxazole | 2,1-Benzisoxazole |
| 115 | Azulene | Azulene |

Workbook row 102 uses *2,1-benzoxazole*. PubChem CID 67498 records both
names for the workbook InChIKey `FZKCAHQKNJXICB-UHFFFAOYSA-N`. The
distinct 1,2-benzisoxazole appears in Table 1(a) with a maximum melting
temperature increase of 0.4 °C.
[PubChem CID 67498](https://pubchem.ncbi.nlm.nih.gov/compound/67498)

The methods on page 8565 describe monitoring thermal unfolding by
circular dichroism at 223 nm in 20 mM potassium phosphate and 25 mM KCl
at pH 3.01. The table leaves ΔTm, test concentrations and detection limits
unreported for these four compounds. The authors identify optical
transparency, solubility, weak association and ΔTm measurement error as
detection constraints. The separate calorimetry experiment at pH 5.5 and
29 °C quantified 16 selected binders (Table 2, page 8567).

The four rows are eligible for panel review as `binding_not_detected`
with this assay context. They cover three typed series and share one
primary assay. The next step is to assemble the confirmatory panel from
the reviewed positives and nondetections, check the series against the
frozen protocol and freeze the manifest before pose preparation.
[Independent intake](#independent-l99a-assay-intake--2026-12-01) ·
[Panel preparation](#confirmatory-panel-preparation--2026-12-01)

## Independent confirmation of ligand confinement — 2026-12-04

The frozen aromatic panel contains benzofuran (`182L`), indene (`183L`),
the Kamenik thermal binder `ZINC33947720` and the four Morton
nondetections. The receptor hypothesis requires an aromatic feature, so
the six binders without aromatic participants in the intake remain scope
controls. The checked manifest has seven compound identities in six
typed series, disjoint from the previously used compound and geometry
series. The two furans share one series. The panel is a compound-level
comparison of selected examples under their reported experimental
conditions.
[Morton, Table 1(b)](https://doi.org/10.1021/bi00027a006) ·
[Kamenik et al., Table 1](https://doi.org/10.1073/pnas.2106195118)

Both arms completed all 672 evaluations, 96 per compound and 16 per
ensemble slot per compound. Each arm called all three binders and all
four nondetections positive before and after applying confinement. The
filter removed two poses of `ZINC33947720` in each arm and left one hit
in each. No nondetection pose was vetoed. The result fails the predefined
criterion of reducing positive nondetections while preserving binder hits.
Treat this panel as evaluated when choosing data for the next hypothesis.

| Compound | Static matches, baseline → confined | Ensemble matches, baseline → confined |
| --- | ---: | ---: |
| Benzofuran | 7 → 7 | 6 → 6 |
| Indene | 7 → 7 | 6 → 6 |
| `ZINC33947720` | 3 → 1 | 3 → 1 |
| Furan | 6 → 6 | 6 → 6 |
| 2,5-Dimethylfuran | 3 → 3 | 3 → 3 |
| 2,1-Benzisoxazole | 6 → 6 | 5 → 5 |
| Azulene | 5 → 5 | 5 → 5 |

The group-readable run archive is
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-l99a-confirmatory-20261204.jKHOtZPO/`.
It includes the original frozen receptor bundle, the manifest, generated
poses, all decisions, timings and attribution. `SHA256SUMS` binds its 71
files with digest `97438690fcdeec2ecdd6221a7fe5de2150916851dd90fc93d79814c98f806867`.
The aromatic panel digest is
`28860c7f5da6d08cc697e6f553df0ebf867f4a2c3b89857d153c7d800bb27159`.
An independent ledger readback verified the report and input digests,
compound identities, pose order and receptor slots for all 1,344 decisions.

The source code was `faf2f65ece1f51d64a9b72078966639741059575`, with
Python 3.14.10 from `MolI_dev@3.14` and editable local providers. Serial
execution used logical CPU 7, one numerical thread, nice 19, idle I/O
priority, a 3 GiB address-space limit and a 180 s wall limit. Pose
preparation took 4.58 s at peak RSS 284,796 KiB. Evaluation took 39.90 s
at peak RSS 410,172 KiB. The saved execution record includes the driver
and provider identities.

From the checkout in the development environment, set `archive` to the
shared run directory and choose a new output directory for replay.

```bash
python -m devtools.run_l99a_confirmation "$archive/inputs/frozen" \
  "$archive/panel.json" "$archive/poses" "$archive/plan.json" \
  confirmatory-replay --panel-sha256 "$(cat "$archive/panel.sha256")"
```

## Crystallographic indole pose challenge — 2026-12-04

The two indole poses deposited by Spiliopoulou et al. test whether the
confinement rule retains directly observed ligand geometries. For each
complex, map the same 35 receptor atoms from `181L` by chain, residue
number, residue name and atom name. Evaluate the nine deposited indole
heavy atoms in the hull of the mapped holo structure. Also evaluate the
same coordinates after fitting 150 common Cα atoms outside residues
107–115 against the matched apo crystal and the original `181L` receptor.
The historical `185L` indole geometry provides a reference for the same
compound. All structures used chain A and alternate location A for the
protein.
[Spiliopoulou et al., Figure 6](https://doi.org/10.1038/s42004-025-01784-9) ·
[9R4F](https://www.rcsb.org/structure/9R4F) ·
[9R4G](https://www.rcsb.org/structure/9R4G) ·
[9R4H](https://www.rcsb.org/structure/9R4H)

| Indole structure | Own holo hull | Apo `9R4F` hull | `181L` hull |
| --- | ---: | ---: | ---: |
| `9R4G`, 1 s | −0.323 Å | −0.262 Å | −0.240 Å |
| `9R4H`, 10 s | −0.280 Å | −0.162 Å | −0.141 Å |
| `185L`, historical | −0.285 Å | −0.221 Å | −0.201 Å |

The cells give the largest signed offset of any heavy-atom center from
the hull planes. All centers are inside all three hulls for the evaluated
poses. The measured displacement of the F helix in the two recent
complexes is compatible with the apo and original receptor hulls under
this criterion. The challenge evaluates deposited positions and tests
geometric containment. Its inputs, executable receiver and result are in
the same archive. `indole.json` has digest
`e8f9bb8274ee29830d3b7fa43952c48a5c6932793c14f508f8b033e90842843c`.
It took 5.07 s with peak RSS 424,440 KiB on one logical CPU.

```bash
PYTHONPATH="$PWD" python "$archive/check_indole_poses.py" \
  "$archive/inputs/frozen" "$archive/inputs/indole"
```

On December 4, RCSB still returned `HPUB` for all ten entries
`29NF`–`29NO` from the room-temperature serial follow-up. When the models
are available, extend the same deposited-pose test to the reported open
state and keep all time points grouped under indole. Kamenik's confirmed
state-specific complexes offer a complementary target for comparing
ligand recovery across receptor states. Keep the earlier geometry controls
and compared compounds identified when selecting a new evaluation set.
[RCSB holdings example](https://data.rcsb.org/rest/v1/holdings/status/29NF) ·
[Serial crystallography follow-up](https://doi.org/10.64898/2026.03.26.714466) ·
[Kamenik et al., receptor-state assignments](https://doi.org/10.1073/pnas.2106195118)

## Deposited poses across receptor states — 2026-12-04

Test the original aromatic-site hypothesis on one deposited ligand pose
for each cavity state reported by Kamenik et al. The three controls are
`7LOD` (closed), `7LOG` (intermediate) and `7LX6` (open). Evaluate each
pose first against its own crystal receptor, then against the Merski
references `4W52` (closed), `4W57` (intermediate) and `4W59` (open).
`7LOD` supported the earlier development panel, `7LOG` appeared in the
earlier comparison and `7LX6` in upstream geometry checks. Their status
is diagnostic.
[Kamenik et al., Table 1 and Figure 4](https://doi.org/10.1073/pnas.2106195118) ·
[Merski et al., cavity states](https://doi.org/10.1073/pnas.1500806112)

Reconstruct the ligand graph from the wwPDB Chemical Component Dictionary
and verify its InChIKey. Use the deposited coordinates of each heavy
atom by exact CCD atom name. Fit all six receptors to `181L` using the
150 common chain A Cα atoms outside F-helix residues 107–115. Apply the
same rigid transform to each source pose for all its evaluations. Choose
the maximum-occupancy protein alternate per residue for Kamenik's
complexes and alternate A in the references. The `7LOD` F-helix branch
uses alternate C at occupancy 0.63. The `7LOG` F-helix branch uses
alternate A at 0.92. Retain alternate choices in the receipt.

All queries share the original essential aromatic disk, with radius
`0.40 nm` and maximum normal angle 30°. Each query uses 35 protein
exclusion spheres of radius `0.12 nm`. These use identical atom keys in
the aligned deposits, with protein atoms selected before query construction.
Use the native evaluator to record the aromatic assignment and each
protein–ligand exclusion clash. Independently recompute every sphere
distance from the saved query and pose coordinates.

| Deposited pose | Own receptor | Closed `4W52` | Intermediate `4W57` | Open `4W59` |
| --- | --- | --- | --- | --- |
| `7LOD`, closed | Match | Match | Match | Match |
| `7LOG`, intermediate | Match | Match | Match | Match |
| `7LX6`, open | Match | 3 clashes | 4 clashes | Match |

The aromatic site was assigned in all 12 evaluations. Val111 accounts
for all seven clash pairs, from CB and CG1 in `4W52` and CB, CG1 and
CG2 in `4W57`. For `7LX6`, the closest ligand-to-exclusion center
distances are 0.057 nm (closed), 0.094 nm (intermediate) and 0.302 nm
(open). In its own receptor the closest distance is 0.336 nm. The
independent coordinate check reproduced all 12 native decisions and
all seven clash pairs. The previously fixed exclusions can distinguish
the observed open ligand geometry in this comparison. The smaller
closed and intermediate poses fit all three references. This establishes
a pose-level diagnostic for these crystals and this fixed query.

The archive is
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-l99a-state-challenge-20261204/`.
Its 31 files include the source mmCIF and CCD, native poses, serialized
queries, reader and the two evaluation records. `SHA256SUMS` has digest
`c183829f0a88866ad92285eb6f9cf02aa558c25f16ca7f928a082c72fda39161`.
The result digest is
`1339e9ebdc33724e805b949b60ffe06daa498e69b6210cb3e74f0b5eb2183770`.
The run took 9.49 s with peak RSS 423,628 KiB. It used source
`24c855b8fd9c3e96a9424801e9ef038df3443ce6`, Python 3.14.10 from
`MolI_dev@3.14`, one logical CPU and one numerical thread, nice 19,
idle I/O priority, a 3 GiB address-space limit and an 80 s wall limit.

```bash
PYTHONPATH="$PWD" python "$archive/run_state_challenge.py" \
  "$archive/inputs" state-challenge-replay
```

The next diagnostic is to repeat the check for the other two observed
open-state poses, `7LX7` and `7LOJ`, and test the sensitivity to deposited
alternate conformations before proposing a state-specific screening rule.
Reserve unused ligand series for evaluating that rule. The hold on the
serial indole structures remains tracked in the preceding section.

## Open crystal poses and receptor alternates — 2026-12-04

Extended the deposited-pose diagnostic to the three Kamenik open-state
complexes `7LX6`, `7LX7` and `7LOJ`. Verified the CCD graphs and atom names
before placing the heavy atoms at their deposited coordinates. `7LX7`
contains one modeled ligand pose with occupancy 0.89. The other two poses
have occupancy 1.0. The primary hypotheses retain the same aromatic disk
and 35 exclusion spheres of radius 0.12 nm.
[Kamenik et al., Table 1 and Figure 4](https://doi.org/10.1073/pnas.2106195118) ·
[Merski et al., cavity states](https://doi.org/10.1073/pnas.1500806112)

Fit the six primary structures to `181L` using 151 common core Cα atoms
outside residues 107–115. The different panel contributes one additional
common Cα compared with the preceding check. For minor branches, apply
the same rigid transform as for the corresponding primary structure.
Switch residue 109 in `4W52`, residues 109–113 in `4W57`, and residues
106–114 in `4W59`, using the deposited labels and occupancies. The matched
holo control changes Met106 from B to A in each Kamenik structure. Met106
is outside the 35-atom exclusion map.

All 27 native evaluations assigned the required aromatic site. A zero
in the table denotes a match. Positive values count exclusion clashes.

| Receptor and selected alternate | `7LX6` | `7LX7` | `7LOJ` |
| --- | ---: | ---: | ---: |
| Own holo, dominant branch | 0 | 0 | 0 |
| Own holo, Met106 A | 0 | 0 | 0 |
| `4W52` A, closed reference | 3 | 4 | 4 |
| `4W52` B | 3 | 4 | 4 |
| `4W57` A, intermediate reference | 4 | 4 | 3 |
| `4W57` B | 0 | 0 | 0 |
| `4W57` C | 3 | 5 | 3 |
| `4W59` A, open reference | 0 | 0 | 0 |
| `4W59` B | 4 | 2 | 4 |

An independent read of the saved query and pose coordinates reproduced
12 matches and 15 rejections, including all 54 clash pairs. Every clash
involved Val111. The four original `7LX6` comparisons retained their
match and clash identities. The minor `4W57` B backbone is closest to
the open reference at 0.374 Å F-helix Cα RMSD and admits all three poses.
The minor `4W59` B backbone is closest to the closed reference at 0.168 Å
and rejects all three. The different responses support binding each
query to its selected receptor coordinates and alternate label. The
three ligands are prior geometric controls and the output measures
compatibility of the deposited poses.

The evidence is under
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-l99a-open-alternates-20261204/`.
The 24-file `SHA256SUMS` has digest
`9f15b7de5a9db7e6c62e48e4f479442131ece6ee487eb9c7f1442da1c631fba0`.
The decision record digest is
`193485eead3526cb68a2232ca03f46dbd5a6dabf01f39ecd9a3f4a1902a120b6`.
The sources remain in the previous state-challenge and Kamenik directories.
The run took 13.28 s with peak RSS 423,536 KiB. It used Python 3.14.10
from `MolI_dev@3.14`, source `6759e23a1436d49155f4d02e4545555c174fb7a2`,
one logical CPU and one numerical thread, nice 19, idle I/O priority,
a 3 GiB address-space limit and a 100 s wall limit.

From the checkout in the development environment, set `scratch` to a
private task directory. The existing shared archives supply the inputs.

```bash
phmt_data=/fast_data_2/MolI/pharmacophoremt/local_data
baseline="$phmt_data/phmt-l99a-state-challenge-20261204"
archive="$phmt_data/phmt-l99a-open-alternates-20261204"
PYTHONPATH="$PWD" python -B "$archive/run_state_alternates.py" \
  "$baseline/inputs" "$phmt_data/phmt-l99a-kamenik.LcgaaLg2" "$scratch/replay"
python -B "$archive/verify_state_alternates.py" "$scratch/replay" \
  "$baseline/run/result.json"
```

Use these controls to set up a state-resolved comparison in which every
sampled pose is tested in the same selected receptor coordinates. Keep
the resulting geometric calls separate from compound-level assay labels,
and reserve new chemical series for confirmation.

## Generated poses across fixed receptor alternates — 2026-12-05

Froze five known crystal controls and the archived receptor queries in a
plan before evaluation. The ligand controls were `7LOD` (closed),
`7LOG` (intermediate), and `7LX6`, `7LX7` and `7LOJ` (open). The plan
SHA-256 is `b5564fca760204e443d790439713e115ad8055dc962b6e3c277fe3e4a7bc4b6b`.
[Kamenik et al., Table 1 and Figure 4](https://doi.org/10.1073/pnas.2106195118)

Reused the frozen ETKDGv3 procedure with four conformers, 96 placements
per ligand, and a 1.5 Å radius for sampling heavy-atom centroids around
the common `181L` site anchor. The common site transform places each
ligand's series once. Each identical pose was then evaluated against its
own holo query and all seven reference queries (`4W52` A/B, `4W57`
A/B/C, and `4W59` A/B). The comparison uses the same essential aromatic
disk and the archived 0.12 nm exclusions for each receptor. The deposited
poses supply a geometry reference. RMSD uses symmetry-aware heavy-atom
correspondence in the common coordinate system.

| Ligand | Holo hits | `4W52` hits | `4W57` hits | `4W59` hits | Best sampled RMSD (Å) | Best matched holo RMSD (Å) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `7LOD` | 3 | 3 | 6 | 6 | 1.841 | 1.841 |
| `7LOG` | 3 | 3 | 4 | 4 | 2.216 | 2.216 |
| `7LX6` | 4 | 4 | 4 | 4 | 2.956 | 4.491 |
| `7LX7` | 1 | 0 | 0 | 0 | 3.384 | 4.662 |
| `7LOJ` | 3 | 3 | 3 | 3 | 3.186 | 6.163 |

All 3,840 evaluations completed with 125 matches. Each reference column
shows the same hit count and pose membership across its tested alternates.
Across the four primary/alternate pairs and five ligands, 108 paired poses
had different clash counts and none changed its final geometric call.
The closed reference admitted fewer poses for `7LOD` and `7LOG` than the
intermediate and open references. It admitted the same poses for the three
open controls. The open-state separation observed for the deposited poses
therefore did not transfer to the generated pose set.

The deposited heavy-atom centroids for the open controls sit 3.01–3.39 Å
from the sampling anchor, beyond the 1.5 Å placement radius. The closest
generated poses also missed the required aromatic disk. The best accepted
holo poses for the open controls were 4.49–6.16 Å RMSD from the deposits.
These are geometric matches with weak recovery of the observed ligand
poses. To test receptor-state effects under improved coverage, compare
the current sampler with a sampler centered on eligible ligand rings,
holding the receptor queries and matched per-receptor budget fixed.
Reserve fresh ligand series for the subsequent confirmation.

The run and the independent reconstruction of all sphere and ring calls
and symmetry-aware RMSDs are in
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-l99a-generated-state-matrix-20261205/`.
The 22-file `SHA256SUMS` digest is
`7e8d4d39fa467001b6bb6af0048d4c0eb3f4a20d2aba8cd6d287509a9b6afa7b`.
The decision record digest is
`f5a75379c37ebe8db51b51618955d7fe8433d86311b8ca16029b54fbff669934`.
The queries and deposited poses are read at their original shared paths.
The run took 85.34 s at peak RSS 402,956 KiB and the independent check
took 9.38 s at 359,876 KiB. The run used Python 3.14.10 in `MolI_dev@3.14`,
source `ec1b532d55b19c5145022213d5517e648cdd0333`, one logical CPU and
one numerical thread, nice 19, idle I/O priority, a 3 GiB address-space
limit, and a 230 s wall limit.

From the checkout in the development environment, set `scratch` to a
private task directory covered by the cleanup workflow.

```bash
phmt_data=/fast_data_2/MolI/pharmacophoremt/local_data
archive="$phmt_data/phmt-l99a-generated-state-matrix-20261205"
PYTHONPATH="$PWD" python -B "$archive/run_generated_pose_matrix.py" \
  "$phmt_data" "$scratch/replay"
PYTHONPATH="$PWD" python -B "$archive/verify_generated_pose_matrix.py" \
  "$phmt_data" "$scratch/replay"
```

## Ring-centered placement with fixed orientations — 2026-12-05

Reused each of the 96 generated poses per ligand from the preceding
matrix and kept the eight receptor queries per ligand. Translate one
native aromatic-ring center to the fixed disk center plus the original
pose's centroid displacement from the site anchor. Sort native rings
by their atom indices and cycle through them in blocks of four poses.
The three two-ring controls each receive 48 placements per ring. The
comparison changes the translation anchor while preserving the four
conformers, original rotations, 1.5 Å jitter schedule and query budget.
The deposited poses serve as RMSD references after placement.

| Ligand | Holo hits, previous → ring-centered | Best sampled RMSD (Å) | Best matched holo RMSD (Å) |
| --- | ---: | ---: | ---: |
| `7LOD` | 3 → 9 | 1.841 → 1.455 | 1.841 → 1.666 |
| `7LOG` | 3 → 10 | 2.216 → 2.011 | 2.216 → 2.143 |
| `7LX6` | 4 → 4 | 2.956 → 2.859 | 4.491 → 5.928 |
| `7LX7` | 1 → 2 | 3.384 → 3.263 | 4.662 → 6.848 |
| `7LOJ` | 3 → 10 | 3.186 → 2.914 | 6.163 → 4.535 |

All 3,840 evaluations completed and the geometric hit count rose from
125 to 279. Comparing identical pose indices at each query gives 195
gains and 41 losses. The three open ligands yielded the same accepted
pose indices in the closed, intermediate and open primary references.
For example, `7LX7` gained two hits in each reference. The only binary
change across receptor alternate pairs was `7LOG`, which lost one hit
between `4W59` A and B.

The best sampled RMSD improved for all five ligands. For the three open
ligands the closest sampled pose still missed the aromatic disk. The
centered ring in each closest pose was within 1.5 Å of the disk center
and its axis differed by 56.0–67.7° from the disk normal, above the fixed
30° tolerance. The best accepted holo pose improved for `7LOJ` and moved
farther from the deposited pose for `7LX6` and `7LX7`. Ring centering alone
increased geometric hits while leaving the open-specific pose recovery
unresolved. The next diagnostic should vary ring orientation under the
same ring-centered schedule and compare against the unchanged-rotation
arm, keeping the frozen query and equal evaluation budget.

The independent readback checked each archived pose's rigid translation,
preserved jitter and ring assignment, and reconstructed all native
sphere and aromatic calls and symmetry-aware RMSDs. The 18-file archive
is at
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-l99a-ring-centered-20261205/`.
Its `SHA256SUMS` digest is
`270ef0a6aea153fe3f9c500d293b379edd969442cd952a812fa87ba6c9f4645f`.
The result digest is
`fef879dcaba348295bb4a30809882d3c3765372fbf9efe842f0e1ac3acffd1f7`.
The comparison links the original generated-pose archive by its manifest
digest and reads it in place.

The run used source `81da6aecb3200a72b05f99315dbca4b25c32f87d` and Python
3.14.10 in `MolI_dev@3.14`. One logical CPU and one numerical thread with
nice 19, idle I/O priority, a 3 GiB address-space limit and a 230 s wall
limit gave 90.91 s elapsed and 377,040 KiB peak RSS. The verification
took 9.87 s and 362,604 KiB peak RSS.

From the checkout in the active development environment, use a private
task directory for `scratch`.

```bash
phmt_data=/fast_data_2/MolI/pharmacophoremt/local_data
archive="$phmt_data/phmt-l99a-ring-centered-20261205"
PYTHONPATH="$PWD" python -B "$archive/run_ring_centered_matrix.py" \
  "$phmt_data" "$scratch/replay"
PYTHONPATH="$PWD" python -B "$archive/verify_ring_centered_matrix.py" \
  "$phmt_data" "$scratch/replay"
```

## Aromatic ring orientation at fixed centers — 2026-12-05

Reused the ring-centered archive, its 96 pose indices per ligand and
the same eight queries per ligand. For each pose, keep the selected
ring center fixed and apply the shortest proper rotation from its
least-squares plane normal to the closer sign of the shared disk
normal. This keeps the conformer, ring assignment and center jitter
and changes the ring orientation. The deposited coordinates enter
the RMSD readout after placement.

| Ligand | Holo hits, centered → oriented | Best matched holo RMSD (Å), centered → oriented | Hits only in the open primary reference |
| --- | ---: | ---: | ---: |
| `7LOD` | 9 → 92 | 1.666 → 0.851 | 0 |
| `7LOG` | 10 → 81 | 2.143 → 1.011 | 0 |
| `7LX6` | 4 → 79 | 5.928 → 1.759 | 1 |
| `7LX7` | 2 → 81 | 6.848 → 2.835 | 0 |
| `7LOJ` | 10 → 73 | 4.535 → 3.294 | 2 |

The chosen ring satisfies the aromatic disk in each of the 3,840
evaluations by construction. Of these, 3,178 pass the full geometric
query, with 2,915 gains and 16 losses relative to the ring-centered
arm. The best accepted holo pose moved closer to the deposited pose
for all five controls. Many poses also passed across different states.
For `7LX6`, the best holo pose at 1.759 Å RMSD passed all three primary
references. A different pose at 1.978 Å was accepted only by `4W59`
among the primary references. It also passed open-like `4W57` B and
clashed in closed-like `4W59` B. The two open-only `7LOJ` placements
showed the same alternate pattern and had RMSDs of 6.449 and 6.658 Å.
The controlled orientation improves pose recovery on the tested
ligands. Recognition of the experimental receptor state remains a
limited result in this set.

Freeze the orientation option and its budget for the next comparison
on unevaluated chemical series. Measure pose recovery in crystal
binders and geometric hit calls on reviewed nondetections when
evaluating screening selectivity.

The independent verification reconstructed every proper rotation,
checked preservation of all ring centers and the minimum angular
change, and recomputed all aromatic and exclusion calls and
symmetry-aware RMSDs. The evidence is in
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-l99a-ring-oriented-20261205/`.
The 18-file `SHA256SUMS` digest is
`472a56a9b72f47c83ca610dfc621a06409dd7b759333781bcdc04fbcb948639a`.
The decision record digest is
`f43c55192d148c449f302b34c58d5fc718c482ba80437ee7a12fb27bb8e14b6a`.
The replay and verification use existing shared inputs in place.

The run used source `b3701ed2a4dd8d4052e3771ba36abcc38b0acdf1`, Python
3.14.10 from `MolI_dev@3.14`, one logical CPU, one numerical thread,
nice 19, idle I/O priority, a 3 GiB address-space limit and a 230 s
wall limit. It took 95.50 s at 377,192 KiB peak RSS. The verification
took 9.51 s at 284,516 KiB peak RSS.

From the checkout in the active development environment, use a private
task directory for `scratch`.

```bash
phmt_data=/fast_data_2/MolI/pharmacophoremt/local_data
archive="$phmt_data/phmt-l99a-ring-oriented-20261205"
PYTHONPATH="$PWD" python -B "$archive/run_ring_oriented_matrix.py" \
  "$phmt_data" "$scratch/replay"
PYTHONPATH="$PWD" python -B "$archive/verify_ring_oriented_matrix.py" \
  "$phmt_data" "$scratch/replay"
```

## Assay and crystal coverage for new L99A series — 2026-12-05

Compared the held-out protocol, the independent confinement panel and the
generated-pose ligands using the existing typed Bemis–Murcko series rule.
Their union contains 28 series. The remaining workbook candidates contain
two aromatic binders and zero aromatic nondetections. The 17 nonaromatic
binders and 16 nonaromatic nondetections in the remaining workbook retain
their source labels and fall outside the aromatic-query comparison.

| Workbook binder | Primary L99A assay evidence | Exact identity in RCSB PDB |
| --- | --- | --- |
| 1,2-Benzisoxazole (row 11) | Morton Table 1(a), maximum ΔTm +0.4 °C | `0R1` in `4EKS` only. Both chains have Ala99 and His102, so the structure is L99A/M102H. |
| Benzothiophene (thianaphthene, row 68) | Morton Table 2, association constant (13.6 ± 1.2) × 10³ M⁻¹ at pH 5.5 and 29 °C | Both exact queries returned zero component hits. |

The RCSB searches used exact InChIKey and exact molecular graph matching.
The benzofuran control returned `BZF` in `182L`, whose deposited
coordinates contain Ala99 and Met102. The two workbook binders add typed
series but are close analogues of the previously tested 2,1-benzisoxazole
and benzofuran. Neither contributes an L99A pose reference in this search.
[Morton et al., Tables 1 and 2](https://doi.org/10.1021/bi00027a006) ·
[RCSB Search API](https://search.rcsb.org/) ·
[4EKS](https://www.rcsb.org/structure/4EKS) ·
[182L](https://www.rcsb.org/structure/182L)

All 23 aromatic nondetections in Morton Table 1(b) map to six series
already covered by the protocol or the confinement panel. Graves et al.
2008 reported two further L99A nondetections at 10 mM, both in the
previously used benzene series. The thieno[2,3-c]pyridine nondetection
from Mobley et al. is already represented by workbook row 81. The reviewed
Kamenik supplement still leaves compound-specific outcomes for the 15
unconfirmed screen entries unresolved.
[Graves et al., Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC2752715/#T1) ·
[Mobley et al., Table 4](https://doi.org/10.1016/j.jmb.2007.06.002) ·
[Kamenik thermal identity review](#kamenik-thermal-identity-review--2026-12-01)

Keep the ring orientation method fixed at 96 placements per ligand per
query. A new selectivity benchmark requires a dataset with compound-level
detections and nondetections in unused aromatic series, documented assay
conditions and deposited positive poses for the receptor variant used for
scoring. Review that evidence before binding a cohort and running placements.

The reproducible series audit and the RCSB query and coordinate review
records are under the shared validation root in
`phmt-l99a-series-intake-20261205.J94eldd1/`. The five-file `SHA256SUMS`
digest is `6d4651d51bad49b60dc9c37c65582c3a0f3642392d414cf0b6ee498f3a83261e`.
The series audit reproduced byte for byte with Python 3.14.10 and
RDKit 2026.09.2. The reviewed source and coordinate digests are recorded
in the archive. This was an evidence review before pose generation.

## Independent L99A/M102Q panel — 2026-12-05

The polar L99A/M102Q cavity supplies both experimental labels and deposited
positive poses. Use it to test transfer of the geometric method. The L99A
controls retain Met102. All five source structures for the new panel have
Ala99 and Gln102 in chain A. The six compounds have distinct typed series
and share none of the 28 series in the earlier L99A audit.
[Prior series audit](#assay-and-crystal-coverage-for-new-l99a-series--2026-12-05) ·
[Wei et al., polar cavity](https://doi.org/10.1016/S0022-2836(02)00777-5)

| Compound | Experimental outcome in L99A/M102Q | Pose or assay record |
| --- | --- | --- |
| Thieno[3,2-b]thiophene | Binding by ITC, ΔG −4.67 ± 0.17 kcal/mol | [3HUQ](https://www.rcsb.org/structure/3HUQ), J1Z A:164, alternatives A and B |
| 4,5,6,7-Tetrahydroindole | Binding by ITC, ΔG −4.61 ± 0.09 kcal/mol | [3HUA](https://www.rcsb.org/structure/3HUA), JZ9 A:165 |
| 4-Chloro-1H-pyrazole | Binding detected by thermal upshift above 1 mM | [3HTF](https://www.rcsb.org/structure/3HTF), JZ6 A:166 and A:167 |
| 7-Amino-5-hydroxy-s-triazolo[1,5-a]pyrimidine | Binding not detected | Graves Table 5 polar decoy 2, Table S5 row 13 |
| 2-Aminobenzimidazole | Binding not detected | Graves Table 5 polar decoy 3, Table S5 row 14 |
| Adenine | Binding not detected | Graves Table 5 polar decoy 5, Table S5 row 16 |

Boyce et al. measured ITC at pH 6.8 and 10 °C. Graves et al. tested the
three tabled nondetections by thermal upshift at pH 6.8 with 38% ethylene
glycol. Their methods give a study-wide range of 1–10 mM. Compound-specific
concentrations and detection limits remain unreported. The primary panel
has two binders and three nondetections. Report compound-level outcomes
and reserve broader selectivity estimates for a larger cohort.
[Boyce et al., Table 1 and Methods](https://doi.org/10.1016/j.jmb.2009.09.049) ·
[Graves et al., Table 5 and Methods](https://doi.org/10.1021/jm0491187) ·
[Graves et al., Table S5](https://doi.org/10.1021/jm0491187.s001)

Use the phenol ring in `1LI2` A:400 as the independent site reference.
Register chain A by Cα author residues 80–160 with a proper rigid
transformation. The `1LGU` BME A:400 centroid is 0.92 Å from the
reference ring center. Clear it when preparing the receptor for the
unoccupied-site comparison. The two `3HUQ` alternatives both lie in
the canonical cavity, with occupancy 0.25 each. In `3HTF` the two
instances are simultaneously occupied, at 1.21 Å (A:167) and 6.00 Å
(A:166) from the ring center. Retain the two instances in the
structural record and report the weak dual-occupancy binder separately
from the primary single-ligand comparison.
[1LI2](https://www.rcsb.org/structure/1LI2) ·
[1LGU](https://www.rcsb.org/structure/1LGU) ·
[Boyce et al., crystal structures](https://doi.org/10.1016/j.jmb.2009.09.049)

Prepare and verify the cleared `1LGU` receptor and the site transform
before pose evaluation. Compare centered and ring-oriented placements
at the same 96 placements per ligand per query, reusing conformers and
centers as in the L99A control. Bind the query before scoring the
panel. Use the test crystal coordinates for receptor-aligned,
symmetry-aware pose recovery, with both deposited `3HUQ` alternatives
as references. Record the geometric calls on the three reviewed
nondetections under their assay labels.
[Completed comparison](#polar-cavity-placement-results--2026-12-05)

The manifest, five mmCIF files, three CCD files and PubChem identity
responses are in `phmt-l99a-m102q-intake-20261205.1jTKIhR5/` under the
shared validation root. The 12-file `SHA256SUMS` digest is
`14b65f0bc42b1e52375d9c0534e135a53206b64d8a0eece3ba540a31ffd4fb46`.
The panel digest is
`57e249079d8e620b17b486e1937d99de4bcef25c35c4630aeb6fd30f781b471b`.
The replay uses `review_polar_panel.py` in that directory and
`series-review.json` from the prior series archive. The Boyce author
manuscript XML used for the assay review has SHA-256
`62b1ea1b80848e60291f0a32c0f9a8fc5780dea1cb0c7a6ff82150625e76a231`.
[Boyce manuscript at NCBI](https://pmc.ncbi.nlm.nih.gov/articles/PMC2788029/) ·
[Prior series archive](#assay-and-crystal-coverage-for-new-l99a-series--2026-12-05)

## Polar cavity placement results — 2026-12-05

The cleared `1LGU` protein-only receptor retains the 1,290 deposited
chain A atom coordinates. The 81-Cα fit of `1LI2` to `1LGU` has RMSD
0.180 Å, and the transferred phenol pose matches the query. The query
keeps the 0.40 nm aromatic disk radius and 30° tolerance from the L99A
controls. It adds a 0.12 nm exclusion for each of the 107 receptor heavy
atoms within 0.80 nm of the phenol ring center. Verification against the
whole retained protein found no additional clashes from atoms outside
that shell for these placements.

| Compound | Centered → oriented matches | Best accepted crystal RMSD (Å) |
| --- | ---: | ---: |
| Thieno[3,2-b]thiophene | 10 → 89 | 1.157 → 0.845 |
| 4,5,6,7-Tetrahydroindole | 9 → 83 | 1.662 → 0.912 |
| 7-Amino-5-hydroxy-s-triazolo[1,5-a]pyrimidine | 9 → 81 | — |
| 2-Aminobenzimidazole | 9 → 83 | — |
| Adenine | 6 → 81 | — |
| 4-Chloro-1H-pyrazole, single-ligand diagnostic at `3HTF` A:167 | 10 → 94 | 1.986 → 0.747 |

The 960 primary decisions and 192 diagnostic decisions completed. The
independent check reproduced the ring translations and rotations, the
geometric calls and receptor-aligned symmetry-aware RMSDs for both
`3HUQ` alternatives, `3HUA` and the canonical `3HTF` instance. The
other `3HTF` occurrence stays in the structural record. This diagnostic
scores one ligand at a time. The orientation improved the best accepted
pose for each crystal binder and increased matches for every nondetection.
Both arms yielded a geometric hit on every primary compound. These
outcomes support pose recovery on these structures. Selectivity remains
a question for a larger assay-specific applied case.
[Public case summary](../docs/content/validation/lysozyme_receptor_poses.md#polar-cavity-pilot)

The original run directory keeps its pause-time identity
`phmt-l99a-m102q-pilot-paused-20261205.VDtoK6kn/`, with `SHA256SUMS`
digest `a6d7de1421f740b8036e77b4aa228d40d9592355fd7cd9e92552ab7fb5d8f8ac`.
The original status identifies the moment of archiving. The completed
independent verification is in `phmt-l99a-m102q-pilot-verification-20261205.Y7nIvKqM/`,
with `SHA256SUMS` digest
`4e8044abb95226af35628cbe08993a53187a8daf1dc3ce85d1c7fc8dc4ddca56`.
Both directories are relative to the shared validation root. The run
used Python 3.14.10, one logical CPU, one numerical thread, nice 19,
idle I/O priority and a 3 GiB address-space limit. It completed in
57.58 s at 409,824 KiB peak RSS. Verification took 6.59 s at
298,140 KiB peak RSS under the same CPU, thread and memory limits.

From the development checkout, recheck the archived decisions with a
private task directory for `scratch`.

```bash
phmt_data=/fast_data_2/MolI/pharmacophoremt/local_data
run="$phmt_data/phmt-l99a-m102q-pilot-paused-20261205.VDtoK6kn"
review="$phmt_data/phmt-l99a-m102q-pilot-verification-20261205.Y7nIvKqM"
PYTHONPATH="$PWD:$run" python -B "$review/verify_polar_pilot.py" \
  "$phmt_data" "$run" "$scratch/verification.json"
cmp "$review/verification.json" "$scratch/verification.json"
```

Use the [applied-pilot checkpoint](checkpoint.md#pause-and-applied-pilot--2026-12-05)
to decide which of these controls belongs in the next case.

## Choosing five poses for inspection — 2026-12-11

Diego and Liliana own this applied development exercise under
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The December 5 inputs, decisions and reference errors have already been
examined. In particular, only seven of the 83 accepted oriented `3HUA`
structures lie within 2 Å of the crystal. This is a test of what a user
can decide with public tools on an exposed panel. It cannot qualify a
predictor or an independent selectivity study.

### Question and comparison fixed before the new screen

If a user can inspect five accepted poses per compound, does prioritizing
the assigned aromatic center nearest the query center recover a pose within
2 Å of each available crystal reference? Use the [polar panel](#independent-l99am102q-panel--2026-12-05)
and the [original run](#polar-cavity-placement-results--2026-12-05).
Rebuild the cleared `1LGU` receptor and the `1LI2` phenol query with the
public MolSysMT and PharmacophoreMT tools. Check the mapped ring, the
107 exclusions and the phenol control. Reuse the 96 preplaced oriented
structures of each of the five primary molecules, excluding the separate
dual-occupancy diagnostic. Keep every failure distinct from a completed
negative. A missing input, incomplete evaluation or drift in the original
decisions stops the comparison.

1. Retain only whole-query matches. The control takes the first five in
   structure index order. The alternative takes the five smallest distances
   reported for the assigned ring, rounded to six decimal places in Å to
   group numerical ties, then uses the same index order. Preserve both
   selections before reading assay labels or reference RMSDs.
2. Compare the first and best-of-five receptor-aligned heavy-atom RMSDs
   with the best available accepted pose. Use the verified per-index
   symmetry-aware RMSDs, taking the nearer of the two `3HUQ` alternatives
   for each pose. Give the exact probability of at least one recovery
   under uniform sampling of five accepted indices without replacement.
3. Report the other three compounds as assay nondetections with geometric
   counts only. Inspect `3HUA` in the shared coordinates to understand
   what the disk constrains. Retain the full per-pose decisions, query
   and procedure. Use the outcome to choose the next experiment.

### Five-pose results and replay — 2026-12-11

The [executed notebook](../docs/content/cookbook/lysozyme_pose_selection.ipynb)
implements the [declared comparison](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/631cad1885c8ef1ecd60679af24c956bcd629ecd/devguide/receptor_ensemble_screening.md#choosing-five-poses-for-inspection--2026-12-11).
It uses the original two shared archives named above. The notebook
reads the deposited coordinates through MolSysMT, checks the 81
ordered Cα pairs, fits 1LI2 to 1LGU (0.180 Å) and verifies all 1,290
retained protein coordinates. The IPH coordinates from mmCIF need a
complete graph for aromatic recognition. The explicit neutral phenol
graph uses the deposited O1, C1–C6 mapping. The reconstructed disk
agrees up to normal sign. The 107 mapped exclusions, saved-query
readback and transferred phenol control pass. The public triplet search
requires three non-collinear essential centers. The single-disk exercise
therefore starts screening with the archived oriented placements.

All 480 decisions match the original archive. Coverage alone gives
one on all 480, including 63 steric vetoes. Use the native status
before ordering the 417 matches. No computation failed. Both methods
select four of the same five indices for both crystal ligands. Their
best-of-five errors are identical, 1.048 Å for 3HUQ and 2.633 Å for
3HUA. The four exactly centered 3HUA matches at the declared precision
have RMSDs of 2.633–3.741 Å. Index 40 has a 1.272 Å ring offset and
0.912 Å crystal RMSD. The 3HUA ligand nitrogen to 1LGU Gln102 OE1
distances are 5.36 Å for index 0, 3.13 Å for index 40 and 2.90 Å for
the aligned crystal ligand. This comparison uses the same receptor
for each distance. See the [case interpretation](../docs/content/validation/lysozyme_receptor_poses.md#which-five-poses-would-you-inspect)
for the finite-sample comparison. No new ranking method was added.

#### Retained evidence

Under the [shared root](validation_collection.md#shared-validation-data-on-ixtlilton),
open `phmt-t4-pose-selection-20261211.OwUvtzjy/lysozyme_pose_selection.html`
to read the executed notebook without a kernel. The directory's 16 files
have `SHA256SUMS` digest
`dbcfa647cda4c3d58c74f3bb904ea254e8e06d06eccfa0324d92782d208789b1`.
The selections SHA-256 is
`4ef4b7fcd17961dbafec101fb77946eb0eb7e9c21dbc470a79683fa45f503db9`.
The checked-in notebook SHA-256 is
`f26956541b4114fba806736a17545be7249a0584b0229a4d76576814ede84350`.
The inputs, credits for query construction and screening, per-pose
ledger, verification script, plot, environment and run logs are archived.
The ledger preserves each original structure index and the native
quantity record for its assignment distance. The second check recomputes
ring centers from assigned atom coordinates, reconstructs both selections,
checks all exclusion coordinates, uses the archived RMSDs and checks
the N–O distances directly. The comparison does not regenerate the
conformers or the earlier symmetry-aware RMSDs.

The 18 code cells ran on Ixtlilton in `MolI_dev@3.14`, Python 3.14.10,
with the [verified development wheel](evidence/first_use_installed_20261203.json)
unpacked first on the kernel path. The editable registration reported
`0.6.0+43.gdbabe6d` and remains unchanged. A temporary, clean MolSysMT
source copy at `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09` isolated
concurrent development. Its local native binary is archived separately
as `_rust.abi3.so.gz` with uncompressed SHA-256
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
The binary was reused without a new build. This identifies the executed
combination without claiming fresh native compilation or public delivery.
The optional beartype dependency was absent. The run used CPU 7,
one numerical thread, nice 19, idle I/O priority, a 3 GiB per-process
address-space limit and a 180 s timeout. Wall time was 30.87 s.
The strict documentation build used saved outputs. Notebook execution
was verified separately.

All 79 focused source cases passed in `test_excluded_volume_sites.py`,
`test_reference_ligand.py`, `test_pose_evaluation.py` and
`test_public_prepared_screening.py` under `tests/`. The six reporting
and 18 archive checks passed. The report index and local rendered links
in the notebook, cookbook, showcase and lysozyme case passed. The full
source and installed matrix was outside this notebook exercise.

#### Offline replay

Use the development kernel with the versions above and a fresh private
`scratch` directory. For the archived producer, put the unpacked verified
wheel and the pinned MolSysMT source root first on `PYTHONPATH`. In
that isolated source copy use `versioningit --write` and restore the
verified native file under `molsysmt/`. Check the input manifest
digests in the notebook and the evidence digest above before use.
The notebook also runs directly in a compatible development checkout.
Treat any changed provider as a separate execution.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
case_dir="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
original="$PHMT_DATA_ROOT/phmt-l99a-m102q-pilot-paused-20261205.VDtoK6kn"
(cd "$case_dir" && sha256sum --check --quiet SHA256SUMS)
export PHMT_PILOT_OUTPUT="${scratch:?}/result"
cp "$case_dir/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$case_dir/execute.py")
python "$case_dir/verify.py" "$original" "$PHMT_PILOT_OUTPUT"
cmp "$case_dir/selections.json" "$PHMT_PILOT_OUTPUT/selections.json"
```

Review the overlay before choosing the next test. A comparison using
spatial diversity should define the inter-pose metric, symmetry policy,
initial pose and tie handling before evaluation. Preserve this experiment
when changing the procedure.

## Five diverse poses — 2026-12-11

### Decision fixed before selection

This follow-up to the [five-pose comparison](#five-pose-results-and-replay--2026-12-11)
under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
asks whether inspecting diverse placements recovers 3HUA within 2 Å
while retaining recovery of 3HUQ. Diego and Liliana own the case.
The outcome of the previous comparison is known. This is a diagnostic
on the same panel, with no independent prediction or assay claim.

Use the five primary oriented H5MSM files and the exact 480 decisions
from the first notebook. Keep the 417 whole-query matches. Use no
crystal, assay, Gln102 or label information in the selections.
For each ligand compute every pairwise heavy-atom RMSD in the common
receptor coordinates using MolSysMT `get_pairwise_rmsd` with
`method="symmetry_corrected"` and the reference chemical state.
Minimize over the provider's complete declared-graph correspondences.
No realignment, centering, hydrogen coordinates or periodic imaging.
Stop on failed chemistry or an incomplete or inconsistent matrix.

Start with the smallest accepted structure index, as in file order.
Use greedy farthest-first selection. Each subsequent pick maximizes
its minimum distance to any existing pick. Round pair distances to
six decimals in Å for selection and resolve ties by smallest unused
source index. Stop at five distinct indices per molecule. Retain the
original file and center selections unchanged. For each list report
the largest, over accepted poses, of the distances to the nearest pick.
This measures representation of the sample separately from crystal recovery.

For sensitivity, repeat the diversity rule once from every possible
accepted starting index, without choosing a winner. Freeze all lists
before reading the archived per-pose errors. Report the first successful
rank and the best of five for each primary list using the original
symmetry-aware errors and nearer 3HUQ alternative. Report the fraction
of starts with a recovery within 2 Å, including the fraction conditional
on starting outside 2 Å. Compare with drawing five indices uniformly
without replacement and with drawing four after a miss, respectively.
These overlapping lists are a finite sensitivity analysis. The three
assay nondetections have no crystal endpoint. Do not change the panel,
the query or the selection rule in response to the results.

### Diversity results and replay — 2026-12-11

The [executed notebook](../docs/content/cookbook/lysozyme_pose_diversity.ipynb)
applies the rule recorded at `f408a4b357c7d0eb0b74ed101f1b785510a515b9`.
It reads the original screening decisions and retains both comparison
lists from the first notebook. MolSysMT measures distances. RDKit
`MaxMinPicker.Pick` selects from the rounded lower triangle in source
index order. The lists for all 417 starts were serialized before the
crystal comparison. The SHA-256 of `starts.json` is
`00c0f09e53186d10ba7f79b8e4dc352b711d58e3d11cb0d83136a27a8e31f541`.

| Compound | Matches | Primary diverse indices | File radius (Å) | Center radius (Å) | Diverse radius (Å) |
| --- | ---: | --- | ---: | ---: | ---: |
| Thienothiophene (3HUQ) | 89 | 0, 55, 7, 82, 63 | 2.982 | 3.010 | 2.768 |
| Tetrahydroindole (3HUA) | 83 | 0, 30, 5, 17, 14 | 3.570 | 3.187 | 2.880 |
| Triazolopyrimidine derivative | 81 | 0, 45, 64, 52, 44 | 3.766 | 4.262 | 3.408 |
| 2-Aminobenzimidazole | 83 | 0, 43, 55, 63, 6 | 3.885 | 3.820 | 3.677 |
| Adenine | 81 | 0, 11, 30, 91, 23 | 3.326 | 3.386 | 3.340 |

The covering radius uses the full precision distances. Four compounds
have a smaller radius than in file order. Neither crystal improves.
The first 3HUQ pick is within 2 Å and the best of five is 1.132 Å
(file order 1.048 Å). All five 3HUA picks miss, with the same best
error of 2.633 Å as file order.

| Crystal | Successful starts | Uniform five | Recovered after first miss | Uniform four after miss |
| --- | ---: | ---: | ---: | ---: |
| 3HUQ | 80/89 (89.9%) | 95.4% | 40/49 (81.6%) | 91.7% |
| 3HUA | 15/83 (18.1%) | 36.4% | 8/76 (10.5%) | 30.5% |

Uniform probabilities are exact for sampling without replacement.
The overlapping starts give no independent replicates. A subsequent
inspection of selection counts shows why 3HUA is difficult here.
Only three of seven close placements ever appear after the initial
pick, taking eight of 332 later slots. Index 16 (3.551 Å) recurs
45 times. The best available index 40 (0.912 Å) never recurs. Use
diversity for inspecting alternatives on this panel. This exercise
does not support using it as a general pose ranking criterion.

#### Independent distance and selection checks

The checker uses RDKit to enumerate full-graph correspondences with
chirality and projects them onto the heavy atoms. It measures each
pair with `CalcRMS` and explicit maps, then recomputes the greedy
choices without the picker. All 17,202 pairs agree with MolSysMT
within 1.8 × 10⁻¹⁵ Å. All 417 lists, radii, first hits and conditional
comparisons agree. The pairwise Ackredit record reopens with four
items and eight uses.

Removing hydrogens before finding the maps in the independent check
allowed a swap of nitrogens 2 and 9 in 2-aminobenzimidazole with
different attached hydrogen counts. This changed 1,714 distances by
more than 10⁻⁸ Å. For structures 36 and 51 it gave 0.399 Å instead of
1.850 Å. Section 7 preserves the discrepancy as a control. MolSysMT
already used the complete graph. No selection or source change was needed.

#### Retained evidence and reproduction

Use the [shared data root](validation_collection.md#shared-validation-data-on-ixtlilton).
The notebook checks both input manifests and the files it reads.
The independent checker verifies every listed input file.

| Directory relative to the root | Contents | SHA-256 of `SHA256SUMS` |
| --- | --- | --- |
| `phmt-l99a-m102q-pilot-paused-20261205.VDtoK6kn` | Original placed structures and reference errors | `a6d7de1421f740b8036e77b4aa228d40d9592355fd7cd9e92552ab7fb5d8f8ac` |
| `phmt-t4-pose-selection-20261211.OwUvtzjy` | Decisions, comparison lists and execution driver | `dbcfa647cda4c3d58c74f3bb904ea254e8e06d06eccfa0324d92782d208789b1` |
| `phmt-t4-diversity-20261211.kIBSpAYM` | Twelve files including notebook input, standalone HTML, matrices, selections, figure, summary, environment and independent check | `6ff9839017733622da094760f36e3e48ee83b9bea3a2d5fd1b9ab6f919e31cbc` |

The executed notebook in Git has SHA-256
`f4475b57df800f63d0f5e0f2d6fcbf63cabff770c42e8b702622349f60555b60`.
Both Jupyter executions used the [first exercise environment](#offline-replay)
including MolSysMT `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`, the
same native binary, Python 3.14.10 and RDKit 2026.09.2 on Ixtlilton.
The first run took 8.22 s under the same CPU 7 affinity, one thread,
nice 19, idle I/O priority, 3 GiB per-process address-space limit
and 180 s timeout. The 12 code cells ran again from the shared input
in fresh scratch. Both runs produced byte-identical lists, distances,
summaries and independent check output.

The strict Sphinx HTML build used the saved outputs. All 170 local
references in both notebooks, the cookbook and showcase indexes and
the validation page resolved in the rendered articles. The report
index, six reporting tests and 18 evidence archive tests passed.
This documentation experiment leaves package source and the separate
full validation and release gates unchanged.

Prepare a fresh private `scratch` directory and the pinned development
kernel as in the first exercise. Verify the three manifest digests
against the table before replaying.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-diversity-20261211.kIBSpAYM"
(cd "$study" && sha256sum --check --quiet SHA256SUMS)
export PHMT_DIVERSITY_OUTPUT="${scratch:?}/result"
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$pilot/execute.py")
python "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_DIVERSITY_OUTPUT"
for file in starts.json pairwise.json summary.json; do
    cmp "$study/$file" "$PHMT_DIVERSITY_OUTPUT/$file"
done
```

Next, check the prepared Gln102 side chain and ligand donor states.
If the chemistry supports a directional contact, predefine the
distance, angular criterion and treatment of missing geometry before
testing it as an optional preference. Keep the five-pose budget and
the donor-free 3HUQ control. Retain these exposed results separately
from any future independent test.

## Optional Gln102 contact — 2026-12-11

### Decision fixed before the contact comparison

Under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194),
Diego and Liliana are testing whether a ligand donor pointing toward
1LGU Gln102 OE1 helps choose five placements to inspect. The baseline
3HUA overlay and the two reported nitrogen distances motivated this
question. This is an exploratory comparison on exposed compounds.

The archived heavy-atom receptor has incomplete connectivity evidence.
Automatic feature recognition on it failed the MolSysMT completeness
check. Keep the original receptor unchanged. Verify the deposited
chain A residue 102, side-chain atom names, elements, occupancies,
coordinates and GLN component CD–OE1 double and CD–NE2 single bonds.
Declare only OE1 as the putative acceptor, conditional on that amide
orientation. Do not override the graph check or infer a hydrogen bond.
Use PharmacophoreMT `get_features` for donor–hydrogen pairs in the
reference state of each prepared ligand. Require explicit H coordinates.
Stop on ambiguous mapping, missing data or degenerate geometry.

Keep all 480 oriented decisions, every original veto and the five
primary compounds. For each of the 417 matches, give priority if
any one donor–H pair has D–OE1 distance in [2.5, 3.5] Å and D–H–OE1
angle at H of at least 130°. Use full precision in receptor coordinates
without imaging or fitting. The upper distance and minimum angle follow
the [ERα exercise](../docs/content/cookbook/prepared_eralpha_interface.md#diagnose-evaluated-empty-interaction-families).
The lower distance is a pilot safeguard against prioritizing very short
contacts. Count those separately. This choice is not a physical cutoff
calibration.

Use a stable partition of file order, preferred poses first, filling
to five from all remaining matches. Count each pose once. Repeat with
distance alone to isolate the effect of direction. A molecule with no
donor must retain file order, including 3HUQ. Freeze both sets of lists
before opening the per-pose crystal errors. Report preference counts
for all five compounds, first successful rank, best error, number of
recoveries in five and close poses inside each preferred set for each
crystal. Use the original ≤2 Å endpoint and nearer 3HUQ alternative.
Compare against file order, ring centering and diversity. The primary
question is whether the directional list recovers 3HUA while preserving
3HUQ. Do not adjust the thresholds, preparation or ranking after seeing
the outcome. No activity, binding or generalization claim follows.

### Gln102 results and replay — 2026-12-11

The [third notebook](../docs/content/cookbook/lysozyme_gln102.ipynb)
implements the comparison specified at
`a2a22dd3ab1b9b27ef216e67315bf73cf6a42c1f`. The archived protein has
1,290 atoms and 1,310 bonds. MolSysMT rejected automatic recognition
because completeness was undeclared. The targeted check found a
single deposited 1LGU A GLN102 with nine full-occupancy atoms, no
alternate sites and coordinates matching the prepared residue within
10⁻⁶ Å. CD, OE1 and NE2 have receptor indices 794, 795 and 796.
The deposited GLN component orders and the local receptor neighbors
support a specified carbonyl oxygen at 795. This check does not
resolve amide orientation or qualify the entire receptor graph.

PharmacophoreMT `get_features` identified the explicit donor–H pairs
on the one reference state of each ligand. MolSysMT `get_distances`
and `get_angles` measured the coordinates of each D, H and fixed OE1
triplet. No receptor or ligand coordinates were optimized. Counts
below refer to distinct accepted poses. A short contact is any
donor–OE1 separation below 2.5 Å. A different donor in that pose
can still meet the preference.

| Compound | Matches | Donor–H pairs | Short | Distance | Directional |
| --- | ---: | ---: | ---: | ---: | ---: |
| Thienothiophene (3HUQ) | 89 | 0 | 0 | 0 | 0 |
| Tetrahydroindole (3HUA) | 83 | 1 | 0 | 2 | 0 |
| Triazolopyrimidine derivative | 81 | 3 | 10 | 13 | 6 |
| 2-Aminobenzimidazole | 83 | 3 | 8 | 16 | 4 |
| Adenine | 81 | 3 | 11 | 19 | 11 |

Both preferences return 3HUQ indices 0–4 with four close poses, the
first already within 2 Å and best error 1.048 Å. For 3HUA the distance
list is 40, 63, 0, 1, 2. Only the first is close. The directional
preference returns 0–4 with zero hits and best error 2.633 Å.
The [baseline](#five-pose-results-and-replay--2026-12-11) and
[diverse](#diversity-results-and-replay--2026-12-11) lists also missed
3HUA. The exported comparison includes all 25 lists and the number
of close placements among the preferred indices before filling to five.

For tetrahydroindole the sole pair is N4–H11 (zero-based atom indices).
Index 40 gives 3.132 Å and 123.993°, with crystal error 0.912 Å.
Index 63 gives 3.182 Å and 117.541°, with crystal error 2.584 Å.
Index 51 has crystal error 1.173 Å and angle 166.100° but lies
0.012 Å beyond the upper distance limit. These are post-selection
diagnostics. Neither threshold was moved. Among the three assay
nondetections, 21 placements meet both criteria. The geometry can
guide inspection within this panel. A physical interaction and
screening selectivity remain unestablished.

#### Verification and retained files

The independent checker enumerates explicit heteroatom–H bonds in
the five RDKit graphs. All such pairs here are N–H. It reads OE1
from 1LGU, measures distances and angles from RDKit conformers with
an independent vector calculation, and sorts the indices by preference
and original position. It recomputes symmetry-aware RMSDs from the
archived aligned crystal structures with RDKit `CalcRMS` without fitting.
All 480 decisions, 417 matches, 818 triplets, 288 reference comparisons
and 25 lists passed. Maximum discrepancies were 3.55 × 10⁻¹⁵ Å for
distance, 4.58 × 10⁻¹³ degrees for angle and 8.88 × 10⁻¹⁶ Å for RMSD.
The donor feature credit reopens with eight items and eight uses.
The archive verifier checks every listed file of all four input runs.

Paths are relative to the [shared root](validation_collection.md#shared-validation-data-on-ixtlilton).
The [preceding table](#retained-evidence-and-reproduction) identifies
the three inputs for placements, decisions and diversity. The fourth
input is `phmt-l99a-m102q-intake-20261205.1jTKIhR5`, with manifest
SHA-256 `14b65f0bc42b1e52375d9c0534e135a53206b64d8a0eece3ba540a31ffd4fb46`.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-gln102-20261211.FNR5ePub/SHA256SUMS` (12 files) | `c4d29126bf3c41386e590fbb4c8449c46afcd872c814750e6cf22f82b5f40fc8` |
| Executed notebook in Git | `1ba34a1b76d3d80a848d5d83ece0a5dd6203917b426843180a4afe731d681c7e` |
| `selections.json` before crystal readback | `758a776ad1a31938940f8760dc8c8e81cee944e2fec7efce124d3eaecd1f780b` |

Use the [first exercise environment](#offline-replay) with its
unpacked PharmacophoreMT development wheel, pinned MolSysMT source
and native file. Gemmi was 0.7.5. The saved Jupyter run on Ixtlilton
took 8.70 s with CPU 7, one numerical thread, nice 19, idle I/O,
a 3 GiB address-space limit per process and 180 s timeout.
All 11 code cells ran again from the shared input. Both runs produced
identical selection, geometry and summary bytes and verification text.
The strict HTML build used the saved cell outputs. All 188 local
references checked in the three notebooks, indexes and validation
article resolved. The standalone HTML includes the plot and links to
its two predecessors.

The report index, six reporting tests and 18 evidence archive tests
passed. All 29 focused source tests in `tests/test_molsysmt_feature_routes.py`
and `tests/test_interaction_donor_geometry.py` passed with the pinned
MolSysMT source. Local pytest used the installed development build of
Pytest Receptor `1.2.3+6.g4687c72` in LLM mode. These source checks
are separate from the notebook's verified wheel and the pending full
validation and public delivery gates.

Use a new private `scratch` directory with the verified environment
above. Check the retained manifest digest before running the driver.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-gln102-20261211.FNR5ePub"
(cd "$study" && sha256sum --check --quiet SHA256SUMS)
export PHMT_GLN_OUTPUT="${scratch:?}/result"
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$pilot/execute.py")
python "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_GLN_OUTPUT"
for file in selections.json geometry.json summary.json; do
    cmp "$study/$file" "$PHMT_GLN_OUTPUT/$file"
done
```

Next, verify 1LI2 Gln102 and compare its aligned OE1 position with
1LGU using the same 81 Cα pairs as the original query. Hold the
417 placements, vetoes, donor–H pairs and thresholds fixed. Record
preference changes and check the donor-free control. Evaluate
uncertainty in hydrogen placement separately.

## Sensitivity to the position of OE1 — 2026-12-11

### Decision fixed before moving the acceptor

Diego and Liliana are following up the [contact comparison](#gln102-results-and-replay--2026-12-11)
under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
Does substituting the aligned 1LI2 Gln102 OE1 position for the deposited
1LGU position change which of the five selected poses are close to the
crystal? Both structures were already used to build the query. These
are two coordinate choices on an exposed panel, with no independent
validation or evidence of the frequency of either state.

Check the chain A Gln102 residue, unique atom assignments, occupancy
and deposited GLN carbonyl definition in both original files. Reproduce
the 81 ordered Cα pairs at residues 80–160. Require the aligned 1LI2
residue to match the original transformation. Use the deposited OE1
labels without flipping either amide. Stop on ambiguous mapping,
inconsistent baseline or missing geometry.

Keep the 480 archived decisions, 63 vetoes, 417 matches, ligand
coordinates including H, donor pairs and five inspection slots fixed.
Change only the position of the putative acceptor. Keep both preference
rules, full precision, stable file order and the ≤2 Å crystal endpoint.
Reproduce the original distance and angle matrices and both lists
before interpreting any change. Freeze the paired lists before reading
the reference errors. Require identical lists for donor-free 3HUQ.

Report the aligned OE1 displacement, preference gains and losses by
compound and overlap in the first five choices. For both crystals
report best error, first successful rank and recovery count in five.
Inspect 3HUA indices 40, 51 and 63 from the preceding exercise, and
identify the boundaries crossed. Do not choose a winning receptor,
pool the lists, adjust thresholds or recalculate exclusions. Holding
the original steric decisions fixed isolates one geometric effect.
A complete comparison of two prepared receptors would require a
separate experiment.

### OE1 position results and replay — 2026-12-11

The [executed notebook](../docs/content/cookbook/lysozyme_oe1_position.ipynb)
applies the protocol at `0a465ef8c20fcb9a4c9cae8bf96463c89c2e1bf5`.
The original 1LGU and 1LI2 files each have a unique chain A Gln102
with nine full-occupancy atoms, no alternate sites and the expected
CD–OE1 and CD–NE2 component orders. MolSysMT aligned the 81 Cα pairs
with RMSD 0.180059 Å. The nine aligned 1LI2 positions agree with
the archived transformation within 10⁻⁶ Å. The shifts of CA, CD, OE1
and NE2 were 0.1061, 0.3293, 0.3272 and 0.3304 Å respectively.
The amide assignments are conditional on the deposited labels.

PharmacophoreMT reproduced all prior donor–H pairs. The original
1LGU geometry and selections matched the third exercise. The following
counts compare 1LGU with aligned 1LI2. Gains and losses count distinct
preferred structure indices. Overlap counts shared indices in the
five inspections after filling from file order.

| Ligand | Distance count | Gained / lost | Overlap | Directional count | Gained / lost | Overlap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Thienothiophene | 0 → 0 | 0 / 0 | 5 | 0 → 0 | 0 / 0 | 5 |
| Tetrahydroindole | 2 → 7 | 5 / 0 | 1 | 0 → 2 | 2 / 0 | 3 |
| Triazolopyrimidine derivative | 13 → 16 | 4 / 1 | 4 | 6 → 6 | 1 / 1 | 4 |
| 2-Aminobenzimidazole | 16 → 18 | 4 / 2 | 3 | 4 → 5 | 1 / 0 | 4 |
| Adenine | 19 → 18 | 4 / 5 | 3 | 11 → 11 | 2 / 2 | 4 |

3HUQ retains indices 0–4 in both comparisons. Four are within 2 Å,
the first is close and the best RMSD is 1.048 Å. For 3HUA the two
distance lists share only index 40.

| 3HUA preference | OE1 source | Indices | First hit | Within 2 Å | Best RMSD |
| --- | --- | --- | ---: | ---: | ---: |
| Distance | 1LGU | 40, 63, 0, 1, 2 | 1 | 1/5 | 0.912 Å |
| Distance | 1LI2 | 26, 34, 40, 51, 56 | 1 | 4/5 | 0.912 Å |
| Directional | 1LGU | 0, 1, 2, 3, 4 | — | 0/5 | 2.633 Å |
| Directional | 1LI2 | 26, 51, 0, 1, 2 | 1 | 2/5 | 1.173 Å |

The distances at indices 26 and 51 change from 3.576 to 3.274 Å
and from 3.512 to 3.197 Å. Both angles already met the 130° minimum.
Index 40 remains below it at 123.993° and 121.164°. Index 63 passes
distance in both cases but earlier indices displace it. Equal counts
can also hide changes. The directional count for adenine stays at
11 while two indices enter and two leave. All three nondetections
retain preferred poses. These results concern a single point with
frozen 1LGU vetoes. No second receptor screen or activity assessment
was performed.

#### Checks and retained evidence

The checker reads both deposits with Gemmi, fits the 81 Cα pairs
independently with SciPy `Rotation.align_vectors` and obtains an
OE1 separation of 0.32723902 Å. It reads the five RDKit ligand graphs,
checks their explicit heteroatom–H bonds, measures distances and
angles with vector arithmetic, sorts each list and recomputes the
aligned reference errors with RDKit `CalcRMS`. It verified 480
decisions, 417 accepted placements, 1,636 triplets, 20 lists and
288 reference comparisons. Maximum differences were 1.02 × 10⁻¹⁴ Å
for distance, 7.53 × 10⁻¹³ degrees for angle and 8.88 × 10⁻¹⁶ Å for
RMSD. The donor capture reopens with eight items and eight uses.

Use the [shared root](validation_collection.md#shared-validation-data-on-ixtlilton).
The four verified input runs are the original
[intake and Gln102 experiment](#verification-and-retained-files)
and the [placed structures and first exercise](#retained-evidence-and-reproduction).
Their exact paths and manifest digests are also in the notebook and
the independent checker.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-oe1-20261211.y6SlGiK2/SHA256SUMS` (12 files) | `ec80d386be7d4dd76c999361d03fedc0ebbf5f5accfadd2bb3d591b992f2e15f` |
| Executed notebook in Git | `8adf0a3788325f87c2863a7bfea786439943b13b38b6223dc029a5d3088ea751` |
| `selections.json` before crystal readback | `c7eb89d8660f534d58e269882d9035cb03a4a06443bdcf1446b454120969f3d0` |

The [first pilot environment](#offline-replay) was reused with
Gemmi 0.7.5 and SciPy 1.18.1. On Ixtlilton the recorded run took
12.86 s with CPU 7, one numerical thread, nice 19, idle I/O,
3 GiB address space per process and a 180 s timeout. Replaying the
11 code cells from the shared copy reproduced the geometry, lists,
summary and verification text byte for byte. The strict Sphinx build
used saved outputs. All 205 local references in the four notebooks,
two indexes and the validation article resolved. The standalone HTML
contains its plot and links to the preceding exercises.

The report index, six reporting tests and 18 evidence archive tests
passed. All 29 source tests in `tests/test_molsysmt_feature_routes.py`
and `tests/test_interaction_donor_geometry.py` passed with the pinned
MolSysMT source and the same local Pytest Receptor development build
as in the preceding experiment. Full source, installed and release
qualification retain their separate scope.

Check the retained manifest digest above. Use the pinned kernel,
unpacked development wheel and provider in a fresh private `scratch`
directory as in the first exercise.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-oe1-20261211.y6SlGiK2"
(cd "$study" && sha256sum --check --quiet SHA256SUMS)
export PHMT_OE1_OUTPUT="${scratch:?}/result"
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$pilot/execute.py")
python "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_OE1_OUTPUT"
for file in selections.json geometry.json summary.json; do
    cmp "$study/$file" "$PHMT_OE1_OUTPUT/$file"
done
```

Next, audit the N4–H11 geometry of tetrahydroindole from the original
prepared conformers through the placement transforms. Keep the two
OE1 positions and the original heavy atoms fixed when assessing the
effect of the ligand hydrogen.

## Tetrahydroindole donor geometry — 2026-12-11

### Decision fixed before rebuilding H11

Under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194),
Diego and Liliana are following up the [OE1 comparison](#oe1-position-results-and-replay--2026-12-11).
Could the position of N4's hydrogen explain why index 40 passes
distance but misses the 130° requirement? The earlier crystal errors
are known. Treat this as a sensitivity check on one ligand and state.

First trace N4–H11 through the exact source SMILES, implicit and
explicit hydrogen inventory, four seeded RDKit ETKDGv3 conformers
and all 96 placements. Reconstruct the archived site-relative,
ring-centered and oriented coordinates including the 13 vetoed poses.
Require coordinate agreement within 10⁻⁶ Å, proper rotations and the
same atom correspondence. Stop on a discrepancy. Check the hydrogen
separately by fitting heavy atoms only.

For a second placement method use MolSysMT fixed-state hydrogen
addition with RDKit local coordinates on each original heavy-atom
conformer. Require the same neutral aromatic [nH] state and one
explicit donor on N4. Use only the H bonded to N4. Keep every
other original coordinate. Rebuild separately on the placed heavy
atoms as a control for the order of placement and reconstruction.
Report N–H lengths, H displacements and direction changes. Include a
geometric control using the rebuilt direction at the original length
to separate direction from bond length. Do not optimize toward OE1,
choose a protonation state or move the ring.

For the 83 accepted indices use both previously measured OE1 positions
and the original 2.5–3.5 Å and ≥130° criteria. Keep the five inspection
slots, stable file order, original 1LGU vetoes, and ≤2 Å crystal
endpoint. Distance lists must remain unchanged. Reproduce the previous
directional lists, retain the donor-free 3HUQ control and freeze the
new lists before scoring. Report all changes of preference, angular
margins for indices 26, 40 and 51, first hit, best RMSD and close
count in five. Do not tune a cutoff or infer an experimental H position.

### H11 results and replay — 2026-12-11

The [fifth notebook](../docs/content/cookbook/lysozyme_h11.ipynb)
applies the protocol at `79e140263514e565734f33c76203a7a7185215f3`.
The original neutral SMILES `c1cc2c([nH]1)CCCC2` declares one hydrogen
on aromatic N4. RDKit added indexed H atoms before embedding. The
[preparation implementation](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/508e403aa677f34078524685883f19f5d1b59915/devtools/prepare_l99a_candidate_poses.py)
used ETKDGv3 with seed 2075248739, one thread, 100 iterations,
chirality enforcement and no RMS pruning. Each of the four original
conformers supplies 24 placements, assigned by structure index modulo
four. The 96 poses therefore represent only four initial N–H geometries.

The replay used the archived quaternions, translations and ring
rotations. The largest H11 deviation from the archived site-relative,
centered and oriented structures was 7.13 × 10⁻¹⁵ Å. The independent
checker used SciPy to fit the nine heavy atoms for each of the 288
structures, leaving H11 out of every fit. Its largest H11 discrepancy
was 1.08 × 10⁻¹⁴ Å. The original placements preserve the hydrogen.

MolSysMT `build.add_missing_hydrogens` supplied a second local placement
from the fixed state on each heavy-atom conformer, using RDKit
with `pH=None` and no optimization. PharmacophoreMT identified the
same N4–H11 donor. Only the rebuilt H11 entered the comparison.
Applying the original transformations to that H and rebuilding
directly on each placed structure with the same RDKit engine agreed
within 1.5 × 10⁻¹⁴ Å. This checks the order of operations.

| Conformer | Original N–H (Å) | Rebuilt N–H (Å) | H displacement (Å) | Direction change (°) |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 1.0563 | 1.0300 | 0.0328 | 1.079 |
| 1 | 1.0576 | 1.0300 | 0.0326 | 0.951 |
| 2 | 1.0588 | 1.0300 | 0.0307 | 0.588 |
| 3 | 1.0599 | 1.0300 | 0.0397 | 1.435 |

For the 83 accepted poses the largest change in N–H–OE1 angle from
the original to the rebuilt H was 1.877° with 1LGU and 1.962° with
aligned 1LI2. No angle crossed 130°. Index 40 remained below the
threshold. Its shortfall changed from 6.007° to 4.153° with 1LGU and
from 8.836° to 6.874° with 1LI2. Using the rebuilt direction at the
original length left shortfalls of 4.661° and 7.476° respectively.

All three variants reproduced the [previous five-pose lists](#oe1-position-results-and-replay--2026-12-11).
With 1LGU the directional preference remains empty and the five
default choices miss 3HUA (best 2.633 Å). With aligned 1LI2 the
preferred indices remain 26 and 51. The first succeeds, two of five
are close and the best error is 1.173 Å. Distance alone still recovers
one and four poses respectively with best error 0.912 Å in both.
The donor-free 3HUQ control keeps indices 0–4. These modeled H
positions do not account for the loss of index 40 under the angular
criterion. The experiment cannot establish an actual hydrogen position
or the effect of a different chemical state.

#### H11 evidence and reproduction

The checker used RDKit geometry on all 498 triplets (83 matches,
two oxygen positions, three H variants) and recomputed 96 heavy-atom
crystal RMSDs without fitting. Distance and angular differences
were at most 4.44 × 10⁻¹⁵ Å and 5.77 × 10⁻¹³ degrees. The feature
capture reopens with nine items and eleven uses. The independent
checker verifies the three input manifests and all their files.

The [shared root](validation_collection.md#shared-validation-data-on-ixtlilton)
holds the [placements and first exercise](#retained-evidence-and-reproduction)
and the [paired OE1 measurements](#checks-and-retained-evidence).
The new notebook and checker include their exact paths and digests.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-h11-20261211.RK91lA86/SHA256SUMS` (12 files) | `f168783c4c6286a077d3f6c6b47d0e2a7f0d54e655b9a505fa28cd8165be5f04` |
| Executed notebook in Git | `433630eca3a0dcfbf33ba084e9df4ddaf4a91d71b12fd7e739bcf129577baaa1` |
| Frozen directional lists in `selections.json` | `f0f3b93f59253c2be0baf1d701b5df320fddf05c7fc88e6f7ae45cc02dee19de` |

The [pilot environment](#offline-replay) retained RDKit 2026.09.2
and SciPy 1.18.1. The recorded execution took 9.86 s on Ixtlilton
with CPU 7, one numerical thread, nice 19, idle I/O, a 3 GiB address
space limit per process and 180 s timeout. All 13 code cells ran again
from shared storage. Geometry, selections, summary and verification
text matched byte for byte. The strict Sphinx build used saved
outputs. All 224 local references checked across the five notebooks,
two indexes and validation page resolved. The standalone HTML includes
its plot and links to the preceding comparison.

The six reporting tests, 18 evidence archive tests and report index
passed. All 41 focused source cases in `test_molsysmt_feature_routes.py`,
`test_interaction_donor_geometry.py` and `test_eralpha_hydrogens.py`
passed under the same provider and local Pytest Receptor development
build as the preceding exercise. Four warnings reported the removal of
`b_factor` and `occupancy` when adding hydrogens in the EST tests.
Those tests check attribute loss under the intersection policy. The
H11 exercise emitted no such warning. The optional beartype checks
remain unavailable. Full qualification and release gates are separate.

Verify the retained manifest digest above and use a fresh private
`scratch` directory with the original development wheel and pinned
MolSysMT provider as in the first exercise.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-h11-20261211.RK91lA86"
(cd "$study" && sha256sum --check --quiet SHA256SUMS)
export PHMT_H11_OUTPUT="${scratch:?}/result"
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$pilot/execute.py")
python "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_H11_OUTPUT"
for file in selections.json geometry.json summary.json; do
    cmp "$study/$file" "$PHMT_H11_OUTPUT/$file"
done
```

Next, check whether 3HUA indices 26 and 51 survive the aligned
1LI2 protein exclusions. Verify that receptor and its atom inventory
before repeating the 480 decisions. Preserve the original 1LGU
replay as the control and use the original H coordinates.

## Paired receptor exclusions — 2026-12-11

### Decision fixed before screening the second protein

Under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194),
Diego and Liliana are testing whether 3HUA indices 26 and 51 survive
the steric exclusions of the protein that supplied the 1LI2 oxygen.
The [single-point comparison](#oe1-position-results-and-replay--2026-12-11)
retained the original 1LGU vetoes. Keep it as the baseline for the
effect of changing the remaining protein coordinates. The crystal
examples are known and this comparison is exploratory.

Both deposits contain 1,290 protein heavy atoms in chain A residues
1–162, with unique full-occupancy positions. Both list ASN163 and
LEU164 as unobserved. Check identity by residue number, residue name,
atom name and element. Use the observed protein only, with no waters,
ions, BME or phenol and no added atoms. Verify the original alignment
of 81 Cα atoms and the archived positions of both Gln102 oxygens.

For each protein independently build 1.2 Å exclusion spheres at all
observed protein atoms within 8 Å of the same phenol disk center.
Retain the original 4 Å aromatic disk and 30° tolerance. Check the
phenol control and replay the 480 original oriented placements with
their original hydrogens for each receptor. Require the full 1LGU
decision ledger to reproduce. Compare every clash with a separate
all-protein heavy-atom calculation, including atoms outside the shell.
Stop on incomplete evaluation, unaccounted clashes or an ambiguous
correspondence. Do not change either shell in response to the results.

Report matched in both, gained, lost and vetoed in both by compound.
For indices 26, 40 and 51 record the nearest protein–ligand heavy-atom
pair and distance in each protein. For each receptor apply the original
distance and directional preferences using its own OE1 and its own
accepted placements, including newly eligible poses. Keep file order
within each group, five inspections and the 2 Å reference endpoint.
Check the donor-free control against each receptor's own file order.
Freeze the lists before comparing crystal errors. Distinguish survival
of an individual pose from inclusion in five and from recovery of the
crystal. Do not pool receptors or infer binding from geometric matches.

### Paired exclusion results and replay — 2026-12-11

The [sixth notebook](../docs/content/cookbook/lysozyme_paired_receptors.ipynb)
applies the decision at `15091913839d2465cfd702e7d862bd219915c17e`.
All 1,290 observed protein atoms in each chain A map uniquely by
residue number and name, atom name and element. No protein positions
have alternate sites or partial occupancy. Both deposits lack
coordinates for ASN163 and LEU164. The 1LI2 alignment on the original
81 Cα pairs reproduced every protein position under the archived
transform within 10⁻⁶ Å. No missing residues, waters, ions, phenol
or BME entered the protein exclusions.

The same 4 Å phenol disk and 30° tolerance were used for both queries.
The 8 Å shell in 1LGU contains 107 atoms. The 101 atoms in the 1LI2
shell are a subset by identity. Both queries passed the transferred
phenol control after JSON readback. All 480 original 1LGU ledger
rows were reproduced, including aromatic assignments and clashes.
All 480 aromatic assignments remained identical with 1LI2.

| Compound | Matches 1LGU → 1LI2 | Both | Gained | Lost | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| Thienothiophene | 89 → 87 | 86 | 1 | 3 | 6 |
| Tetrahydroindole | 83 → 84 | 82 | 2 | 1 | 11 |
| Triazolopyrimidine derivative | 81 → 79 | 78 | 1 | 3 | 14 |
| 2-Aminobenzimidazole | 83 → 82 | 81 | 1 | 2 | 12 |
| Adenine | 81 → 82 | 78 | 4 | 3 | 11 |
| **All** | **417 → 414** | **405** | **9** | **12** | **54** |

All 21 changes involve a single vetoing atom on the rejected side.
All those atoms belong to both shells. A follow-up examination found
eight losses at Gln102 OE1, three at Ile78 CG1 or CG2 and one at
Val103 CG2. Gains remove clashes at Leu84 O, Val87 CG1 and Tyr88 N
or CB. 3HUQ index 23 (crystal RMSD 1.628 Å) changes from a 1.250 Å
separation to 1.045 Å at OE1 and loses its match. Its five-pose
control still retains indices 0–4, four close poses and best RMSD
1.048 Å. All three assay nondetections have matches in both proteins.

| 3HUA index | Nearest ligand and protein atoms | 1LGU (Å) | Aligned 1LI2 (Å) | Crystal RMSD (Å) |
| ---: | --- | ---: | ---: | ---: |
| 26 | C6 and Val103 CG2 | 1.876 | 1.915 | 1.729 |
| 40 | C6 and Ile78 CG1 | 2.817 | 2.776 | 0.912 |
| 51 | C3 and Ala99 CB | 2.442 | 2.592 | 1.173 |

Ligand labels use zero-based atom indices. All three placements pass
both 1.2 Å steric checks. The directional 1LGU list has no close pose.
With 1LI2, indices 26 and 51 are the first two picks and both recover
3HUA. The best error in five is 1.173 Å. Distance alone recovers one
and four poses respectively, best 0.912 Å in both. Both crystal
ligands retain their lists from the [oxygen-only comparison](#oe1-position-results-and-replay--2026-12-11).
The separation at index 26 illustrates why surviving the pilot spheres
is insufficient evidence for physical packing.

#### Paired receptor evidence

The notebook measured all heavy-atom distances with MolSysMT and
explicitly selected the entire second system. The checker independently
read the two deposits with Gemmi, refitted their Cα atoms with SciPy,
and used RDKit ligand coordinates and SciPy pairwise distances. It
verified 11,888,640 separations and all 960 decisions, including 79
clashing pairs for 1LGU and 78 for 1LI2. The minimum distances to
protein atoms outside the shells were 2.815 and 2.699 Å. No additional
veto was found. The checker also reproduced 1,920 donor angles, 288
crystal errors and 20 five-pose lists. All four attribution records
reopened successfully.

Use the [shared root](validation_collection.md#shared-validation-data-on-ixtlilton).
The archived inputs are the [original deposits](#verification-and-retained-files),
[placements and first notebook](#retained-evidence-and-reproduction)
and [OE1 comparison](#checks-and-retained-evidence). The notebook and
checker pin all four input paths and manifest digests. The shared
run keeps both native queries, decision ledgers, site maps, geometry,
comparisons, figure, standalone HTML, execution input and verifier.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-receptors-20261211.WKLzxsqE/SHA256SUMS` (19 files) | `8542bf5f3a834d33fbaf47e8bdac15d40729d83e9cb6ceff8ee00904bb6554b7` |
| Executed notebook in Git | `27647d65c1831452269e42227d89c79ff2584b86c999c7641ca0c8fa0cc8ff42` |
| Selection lists before reading errors | `9af341795199e435f15e9f1674bb093b90f306d11599ad4a9acfe32bca0a4c49` |

The recorded run used the [first exercise environment](#offline-replay)
on Ixtlilton with Gemmi 0.7.5, CPU 7, one numerical thread, nice 19,
idle I/O, a 3 GiB per-process address-space limit and 180 s timeout.
Wall time was 54.70 s. The shared input reproduced all 16 code cells,
with byte-identical ledgers, geometry, selections, summary and
verification text.

All 140 focused source cases in `test_curation.py`,
`test_excluded_volume_sites.py`, `test_reference_ligand.py`,
`test_pose_evaluation.py`, `test_public_prepared_screening.py` and
`test_molsysmt_feature_routes.py` passed under the pinned provider
with local Pytest Receptor `1.2.3+6.g4687c72`. The report index,
six reporting tests and 18 evidence archive tests passed. The strict
Sphinx build used saved outputs. All 245 local references checked
in the six notebooks, two indexes and validation article resolved.
The standalone HTML includes its figure and links to earlier exercises.
Optional beartype checks were unavailable. Full validation and public
delivery retain their separate gates.

Verify the shared manifest against the table before replay. Use a new
private `scratch` directory with the pinned environment above.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-receptors-20261211.WKLzxsqE"
(cd "$study" && sha256sum --check --quiet SHA256SUMS)
export PHMT_PAIRED_OUTPUT="${scratch:?}/result"
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$pilot/execute.py")
python "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_PAIRED_OUTPUT"
for file in selections.json geometry.json summary.json 1LGU-decisions.jsonl 1LI2-decisions.jsonl; do
    cmp "$study/$file" "$PHMT_PAIRED_OUTPUT/$file"
done
```

Next, compare short contacts at 3HUA indices 26, 40 and 51 with the
deposited ligand in its own protein and in the aligned 1LGU and 1LI2
proteins. Check occupancy and alternate positions in 3HUA first.
Retain the distinction between a small crystal RMSD and local packing.

## Comparing short contacts with 3HUA — 2026-12-12

### Decision before measuring the deposited contacts

Continue [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
with the [paired screen](#paired-exclusion-results-and-replay--2026-12-11)
unchanged. Compare the deposited JZ9 ligand and the original oriented
tetrahydroindole placements 26, 40 and 51 in each protein. These indices
were chosen after inspecting their crystal errors and closest contacts.
Use the comparison for diagnosis only. Keep the 1.2 Å exclusions, match
decisions and inspection lists fixed. Do not relax or refit a ligand.

In 3HUA the nine JZ9 heavy atoms at author chain A residue 165 have
occupancy 0.50 and no alternate label. The observed protein spans
residues 1–163. Of 1,461 protein positions, 1,139 have no alternate
label and 161 each carry A and B across 26 residues. Keep the blank
positions and add one label at a time. Include partial occupancies.
Verify the same 1,300 atom identities in both sets. These two views
sample the deposited coordinates without asserting correlated motion,
a unique ligand partner or occupancy weights. Exclude solvent, other
hetero groups, hydrogens and unobserved atoms.

Use the original 81 Cα pairs (author residues 80–160, blank or A) to
align 3HUA to 1LGU. Apply one proper rigid transform to JZ9 and both
protein views. Check the archived JZ9 reference and the two aligned
proteins from the paired screen. Repeat with blank or B for the 16
split Cα positions to measure alignment sensitivity. Preserve the
original 1LGU and 1LI2 coordinates and the three placements throughout.
Require a unique element and connectivity mapping to the JZ9 atom
names. Stop on an ambiguous mapping or failure to reproduce the six
previous nearest pairs and distances.

For every ligand and protein combination, report the minimum distance
and both atom identities among all heavy atoms and among carbon pairs.
Also compare the same atom pairs across placements at Val103 CG2
(ligand index 6), Ile78 CG1 (6), Ala99 CB (3) and Gln102 OE1 (N4).
Verify all distances independently from the deposits, including the
untransformed JZ9 contacts in its own protein. Distinguish these
deposited distances from transfers into another protein. No activity,
energy, occupancy assignment or new rejection threshold follows.

### Short contact results and replay — 2026-12-12

The [seventh notebook](../docs/content/cookbook/lysozyme_short_contacts.ipynb)
applies the protocol at `1517eb5ebf0678b5c387791c141a3675305c81e3`.
All three original placements remained matched in both archived
ledgers. The six closest pairs and distances reproduced. Reading
the prepared graph against JZ9 gives a single heavy-atom mapping.
Ligand indices 3, 4 and 6 correspond to CAI, NAG and CAD respectively.
The 3HUA reference rebuilt from the deposit agrees with the archived
coordinates within 10⁻⁶ Å under the original alignment.

#### Same atoms, different placements

The table follows the three original nearest pairs. Each entry gives
the separation in ångströms for the crystal ligand followed by the
separation for the indicated pose in the **same protein**. Only the
first value in the 3HUA column comes from a deposited complex.

| Ligand and protein atoms | Pose | 3HUA A and B | 1LGU | 1LI2 |
| --- | ---: | ---: | ---: | ---: |
| CAD and Val103 CG2 | 26 | 3.542 → 1.828 | 3.601 → 1.876 | 3.635 → 1.915 |
| CAD and Ile78 CG1 | 40 | 3.832 → 2.929 | 3.712 → 2.817 | 3.679 → 2.776 |
| CAI and Ala99 CB | 51 | 3.509 → 2.558 | 3.406 → 2.442 | 3.566 → 2.592 |

In the deposited complex the closest carbon pair is CAD and Leu84
CD2 at 3.216 Å. Transferring JZ9 changes that pair to CAF and Val111
CG1 in 1LGU (3.082 Å) and CAA and Leu121 CD1 in 1LI2 (3.149 Å).
The [case table](../docs/content/validation/lysozyme_receptor_poses.md#does-the-crystal-show-the-same-short-carbon-contacts)
reports these minima separately from the fixed pairs. The closest
pair at index 40 in 3HUA is CAF and Val103 CG2 (2.845 Å). This
placement has the smallest RMSD (0.912 Å) and the largest minimum
carbon separation among these three poses in each protein.

The short CAD–Val103 CG2 contact follows index 26 across all three
proteins. The Val103 atom has full occupancy and no alternate label.
At index 51 a second short contact follows the ligand to Ala99.
Both poses occur in the 1LI2 directional five. The
closest heavy-atom pair for JZ9 is NAG and Gln102 OE1 in every
protein. Their separation is 2.935 Å in 3HUA A and 3.003 Å in B,
2.900 Å after transfer to 1LGU and 2.593 Å in 1LI2. Retain the
element identities when interpreting a short distance.

The 3HUA label sets share 1,139 sites and each contains 161 additional
positions. Fitting with B at the 16 split Cα sites changes the
alignment RMSD from 0.497 to 0.481 Å. The closest pair identities
stay the same in all 16 combinations for both measures. The largest
change in the nearest heavy-atom distance is 0.0301 Å, at index 26
in 3HUA. That distance becomes 1.859 Å. The two 3HUA views describe
possible positions with a half-occupied JZ9. The data here do not
resolve correlated occupancies, physical packing or binding.

#### Independent contact verification

The notebook uses MolSysMT for the fits and all intersystem
distances. The verifier reads the original mmCIF atom rows, checks
occupancies, matches the CCD and prepared graphs with NetworkX,
and repeats the alignments and distances with SciPy. It compares
all JZ9–protein distances in untransformed 3HUA with each fitted copy and
checks the archived reference, both screening proteins and the six
previous matches. Across two alignments, four protein coordinate
sets, four ligand placements and nine heavy atoms, it checked
372,960 separations, 64 minima with atom identities and 128 tracked
pair distances. The maximum difference was 7.46 × 10⁻¹⁴ Å.

#### Shared evidence and offline replay

Use the [shared root](validation_collection.md#shared-validation-data-on-ixtlilton)
and the [first exercise environment](#offline-replay). The notebook
and verifier pin the original intake, placement and paired screen
manifests. The new run contains the input notebook, standalone HTML,
figure, summary, matrices with units, verifier, verification text,
environment and execution logs. The replay from shared storage
reproduced the executed notebook, figure, both JSON files and
verification text byte for byte.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-contacts-20261212.047qHpWh/SHA256SUMS` (10 files) | `e613bb70779cfd2ecadea86dc6da1bd190b2a164d78b344d1860a4259c640aa2` |
| Executed notebook in Git | `60991590ac17d9c22451bcd88f7bbef4c3af16d38a3a65f8caf48b4c0824b013` |
| `summary.json` | `fb43c5b9abcf28bc9a7eb028a86678900138cc1ab0bc9d501e93db7334eef238` |
| `distances.json` | `fcfb650683df1a7c230d49736f9fa8da577949d8b2a613e042d2d8cdd55f7d89` |

Use a fresh private `scratch` directory. Verify the shared manifest
against the table above before running the archived code. The local
Jupyter kernel needs loopback access.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-contacts-20261212.047qHpWh"
(cd "$study" && sha256sum --check --quiet SHA256SUMS)
export PHMT_CONTACT_OUTPUT="${scratch:?}/result"
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$pilot/execute.py")
python "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_CONTACT_OUTPUT" > "$scratch/check.txt"
cmp "$study/verification.txt" "$scratch/check.txt"
for file in summary.json distances.json contacts.png; do
    cmp "$study/$file" "$PHMT_CONTACT_OUTPUT/$file"
done
cmp docs/content/cookbook/lysozyme_short_contacts.ipynb "$scratch/executed.ipynb"
```

The 11 code cells ran in 19.32 s on Ixtlilton in `MolI_dev@3.14`
with the verified unpacked development wheel, pinned MolSysMT source
and original native binary. Execution used CPU 7, one numerical
thread, nice 19, idle I/O, a 3 GiB address-space limit per process
and a 180 s timeout per heavy command.

For source checks, putting the whole provider checkout on the Python
path initially let its `tests` package hide this repository's test
helpers. Exposing just the pinned `molsysmt` package through a
temporary import directory restored collection. All 140 cases in
the [six focused modules](#paired-receptor-evidence) passed with
Pytest Receptor `1.2.3+6.g4687c72`. The report index, six reporting
tests and 18 archive tests passed. The strict Sphinx build used
saved outputs. All 264 local references checked in the seven
notebooks, two indexes and case article resolved. Both HTML views
include the figure with alternative text. Optional beartype checks
were unavailable. Full qualification and public delivery remain
pending.

Next, measure the minimum carbon separations across all 96 original
oriented tetrahydroindole placements per screening protein. Keep
rejected placements visible and locate the existing five-pose choices
and transferred JZ9 in those distributions without changing selection.

## Carbon contacts across the oriented placements — 2026-12-12

### Decision before measuring the full distributions

For [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194),
put the [three inspected placements](#short-contact-results-and-replay--2026-12-12)
in the context of all 96 original oriented tetrahydroindole structures.
Keep each paired-screen decision, assignment, exclusion, protein
coordinate and ligand placement fixed. Use the original A alignment
for the transferred JZ9 control. Keep that control outside the 96.
No fit, relaxation, new veto or reranking is part of this exercise.

For each screening protein measure the shortest carbon–carbon
distance over the complete observed protein for every placement.
Record the atom identities using the prepared atom index and the JZ9
name. Reproduce the earlier minima and identities for JZ9 and indices
26, 40 and 51. Verify the full ledgers against all heavy-atom distances
and the existing 1.2 Å exclusions. Keep non-carbon vetoes visible.
Stop on missing or duplicate placements, incomplete decisions,
ambiguous mappings or a failed replay.

For all, accepted and rejected placements report the range and
median, the number strictly below the transferred JZ9 minimum and
the number below 2 Å. This second comparison follows the previously
observed sub-2 Å carbon contact at index 26. It is descriptive and
distinct from the existing crystal RMSD endpoint of **at most** 2 Å.
Report both measures jointly for the near-crystal placements. Count
how often a sub-2 Å carbon contact persists in both proteins, joining
by original structure index. These are paired placements of a single
compound. Do not treat them as independent experimental observations.

Locate each inspected pose by counting how many of the 96 have a
strictly shorter minimum. Use full precision and check ties and
boundary values within 10⁻⁸ Å. Keep the five original 1LGU lists
(file order, center, diversity, distance and directional) and the
two paired-screen 1LI2 lists (distance and directional). Report the
individual minima, positions in the distribution and counts for each
list in its original order. Do not pool overlapping lists. Compare
with an independent calculation from the deposited proteins, archived
placements and CCD graph before drawing conclusions.

### Carbon distribution results and replay — 2026-12-12

The [eighth notebook](../docs/content/cookbook/lysozyme_carbon_distribution.ipynb)
follows the decision at `1266a96e161065dd2f01585e113c88651b0bc27f`.
Each row describes the minimum across the eight ligand carbons and
810 protein carbons per placement. The JZ9 transfer is separate.
Distances are in ångströms. Low RMSD means at most 2 Å from the
3HUA heavy-atom reference using the original alignment.

| Protein | Group | Count | Minimum | Median | Maximum | Below 2 Å | Below JZ9 | Low RMSD |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1LGU | All | 96 | 0.797 | 2.055 | 2.952 | 43 | 96 | 7 |
| 1LGU | Accepted | 83 | 1.222 | 2.157 | 2.952 | 30 | 83 | 7 |
| 1LGU | Rejected | 13 | 0.797 | 0.903 | 1.700 | 13 | 13 | 0 |
| 1LI2 | All | 96 | 0.846 | 2.121 | 3.094 | 41 | 96 | 7 |
| 1LI2 | Accepted | 84 | 1.265 | 2.202 | 3.094 | 30 | 84 | 7 |
| 1LI2 | Rejected | 12 | 0.846 | 0.946 | 2.262 | 11 | 12 | 0 |

The transferred JZ9 minima are 3.082 Å in 1LGU and 3.149 Å in 1LI2.
All 96 minima fall below the respective control in each protein.
Using that geometry as a minimum admissible separation would remove
every placement, including the seven near-crystal examples. Neither
these transfers nor the descriptive 2 Å comparison defines a physical
threshold.

Forty placements have a carbon contact below 2 Å in both proteins.
Only indices 31, 38, 48 and 90 change sides of this comparison.
Among the 82 accepted in both, 27 fall below 2 Å in both. Other
elements matter too. Four rejections have no carbon–carbon veto.
In 1LGU they involve Leu84 O at index 71 and Tyr88 N at index 77.
In 1LI2 they involve Gln102 OE1 at index 64 and Tyr88 N at index 77.
At index 64 the nearest carbons are 2.262 Å apart while the ligand
CAD and Gln102 OE1 are 1.060 Å apart.

#### The fixed inspection lists

The seven lists retain their original order. Shared placements count
once per list. Each of the five entries in every list has a carbon
minimum below the transferred control.

| Protein | Choice | Structure indices | Carbon minimum below 2 Å | Low RMSD |
| --- | --- | --- | ---: | ---: |
| 1LGU | File order | 0, 1, 2, 3, 4 | 0 | 0 |
| 1LGU | Ring center | 0, 1, 2, 3, 10 | 0 | 0 |
| 1LGU | Diversity | 0, 30, 5, 17, 14 | 3 | 0 |
| 1LGU | Distance | 40, 63, 0, 1, 2 | 0 | 1 |
| 1LGU | Directional | 0, 1, 2, 3, 4 | 0 | 0 |
| 1LI2 | Distance | 26, 34, 40, 51, 56 | 2 | 4 |
| 1LI2 | Directional | 26, 51, 0, 1, 2 | 1 | 2 |

All seven low-RMSD indices (23, 26, 40, 47, 51, 56 and 57) passed
both screens. Only 26 has a carbon pair below 2 Å. In 1LGU, 40
of the 96 minima are shorter than the one at index 26. For indices
40 and 51 the counts are 93 and 74. In 1LI2 the corresponding
counts are 34, 87 and 77. There are no ties within 10⁻⁸ Å. The
notebook shows the distances and counts for every inspection slot.

#### Verification and files

MolSysMT measured the full intersystem distances. An independent
checker reconstructed the JZ9 correspondence from CCD and RDKit
graphs with NetworkX. It fitted the original deposits with SciPy,
recomputed the 96 RMSDs and checked all 192 ring assignments and
decisions, 32 exclusion pairs, 194 carbon minima with atom identities,
their distribution counts and all seven lists. It evaluated 2,252,340
heavy-atom separations including 1,257,120 carbon pairs. The largest
discrepancy in a minimum was 1.29 × 10⁻¹⁴ Å.

The notebook and verifier pin the original intake, polar pilot,
Gln102 lists, paired screen and three-pose measurement manifests.
See the [shared data workflow](validation_collection.md#shared-validation-data-on-ixtlilton).
The new directory contains the input notebook, standalone HTML,
figure, unit-bearing summary, verifier and its output, environment
and execution logs. Repeating the calculation from shared storage
reproduced the notebook, summary, figure and check output byte for byte.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-carbon-20261212.2dY4dJDn/SHA256SUMS` (9 files) | `a76fe422e389d7935dcc7385356eb1431140d2eafe97de6958f361dd18203143` |
| Executed notebook in Git | `ef44a19331b2440c6e019d11c77d51bd6ecbfb433d1ad88c0331c9dbae7fc62d` |
| `summary.json` | `c8c83c25c546a2f1561b6c7b6298602ef23b459f0189e71b59e60a28143f627f` |

Use the [original environment](#offline-replay) and a fresh private
`scratch` directory. Verify the manifest digest above before running
the shared inputs. The Jupyter kernel needs local loopback access.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-carbon-20261212.2dY4dJDn"
(cd "$study" && sha256sum --check --quiet SHA256SUMS)
export PHMT_CARBON_OUTPUT="${scratch:?}/result"
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$pilot/execute.py")
python "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_CARBON_OUTPUT" > "$scratch/check.txt"
cmp "$study/verification.txt" "$scratch/check.txt"
for file in summary.json distribution.png; do
    cmp "$study/$file" "$PHMT_CARBON_OUTPUT/$file"
done
cmp docs/content/cookbook/lysozyme_carbon_distribution.ipynb "$scratch/executed.ipynb"
```

All 12 code cells ran in 11.80 s in `MolI_dev@3.14` on Ixtlilton
with the verified development wheel, pinned MolSysMT source and
original native binary. The notebook and checker used CPU 7. Source,
documentation and reporting checks used CPU 16. Heavy commands ran
serially with one numerical thread, nice 19, idle I/O, 3 GiB per
process address space and a 180 s timeout.

The [six focused modules](#paired-receptor-evidence) passed all
140 cases with Pytest Receptor `1.2.3+6.g4687c72`. The report index,
six reporting tests and 18 archive tests passed. The strict Sphinx
build used saved outputs. All 282 local references checked across
eight notebooks, two indexes and the case article resolved. Both
HTML views include the plot and alternative text. Optional beartype
checks were unavailable. Full qualification and release gates remain
separate.

Next, compare the four [original conformers](#tetrahydroindole-donor-geometry--2026-12-11)
fitted to JZ9 with JZ9 fitted to each original placement. Use the
verified heavy-atom mapping and keep both proteins fixed. This
reference-assisted comparison can probe the roles of internal
geometry and placement before any change to the screening rule.

## Ligand shape and placement in T4 lysozyme — 2026-12-14

### Decision before exchanging the ligand geometries

Continue [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
with the [96-placement comparison](#carbon-distribution-results-and-replay--2026-12-12)
as the fixed baseline. In each screening protein compare four
combinations of ligand geometry and position.

| Internal geometry | Transferred crystal position | Original generated positions |
| --- | --- | --- |
| Deposited JZ9 | Original transfer | Fit JZ9 onto each of the 96 placements |
| Four generated conformers | Fit each conformer onto JZ9 | Original 96 placements |

Keep both proteins fixed in the 1LGU coordinate system. Use the
original 3HUA A alignment, the verified JZ9 correspondence and
equal weights on all nine heavy atoms. Allow only proper rotations
and translations. Repeat using the five aromatic ring atoms
(prepared indices 0–4) to check sensitivity to the definition of
position. Move all nine heavy atoms in either fit. Do not minimize
or change molecular geometry.

Reconstruct the four conformers and verify their 24 placements each
against the recorded schedule. Align JZ9 to the four initial shapes
and apply their original rigid transforms. Check the results against
direct fits to each placed structure. Stop on ambiguous correspondence,
coordinate disagreement above 10⁻⁶ Å, a failed reproduction of the
two controls or any of the 192 original carbon minima and identities.

Measure the closest of the eight ligand and 810 protein carbon atoms
on opposing sides. Keep the identities of both atoms. For each fit
report the four conformer RMSDs and minima at the crystal position,
the minimum, median and maximum over placements, and how many reach
the transferred JZ9 minimum. Compare paired changes in minimum
distance, retention, removal and appearance of sub-2 Å contacts
across all 96 and among the original matches. Locate indices 26,
40 and 51 and the seven original low-RMSD placements. Check changes
in the closest pair and sensitivity to the alignment atoms. Inspect
ties or boundary values within 10⁻⁸ Å before reporting counts.

These fits use a known crystal structure. Keep the original 1.2 Å
exclusions, decisions, RMSDs and inspection lists unchanged. A
minimum can switch atom pairs and the two effects need not add.
Do not interpret the comparisons as a decomposition of energy,
a new ranking method or evidence of activity.

### Shape and placement results and replay — 2026-12-14

The [ninth notebook](../docs/content/cookbook/lysozyme_shape_and_placement.ipynb)
implements the comparison at `b1af7af05377a6c0cd8e7b04b7fa6480a31afd97`.
The [case summary](../docs/content/validation/lysozyme_receptor_poses.md#does-the-crystal-geometry-resolve-the-short-contacts)
compares both directions of the exchange. The original transfers
have minimum carbon separations of 3.082 Å in 1LGU and 3.149 Å in
1LI2. Only JZ9 in its own 3HUA deposit is an observed ligand pose.

#### Generated conformers at the transferred crystal position

Replaying ETKDGv3 with seed 2075248739 reproduced the four original
conformers. Each supplies 24 placements. The largest positional error
after applying the original schedule, centering and ring orientation
to all 20 atoms was 8.74 × 10⁻¹⁵ Å. Both directions use the unique
JZ9 correspondence. The ring fit uses CAA, CAB, NAG, CAH and CAI.
Each table cell lists conformers 0–3 in order. RMSD covers all nine
heavy atoms after fitting. The last two columns give minimum
carbon–carbon distances in Å.

| Fit | RMSD to JZ9 (Å) | 1LGU | 1LI2 |
| --- | --- | --- | --- |
| Nine heavy atoms | 0.342, 0.371, 0.371, 0.228 | 3.212, 3.147, 3.120, 2.940 | 3.130, 3.124, 3.117, 3.129 |
| Five ring atoms | 0.478, 0.434, 0.418, 0.353 | 2.774, 2.847, 2.901, 2.543 | 2.971, 3.048, 3.100, 2.777 |

The nine-atom fit reaches the transferred minimum for three shapes
in 1LGU. All four in 1LI2 fall short by 0.019–0.032 Å. The ring
fit shortens each minimum and none reaches the corresponding
transfer. All minima at this position exceed 2 Å under either fit.

#### Crystal geometry at the generated positions

Fitting JZ9 onto the initial conformers and applying their archived
transforms preserves the gap to the transferred reference. None
of the 96 positions reaches it in either protein under either fit.

| Protein | Geometry | Minimum (Å) | Median (Å) | Maximum (Å) | Below 2 Å |
| --- | --- | ---: | ---: | ---: | ---: |
| 1LGU | Original | 0.797 | 2.055 | 2.952 | 43 |
| 1LGU | JZ9, nine atoms | 0.808 | 2.037 | 2.851 | 44 |
| 1LGU | JZ9, ring | 0.736 | 2.023 | 2.904 | 45 |
| 1LI2 | Original | 0.846 | 2.121 | 3.094 | 41 |
| 1LI2 | JZ9, nine atoms | 0.801 | 2.142 | 3.036 | 40 |
| 1LI2 | JZ9, ring | 0.749 | 2.054 | 3.076 | 39 |

Subtract the original minimum at each index from its JZ9 replacement.
The two medians summarize paired changes and their absolute values.
Stay, lost and new count placements with a minimum below 2 Å in
both, only the original or only the replacement. The last column
counts changes in the nearest pair. Accepted subsets retain their
original membership throughout.

| Protein | Fit | Subset | Median Δ (Å) | Median absolute Δ (Å) | Stay | Lost | New | Pair changed |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1LGU | Nine | All 96 | −0.008 | 0.118 | 40 | 3 | 4 | 42 |
| 1LGU | Nine | Accepted 83 | −0.019 | 0.112 | 27 | 3 | 4 | 37 |
| 1LGU | Ring | All 96 | −0.010 | 0.148 | 39 | 4 | 6 | 45 |
| 1LGU | Ring | Accepted 83 | −0.017 | 0.159 | 26 | 4 | 6 | 43 |
| 1LI2 | Nine | All 96 | −0.011 | 0.119 | 35 | 6 | 5 | 32 |
| 1LI2 | Nine | Accepted 84 | −0.040 | 0.118 | 24 | 6 | 5 | 28 |
| 1LI2 | Ring | All 96 | −0.025 | 0.151 | 35 | 6 | 4 | 42 |
| 1LI2 | Ring | Accepted 84 | −0.041 | 0.157 | 24 | 6 | 4 | 40 |

Changing the fit changes the side of the 2 Å comparison for nine
placements in 1LGU and seven in 1LI2. The maximum absolute changes
are 0.464 and 0.456 Å. Among the seven original low-RMSD placements,
only index 26 remains below 2 Å throughout. Its CAD–Val103 CG2
minimum with JZ9 geometry is 1.960 Å in 1LGU and 1.972 Å in 1LI2
with the nine-atom fit, or 1.892 and 1.912 Å with the ring fit.
At index 40 the nearest protein carbon switches from Ile78 CG1
to Val103 CG2 under the nine-atom fit in both proteins. At index
51 it switches from Ala99 CB to Ile78 CD1 in 1LI2 under both fits.

The persistent gap with crystal geometry motivates inspecting rigid
placement. Individual distances depend on internal geometry and
the fitting convention. This diagnostic uses a ligand at occupancy
0.50 and the original control transfers. It cannot establish a new
exclusion radius, a physical cause or a preference for a receptor.

#### Independent verification and files

MolSysMT fitted the ligand coordinates and measured the distances.
The checker read the original deposits, resolved the atom mapping
with NetworkX, reconstructed the protein fits and fitted JZ9 directly
to each archived placement with SciPy. It checked both sets of
fit residuals, all four initial conformers, both original controls,
the 192 original minima and all exchanged geometries. The maximum
coordinate difference was 2.46 × 10⁻¹⁴ Å. Across 3,849,120 carbon
pairs the 594 minima agreed in identity and within 2.40 × 10⁻¹⁴ Å.
No ties or ambiguous comparisons occurred within 10⁻⁸ Å.

The notebook and verifier pin the intake, original polar pilot,
hydrogen audit, paired screen, JZ9 contact and carbon distribution
manifests. The new [shared run](validation_collection.md#shared-validation-data-on-ixtlilton)
contains the input notebook, standalone HTML, figure, unit-bearing
coordinates and measurements, verifier, verification text, environment
and logs. Replaying from shared storage reproduced the notebook,
summary, figure and verification text byte for byte.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-shape-20261214.cinBpDwZ/SHA256SUMS` (9 files) | `554f72891252f441cb9d429f9159e2da4e3ad34b667263bf8b181a1916807199` |
| Executed notebook in Git | `3faf17e24f01a9c68a2c86792dd362b87cf8f08ef8cb06fe4f43a0b533619ecf` |
| `summary.json` | `1b27638989b74156d6e1776f89c693aa13b5822d026154af20e682517ca6e37e` |

Use the [pilot environment](#offline-replay), a fresh private
`scratch` directory and a Jupyter kernel with loopback access.
Verify the manifest digest above before running the shared inputs.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-shape-20261214.cinBpDwZ"
(cd "$study" && sha256sum --check --quiet SHA256SUMS)
export PHMT_SHAPE_OUTPUT="${scratch:?}/result"
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$pilot/execute.py")
python "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_SHAPE_OUTPUT" > "$scratch/check.txt"
cmp "$study/verification.txt" "$scratch/check.txt"
for file in summary.json shape_and_placement.png; do
    cmp "$study/$file" "$PHMT_SHAPE_OUTPUT/$file"
done
cmp docs/content/cookbook/lysozyme_shape_and_placement.ipynb "$scratch/executed.ipynb"
```

All 13 cells of code ran in 13.98 s on Ixtlilton in `MolI_dev@3.14`
using the verified wheel, pinned MolSysMT source and original native
binary. Setup used CPU 7 and the notebook, verifier and checks used
CPU 9. Heavy commands ran serially with one numerical thread, nice
19, idle I/O, a 3 GiB per-process address-space limit and a 180 s
timeout. The [six focused modules](#paired-receptor-evidence) passed
all 140 cases with Pytest Receptor `1.2.3+6.g4687c72`. The report
index, six reporting tests and 18 archive tests passed. The strict
Sphinx build used saved outputs. All 300 local references checked
in the nine notebooks, two indexes and case article resolved.
Optional beartype checks were unavailable. Full qualification and
release gates remain separate.

Next isolate the imposed ring center. Verify the phenol and JZ9
ring centers, translate the 96 placements to the JZ9 center without
rotation, and translate JZ9 to the phenol center for a reciprocal
control. Keep both proteins and the original decisions fixed.

## Translating the T4 aromatic center — 2026-12-14

### Decision before measuring the center exchange

Continue [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
from the [shape and placement controls](#shape-and-placement-results-and-replay--2026-12-14).
Does the imposed phenol center account for the short carbon distances?
Use both original proteins in 1LGU coordinates. Reconstruct the
six-carbon centroid of IPH A400 in aligned 1LI2 and check it against
the disk center of both queries. Use the unweighted centroid of
CAA, CAB, NAG, CAH and CAI in the original 3HUA A transfer for JZ9.
Verify the atom mapping, both transfers and every starting center.

Apply one translation from the phenol center to the JZ9 center to
all 96 oriented tetrahydroindole placements, including rejections.
Apply its negative to transferred JZ9. Keep every orientation and
internal geometry fixed. Also translate the previous 96 ring-fitted
copies of JZ9. This control compares the generated orientations with
the crystal orientation at each center using identical JZ9 geometry.
Retain the original ring fits without fitting to the new center.

Verify translation vectors, preservation of all relative coordinates
and return to the starting positions. Stop on a missing or ambiguous
mapping, coordinate disagreement above 10⁻⁶ Å, a different original
nearest carbon pair or an unreproduced archived minimum. Use all
eight ligand and 810 protein carbons. Check ties, threshold and
reference comparisons within 10⁻⁸ Å before counting.

For each protein report the center displacement, the two reciprocal
control minima and their identities, and the minimum, median and
maximum by center for both sets of 96. Count placements reaching
the transferred JZ9 minimum and compare the fixed-geometry control
with JZ9 in its crystal orientation at the **same** center. Report
paired changes, longer and shorter minima, pair switches, retention,
loss and appearance of contacts below 2 Å for all placements and
the originally accepted subsets. Follow the seven original low-RMSD
indices, especially 26, 40 and 51. Independently repeat from the
deposits and check the translated positions by moving the protein
in the opposite direction.

Keep the original decisions, 1.2 Å exclusions, crystal errors and
inspection lists fixed. These translations use the known ligand.
No translated pose is a new screening result or an activity prediction.

### Correction after checking the original centers

The initial center check in `2af3cb75bb45395390fd8f01bfbfc34250292386`
stopped before any translated contact measurements. Only structures
0–3 start exactly at the phenol center. The original
[`_pose_schedule`](../devtools/prepare_l99a_candidate_poses.py)
supplies a displacement for each index. The centering driver keeps
it when placing the ligand ring. For indices 4–95 these displacements
have lengths 0.193–1.498 Å. The archived rotation pivots reproduce
the phenol center plus the recorded vectors within 10⁻⁶ Å.
This corrects the premise of the proposed translation. The original
screen and preceding measurements used the saved coordinates.

Let P and J denote the phenol and transferred JZ9 ring centroids
and let s be the recorded displacement at each structure index.
Use both comparisons below for the original ligand and the fixed
JZ9 geometry, keeping every orientation unchanged.

| Question | Start | End | Translation |
| --- | --- | --- | --- |
| What happens on moving each original pose exactly to J? | P + s | J | J − P − s |
| What does the reference center alone change? | P + s | J + s | J − P |
| What does the center change without sampled offsets? | P | J | J − P |
| What does removing the original offset change? | P + s | P | −s |

Keep the reciprocal JZ9 control from J to P. Use the exact P and J
arms to compare orientations at the same center. For both arms
with sampled offsets compare to the original JZ9 transfer and
label the different centers explicitly. Report the same paired
measures for each contrast. Distinguish unchanged distances within
10⁻⁸ Å, including the four zero-offset placements. Check closure
by translating to J directly and through each intermediate arm.
This amendment precedes the first translated distance calculation.

### Ring center results and replay — 2026-12-14

The [tenth notebook](../docs/content/cookbook/lysozyme_ring_centers.ipynb)
uses the corrected protocol at `9fbe2fd2c72f3bfbc96c0d31efffe136690f0cc6`.
The initial stop and correction above preserve the distinction
between the intended center and the sampled positions. The original
pilot calls `ring_centered` in
`phmt-l99a-ring-centered-20261205/run_ring_centered_matrix.py`
under the shared root. Its manifest digest is
`270ef0a6aea153fe3f9c500d293b379edd969442cd952a812fa87ba6c9f4645f`.
The driver adds the relative heavy-atom centroid to the disk center.
The 96 oriented placements still carry those offsets.

#### Reference centers and reciprocal control

In 1LGU coordinates the phenol center P is (26.70504, 5.92641,
4.52326) Å. The transferred JZ9 center J is (27.59878, 6.27763,
2.92045) Å. Their difference J − P is (0.89374, 0.35122,
−1.60281) Å, length 1.86845 Å. Both query disks agree with P.
The five JZ9 ring atoms include NAG. The six phenol ring atoms
exclude the hydroxyl oxygen.

Moving JZ9 in its crystal orientation from J to P changes the closest
carbon pair to CAC and Ile78 CG2 in both proteins. In 1LGU the
minimum drops from 3.082 Å (CAF and Val111 CG1) to 2.098 Å.
In 1LI2 it drops from 3.149 Å (CAA and Leu121 CD1) to 2.140 Å.

#### Original conformers and fixed JZ9 geometry

Each row uses 96 orientations. The generated set retains the original
conformers. The fixed set uses JZ9 geometry with the previous ring
fits. Adding s retains the sampled displacement of each index.
The last column counts minima at least as long as the original JZ9
transfer into the same screening protein, always at J. Distances
are in Å. The [case table](../docs/content/validation/lysozyme_receptor_poses.md#does-moving-the-ring-to-the-crystal-center-help)
also reports short contacts among original matches.

| Protein | Shape | Center | Minimum | Median | Maximum | Below 2 Å | Reach transfer |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1LGU | Generated | P + s | 0.797 | 2.055 | 2.952 | 43 | 0 |
| 1LGU | Generated | J + s | 0.523 | 1.924 | 2.998 | 54 | 0 |
| 1LGU | Generated | P | 1.465 | 2.089 | 2.875 | 40 | 0 |
| 1LGU | Generated | J | 0.731 | 1.958 | 3.201 | 48 | 3 |
| 1LGU | Fixed | P + s | 0.736 | 2.023 | 2.904 | 45 | 0 |
| 1LGU | Fixed | J + s | 0.359 | 1.854 | 3.021 | 56 | 0 |
| 1LGU | Fixed | P | 1.410 | 2.130 | 2.871 | 37 | 0 |
| 1LGU | Fixed | J | 0.754 | 1.943 | 3.220 | 54 | 7 |
| 1LI2 | Generated | P + s | 0.846 | 2.121 | 3.094 | 41 | 0 |
| 1LI2 | Generated | J + s | 0.344 | 1.959 | 3.069 | 50 | 0 |
| 1LI2 | Generated | P | 1.638 | 2.133 | 3.039 | 36 | 0 |
| 1LI2 | Generated | J | 0.632 | 1.914 | 3.240 | 51 | 2 |
| 1LI2 | Fixed | P + s | 0.749 | 2.054 | 3.076 | 39 | 0 |
| 1LI2 | Fixed | J + s | 0.339 | 1.875 | 2.944 | 56 | 0 |
| 1LI2 | Fixed | P | 1.624 | 2.194 | 3.062 | 32 | 0 |
| 1LI2 | Fixed | J | 0.603 | 1.897 | 3.253 | 53 | 4 |

Holding both shape and center fixed isolates orientation. At P, 50
of the 96 fixed copies in 1LGU and 52 in 1LI2 reach the minimum of
JZ9 translated to P in its crystal orientation. At J the counts are
seven and four. The reference distance itself changes with center.
Neither control is a physical cutoff.

#### Paired effects

For the generated poses, shifting the reference from P to J while
keeping s shortens the minimum for 59 placements in 1LGU and 62 in
1LI2. Removing s at P lengthens it for 55 in each, shortens it for
37 and leaves the first four unchanged. Moving directly from P + s
to J lengthens 50 minima in 1LGU and 45 in 1LI2. The nearest pair
changes in 87 and 89 placements respectively. The notebook reports
all four contrasts and the original accepted subsets for both shapes.

Moving from P + s to J lengthens the minimum in both proteins for
each of the seven original low-RMSD indices. Their median rises
from 2.439 to 3.026 Å in 1LGU and from 2.508 to 2.970 Å in 1LI2.
At index 26 the same CAD–Val103 CG2 contact changes from 1.876
to 2.587 Å and from 1.915 to 2.660 Å respectively. At index 51 the
minimum reaches 3.026 and 2.970 Å. Only indices 40 and 56 reach
the JZ9 transfer in both proteins with their generated geometries
at J. Index 12 also reaches it in 1LGU. The comparison uses the
known crystal pose and a subset defined by its proximity. Original
screening decisions, inspection lists and RMSDs remain unchanged.

#### Verification and shared files

MolSysMT translated the ligand coordinates and measured distances.
The independent checker recovered the centroids from the two deposits
after fitting each protein to 1LGU. It reconstructed s from the
relative ligand structures, refitted the JZ9 rings and calculated
distances by shifting the protein in the opposite direction. Across
9,979,200 carbon pairs the 1,540 minima agreed in both atom identities.
Maximum coordinate and distance differences were 2.54 × 10⁻¹⁴ and
2.84 × 10⁻¹⁴ Å respectively. No ambiguous nearest pairs or threshold
comparisons occurred within 10⁻⁸ Å.

The notebook and verifier pin the original intake, polar pilot,
paired screen, JZ9 contact, carbon distribution and geometry exchange
manifests. The [shared evidence](validation_collection.md#shared-validation-data-on-ixtlilton)
includes the execution input, standalone HTML, figure, coordinates
and distances with units, verifier, verification text, environment
and logs. A replay from the shared directory reproduced the notebook,
summary, plot and verification text byte for byte.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-center-20261214.r3qM99w8/SHA256SUMS` (9 files) | `3687281f1e2774e4d144897a5e94bfb7741820700ca885d919b9cb2b9c28c98e` |
| Executed notebook in Git | `7e98e6ffd63cf0530d8767816261e60d2124bbd14ef2602ceaa3deba78b922a0` |
| `summary.json` | `2753c510c61073e98f677dd27398710e3eb6221c01b21fa284ba16c40c4aeadd` |

Use the [original environment](#offline-replay), a fresh private
`scratch` directory and local Jupyter loopback access. Verify the
shared manifest digest above before executing the archived code.

```bash
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-center-20261214.r3qM99w8"
(cd "$study" && sha256sum --check --quiet SHA256SUMS)
export PHMT_CENTER_OUTPUT="${scratch:?}/result"
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python "$pilot/execute.py")
python "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_CENTER_OUTPUT" > "$scratch/check.txt"
cmp "$study/verification.txt" "$scratch/check.txt"
for file in summary.json ring_centers.png; do
    cmp "$study/$file" "$PHMT_CENTER_OUTPUT/$file"
done
cmp docs/content/cookbook/lysozyme_ring_centers.ipynb "$scratch/executed.ipynb"
```

All 13 code cells ran in 15.33 s on Ixtlilton in `MolI_dev@3.14`
with the original PharmacophoreMT wheel `0.9.0+2.ged27a77`, MolSysMT
at `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09` and the verified
native binary. Setup and the initial center check used CPU 9. The
final notebook, verifier and tests used CPU 8. Heavy commands ran
serially with one numerical thread, nice 19, idle I/O, a 3 GiB
per-process address-space limit and a 180 s timeout.

All 140 source tests in the [six focused modules](#paired-receptor-evidence)
passed with Pytest Receptor `1.2.3+6.g4687c72`. The report index,
six reporting tests and 18 archive tests passed. The strict Sphinx
build used saved outputs. All 319 local references checked in the
ten notebooks, two indexes and case article resolved. Optional
beartype checks were unavailable. Full qualification and release
checks remain separate.

Next rotate JZ9 about the aromatic ring normal at each exact center.
Hold its internal geometry and ring plane fixed. Compare the shortest
carbon distance and the distance from NAG to Gln102 OE1 with the
unrotated controls. Keep the original screening decisions fixed.

## Rotating JZ9 at two fixed centers — 2026-12-26

### Decision before measuring the rotations

Use the [center study](#ring-center-results-and-replay--2026-12-14)
transfer at the 3HUA ring center J and its reciprocal translation at
the 1LI2 phenol center P. Omit the sampled displacements. Hold all nine
heavy atoms of the transferred JZ9 rigid. Fit the unweighted least
squares plane to CAA, CAB, NAG, CAH and CAI. Give its unit normal a
positive largest absolute component. Rotate about this normal through
the ring centroid using positive right-handed angles in the 1LGU
coordinate system. Use the same angles and ligand orientation at
both centers in the same two fixed proteins, 1LGU and aligned 1LI2.

Sample 0° through 359° in 1° steps. Use 0° as the control at each
center and 360° only to check closure. For all 1,440 combinations
report the shortest of 8 × 810 ligand–protein carbon distances, both
atom identities and the distance from NAG to Gln102 OE1. Report
minima, medians, maxima, angles at the extremes and changes from 0°.
Count carbon minima below 2 Å and NAG–OE1 distances in the inclusive
[2.5, 3.5] Å window from the [Gln102 comparison](#optional-gln102-contact--2026-12-11).
Count angles in the window with a carbon minimum of at least 2 Å
and, separately, those in the window reaching the corresponding
0° carbon minimum. Intersect each joint condition across proteins
at the same angle. Report contiguous runs on the circular grid.

Check rigidity, centroids, normal, closure and the archived 0°
carbon distances and pairs. Independently recover the controls
from the deposits, fit the proteins and recompute the full scan.
Require the same nearest atoms and classifications and agreement
within 10⁻⁷ Å. Investigate any nearest-pair tie or nontrivial
threshold ambiguity within 10⁻⁸ Å before interpreting the results.
The controls equal their own reference by construction.

These are descriptive geometric comparisons using a known crystal
orientation. The window alone cannot establish a hydrogen bond.
Do not retune the windows, infer continuous boundaries, select a
preferred orientation, rerank the 96 placements or change screening
decisions, exclusion radii or defaults.

### Ring rotation results and replay — 2026-12-26

The [eleventh notebook](../docs/content/cookbook/lysozyme_ring_rotation.ipynb)
implements the [decision](#decision-before-measuring-the-rotations) at
`4dbe63c91729fc570bc16f9b273be7f371634b53`. The 3HUA A165 JZ9 heavy
atoms have occupancy 0.5. The transfer uses protein alternate A and
the same 81 Cα pairs at residues 80–160 as the earlier studies.
The centers are 1.868453 Å apart. The fitted unit normal in 1LGU
coordinates is (0.7251947, −0.5616268, 0.3983315). Each scan keeps
the ring plane at its own center. The 360° closure passed at both.

Distances in the table are in ångströms. Each row counts 360 integer
angles. The last two columns apply the inclusive NAG–OE1 window and
then compare the carbon minimum with either 2 Å or the row's own
unrotated minimum.

| Center | Protein | C–C at 0° | NAG–OE1 at 0° | C–C < 2 | NAG–OE1 in [2.5, 3.5] | In window and C–C ≥ 2 | In window and C–C ≥ control |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| J | 1LGU | 3.082 | 2.900 | 164 | 110 | 110 | 19 |
| J | 1LI2 | 3.149 | 2.593 | 182 | 139 | 139 | 19 |
| P | 1LGU | 2.098 | 4.304 | 132 | 0 | 0 | 0 |
| P | 1LI2 | 2.140 | 3.981 | 104 | 0 | 0 | 0 |

At J the shared window covers 298°–359° and 0°–47°. All 110 angles
also keep the nearest carbons at least 2 Å apart in each protein.
Within that window the carbon comparison at 2 Å cannot distinguish
orientations. Reaching both unrotated carbon minima leaves 0°–18°,
19 samples including the control. The largest sampled carbon minima
occur at different angles, 11° in 1LGU and 9° in 1LI2. Neither the
control nor these extrema provide a transferable selection criterion.

At P fewer orientations have very short carbon contacts. The shortest
NAG–OE1 distances are 4.175 Å in 1LGU and 3.851 Å in 1LI2, both at
336°. No sampled rotation recovers the window in either protein.
The [case discussion](../docs/content/validation/lysozyme_receptor_poses.md#can-rotation-compensate-for-moving-the-ring)
separates this one-plane diagnostic from inspection of generated poses.
The original 480 decisions, all exclusions and the lists remain intact.

#### Independent reconstruction

MolSysMT fitted the plane, built and applied the rotations and
measured the distances. The verifier reads 1LGU, 1LI2 and 3HUA
directly with Gemmi and identifies the aromatic atoms in the JZ9
component. It uses the previously verified mapping for the prepared
index labels. The SciPy fits give Cα RMSDs of 0.180059 Å for 1LI2
and 0.497449 Å for 3HUA A. The verifier reconstructs both centers
and the normal, checks every ligand position and applies the inverse
rotations to the proteins for the distance calculations.

Across 9,331,200 carbon pairs, all 1,440 nearest pairs, NAG–OE1
distances, classifications and circular ranges agreed. The maximum
absolute discrepancies in coordinates, carbon minima and NAG–OE1
distances were 1.42 × 10⁻¹⁴, 1.91 × 10⁻¹⁴ and 1.69 × 10⁻¹⁴ Å.
The smallest gap to the second nearest pair was 0.000936 Å and the
smallest nontrivial gap to a decision boundary was 0.000493 Å.

#### Retained rotation evidence

Use the [shared root](validation_collection.md#shared-validation-data-on-ixtlilton).
The [intake](#independent-l99am102q-panel--2026-12-05),
[paired proteins](#paired-exclusion-results-and-replay--2026-12-11)
and [centers](#ring-center-results-and-replay--2026-12-14) retain
their original manifests. The verifier pins and checks all three.
The run includes the execution input, environment, logs, HTML and
figure template, PNG, quantity records, verifier and verification text.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-rotation-20261226.pjFOUEBL/SHA256SUMS` (11 files) | `2dfe11d61a486fa37dd0252f8178c2b21303cad48eb9454c5104628a16945516` |
| Executed notebook in Git | `0215cc5424226159ae9660ba0b576c41713942fc3a2f1ef46b4c1684aa187c33` |
| `summary.json` | `f40997835e692b469eecc87914e4a9851a91b3d636334452e210035e9315226b` |
| Initial run and control logs, `phmt-t4-rotation-20261226.jqdAap61/SHA256SUMS` (13 files) | `321b934ffad2d3249fbf25fe9782667e96d3f5d31c71e0e8379b47b6e7c273f5` |

Follow the [offline replay](#offline-replay) for the verified
PharmacophoreMT wheel `0.9.0+2.ged27a77`, MolSysMT source
`cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`, native file and pilot
runner. Use that isolated import path, local Jupyter loopback and
a fresh private `scratch` directory. Apply the limits below to
the execution and verification commands.

```bash
set -eu
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-rotation-20261226.pjFOUEBL"
(
    cd "$study"
    echo "2dfe11d61a486fa37dd0252f8178c2b21303cad48eb9454c5104628a16945516  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
export PHMT_ROTATION_OUTPUT="${scratch:?}/result" MALLOC_ARENA_MAX=2
cp "$study/input.ipynb" "$scratch/pilot.ipynb"
(cd "$scratch" && python -B "$pilot/execute.py")
python -B "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_ROTATION_OUTPUT" > "$scratch/check.txt"
cmp "$study/verification.txt" "$scratch/check.txt"
for file in summary.json ring_rotation.png; do
    cmp "$study/$file" "$PHMT_ROTATION_OUTPUT/$file"
done
cmp docs/content/cookbook/lysozyme_ring_rotation.ipynb "$scratch/executed.ipynb"
```

The first control tried to convert all carbon distances at once and
hit the address-space limit. Its input, log and timing are retained
under `control*` in the initial run. Batches of 30 angles and two
allocator arenas kept the same limits and grid. All nine code cells
ran in 15.79 s in `MolI_dev@3.14` on Ixtlilton. After formatting
the notebook and grouping imports in the verifier, the summary,
figure and verification text matched the initial run byte for byte.
Replay from the final shared directory
reproduced all four comparisons byte for byte. Heavy commands ran
serially on CPU 8 with one numerical thread, nice 19, idle I/O,
3 GiB per process, CPU limits of 150/165 s, core dumps disabled and
a 180 s timeout with a 5 s grace period. Swap was unused and memory
pressure was zero at the start.

The six [focused source modules](#paired-receptor-evidence) passed
all 140 cases with Pytest Receptor `1.2.3+6.g4687c72` under both the
pinned MolSysMT and the active editable checkout. On the first attempt
the pilot provider's own `tests` package shadowed two local test
imports. Exposing only its `molsysmt` directory on a clean import path
resolved collection. The active checkout was at
`942c8483cfcd63ad5dc864c6caf76323359f27c1` and reported the older
version string `0.23.0+1045.gbe9aadc06`. The notebook used the
verified pilot combination throughout. The final `source-checks.txt`
retains the commands and results. The strict Sphinx build used
the saved outputs and locally cached documentation dependencies.
All 342 local links and images checked in eleven notebooks, the
cookbook and showcase indexes and the case article resolved.
The report index, six reporting tests, 18 archive tests and Ruff
checks passed. Optional beartype checks were unavailable. Full
source, installed and release qualification remain separate.

The [pose inspection design](pose_inspection_plan.md) includes a
small ordering control. Next compare the lists on the fixed paired
inputs. Use the donor window for ordering, carbon measurements for
inspection and crystal errors only for the subsequent evaluation.

## Paired donor results and replay — 2026-12-26

The [twelfth notebook](../docs/content/cookbook/lysozyme_paired_donors.ipynb)
implements the [five-pose plan](pose_inspection_plan.md) for
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The protocol is at `43187df4d1ad5603442605291520797d8cfeb6f6`.
The [choices and digest](pose_inspection_plan.md#choices-before-reference-readback--2026-12-26)
were committed at `b7cb47170e7a3bef44d516ae84cc9a27fae58a6b`
before reading the archived per-pose errors in this comparison.
The compounds and previous outcomes were already known.

### What enters each list

Join the [paired decisions](#paired-exclusion-results-and-replay--2026-12-11)
by compound and structure index in the original preparation. Preserve
the 417 primary matches and 63 primary vetoes. The 414 secondary
matches include 405 primary matches. The nine secondary-only matches
remain outside all three lists. A donor qualifies for a receptor
when the pose matched there and the donor–OE1 distance is in
[2.5, 3.5] Å. Donor identity uses the prepared heavy atom index.
Each hydrogen retains its own angle. Multiple hydrogens on a donor
do not multiply the number of qualifying poses.

All 15 lists have five distinct choices. The paired rule puts a
shared donor first, any other qualifying contact second and the
remaining primary matches last. Each group preserves file order.
The common pool contains 40, 27 and 350 poses in those groups.
All ten file and 1LGU distance lists reproduce the
[earlier comparison](#gln102-results-and-replay--2026-12-11).
The last two columns count shared indices among the five choices.

| Compound | Primary matches | Same donor | 1LGU only | 1LI2 only | Paired ∩ file | Paired ∩ 1LGU distance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Thienothiophene | 89 | 0 | 0 | 0 | 5 | 5 |
| Tetrahydroindole | 83 | 2 | 0 | 5 | 0 | 2 |
| Triazolopyrimidine derivative | 81 | 11 | 2 | 4 | 0 | 4 |
| 2-Aminobenzimidazole | 83 | 13 | 3 | 4 | 0 | 3 |
| Adenine | 81 | 14 | 5 | 4 | 2 | 3 |

### Recovery within five choices

For 3HUA, file order gives 0/5 within 2 Å and best RMSD 2.633 Å.
The 1LGU preference gives 1/5 and the paired rule 3/5. Both place
index 40 first at the best available 0.912 Å. Index 63 also shares
the donor contact but has an error of 2.584 Å. Indices 26, 34 and
51 replace 0, 1 and 2 in the last three places. They enter through
1LI2 alone with errors of 1.729, 3.456 and 1.173 Å. Indices 56 and
57 finish sixth and seventh at 1.260 and 1.848 Å. The 1.876 and
1.915 Å carbon contacts at index 26 remain visible in the
[case discussion](../docs/content/validation/lysozyme_receptor_poses.md#does-a-second-protein-change-the-five-choices).

For 3HUQ all three lists retain indices 0–4 with a first recovery
at rank one, 4/5 recoveries and best RMSD 1.048 Å. The best available
match is 0.845 Å. Take the nearer deposited alternative per pose.
Uniform sampling without replacement gives at least one recovery
in 10,559,556 of 29,034,396 five-element subsets for 3HUA (7/83
close, 36.4%) and 39,600,758 of 41,507,642 for 3HUQ (40/89 close,
95.4%). The remaining three compounds have no crystal endpoint.

### Verification

The notebook checks inclusive endpoints, repeated donor atoms,
empty and short lists, reordered records, duplicate or missing
keys and failed work. Changing the annotated 1LGU carbon minima
for tetrahydroindole leaves all choices and reasons unchanged.
The independent verifier aligns 1LI2 to 1LGU from both deposits
using Cα atoms 80–160 and enumerates donor–H bonds in the prepared
graphs. It reconstructs the decisions from heavy-atom separations
and the original 1.2 Å exclusions. A stable sort on independently
derived sets reproduces the reasons, ranks and 15 lists. RDKit
`CalcRMS` checks all 288 symmetry-aware reference errors without
fitting the ligands. An exact product of conditional miss
probabilities verifies the two uniform baselines.

All 960 decisions, 11,888,640 heavy-atom distances including
4,821,120 carbon pairs and 1,920 donor triplets were examined.
The maximum discrepancies for the distance diagnostics, angles
and RMSDs were 1.87 × 10⁻¹⁴ Å, 8.53 × 10⁻¹³ degrees and
8.88 × 10⁻¹⁶ Å. The smallest gap to a carbon-pair tie or contact
boundary was 4.005 × 10⁻⁵ Å.

### Saved inputs and replay

The [shared evidence](validation_collection.md#shared-validation-data-on-ixtlilton)
includes both execution inputs, the full HTML, figure, verifier,
measurements with units, choices, environment and logs. The donor
capture has eight items and eight uses. The earlier query construction
and screening credits remain with the paired screen. The verifier
pins the original intake, oriented placements, initial inspection,
Gln102 and paired receptor manifests.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-paired-donors-20261226.12OBIZUA/SHA256SUMS` (16 files) | `5ed5e47531f4bfac596f82237a5e22e0b5af995dccc7d6d4dc791f1f8900a7d0` |
| Executed notebook in Git | `fb087ac410e137a738ba195bdd2fab88373a5f2aa3bdcf1c877d4b3d6d47db42` |
| `choices.json` | `9c898476e0a448d30cd2fa143095d8e70ba404525872eb50183fc25933db6e77` |
| `summary.json` | `de58727636ddd281e0b9955f7a2c230d2312ac9389a61dd8d399a5ef4bb003ae` |

Follow the [offline replay](#offline-replay) for the verified
PharmacophoreMT wheel `0.9.0+2.ged27a77`, MolSysMT at
`cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`, native file and
notebook runner. Use that isolated import path, local Jupyter
loopback, the limits below and a fresh absolute `scratch` directory.

```bash
set -eu
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
export MALLOC_ARENA_MAX=2
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-paired-donors-20261226.12OBIZUA"
(
    cd "$study"
    echo "5ed5e47531f4bfac596f82237a5e22e0b5af995dccc7d6d4dc791f1f8900a7d0  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
for stage in selection-only input; do
    mkdir "${scratch:?}/$stage"
    cp "$study/$stage.ipynb" "$scratch/$stage/pilot.ipynb"
    export PHMT_INSPECTION_OUTPUT="$scratch/$stage/result"
    (cd "$scratch/$stage" && python -B "$pilot/execute.py")
    for file in choices.json donor-credit.json; do
        cmp "$study/$file" "$PHMT_INSPECTION_OUTPUT/$file"
    done
done
for file in summary.json inspection.png; do
    cmp "$study/$file" "$PHMT_INSPECTION_OUTPUT/$file"
done
python -B "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_INSPECTION_OUTPUT" > "$scratch/check.txt"
cmp "$study/verification.txt" "$scratch/check.txt"
```

The two stages ran nine and fourteen code cells in 12.01 and
16.05 s on Ixtlilton in `MolI_dev@3.14`. The shared replay reproduced
the choices, attribution, summary, PNG, verification text and full
notebook byte for byte. In the selection-only notebook Jupyter
grouped adjacent stdout lines differently. The text log was identical
and the notebook matched after merging adjacent stdout records.

Heavy commands ran serially on CPU 8 with one numerical thread,
nice 19, idle I/O, 3 GiB address space per process, CPU limits of
150/165 s, core dumps disabled and a 180 s timeout with 5 s grace.
Swap was unused and memory pressure was zero at start. The
[six focused modules](#paired-receptor-evidence) plus
`tests/test_interaction_donor_geometry.py` passed all 155 cases
with Pytest Receptor `1.2.3+6.g4687c72` under both the pinned and
active MolSysMT providers. The latter checkout was at
`942c8483cfcd63ad5dc864c6caf76323359f27c1` with the older reported
label `0.23.0+1045.gbe9aadc06`. The source checks and native file
identity are in `source-checks.txt`. Optional beartype was absent.
The strict Sphinx build used saved outputs and locally cached
documentation dependencies. All 364 references checked across the
twelve notebooks, two indexes and case article resolved. The report
index, six reporting tests, 18 archive tests and Ruff checks passed.
Full source, installed and release validation remain separate.

The [shared donor priority control](#shared-donor-priority-results-and-replay--2026-12-26)
keeps the same primary pool, decisions and original inspection lists.

## Shared donor priority results and replay — 2026-12-26

The [thirteenth notebook](../docs/content/cookbook/lysozyme_donor_priority.ipynb)
continues [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The question was recorded at `f641763297f7ebfd951f741813a906a4995559d5`.
The [orders and sensitivity check](pose_inspection_plan.md#shared-priority-control-before-reference-readback--2026-12-26)
were fixed at `82cfbc12f28ff3cf5bf5782fca856ec745aa5a0d` before
reading the reference errors for this comparison. These are previously
examined examples.

Both rules use all 417 primary matches. Of the 67 poses qualifying
in at least one protein, 40 have the same donor in range in both.
Shared priority orders those 40 first within each compound. The
other rule gives all qualifying poses equal priority. Both use file
order within groups, the same fallback and the same per-protein
vetoes. The selection pass reproduced all 15 earlier lists. The
linked record gives the two new orders through rank five for all
five compounds. Only two have reference poses.

### Recovery by inspection budget

All first choices meet the 2 Å endpoint. For 3HUQ both rules
retain file order and use the nearer crystal alternative per pose.

| Crystal | Priority | First index | First RMSD | Indices within 2 Å in five, in order | Best of five |
| --- | --- | ---: | ---: | --- | ---: |
| 3HUA | Shared first | 40 | 0.912 Å | 40, 26, 51 | 0.912 Å |
| 3HUA | Either protein | 26 | 1.729 Å | 26, 40, 51, 56 | 0.912 Å |
| 3HUQ | Both rules | 0 | 1.132 Å | 0, 1, 3, 4 | 1.048 Å |

In 3HUA index 40 moves from first to third. Pooling the contacts
replaces index 63 at 2.584 Å with 56 at 1.260 Å. The first error
and number of recoveries in five favor different choices in the
original order. See the [case discussion](../docs/content/validation/lysozyme_receptor_poses.md#should-a-shared-donor-come-first).

### Dependence on file order

One of the two shared 3HUA poses and four of the five remaining
qualifying poses are within 2 Å. Give both rules each of the 7!
orders of this group. No other pose can reach the first five.
The comparison counts orders by the number of close poses in
the inspected prefix. Equal counts can include different poses.

| Budget | More with shared first | Equal | More with either protein | Mean shared first | Mean either protein |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 360 | 3,240 | 1,440 | 0.500 | 0.714 |
| 5 | 240 | 3,696 | 1,104 | 3.400 | 3.571 |

This check reorders a fixed group within one ligand. It supplies
no independent estimates of performance across compounds. Next
[inventory independent systems](pose_inspection_plan.md#what-an-independent-test-needs)
before testing whether the priority generalizes. No screening or
ranking default changed.

### Independent check and shared evidence

The verifier reads the earlier aligned proteins and prepared
ligands. It reconstructs donor identities from the N–H bonds
in this panel, measures donor–OE1 distances once per heavy donor,
checks the per-receptor vetoes against the saved ledgers and derives
both orders by stable sorting. The [previous reconstruction](#paired-donor-results-and-replay--2026-12-26)
owns the protein alignment and full exclusion calculation.
All 960 decisions, 1,344 distances and 20 one- or five-pose lists
agreed. The smallest gap to a donor window boundary was 0.000159 Å.
RDKit `CalcRMS` reproduced 288 symmetry-aware heavy-atom RMSDs
without fitting ligands, with a maximum difference of 8.88 × 10⁻¹⁶ Å.

For the independent order check, condition on an unordered set of
one or five leading indices. Each such set represents b! × (7−b)!
orders at budget b. At one place a shared leading pose stays first.
Otherwise each shared pose can come first equally often. At five
places both shared poses enter, with every subset of three other
leading poses equally represented. This calculation reproduces
the complete joint counts without enumerating permutations.

The [shared run](validation_collection.md#shared-validation-data-on-ixtlilton)
contains the two notebook inputs, HTML, plot, orders, summary,
verifier, verification text, environment and logs. The previous
donor recognition and screening credits remain with their runs.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-t4-donor-priority-20261226.ovcK67LJ/SHA256SUMS` (15 files) | `e25d24b7f92d9c8b18208554bf0de469c4e797bf026f97357c01fd5d15a54515` |
| Executed notebook in Git | `27391df85432ab03698cab83769e32ef99be8767b94dd26ec5b183ac879fe3d5` |
| `orders.json` | `63bf23fe4fd95326a8d6aed563885b062962ee5f8196f25b6797e6f70934a02e` |
| `summary.json` | `7c69d609f08ef409525aa8f40c8023ecd9c31bc97ddd601cfb6f18db835060d6` |

Use the [offline replay](#offline-replay) with PharmacophoreMT
`0.9.0+2.ged27a77`, MolSysMT at
`cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`, the verified native
file and pilot runner. Use a fresh absolute `scratch` directory,
local Jupyter loopback and the limits below.

```bash
set -eu
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
export MALLOC_ARENA_MAX=2
pilot="$PHMT_DATA_ROOT/phmt-t4-pose-selection-20261211.OwUvtzjy"
study="$PHMT_DATA_ROOT/phmt-t4-donor-priority-20261226.ovcK67LJ"
(
    cd "$study"
    echo "e25d24b7f92d9c8b18208554bf0de469c4e797bf026f97357c01fd5d15a54515  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
for stage in selection-only input; do
    mkdir "${scratch:?}/$stage"
    cp "$study/$stage.ipynb" "$scratch/$stage/pilot.ipynb"
    export PHMT_PRIORITY_OUTPUT="$scratch/$stage/result"
    (cd "$scratch/$stage" && python -B "$pilot/execute.py")
    cmp "$study/orders.json" "$PHMT_PRIORITY_OUTPUT/orders.json"
done
for file in summary.json priority.png; do
    cmp "$study/$file" "$PHMT_PRIORITY_OUTPUT/$file"
done
python -B "$study/verify.py" "$PHMT_DATA_ROOT" "$PHMT_PRIORITY_OUTPUT" > "$scratch/check.txt"
cmp "$study/verification.txt" "$scratch/check.txt"
```

The selection and full notebook ran six and ten code cells in
4.34 and 13.26 s in `MolI_dev@3.14` on Ixtlilton. Replay reproduced
the selection notebook, orders, summary, chart and verification
text byte for byte. The full notebook matched after combining
adjacent stdout records. One line in the runner log differed in
leading spaces because the runner strips each output block.

Heavy commands ran serially on CPU 8 with one numerical thread,
nice 19, idle I/O, 3 GiB address space per process, CPU limits of
150/165 s, core dumps disabled and a 180 s timeout with 5 s grace.
Swap was unused and memory pressure was zero at the start.
All 155 [focused cases](#saved-inputs-and-replay) passed under
both the pinned and active MolSysMT providers with Pytest Receptor
`1.2.3+6.g4687c72`. The source and provider identities are in
`source-checks.txt`. The strict Sphinx build used saved outputs and
locally cached dependencies. All 382 local references checked across
13 notebooks, two indexes and the case article resolved. The report
index, six reporting tests, 18 archive tests and Ruff checks passed.
Optional beartype was unavailable. Full source, installed and release
qualification remain separate.

## CDK2 results and replay — 2026-12-26

The [case page](../docs/content/validation/cdk2_pose_inspection.md)
reports the first-pose and five-pose results for
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
LMMV and dprada own this exploratory comparison. The
[panel and method](pose_inspection_plan.md#cdk2-panel-before-placement--2026-12-26)
were fixed at `ad6a2b159e28532c3097f133b317d13f19f19db3` and the
[selections](pose_inspection_plan.md#cdk2-choices-before-reference-readback--2026-12-26)
at `237183bf1cb0495ff86ec84b839eece57affd6fc` before crystal errors
were calculated. Use those records for inclusion, atom mapping and
file order. The [original downloads](../tests/data/cdk2_inspection/sources.tsv)
include the excluded 1H0W and 207 files. The
[PDB archive policy](https://www.rcsb.org/pages/policies) identifies
the data files as CC0. The intake probe initially compared all OLO
atoms to a hydrogen-stripped graph. Restricting both sides to heavy
atoms resolved the three extra hydrogen names. No reference geometry
entered generation or selection.

### Recovery and exclusion accounting

All 384 placements met the disk condition. Apply the 1.2 Å heavy-atom
test to all 2,366 selected atoms per receptor. Of 154 primary matches,
118 also passed 1HCL. All remaining primary matches stayed eligible.
A veto, a match with no qualifying donor and a failed evaluation have
different meanings. There were no failed or missing results. Positions
in the lists below are original zero-based structure indices. Recovery
means a symmetry-aware heavy-atom RMSD ≤2 Å in the receptor coordinates.

| Ligand | Cα fit (Å) | Within 2 Å before exclusions | Lost at 1HCK | Recovered in five, shared / either | Best eligible / best in either five (Å) |
| --- | ---: | --- | --- | --- | ---: |
| CMG | 0.495 | 0, 36 | — | 0 / 0 | 1.180 / 1.180 |
| NW1 | 0.609 | 45, 47, 85 | 45 | 47, 85 / 47 | 1.962 / 1.962 |
| ZIP | 0.198 | 9, 18, 35, 40, 44, 86 | 40 | 9, 18 / 9, 18 | 0.892 / 0.892 |
| OLO | 0.307 | — | — | — / — | 2.174 / 4.704 |

Only CMG recovers at the first choice. Both lists recover three
compounds in five choices. NW1 index 85 has RMSD 1.999295 Å.
Its N9 is 3.163 and 3.205 Å from the two Glu81 backbone oxygens.
The other three NW1 contacts outside the shared group fail the
secondary exclusion test. The [next control](pose_inspection_plan.md#separating-secondary-acceptance-from-donor-geometry)
separates this effect from donor agreement. The four published
complexes share one target. The compound is the comparison unit.
There is no activity endpoint, time comparison or change to the
public ranking or score.

### Independent checks and file order

The archived `verify.py` reads the original mmCIF atom tables and
fits the Cα atoms with SciPy `Rotation.align_vectors`. It checks
the CCD atom order, element identities, graph connectivity and
explicit N–H and O–H pairs. It reconstructs ring planes by covariance
eigenvectors, checks each scheduled center and obtains whole-protein
minima by a nearest-neighbor tree. All 768 veto or match decisions,
contact sets, full orders and prefixes agree. Explicitly evaluating
both graph mappings per ligand reproduces all 384 RDKit RMSDs
within 5.78 × 10⁻¹⁴ Å. The comparison tolerance was 10⁻⁸ Å.
Classification uses the unrounded values.

As a **post-readback sensitivity check**, condition on the unordered
first b qualifying contacts, for b = 1 or 5. All four compounds have
at least five shared contacts. For n total contacts, each leading set
represents b! × (n−b)! orders. Keep its shared poses and distribute
the remaining slots uniformly over subsets of the other shared poses.
This gives paired counts under exactly the same order for both rules.
The probability of at least one recovery was checked separately using
sampling without replacement. Fallback poses cannot enter either prefix.

| Ligand | Orders of qualifying contacts | More recoveries with shared priority at one | More at five | Ties at five |
| --- | ---: | ---: | ---: | ---: |
| CMG | 39,916,800 | 725,760 | 3,628,800 | 36,288,000 |
| NW1 | 40,320 | 6,048 | 25,920 | 14,400 |
| ZIP | 362,880 | 23,040 | 110,400 | 252,480 |
| OLO | 5,040 | 0 | 0 | 5,040 |

Every qualifying close pose belongs to the shared group here. This
explains why the pooled rule never recovers more poses under these
permutations. For NW1 both shared recoveries always enter in five
choices. Pooling misses **both** in 4,320 of 40,320 orders. The
[3HUA control](#shared-donor-priority-results-and-replay--2026-12-26)
includes recoveries contributed by only one receptor. Permuting
orders adds no independent compounds to either comparison.

### CDK2 inputs, environment and replay

The [shared directory](validation_collection.md#shared-validation-data-on-ixtlilton)
includes raw data, three hash-checked T4 preparation scripts, relative
and oriented H5MSM files, query, schedule, full decisions and distances,
reference coordinates, all errors, verifier, attributions and logs.
The [driver](../devtools/run_cdk2_pose_inspection.py) reuses the
existing [schedule and conformer preparation](../devtools/prepare_l99a_candidate_poses.py).
The initial selection in `first/` and the one in `freeze/` with the
explicit bond check have identical orders and diagnostics. The
`evaluation/` directory holds the primary readback. Selection captured
11 Ackredit items and 15 uses. Readback captured an empty payload.
Consult `environment.txt` for the directly used libraries, including
RDKit 2026.09.2 and Gemmi 0.7.5. Input data references are separate.

| Artifact | SHA-256 |
| --- | --- |
| `phmt-cdk2-inspection-20261226.f8u7BnUm/SHA256SUMS` (90 files) | `b63abbba54362f73920ac4996e245cadbe77ebe124c4766f218d50cfa69a1b4f` |
| `freeze/orders.json` | `2547e6379c8bdacdfd8c20995d84a914516f61eb210780214d6ac387e8992efd` |
| `evaluation/results.json` | `8427d90234717fd194c7b41e7deabac14e2e2bc006b05a5004a41db7d14c51f0` |
| `verification.json` | `c4addc2908609b8a9a6c641bd0f333f274346d275570a4587b16bbf471414e9d` |

Use the repository at `237183bf1cb0495ff86ec84b839eece57affd6fc`
and the [T4 offline environment](#offline-replay) in `MolI_dev@3.14`,
Python 3.14.10. Start at the checkout root. Set `scratch` to a fresh
absolute private directory with the unpacked verified PharmacophoreMT
wheel `0.9.0+2.ged27a77` in `wheel/` and the isolated MolSysMT checkout
at `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09` in `provider/` with its
verified native extension. The wheel and extension SHA-256 values
and original locations are recorded in `environment.txt` and the
[T4 producer record](#five-pose-results-and-replay--2026-12-11).
Run serially after checking CPU availability and memory pressure.

```bash
set -eu
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 BLIS_NUM_THREADS=1 RAYON_NUM_THREADS=1 NUMBA_NUM_THREADS=1
export MALLOC_ARENA_MAX=2 PYTHONDONTWRITEBYTECODE=1
run_cdk2_stage() {
    timeout -k 5s 180s taskset -c 8 nice -n 19 ionice -c 3 \
        prlimit --as=3221225472:3221225472 --cpu=150:165 --core=0:0 -- "$@"
}
repo="$PWD"
study="$PHMT_DATA_ROOT/phmt-cdk2-inspection-20261226.f8u7BnUm"
(
    cd "$study"
    echo "b63abbba54362f73920ac4996e245cadbe77ebe124c4766f218d50cfa69a1b4f  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
export PYTHONPATH="${scratch:?}/wheel:$scratch/provider:$repo"
cd "$scratch"
run_cdk2_stage python -B -m devtools.run_cdk2_pose_inspection select "$study" selection
cmp selection/orders.json "$study/freeze/orders.json"
cmp selection/diagnostics.json "$study/freeze/diagnostics.json"
run_cdk2_stage python -B -m devtools.run_cdk2_pose_inspection readback "$study" readback \
    --selection selection --digest 2547e6379c8bdacdfd8c20995d84a914516f61eb210780214d6ac387e8992efd
cmp readback/results.json "$study/evaluation/results.json"
run_cdk2_stage python -B "$study/verify.py" "$study" selection readback > checked.json
cmp checked.json "$study/verification.json"
```

Replay from the shared inputs reproduced the orders, diagnostics,
results and independent check byte for byte. The separate `active/`
and `active-eval/` run with the PHMT checkout and local MolSysMT
`942c8483cfcd63ad5dc864c6caf76323359f27c1` reproduced those four
files as well. Provider metadata in the query and selection credits
differs. See the source identities and import paths in `environment.txt`,
`pinned.env` and `editable.env`. The editable version labels lagged
the source revisions. The native binaries were reused. Optional
beartype was unavailable.

On Ixtlilton, memory pressure was zero on the monitored averages and
swap was unused. Heavy tasks ran in sequence on CPU 8, one numerical
thread, nice 19 and idle I/O priority. Each process had 3 GiB of
address space, CPU limits of 150/165 s, no core dumps and a 180 s
timeout with 5 s grace. All 159 focused tests passed with each
MolSysMT provider, including the four [CDK2 controls](../devtools/tests/scientific/test_cdk2_pose_inspection.py).
The exact test selection is in `source-checks.txt`. The strict Sphinx
build passed. All 266 local article links checked across the five
affected pages resolved. Ruff, the report index, six reporting tests
and 18 archive tests passed. Full source and installed coverage of
the batch remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-pose-inspection--2026-12-26).

## Secondary acceptance results and replay — 2026-12-26

The [three-order comparison](../docs/content/validation/cdk2_pose_inspection.md#what-does-the-second-receptor-contribute)
continues [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
under LMMV and dprada. The [fixed choices](pose_inspection_plan.md#secondary-acceptance-choices-before-readback--2026-12-26)
at `dded0652ae2bdd024866d30e3f897b96c39decc5` precede this readback.
The crystal results were already known. The analysis reorders
unchanged primary matches from T4 (1LGU, 1LI2) and CDK2 (1HCK, 1HCL).
It preserves the original donor assignments, 2.5–3.5 Å window,
1.2 Å exclusions, prepared states, file order within each group
and reference mapping. It changes no score or public API.

### Which poses moved?

Among 571 primary matches, 102 have contacts. Of those, 93 passed
both receptors and 67 also share a donor. All 469 fallback poses
kept their ranks. All 293 primary vetoes remained outside every
order. No inputs or decisions were missing.

The [rank changes](evidence/secondary_acceptance_moves_20261226.csv)
give every moved index and its one-based rank under the three rules.
`same_donor` means a nonempty intersection. `primary_only` and
`secondary_only` mean the pose passes both receptors but only one
has a contact. `secondary_veto` identifies a primary contact
rejected by the secondary screen. No row has contacts on different
donors without a common atom. These groups refer to heavy atoms,
so two hydrogens on a donor do not produce two votes.

Moving from **either** to **both** changes 25 ranks and from
**both** to **shared** changes 68. Twelve positions change at
both steps, leaving 81 distinct moved poses. The table shows changes
in membership within the first five as outgoing → incoming indices.

| Compound | Either to both | Both to shared |
| --- | --- | --- |
| T4 thienothiophene | Unchanged | Unchanged |
| T4 tetrahydroindole | Unchanged | 56 → 63 |
| T4 triazolopyrimidine derivative | Unchanged | 6, 7 → 29, 37 |
| T4 2-aminobenzimidazole | Unchanged | 0, 11, 26, 28 → 34, 36, 40, 42 |
| T4 adenine | Unchanged | 1, 3 → 10, 15 |
| CDK2 CMG | Unchanged | Unchanged |
| CDK2 NW1 | 11, 52, 76 → 85, 87, 93 | Unchanged |
| CDK2 ZIP | 19 → 30 | Unchanged |
| CDK2 OLO | Unchanged | Unchanged |

No first choice changes at the first step. At the second step
tetrahydroindole changes from 26 to 40, the triazolopyrimidine
derivative from 6 to 19 and 2-aminobenzimidazole from 0 to 10.
Only tetrahydroindole has a crystal reference among those three.
At deeper ranks the original shared rule merges secondary vetoes
with other contacts lacking a common donor. This changes their
relative order for the triazolopyrimidine derivative and
2-aminobenzimidazole, both without a reference.

### What accounts for the recovery changes?

NW1 index 47 moves from rank three to two and 85 from six to
three solely from giving priority to contacts passing both screens.
All five such contacts share a donor. The two priority groups
therefore coincide for NW1 under any file order. The extra recovery
at 1.999295 Å remains sensitive to the cutoff. ZIP also has identical
priority groups, with no change in count or first recovery rank.

For 3HUA every contact passes both screens. The middle rule gives
the pooled order for any file order. Only 40 and 63 meet the
window in both proteins. Shared priority replaces 56 (1.260 Å)
with 63 (2.584 Å) in the first five and promotes 40 (0.912 Å)
above 26 (1.729 Å). All three first choices recover. No other
reference changes first recovery rank or count at either budget.
See the [compound-level results](../docs/content/validation/cdk2_pose_inspection.md#what-does-the-second-receptor-contribute)
and [remaining donor question](pose_inspection_plan.md#what-remains-unresolved-about-donor-identity).
None of these observations establishes activity or a general ranking
advantage.

### Inputs and checks

The [driver](../devtools/compare_secondary_acceptance.py) verifies
the [paired T4 choices](#saved-inputs-and-replay), [T4 priority orders](#shared-donor-priority-results-and-replay--2026-12-26)
and [CDK2 orders](#cdk2-inputs-environment-and-replay) by SHA-256.
It checks all 18 earlier full orders and 36 earlier prefixes before
saving the three orders. The second command verifies the digest and
reconstructs the selection before opening the two error files.
The historical T4 oriented-arm RMSDs in angstroms use the nearer
3HUQ alternative per placement. CDK2 uses verified RMSD quantity
records in angstroms. The three missing T4 endpoints remain null.
OLO has measured errors and zero recoveries.

Both original verifiers reproduced their saved reports byte for
byte. The separate `verify.py` checks all 27 full orders by sorting
the original indices with independent priorities. It checks all
54 prefixes, 36 with reference errors, and derives the CSV from the
reconstructed ranks. The [five local controls](../devtools/tests/scientific/test_secondary_acceptance.py)
include a disjoint-donor example. This offline analysis uses the
original molecular inputs and attribution records through the
studies linked above. No new molecular recognition or timing study
was performed.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-secondary-acceptance-20261226.Cd7pXEg5/SHA256SUMS` (30 files) | `1d6655efe89c176a6a3850d8cd5da562ce41d7771954b9bb8ec59e0bba65ce77` |
| `orders.json` | `12b9798890a09642d7a51f6aa6da13c0aee556d1433b1c06d121996a307e658b` |
| `results.json` | `1c38e9db39fba1506405c3168d9344e99e657ccfd7a2afd40454060ce7017b61` |
| `moves.csv` | `4ad18398a4ee1ed3651f9e675362a2755f5cc971f30646f43c12100680878f79` |

Start at the checkout root with `MolI_dev@3.14` on Ixtlilton and
`scratch` set to a fresh absolute directory. Check memory pressure
and CPU availability first. The commands use the active source
installation and the immutable shared inputs.

```bash
set -eu
data=/fast_data_2/MolI/pharmacophoremt/local_data
study="$data/phmt-secondary-acceptance-20261226.Cd7pXEg5"
(
    cd "$study"
    echo "1d6655efe89c176a6a3850d8cd5da562ce41d7771954b9bb8ec59e0bba65ce77  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1 RAYON_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MALLOC_ARENA_MAX=2 PYTHONDONTWRITEBYTECODE=1
run_inspection() {
    timeout -k 5s 180s taskset -c 8 nice -n 19 ionice -c 3 \
        prlimit --as=3221225472:3221225472 --cpu=150:165 --core=0:0 -- "$@"
}
out="${scratch:?}/inspection"
mkdir "$out"
run_inspection python -B -m devtools.compare_secondary_acceptance select "$data" "$out/orders.json"
cmp "$out/orders.json" "$study/orders.json"
run_inspection python -B -m devtools.compare_secondary_acceptance readback "$data" "$out/results.json" \
    --selection "$out/orders.json" --digest 12b9798890a09642d7a51f6aa6da13c0aee556d1433b1c06d121996a307e658b
run_inspection python -B "$study/verify.py" "$data" "$out" > "$out/verification.txt"
for file in results.json moves.csv verification.txt; do
    cmp "$out/$file" "$study/$file"
done
cmp "$out/moves.csv" devguide/evidence/secondary_acceptance_moves_20261226.csv
```

Both the active MolSysMT source at `942c8483cfcd63ad5dc864c6caf76323359f27c1`
and the pinned provider at `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`
gave identical orders and recovery files. Replay from shared data
also reproduced the verification text and CSV. The editable version
labels predate the source revisions. See `environment.txt`, both
provider logs and `source-checks.txt` for the source and native binary
identities, imports, test selectors and process limits. Python was
3.14.10. Optional beartype was unavailable. Heavy tasks used one
numerical thread on CPU 8, nice 19, idle I/O and the limits above.
Swap was unused and monitored pressure averages were zero.

All 164 focused tests passed under each provider. Full source
and installed coverage remain [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#secondary-receptor-acceptance--2026-12-26).

## Donor identity results and replay — 2026-12-26

LMMV and dprada maintain this geometric control under
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [protocol](pose_inspection_plan.md#donor-identity-scan-before-placement--2026-12-26)
at `c960cdee24a090f5f2eb1a129d088e98547011b0` precedes rotation.
The [choices](pose_inspection_plan.md#donor-identity-choices-before-readback--2026-12-26)
and [driver](../devtools/compare_donor_identity.py) at
`e87642491427e6c2d71266f3f553f6ea9656266f` precede evaluation of the
rotated poses. Earlier unrotated outcomes were known.

### When do the donors differ?

The [95 occurrences](evidence/disjoint_donors_20261226.csv) come from
92 rotated placements of 32 original compound and structure-index
pairs. In 88 of 6,840 lists a pose has a donor in range in each
protein but no qualifying atom in common. All lists were nonempty.
All 19 combinations reproduce zero such cases at 0°.

| Compound | Original secondary receptor | Other secondary receptors combined |
| --- | ---: | ---: |
| T4 adenine | 0 | Untested |
| T4 triazolopyrimidine derivative | 4 | Untested |
| T4 2-aminobenzimidazole | 68 | Untested |
| CMG | 1 | 6 |
| NW1 | 0 | 1 |
| OLO | 2 | 10 |
| ZIP | 0 | 3 |

The original secondary receptors are 1LI2 and 1HCL. Each CDK2
ligand also uses the cleared proteins from the other three complexes
in separate comparisons. The same rotated pose can contribute to
several pairs. For example, ZIP index 26 at 67° qualifies through
different donors with either 1E1X or 1W0X as the secondary receptor.
The [worked example](../docs/content/validation/cdk2_pose_inspection.md#do-both-contacts-need-the-same-donor)
shows the two distances crossing the 3.5 Å boundary.

Giving priority to cases with a common atom changes 74 full orders
and four first choices. Of 39 changed five-pose lists, 13 change
only the order and 26 change membership. T4 accounts for 25 membership
changes. At 247°, 2-aminobenzimidazole index 6 drops from first to
eleventh. Its donor atoms 0 and 9 are 3.553 and 2.682 Å from OE1 in
1LGU and 3.477 and 2.405 Å in 1LI2. The T4 compounds in this scan have
no reference errors and do not enter the recovery counts.

### Does donor identity change recovery?

Neither the first recovery rank nor the count within 2 Å at one or
five choices changed in **any** of the 5,760 CDK2 comparisons. None
of the 23 disjoint occurrences recovered. The closest was NW1 at
2.890 Å. Only one substitution occurred in the first five. For CMG
with 1W0X at 169°, index 84 (3.330 Å) replaced 83 (3.799 Å) in fifth
place. The first recovery stayed eighth.

Each cell below counts **lists with at least one recovery** within
the indicated budget. Denominators per ligand are 360 lists for
1HCL and 1,080 for the other three structures combined. Both rules
give the same table. The eligible column counts close placements
passing 1HCK once across the 34,560 placements per compound.

| Ligand | Eligible within 2 Å | 1HCL first | 1HCL in five | Other first | Other in five |
| --- | ---: | ---: | ---: | ---: | ---: |
| CMG | 1,148 | 90 | 239 | 271 | 681 |
| NW1 | 710 | 8 | 154 | 18 | 462 |
| OLO | 83 | 0 | 14 | 0 | 41 |
| ZIP | 1,267 | 67 | 218 | 184 | 621 |

OLO had 95 generated placements within 2 Å. The 83 that passed
1HCK derive from indices 1, 13, 38, 73, 74 and 86. Of the 14
recoveries in five with 1HCL, 13 come from index 1 and one from 13.
Both proteins accept all 14 without a qualifying donor. The best
(index 1 at 209°, 1.800564 Å) ranks fourth. The original best
generated OLO pose was at 2.174 Å. This comparison expands the
search 360-fold. The [next control](pose_inspection_plan.md#orientation-at-a-fixed-placement-budget)
keeps 96 placements per file. Reusing the same ligands and varying
angles and proteins gives no independent estimate of prevalence,
binding activity, predictive performance or ranking superiority.

### Reconstructing the scan

The driver pins the manifests of the [polar T4 placements](#polar-cavity-placement-results--2026-12-05),
[aligned proteins](#paired-receptor-evidence), [donor lists](#shared-donor-priority-results-and-replay--2026-12-26)
and [CDK2 inputs](#cdk2-inputs-environment-and-replay). Selection
rechecks explicit donor–hydrogen pairs and counts each heavy atom
once. MolSysMT rotates the entire file about the archived disk center
and signed normal. PyUnitWizard carries coordinates and angles. The
driver checks 360° closure, the original pair's zero-angle decisions
and the original CDK2 errors at 0° during readback. It checks the
selection digest before loading reference errors. RDKit CalcRMS uses
the protein-aligned heavy atoms without a ligand fit.

The separate `verify.py` checks all four input manifests and files,
derives donors from the explicit graphs, reads the aligned T4
coordinates and fits the CDK2 atom tables independently using SciPy.
It generates rotations from rotation vectors. For exclusions it uses
axial and radial separation to rule out impossible clashes, then
checks every remaining pair in Cartesian coordinates. It reconstructs
all 898,560 receptor decisions, both orders for every list and every
row of the CSV. Enumerating the two graph correspondences per CDK2
ligand gives the same 138,240 RMSDs to within 8.09 × 10⁻¹⁴ Å
(tolerance 10⁻⁸ Å) and identical decisions at 2 Å.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-donor-identity-20261226.fFaXk2ce/SHA256SUMS` (35 files) | `aa2a66d3b4ed2027442a48ecda105cc81ae7ed23bff3db36037cf37dd0b069a6` |
| `freeze/orders.json` | `f26eaf19155aed579bdc941519ff7b61179df320e2666c2f10241e36efe9012a` |
| `readback/results.json` | `9b8f89615ae75ddd2a974c45b398368950ece83902437da1da0a305a0fb20c27` |
| `events.csv` | `62f8878c194c87724a23bdb60c2dce0c13c17200d4c11cd3457625337c2c959f` |
| `verify.py` | `b304aeeeb130862730ad1260760e408566805b3fff0d58e9f90ca07f9b4c7803` |

Use the checkout root in `MolI_dev@3.14` on Ixtlilton with `scratch`
set to a fresh absolute directory. Check memory pressure and CPU
availability first. The following replay matched the retained orders,
results, verification report and CSV byte for byte.

```bash
set -eu
data=/fast_data_2/MolI/pharmacophoremt/local_data
study="$data/phmt-donor-identity-20261226.fFaXk2ce"
(
    cd "$study"
    echo "aa2a66d3b4ed2027442a48ecda105cc81ae7ed23bff3db36037cf37dd0b069a6  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1 RAYON_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MALLOC_ARENA_MAX=2 PYTHONDONTWRITEBYTECODE=1
run_inspection() {
    timeout -k 5s 180s taskset -c 8 nice -n 19 ionice -c 3 \
        prlimit --as=3221225472:3221225472 --cpu=150:165 --core=0:0 -- "$@"
}
out="${scratch:?}/scan"
mkdir "$out"
run_inspection python -B -m devtools.compare_donor_identity select "$data" "$out/freeze"
cmp "$out/freeze/orders.json" "$study/freeze/orders.json"
run_inspection python -B -m devtools.compare_donor_identity readback "$data" "$out/readback" \
    --selection "$out/freeze/orders.json" --digest f26eaf19155aed579bdc941519ff7b61179df320e2666c2f10241e36efe9012a
run_inspection python -B "$study/verify.py" "$data" "$out" > "$out/verification.txt"
for file in readback/results.json verification.txt events.csv; do
    cmp "$out/$file" "$study/$file"
done
cmp "$out/events.csv" devguide/evidence/disjoint_donors_20261226.csv
```

The preliminary selection in `trial/` matches `freeze/`. Ackredit
captured eight items and eight uses in `freeze/attribution.json`
and none in `readback/attribution.json`. The latter capture is empty
despite the direct RDKit calculation above. The archived input
studies retain their own attributions.

Both active MolSysMT `942c8483cfcd63ad5dc864c6caf76323359f27c1`
and the isolated provider `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`
gave identical orders and results. Each passed all 170 focused tests,
including [six controls for this driver](../devtools/tests/scientific/test_donor_identity.py).
Use `environment.txt`, `source-checks.txt` and the provider logs for
verified imports, native hashes, commands and limits. Editable version
labels predate the corresponding sources. Python was 3.14.10 and
optional beartype was absent. Checks ran serially on CPU 8 with one
backend thread, nice 19, idle I/O and the limits above. Swap was unused
and observed pressure averages were zero. No timing comparison was
made. Full qualification remains [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#donor-identity-scan--2026-12-26).

## Fixed budget results and replay — 2026-12-26

LMMV and dprada maintain this geometric control under
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [schedule](pose_inspection_plan.md#cdk2-angle-schedule-before-placement--2026-12-26)
at `9443e80025b0d0619c82c4de8be62078712bfbaa` precedes generation.
The [frozen choices](pose_inspection_plan.md#fixed-budget-choices-before-crystal-readback--2026-12-26)
and [driver](../devtools/compare_cdk2_placement.py) at
`44a004dbe52b8601caa7295fa678e2f43d1b9df5` precede evaluation of
the alternatives. The earlier outcomes were known. This is an
exploratory comparison on four compounds at one target.

### Which stage loses close poses?

Each row uses 96 placements. Generated counts poses within 2 Å of
the protein-aligned crystal. Eligible counts those recoveries among
all primary matches. Best is the lowest eligible RMSD. The rank and
five-choice columns give **shared / either**. A dash means no eligible
recovery. Both methods have the same first-choice recovery count.
The [complete table](evidence/cdk2_placement_20261226.csv) includes
best indices, changes relative to the original file and both
additional contact orders. Each and same agree with shared throughout.

| Compound | File | Generated | Eligible | Best (Å) | First recovery rank | In one | In five |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CMG | Original | 2 | 2 of 41 | 1.180 | 1 / 1 | 1 | 1 / 1 |
| CMG | Turn | 2 | 2 of 41 | 1.146 | 1 / 1 | 1 | 1 / 1 |
| CMG | Shift | 1 | 1 of 43 | 1.180 | 1 / 1 | 1 | 1 / 1 |
| CMG | Combined | 3 | 3 of 43 | 1.146 | 1 / 1 | 1 | 1 / 1 |
| NW1 | Original | 3 | 2 of 37 | 1.962 | 2 / 3 | 0 | 2 / 1 |
| NW1 | Turn | 3 | 3 of 36 | 1.383 | 10 / 6 | 0 | 0 / 0 |
| NW1 | Shift | 2 | 2 of 41 | 0.974 | 4 / 5 | 0 | 2 / 1 |
| NW1 | Combined | 4 | 4 of 37 | 1.371 | 8 / 8 | 0 | 0 / 0 |
| ZIP | Original | 6 | 5 of 56 | 0.892 | 2 / 2 | 0 | 2 / 2 |
| ZIP | Turn | 5 | 5 of 49 | 1.150 | 3 / 4 | 0 | 1 / 1 |
| ZIP | Shift | 7 | 7 of 59 | 0.884 | 2 / 2 | 0 | 1 / 1 |
| ZIP | Combined | 6 | 6 of 53 | 1.216 | 10 / 13 | 0 | 0 / 0 |
| OLO | Original | 0 | 0 of 20 | 2.174 | — / — | 0 | 0 / 0 |
| OLO | Turn | 2 | 2 of 23 | 1.955 | 11 / 11 | 0 | 0 / 0 |
| OLO | Shift | 0 | 0 of 15 | 2.276 | — / — | 0 | 0 / 0 |
| OLO | Combined | 1 | 1 of 17 | 1.929 | 8 / 8 | 0 | 0 / 0 |

All files matched the disk throughout. Only the original files
lost close poses to the 1HCK veto, NW1 index 45 and ZIP index 40.
With the shift both pass. For NW1, 45 replaces 85 among eligible
recoveries. For ZIP, 35 leaves and 40, 43 and 46 enter. Yet ZIP
index 9 now has no contact and drops to rank 21. With shared priority
the next close poses after 18 are 43 and 46 at ranks six and seven.

With both motions the four eligible NW1 recoveries have no donor
contact and six contacts fill the first six places. For ZIP, 13
poses have a shared donor. The first close one among them ranks
tenth. For OLO the [worked case](../docs/content/validation/cdk2_pose_inspection.md#what-changes-with-only-96-placements)
shows a different limitation. After the turn, indices 38 and 62
(234.375° and 324.375°) recover at 1.954965 and 1.997085 Å without
qualifying donors. With both motions 38 improves to 1.929030 Å and
62 moves just outside the cutoff at 2.020291 Å.

A descriptive check **after readback** keeps the OLO contact prefix
fixed. The turn leaves two slots among 20 poses without contacts.
Exactly 37 of the 190 possible pairs include a recovery. With both
motions, 91 of 455 possible triples from 15 poses include one.
Enumeration and the complementary count of sets with no recoveries
agree. These are alternative choices on the same files. No inspection
list was replaced. The [next comparison](pose_inspection_plan.md#breaking-ties-within-contact-groups)
tests a tie break without using the reference ligand.

### Placement evidence and reproduction

Use the [CDK2 inputs](#cdk2-inputs-environment-and-replay) with
their original mapping, signed disk normal, selected ring indices
and four conformers. The driver pins the source manifest and verifies
the individual inputs it reads. MolSysMT computes centroids, turns
and translations. It checks the combined positions against a direct
turn around the query axis to 10⁻⁸ Å. The native disk and original
receptor checks run on each saved file. All 16 files and their
prefixes are checked against the frozen plan before crystal readback.
The original choices and RMSDs reproduce the earlier study.

The separate `verify.py` verifies the source manifest and all files.
It reconstructs the query from ATP and the protein alignments from
the mmCIF atom tables, derives ring centers from the selected atoms
and uses SciPy rotation vectors to check all positions. It checks
contacts against explicit hydrogens, heavy-atom minima with a separate
tree search, full orders by stable sorting and crystal RMSDs over
both allowed atom mappings without ligand fitting. It verifies 3,072
receptor decisions, 64 lists, 128 prefixes and 1,536 RMSDs. Maximum
absolute differences in coordinates, minima and RMSDs are all below
2 × 10⁻¹³ Å at a tolerance of 10⁻⁸ Å. No compounds failed.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-placement-20261226.OE656XVP/SHA256SUMS` (78 files) | `ae6cdb730651ff2113f2f1574f442ce382ee570e5802d63a081693a066041d58` |
| `freeze/plan.json` | `e20ed6f6aaf303b24d0d1dacc0dd400d01682ab4213525cd85518b0d7aa36bf3` |
| `readback/original/results.json` | `969d22ca84ed0a16734f6a414384fec43efba191db90ed44e7f550d82dd9f3e9` |
| `readback/turn/results.json` | `1d91c613ea2868904d554ee8e7778330c1926d820e29b24187ce4d00de3d4977` |
| `readback/shift/results.json` | `7678ba95e73b96fc2ac5fecce8e1abb7d4540c99c7c6bc28d2896a475e3d2772` |
| `readback/combined/results.json` | `1a3470b498a07ce535c0d5da45615532c58b7f22a2949d5bf127ddf98ec2264e` |
| `recovery.csv` | `e03b7d40ff655f60961e610f31fc702efc6a5ed5280a77e929da3475f4ed7224` |

Start at the checkout root in `MolI_dev@3.14` with a fresh absolute
directory in `scratch`. Check CPU availability and memory pressure on
Ixtlilton first. Replay reproduced the plan, orders, results,
verification text and CSV byte for byte.

```bash
set -eu
data=/fast_data_2/MolI/pharmacophoremt/local_data
study="$data/phmt-cdk2-placement-20261226.OE656XVP"
(
    cd "$study"
    echo "ae6cdb730651ff2113f2f1574f442ce382ee570e5802d63a081693a066041d58  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1 RAYON_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MALLOC_ARENA_MAX=2 PYTHONDONTWRITEBYTECODE=1
run_inspection() {
    timeout -k 5s 180s taskset -c 8 nice -n 19 ionice -c 3 \
        prlimit --as=3221225472:3221225472 --cpu=150:165 --core=0:0 -- "$@"
}
run_selection() {
    timeout -k 5s 250s taskset -c 8 nice -n 19 ionice -c 3 \
        prlimit --as=3221225472:3221225472 --cpu=210:225 --core=0:0 -- "$@"
}
out="${scratch:?}/placement"
mkdir "$out"
run_selection python -B -m devtools.compare_cdk2_placement select "$data" "$out/freeze"
cmp "$out/freeze/plan.json" "$study/freeze/plan.json"
run_inspection python -B -m devtools.compare_cdk2_placement readback "$data" "$out/readback" \
    --selection "$out/freeze" --digest e20ed6f6aaf303b24d0d1dacc0dd400d01682ab4213525cd85518b0d7aa36bf3
for arm in original turn shift combined; do
    cmp "$out/freeze/$arm/orders.json" "$study/freeze/$arm/orders.json"
    cmp "$out/readback/$arm/results.json" "$study/readback/$arm/results.json"
done
run_inspection python -B "$study/verify.py" "$data" "$out" > "$out/verification.txt"
cmp "$out/verification.txt" "$study/verification.txt"
cmp "$out/recovery.csv" "$study/recovery.csv"
cmp "$out/recovery.csv" devguide/evidence/cdk2_placement_20261226.csv
```

The initial active selection passed on molecular systems. A synthetic
XYZ test then exposed a missing atom selection in the geometry check.
Explicit atom access fixed it. See `trial-tests.log` and `local-tests.log`.
The isolated provider produced identical choices with the corrected
driver before readback. The active replay above used the corrected
driver too. Both selections captured 11 Ackredit items and 15 uses
in `freeze/attribution.json` under the respective run directories.
Each `readback/attribution.json` records the direct RDKit CalcRMS use.

All 176 focused tests including [six placement controls](../devtools/tests/scientific/test_cdk2_placement.py)
passed under active MolSysMT `942c8483cfcd63ad5dc864c6caf76323359f27c1`
and isolated `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`. Both gave
identical results. See `environment.txt`, `source-checks.txt` and
the provider logs for import origins, native hashes and selectors.
Editable labels predate the sources. Python was 3.14.10 and optional
beartype was unavailable. Heavy checks ran serially with one backend
thread on CPU 8 at nice 19, idle I/O and the limits above. Observed
memory pressure averages and swap use were zero. No benchmark,
predictive or installed-package qualification follows. Full checks
remain [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fixed-cdk2-placement-budget--2026-12-26).

## Contact tie results and replay — 2026-12-26

LMMV and dprada maintain this control under
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [protocol](pose_inspection_plan.md#breaking-ties-within-contact-groups)
at `cf487c762ca5b28324c0d44c4875b0482fe11976` fixes the comparison.
The [allocations and choices](pose_inspection_plan.md#contact-groups-and-choices-before-readback--2026-12-26)
and [driver](../devtools/compare_cdk2_ties.py) at
`83cad10b03502e33b14000c7d7ba68ef9f156474` precede joining the
distance orders to the known crystal errors. No molecules were
regenerated or excluded.

### Counts and attainable ranges

Within each contact group take the smaller of the 1HCK and 1HCL
minimum heavy-atom distances and order from largest to smallest.
Arrows below compare **file order → separation**. In each row four
compounds contribute one choice each or five choices each. Ranges
count poses within 2 Å that could be inspected by permuting the
existing groups internally. The final column counts compounds
with at least one recovery among five.

| Placement | Priority | In four first choices | Possible | In 20 choices | Possible | Compounds in five |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Original | Shared | 1 → 2 | 0–3 | 5 → 6 | 2–6 | 3 → 3 |
| Original | Either | 1 → 2 | 0–3 | 4 → 6 | 0–6 | 3 → 3 |
| Turn | Shared | 1 → 1 | 0–2 | 2 → 4 | 0–6 | 2 → 2 |
| Turn | Either | 1 → 1 | 0–3 | 2 → 5 | 0–8 | 2 → 3 |
| Shift | Shared | 1 → 1 | 0–3 | 4 → 4 | 0–6 | 3 → 2 |
| Shift | Either | 1 → 1 | 0–3 | 3 → 3 | 0–6 | 3 → 1 |
| Combined | Shared | 1 → 1 | 0–2 | 1 → 4 | 0–7 | 1 → 2 |
| Combined | Either | 1 → 1 | 0–2 | 1 → 3 | 0–7 | 1 → 2 |

At five choices per file, shared priority gains eight recoveries and
loses two. Pooling all contacts gains nine and loses two. Both still
cover nine of the 16 files. With shared priority the combined ZIP
file gains coverage and shifted NW1 loses it. Pooling contacts also
gains turned NW1 and loses shifted CMG. At one choice each rule
gains ZIP in all four files and NW1 in the original, while losing
CMG in all four. The [paired rows](evidence/cdk2_contact_ties_20261226.csv)
give every substitution, both best RMSDs, the first recovery ranks
and the attainable counts and ranks for each file.

### Which misses are forced?

Of 16 files, two have no close primary matches, original and shifted
OLO. Of the remaining 14, only 12 can recover under shared priority
in five choices and 13 with pooled contacts. The sums of achievable
five-choice counts range from 2 to 25 and from 0 to 27 respectively.
These are bounds that use the known reference errors.

- After turning NW1, the eight poses with a common donor all miss.
  A recovery under shared priority can first occur at ranks 9–12.
  Index 37 has a contact in 1HCK alone. Pooling contacts lets it rise
  from sixth to second at 1.813 Å.
- With both motions, NW1 has six contacts and four recoveries among
  31 poses without contacts. The first recovery can rank from 7 to
  34 under either priority. Changing the tie break cannot reach five.
- For turned OLO two of the five slots remain available. Index 38
  (1.955 Å RMSD) has a minimum separation of 1.820 Å. Indices 25
  and 74 take the two slots at 2.196 and 2.154 Å separation. With
  both motions the minimum for index 38 falls to 1.354 Å, moving
  it from eighth to fourteenth under the new ordering.

The [worked case](../docs/content/validation/cdk2_pose_inspection.md#can-a-different-tie-break-rescue-missed-poses)
contrasts the gains in ZIP with the losses in NW1. These repeated
placements of four known compounds cannot establish predictive
performance or a better default. Next [isolate contact priority](pose_inspection_plan.md#isolating-contact-priority)
without changing the pool or the two ordering criteria.

### Checks and retained evidence

Selection verifies the [fixed-budget archive](#fixed-budget-results-and-replay--2026-12-26)
manifest and reads only the pinned plan and four order files.
It reconstructs both original priorities, checks the old prefixes
and saves all group sizes through their index lists and allocations.
Readback verifies the selection digest, regenerates the orders,
checks pairing with the four reference files and reproduces the
old recovery counts, ranks and best errors. This reanalysis retains
the original molecular attributions in the placement archive.

The previous verifier reproduced its coordinate, receptor and
symmetry-aware RMSD checks and table. The separate tie verifier
computes 3,072 heavy-atom minima by direct pair distances. The
largest discrepancy in the smaller of the two minima is below
2 × 10⁻¹⁴ Å (tolerance 10⁻⁸ Å). It rebuilds every contact group,
64 orders and 128 prefixes. Sorting recoveries first and last inside
each group independently verifies the analytical bounds. The
[six local controls](../devtools/tests/scientific/test_cdk2_ties.py)
also check all 256 hit patterns across 96 allowed orders of an
eight-pose example, exact ties, alternate units and changed inputs.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-ties-20261226.fBS8KRnc/SHA256SUMS` (28 files) | `f4c1b82c3c6b1fe8ff190074afbff51a38d4ca546c51a62b6ada82ceb10dc944` |
| `orders.json` | `552ba10464b41b6b1002e1817019cce412ba3bc95e8d6be82985d995ac1ae2e0` |
| `results.json` | `bd1b37f56ff8c433b6366fc8d7ff33b027a4d754f54cf1de13f87439db3ac5ce` |
| `ties.csv` | `da40c6d6cf3e423e7a5c28f83edbe00775dd08451c285d2b3f9a84cbc9bd30ee` |
| `verify.py` | `f47dd2e5523af0e471c91a89f334bde051312b558caf3ce39fbdcae3a4d26370` |

Start at the checkout root in `MolI_dev@3.14` on Ixtlilton. Check
memory pressure and CPU availability before starting. Set `scratch`
to a fresh absolute directory. Both verification reports and CSVs,
orders and results replayed byte for byte.

```bash
set -eu
data=/fast_data_2/MolI/pharmacophoremt/local_data
study="$data/phmt-cdk2-ties-20261226.fBS8KRnc"
(
    cd "$study"
    echo "f4c1b82c3c6b1fe8ff190074afbff51a38d4ca546c51a62b6ada82ceb10dc944  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1 RAYON_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MALLOC_ARENA_MAX=2 PYTHONDONTWRITEBYTECODE=1
run_inspection() {
    timeout -k 5s 180s taskset -c 8 nice -n 19 ionice -c 3 \
        prlimit --as=3221225472:3221225472 --cpu=150:165 --core=0:0 -- "$@"
}
out="${scratch:?}/ties"
mkdir "$out"
run_inspection python -B -m devtools.compare_cdk2_ties select "$data" "$out/orders.json"
cmp "$out/orders.json" "$study/orders.json"
run_inspection python -B -m devtools.compare_cdk2_ties readback "$data" "$out/results.json" \
    --selection "$out/orders.json" --digest 552ba10464b41b6b1002e1817019cce412ba3bc95e8d6be82985d995ac1ae2e0
cmp "$out/results.json" "$study/results.json"
prior="$data/phmt-cdk2-placement-20261226.OE656XVP"
(
    cd "$prior"
    echo "ae6cdb730651ff2113f2f1574f442ce382ee570e5802d63a081693a066041d58  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
mkdir "$out/placement"
ln -s "$prior/freeze" "$prior/readback" "$out/placement/"
run_inspection python -B "$prior/verify.py" "$data" "$out/placement" > "$out/placement/verification.txt"
cmp "$out/placement/recovery.csv" "$prior/recovery.csv"
cmp "$out/placement/verification.txt" "$prior/verification.txt"
run_inspection python -B "$study/verify.py" "$data" "$out" > "$out/verification.txt"
cmp "$out/verification.txt" "$study/verification.txt"
cmp "$out/ties.csv" "$study/ties.csv"
cmp "$out/ties.csv" devguide/evidence/cdk2_contact_ties_20261226.csv
```

Active MolSysMT `942c8483cfcd63ad5dc864c6caf76323359f27c1` and
isolated `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09` gave identical
orders and recovery files. All 182 selected source tests passed under
each. See `environment.txt`, `source-checks.txt` and the provider logs
for import origins, native hashes, selectors and limits. Editable
labels predate the sources. Python was 3.14.10. Optional beartype
was absent. Heavy tasks ran serially on CPU 8 with one backend thread,
nice 19, idle I/O and the limits above. Observed pressure averages
and swap use were zero. Full source and installed coverage remain
[pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-contact-ties--2026-12-26).

## Contact priority results and replay — 2026-12-26

LMMV and dprada maintain this comparison under
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [protocol](pose_inspection_plan.md#isolating-contact-priority)
at `03c9579a15856d77edba5531dad710edd244dbed` fixes the two orders
and budgets. The [driver](../devtools/compare_cdk2_contact_priority.py)
and [choices](pose_inspection_plan.md#ungrouped-choices-before-readback--2026-12-26)
at `46dd14b9d30e190b2c73cfd265a55bafe604695f` precede the new readback.
The crystal outcomes were already known from the prior experiments.
The original molecular inputs and attributions remain in the
[placement study](#fixed-budget-results-and-replay--2026-12-26).

### Which files gain or lose coverage?

Keep all 611 primary matches. Of these, 45 are within 2 Å of the
crystal, distributed across 14 of the 16 files. Compare structure
index and decreasing minimum separation across 1HCK and 1HCL.
Keep the secondary minimum even when 1HCL rejects a pose. Resolve
exact ties by structure index. Each row gives the effect of
**removing** a priority at the same budget and ordering criterion.
Count each ungrouped result once per file, order and budget.

| Order | Priority removed | Choices per file | Covered files before → after | Files gained / lost | Close poses before → after | Close poses gained / lost |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| File | Shared | 1 | 4 → 4 | 0 / 0 | 4 → 4 | 0 / 0 |
| File | Either | 1 | 4 → 4 | 0 / 0 | 4 → 4 | 0 / 0 |
| Separation | Shared | 1 | 5 → 3 | 1 / 3 | 5 → 3 | 1 / 3 |
| Separation | Either | 1 | 5 → 3 | 1 / 3 | 5 → 3 | 1 / 3 |
| File | Shared | 5 | 9 → 6 | 2 / 5 | 12 → 6 | 2 / 8 |
| File | Either | 5 | 9 → 6 | 2 / 5 | 10 → 6 | 2 / 6 |
| Separation | Shared | 5 | 9 → 8 | 3 / 4 | 18 → 14 | 8 / 12 |
| Separation | Either | 5 | 9 → 8 | 2 / 3 | 17 → 14 | 7 / 10 |

With separation alone, the first choice gains NW1 with both motions
and loses ZIP after turning, shifting or both. At five choices the
[worked case](../docs/content/validation/cdk2_pose_inspection.md#what-if-we-remove-contact-priority)
traces the gains in NW1 and OLO and the losses in CMG. Compared
with pooled contacts, turned NW1 already recovered and shifted CMG
already missed. In file order, removing either priority gains turned
and combined NW1 but loses original and shifted NW1 plus original,
turned and shifted ZIP. The first choice still recovers only CMG.

At five choices the [paired rows](evidence/cdk2_contact_priority_20261226.csv)
also show how substitutions affect the best RMSD and the first
recovery rank in the complete order. The last two columns give
counts of files in which the value improves, stays fixed or worsens.
Both unavailable ranks count as unchanged.

| Order | Priority removed | Poses exchanged | Incoming without contact | Outgoing with common donor | Best RMSD, better / same / worse | First rank, earlier / same / later |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| File | Shared | 55 | 53 | 52 | 5 / 5 / 6 | 4 / 6 / 6 |
| File | Either | 53 | 53 | 39 | 6 / 5 / 5 | 5 / 6 / 5 |
| Separation | Shared | 48 | 46 | 45 | 5 / 4 / 7 | 4 / 4 / 8 |
| Separation | Either | 46 | 46 | 40 | 5 / 5 / 6 | 3 / 5 / 8 |

Every lost recovery had a common donor. Seven of eight recoveries
gained by removing shared priority in separation order lacked a
contact. The eighth, turned NW1 index 37, had a contact in 1HCK
alone. These repeated searches on four known compounds motivate a
[check of all six allocations](pose_inspection_plan.md#sharing-five-choices-between-poses-with-and-without-contacts)
between contacts and the remaining poses. Public scoring is unchanged.

### Verification and retained evidence

Selection reads only the pinned [contact orders](#contact-tie-results-and-replay--2026-12-26)
and their upstream plan, manifest and screens. Stable grouping
reproduces all 64 earlier orders and their prefixes. Readback checks
the digest, reconstructs the selections and pairs each crystal file
with its source. Every grouped recovery matches the earlier result.

The placement and tie verifiers replayed their checks of 1,536
RMSDs, 3,072 receptor decisions and 3,072 minima. The new verifier
independently reconstructs the three priorities from both donor
lists, orders the poses directly from both receptor minima and checks
96 orders, 192 prefixes and 128 paired comparisons. The
[six offline tests](../devtools/tests/scientific/test_cdk2_contact_priority.py)
include changed inputs, short lists, exact ties, alternate units and
substitutions that preserve coverage.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-priority-20261226.H3pjPWdQ/SHA256SUMS` (29 files) | `2240a4a926b82962f221102bad3d25e2a4b8fd75d625606a40ae50a1da6a4651` |
| `orders.json` | `b2e4cc6c0427d16215b4e44cd05f5cb0a245c1ceef0b415002ab5147ec11181e` |
| `results.json` | `5dce387a71772136b237935c453567897c333c25b062a5b7b30fbf3fc318162a` |
| `priority.csv` | `69d56ff50b6659c6c62232d8e7d9d81de16bcaf2470e91774e8b8c49a3da1151` |
| `verify.py` | `b5afff6edbd4fe16376480cea5d386a4a1f5b7c1b53d8129e5c5c1eebe1241e7` |

From the checkout root on Ixtlilton use `MolI_dev@3.14` and set
`scratch` to a fresh absolute directory. Check CPU availability
and memory pressure first. Orders, results, the three verification
reports and all three tables replayed byte for byte.

```bash
set -eu
data=/fast_data_2/MolI/pharmacophoremt/local_data
study="$data/phmt-cdk2-priority-20261226.H3pjPWdQ"
(
    cd "$study"
    echo "2240a4a926b82962f221102bad3d25e2a4b8fd75d625606a40ae50a1da6a4651  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1 RAYON_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MALLOC_ARENA_MAX=2 PYTHONDONTWRITEBYTECODE=1
run_inspection() {
    timeout -k 5s 180s taskset -c 8 nice -n 19 ionice -c 3 \
        prlimit --as=3221225472:3221225472 --cpu=150:165 --core=0:0 -- "$@"
}
out="${scratch:?}/priority"
mkdir "$out"
run_inspection python -B -m devtools.compare_cdk2_contact_priority select "$data" "$out/orders.json"
cmp "$out/orders.json" "$study/orders.json"
run_inspection python -B -m devtools.compare_cdk2_contact_priority readback "$data" "$out/results.json" \
    --selection "$out/orders.json" --digest b2e4cc6c0427d16215b4e44cd05f5cb0a245c1ceef0b415002ab5147ec11181e
cmp "$out/results.json" "$study/results.json"
prior="$data/phmt-cdk2-placement-20261226.OE656XVP"
(
    cd "$prior"
    echo "ae6cdb730651ff2113f2f1574f442ce382ee570e5802d63a081693a066041d58  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
mkdir "$out/placement"
ln -s "$prior/freeze" "$prior/readback" "$out/placement/"
run_inspection python -B "$prior/verify.py" "$data" "$out/placement" > "$out/placement/verification.txt"
cmp "$out/placement/recovery.csv" "$prior/recovery.csv"
cmp "$out/placement/verification.txt" "$prior/verification.txt"
ties="$data/phmt-cdk2-ties-20261226.fBS8KRnc"
(
    cd "$ties"
    echo "f4c1b82c3c6b1fe8ff190074afbff51a38d4ca546c51a62b6ada82ceb10dc944  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
mkdir "$out/prior-ties"
ln -s "$ties/orders.json" "$ties/results.json" "$out/prior-ties/"
run_inspection python -B "$ties/verify.py" "$data" "$out/prior-ties" > "$out/prior-ties/verification.txt"
cmp "$out/prior-ties/verification.txt" "$ties/verification.txt"
cmp "$out/prior-ties/ties.csv" "$ties/ties.csv"
run_inspection python -B "$study/verify.py" "$data" "$out" > "$out/verification.txt"
cmp "$out/verification.txt" "$study/verification.txt"
cmp "$out/priority.csv" "$study/priority.csv"
cmp "$out/priority.csv" devguide/evidence/cdk2_contact_priority_20261226.csv
```

Active MolSysMT `942c8483cfcd63ad5dc864c6caf76323359f27c1` and
isolated `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09` gave identical
orders and results. All 188 selected tests passed with each. See
`source-checks.txt`, `environment.txt` and both provider logs for
selectors, native hashes and import origins. Python was 3.14.10.
Editable version labels predate the sources and optional beartype
was absent. Checks ran serially on CPU 8, one backend thread, nice
19, idle I/O and the limits above. Observed memory pressure averages
and swap use were zero. Full source and installed checks remain
[pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-contact-priority--2026-12-26).

## Contact split results and replay — 2026-12-26

LMMV and dprada maintain this control under
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [protocol](pose_inspection_plan.md#sharing-five-choices-between-poses-with-and-without-contacts)
at `f6b3da686bd9450706997041a5cc8f799872b1fa` fixes the six splits.
The [selections](pose_inspection_plan.md#five-place-splits-before-crystal-readback--2026-12-26)
and [driver](../devtools/compare_cdk2_contact_splits.py) at
`2e0b8c998f606def6260ec11fa4f71e6d9bf922a` precede this readback.
The [placement study](#fixed-budget-results-and-replay--2026-12-26)
retains the original inputs, attribution and reference errors.
These known outcomes make the comparison exploratory.

### Coverage and substitutions

Keep all 611 primary matches. Each file contributes five choices.
A hit has symmetry-aware heavy-atom RMSD at most 2 Å. Of 16 files,
14 contain at least one of the 45 eligible hits. Compare every
request with five requested contacts in the same file, order and
priority. Count files covered out of 16 and hits out of 80. The
last column compares the best RMSD in the two lists file by file.
The [paired rows](evidence/cdk2_contact_splits_20261226.csv) give
the actual allocations, substitutions, recovered indices and errors.

| Order | Priority | Contacts requested | Files covered | Files gained / lost | Hits | Hits gained / lost | Best RMSD, better / same / worse |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| File | Shared | 0 | 2 | 2 / 9 | 2 | 2 / 12 | 5 / 1 / 10 |
| File | Shared | 1 | 6 | 2 / 5 | 6 | 2 / 8 | 4 / 6 / 6 |
| File | Shared | 2 | 9 | 2 / 2 | 9 | 2 / 5 | 3 / 9 / 4 |
| File | Shared | 3 | 10 | 2 / 1 | 12 | 2 / 2 | 3 / 11 / 2 |
| File | Shared | 4 | 9 | 0 / 0 | 11 | 0 / 1 | 1 / 14 / 1 |
| File | Shared | 5 | 9 | 0 / 0 | 12 | 0 / 0 | 0 / 16 / 0 |
| File | Either | 0 | 2 | 2 / 9 | 2 | 2 / 10 | 6 / 1 / 9 |
| File | Either | 1 | 6 | 2 / 5 | 6 | 2 / 6 | 5 / 6 / 5 |
| File | Either | 2 | 8 | 2 / 3 | 8 | 2 / 4 | 4 / 8 / 4 |
| File | Either | 3 | 9 | 2 / 2 | 10 | 2 / 2 | 4 / 10 / 2 |
| File | Either | 4 | 8 | 0 / 1 | 9 | 0 / 1 | 2 / 13 / 1 |
| File | Either | 5 | 9 | 0 / 0 | 10 | 0 / 0 | 0 / 16 / 0 |
| Separation | Shared | 0 | 6 | 2 / 5 | 12 | 12 / 18 | 6 / 0 / 10 |
| Separation | Shared | 1 | 7 | 2 / 4 | 13 | 8 / 13 | 6 / 3 / 7 |
| Separation | Shared | 2 | 8 | 2 / 3 | 12 | 4 / 10 | 2 / 10 / 4 |
| Separation | Shared | 3 | 9 | 1 / 1 | 14 | 2 / 6 | 1 / 12 / 3 |
| Separation | Shared | 4 | 10 | 1 / 0 | 16 | 1 / 3 | 1 / 13 / 2 |
| Separation | Shared | 5 | 9 | 0 / 0 | 18 | 0 / 0 | 0 / 16 / 0 |
| Separation | Either | 0 | 6 | 2 / 5 | 12 | 12 / 17 | 6 / 0 / 10 |
| Separation | Either | 1 | 7 | 2 / 4 | 13 | 8 / 12 | 6 / 3 / 7 |
| Separation | Either | 2 | 9 | 2 / 2 | 13 | 4 / 8 | 3 / 10 / 3 |
| Separation | Either | 3 | 10 | 1 / 0 | 15 | 2 / 4 | 2 / 12 / 2 |
| Separation | Either | 4 | 10 | 1 / 0 | 15 | 1 / 3 | 1 / 12 / 3 |
| Separation | Either | 5 | 9 | 0 / 0 | 17 | 0 / 0 | 0 / 16 / 0 |

Under shared priority with separation, requesting four contacts
keeps all nine covered files and adds NW1 with both motions. Index
81 replaces 89. The best RMSD improves from 2.184 to 1.957 Å.
Three other files lose one hit each. In original NW1 the best
RMSD rises from 1.962 to 1.9993 Å and in combined CMG from 1.146
to 1.544 Å. Shifted ZIP retains its best hit at 0.884 Å.
With file order and shared priority, requesting three contacts
also covers ten files. It gains turned and combined NW1 and loses
shifted NW1. Equal totals can hide different compounds and placements.

The [worked example](../docs/content/validation/cdk2_pose_inspection.md#should-we-reserve-a-place-for-a-pose-without-a-contact)
shows why no split covers turned OLO and all four CMG files.
Turned OLO needs three places for poses without contacts in
separation order. Shifted CMG requires four contact places with
shared priority. With pooled contacts it misses at every split
in this order. The [separate panel](#second-cdk2-panel-results-and-replay--2026-12-26)
tests one reserved place without retuning the request. Public
scoring is unchanged.

### Verification and replay

Selection reconstructs the pinned [contact priority orders](#contact-priority-results-and-replay--2026-12-26)
from upstream screens without reading reference errors. Readback
verifies the digest, regenerates the allocations and compares all
64 contact-first results to the previous study. The independent
verifier rebuilds contacts and sorting keys from the paired donor
sets and minima, enumerates feasible allocations and checks all 384
lists. It confirms 60 transfers across 32 lists, all in OLO.
The [six local tests](../devtools/tests/scientific/test_cdk2_contact_splits.py)
cover 64 pairs of group sizes, substitutions, alternate units and
changed inputs.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-splits-20261226.NBwEDZ4e/SHA256SUMS` (30 files) | `1aeb26b8efb7d0e1d72e74d2d57f0bd5a6a998e0b68db6d948f1030ce0a10501` |
| `orders.json` | `73c6c58bdc0f0170e5c3c6d76248f5f6ca83587cab71f8d88758c7cd26f7833a` |
| `results.json` | `3ba3a848c97761381a57b95a193ffb88e1d09348fa6d2f19886961bea7376903` |
| `splits.csv` | `a4c754289f2d55c4f6a94ee10560f214a3a359af3035069750f067ecf3dcacf4` |
| `verify.py` | `a20f97cc1832c1f0f207d57896b6f278dd9ccdaaf3598951bb6f515a0414ea7c` |

On Ixtlilton, check resources and follow the preceding
[contact priority replay](#contact-priority-results-and-replay--2026-12-26)
from the checkout root in `MolI_dev@3.14` with fresh scratch.
Continue in the same shell with its `data`, `scratch` and
`run_inspection` definitions. The four verification reports,
four CSV files and both studies' orders and results replayed
byte for byte.

```bash
study="$data/phmt-cdk2-splits-20261226.NBwEDZ4e"
(
    cd "$study"
    echo "1aeb26b8efb7d0e1d72e74d2d57f0bd5a6a998e0b68db6d948f1030ce0a10501  SHA256SUMS" | sha256sum --check
    sha256sum --check --quiet SHA256SUMS
)
out="${scratch:?}/splits"
mkdir "$out"
run_inspection python -B -m devtools.compare_cdk2_contact_splits select "$data" "$out/orders.json"
cmp "$out/orders.json" "$study/orders.json"
run_inspection python -B -m devtools.compare_cdk2_contact_splits readback "$data" "$out/results.json" \
    --selection "$out/orders.json" --digest 73c6c58bdc0f0170e5c3c6d76248f5f6ca83587cab71f8d88758c7cd26f7833a
cmp "$out/results.json" "$study/results.json"
run_inspection python -B "$study/verify.py" "$data" "$out" > "$out/verification.txt"
cmp "$out/verification.txt" "$study/verification.txt"
cmp "$out/splits.csv" "$study/splits.csv"
cmp "$out/splits.csv" devguide/evidence/cdk2_contact_splits_20261226.csv
```

Active MolSysMT `942c8483cfcd63ad5dc864c6caf76323359f27c1` and
isolated `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09` produced
identical orders and results. All 194 selected tests passed with
each. See `environment.txt`, `source-checks.txt` and provider logs
for selectors, versions, native hashes and imports. Python was
3.14.10. Editable labels predate the sources and optional beartype
was absent. Heavy checks ran serially on CPU 8, one backend thread,
nice 19, idle I/O, 3 GiB address space, 150/165 CPU seconds, 180
wall seconds and core dumps disabled. Observed pressure averages
and swap use were zero. Full source and installed coverage remain
[pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-contact-splits--2026-12-26).

## Second CDK2 panel results and replay — 2026-12-26

LMMV and dprada maintain this [geometric control](../docs/content/validation/cdk2_inspection_transfer.md)
under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [earlier comparison](#contact-split-results-and-replay--2026-12-26)
motivated a fixed choice between four requested contacts plus one
other pose and taking contacts first. The [test plan](pose_inspection_plan.md#testing-one-reserved-place-on-a-separate-cdk2-panel)
at `c12282ea28491dea9ec81bc26a496e655533c11a` preceded intake.
The [panel](pose_inspection_plan.md#second-cdk2-panel-before-placement--2026-12-26)
at `d956025bdd6b1a34face59ed5cc19b93272d017f` preceded placement.
The [48 paired choices](evidence/cdk2_transfer_choices_20261226.csv)
and [driver](../devtools/compare_cdk2_transfer.py) at
`1a186350b3fb8b438180270ce1678bac4524ae2e` preceded measurement
against the crystal ligands.

### What was held fixed

The [source manifest](../tests/data/cdk2_transfer/sources.tsv) preserves
UTC acquisition times and checksums for 53 [PDB archive files](https://www.rcsb.org/pages/policies)
under CC0, including the rejected cases and reference data for the
identity check. The [intake ledger](../tests/data/cdk2_transfer/intake.tsv)
records 24 candidates, twelve retained and the overlap with the
earlier compounds. Intake inspected mappings and occupancy.
Generation used CCD graphs without crystal ligand coordinates.
The archived reader's private bond lookup includes the triple bond
in LZM. Only LZM was expected to have no donor pairs. Its empty
distance arrays have shape (96, 0). A veto remains distinct from
an accepted pose with no qualifying donor.

The [preparation](../devtools/prepare_l99a_candidate_poses.py) uses
RDKit ETKDGv3 with explicit hydrogens, four conformers, seeds derived
from 20261129 and the InChIKey, 100 embedding iterations and no
pruning. Structure index modulo four selects the conformer. The
PCG64 placement seed is 20261129 with a 1.5 Å offset radius.
MolSysMT writes and reopens H5MSM structures. We check structure
IDs, coordinate digests, heavy atoms, graph identity and donors.
The [placement schemes](pose_inspection_plan.md#cdk2-angle-schedule-before-placement--2026-12-26)
reuse the same 96 structures per compound. Every pose matched the
1HCK ATP ring disk. Each protein contributes 2,366 heavy atoms.
Apply the [same two receptor tests](#cdk2-results-and-replay--2026-12-26)
and [prespecified choices](pose_inspection_plan.md#second-cdk2-choices-before-readback--2026-12-26).
The readback verifies all four orders, both lists and every pose file
before opening crystal references. Transfer the ligand with the
protein fit on Cα positions 70–100. Count heavy-atom RMSD ≤2 Å
using graph symmetries and no ligand fit.

### Paired outcomes

Each row below covers twelve files. Entries give **files covered /
poses recovered**. The [paired table](evidence/cdk2_transfer_20261226.csv)
reports every substitution, structure index, count and best RMSD
by compound and search. Each rule filled 240 places with no missing
calculations. No search gained or lost a file or a close pose.

| Placement | All 96 per file | Primary matches | Contacts first | One reserved | Lists changed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 5 / 14 | 4 / 11 | 3 / 3 | 3 / 3 | 3 |
| Turn | 4 / 15 | 3 / 14 | 2 / 2 | 2 / 2 | 1 |
| Shift | 6 / 16 | 6 / 14 | 3 / 4 | 3 / 4 | 3 |
| Combined | 5 / 17 | 4 / 16 | 2 / 2 | 2 / 2 | 1 |
| Total | 20 / 62 | 17 / 55 | 10 / 11 | 10 / 11 | 8 |

Of the eight changed files, six had no close pose and two already
had one among the first four choices. Neither replacement direction
involved a close pose. The best RMSD changed only for shifted N69
(3.246997 to 3.974016 Å) and combined N20 (6.396633 to 5.868259 Å).
Six compounds had a recovery in at least one search. These are
repeated observations. The earlier gain did not recur and this
sample offers little opportunity to detect one. Related ligands
occur across and within panels. Public scores remain unchanged.

The post-readback breakdown in `misses.txt` uses the complete
contact-first order. Generation missed 28 files, 1HCK removed all
close poses in three others and inspection missed seven with a
recovery available. All seven had at most three qualifying contact
poses. See the [compound counts and ranks](../docs/content/validation/cdk2_inspection_transfer.md#where-did-the-other-38-files-lose-coverage)
and [conformer diagnostic](#cdk2-conformer-results-and-replay--2026-12-26).

### Independent verification and retained evidence

Starting with the saved original structures, `verify.py` checks
the input hashes, mmCIF atom correspondence, aromatic rings,
explicit donors and all placement transformations. It fits the
proteins with SciPy, verifies each disk match, uses nearest-neighbor
trees for 9,216 minima and rebuilds both contact sets, all orders
and both choices. Enumerating one to 24 graph mappings per compound
reproduced all 4,608 RMSDs. Maximum absolute deviations in Å were
9.95 × 10⁻¹⁴ for coordinates, 1.69 × 10⁻¹³ for minima and
1.15 × 10⁻¹³ for RMSDs at an absolute tolerance of 10⁻⁸ Å.
All comparisons use unrounded values.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-transfer-20261226.Pkb6jSRn/SHA256SUMS` (271 files) | `c99a0b3e49716de1022b6e522a22afb14d162bcb4f5c4e2b09a31b60453a2fdd` |
| `intake.py` | `e86ecea9975a55b5943bf60e395f43c7e82867a09ee8c2bf06933cc486c9eb0d` |
| `prepared/orders.json` | `0a94d75f740d4d181831c78c2e3c45359cac07ca1fc9ddd88af991e954d06104` |
| `freeze/plan.json` | `7665b2c5d0158108a93abdf270be8af3cc8ac3266e5428d11da3fa99279b5676` |
| `readback/results.json` | `f014f2e7105b85874fd24238c9f5cae76882222477c3735ee882edbb46735efb` |
| `transfer.csv` | `b728b8108f4a9581bf15ab3252bdf0e49ede039b4a43e84a6454ef326fd1038c` |
| `verify.py` | `60cc4e39135477b3d2d8e2156bdf9d1d474e306a9f4daa50848b9ba12beb881f` |

The archive retains the active run and a full repeat in `pinned/`.
Each stage stores its actual Ackredit `attribution.json`. Preparation
and selection each captured 12 items and 16 uses. Readback captured
one RDKit item and use. `bibliography.py` checks each use against the
saved items and renders BibTeX offline. The separate input manifest
records data provenance. The capture covers only the tracked paths.

The active preparation and selection preceded the driver commit.
After preparation the code restricted the zero-donor allowance to
LZM. The intermediate working copies have no separate source hashes.
The readback and complete repeat use the committed driver. Active
MolSysMT `942c8483cfcd63ad5dc864c6caf76323359f27c1` and isolated
`cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09` produced byte-identical
disk, schedule, diagnostics, preparation orders, all four inspection
orders, plan and results. The earlier four-compound replay also
reproduced its orders, diagnostics, schedule and results. Its
disk file differed only in the editable PHMT version string
(`0.9.0+2.ged27a77` versus `0.9.0+38.gfbbf1a8`). The initial byte
comparison stopped there. The follow-up checked those strings and
equality of every other field before completing the replay.

### Replaying the second panel

Use the checkout root in `MolI_dev@3.14` on Ixtlilton. Check the
available CPU, RAM and pressure first. Confirm the import paths,
native library hashes and versions in `environment.txt`, `editable.env`
and `pinned.env`. The editable labels predate the sources. The
recorded Python was 3.14.10 with RDKit 2026.09.2, Gemmi 0.7.5,
NumPy 2.5.5 and SciPy 1.18.1. Optional beartype was absent.
`source-checks.txt` records the isolated provider setup and test
selectors. Both providers passed all 200 selected tests including
the [six transfer tests](../devtools/tests/scientific/test_cdk2_transfer.py).
The [two separate CSV checks](../devtools/tests/scientific/test_cdk2_transfer_tables.py)
passed without the shared files. Replay from the shared copy
reproduced the intake, results, verification report, paired CSV,
missed ranks and offline bibliography byte for byte. We checked
the 48 cells of the compound table against the CSV and all 192
stage counts and best errors against the readback. The strict
Sphinx HTML build used cached documentation dependencies.
Full source and installed checks
remain [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#second-cdk2-panel--2026-12-26).

The following fast replay uses the archived poses and recomputes
the intake, crystal errors, verification report, paired table,
missed ranks and offline bibliography. Use fresh scratch for each
run and follow the [cleanup workflow](validation_collection.md#run-scratch-and-cleanup).

```bash
set -eu
S=$(mktemp -d /tmp/phmt-cdk2-replay.XXXXXXXX)
export PHMT_DATA_ROOT=/fast_data_2/MolI/pharmacophoremt/local_data
mkdir -p "$S"/{cache,mpl,ipython,jupyter,temp,numba,ruff}
unset PYTHONPATH
export XDG_CACHE_HOME=$S/cache MPLCONFIGDIR=$S/mpl IPYTHONDIR=$S/ipython JUPYTER_RUNTIME_DIR=$S/jupyter TMPDIR=$S/temp NUMBA_CACHE_DIR=$S/numba PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 BLIS_NUM_THREADS=1 RAYON_NUM_THREADS=1 NUMBA_NUM_THREADS=1 RUFF_CACHE_DIR=$S/ruff
run_inspection() { timeout -k 5s 180s taskset -c 8 nice -n 19 ionice -c 3 prlimit --as=3221225472:3221225472 --cpu=150:165 --core=0:0 -- "$@"; }
export MALLOC_ARENA_MAX=2

free -h
cat /proc/pressure/memory
study="$PHMT_DATA_ROOT/phmt-cdk2-transfer-20261226.Pkb6jSRn"
(
    cd "$study"
    echo "c99a0b3e49716de1022b6e522a22afb14d162bcb4f5c4e2b09a31b60453a2fdd  SHA256SUMS" | sha256sum --check
    run_inspection sha256sum --check --quiet SHA256SUMS
)
out="$S/replay"
mkdir "$out"
PYTHONPATH="$PWD" run_inspection python -B "$study/intake.py" "$study" "$out/intake.tsv"
cmp "$out/intake.tsv" tests/data/cdk2_transfer/intake.tsv
cmp "$study/sources.tsv" tests/data/cdk2_transfer/sources.tsv
ln -s "$study/prepared" "$study/freeze" "$out/"
run_inspection python -B -m devtools.compare_cdk2_transfer readback "$study" "$out/readback" \
    --selection "$out/freeze" --digest 7665b2c5d0158108a93abdf270be8af3cc8ac3266e5428d11da3fa99279b5676
cmp "$out/readback/results.json" "$study/readback/results.json"
run_inspection python -B "$study/verify.py" "$study" "$out" > "$out/verification.txt"
cmp "$out/verification.txt" "$study/verification.txt"
cmp "$out/transfer.csv" "$study/transfer.csv"
cmp "$out/transfer.csv" devguide/evidence/cdk2_transfer_20261226.csv
cmp "$study/cdk2_transfer_choices_20261226.csv" devguide/evidence/cdk2_transfer_choices_20261226.csv
run_inspection python -B "$study/misses.py" "$out" > "$out/misses.txt"
cmp "$out/misses.txt" "$study/misses.txt"
run_inspection python -B "$study/bibliography.py" "$study" > "$out/bibliography.txt"
cmp "$out/bibliography.txt" "$study/bibliography.txt"
```

For complete generation replace the `ln -s` line above with the
following commands. The plan includes the digest of the serialized
disk, including the software version. A changed label requires a
separate comparison and run identity. Preserve the frozen digest.

```bash
run_panel() { timeout -k 5s 540s taskset -c 8 nice -n 19 ionice -c 3 prlimit --as=3221225472:3221225472 --cpu=440:475 --core=0:0 -- "$@"; }
run_panel python -B -m devtools.compare_cdk2_transfer prepare "$study" "$out/prepared"
run_panel python -B -m devtools.compare_cdk2_transfer select "$out/prepared" "$out/freeze"
cmp "$out/freeze/plan.json" "$study/freeze/plan.json"
```

All heavy checks ran serially on CPU 8 with one backend thread,
nice 19, idle I/O, 3 GiB address space and core dumps disabled.
Preparation and selection had limits of 440/475 CPU seconds
and 540 wall seconds. Other stages had limits of 150/165 CPU
seconds and 180 wall seconds. Observed pressure averages and
swap use were zero. Performance was outside the comparison.

## CDK2 conformer results and replay — 2026-12-26

LMMV and dprada maintain this [diagnostic](../docs/content/validation/cdk2_inspection_transfer.md#how-close-could-the-starting-conformers-get)
under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [preceding panel](#second-cdk2-panel-results-and-replay--2026-12-26)
supplies all inputs and observed errors. Its results were known.
The [diagnostic plan](pose_inspection_plan.md#can-the-generated-cdk2-conformers-reach-the-reference-geometry)
at `9512c9cd87a2531877e6e521f1372bbe87b9d363` and [conformer identities](pose_inspection_plan.md#conformer-identities-before-the-free-fit--2026-12-26)
and [driver](../devtools/compare_cdk2_conformers.py) at
`e5439a9e277a509acfa9809bde85700dea492470` preceded the free fits.

### How much can a rigid motion improve the error?

All twelve compounds have at least two starting conformers whose
heavy atoms can fit within 2 Å of the crystal under a proper rigid
motion. Internal geometry alone rules out five of 48 conformers
and zero of the 28 files that missed during generation. Of the 43
compatible conformers, 17 produced at least one close placement.
All 62 original close poses are accounted for. No inputs or
calculations failed. Each compound supplied the same conformers
in all four searches. These observations share one target and
include related compounds.

The [48 rows](evidence/cdk2_conformers_20261226.csv) show the
lower bound and the best actual placement and hit count in each
search. The following compounds missed every search. Each pair
of indices refers to the best free fit and best observed pose
respectively. Structure indices count from zero within a file.

| Compound | Conformers within 2 Å under free fitting | Best free fit / best observed RMSD (Å) | Conformer indices, free / observed |
| --- | ---: | ---: | ---: |
| 2A6 | 2 | 1.728320 / 2.512987 | 1 / 2 |
| N20 | 2 | 1.585216 / 3.028497 | 3 / 2 |
| 292 | 3 | 1.365288 / 2.627906 | 0 / 1 |
| LZ9 | 4 | 0.810039 / 2.424398 | 0 / 3 |

For 2A6 and 292, the conformer giving the closest actual pose
cannot reach 2 Å even under free alignment. For LZ9 all four
conformers can reach 1 Å. The free fits use the crystal ligand
and ignore the disk and both proteins. The [disk and protein control](#cdk2-disk-and-protein-at-the-free-fits--2026-12-26)
tests whether those positions meet the original primary checks.
All inspection results, scoring and public APIs remain unchanged.

### Inputs and verification

For every molecule use the 96 initial placements before ring
centering and the original, turned, shifted and combined files.
The 60 H5MSM files, preparation metadata and readback come from
the pinned transfer manifest. Check the manifest and the digest
of each file consumed. Require all structure IDs in order, the
same InChIKey and the same reference coordinates across searches.

MolSysMT `structure.least_rmsd_fit` checks all 5,760 assignments
including hydrogens against the four starting representatives per
compound. RDKit supplies the heavy-atom graph symmetries. Run the
proper rigid fit separately for all 224 conformer and mapping
pairs, with equal weights and translations allowed. Keep every
RMSD and permutation. Compare the minimum for each conformer with
each of its 96 observed errors. No fitted coordinate enters the
original recovery calculation.

The separate verifier reads the original graphs from the oriented
files. It uses SciPy `Rotation.align_vectors` on centered coordinates
with the inverse atom correspondence on the reference. It checks
the rotation determinant, every assignment and mapping, and
recomputes each original error from the saved positions without
ligand alignment. The largest fit disagreement was 5.89 × 10⁻¹⁵ Å
or less. All-atom assignment errors stayed below 8.34 × 10⁻¹⁴ Å.
All 4,608 pose errors met the lower bounds and matched the original
readback to 10⁻⁸ Å absolute tolerance. The verifier also checks
every best structure index, count and unrounded classification.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-conformers-20261226.UzC3Fzb6/SHA256SUMS` (31 files) | `9c13860d35eafcd83ed464e737b9b0b434d07dbc4e758ef3df7a427a3a476538` |
| `editable/results.json` and `pinned/results.json` | `40e79410cc6676ff1ff751b11da5b087b9f3337b7dbef6d39e13eb51c5c459bb` |
| `verify-editable/conformers.csv` and `verify-pinned/conformers.csv` | `7b46c88379932c23e9152960c18ff9cebfd35f8cbe3d0c223e776e698f6074ef` |
| `verify.py` | `cdcab98d9731a11289693aac26521880747c745bc89ebc9dbd26566559d53051` |

### Replaying the conformer diagnostic

Use the [second panel replay](#replaying-the-second-panel) setup in
`MolI_dev@3.14` with the same `study`, fresh scratch `S`, CPU limits
and verified transfer manifest. The retained inputs suffice.
The active replay from shared storage reproduced the raw results,
CSV, report and bibliography byte for byte.

```bash
diagnostic="$PHMT_DATA_ROOT/phmt-cdk2-conformers-20261226.UzC3Fzb6"
(
    cd "$diagnostic"
    echo "9c13860d35eafcd83ed464e737b9b0b434d07dbc4e758ef3df7a427a3a476538  SHA256SUMS" | sha256sum --check
    run_inspection sha256sum --check --quiet SHA256SUMS
)
fit="$S/fit"
run_inspection python -B -m devtools.compare_cdk2_conformers "$study" "$fit"
cmp "$fit/results.json" "$diagnostic/editable/results.json"
run_inspection python -B "$diagnostic/verify.py" "$study" "$fit" "$fit" > "$fit/verification.txt"
for file in conformers.csv verification.txt attribution.bib
do
    cmp "$fit/$file" "$diagnostic/verify-editable/$file"
done
cmp "$fit/conformers.csv" devguide/evidence/cdk2_conformers_20261226.csv
```

Both MolSysMT revisions from the preceding comparison produced
identical results, tables and verification reports. The two
`attribution.json` records each contain two Ackredit items with
one use each for RDKit and MolSysMT. The offline bibliographies
preserve their respective version labels. The actual source and
native library hashes, versions, imports and test selections are in
`environment.txt`, `editable.env`, `pinned.env` and `source-checks.txt`.
Python was 3.14.10. The older editable labels and absence of optional
beartype still apply. The serial checks used CPU 8, one backend
thread, nice 19, idle I/O, 3 GiB address space, limits of 150/165
CPU seconds and 180 wall seconds, and disabled core dumps. Observed
memory pressure averages and swap use were zero. This was a geometry
check without performance or activity endpoints.

All 208 selected tests passed per provider, including [six fit
controls](../devtools/tests/scientific/test_cdk2_conformers.py).
Full source and installed coverage remain [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-conformer-diagnostic--2026-12-26).

## CDK2 disk and protein at the free fits — 2026-12-26

LMMV and dprada maintain this [case](../docs/content/validation/cdk2_inspection_transfer.md#which-free-fits-pass-the-disk-and-protein-checks)
under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [free fits](#cdk2-conformer-results-and-replay--2026-12-26)
and [initial question](pose_inspection_plan.md#checking-the-disk-and-protein-at-the-free-fits)
were available at `ced6d32941ba6b293c75f10c2316a674447f5e3a`.
The [check definitions](pose_inspection_plan.md#fit-checks-before-measuring-the-pocket--2026-12-26),
[driver](../devtools/compare_cdk2_fit_constraints.py) and
[six controls](../devtools/tests/scientific/test_cdk2_fit_constraints.py)
at `a790813d6bf4de38b5ad50f1845998cf9ffc8815` preceded measurement.
This diagnostic uses the crystal ligand after all searches and
the five inspection choices have been scored.

### Where the fits fail

Of the [224 fits](evidence/cdk2_fit_constraints_20261226.csv),
206 reach 2 Å after checking every mapping at the fitted position,
110 also match the disk and 107 clear 1HCK. The latter include
30 conformers in ten compounds. The independent 1HCL test accepts
90 fits across 26 conformers in nine compounds. Every one of
these also clears 1HCK. The [524 ring measurements](evidence/cdk2_fit_rings_20261226.csv)
include rings that failed one or both conditions. All inputs and
checks completed.

All four original misses have a passing 1HCK fit. In those fits
each matching ring is tilted and farther than 1.5 Å from the disk
center. N20 fails the 1HCL clearance at every such fit. DTQ and
LZ5 fail here despite having close, accepted positions in the
original searches. The [parallel ring comparison](pose_inspection_plan.md#can-parallel-rings-reach-the-cutoff)
separates center displacement from sampling under a fixed plane.

### Replaying the fitted positions

Use the same [panel setup](#replaying-the-second-panel) and
[conformer inputs](#replaying-the-conformer-diagnostic) with
fresh scratch `S`. The driver checks the two manifests and each
input used. The independent verifier reconstructs the ligand and
protein references from the archived deposits. It checks inverse
correspondences with SciPy, plane normals from ring coordinates,
native disk decisions and all 448 nearest pairs by spatial tree.
The largest coordinate or distance discrepancy was below
1.43 × 10⁻¹³ Å. The replay from shared storage reproduced the
active results, CSVs, verification report and bibliography exactly.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-fit-constraints-20261226.9G52e6Pi/SHA256SUMS` (32 files) | `e90b9349df45c3ec7ab581613f8c915d05c8025fb0142476af15f31fd4c47e36` |
| `editable/results.json` and `pinned/results.json` | `907b6ce028c0562987a4f9c13f663d0ce6c324a39d76cc1bfab596c8aa4c3df8` |
| `verify-editable/fits.csv` and `verify-pinned/fits.csv` | `5acd84c0d20753accab892dcfcaeb84dc5a58f6138d49e739a18c2df4caf27cc` |
| `verify-editable/rings.csv` and `verify-pinned/rings.csv` | `8b996c351fa3a6983f1952821dd1edc2fb114a0c743d2326f5f2adabf0fe8552` |
| `verify.py` | `6a282741e959a6fa507c693dd4c42e78daa0e56b1abf52672af17b61324398d7` |

```bash
study="$PHMT_DATA_ROOT/phmt-cdk2-transfer-20261226.Pkb6jSRn"
diagnostic="$PHMT_DATA_ROOT/phmt-cdk2-conformers-20261226.UzC3Fzb6"
receipt="$PHMT_DATA_ROOT/phmt-cdk2-fit-constraints-20261226.9G52e6Pi"
(
    cd "$receipt"
    echo "e90b9349df45c3ec7ab581613f8c915d05c8025fb0142476af15f31fd4c47e36  SHA256SUMS" | sha256sum --check
    run_inspection sha256sum --check --quiet SHA256SUMS
)
out="$S/pocket"
run_inspection python -B -m devtools.compare_cdk2_fit_constraints "$study" "$diagnostic" "$out"
cmp "$out/results.json" "$receipt/editable/results.json"
run_inspection python -B "$receipt/verify.py" "$study" "$diagnostic" "$out" "$out" > "$out/verification.txt"
for file in fits.csv rings.csv verification.txt attribution.bib
do
    cmp "$out/$file" "$receipt/verify-editable/$file"
done
cmp "$out/fits.csv" devguide/evidence/cdk2_fit_constraints_20261226.csv
cmp "$out/rings.csv" devguide/evidence/cdk2_fit_rings_20261226.csv
```

Both MolSysMT revisions in the panel setup produced identical
results, tables and reports. Each capture contained eight Ackredit
items and twelve uses. Offline BibTeX preserves the version labels.
The environment was `MolI_dev@3.14`, Python 3.14.10 with the same
older editable labels and no optional beartype. See `environment.txt`,
`editable.env`, `pinned.env` and `source-checks.txt` for revisions,
native library hashes, imports and exact commands. Serial runs used
CPU 8, one backend thread, nice 19, idle I/O, a 3 GiB address space,
150/165 CPU seconds, 180 wall seconds and disabled core dumps.
Observed memory pressure averages and swap use were zero.

All 214 selected tests passed per provider. Full source and
installed checks remain [pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-fitted-positions--2026-12-26).

## CDK2 parallel ring limits — 2026-12-26

LMMV and dprada maintain the [placement diagnostic](../docs/content/validation/cdk2_inspection_transfer.md#does-a-wider-center-limit-help-parallel-rings)
under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [question](pose_inspection_plan.md#can-parallel-rings-reach-the-cutoff)
at `4ca57f225569c219a113a0b50d1b173ee22dcac3` followed the
[free fit checks](#cdk2-disk-and-protein-at-the-free-fits--2026-12-26).
At `d8c205c8857a98b9db71653cb1ff33eca682c867` the plane check
stopped the first run before the scan. See `orientation-guard.log`.
The [driver](../devtools/compare_cdk2_parallel.py) and
[protocol](pose_inspection_plan.md#parallel-ring-checks-before-measurement--2026-12-26)
at `d2c0c9a753dd4e823e252aa6bf4d245fe15c9c73` select the oriented
copy for each compound and verify both digests. All subsequent
calculations completed.

### What the interval establishes

The [96 placements](evidence/cdk2_parallel_20261226.csv) cover
48 starting conformers at each of two radii. The same 33 conformers
in ten compounds can reach 2 Å in both cases. Of the 43 compatible
under free rotation, ten fall outside the parallel family at both
radii. All 17 that reached the cutoff in the original searches
are among the 33. The other 16 admit a close parallel placement
at 1.5 Å but the original searches missed it. These are geometric
counts before checking protein clearance.

Every interval is narrower than 0.006 Å. None straddles the
cutoff. Even at 4 Å the lower bounds for 2A6 and N20 exceed
2.099 and 2.021 Å respectively across all their conformers.
At 1.5 Å the best retained placements for 292 and LZ9 have
RMSDs of 1.922195 and 1.167555 Å. Both pass the disk and both
protein checks. Across all compounds at each radius, 28 of the
33 close positions clear 1HCK and 27 clear 1HCL. The two sets
cover the same nine compounds. Only the minimum-error grid
position per conformer and radius received the clearance test.
DTQ has an accepted original pose despite failing this test at
all six close parallel minima. These results use the reference
and leave scoring and inspection unchanged.

### Independent reconstruction and replay

Use the [panel setup](#replaying-the-second-panel) with fresh
scratch `S` and the [conformer archive](#replaying-the-conformer-diagnostic).
The verifier reads both manifests, the original deposits, graph
symmetries, 224 free fits and the four generated files per compound.
It checks all 4,608 original placements for rigidity, selected
plane direction, offset, error and consistency with both bounds.

At fixed ring, mapping and direction, the centered squared error
and the squared distance of the unconstrained center from the
disk center are each a constant plus one sine and one cosine
of the turn angle. The verifier reconstructs both functions from
four quarter turns, applies the translation constraint at all
3,600 angles and checks each of the 2,096 grid minima and its
index. It reconstructs all 96 winning positions, checks native
assignments against the ring planes and verifies all 192 nearest
pairs by spatial tree. Maximum absolute differences for grid
minima, coordinates and separations were below 1.33 × 10⁻¹³ Å.

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-parallel-20261226.pMX60Cz6/SHA256SUMS` (31 files) | `652e753cec5b20ffcfe17996c27c5d1b1e57f5a42f1d2478e2df6694223d4f55` |
| `editable/results.json` and `pinned/results.json` | `8a10843b08eb4b9a87eaeebed9ba994c888da4a024aae3f17ee2702d59162600` |
| `verify-editable/parallel.csv` and `verify-pinned/parallel.csv` | `8a07fde7da833ddb5c1096d2fde781965cc99dfdb8460b5b27a5f0f70a279685` |
| `verify.py` | `c270064d3b8da4e31e7de5b75a5cd904825f269e8f1f6c0c88d6f825d31ca127` |

```bash
study="$PHMT_DATA_ROOT/phmt-cdk2-transfer-20261226.Pkb6jSRn"
diagnostic="$PHMT_DATA_ROOT/phmt-cdk2-conformers-20261226.UzC3Fzb6"
receipt="$PHMT_DATA_ROOT/phmt-cdk2-parallel-20261226.pMX60Cz6"
(
    cd "$receipt"
    echo "652e753cec5b20ffcfe17996c27c5d1b1e57f5a42f1d2478e2df6694223d4f55  SHA256SUMS" | sha256sum --check
    run_inspection sha256sum --check --quiet SHA256SUMS
)
out="$S/parallel-replay"
run_inspection python -B -m devtools.compare_cdk2_parallel "$study" "$diagnostic" "$out"
cmp "$out/results.json" "$receipt/editable/results.json"
run_inspection python -B "$receipt/verify.py" "$study" "$diagnostic" "$out" "$out" > "$out/verification.txt"
for file in parallel.csv verification.txt attribution.bib
do
    cmp "$out/$file" "$receipt/verify-editable/$file"
done
cmp "$out/parallel.csv" devguide/evidence/cdk2_parallel_20261226.csv
```

The replay from shared storage reproduced the active results,
table, report and bibliography byte for byte. The two MolSysMT
revisions from the panel setup produced identical results, tables
and verification reports. Each Ackredit capture has eight items
and twelve uses. Offline BibTeX preserves the version labels.
See `source-checks.txt`, `environment.txt`, `editable.env` and
`pinned.env` for commands, source revisions, native library hashes
and imports. Python 3.14.10 in `MolI_dev@3.14` used the same
older editable labels and lacked optional beartype. Serial runs
used CPU 8, one backend thread, nice 19, idle I/O, 3 GiB address
space, 150/165 CPU seconds, 180 wall seconds and no core dumps.
Observed pressure averages and swap use were zero.

All 222 selected tests passed per provider, including [eight
controls](../devtools/tests/scientific/test_cdk2_parallel.py).
The [two offline table checks](../devtools/tests/scientific/test_cdk2_constraint_tables.py)
also passed. Full source and installed checks remain
[pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-parallel-ring-limits--2026-12-26).

## CDK2 tilt at 96 placements — 2026-12-26

LMMV and dprada maintain the [tilt comparison](../docs/content/validation/cdk2_inspection_transfer.md#does-tilting-the-ring-help-at-96-placements)
under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [second panel](#second-cdk2-panel-results-and-replay--2026-12-26)
supplied the inputs. The [parallel limits](#cdk2-parallel-ring-limits--2026-12-26)
motivated the [paired design](pose_inspection_plan.md#does-tilt-help-at-96-placements)
at `aa3baf199e89b8eee56b95a65065f5f758d3a3c1`. The earlier results
were known. The [driver](../devtools/compare_cdk2_tilt.py) and
[six controls](../devtools/tests/scientific/test_cdk2_tilt.py) at
`c47cf5dfd84dea8835ebab6c79f59d1cd7b9c96f` preceded generation. Revision
`dd7363d81ca1f36c0b9795ec7b5db6f1d80331ca` fixed the [plan digest and
choices](pose_inspection_plan.md#tilt-choices-before-crystal-readback--2026-12-26)
before crystal readback.

### Inputs and comparisons

Use the 12 original oriented files from the transfer comparison.
Require each to match the prepared file by SHA-256. The original
arm copies these files and their saved screens. Recompute its
contact order and compare with the earlier list for every compound.
The three new files per compound retain the same atom order,
conformer and selected ring per structure index. MolSysMT rotates
the ligand about its selected ring center and translates the entire
ligand to expand offsets. Apply the same rotation at both radii.
Each search uses 96 placements per compound.

Apply the same native ATP disk to each newly placed ligand and
measure heavy-atom clearance and donor distances to Glu81 O in
each protein. Use the original 1.2 Å minimum separation and
inclusive 2.5 to 3.5 Å donor window. Require primary clearance
for inspection. Order primary candidates by shared donor, other
contact, then fallback. Prefer greater minimum distance across
the two proteins within each group. Resolve exact ties by index.

The [selection table](evidence/cdk2_tilt_choices_20261226.csv)
retains all 240 places. All 48 contact rankings, screens,
measurements and exact coordinate digests are in the shared
archive. The readback checks every file before it loads a
reference. It transfers the crystal ligand with the Cα fit
at residues 70 to 100 and measures symmetry-aware heavy-atom
RMSD at the placed coordinates. The inclusive cutoff is 2 Å.

### Recovery and motion limits

All 48 [results](evidence/cdk2_tilt_20261226.csv) completed.
At 1.5 Å the number of compounds with a recovery fell from
five to four before exclusion, four to two after 1HCK and
three to zero in five choices. At 4 Å both orientations
recovered three compounds before and after exclusion and
two in five. Both final lists recovered LZ7 at index 58 and
N69 at index 76. Only the original lists recovered 09K
and LZM. No file had a short list. The [144 comparisons](evidence/cdk2_tilt_changes_20261226.csv)
pair starting indices at each stage for every change in one
factor. Each compound supplies repeated observations.

The [additional diagnostic](pose_inspection_plan.md#additional-translation-diagnostic-before-readback--2026-12-26)
and [translation driver](../devtools/compare_cdk2_tilt_centers.py)
at `ee5affd9e87bdd889b1b51e0d96941c3567c1b4b` preceded readback.
With orientation and ring fixed, optimize only the center
displacement. The [translation bounds](evidence/cdk2_tilt_centers_20261226.csv)
permit 51, 42, 67 and 56 close placements respectively in
original, tilted, wide and wide tilted order. Those positions
span nine, eight, nine and eight compounds. The lower errors
use the reference and omit protein checks. They do not count
toward recovery.

### Verification and attribution

The separate verifier reads the original mmCIF and CCD files.
It obtains the disk normal from the eigenvectors of the ATP ring,
rebuilds the tilt axes by sine and cosine and checks all atoms
with SciPy rotations. It checks the selected ring geometry and
graph identity, both nearest distances by spatial trees, donor
contacts, complete orders and inspection ranks. It independently
aligns proteins and enumerates graph mappings for all 4,608 errors.
For the translation bounds it projects each ideal ring center
onto its allowed ball, translates the entire set of heavy atoms
and recomputes the minimum over all mappings. All absolute errors
for coordinates, minimum distances, RMSDs and translation bounds
were below 2 × 10⁻¹³ Å. All classifications agreed.

The initial readback recorded RDKit alone and the first translation
capture contained no items. Both original stage outputs, drivers
and logs remain in `initial/`. The [attribution correction](pose_inspection_plan.md#attribution-check-after-readback--2026-12-26)
at `9eaf256c5a784cf10fa406836a4771e84a7177d9` records both direct
MolSysMT operations. The four repeated result files matched
the initial bytes. For each provider, Ackredit recorded 11 items
and 15 uses for selection, two items and two uses for readback
and one item with one use for the translation diagnostic. A
fresh reader checked the item links and rendered offline BibTeX.
The deposit identities and acquisition history remain in the
[panel sources](../tests/data/cdk2_transfer/sources.tsv).

The [placement tests](../devtools/tests/scientific/test_cdk2_tilt.py)
and [translation tests](../devtools/tests/scientific/test_cdk2_tilt_centers.py)
ran within the 234 selected tests per provider. All passed, as
did [five separate table checks](../devtools/tests/scientific/test_cdk2_tilt_tables.py)
with each provider. Full source and installed coverage remains
[pending under #9](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-tilt-at-96-placements--2026-12-26).

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-tilt-20261226.qn1eujxB/SHA256SUMS` (188 files) | `9eadc3eec05ad48d8ae2ebaae0d240878cc1c4d26af7e18b69f1e4d53a40335e` |
| `editable/freeze/plan.json` and `pinned/freeze/plan.json` | `fcee306de17915514c2cc733f14ef8cb015583d45ca48d014de8b000af75dc3c` |
| `editable/choices.csv` and `pinned/choices.csv` | `500a2389fab2a9f676bbb6651f775cb960da7341ab916d49ae770107fcbc4b72` |
| `editable/readback/results.json` and `pinned/readback/results.json` | `fc384a6bd89d74188247f19fbeab41a93d0ab4257cf97711e4d6cc20ea53c32f` |
| `editable/centers/results.json` and `pinned/centers/results.json` | `4616b839dff5fb7328ff80838fe597e3eb2d3f7ec64964435d4603ca9d98ad3d` |
| `verify-editable/tilt.csv` and `verify-pinned/tilt.csv` | `4fa44d5ba5b6d4fddb8daa6cbbbb372b73314fca420e051c33274ef2c0766f55` |
| `verify-editable/changes.csv` and `verify-pinned/changes.csv` | `22f68441d2b7b91e5293f9471564a810ebac986302fc382fd5c61e2d75fe538c` |
| `verify-editable/centers.csv` and `verify-pinned/centers.csv` | `aa437db892bd0ba46a2b1776c5602460fe2008989c3fcfe82cb900896c56840c` |
| `choices.py` | `6d7982d78567985336323b9168f0026f065ac4ed90478567ef30093e36affd0e` |
| `verify.py` | `c8189d717e57f6abb6b505268f7d6194f41d33285e46a379d771e7914e638d65` |

### Replaying the tilt comparison

Start with fresh scratch `S`, the thread and resource settings
and the verified transfer archive in the [second panel setup](#replaying-the-second-panel).
Use the checked shared selection to repeat the calculation below.
For full generation, run the longer selection step shown after
this block in a new directory. The original pre-readback route
checks only the transfer manifest and required selection inputs
until both selections are fixed.

```bash
study="$PHMT_DATA_ROOT/phmt-cdk2-transfer-20261226.Pkb6jSRn"
receipt="$PHMT_DATA_ROOT/phmt-cdk2-tilt-20261226.qn1eujxB"
(
    cd "$receipt"
    echo "9eadc3eec05ad48d8ae2ebaae0d240878cc1c4d26af7e18b69f1e4d53a40335e  SHA256SUMS" | sha256sum --check
    run_inspection sha256sum --check --quiet SHA256SUMS
)
out="$S/tilt"
mkdir "$out"
ln -s "$receipt/editable/freeze" "$out/freeze"
run_inspection python -B "$receipt/choices.py" "$study" "$out/freeze" "$out/choices.csv" > "$out/choices.txt"
cmp "$out/choices.csv" devguide/evidence/cdk2_tilt_choices_20261226.csv
cmp "$out/choices.txt" "$receipt/editable/choices.txt"
run_inspection python -B -m devtools.compare_cdk2_tilt readback "$study" "$out/readback" \
    --selection "$out/freeze" --digest fcee306de17915514c2cc733f14ef8cb015583d45ca48d014de8b000af75dc3c
cmp "$out/readback/results.json" "$receipt/editable/readback/results.json"
run_inspection python -B -m devtools.compare_cdk2_tilt_centers "$study" "$out" "$out/centers" \
    --selection-digest fcee306de17915514c2cc733f14ef8cb015583d45ca48d014de8b000af75dc3c \
    --digest fc384a6bd89d74188247f19fbeab41a93d0ab4257cf97711e4d6cc20ea53c32f
cmp "$out/centers/results.json" "$receipt/editable/centers/results.json"
run_inspection python -B "$receipt/verify.py" "$study" "$out" "$out" > "$out/verification.txt"
for file in tilt.csv changes.csv centers.csv centers.bib verification.txt freeze.bib readback.bib
do
    cmp "$out/$file" "$receipt/verify-editable/$file"
done
cmp "$out/tilt.csv" devguide/evidence/cdk2_tilt_20261226.csv
cmp "$out/changes.csv" devguide/evidence/cdk2_tilt_changes_20261226.csv
cmp "$out/centers.csv" devguide/evidence/cdk2_tilt_centers_20261226.csv
```

The following command regenerates the full selection. The
`run_panel` limits are those of the [panel preparation](#replaying-the-second-panel).
Compare the plan and all four ordered ledgers. H5MSM container
bytes can depend on creation metadata. The plan binds the
full-precision coordinates and retains the graph identity.

```bash
run_panel python -B -m devtools.compare_cdk2_tilt select "$study" "$S/regenerated"
cmp "$S/regenerated/plan.json" "$receipt/editable/freeze/plan.json"
for arm in original tilt wide wide_tilt
do
    cmp "$S/regenerated/$arm/orders.json" "$receipt/editable/freeze/$arm/orders.json"
done
```

Use the same `MolI_dev@3.14` setup and MolSysMT revisions as
the [panel replay](#replaying-the-second-panel). Python was
3.14.10. The editable labels predate their source revisions and
optional beartype was absent. See `source-checks.txt` for exact
commands, `environment.txt` for revisions, native hashes and
limits, and `editable.env` and `pinned.env` for import origins.
Both providers produced identical plans, orders, scientific
results, tables and verification reports. Offline bibliographies
preserve each provider's version label.

Serial runs used CPU 8, one backend thread, nice 19, idle I/O,
a 3 GiB address space and disabled core dumps. Selection used
440/475 CPU seconds and 540 wall seconds as limits. The other
checks used 150/165 CPU seconds and 180 wall seconds. Observed
pressure averages and swap use were zero. This comparison did
not measure performance, binding or activity.

The active replay from the shared selection reproduced the
choices, measured errors, bounds, tables, verification report
and three bibliographies byte for byte.

## CDK2 turns at frozen centers — 2026-12-27

LMMV and dprada maintain this [geometric control](../docs/content/validation/cdk2_inspection_transfer.md#can-a-turn-alone-recover-a-missed-pose)
under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [transfer panel](#second-cdk2-panel-results-and-replay--2026-12-26)
provides the prepared structures and the [original deposits](../tests/data/cdk2_transfer/sources.tsv).
The [free fits](#cdk2-conformer-results-and-replay--2026-12-26)
provide graph permutations and lower bounds. Both providers read
the identical set of 48 files from the editable branch of the
[tilt comparison](#cdk2-tilt-at-96-placements--2026-12-26).
We checked all three input manifests and their contents first.
Keep their original run identities and review changes to inputs,
geometry, thresholds or providers under a new run identity.

### Separating two motions

The [turn protocol](pose_inspection_plan.md#turn-comparison-protocol--2026-12-27)
and [driver](../devtools/compare_cdk2_turns.py) at
`86a3f317c10f9db83e13d87673f9fcac260ee140`
preceded this calculation. The crystal coordinates and translation
results were already known. No inspection list changed.

Of 4,608 [starting positions](evidence/cdk2_turns_20261227.csv),
29 were within 2 Å. A turn reached this threshold at 273 indices
and a translation at 216. Before protein checks, only a turn
worked at 212 indices, only a translation at 155, either
independently at 61 and neither at 4,180. All 29 original
recoveries belong to the 61. Only 292 among the four earlier
misses reached the cutoff by turning. Its two qualifying positions
share structure index 86 and conformer index 2.

All [273 turn minima](evidence/cdk2_turn_minima_20261227.csv)
met the disk condition. At 90 positions the assignment used
another ring. The rotation still used the original scheduled ring.
Of the 273, 226 cleared 1HCK, 213 cleared 1HCL and 208 cleared both.
After seeing the vetoes we specified a [separate check](pose_inspection_plan.md#another-angle-after-a-veto--2026-12-27)
and committed the [alternate turn driver](../devtools/compare_cdk2_turn_clearance.py)
at `6e0b4451a3158ae1bf396d3779600e5989962d32` before measuring it.

Of the [65 vetoed minima](evidence/cdk2_turn_clearance_20261227.csv),
36 starting positions admit another angle within 2 Å and clear of
both proteins. The other 29 admit no such angle. No case exhausted
the budget. Across 2,354 evaluated midpoints the largest individual
search used 82. The only added compound within a search was LZ8 at
wide parallel index 4. The new joint count of 244 describes possible
positions with crystal information. The original 1HCK eligibility
and five choices remain frozen. Binding, activity, performance and
the result of changing both center and angle remain unmeasured.

### Independent verification of the turns

`verify.py` rereads the CCD and structure deposits, aligns the
protein cores and derives the ATP disk from the adenine ring.
It reconstructs the graph symmetries, checks the zero angles and
projects each ideal center onto the appropriate ball. For turns,
it projects the heavy-atom coordinates onto a complex plane
perpendicular to the scheduled ring axis. The argument of the
complex correlation gives the optimum for each mapping. It
checks 21,504 mapped minima, verifies the winning turns, rechecks
the disk rings and locates both nearest pairs by spatial trees.
The largest differences in RMSD, coordinates and minimum
separations were below 2.1 × 10⁻¹³ Å.

`verify_clearance.py` checks the 65 alternate outcomes by an
independent calculation. For every mapping and every potentially
blocking pair, the squared error or distance is a constant plus
a cosine and a sine term. The verifier relaxes the inequalities
by 1e-9 Å² for an exclusion check, evaluates the 15,878 roots,
the circle boundary and an interior point in every interval,
and confirms all 29 exclusions. It reconstructs all 36 passing
angles and checks each against the original thresholds, all
4,732 protein atoms, both closest pairs and the disk.
Differences were below 8 × 10⁻¹⁴ Å. Both verifiers met the
1e-8 Å tolerance and agreed exactly on the classifications.

Ackredit retained nine items and 15 uses per calculation per
provider in the corresponding `attribution.json`. These include
the direct MolSysMT plane, rotation and distance calls and the
software and assignment criterion used by the pose evaluator.
Separate readers verified the detached references and rendered
the bibliographies without changing session credit. The original
preparation and alignment attributions remain with their inputs.

### Turn artifacts and checks

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-turn-20261227.cXSn31O4/SHA256SUMS` (62 files) | `eafb03855ba0733426d0b4c42cdb2bbd3751ffaa9dc07d6650e7e73641204af1` |
| `editable/results.json` and `pinned/results.json` | `26ca5245392a108fbbfe415f50584e45467c4fb69a3c28f06ba70513cceb9365` |
| `alternate-editable/results.json` and `alternate-pinned/results.json` | `e29a9b63647900e1bc842f40519b262044ecf93aaa80673c2493f3f2f583bba4` |
| `verify-editable/turns.csv` and `verify-pinned/turns.csv` | `bb383811508d20a265e4327c2c6b411b0032b4dbecbe66c45536d3ed1d3b3f5d` |
| `verify-editable/minima.csv` and `verify-pinned/minima.csv` | `612510b311d1011eb507d7830993007c4f21ae962d1542969e7ef0515ae761d9` |
| `verify-editable/clearance.csv` and `verify-pinned/clearance.csv` | `2533bf50d4a13150345f5f6fa3a54f559c94f12e2f8b481f0ddf8bdaca1290fd` |
| `verify.py` | `42c87c9307483b7c6a2639c457077ca26ce9f75b3272d9f113efb961231e2291` |
| `verify_clearance.py` | `3c79e544f744a74ffc713bb3fe98d8da92e33e45e69103c09391c4ef54740bc7` |

In `MolI_dev@3.14`, Python 3.14.10 imported the checkout.
Editable MolSysMT `942c8483cfcd63ad5dc864c6caf76323359f27c1`
and isolated `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`
produced identical scientific result files, CSVs and verification
reports. The editable labels predate the sources. See
`environment.txt` for source revisions, native hashes and
resource settings, and `editable.env` and `pinned.env` for origins.
The serial checks used CPU 8, one backend thread, nice 19, idle
I/O, a 3 GiB address-space limit and disabled core dumps.
The alternate driver used 440/475 CPU seconds and 540 wall
seconds as limits. The other checks used 150/165 CPU seconds
and 180 wall seconds. Observed memory pressure averages and
swap use were zero.

All 247 selected tests including the [turn controls](../devtools/tests/scientific/test_cdk2_turns.py)
passed per provider, followed by the [five alternate checks](../devtools/tests/scientific/test_cdk2_turn_clearance.py)
and [five offline table checks](../devtools/tests/scientific/test_cdk2_turn_tables.py).
See `source-checks.txt` for the commands and test selectors.
Optional beartype was absent. The existing profile's `pip check`
reported missing `openff-forcefields`, `openff-nagl` and
`openff-nagl-models` for `openff-toolkit` 0.19.1. This control
uses none of those routes. Dependency closure and [full validation](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-turns-at-frozen-centers--2026-12-27)
remain open.

### Replaying the frozen-center turns

Use fresh scratch, the environment, thread limits, `run_inspection`
and `run_panel` from the [second panel setup](#replaying-the-second-panel).
Verify the three input archives as in `source-checks.txt`.
The following editable replay from the shared archive reproduced
both results, all three tables, both reports and both detached
bibliographies byte for byte. For both providers use the complete
`source-checks.txt` with `receipt` set to the checked run directory.
Follow the [cleanup workflow](validation_collection.md#run-scratch-and-cleanup).

```bash
study="$PHMT_DATA_ROOT/phmt-cdk2-transfer-20261226.Pkb6jSRn"
fits="$PHMT_DATA_ROOT/phmt-cdk2-conformers-20261226.UzC3Fzb6"
tilt="$PHMT_DATA_ROOT/phmt-cdk2-tilt-20261226.qn1eujxB"
receipt="$PHMT_DATA_ROOT/phmt-cdk2-turn-20261227.cXSn31O4"
(
    cd "$receipt"
    echo "eafb03855ba0733426d0b4c42cdb2bbd3751ffaa9dc07d6650e7e73641204af1  SHA256SUMS" | sha256sum --check
    run_inspection sha256sum --check --quiet SHA256SUMS
)
out="$S/turns"
mkdir "$out"
run_inspection python -B -m devtools.compare_cdk2_turns "$study" "$fits" "$tilt" "$out/minimum"
cmp "$out/minimum/results.json" "$receipt/editable/results.json"
run_inspection python -B "$receipt/verify.py" "$study" "$fits" "$tilt" "$out/minimum" "$out" > "$out/verification.txt"
run_panel python -B -m devtools.compare_cdk2_turn_clearance "$study" "$fits" "$tilt" \
    "$out/minimum/results.json" "$out/alternate"
cmp "$out/alternate/results.json" "$receipt/alternate-editable/results.json"
run_inspection python -B "$receipt/verify_clearance.py" "$study" "$fits" "$tilt" \
    "$out/minimum" "$out/alternate" "$out" > "$out/alternates.txt"
for name in turns.csv minima.csv clearance.csv verification.txt alternates.txt turns.bib clearance.bib
do
    cmp "$out/$name" "$receipt/verify-editable/$name"
done
cmp "$out/turns.csv" devguide/evidence/cdk2_turns_20261227.csv
cmp "$out/minima.csv" devguide/evidence/cdk2_turn_minima_20261227.csv
cmp "$out/clearance.csv" devguide/evidence/cdk2_turn_clearance_20261227.csv
```

## CDK2 combined motions — 2026-12-27

LMMV and dprada maintain this [study](../docs/content/validation/cdk2_inspection_transfer.md#can-the-sampled-tilts-work-if-we-change-both-the-center-and-the-turn)
under [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
We verified the complete manifests and contents of the
[transfer panel](#second-cdk2-panel-results-and-replay--2026-12-26),
[free fits](#cdk2-conformer-results-and-replay--2026-12-26),
[tilt panel](#cdk2-tilt-at-96-placements--2026-12-26) and
[turns](#cdk2-turns-at-frozen-centers--2026-12-27).
Both providers used the same prepared systems, graph permutations,
48 frozen files and single-motion controls. Keep those runs intact.
Changes to inputs, geometry, thresholds or providers require a
new run identity.

### What changes when the center can move during a turn?

The [protocol](pose_inspection_plan.md#combined-motion-protocol--2026-12-27)
and [driver](../devtools/compare_cdk2_combined.py) at
`495fa7a9027932c7866d1e70f74c09eaa3813b54`
preceded the comparison. We already knew the crystal positions.
For each index we kept the conformer, ring and signed plane
normal, rotated about that normal and projected the ideal
center onto the allowed ball. The [48 summaries](evidence/cdk2_combined_20261227.csv)
keep the same 96 indices per file, including repeated planes.
Each position in this table must reach 2 Å. Protein columns
refer to the fit with the smallest sampled error at that index.

| Center limit and plane | Either motion alone | Require both | Reachable | Clear 1HCK | Clear 1HCL | Clear both | Require both motions and clear both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.5 Å parallel | 147 | 136 | 283 | 249 | 244 | 244 | 120 |
| 1.5 Å tilted | 118 | 132 | 250 | 222 | 204 | 199 | 106 |
| 4 Å parallel | 89 | 317 | 406 | 363 | 336 | 336 | 260 |
| 4 Å tilted | 74 | 284 | 358 | 311 | 272 | 260 | 200 |
| All indices | 428 | 869 | 1,297 | 1,145 | 1,056 | 1,039 | 686 |

The 428 include 273 successes by turning and 216 by translation,
with 61 in common. These 61 include all 29 original recoveries.
A lower bound above 2 Å excludes 3,311 indices. No bracket was
unresolved. The first grid of 3,600 intervals sufficed at 4,603
indices. Three needed 7,200 intervals, one 14,400 and one 57,600.
The extra fixed-center angle won twice. All 4,608 positions
matched the ATP disk. The evaluator assigned a different ring
from the rotation ring at 1,218 indices.

The [best sampled positions](evidence/cdk2_combined_best_20261227.csv)
give these upper bounds on RMSD in Å. The file lower bound
can come from a different index.

| Earlier miss | 1.5 Å parallel | 1.5 Å tilted | 4 Å parallel | 4 Å tilted |
| --- | ---: | ---: | ---: | ---: |
| 2A6 | 2.132 | 1.818 | 2.104 | 1.739 |
| N20 | 2.167 | 1.860 | 2.027 | 1.717 |
| 292 | 1.922 | 1.892 | 1.922 | 1.892 |
| LZ9 | 1.168 | 0.982 | 1.001 | 0.882 |

Even at 4 Å the parallel lower bounds are 2.0997 Å for 2A6
and 2.0218 Å for N20. All [14 close positions for these two
compounds](evidence/cdk2_combined_tilt_20261227.csv) use tilted
planes and pass 1HCK. At both radii, 2A6 uses conformer index 1
at structure indices 5, 13, 65 and 73 and clears 1HCL too.
N20 uses conformer index 3. At 1.5 Å only index 79 is close.
At 4 Å indices 35, 43, 51, 79 and 87 are close. The closest
fit for N20 at each radius fails 1HCL.

### Does another angle work at the new center?

The [overlap table](evidence/cdk2_combined_clearance_20261227.csv)
tracks the previous 244 joint successes. At the selected fits
214 still pass. Counting the other 30 alongside the 1,039 passing
fits gives 1,069 distinct indices across the files. We then
specified a [second calculation](pose_inspection_plan.md#another-turn-at-the-fitted-center--2026-12-27)
at `e7aea5c74cf5b211eb82b39d80399631d94ac276`.
The [driver](../devtools/compare_cdk2_turn_clearance.py) with
`--combined` starts at the new coordinates and changes only the
angle. It tests every close fit that failed either clearance,
including those 30. Both protein checks must pass simultaneously.

| Center limit and plane | Rechecked | Another angle passes | Excluded at this center | Joint total | Joint requiring both motions | Compounds with a joint position |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.5 Å parallel | 39 | 39 | 0 | 283 | 136 | 10 |
| 1.5 Å tilted | 51 | 44 | 7 | 243 | 126 | 12 |
| 4 Å parallel | 70 | 66 | 4 | 402 | 313 | 10 |
| 4 Å tilted | 98 | 77 | 21 | 337 | 264 | 12 |
| All indices | 258 | 226 | 32 | 1,265 | 839 | 12 distinct |

The [alternate angles](evidence/cdk2_combined_alternates_20261227.csv)
include solutions for all 30 earlier successes lost at the new
fits. Count each index once per file. The 32 exclusions concern
only the new centers. Other centers could work. Two files gained
their first joint success relative to the best sampled fits.
All 29 close DTQ indices in the 1.5 Å parallel arm gained
clearance at another angle. In the 1.5 Å tilted arm, N20 at
index 79 went from 1.860301 Å RMSD and 1.134717 Å separation in
1HCL to 1.998690 Å RMSD after a further −8.4375°. Separations
became 1.449093 Å and 1.280041 Å. At 4 Å another −5.625° also
rescued N20 index 35 at 1.796702 Å RMSD.

Both calculations depend on crystal information. The [proposed
schedule comparison](pose_inspection_plan.md#next-test-at-96-placements)
would keep the 96-placement budget and withhold ligand references
during generation and selection. The [design review](pharmacophore_strategy.md)
deferred it in favor of evaluating the existing transfer poses.
The public score, primary eligibility rule and archived five
inspection choices remain unchanged.

### Verification of both searches

The archived `verify.py` rereads the mmCIF and CCD records,
rebuilds the Cα alignments, checks the ordered graph mappings
and aromatic rings and uses covariance eigenvectors for the axes.
It rotates with SciPy and evaluates RMSDs from cross moments,
independently of the four quarter turns in the driver. The
21,504 index and mapping pairs gave 77,810,330 angle trials
including extra controls and refinement levels. The verifier
checks the grid and lower bounds, actual upper bounds, centers,
all atom coordinates and disk assignments. Spatial trees check
both nearest atom pairs. Maximum absolute differences in grid
and lower bounds, coordinates, upper bounds and separations
were below 1.8 × 10⁻¹³ Å. All classifications agreed.

The second driver tested 6,050 angular midpoints. The independent
`verify_clearance.py` uses the [previous angular inequalities](#cdk2-turns-at-frozen-centers--2026-12-27)
at the fitted centers. It considered 61,826 roots, the circle
boundary and intervening intervals, allowing an extra 1e-9 Å²
in the exclusion check. It confirmed the 32 exclusions, with
no unresolved cases. It checked all 226 witnesses at the original
thresholds against every mapping, the ATP disk and all 4,732
protein atoms. Differences in positions, RMSDs and distances
were below 3 × 10⁻¹⁴ Å. Both checks met the 1e-8 Å tolerance.

Ackredit recorded nine items and 15 uses for each calculation
per provider, including the MolSysMT plane, rotation and distance
operations. Both readers rendered the detached bibliographies
without changing session attribution. Original preparation and
alignment credits remain in the input archives.

### Combined motion artifacts and checks

| [Shared artifact](validation_collection.md#shared-validation-data-on-ixtlilton) | SHA-256 |
| --- | --- |
| `phmt-cdk2-combined-20261227.ahko5Cko/SHA256SUMS` (82 files) | `98ffc4cca3af61a5c61faa5f7a19d6f579ef2b0ed25521e7d9fd6109bc7c5800` |
| `editable/results.json` and `pinned/results.json` | `ab77ed149cfbe39eadf67176c6340291ae96ced2ad150e35aaa64ff0c12eb414` |
| `alternate-editable/results.json` and `alternate-pinned/results.json` | `28e75013d6f1012d2db50bb13e21aaa54398131cbae810a3d1ba9d126c57247b` |
| `verify-editable/combined.csv` and `verify-pinned/combined.csv` | `6e379584ddb97e5265691312aced3cc2bd6c9bd5b9d762c1a1c6d3db8c3a4372` |
| `verify-editable/best.csv` and `verify-pinned/best.csv` | `769946e306c3840c22814d67a0be229444c6390211051b3e2af581c2f0aede04` |
| `verify-editable/tilt.csv` and `verify-pinned/tilt.csv` | `b9b28aeddeee55c87743ea40445bdf681a553bb8a2eb7b54762d5807712a9e41` |
| `verify-editable/clearance.csv` and `verify-pinned/clearance.csv` | `e5d53a7ccef8d5333f1cbb6ecea5f89a9fea50026fc0e61ffe9e7a59aae633d4` |
| `verify-editable/alternates.csv` and `verify-pinned/alternates.csv` | `70533cf6a3b41f828c559f232c1b4b081c43fe96ee9d46b33b85cd1f0df79e12` |
| `verify-editable/indices.csv` and `verify-pinned/indices.csv` | `8006b9b7c75c1b509900c4cf8d77a3ea0ec90abba6b1aea1da3f5c48dd5cf03f` |
| `verify.py` | `f9bb57690cac77b32b7aca2e60b3fa354f01327f027971c3aad10f87dda571b1` |
| `verify_clearance.py` | `2775b234199d6b83da03057a334341b39ce4f17ab3ff190961a8f05b3131ea68` |

Python 3.14.10 in `MolI_dev@3.14` imported this checkout.
Editable MolSysMT `942c8483cfcd63ad5dc864c6caf76323359f27c1`
and isolated `cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`
gave byte-identical scientific results, tables and verification
reports. After sharing the code we also reproduced the earlier
turn and alternate results and bibliographies with each provider.
The editable version labels predate the sources. See
`environment.txt`, `editable.env` and `pinned.env` for source
identities, native library digests, limits and import origins.

Serial checks used CPU 8, one thread per backend, nice 19,
idle I/O, 3 GiB of address space and disabled core dumps.
The two scientific drivers had CPU limits of 440/475 seconds
and a 540 second timeout. Other checks used 150/165 CPU seconds
and 180 wall seconds. Recorded pressure averages and swap use
were zero.

Per provider, all 266 selected tests and [seven offline table
checks](../devtools/tests/scientific/test_cdk2_combined_tables.py)
passed. Optional beartype was absent. The existing `pip check`
reported missing `openff-forcefields`, `openff-nagl` and
`openff-nagl-models` for `openff-toolkit` 0.19.1. Neither
calculation uses those dependencies. Dependency closure and
[full source and installed checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#cdk2-combined-motions--2026-12-27)
remain pending.

### Replaying the combined motions

Use fresh scratch and the [second panel environment](#replaying-the-second-panel)
including `run_inspection` and the thread limits. Check the four
input manifests and contents as in `source-checks.txt`. This
replay from the shared results reproduced the six CSV files,
two reports and two bibliographies for the editable provider
byte for byte. For full regeneration with both providers,
run `receipt="$receipt" bash "$receipt/source-checks.txt"`
from the delivery checkout after checking the archive.
Follow the [scratch cleanup workflow](validation_collection.md#run-scratch-and-cleanup).

```bash
study="$PHMT_DATA_ROOT/phmt-cdk2-transfer-20261226.Pkb6jSRn"
fits="$PHMT_DATA_ROOT/phmt-cdk2-conformers-20261226.UzC3Fzb6"
tilt="$PHMT_DATA_ROOT/phmt-cdk2-tilt-20261226.qn1eujxB"
turns="$PHMT_DATA_ROOT/phmt-cdk2-turn-20261227.cXSn31O4"
receipt="$PHMT_DATA_ROOT/phmt-cdk2-combined-20261227.ahko5Cko"
(
    cd "$receipt"
    echo "98ffc4cca3af61a5c61faa5f7a19d6f579ef2b0ed25521e7d9fd6109bc7c5800  SHA256SUMS" | sha256sum --check
    run_inspection sha256sum --check --quiet SHA256SUMS
)
out="$S/replay"
mkdir "$out"
run_inspection python -B "$receipt/verify.py" "$study" "$fits" "$tilt" "$turns" \
    "$receipt/editable" "$out" > "$out/verification.txt"
run_inspection python -B "$receipt/verify_clearance.py" "$study" "$fits" "$tilt" \
    "$receipt/editable" "$receipt/alternate-editable" "$out" > "$out/alternates.txt"
for name in combined.csv best.csv tilt.csv clearance.csv indices.csv alternates.csv \
    verification.txt alternates.txt combined.bib alternates.bib
do
    cmp "$out/$name" "$receipt/verify-editable/$name"
done
cmp "$out/combined.csv" devguide/evidence/cdk2_combined_20261227.csv
cmp "$out/best.csv" devguide/evidence/cdk2_combined_best_20261227.csv
cmp "$out/tilt.csv" devguide/evidence/cdk2_combined_tilt_20261227.csv
cmp "$out/clearance.csv" devguide/evidence/cdk2_combined_clearance_20261227.csv
cmp "$out/alternates.csv" devguide/evidence/cdk2_combined_alternates_20261227.csv
```

## Fixed CDK2 sites — 2026-12-27

The [fixed-site protocol](pose_inspection_plan.md#fixed-cdk2-rules-before-comparison--2026-12-27)
continues [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194),
maintained by LMMV and dprada. The [user case](../docs/content/validation/cdk2_fixed_sites.md)
compares the same five inspection slots in each of 48 files.
This is a retrospective geometric control. It uses the
[transfer panel](#second-cdk2-panel-results-and-replay--2026-12-26),
its sources, screening decisions and archived reference errors. It
uses no new placement, ligand fit, assay labels or docking calculation.

### Fixed inputs and query construction

All 271 original files passed the manifest check.
The [input driver](../devtools/check_cdk2_fixed_inputs.py) verified the
ordered graph in each H5MSM, source key, structure IDs, coordinate digests,
assignment to the four conformers, detector pairs, disk match and exact
protein measurements. Rebuilding every contact group and its separation
order reproduced the 48 pairs of inspection lists. The input replay began on
`88c1cd4` with the new driver in the working tree. Its recorded SHA-256
matches the file committed in `1173710` with the frozen protocol.

The Glu81 direction check uses only the contiguous 1HCK fragment specified
in the protocol. MolSysMT converted the deposited mmCIF. Direct recognition
stopped on incomplete connectivity. Name-for-name template mapping then
stopped on an ARG bond-order conflict. The reviewed NH1/NH2 exchange let
the provider apply its whole-fragment template after aromatic normalization.
The prepared heavy coordinates and atom order were unchanged. O, C and CA
at fragment indices 324, 323 and 322 map to the same archived protein atoms
611, 610 and 609. A single model-2 carbonyl site gave two directions with
status 1. These describe ideal local geometry. Terminal and histidine
states are assumptions of this recognition context. Clearance continues
to use both original protein geometries.

The [selection driver](../devtools/compare_cdk2_fixed_sites.py) at
`62b3368` used `from_receptor_features` with the explicit experimental
carbonyl profile. It saved and reopened each two-site model before
calling `PoseEvaluator` on each eligible structure. The disk remained
essential and the donor optional, each of weight one. Both the 30°
tolerance and zero minimum fit were explicit. Each model preserved its
own assignments and coverage. The study retained every qualifying ring
and both residuals separately from the native assignment.

### Which changes explain the losses?

The [frozen list](evidence/cdk2_fixed_choices_20261227.csv) precedes
[readback](../devtools/read_cdk2_fixed_sites.py) at `9dc7256`.
All 48 files yielded five choices per rule. Of 4,608 structures, 62
were close. Clearance kept 55 in 17 files among 1,372 eligible
structures. The 28 files with no close pose and the three that lost
all close poses at clearance remain in each denominator. The
[file table](evidence/cdk2_fixed_sites_20261227.csv) gives the first
close rank starting at one and every close structure index starting
at zero. A dash denotes no such rank or index, or inapplicable donor
support. There were no missing evaluations.

| From → to | Different sets of five | Files gained | Files lost |
| --- | ---: | --- | --- |
| Contacts → directed | 47 | Turn and combined N5B | Original 09K, LZM and N69, turn LZ7, shift 09K, LZ5 and LZ8, combined N69 |
| Contacts → file | 48 | Turn and combined N5B | Original LZM, shift LZ5 and LZ8, combined N69 |
| File → disk | 0 | None | None |
| Disk → geometry | 48 | None | Original and shifted 09K, turn LZ7 |
| Geometry → position | 25 | Turn LZ7 | Original N69 |
| Position → directed | 21 | None | Turn LZ7 |
| Geometry → directed | 11 | None | Original N69 |

The two N5B gains over contacts were present in file order.
The two shared recoveries were turned and combined LZM. They
came from different structures for the two methods. Direction
alternative 1 accounted for 66 of the 67 positional matches and
all 18 directed matches. Turned LZ7 index 8 and turned N5B indices
8 and 48 were close and matched by position alone. No close pose
matched by direction. The four directed-list recoveries used the
ring fallback. A binary disk alone tied across fifth place in all
48 files, allowing zero to 17 file recoveries. Every other frozen
order had a determined outcome at that cutoff.

The [summaries](evidence/cdk2_fixed_summary_20261227.csv) include
all twelve exclusions of a single compound with its four placements.
The directed rule trails contacts by four to eight files and never
exceeds ring geometry. This retrospective control gives an adverse
answer under the fixed budget. It fails the criterion for testing
this rule on another panel. Keep the original results and public
score. Contact priority, ring error and the two added-site orders
are study choices.

### Independent reconstruction and exact rank failure

The original archive's verifier reproduced its `transfer.csv` and
verification report byte for byte. The maximum absolute difference
over all 4,608 symmetry-aware RMSDs was 1.15 × 10⁻¹³ Å. The new
[verifier](../devtools/verify_cdk2_fixed_sites.py) used direct atom
geometry, a covariance eigenvector for each plane and atan2 for
the unsigned angle. Its strict order check **failed** on the first
two choices in original LZ5. The saved angle for one was about
1.21 × 10⁻⁶ degrees while the other had zero angular error.
The strict command still fails there. `verification.log` records
the first failure and `verification.txt` is empty.

At `360ff90` we recorded a [separate numerical check](pose_inspection_plan.md#numerical-sensitivity-after-readback--2026-12-27)
after seeing the results. The working verifier's SHA-256 was
`ea17e87fa7a0664aa385f439bba2ef1d718d221190dad7c2eccb6316860babf3`.
With `--diagnose-roundoff`, the archived distances and angles
reproduce all 288 orders, ties and outcomes. The independent
calculation agrees on the qualifying rings, donor decisions,
native assignment checks and membership of all 288 sets of five.
Maximum differences were 3.71 × 10⁻¹⁴ Å and 2.10 × 10⁻⁶ degrees.
The [sensitivity table](evidence/cdk2_fixed_sensitivity_20261227.csv)
compares each calculation with the frozen order.

- `independent` changes orders or ties in 13 files. Each of the
  three continuous orders changes in 11 files. In combined LZM
  the first close pose changes from rank 1 to 2 for all three.
- `zero` treats a ring as exactly matched only when its distance
  is at most 1e-8 Å and its angle at most 1e-5 degrees. The two
  calculations then agree exactly on all orders and ties. Compared
  with the frozen choices this changes orders or ties in 16 files.
  Two sets of five change, position for turn and combined N20,
  both without an eligible close pose. The first close rank changes
  from 1 to 2 for turn and combined LZM in the three continuous orders.

All six methods keep their original file and pose counts and
cutoff bounds. Exact order equivalence remains unresolved. Neither
the diagnostic nor a different tie convention replaces the frozen
comparison. A future rank study would need to specify numerical
ties before selection and test them on independent data.

### Retained evidence and environment

Paths are relative to the [shared root](validation_collection.md#shared-validation-data-on-ixtlilton).
Both manifests and their contents passed SHA-256 verification.
The second directory is readable by `moli-users`.

| Record | SHA-256 |
| --- | --- |
| `phmt-cdk2-transfer-20261226.Pkb6jSRn/SHA256SUMS` (271 files) | `c99a0b3e49716de1022b6e522a22afb14d162bcb4f5c4e2b09a31b60453a2fdd` |
| `phmt-cdk2-fixed-20261227.c0VPNsI5/SHA256SUMS` (38 files) | `6cd768d16742c74655032ad25ace97b3758a2459ee6d4da8133bd636cae03bd7` |
| `baseline/inputs.json` | `c62e23696325cdc0d419fefb36be321695b89f9dc6cf37ec551af1b232bde66b` |
| `selection/freeze.json` | `15ce19ed69b77a24420d7e3e93d058e53550346247c8c2f6512bb4077f6944b9` |
| `selection/choices.csv` | `1ad9760c1e782506749d49f5ff3d225c0a1dc54bcf5356d9838d9a98478c1fca` |
| `readback/files.csv` | `48988503f3145a4b1d8eb9baad7914a6db4e182d9001d3fef0e192340dd8cc47` |
| `readback/summary.csv` | `902dc2df359f9841d31d2694708780b3db63b2fa3f2a81dec5980f95313c93e8` |
| `sensitivity.csv` | `21a2b48ee7c90aa4aceb0a57b5824223b24c13a0a186d6ae8591dcdb8e2639da` |

The stage-specific `.source` files identify each producer.
`environment.txt` gives source and extension hashes, import paths,
versions and limits. Use the source revisions because editable labels
predate these checkouts. The single editable MolSysMT revision was
`942c8483cfcd63ad5dc864c6caf76323359f27c1`, with native SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The checkout ran with Python 3.14.10 in `MolI_dev@3.14`, Gemmi 0.7.5,
RDKit 2026.09.2, NumPy 2.5.5 and SciPy 1.18.1. Optional beartype was
absent. The three missing OpenFF dependencies remain recorded in the
[local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fixed-cdk2-sites--2026-12-27).

`baseline/attribution.json` holds 13 items with 17 uses.
`selection/attribution.json` holds 14 items with 31 uses, including
the Meeko templates. The two detached Ackredit payloads had complete
item references and rendered the archived `bibliography.txt` offline.
The [original deposit records](../tests/data/cdk2_transfer/sources.tsv)
retain the experimental inputs separately from software and template
credits. Reference errors and their attribution come from the earlier
panel. The new ordering uses no random sampling.

### Replaying the fixed-site comparison

From this checkout in the recorded environment on Ixtlilton, first
check available memory, pressure and logical CPU 8. The replay uses
one CPU, one thread per backend, nice 19, idle I/O, 6 GiB address
space and disabled core dumps. The selection had 1,100/1,140 s CPU
limits and 1,350 s timeout. Other checks had 600/630 s CPU limits and
720 s timeout. Resource logs describe execution only. Performance was
outside the study.

```bash
receipt=/fast_data_2/MolI/pharmacophoremt/local_data/phmt-cdk2-fixed-20261227.c0VPNsI5
(
    cd "$receipt" || exit 1
    echo "6cd768d16742c74655032ad25ace97b3758a2459ee6d4da8133bd636cae03bd7  SHA256SUMS" | sha256sum -c - &&
        sha256sum --check --quiet SHA256SUMS
) || exit 1
S=$(mktemp -d /tmp/phmt-fixed-replay.XXXXXXXX)
bash "$receipt/source-checks.txt" "$S" readback
```

The tested `readback` route checks the sources and input archive,
repeats the reference join and both independent checks, requires the
known strict failure and compares the outputs, CSVs and bibliography
byte for byte. Its success reports reproduction of the failure.
For a full rerun, use fresh scratch and replace `readback` with `full`.
That route adds the original input and selection commands with both
frozen digest checks. We ran the scientific steps once and repeated
the readback route. The [offline table guards](../devtools/tests/scientific/test_cdk2_fixed_tables.py)
need only Git data. Clean up [run scratch](validation_collection.md#run-scratch-and-cleanup)
after use. Revisit under a distinct identity if inputs, providers,
preparation, geometry, or priorities change.
