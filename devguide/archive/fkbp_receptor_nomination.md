---
summary: Freeze receptor-only FKBP nominations and receive 24 staged MD windows.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/225
status: resolved
opened: 2027-01-01
closed: 2027-01-01
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_receptor_nomination.py
normative: devguide/fkbp_receptor_nomination_sequence.md
blocked_by: []
supersedes: []
---

# Receptor-only nominations and staged FKBP openings

Liliana M. Moreno-Vargas, 2027-01-01. The
[registration](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6183f4b8429e13c100b79a4331b81702785f9f6b/devguide/fkbp_receptor_nomination_sequence.md),
[parent package](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/aee52856324f4f665d7180065b69f5f796782002/devguide/evidence/fkbp_receptor_nomination_parents_20270101.json)
and [predictions](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/9059085c8060b34cf5dd804b7f727310e5cb4789/devguide/evidence/fkbp_receptor_nomination_predictions_20270101.json)
precede opening the outcomes. See the
[ten decisions](../fkbp_receptor_nomination_sequence.md#decisions),
[validation case](../../docs/content/validation/fkbp_receptor_nomination.md)
and [executed cookbook](../../docs/content/cookbook/fkbp_receptor_nomination.ipynb).

## Data and stage boundaries

Keep the [transfer archives](fkbp_transfer.md) from
[ATLAS](https://doi.org/10.1093/nar/gkad1084) under
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Use the same original producer subset assumptions, nm/Å routes
and fixed three-donor directional vocabulary. The earlier
[#223](fkbp_protection_ablation.md) and [#224](fkbp_target_guidance.md)
indices exclude previously scored starts plus their 1 ns
neighborhood from the new 500 ps windows.

Select from six clock strata per R2/R3 in both proteins. Every
stratum supplies one eligible isolated blocked receptor. The
deterministic selector reads the candidate parent snapshots
and their recorded classes to establish eligibility. The
predictor reads only the isolated input package, including
the parent coordinates, source PDB, alignment reference, atom
map and inherited class centers. The prediction digest
binds all proposed coordinate files and their scored geometry.
The future frames enter through the receiver after the digest
is committed. The test therefore exercises prospective timing
inside a previously inspected dataset.

## Matched budgets and observed outcomes

Every start yields a virtual point with the fixed-coordinate
Tyr O–H rule. Twenty-two nominations choose the angular limit
of ±60°. The MolSysMT library and directed Tyr–Asp search
each produce 576 structures. Each active arm retains up to
three admissible clear tips per start with at least 0.025 nm
separation. The guided and library arms retain 72 and 64 slots,
respectively. Twelve of 24 positional library lists differ from
their steric-ordered equivalents. Every guided list gets
within 0.05 nm of its nominated position. The median of the
closest guided distances to the nominations is 0.0130 nm.

The four replica strata have 0, 2, 2 and 4 windows with an
observed opening in order FKBP12 R2/R3 and FKBP25 R2/R3.
All active methods return proposals for all 24 windows,
including all 16 windows without a qualifying run. At 0.05 nm
there are zero spatial hits. At 0.10 nm the two library rankings
reach three of eight eligible windows and the guided arm one.
The 3KZ7 R3 50 ns stratum has a library match in the same
class, and the 3KZ7 R2 65 ns stratum has a looser guided
spatial match in a different class. The static comparator
emits no clear proposal at the blocked starts.

The results separate local feasibility from the ability to
nominate a future site. Compare mapped elastic receptor
alternatives with the fixed-ring and library baselines under
the [independent replication proposal](../pending_proposals/fkbp_elastic_nomination_replication.md).
Retain uncertainty about temporal and family transfer until
new trajectories and an independently delivered outcome package
are available.

## Shared data and verification

Under the shared validation root use
`phmt-receptor-nomination-20270101.dauyErhM/`, readable by the
MolI group. The 93-file `SHA256SUMS` inventory has SHA-256
`01feb6fc547fad8c0270a9d2efd2dc53d7fd1ce1cab2c4d07e758c9ba817bc2b`.
The PharmacophoreMT validation record owns retention. Review
the run when receiving new trajectories.

- `frozen/` holds the isolated predictor inputs. Its
  [parent receipt](../evidence/fkbp_receptor_nomination_parents_20270101.json)
  has SHA-256 `7b4745fa47a83090d64c3fd67071bd6ebce71c51df582aabf87643651bb71be7`.
- `predict/` holds the full candidate populations and coordinates.
  The [prediction receipt](../evidence/fkbp_receptor_nomination_predictions_20270101.json)
  has SHA-256 `51c8e670aaf74449cce9cb2141efbb18be529ede959a11625081964304e3c568`.
- `receive/` holds the future window coordinate files and
  scores. Its [aggregate](../evidence/fkbp_receptor_nomination_20270101.json)
  matches `receive/scores.json` at SHA-256
  `855c95a7b7eaf664cf9a0fa4cee1c4aae32eb7098cba351bb560a355652b7312`.

The [selector](../../devtools/fkbp_receptor_nomination_inputs.py),
[predictor](../../devtools/fkbp_receptor_nomination.py) and
[receiver](../../devtools/receive_fkbp_receptor_nomination.py)
run separately. The receiver checks the committed hashes,
reconstructs the twelve target probes and 1,176 parent or
predicted structures, reopens 1,200 future frames and verifies
the window and same-frame class decisions independently.
`source.sha256` binds all three stages, the aggregate and
worked example. The logs retain the development environment,
stage output and build. Python 3.14.10 in `MolI_dev@3.14`
used editable MolSysMT `a76597dd3`, MDTraj 1.11.2, NumPy
2.5.5 and SciPy 1.18.1. Runtime beartype checking was
unavailable. The jobs ran serially on CPU 18, nice 19 and
idle I/O, with one numerical thread, 6 GiB virtual address
limit, 640 s soft CPU limit and 780 s wall limit.

The 155 selected scientific tests pass and the three notebook
cells are executed. The strict Sphinx build passes and checks
150 HTML pages with 17,296 local references and images.
[Deferred checks](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#receptor-only-fkbp-nomination--2027-01-01).
