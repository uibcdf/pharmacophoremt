# Legacy-clone artifact cleanup — 2026-11-20

> Later 2026-11-20 retirement: the [old clone contents and 27 temporary source
> checkouts were subsequently retired](legacy_retirement_20261120.md), with an
> empty cwd directory retained by agreement. Earlier receiving observations below
> keep their original identities; use the current checkpoint for live paths.


Liliana explicitly authorized removing dispensable material from
`/fast_data/home/liliana/repos@uibcdf/pharmacophoremt` after reviewing the
candidates. [Forgejo #34](https://git.uibcdf.org/MolI/pharmacophoremt/issues/34)
owns this bounded cleanup after the [Forgejo transition](forgejo_transition_20261119.md).
GitHub remains unavailable and was not contacted.

## Actual removal and preserved state

The [receipt](evidence/legacy_cleanup_20261120.json) lists every removed directory
and the exact source commit needed to reconstruct each historical checkout.

| Removed class | Directories |
| --- | ---: |
| Clean historical source checkouts, with HEAD/ref objects retained | 30 |
| Generated HTML and doctrees | 72 |
| Python, pytest and Ruff caches | 34 |

All **136 allowlisted directories** were removed. Allocated size reported by
`du -x -s -B1` fell from **13,171,417,088 to 1,827,958,784 bytes**, a reduction of
**11,343,458,304 bytes** (11.34 GB). Whole-filesystem free-space observations are
recorded separately; other work can change them and they are not an exclusive
measurement of this cleanup.

The old root checkout and `.git` remain at 998467e1aefcbab53f84c2a332c83b2c5faf49cc,
clean, with a successful connectivity fsck and unchanged canonical tags. All 30,820
previously migrated private development entries are still present at their
original old-tree paths/sizes. SDKs, wheels, raw sources, original receipts and
provider resources were retained. Only regenerable cache directories inside
those resources were removed. The old Conda prefix was not modified; it still
registers the old checkout. This is not decommissioning that environment.

Cold imports in an isolated interpreter outside the checkout verify all three
checked PHMT namespaces from the active `repos@MolI/pharmacophoremt` root in
`MolI_dev@3.14`. No scientific suite was rerun: the earlier 561-case receiving
retains its own producer/context and does not become new cleanup evidence.
The API inventory's next increment remains `from_aligned_ligand_cliques`.

## Revalidation and preservation before removal

Each source checkout was clean, its exact HEAD was present in the new repository,
and its secondary refs were inspected. This stronger review found one additional
annotated tag object, c4f73ee1a92b086d51a2f453abd8922d5598d647, from a private
0.5.0 version probe targeting 2bff5dcf454bc5230f473237a49939215a60aab2. Its target
was already preserved. The raw tag payload was archived privately and its exact
object retained locally under
`refs/retained/phmt-legacy-cleanup-20261120/private-version-probe-0.5.0`.
The canonical 0.5.0 tag was not changed; this private probe is not published.

Ignored files inside the source checkouts were reviewed separately: 6,289
`build/lib` payloads totaling 499,944,750 bytes matched their own checked-out source
by SHA-256. The 270 generated version/egg-info files were archived privately with
an archive digest before deletion. No unique ignored source payload was discarded
on the assumption that a clean Git status covered ignored files.

A host snapshot inspected 45 same-operator processes' working directories, open
file paths and mappings, plus retained old/new Git alternates/worktree pointers.
It found no use of the candidates. No unrelated process was stopped or changed.
Other users' processes were outside this snapshot; it is not a reservation.
Each target was checked against tracked root paths, confined to its reviewed
class and original device, and fingerprinted before deletion. Removal used
Python's descriptor-based symlink-resistant `rmtree` on the explicit allowlist;
no whole-build or whole-clone deletion was requested.

Keep the original read-only missing-ref failure and initial plan's cache-directory
assertion failure in the private capsule. Both preceded deletion. Ruff's local
`.gitignore` ignores cache contents without making `git check-ignore` accept the
cache directory itself. A separate final plan validated that cache whitelist and
tracked-path exclusion. All 136 actual deletions and postchecks completed normally.

The generated-index check, all six standard-library reporting tests, entrypoint
links, receipt counts and `git diff --check` pass. These are documentation and
continuity checks, not new scientific qualification.

## Resources and receipts

The task used serial work on CPU 19, nice 19, idle I/O and one backend thread,
DATA 512 MiB/process and CPU 120 s/process, with observed own-family RSS/memory/swap
stop controls and a 1200 s wall bound. There was no Slurm allocation, new cgroup
or resource reservation. The receipt records measured attempts and limits.
Only the old tree was mutated by the reviewed deletion operation; the active
project receives this documentary checkpoint and private preservation resources.

Private manifests, copy hashes, raw private tag, archived generated metadata,
deletion journal and resource logs are retained in
`/tmp/phmt-legacy-cleanup-20261120-mhxf0mnl` with a continuity backup under ignored
`build/phmt-legacy-cleanup-20261120-mhxf0mnl/`. Review on 2026-11-29 does not trigger
automatic deletion. Preserve the separately owned original migration receipts.

## Recovery and remaining work

Recreate an owned standalone checkout from the active repository at the exact HEAD
listed in the receipt. Do not reset the active working tree or recreate every
historical checkout automatically. Build payloads and HTML/doctrees are generated
again from their recorded sources under fresh resource controls. If exact old
version metadata is needed, restore the archived metadata only into that owned
historical checkout. The raw private tag can reconstruct its exact tag object;
apply it only inside the owned historical checkout, never over the canonical tag.

Root/source code, shared environments, SDKs and scientific evidence remain.
Any further retirement of legacy providers/environment paths needs its own
reference review. Broader source/installed/public/platform and scientific gates,
GitHub recovery, publisher/native/data pauses and stopped benchmarks are unchanged.
No new tag, package publication, remote CI or scientific implementation follows.
