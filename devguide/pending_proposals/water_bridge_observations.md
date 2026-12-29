---
summary: Trace directed ligand–water–protein contacts across water exchange.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/203
status: active
opened: 2026-12-28
closed:
verification: asserted
area: [modeling, dynamics, validation]
guard:
normative:
blocked_by: []
supersedes: []
---

# Water exchange and pharmacophore observations

## What

The [hydrated complex study](../flexible_receptor_plan.md#parallel-study-of-observed-interactions)
needs observations a reader can trace back to the ligand, waters and
protein. This first deliverable ends with one independently checked
solvated example. Ranking ligand modifications is a separate experiment.

## Why

A water oxygen can occupy a site without completing a path. A different
water can take over the same role. A count of water molecules or a sum
over contacts cannot establish how often a site bridges two partners.

## Analytical control fixed before evaluation

Use a nonperiodic arrangement of explicit neutral water molecules and
small endpoint analogues. The synthetic ligand donor L and receptor
donor D are ammonia nitrogens. A is a receptor carbonyl oxygen.
S is a fixed site at the origin with radius 0.08 nm. Use a second
site T for the two-water case. Count each distinct directed path,
then count the union of structures supporting a path through S.
An arrow points from donor to acceptor. W1 and W2 identify oxygen
atoms, independently of the name of the occupied site.

| Structure index | Occupant of S | Expected ligand–receptor observations |
| ---: | --- | --- |
| 0 | W1 | L → W1 → A |
| 1 | W2 | L → W2 → A |
| 2 | W2 | L → W2 alone |
| 3 | W2 | W2 → A alone |
| 4 | Empty | None |
| 5 | Unassessed | Withhold the coordinates from the analysis even though this is a copy of 0. |
| 6 | W1 | L → W1 → A and L → W1 ← D |
| 7 | W1 | L → W1 ← D |
| 8 | W2 | L → W2 → W1 → A with W1 at T |

Expect seven occupied S observations out of eight assessed. Five
single-water paths reduce to four observations with at least one
single-water bridge. The separate order-two query adds one observation.
The combined support is 5/8 of assessed observations and 5/7 of
occupied observations. The change from 0 to 1 exchanges the mediator
without changing the directed site pattern. Indices 2 and 3 must not
be combined. At 6 the path connecting only receptor endpoints must
stay outside the ligand count.

## Acceptance

1. Use MolSysMT for explicit water paths at exact orders one and two
   with Baker–Hubbard legs. Check every accepted donor, hydrogen,
   acceptor and observation index. Keep the assessed domain distinct
   from the occurrence list. Expose ambiguity or missing coverage.
2. Repeat under nm and angstrom policies, a common rigid transform and
   a permutation of source atom indices with the maps carried along.
   Preserve an executable cookbook with independent expected values.
3. Before accepting a hydrated complex, verify the protein, ligand,
   chemical state, water model, source atom identities, times and
   periodic images. Independently inspect both a bridge and its loss
   or exchange. Reproduce a small withheld time interval from the
   original coordinates. Report exclusions, gaps and unresolved roles.
   A synthetic result alone leaves this proposal open.
