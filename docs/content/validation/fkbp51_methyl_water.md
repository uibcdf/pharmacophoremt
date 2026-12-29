# Can a methyl push water aside without taking its place?

**A methyl can crowd a water position from outside a 1.2 Å sphere.**
In the better matched FKBP51 pair, the added carbon lies 2.52 Å
from the original oxygen after aligning the pockets. The closest
water in the derivative is 1.23 Å away from that original position.
Expanding the sphere to 1.6 Å recovers it. A search for a new
polar group at the old center would miss this change.

[Run the offline comparison](../cookbook/fkbp51_methyl_water.ipynb).
[Kolos et al.](https://doi.org/10.1039/D1SC04638A) reported water
displacement in two pairs of FKBP51 complexes. We knew the published
interpretation when we [specified these checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/46857bf696b6b9f76b195d6b26441a3be17e0192/devguide/pending_proposals/fkbp51_methyl_water.md#protocol-from-the-two-parents)
from the parents. Here we test the structural evidence. The
thermodynamic analysis in the paper is a separate experiment.

![Local protein fits put all three methyl carbons outside a 1.2 Å circle. Only 7APS chain B has a modeled water inside that circle.](figures/fkbp51_methyl_water.png)

The blue point is the original water oxygen. Green marks the
derivative water closest to that position, orange the added carbon.
The plot preserves the three measured distances in each triangle.
Each triangle has its own orientation. The circles show the search
radius, and the symbols show centers.

## Start by checking the chemistry

| Published pair | Deposited components | Evidence from the mapped atoms |
| --- | --- | --- |
| 22 and its methyl analogue | [7APQ](https://www.rcsb.org/structure/7APQ) RQW → [7APW](https://www.rcsb.org/structure/7APW) RSB | The 33 inherited heavy atoms keep their bonds and the three mapped centers keep their handedness. CBA is the added methyl carbon. |
| 1 and its methyl analogue | [7APT](https://www.rcsb.org/structure/7APT) RRZ → [7APS](https://www.rcsb.org/structure/7APS) RR5 | The three inherited centers retain their handedness. Along with the added carbon CAY, one mapped bond changes from double to single. |

The title of 7APS says 5R and vinyl. The deposited [RR5 dictionary](https://www.rcsb.org/ligand/RR5)
specifies 5S and ethyl. We checked the signed volume at each
stereocenter using the same order of mapped neighbors. No inversion
appears. The bond between the two terminal branch carbons measures
1.262 Å in 7APT and 1.420 and 1.444 Å in the two 7APS copies.
These lengths cannot resolve the discrepancy on their own. We keep
the deposited graphs and use pair 1 as a geometric comparison.

In 7APQ, ligand alternatives A and B have modeled occupancies of
0.60 and 0.20. A neighboring carbon of B is already just 2.202 Å
from water A372. A comparison using B cannot attribute the first
short contact to methylation. The A alternative gives a clearer
comparison, with the nearest parent carbon at 3.682 Å.

## Transfer the original position

Use the nearest water to the ligand α carbon in each parent. Fit
14 pocket Cα positions and compare against all shared Cα positions.
Test the alternative coordinates on each side of the fit. The table
shows minimum and maximum distances over six fits per comparison.
Each distance uses the parent oxygen as the reference point.

| Parent water → derivative | Methyl carbon (Å) | Closest water (Å) | Fits with water inside 1.2 Å | Inside 1.6 Å |
| --- | ---: | ---: | ---: | ---: |
| 7APQ A372 → 7APW A | 2.501–2.524 | A541, 1.224–1.270 | 0/6 | 6/6 |
| 7APT A440 → 7APS A | 2.322–2.416 | B449, 1.945–2.133 | 0/6 | 0/6 |
| 7APT A440 → 7APS B | 2.328–2.448 | A495, 1.133–1.291 | 2/6 | 6/6 |

The six fits vary the alignment of the same structures. They cannot
estimate occupation probabilities. At 0.8 Å all three comparisons
miss the water. The methyl carbon stays outside even the largest
sphere. It falls within all three short-distance cutoffs of 2.6,
3.0 and 3.2 Å. These cutoffs flag a potential steric conflict with
a water **left at the original position**. They do not measure a
repulsive energy. In 7APS both closest waters belong to the other
chain. Searching only the ligand's own chain would change the answer.

Both unmodified complexes place the target waters within 0.401 Å of
each other. A separate water near residues 83–85 and Asp91 stays
within 0.484 Å and keeps those contacts throughout. The original
target waters have no protein N or O within 3.5 Å.

## Check whether the network survives

In 7APQ, A372 is 2.677 Å from A364, which lies 2.895 Å from
the backbone O of Gln85. In 7APW, A541 is the water closest to the
old site. Its nearest step to a water within 3.5 Å of that Gln85
oxygen is 3.956 Å. This path fails the 3.5 Å test even when the
1.6 Å sphere includes A541. A different water, A413, lies closest
to the methyl itself. The deposited Gln85 neighbors A355 and A413
are only 1.98 Å apart. Treat simultaneous occupancy with caution.

PharmacophoreMT tested the methyl carbon against a sphere on its
own position as well as the transferred query. The default
[MolSysMT atom pattern](https://git.uibcdf.org/MolI/molsysmt/src/commit/950998d1e4703c7ba29ae48ba357726a6b30ad0e/molsysmt/physchem/get_hydrophobic_sites.py)
excludes these terminal methyls. Neither polar role matched.
On the same ligands, the lactam oxygen passed the acceptor test
and an aromatic carbon passed the hydrophobic test. The latter
is an additional control after seeing the methyl result.
[MolSysMT #822](https://git.uibcdf.org/MolI/molsysmt/issues/822) records the example.

For screening, keep a geometric exclusion test separate from the
chemical role. Compare [a nitrile at the water center](hsp90_water_replacement.md)
and [a shifted water that keeps its contacts](cona_water_retention.md).
These examples show why a missed feature alone cannot tell you
what happened to the solvent.

## Weigh the crystal evidence

| Structure | Resolution (Å) | Atom inspected | B (Å²) | Map (σ) | Residue RSCC |
| --- | ---: | --- | ---: | ---: | ---: |
| 7APQ | 1.09 | A372 O | 24.31 | 2.67 | 0.959 |
| 7APW | 0.89 | A201 CBA | 10.64 | 3.80 | 0.991 |
| 7APW | 0.89 | A541 O | 22.87 | 2.18 | 0.961 |
| 7APT | 1.13 | A440 O | 36.66 | 1.03 | 0.850 |
| 7APS | 0.94 | A301 CAY | 8.52 | 5.74 | 0.991 |
| 7APS | 0.94 | B301 CAY | 15.38 | 2.92 | 0.985 |

B is the displacement parameter. The normalized map value samples
one position. The [real-space correlation](https://www.wwpdb.org/validation/2016/XrayValidationReportHelp)
uses the whole water or ligand residue. The 7APT water has weaker
support than A372. The decimal places help reproduce cutoff decisions.
A difference of 0.03 Å from a threshold is poor evidence for a sharp
physical distinction. These separate crystals cannot track a water
identity, measure a residence time or isolate a binding benefit.

## Reproduce the comparison

Liliana M. Moreno-Vargas owns retrospective study
`fkbp51_methyl_water_20261229`, measured on 2026-12-29 for
[#209](https://git.uibcdf.org/MolI/pharmacophoremt/issues/209). Credit the depositors,
[wwPDB](https://www.wwpdb.org/about/usage-policies) and
[PDBe](https://www.ebi.ac.uk/pdbe/about/public-data-access-statement).
See the [chemical and structural reader](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/fkbp51_crystal_inputs.py),
[measurement](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/fkbp51_methyl_water.py),
[independent verification](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_fkbp51_water.py)
and [evidence with replay commands](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp51_methyl_water.md#evidence-and-replay).
