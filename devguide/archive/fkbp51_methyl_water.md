---
summary: Test whether a methyl group excludes a water without replacing a polar contact in FKBP51.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/209
status: resolved
opened: 2026-12-29
closed: 2026-12-29
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp51_methyl_water.py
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

## Measured comparison

`fkbp51_methyl_water_20261229` is a retrospective structural
control measured on 2026-12-29. Liliana M. Moreno-Vargas owns
the review. The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/46857bf696b6b9f76b195d6b26441a3be17e0192/devguide/pending_proposals/fkbp51_methyl_water.md#protocol-from-the-two-parents)
predates measurement of 7APS and 7APW. The outcome reported
by [Kolos et al.](https://doi.org/10.1039/D1SC04638A) was known.
The [validation page](../../docs/content/validation/fkbp51_methyl_water.md) and
[executed notebook](../../docs/content/cookbook/fkbp51_methyl_water.ipynb)
distinguish center overlap, crowding of a water position
and chemical recognition.

### What the two comparisons can test

The [reader](../../devtools/fkbp51_crystal_inputs.py) verifies all input
digests before reading the four first models with Gemmi.
There is one model per crystal. All contain the FK1 domain
of Q13451. We kept all five ligand-bearing pockets. We treat
the two RQW alternatives of 7APQ as separate coordinate
choices for the same pocket. The asymmetric units have one
protein chain each except for chains A and B in triclinic 7APS.
All report 100 K and pH 7.5. R-free for 7APT, 7APS, 7APQ
and 7APW is 0.2155, 0.1653, 0.2147 and 0.1435, respectively.

The CCD graphs use neutral components, the deposited bond
orders and dictionary hydrogen counts. The two acids retain
their dictionary protonation throughout this geometric test.
We make no solution-state assignment. Exclude H positions
from all alignments and measurements, including 28 H atoms
in the 7APW ligand. Compare element identities and bonds
under the fixed names in the first 28 or 33 graph positions
for compounds 1 or 22, respectively. The first ten positions
map the bicycle. The order of equivalent peripheral atoms
does not affect the compared centers. We check signs of
the three heavy neighbor vectors at each stereocenter in
mapped order against ideal coordinates. The inherited centers
agree between graphs. All 21 observed signs over the six
ligand coordinate choices agree with the corresponding CCD.
The new center is CAP in RR5 and CAZ in RSB, S in both CCDs.

RRZ C1=C2 becomes RR5 CBC–CBB. The additional bond-order
change and [title discrepancy](../../docs/content/validation/fkbp51_methyl_water.md#start-by-checking-the-chemistry)
preclude a uniquely methyl-specific comparison of these
graphs. We did not repair the deposition or infer the actual
compound from bond length. RQW and RSB preserve all mapped
bonds. This motivated making compound 22 the main example
after checking both pairs. The 7APT ligand occupancy is 0.70.
RQW alternatives have occupancies 0.60 and 0.20. The latter
has three clash flags in the validation XML and a 2.202 Å
C1 approach to A372. Both alternatives remain visible. No
renormalization or claim of simultaneous occupancy.

### Measurement and controls

The [comparison](../../devtools/fkbp51_methyl_water.py) uses
MolSysMT `structure.least_rmsd_fit` in double precision
on one CPU thread without GPU. Fit only 14 pocket Cα atoms
or all 127 or 128 positions in common by residue number and
name. For each side vary between first and second Cα
alternatives, when available. An initial run assumed that
the second label must be B. It stopped at 7APS A residue
28, whose positions are A and C. The corrected run checks
the label sets and takes the second position, C in that case.
The first and second alternatives are sensitivity settings,
without assuming linked probabilities across residues.
This gives two pocket and four whole-protein fits for
each of the eight ordered comparisons, including transfers
between unmodified complexes in both directions.

For the major 7APQ alternative versus 7APW the pocket
Cα RMSD spans 0.140–0.146 Å and the bicycle RMSD
0.127–0.132 Å. Whole-protein fits give 0.131–0.140 Å
and 0.145–0.149 Å, respectively. The inherited carbon
nearest the original water stays at least 3.725 Å away.
All six fits place the added carbon within 2.6 Å of the
original oxygen yet outside 1.6 Å. At 1.2 Å no modeled
oxygen remains inside the sphere. A541 returns at 1.6 Å.
The minority alternative has the same water and protein
coordinates and a separate parent conflict. These fits
cannot serve as independent observations.

The [distance table](../../docs/content/validation/fkbp51_methyl_water.md#transfer-the-original-position)
covers both 7APS copies. For copy B, A495 falls inside 1.2 Å
only after the two pocket fits. For copy A, B449 stays outside
1.6 Å and the other chain's Gln85 OE1 lies 3.23 Å from CAY.
Keep the difference in packing visible. Our decision order
flags any competing water, then a parent carbon conflict,
then a short inherited carbon contact, then a short methyl
contact. With none of these the result stays unresolved.
Distances remain available even when more than one flag applies.

The [network check](../../docs/content/validation/fkbp51_methyl_water.md#check-whether-the-network-survives)
uses Gln85 backbone O. It was added to the lesson to examine
the second step explicitly after seeing the nearest waters.
A372 approaches A364 in 7APQ. The comparable path from A541
fails by at least 0.456 Å in 7APW. The closest water to the
methyl in 7APW is A413 at 3.485 Å. It differs from the closest
water to the transferred site. In 7APT and 7APS A no water
reaches the same-chain Gln85 O at 3.5 Å. B443 and B482 reach
it in 7APS B. All controls near Lys83, Gly84, Gln85 and Asp91
keep the four residue contacts and lie within 0.484 Å of their
reference oxygen across 48 fits. The [figure](../../docs/content/validation/figures/fkbp51_methyl_water.png)
uses the first pocket settings and scales all panels equally.

We build each RDKit ligand from the CCD heavy graph and
hydrogen counts, use MolSysMT conversion to `molsysmt.MolSys`
and query a single atom at structure 0 using PharmacophoreMT
`PoseEvaluator`. The three terminal carbons fail both polar
roles and the default hydrophobic atom rule even at their
own coordinates. All three lactam oxygens pass. A second
run added one same-ligand aromatic control per derivative
copy. All pass. Removing these three new control fields
reproduces the first completed measurement in both policies.
[MolSysMT #822](https://git.uibcdf.org/MolI/molsysmt/issues/822) requests an optional
comparison while preserving the current definition.

### Independent check

The [verifier](../../devtools/verify_fkbp51_water.py) reads mmCIF atom
rows through Biopython. It reconstructs the cell basis from
the CCP4 metric, checks the P 1 or P 21 21 21 operators and
computes the nearest periodic water positions from the full
asymmetric units, 838 oxygen positions including alternatives.
The reciprocal cell bound for 14 Å is below one half along
each axis. A relevant translation therefore lies within half
a fractional unit of the query in every component. The main
reader uses Gemmi to collect water images within 14 Å of the
α carbon. Both agree for the nearest two waters to each
transferred site and the ligand probe within 10⁻⁵ Å.

SciPy rotations in the reverse direction reproduce both RMSDs,
the distances to the added and inherited carbons and the
transformed methyl positions within 10⁻⁶ Å. Independent
trilinear interpolation on the full normalized map grids
agrees within 0.0006 standard deviations at 274 pocket samples,
including repeated waters across alternative pockets. These
checks reuse the atom correspondence. They cannot verify the
intended bond orders or exclude unresolved solvent. No omit
refinement, binding calculation or performance benchmark.

## Evidence and replay

Acquired from [wwPDB](https://www.wwpdb.org/about/usage-policies)
and [PDBe](https://www.ebi.ac.uk/pdbe/about/public-data-access-statement)
on 2026-12-29 under CC0. Credit Kolos et al. and the depositors of
[7APT](https://doi.org/10.2210/pdb7apt/pdb),
[7APS](https://doi.org/10.2210/pdb7aps/pdb),
[7APQ](https://doi.org/10.2210/pdb7apq/pdb) and
[7APW](https://doi.org/10.2210/pdb7apw/pdb).
The [shared data root](../validation_collection.md#shared-validation-data-on-ixtlilton)
contains `phmt-fkbp51-water-20261229.JE4ugp8f/`. Its `SHA256SUMS`
has SHA-256 `345650b7e6686ff7105f7cc92c2262a10d5d7a073552d9aa0484e9dec78bbf7c`.
All 30 members verified. The 16 originals include an mmCIF,
CCD file, validation XML gzip and PDBe CCP4 map per entry.
`input-urls.tsv` lists their locations. The reader pins their
individual SHA-256 digests. `source.sha256` gives the exact
scripts, tests, figure, lesson and case files used with
the protocol commit.

The two policies gave identical [portable data](../evidence/fkbp51_methyl_water_20261229.json)
and [verification summaries](../evidence/fkbp51_crystal_checks_20261229.json).
Each unit directory includes `run.json` with 135 queries,
versions and Ackredit attribution. The original 132-query
comparisons remain in `first/`. The incomplete first fit
is preserved in `ca28.log`.

Coordinate and distance units are Å, B is in Å², temperature
in K and the last three cell parameters in degrees. Pocket keys
combine the entry, author chain and optional ligand alternate.
Each query's zero-based ligand index refers to its graph's
`names`. Water keys combine author chain, residue number,
optional alternate and an optional `@operator` for a crystal image.
The native target contact list retains distances, author chain,
component, residue number, atom, alternate and symmetry code.
It includes both RQW alternatives explicitly. Within a
reference/mobile fit, scope suffixes give the two Cα choices
in that order. A denotes the first position and B the second
where available. Each test is indexed by sphere radius, then
short carbon cutoff. Repeated fits are sensitivity checks.

Use Python 3.14.10 in `MolI_dev@3.14`, editable PHMT and
[MolSysMT 950998d1](https://git.uibcdf.org/MolI/molsysmt/src/commit/950998d1e4703c7ba29ae48ba357726a6b30ad0e),
Gemmi 0.7.5, Biopython 1.88, SciPy 1.18.1, RDKit 2026.9.2,
NumPy 2.5.5, PyUnitWizard 0.29.5+5.g4b68ca4 and Ackredit
0.12.2+6.g7b4814d. Use the source revisions to identify the checkout.
Editable distribution versions can be stale.
Apply the [recorded limits](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp51-methyl-comparison--2026-12-29)
and run from the source root.

```bash
review=/fast_data_2/MolI/pharmacophoremt/local_data/phmt-fkbp51-water-20261229.JE4ugp8f
(cd "$review" && sha256sum SHA256SUMS && sha256sum -c SHA256SUMS)
sha256sum -c "$review/source.sha256"
scratch=$(mktemp -d)
for unit in nm angstrom; do
    python -B -m devtools.fkbp51_methyl_water --inputs "$review/input" \
        --output "$scratch/$unit" --unit "$unit"
    python -B -m devtools.verify_fkbp51_water --inputs "$review/input" \
        --output "$scratch/$unit"
    for file in series.json verified.json; do
        cmp "$review/$unit/$file" "$scratch/$unit/$file"
    done
done
python -m pytest devtools/tests/scientific/test_fkbp51_methyl_water.py
```

Retain this run. Review changes to CCD or entry annotations,
chemistry profiles, providers, alignment and the occupancy
criteria under a new identity. Atomic positions alone leave
hydration thermodynamics, kinetics and prospective accuracy open.
