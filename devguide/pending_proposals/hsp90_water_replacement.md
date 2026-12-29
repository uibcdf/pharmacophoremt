---
summary: Test the proposed replacement of an Asn51 water in Hsp90α co-crystals.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/207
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

# Does a nitrile recover the protein end of a water bridge?

## Question and prior knowledge

The [thiolactose exercise](../archive/galectin_ligand_extension.md)
used hypothetical analogues. For the [next test](../hydration_design_plan.md#test-each-prediction-separately)
we need a deposited parent, a modified ligand in the same pocket
and evidence beyond a missing water. [Davies et al., Fig. 4](https://doi.org/10.1016/j.bmc.2012.08.050)
describe the replacement of water 2 in Hsp90α. We know that
interpretation and the identities of the three ligands. This is
a retrospective test of a geometric rule, with several changes to
the ligand. It cannot isolate the contribution of the nitrile.

## Protocol from the parent

We inspected only the coordinates and water evidence for
[4FCP](https://www.rcsb.org/structure/4FCP) before fixing this
protocol. Use model 1 and both author chains A and B separately.
Keep the deposited heavy atoms in angstroms. Never match waters by
their serial numbers across structures.

- Locate a unique oxygen within 3.5 Å of both Asn51 ND2 and
  ligand 42C N7. In the parent these are HOH A408 and B401.
  The deposited [42C graph](https://www.rcsb.org/ligand/42C)
  assigns HN7 to N7. The paper instead models donation from
  water to an imidazole nitrogen. Keep the 7H graph and the
  alternative N9-protonated interpretation explicit. Do not
  infer a measured donor direction from these X-ray positions.
- A separate control site has water within 3.5 Å of 42C N4,
  Asp93 OD1 and Gly97 N in both parents (A433 and B403).
  Test retention by position and check these partners independently.
  Record water oxygen positions at either site even if a chemical
  leg fails.
- For each parent fit every ligand-bearing copy of
  [4FCQ](https://www.rcsb.org/structure/4FCQ), the illustrated
  analogue, and [4FCR](https://www.rcsb.org/structure/4FCR),
  the other co-deposit. Use only protein Cα atoms common by
  residue number and name. The primary fit uses residues within
  5 Å by any heavy atom of 42C in **both** parent copies,
  namely 48, 51, 52, 55, 93, 96, 97, 98, 107, 138, 184 and 186.
  Repeat with all common Cα atoms. Record alternate positions,
  gaps and fit error. No ligand-based alignment. Check the shared
  ring correspondence and report the chemical changes.
- Center one essential acceptor sphere at the parent water oxygen.
  Use 1.2 Å as for the [earlier screen](../archive/galectin_ligand_extension.md#fixed-comparison-before-analogue-evaluation).
  Report sensitivity at 0.8 and 1.6 Å. Test the actual nitrile
  nitrogen and an exact-position negative with its acceptor role
  disabled. Evaluate the unmodified parent as a positional negative.
- Ask separately if the nitrile nitrogen lies 2.4–3.5 Å from
  Asn51 ND2 in its own crystal and if C≡N···ND2 is at least 120°.
  Show the angle and test 135° as well. Report the side-chain O
  distance to flag assignment sensitivity. No observed hydrogens
  or computed affinity are required.
- Report the nearest modeled water and any competing occupant
  within each radius. Distinguish a new group at the site with
  retained protein contact, occupation without the contact,
  retained water, ambiguous occupancy and an unresolved absence.
  A group occupying the site and contacting the same protein
  partner supports structural replacement. A missing water alone
  cannot. Check the alternative water and the other parent as
  retention controls. Never infer a residence time.
- Inspect the experiment, protein identity, ligand dictionaries,
  occupancy, displacement parameters and local density agreement
  from deposited validation data. Flag missing data or outliers.
  Verify geometry independently, compare both application length
  policies, retain the raw evidence and publish an offline exercise.
  Keep all copies and failures. Shared crystals and fits are
  sensitivity checks on the same structures.

MolSysMT supplies structural alignment. PharmacophoreMT owns the
positional test and case interpretation. No docking, refinement,
mutagenesis, simulation or API change is planned.
