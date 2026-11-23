# Pause and restart checkpoint — 2026-11-20

> Liliana resumed development on 2026-11-23. The [current checkpoint](checkpoint.md)
> records the live state and next API work.

Liliana explicitly requested a pause after Forgejo migration and legacy cleanup,
with the four continuity questions below checked before stopping. Complete this
handoff's documentary delivery, then do not start implementation, scientific
suites, benchmarks, provider/environment changes or automated recovery/polling
until she explicitly resumes work. A retention date does not resume work.

Internal development resumes through Forgejo when authorized. GitHub interaction
remains separately prohibited, including read-only probes, CI and recovery posts;
resuming PHMT work does not itself lift that restriction. The earlier
[2026-11-15 handoff](pause_and_restart_20261115.md) remains historical.

## Later authorized retirement, same pause

Liliana subsequently accepted that the old Conda environment is no longer for
development and that its PHMT editable target may be retired. The
[final retirement](legacy_retirement_20261120.md) removed the old clone contents
and 27 reconstructible temporary source checkouts. Its old root is now only an
empty terminal cwd placeholder. The scientific pause remains in force; current
retirement custody/recovery takes precedence over earlier old-path instructions.

## Answers at this pause

| Question | Verified state |
| --- | --- |
| Is the devguide a usable checkpoint? | Current state, migration/cleanup receipts, active environment, deferred gates and exact next API increment are linked from the checkpoint and this handoff. |
| Are the old-clone files needed to continue present here? | All 30,820 selected entries are accounted for in the new clone: payload bytes/links/types are checked, and SDK Git metadata has its independent-store checks. The 8 stale generated root metadata files are archived privately. The old tree has no newly unaccounted non-cache payloads. |
| Is the dispensable material gone? | The initial 136-directory cleanup and subsequent 27-checkout retirement are complete. The old clone contents/.git are gone; only a 4 KiB empty terminal directory remains by explicit agreement. |
| Is everything delivered and the active clone clean? | The final documentary commit must be confirmed by independent Forgejo main readback and empty Git status before stopping. Private/build assets and the private version-probe ref are retained locally; they are not part of that Git delivery. |

The [pause audit](evidence/pause_checkpoint_20261120.json),
[migration receipt](evidence/forgejo_transition_20261119.json) and
[cleanup receipt](evidence/legacy_cleanup_20261120.json) keep measured scope and
original evidence separate. [Forgejo #33](https://git.uibcdf.org/MolI/pharmacophoremt/issues/33)
and [#34](https://git.uibcdf.org/MolI/pharmacophoremt/issues/34) are the owning
migration/cleanup records. Their final closeout records carry exact delivered
heads rather than a self-referential hash in this handoff.

## Identities and environment

| Item | State |
| --- | --- |
| Active clone | `/fast_data/home/liliana/repos@MolI/pharmacophoremt` |
| Origin | `ssh://git@192.168.0.100:2222/MolI/pharmacophoremt.git` |
| Completed migration checkpoint | 2648aa2affa3b4e6beee25bbcfa307b46578324b |
| Completed cleanup checkpoint / entry main | 2e27e18170472be31ce769209eeb707236fe6837 |
| Retired old root | `/fast_data/home/liliana/repos@uibcdf/pharmacophoremt`; empty cwd placeholder, source/history retained in the active clone and private archives |
| Active interpreter | `/fast_data/home/liliana/miniconda3/envs/MolI_dev@3.14/bin/python`, Python 3.14.10 |
| Installed editable version metadata | 0.6.0+43.gdbabe6d; this is not an exact-current-head installed-artifact qualification |

The current environment imports the checked PHMT namespaces from the new root,
including in an isolated interpreter outside the checkout. The old Conda prefix
was not modified; its stale PHMT registration now points to an empty directory,
as explicitly accepted. It is no longer a development environment. Select the
active interpreter explicitly if an execution shell inherits that old prefix.

The current scoped scientific receiving remains **561 distinct source cases**
(131/216/189/25), received during migration in `MolI_dev@3.14`. This pause audit
rechecks file custody/import origins; it does not rerun those scientific cases or
clear full later-head source/installed/public/provider/platform/biological gates.
The immutable 0.6.0 tag and earlier receipts retain their original qualification.

## Local resources and limits of the backup

Copied SDKs are independent of legacy object-store alternates. Raw private
inputs, original wheel backups, providers, tooling and original receipts remain
under ignored `build/`. The migration and cleanup capsules each have hash-verified
local continuity archives there. The private version-probe tag and generated
metadata have separate private copies. See the owning records for exact paths
and historical-checkout reconstruction; the public canonical 0.5.0 tag is unchanged.

These assets are intentionally outside Git. A fresh Forgejo clone alone does not
restore the complete local development workspace, installed Conda dependencies or
private scientific material. This current clone holds those copied assets and
local backups; no remote private-data backup is claimed. Original historical
controlled-provider overlays and parent evidence capsules in `/tmp` remain separate
retained resources. The 27 PHMT source checkouts were removed with exact HEADs and
metadata recorded for reconstruction; their old paths are not live dependencies. Active new-environment receiving
does not require those old overlays. Rebuild old contexts from their recorded
pins/native requirements if their retained resources are later unavailable.

Review retained resources on 2026-11-29; do not delete automatically while paused.
The old root contains no code or Git repository after the authorized retirement.
Its empty directory preserves an existing terminal cwd. Current project data and
SDKs are held in the active clone; the historical Conda prefix remains outside
the project and was not removed.

## On explicit resumption

1. Read root instructions, the synchronized guide, MolI-git's routing guide,
   the current checkpoint and this handoff. Preserve current human work.
2. Inspect local Git status, actual origin and Python/import paths. Use Forgejo
   for any authorized remote synchronization; keep GitHub untouched.
3. Read the [bounded API inventory](consensus_argument_controls.md). Open a new
   native Forgejo issue for **`from_aligned_ligand_cliques`**, followed by
   **`from_rigid_ligands`**. Historical GitHub #6 remains partial and retains its
   original identity. No new scientific implementation has started in this pause.
4. Before expensive work, inspect current scheduler/capacity/pressure and apply
   conservative serial limits. Old CPU 19/budgets were observations, not reserved
   resources. Do not resume stopped #148/#165 benchmarks or publisher/shared-
   prefix/native/data work by implication.

The mature pre-1.0 staircase, broader [roadmap](roadmap.md), immutable 0.6.0 source
milestone and deferred historical #9/#10/#23/#238/#239 recovery retain their
owners and scope. The final pause commit uses `[skip ci]`; no remote CI, release,
new tag, wheel build or public publication is part of this handoff.
