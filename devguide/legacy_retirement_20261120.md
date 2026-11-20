# Legacy PHMT clone retirement — 2026-11-20

[Forgejo #35](https://git.uibcdf.org/MolI/pharmacophoremt/issues/35) owns the
retirement following the [initial cleanup](legacy_cleanup_20261120.md) and
[pause checkpoint](pause_and_restart_20261120.md). Liliana explicitly accepts
that `molsyssuite@uibcdf_3.14` will no longer be used for development and that
removing its old PHMT editable target can affect it. She authorizes deleting
reconstructible historical checkouts and accepts keeping the empty old root for
a bash session whose working directory remains there. No process was changed.

## Delivered state

The old clone at `/fast_data/home/liliana/repos@uibcdf/pharmacophoremt` is retired:
its contents and `.git` were removed. **Only the empty root directory remains**,
occupying 4,096 allocated bytes and preserving its inode for the existing terminal.
The remaining 1,827,958,784-byte old tree was reduced by 1,827,954,688 bytes.
The Conda prefix itself was not modified or deleted. Use `MolI_dev@3.14` for
continued development; the old editable registration deliberately has no source.

All 27 reviewed source/source-final/recovery-source checkouts under `/tmp/phmt-*`
were removed. Their parent capsules, original results, native/provider resources,
private wheels and scientific receipts remain. Their original allocated subtree
sizes sum to 10,200,715,264 bytes on **tmpfs**. That is memory/swap-backed filesystem
allocation, not additional physical-disk reclamation; global memory/free-space
changes are not an exclusive measurement of this task.

The [receipt](evidence/legacy_retirement_20261120.json) identifies the exact
removed checkouts/HEADs, custody checks, interruptions and postchecks. All 27
HEADs are ancestors of the already delivered main history and can be restored
from Forgejo. No historical source checkout needs to remain a live dependency.

## Preservation and relocation

The final review accounts for **10,582 Git objects** across the old root and the
27 temporary object stores, including unreachable objects. Four unreferenced
blobs absent from the active store (176,215 bytes total) were archived privately
and imported into a local Git pack with a `.keep` file. No private ref/tag was
published. All 10,582 objects are present after the old stores were removed;
active-root connectivity fsck passes.

Administrative Git metadata for all 28 stores, including refs, reflogs, indexes
and configuration, is archived privately without duplicating object payloads.
The 243 generated version/egg-info files are also archived. All 6,415 generated
build payloads (454,120,719 bytes) matched their snapshot source bodies or exact
Git blob identities before removal. A clean status alone was not used to infer
that ignored content could be discarded. Private archives and object copies are
kept under ignored `build/phmt-legacy-retirement-20261120-iu5v908n/`.

A stronger final dependency walk found 129 absolute aliases in the active build
copies still resolving into the old tree, plus one old guide-workspace alias.
These 130 symlinks now use relative targets in the new workspace. They include
the optional Pharmer SDF plugin and pytest temporary-directory aliases. All 48
missing empty artifact directories were preserved before relocation. Required
regular-file bodies are unchanged; the original copy manifest/scientific receipts
remain original, with the explicit old/new symlink map in the private custody
record. This intentional relocation supersedes literal old link strings for
current use, without requalifying historical scientific results.

## Actual execution and resource receiving

Work stayed serial on CPU 19, one backend thread, nice 19 and idle I/O, with
DATA 512 MiB/process, CPU 120 s/process, an observed 1 GiB own-family RSS stop and a
physical-memory reserve. No Slurm allocation, new cgroup or reservation was
claimed. Exact measured attempts are in the receipt/private resource logs.

The first object audit found the four missing loose blobs and stopped before
removal; those objects were then preserved and the object audit passed.
Two preparation attempts stopped on global swap-in bursts. `/tmp` is tmpfs on
this machine; validating old file bodies can retrieve swapped pages. The final
preparation resumed from per-source checkpoints, limited reads to 4 MiB/s and
compared remaining generated copies directly with their Git blob identities to
avoid a second tmpfs body read. Existing stop thresholds were retained.

The first removal completed 24 source removals and stopped during the
25th on a swap-write burst. The journal preserves that partial result. A separate
continuation removed the three remaining source paths, including the partial
one. All 27 source paths are now absent. Root contents were retired only after
copied-asset custody, dependency relocation and the explicit terminal disposition
were established. The old root directory was retained exactly as agreed.

The generated-index check, all six standard-library reporting tests, entrypoint
links/receipt checks and `git diff --check` pass for this documentary increment.

## Checks and recovery

Postchecks verify 30,742 migrated payload entries: all ordinary bodies retain
their recorded hashes; 129 symlinks use their documented relocated targets, and
other links/types retain their original identity. SDK Git metadata retains its
separate immutable-head/independent-store authority. No payload errors remain.

Cold isolated imports outside the checkout use the active `MolI_dev@3.14` Python
and all three checked PHMT namespaces resolve into the active new clone. Current
Git connectivity and all preserved object IDs pass. Scientific code and frozen
common-guide/policy bytes remain unchanged; no scientific suite or optional
engine benchmark was rerun. The earlier 561-case receipt keeps its original scope.

To recover a historical source, create one owned checkout from the exact HEAD in
the receipt. Rebuild generated payloads, or restore the archived generated
metadata only into that historical checkout when exact old metadata is needed.
The administrative archive is a custody source; do not overwrite active Git
configuration or publish historical private probe tags. Raw loose-object copies
and the protected local pack retain objects that were outside ref history.
Original recorded paths remain evidence, not instructions to recreate the old
workspace automatically. Retained parent capsules/providers have their own
review/ownership records. Review preservation resources on 2026-11-29; do not
remove automatically while paused.

The new clone is authoritative. Private build/data/archive resources remain
local/ignored; Forgejo receives versioned code, guidance and sanitized receipts.
Scientific development remains paused. On explicit resumption, continue
`from_aligned_ligand_cliques`, then `from_rigid_ligands`, through new Forgejo
issues linked to historical #6. GitHub remains separately prohibited; broader
qualification/recovery/publication gates and stopped work retain their owners.
