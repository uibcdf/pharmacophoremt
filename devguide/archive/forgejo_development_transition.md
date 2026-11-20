---
summary: Receive unpublished history and development assets into the Forgejo workspace.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/33
status: resolved
opened: 2026-11-19
closed: 2026-11-19
verification: measured
area: [development, continuity]
guard: tests/test_reporting_protocol.py::TestReportingProtocol::test_identical_numbers_keep_their_original_trackers
normative: devguide/forgejo_transition_20261119.md
blocked_by: []
supersedes: []
---

# Forgejo development transition

Liliana authorizes integrating the two legacy unpublished commits and transferring
required non-versioned development assets into this Forgejo checkout without
GitHub interaction. The [owning record](../forgejo_transition_20261119.md) records
identities, exclusions, checks and retained limitations. The current checkpoint
must direct the next session to the new origin and an explicitly selected Python.

Acceptance requires preserving both histories/tags, protecting existing target
files, verifying transferred assets and actual new-root imports, retaining original
scientific receipts, and publishing the coherent checkpoint to Forgejo only.
The guard ensures identical issue numbers cannot silently change tracker identity.
New source/API work and full release/provider qualification remain separate.

## Local resolution — 2026-11-19

Both histories/tags and original scientific receipts are preserved. All 30,820
selected ignored assets are verified, three SDK object stores are independent,
and 561 selected source cases pass in `MolI_dev@3.14`. The source-only support-path
collection failure is retained with its distinct corrected rerun. The guard keeps
native Forgejo #33 distinct from historical GitHub #33; normative transition
instructions route new work without contacting GitHub. Forgejo #33 holds the
exact committed delivery/readback and closeout; full remote/release gates remain.
