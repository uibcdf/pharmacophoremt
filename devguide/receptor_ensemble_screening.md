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
