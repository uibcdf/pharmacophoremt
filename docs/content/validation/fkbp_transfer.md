# Can donor directions improve the forecast?

**Adding the three directions gives little improvement in either
protein.** The projected positions already depend on those directions.
The trajectories also show why counting equal endpoints can overstate
how long a pharmacophore persists.

[Run the comparison](../cookbook/fkbp_transfer.ipynb) using the
[recorded measurements](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/fkbp_transfer_20261231.json).
Liliana M. Moreno-Vargas owns the 2026-12-31 geometric comparison under
[#216](https://git.uibcdf.org/MolI/pharmacophoremt/issues/216).
The [registered analysis](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/cd425d1a59e4a2e0778d28e85bd6bc2d7b422b4c/devguide/fkbp_transfer_sequence.md) uses FKBP12 for development
and FKBP25 for a fresh application of the recipe.

## Identify the same three projections

The [previous observation](fkbp12_ensemble.md) used human FKBP12 E60Q
from [2PPP](https://www.rcsb.org/structure/2PPP). The second system
comes from the C-terminal domain of mouse FKBP25 in a
[rapamycin complex](https://www.rcsb.org/structure/3KZ7). Each has three
100 ns [ATLAS](https://doi.org/10.1093/nar/gkad1084) trajectories.
Use the protein-only fitted coordinates at positive times, every 10 ps.
The crystallographic ligand history remains important even when only
protein coordinates appear in the file.

| FKBP12 group | FKBP25 deposited group | FKBP25 trajectory group | Projection |
| --- | --- | --- | --- |
| Tyr26 | Tyr135 | Tyr30 | OH through HH |
| Ile56 | Ile172 | Ile67 | N through HN |
| Tyr82 | Tyr198 | Tyr93 | OH through HH |

Two readers checked timing and sample coordinates. An independent
TPR inventory agrees with the proposed protein atom order after 178
hydrogen name changes on FKBP25. The [topology record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/fkbp_inventory_20261231.json)
identifies the source files. An XTC has no atom labels and there is
no producer-certified selection map. Keep these three hypotheses
conditional on that correspondence. No complete chemical graph is
assumed.

## Predict a common event

The target lies 0.30 nm from the third donor along its bond. At
100 ps, does it clear every heavy atom by more than 0.12 nm and
remain within 0.10 nm of its initial position in the local fit?
Cluster the three positions and signed clearances from R1, then
append the signed axes scaled by 0.10 nm and repeat the fit. Estimate
the probability per starting class on R2. Compare on R3. Each
forecast below uses the same 9,990 windows. Smaller is better.

| Brier score | FKBP12 | FKBP25 |
| --- | ---: | ---: |
| Local geometry | 0.080620 | 0.041941 |
| Local geometry plus signed directions | 0.080544 | 0.041941 |
| Pocket Cα | 0.084280 | 0.042191 |
| R2 frequency | 0.084039 | 0.042118 |

The changes are −0.00007604 and −0.00000024. Both fall short of
the specified 0.002 reduction. Lower errors appear in six of ten
blocks in FKBP12 and five in FKBP25. Windows overlap and each protein
has one test replica. No population-level uncertainty claim follows.

## Account for missing predictions

The four-center methods always make a prediction. The 0.35 nm
prototype rule supports 8,888 and 8,860 windows. Changing the origin
of the 0.4 nm grid shifts coverage from 4,462 to 6,075 in FKBP12
and from 5,904 to 6,988 in FKBP25. These counts require every
observation in the interval and at least 50 calibration origins per
label. Requiring every method leaves 3,484 and 4,910 windows.
Use the lesson to compare errors on that intersection. It is a
selected subset of the time series.

## Count uninterrupted visits

At 100 ps in R3, classify the interval by the ten observed steps.
An excursion between samples can still go undetected.

| Protein | Same endpoints | No observed exit | Left and returned |
| --- | ---: | ---: | ---: |
| FKBP12 | 4568 | 327 | 4241 |
| FKBP25 | 5351 | 1729 | 3622 |

All six directional partitions fail the slow-exit check. Propagating
the 10 ps matrix from R2 to 100 ps gives a maximum row error against
R3 of 0.160 and 0.295 in total variation. Both exceed 0.10.
The observed representatives remain geometric classes. No kinetic
weights are supported.

## Test the reach of each model

Transfer FKBP12's four centers and calibration directly after fitting
the seven homologous positions. Their Cα RMS deviation is 0.594 Å.
The class-specific 95th percentile distance is exceeded by 4,045,
3,443 and 2,311 of 10,000 FKBP25 observations. Retain these predictions.
Their overall error relative to the FKBP12 frequency predictor changes
by −0.000388, −0.000841 and +0.001171. This separate transfer test
does not establish a consistent improvement.

At 0.1, 0.2 and 0.4 Å nodal RMS the original geometric checks
admit 12, 12 and 3 of twelve ElastNetMT proposals for FKBP12.
For FKBP25 they admit 12, 11 and zero. Every accepted proposal
remains in the initial directional class for its protein.
See the [replay and limitations](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_transfer.md)
for the atom witnesses and retained models. The original ATLAS
inputs and per-structure derivatives remain under
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Review this result on new trajectories or a revised feature set.
