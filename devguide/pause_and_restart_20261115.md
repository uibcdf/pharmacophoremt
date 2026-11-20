# Paused development and local restart handoff

> Historical handoff. On 2026-11-19 Liliana explicitly resumed local work through
> Forgejo while GitHub remains blocked. The [current checkpoint](checkpoint.md)
> and [transition record](forgejo_transition_20261119.md) supersede the all-origin
> stop for authorized local/Forgejo work. The dated observations below are kept.


Recorded 2026-11-15; owners LMMV/dprada. Liliana explicitly requested a pause
until the GitHub account problem is resolved, preparation of this local clone
as the restart checkpoint, and no interaction with origin. This instruction
overrides ordinary fetch, push, issue-reporting and remote-validation routines
while the pause applies. This document is an operational handoff, not a new
scientific increment or release.

## Stop condition and authority

Development is paused. Do not contact origin or GitHub: no fetch, pull, push,
ls-remote, API/connector/browser/authentication probes, Actions queries, issue
updates or publication. Do not poll for recovery, switch credentials or alter
account/remote configuration. Do not start the next implementation, scientific
suite, benchmark, environment migration, provider/native rebuild or publisher.
The examples in older onboarding/migration documents are conditional setup
instructions, not permission to run them during this pause.

Wait for the human maintainer to confirm restored access and ask to resume.
Elapsed time, a retention date or apparent service availability is not that
confirmation. The pause-preparation work uses only local inspection, document
edits, offline checks and a local commit. No remote state is refreshed here.

## Exact local and previously delivered identities

| Item | Identity and scope |
| --- | --- |
| Branch | Local main; preserve all local commits. |
| Last delivered/verified receiving head | f1f283e5a947d5db51b3e2f0a566567ede20512c. This is also the cached origin/main reference; it is not a fresh remote observation. |
| Scientific/private-wheel producer | 38a3ce23331e2436987f94d87832f93fe8402fd6. |
| Local recovery commit before pause preparation | ea46c9537db7bd4194e6791dafa89aef013ed54c, carrying [skip ci], unpublished. |
| This pause checkpoint | The local commit containing this document, following ea46c95. Obtain its ID with git log; no self-referential hash is embedded. It also remains unpublished. |
| Immutable source-only 0.6.0 | Annotated object 529fb2d01383513d7a21b105b76f51b288acf9fa; target 327dcbb1a35bb22bb8e8071c16514c7d1301ce47. |

The [local snapshot](evidence/github_pause_checkpoint_20261115.json) records
entry identities, file availability and actual wheel hashing. The
[#239 creation snapshot](evidence/hypothesis_preflight_proposal_239_snapshot_20261115.json)
preserves its original proposal text without another GitHub request. The
[delivery-recovery record](evidence/hypothesis_argument_controls_delivery_recovery_20261115.json)
contains the prepared #9/#23 comments, successful mutation response identities,
expected #6 pointer and exact remote blob identities verified before access failed.
Neither local recovery commit has been pushed. Do not reset, rebase away or
recreate already delivered scientific/artifact identities to simplify recovery.

## Completed work and its limits

[#238's contract](hypothesis_argument_controls.md) and
[receiving](evidence/hypothesis_argument_controls_20261115.json) own the latest
increment: get_aligned_consensus_hypotheses has explicit keyword-only
skip_digestion=False and closed definition-owned ArgDigest admission. Nine reused
mandatory native validators and the shared count check precede discovery.
The entire scientific remainder, other module functions/helpers, value contracts
and signal/attribution decorators retain recorded AST/byte identity; public
discovery and aggregation children retain default independent admission.

Identical disjoint source/private-installed groups pass 131/216/189/25 cases:
561 distinct primary cases per context, including 131 new controls, zero
failures/errors/skips. The exact private wheel 0.6.0+40.g38a3ce2 is 4,590,780
bytes, SHA256 bda64876243e64be415bdaa55fc8a4175cacf6568240906d04986ea505ddede5.
Receiving verifies 246 payloads/191 source-equal nongenerated Python bodies,
173 target-only modules per scientific group, actual SDK support staging/
retirement, strict owned HTML docs, 27 primary distribution controls and
appropriate reporting/archive/index/environment/route/Ruff checks. Distribution
XML counters include their own native reporting scope; do not replace the
distinct primary case count with a different counter.

Keep the original 125-failure/six-call-shape-catch baseline, the reviewed
outer-only literal probe and the initial rigid DATA 512 MiB MemoryError with its
zero-byte XML stub. The same unchanged 25-case rigid group passed DATA 1 GiB;
the failed attempt contributes no received count. Earlier #237 numerical
correction, #233 source/metadata split, #230 support repair, #229 incidents,
#224 pilot recovery and older uncertain staging retain their own records.
Do not rerun them merely to create a cleaner history.

Full later-head source/policy/publication, supported installed/public dependency/
platform, biological/human/scale acceptance remain separate under #9/#10/#23.
The complete eight-cell source result 43607484734 attempt 1 belongs to the
immutable 0.6.0 producer, with its separate policy/publication/tag-policy runs;
it does not qualify later heads. The last recorded public package is 0.4.0;
no new package/Release/hosted-doc publication was performed or checked now.

## Remote bookkeeping left pending

| Record | Last recorded state before access failed | Recovery after explicit resumption |
| --- | --- | --- |
| #238 | Closure response closed; completion comment 6906825087 returned. | Independently read issue state and exact comment back. |
| #6 | Open/update response and comment 6906836299 returned. Broader adoption remains partial. | Read state, current pointer and exact comment; preserve all older body text. |
| #9 | First comment attempt returned no ID; subsequent acquisition denied HTTP403. Presence is unknown. | Acquire every comment page; reconcile by source/head/title before posting a missing prepared comment. |
| #23 | The final receiving comment was not attempted. | Acquire every page, reconcile, then post only a missing prepared comment. |
| #239 | Proposal creation returned its identity; no final independent readback. | Verify the original open proposal against the locally preserved text. Source inspection only; no implementation or benchmark. |

The historical delivery-recovery record predates the explicit pause. Its
recovery steps activate only after the human resumption condition above; it
does not authorize availability probes now. Keep detailed service/account
diagnostics private in the retained task capsule; the portable record contains
only sanitized HTTP403 authorization context.

## Environment, retained resources and reconstruction

| Resource | Locator / qualification |
| --- | --- |
| Existing Python | /fast_data/home/liliana/miniconda3/envs/molsyssuite@uibcdf_3.14/bin/python; previous receiving used Python 3.14.10. Legacy controlled workspace under the shared-prefix/migration pause, not complete public dependency closure. |
| Latest capsule | /tmp/phmt-hypothesis-controls-20261115-ilfuz91t; original scripts, source clone, logs/XML, monitor records and wheel. |
| Retained exact wheel copy | build/phmt-github-pause-20261115-0k2ifg6o/pharmacophoremt-0.6.0+40.g38a3ce2-py3-none-any.whl; ignored, local-only, same original SHA256/version. This avoids relying only on /tmp and is not a rebuild. |
| Private installed target | /tmp/phmt-hypothesis-controls-20261115-ilfuz91t/temporary-owned-build/phmt-hypothesis-controls-owned-20261115-cybrne5n/installed. |
| Qualified SDK checkout | build/phmt-native-reuse-20261111-2xl8keq4/sdk, recorded 1c248b67d1daea256ed7c7f6172c6addb3f0b08f; installed-support staging is already retired. |
| Provider origins | Original source/owned contexts in the #238 receipt and bootstrap.py in the retained capsule; do not silently substitute current sibling main or the unqualified ambient prefix. |
| Durable evidence | The tracked #238 JSON/gzip pair carries original logs, scripts, guards and resource receipts. It survives without /tmp; the private wheel/environment is not shipped in that archive. |

Public support receiving used ArgDigest0.17.1, SMonitor0.22.1 and PUW0.28.1,
controlled Pandas3.1.1 and other pinned providers/inherited MolSysMT native
extension. Fresh import/provider closure is not requalified by this document.
The suite's new canonical environment name is molsyssuite_dev@3.14; do not
rename, reinstall or modify the retained legacy prefix to match that name.

Retain the latest capsule/private target for review on 2026-11-29; earlier
capsules keep their original 2026-11-28/29 reviews and ownership. These are review
dates, not automatic deletion or execution dates. Preserve evidence and older
uncertain stages. Do not remove unrelated processes/files or commit private
papers, raw account diagnostics, environment prefixes or binaries.

After a long pause, /tmp/build resources may be absent. Verify availability
before using a locator. Read durable evidence offline; never rewrite old paths
or reconstruct a new artifact while calling it the old wheel/native build.
Any necessary later reconstruction gets a new run/build identity and the owning
provider/setup checks. Use qualified owner SDK tools rather than creating a new
local argument engine, installer or staging implementation.

The retained launchers are archival task scaffolding. Their output labels and
temporary directories are already used. Do not rerun them into the original
capsule or regenerate/overwrite the original receipt; any necessary new execution
uses distinct owned output/run identities after resumption.

## Restart order after the maintainer resumes

1. Read root/local instructions, this handoff, checkpoint, the #238 receipt and
   delivery-recovery record. Inspect only local status/history first. Preserve
   ea46c95 and the pause commit; compare against the recorded delivered f1f283e.
2. Once remote interaction is explicitly resumed, inspect actual remote state
   before merging or delivering local commits. Cached origin/main is historical.
   Reconcile #238/#6/#9/#23/#239 as above, avoiding duplicate posts; do not rewrite
   history or invent evidence to reconcile a difference.
3. Deliver the local documentary commits by the already authorized maintainer
   route when appropriate. Keep [skip ci] on routine commits; record their own
   later-head CI debt. No full matrix is automatically requested by resumption.
4. Recheck the retained context and resource availability before scientific work.
   Use one allowed CPU/backend thread, low priority, finite limits and pressure/
   swap/own-family monitoring. Original CPU19 is host-specific, not a reservation.
   The last runs used DATA 512 MiB/1GiB, CPU 120 s/wall 180 s, an observed own-family
   RSS stop at 1 GiB and available physical RAM reserve 20% plus 1.5 GiB; no new
   allocation, cgroup, AS or no-swap enforcement was claimed. Do not blindly retry
   the rigid group at its failed 512MiB ceiling or run the entire suite locally.
5. Continue partial #6 with from_aligned_ligand_cliques, then from_rigid_ligands,
   using the [bounded inventory](consensus_argument_controls.md). Open/reuse an
   owning issue before a new queued implementation report. Preserve scientific
   bodies, default child admission, source/frame/state/quantity custody, bounded
   failures and empty/model distinctions; use actual ArgDigest/native contracts.
6. #239's minimum-site preflight and #227's assignment/fitting capacity remain
   separate proposals. Receive independent witnesses and decide count/completion
   compatibility before an optimization. No speed claim follows from a count.

The [mature-0.x staircase](roadmap.md#accepted-destination-a-mature-pre-10-0x)
still governs the destination: coherent classical core, intuitive guided/expert
workflow, provider-owned molecular collections, individually qualified public
libraries, measured reuse/scale and reproducible scientific validation before
a mature pre-1.0 product. No final minor/date or release/publication is selected.
Keep #103/#108, MolSysMT#624, BindingMT admission and paused #148/#165 work separate.

## Safe local orientation

These commands read local state only and do not resume development:

```bash
git status --short --branch
git log --oneline f1f283e5a947d5db51b3e2f0a566567ede20512c..HEAD
git diff --stat f1f283e5a947d5db51b3e2f0a566567ede20512c..HEAD
git rev-parse HEAD refs/remotes/origin/main
```

The pause preparation checks index/report/archive integrity, local destinations,
JSON state/identities and untouched scientific/runtime inputs offline. It does
not execute new science, inspect live GitHub, repair the account or certify
installed/public/platform/release gates. The worktree should be clean after the
local pause commit; local commits remain ahead of the cached origin reference.
The [offline validation record](evidence/github_pause_checkpoint_validation_20261115.json)
owns the actual local checks and their scope.
