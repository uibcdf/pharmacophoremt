# Pause and restart checkpoint — 2027-01-02

Liliana paused PharmacophoreMT on 2027-01-02. The last scientific
increment is [the matched FKBP torsional benchmark](archive/fkbp_torsional_study.md)
at `a79d66e7faf8900a7f03d61e6a273210b57eb09a`. The pause
delivery contains documentation and verification. Start from
[the current checkpoint](checkpoint.md) on explicit resumption.

## Work ready to resume

| Track | Verified position at the pause | First action after resumption |
| --- | --- | --- |
| Flexible receptor nominations | The four-angle direct and modal arms each recover 2/8 known openings at 0.05 nm, with different FKBP25 windows. No recovered window also matches the three-donor class at that radius. Every arm alerts in all 16 no-opening windows. [Evidence](archive/fkbp_torsional_study.md) · [Cookbook](../docs/content/cookbook/fkbp_torsional_study.ipynb) | Obtain independently generated, mapped apo FKBP12/FKBP25 trajectories at the required cadence. Lock the parents, receiver and same-budget comparisons before receiving future frames. [#226](pending_proposals/fkbp_elastic_nomination_replication.md) |
| Pharmacophore microstates and kinetics | The FKBP trials support an empirical network of pharmacophore observations. Lag and memory checks leave the current MSM and metastability claims unqualified. [Plan](dynamics_and_msm.md) · [Trajectory evidence](archive/pharmacophore_state_trajectory.md) | Keep raw geometry and time axes. Use fresh trajectories for lag, memory and basin reproducibility tests before deriving any screening weights. |
| Water-mediated ligand design | The timed galectin comparison distinguishes water location from a connected donor/acceptor route. The FKBP51 structures retain different water paths after scaffold extension. [Plan](hydration_design_plan.md) · [FKBP51 comparison](archive/fkbp51_methyl_water.md) | Resolve the 7APQ A/7APW chemical states, hydrogens, ligand parameters and solvent inputs before the paired simulations. Retain galectin as an explicit bridge control. [Paired starts](pending_proposals/fkbp51_starting_waters.md) |
| Receptor screening and BindingMT | The real paired pose handoff gives 5/9 recoveries for each policy. The search delivery contains no later-only recovery in that panel. BindingMT owns docking and pose generation. [Pose study](pending_proposals/fixed_pose_panel.md) | Receive a panel with both later-only and first-pose recoveries for a selector test. Use a separate independent active/inactive panel and equal-budget rules for enrichment. [Assay plan](pending_proposals/paired_ensemble_screening.md) |
| MolSysViewer and first-use workflows | The [development feedback](https://git.uibcdf.org/MolI/pharmacophoremt/issues/227) records plugin discovery timings and a runnable baseline. The guided public task still needs first-time participant evidence. [Participant study](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session) | If independent FKBP inputs are still unavailable, the add-on discovery measurement is executable separately. Check total time through first use and disposal of the PharmacophoreMT panel. |

## Branch, evidence and outstanding gates

Use the internal Forgejo `origin/main` in
`/fast_data/home/liliana/repos@MolI/pharmacophoremt`. At entry,
`main` and the nine local version tags matched Forgejo by direct
readback. The historical legacy and private recovery pointers
refer to commits already reachable from `main`. They remain
Git metadata in the clone. The earlier [November 20 handoff](pause_and_restart_20261120.md)
preserves their historical role.

The torsional study independently checked 3,528 primary
coordinate entries and 576 supplemental structures, passed
164 selected scientific tests and executed the cookbook. The
strict documentation build checked 154 HTML pages and 18,043
local references and images. The full source, installed,
remote CI and publication gates remain open.
[Forgejo #41](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41) ·
[Local evidence and recovery routes](pending_bugs/full_ci_routes_and_skipped_push_recovery.md).
The GitHub suspension and release state remain in force.

## Shared material and clone-local files

The canonical data root is
`/fast_data_2/MolI/pharmacophoremt/local_data/`. The
[validation workflow](validation_collection.md#shared-validation-data-on-ixtlilton)
describes the shared permissions and evidence layout.
The recent torsional, elastic, receptor-only and target-guided
runs retain their original directories and SHA-256 manifests.
Open them from the shared root using their owning run records.
The pause readback reverified five recent FKBP run manifests
and all 1,069 files they list.

The pause run uses `phmt-pause-20270102.rMhIJjFN/` relative
to that root. The checkout's older ignored workspaces,
regenerable caches and generated editable metadata are retained
under the owner-only `private/` directory. Browser state and
historical snapshots in that copy retain private access. The
copy preserves 32,577 regular files and 176 symlinks across
28 checkout paths. The `checkout-local-summary.json` receipt
records the counts and digests. The SHA-256 of
`private/checkout-local.tar` is
`224ca381bfeb9f7f767c3875c17d4323ba1c793216390ff08db02d6b7a176933`.
Use `private/checkout-local-manifest.json` for per-file
checksums and original paths. For recovery, create a new
owner-only directory, verify the archive digest and extract
there so the original tree can be inspected before restoring
individual files. The
final shared `closeout.json` records the exact delivered
revision independently of the commit that contains this page.
The capsule is owned by Liliana. Review it at explicit resumption
before discarding obsolete caches or restoring historical
workspaces.

## On explicit resumption

1. Read this page, the current checkpoint, and the owning
   record for the first selected workstream. Verify the Forgejo
   fetch/push endpoint, working tree and exact remote head.
2. Use the existing `MolI_dev@3.14` interpreter. Restore the
   generated version file for the checkout with
   `python -m versioningit --write .`, then verify the
   interpreter and editable import origin. If the editable
   distribution needs regeneration, use
   `python -m pip install --no-deps --no-build-isolation --no-index -e .`
   from that environment. These operations generate checkout-local
   metadata again. The two commands were exercised at the
   incoming scientific revision in a disposable source clone
   with an isolated installation target. That check built
   version `0.9.0+169.ga79d66e` and imported it from the
   disposable clone using the intended Python 3.14 interpreter.
3. Open retained data directly in `local_data/` and check
   its owning receipts. Fresh MD intake under #226 is the
   next scientific gate. Keep the proposer separate from the
   first disclosure of the independent outcomes.
4. Use one-thread resource limits and owned scratch for local
   verification. Keep the marked pause in this checkpoint until
   explicitly returning to development.
