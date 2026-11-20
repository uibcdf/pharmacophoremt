# Forgejo development transition — 2026-11-19

> Later 2026-11-20 retirement: the [old clone contents and 27 temporary source
> checkouts were subsequently retired](legacy_retirement_20261120.md), with an
> empty cwd directory retained by agreement. Earlier receiving observations below
> keep their original identities; use the current checkpoint for live paths.


> Later change, 2026-11-20: [authorized legacy cleanup](legacy_cleanup_20261120.md)
> removed the reconstructible historical source checkouts, generated documentation
> and caches. The receiving observations below describe 2026-11-19; original
> receipt identities are preserved, with recovery paths in the cleanup record.

Owner: Liliana; [Forgejo #33](https://git.uibcdf.org/MolI/pharmacophoremt/issues/33).
The explicit migration request resumes local/Forgejo development. GitHub remains
unavailable and must not be contacted, including read-only probes. Follow
[MolI-git's canonical operations guide](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/MOLI_GIT_GUIDE.md),
the root instructions and [issue mapping](ISSUE_TRACKING.md). Preserve historical
GitHub identities; native Forgejo issues use full URLs. No PR is required for the
authorized direct delivery. Routine commits carry `[skip ci]`.

## History received

| Identity | Exact observed value |
| --- | --- |
| Read-only legacy clone | `/fast_data/home/liliana/repos@uibcdf/pharmacophoremt` |
| New development clone | `/fast_data/home/liliana/repos@MolI/pharmacophoremt` |
| Common ancestor / last cached GitHub receiving | f1f283e5a947d5db51b3e2f0a566567ede20512c |
| Unpublished legacy recovery | ea46c9537db7bd4194e6791dafa89aef013ed54c |
| Unpublished legacy pause checkpoint | 998467e1aefcbab53f84c2a332c83b2c5faf49cc |
| Forgejo-only common guide | 79fc8532dbe4c53d90ae27b9c9ec873eb7af589a |
| Forgejo-only issue mapping / entry origin/main | dbabe6d60d8052f2fcd5df8eb66cba94920831a5 |
| Merge retaining both parents | b6fa652959fd84f621b5b875fec03045f89584d8 |
| Authorized origin | `ssh://git@192.168.0.100:2222/MolI/pharmacophoremt.git` |

Only Forgejo was fetched over the network. Legacy commits were received by a
filesystem fetch into `refs/remotes/legacy-local/main`; the legacy checkout,
its remote and generated files were not modified. Both entry heads are ancestors
of the merge. The sole conflict was the devguide introduction: both issue-mapping
and historical pause links were retained, with the new explicit authority stated.
The newer synchronized guide and import mapping were preserved.

Tags 0.1.0 through 0.6.0 have identical object IDs in both clones. No tag was
changed. In particular 0.6.0 remains annotated object 529fb2d01383513d7a21b105b76f51b288acf9fa,
target 327dcbb1a35bb22bb8e8071c16514c7d1301ce47. No GitHub observation is inferred
from matching local cached history.

## Ignored development assets

The private task capsule is `/tmp/phmt-forgejo-transition-20261119-mq61jwfh`.
It contains the preflight, complete untracked inventory, selection manifests,
copy/verification scripts, logs and resource observations. These resources and
copied `build/` material remain ignored; private inputs/binaries are not committed.
A private continuity backup also lives under ignored
`build/phmt-forgejo-transition-20261119-mq61jwfh/` (capsule archive and
separate archived legacy metadata). The aggregate receipt identifies its digest.
Review retention on 2026-11-29; review is not automatic deletion.

The legacy inventory contains 127,551 ignored/untracked entries, 12,155,583,973 bytes.
The selected set is 30,820 entries / 1,087,345,002bytes, including SDKs, native
support, exact private wheel backups, build-only tooling, public-provider overlays,
private scientific source attachments and original logs/receipts. Existing target
files were protected with `--ignore-existing`; the entry selection had no target
collisions. Root `.git` was not copied. Symlinks were preserved as symlinks.

Excluded 30 clean historical `build/*/source` clones represent 73,648 files /
10,228,418,023 bytes. Each exact commit is already in the destination object DB,
so reconstruct them as detached checkouts if a historical experiment needs one.
Two unqualified source directories remain selected. Generated HTML/doctrees/
harness trees account for 22,750 files / 837,219,031bytes; caches and bytecode are
also excluded. All excluded material remains intact in the legacy clone.

Eight non-cache generated metadata files outside `build/` are historical only.
In particular the legacy `_version.py` says 0.5.0+7.g35559b3; it must not overwrite
the destination's editable metadata. Preserve a private archival copy, not an
active installation. Relocation does not rewrite historical absolute paths or
claims inside original receipts. Use a new bootstrap for active paths.

### Resource controls and copy verification

No Slurm allocation or new resource reservation was acquired. The task uses one
allowed logical CPU 19, nice 19, idle I/O, one backend thread, serial children,
rsync 4 MiB/s maximum, DATA 512 MiB/process and CPU 120 s/process. The supervisor has a
1 GiB observed own-family RSS stop, a 1.5 GiB envelope above a 20% physical-memory
reserve, memory PSI/swap stop conditions and wall 1200 s. There is no aggregate
cgroup or address-space cap; limits are not a machine reservation. Shared I/O
pressure is high, so no benchmark or heavy test overlaps the copy.

The first copy remained active across a user turn interruption. An initial
interruption suspicion was disproved by host process inspection: sandbox `/proc`
only exposed the isolated command namespace. A proposed resume did not start a
second copy because the task lock was held. Preserve that correction with the
original attempt. It completed normally (671 s), with exit 0 and no supervisor
interruption. The serial integrity check (249 s) verified all 30,820 entries:
SHA-256 for 30,667 regular files, identical targets for 151 symlinks and type/mode
for two deliberate FIFO test fixtures. No hard links to legacy assets were used.
Ten dangling symlinks in the historical optional Pharmer build were already
dangling in the legacy clone; no new broken link was introduced or repaired.

After byte verification, the three copied SDKs were dissociated from legacy Git
alternates by packing their borrowed objects locally. Each retains exact SDK
1c248b67d1daea256ed7c7f6172c6addb3f0b08f, clean devtools and a successful
connectivity fsck without alternates. This is a deliberate post-copy change to
ignored SDK metadata, not a rewrite of historical evidence.

All eight stale generated metadata files are independently hash-verified under
the private backup's `legacy-generated/` directory. Active target metadata was
protected. The retained original private wheel remains 4,590,780 bytes, SHA-256
`bda64876243e64be415bdaa55fc8a4175cacf6568240906d04986ea505ddede5`.

## Development contexts

Liliana explicitly selected the existing `MolI_dev@3.14` environment. Use its
interpreter for development and checks:

```bash
/fast_data/home/liliana/miniconda3/envs/MolI_dev@3.14/bin/python -c \
 'import pharmacophoremt; print(pharmacophoremt.__file__)'
```

Its PHMT finder points to `repos@MolI/pharmacophoremt`; the shell's default
`molsyssuite@uibcdf_3.14` Python still registers the legacy checkout. Do not use
that default import as new-root evidence or reinstall the paused shared prefix.
The new environment currently records PHMT 0.6.0+43.gdbabe6d with current sibling
editables. This generated version is not the merge or the original private wheel.
Ordinary source edits do not require an editable reinstall; exact-head installed
metadata and distribution qualification remain separate work.

Historical controlled-source overlays remain at their original retained `/tmp`
locations; a relocated bootstrap/test launcher is prepared in the private capsule
for recovery, without claiming a new execution of that historical context. Its
provider pins/native origins and original 561-case/owned-wheel evidence remain
separate. Current receiving selects the user-designated `MolI_dev@3.14` environment
and verifies actual new-workspace editable imports. Neither selected source tests
nor copying a private wheel qualifies full provider/platform/public delivery.

## Verification and delivery

The [aggregate receipt](evidence/forgejo_transition_20261119.json) records actual
new-root imports, individual XML digests, selected source cases, asset manifest
identity, SDK checks, original failed attempt and measured resource limits.

| Source group in `MolI_dev@3.14` | Passed |
| --- | ---: |
| Hypothesis argument controls | 131 |
| Aligned cliques / clique admission / distance boundary | 216 |
| Aligned consensus / consensus admission | 189 |
| Rigid consensus | 25 |

These are 561 distinct primary source cases, zero failures/errors/skips, run
serially with the current editable providers. Cold imports outside the checkout
in an isolated interpreter verify PHMT, the independent results package and viewer
addon from the new root and all checked sibling providers from `repos@MolI`.
The original private-installed 561-case receipt remains separate; the wheel was
copied and verified, not rerun or rebuilt.

The first isolated clique command produced three collection errors because
`phmt_test_support` is intentionally unshipped and `-I` removes the source harness
path. No scientific primary cases were received in that attempt. A task-owned
launcher now verifies an ordinary external-cwd editable import first and then
adds the explicit source-test support path. The separate 216-case rerun passes;
the original failed XML/log/command remain. No product/provider code or test
expectation changed to obtain that result. Optional missing `beartype` warnings
remain visible; no dependency was installed to silence them.

DATA limits are 512 MiB/process except the rigid group at the previously justified
1 GiB; the original historical 512 MiB failure is not rerun or reclassified.
Observed own-family RSS remained below 400 MiB and available physical RAM above
42 GiB throughout the measured copy/verification/scientific tasks. Observed
budgets are not aggregate enforced containment or machine reservations.

The reporting validator/index now accepts exact canonical Forgejo issue URLs
while preserving historical GitHub identities and links. Its guards cover
cross-repository blockers, invalid identities and equal numbers on distinct hosts.
All six standard-library reporting checks, the index check, whole-repository
`ruff check .`, `ruff format --check .` (560 files) and `git diff --check` pass
for this administrative/tooling increment. The synchronized
common guide, frozen policy caller and historical JSON/gzip receipts are unchanged.
The archived [transition report](archive/forgejo_development_transition.md) keeps
its own Forgejo identity and guard.

The commit containing this record is the local transition delivery; Forgejo #33
records its exact head and push/readback outcome. Only the configured Forgejo
origin is authorized. Remote CI and GitHub recovery are deferred, with later-head
qualification debt retained under this issue and historical #9/#23. No source/tag
qualification is transferred from older receipts.

## Next work and remaining limitations

After this migration continue the bounded public API inventory with
`from_aligned_ligand_cliques`, then `from_rigid_ligands`, using new Forgejo issues
linked to historical #6. No scientific API change is part of this migration.
Full later-head source/installed/public/provider/platform and biological/human/
scale gates remain open. No new tag/release/package/docs publication or remote CI
is requested. Pending GitHub #238/#6/#9/#23/#239 bookkeeping remains deferred
until explicit GitHub resumption; do not equate migration with recovery. Existing
publisher/shared-prefix/native/data pauses and stopped benchmarks remain.
