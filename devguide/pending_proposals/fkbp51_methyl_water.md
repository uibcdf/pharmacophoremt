---
summary: Test whether a methyl group excludes a water without replacing a polar contact in FKBP51.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/209
status: active
opened: 2026-12-29
closed:
verification: asserted
area: [modeling, validation]
guard:
normative: devguide/hydration_design_plan.md
blocked_by: []
supersedes: []
---

# Does a methyl group need to reach a water center to exclude the water?

## Question and prior knowledge

The [hydration plan](../hydration_design_plan.md#delivery-sequence)
calls for a third outcome after [Hsp90](../archive/hsp90_water_replacement.md)
and [concanavalin A](../archive/cona_water_retention.md).
[Kolos et al.](https://doi.org/10.1039/D1SC04638A) report water
displacement in FKBP51 after adding a methyl at the ligand α carbon.
The interpretation is known. This retrospective protocol follows
inspection of the two parent structures, entry descriptions and
four CCD graphs, before comparing derivative coordinates.

## Protocol from the two parents

1. Compare compound 1 in [7APT](https://www.rcsb.org/structure/7APT)
   with [7APS](https://www.rcsb.org/structure/7APS) and compound
   22 in [7APQ](https://www.rcsb.org/structure/7APQ) with
   [7APW](https://www.rcsb.org/structure/7APW) separately.
   Keep every ligand-bearing copy, alternate location and occupancy.
   Map atoms and bond orders by the deposited components. Compare
   handedness at the three inherited tetrahedral centers by mapped
   neighbor order and check the new center against its CCD ideal.
   The 7APS title says 5R and vinyl, while RR5 says 5S and ethyl.
   Record the observed terminal bond lengths. Never change the
   graph to force a one-substitution interpretation. Keep any
   additional chemical difference as a limitation of that pair.
2. Both parent α carbons are named C5. Transfer the nearest modeled
   water oxygen to this atom, A440 in 7APT and A372 in 7APQ, including
   both RQW alternatives. Report all adjacent water, protein and
   ligand contacts, distinguishing N/O proximity within 3.5 Å from
   carbon overlap. Retain the 2.20 Å approach of RQW C1 in alternative
   B to A372 as a conflict. Check whether waters near Gln85 O persist.
   Use A317 and A313 respectively as a separate control near the
   backbone N atoms of residues 83–85 and an Asp91 carboxylate O.
3. Use MolSysMT to fit protein Cα atoms only. Use residues within
   5 Å of ligand heavy atoms common to both parents, 57, 67, 68,
   77, 85–87, 90, 113, 118, 121, 122, 128 and 130. Compare with
   all shared Cα positions. Check available protein alternatives.
   Report the RMSD of the ten mapped bicyclic atoms. Compare
   parent to parent as a site control. Include neighboring copies,
   crystallographic equivalents, validation reports and density.
4. Test a sphere at the water center of radius 1.2 Å, also 0.8
   and 1.6 Å. Keep the nearest waters and the control separately.
   Measure the distance to the added carbon and to the nearest
   inherited carbon. Flag a short carbon–oxygen separation at
   3.0 Å, also 2.6 and 3.2 Å. These are descriptive overlap checks.
   A short distance and no modeled water support local exclusion.
   They cannot prove solvent absence. Flag any concurrent water
   or parent overlap. Do not count alternate fits as independent.
5. Query only the added carbon with PharmacophoreMT. Separate
   hydrophobic recognition, donor and acceptor roles, and simple
   distance. Check the atom at its own site and a ligand carbonyl
   O as a positive acceptor. Preserve failures. Check geometry with
   an independent reader and repeat under two length policies.
   Deliver an offline lesson. No docking, redetermination of
   chemistry, affinity, entropy or water exchange inference.
