# Screening placed poses across receptor structures

The first [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
control checks steric and complementary features in a common coordinate system
using a deterministic analytical ensemble. It uses the native feature,
exclusion, query generation and placed-pose operations.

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
