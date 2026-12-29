# Can a nitrile take the place of a water?

**Yes for the position. The contact direction needs a separate test.**
In two human Hsp90α co-crystals a nitrile nitrogen lies less than
0.5 Å from the position of a water in the starting complex. It comes
within 3.2 Å of the same protein nitrogen. A filter requiring an
approach angle of at least 120° would reject both observed poses.

[Run the offline exercise](../cookbook/hsp90_water_replacement.ipynb)
to locate the original water, transfer the query and inspect the
density. [Davies et al., 2012, Fig. 4](https://doi.org/10.1016/j.bmc.2012.08.050)
proposed a direct hydrogen bond to Asn51. We knew their interpretation
when we [specified the test](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/7f9907ee2beec752893b2524cf1b31a28a314290/devguide/pending_proposals/hsp90_water_replacement.md#protocol-from-the-parent) using the parent structure.

![Density in three separate sections through the Hsp90 pocket. A water connects the original purine to Asn51. Both nitrile groups approach Asn51 from the side.](figures/hsp90_density.png)

Each panel shows a different plane through the three labeled atoms.
Contours are at 1, 2 and 3 standard deviations of the respective PDBe
map grids. The first panel uses chain A. Dashed segments show
distances between measured heavy-atom positions. The panels have
different orientations. Use the aligned measurements below to
compare positions across crystals.

## Locate a bridge without assuming the proton position

The fragment in [4FCP](https://www.rcsb.org/structure/4FCP) has
two copies in the asymmetric unit. In each, one oxygen is within
3.5 Å of both ring N7 and Asn51 ND2. Another is within 3.5 Å of
ligand N4, Asp93 OD1 and Gly97 N. All identifiers below use author
chains and residue numbers.

| Copy | Target water | N7 to water (Å) | Water to ND2 (Å) | Target water RSCC | Control water |
| --- | --- | ---: | ---: | ---: | --- |
| 4FCP A | 408 | 2.74 | 2.93 | 0.991 | 433 |
| 4FCP B | 401 | 2.97 | 3.01 | 0.970 | 403 |

The [42C chemical dictionary](https://www.rcsb.org/ligand/42C)
places a hydrogen on N7. With this graph PharmacophoreMT does
not match an acceptor centered on N7. The alternative 9H tautomer
matches at the same coordinates. The latter fits the paper's
interpretation in which N9 donates to Asp93. The two deposited
N9–Asp93 OD2 distances are 2.71 and 2.87 Å. The X-ray models
do not locate the proton. We preserve the ambiguity and test
replacement at the protein end of the path.

## Compare the deposited analogues

Use the same 12 pocket Cα atoms for every local fit. Keep the
ligand out of the alignment. Place a single essential acceptor
sphere of radius 1.2 Å on the parent water oxygen, as in the
[thiolactose comparison](galectin_ligand_extension.md).

| Measured ligand | Offset from A408 (Å) | Offset from B401 (Å) | N to Asn51 ND2 (Å) | C≡N···ND2 |
| --- | ---: | ---: | ---: | ---: |
| [4FCQ](https://www.rcsb.org/structure/4FCQ), 2N6 N21 | 0.320 | 0.414 | 3.10 | 104.0° |
| [4FCR](https://www.rcsb.org/structure/4FCR), 0TM N4 | 0.488 | 0.355 | 3.16 | 103.3° |

The nearest modeled water is at least 3.10 Å from the target in
the four local fits. The nitrile N occupies the original water
region and meets the distance condition to Asn51. Both terminal
carbons in the formal ethynyl controls fail the acceptor query
at identical positions. The measured parent also fails the query
when aligned from one copy to the other. Its water still occupies
the target.

The control water survives in both analogues. It moves by
0.38–0.55 Å in the local fits, retaining all three contacts.
Water 401 in 4FCQ occupies the **control** site, whereas 401
in chain B of 4FCP occupies the **target** site. Matching by
number would give the wrong conclusion.

The approach angle is measured at the nitrile nitrogen. The
predeclared 120° and 135° thresholds both fail. The
donor–H–acceptor angle is a different quantity and cannot be
measured here. These structures support a positional replacement
and a short contact. They leave the hydrogen-bond direction
unresolved. A single exclusion based on the nitrile axis would
lose both examples.

## Weigh the experimental evidence

| Crystal | Resolution (Å) | Ligand RSCC | Terminal N displacement parameter (Å²) | Map value at terminal N (σ) |
| --- | ---: | ---: | ---: | ---: |
| 4FCP | 2.00 | 0.952 in both copies | No nitrile | No nitrile |
| 4FCQ | 2.15 | 0.913 | 50.88 | 0.88 |
| 4FCR | 1.70 | 0.990 | 16.69 | 4.27 |

The [real-space correlation coefficient](https://www.wwpdb.org/validation/2016/XrayValidationReportHelp)
compares the model with density over the ligand or water. The
interpolated map value samples one position. Both depend on the
refined model. The 4FCR nitrile has clearer local support. In
4FCQ the terminal N is outside the 1 σ contour in this slice.
The parent also has ligand geometry flags. Retain both comparisons
and avoid treating the numerical offsets as positional precision.

The structures share a nine-atom fused ring topology. One ring
nitrogen becomes a carbon and substituents change elsewhere.
These are **several chemical changes**. The comparison cannot
attribute any binding difference to displacing one water or
establish how often it visits the pocket in solution.

For a second outcome, [compare two sugars in concanavalin A](cona_water_retention.md).
An extension reaches two protein partners while a water continues
to connect the sugar to three residues.

## Reproduce the comparison

This retrospective geometric control is `hsp90_water_replacement_20261229`,
measured on 2026-12-29 for [#207](https://git.uibcdf.org/MolI/pharmacophoremt/issues/207).
Liliana M. Moreno-Vargas owns the review. The [wwPDB archive](https://www.wwpdb.org/about/usage-policies)
and [PDBe](https://www.ebi.ac.uk/pdbe/about/public-data-access-statement)
provide the structures, chemistry, validation data and density.
The [reader](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/hsp90_crystal_inputs.py), [measurement](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/hsp90_water_replacement.py)
and [independent check](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_hsp90_pair.py) use the original
files. The [portable coordinates](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/hsp90_water_replacement_20261229.json),
[map slices](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/hsp90_density_planes_20261229.npz) and [checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/hsp90_crystal_checks_20261229.json)
support [offline tests](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_hsp90_water_replacement.py).
The [execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/hsp90_water_replacement.md#evidence-and-replay)
gives commands, preparation, conditions, controls, input checksums,
provider versions, model limitations and rerun triggers.
