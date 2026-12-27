# Which CDK2 poses are worth inspecting?

Both donor rules recovered a pose within 2 Å of the crystal for **one of
four compounds on the first choice** and **three of four within five
choices**. Requiring the same donor to qualify in both receptor structures
for first priority moved the first recovery for NW1 from third to second.
It also brought in one extra pose at 1.9993 Å. That small margin matters
when interpreting the difference.

## What the reviewer would see

In each row, the two rules start with the same pose. Rank counts from
one. Structure indices count from zero. A dash indicates that no
generated pose met the 2 Å threshold. The last two columns count
recoveries in the first five eligible poses.

| Compound and crystal | Eligible out of 96 | First RMSD (Å) | First recovery rank, shared / either | Shared first | Either protein |
| --- | ---: | ---: | ---: | ---: | ---: |
| CMG [1E1V](https://www.rcsb.org/structure/1E1V) | 41 | 1.180 | 1 / 1 | 1 | 1 |
| NW1 [1E1X](https://www.rcsb.org/structure/1E1X) | 37 | 3.160 | 2 / 3 | 2 | 1 |
| ZIP [2EXM](https://www.rcsb.org/structure/2EXM) | 56 | 2.202 | 2 / 2 | 2 | 2 |
| OLO [1W0X](https://www.rcsb.org/structure/1W0X) | 20 | 5.216 | — | 0 | 0 |

For NW1 the shared list starts with **7, 47, 85, 87, 93**. Giving
every contact the same priority yields **7, 11, 47, 52, 76**. Indices
47 and 85 put donor N9 in range in both proteins. Indices 11, 52
and 76 pass only the primary receptor. Both lists recover the same
best eligible pose, index 47 at 1.962 Å. The extra recovery at index
85 is less than 0.001 Å inside the threshold. In the
[earlier T4 example](../cookbook/lysozyme_donor_priority.ipynb)
the extra recovery went to the other rule.

## Where close poses were lost

The 384 generated poses included 11 within 2 Å. Nine survived the
primary receptor. All 384 matched the aromatic disk. Both receptor
checks completed for every pose, with no missing or failed compounds.

- **Exclusions** removed NW1 index 45 despite its 0.844 Å RMSD.
  Its N2 is only 0.689 Å from the Leu83 backbone oxygen in 1HCK
  and 0.426 Å in 1HCL. ZIP index 40 passed 1HCL but fell below
  the primary 1.2 Å limit at 1.167 Å.
- **Ordering** left three close ZIP poses (35, 44, 86) outside
  both lists. None has a qualifying contact. The two lists recover
  9 and 18, including the best available pose at 0.892 Å.
- **Sampling** limited OLO. Its best generated pose had RMSD
  2.174 Å. Even inspecting every eligible pose would miss the cutoff.

## How the test was set up

We used the ATP ring in [1HCK](https://www.rcsb.org/structure/1HCK)
to define a 4 Å aromatic disk with a 30° tolerance and then removed
all nonprotein atoms. [1HCL](https://www.rcsb.org/structure/1HCL)
provided a second receptor. We aligned each protein to 1HCK on the
same 31 Cα atoms. The Glu81 backbone oxygen moved by 0.112 Å between
the aligned receptors.

Four neutral ligand graphs came from the PDB Chemical Component
Dictionary. We generated four conformers per compound with explicit
hydrogens and placed each compound 96 times. A pose required a disk
match and no heavy-atom separation below 1.2 Å in 1HCK. A donor
qualified at 2.5–3.5 Å from the specified oxygen in a receptor that
accepted the pose. This distance alone says nothing about the hydrogen
bond angle. Shared priority promotes poses with a common donor atom
ahead of other contacts. The second rule pools all contacts. Both
preserve file order within groups and append the remaining matches.

We saved [both orders](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/237183bf1cb0495ff86ec84b839eece57affd6fc/devguide/pose_inspection_plan.md#cdk2-choices-before-reference-readback--2026-12-26)
before calculating crystal errors. The reference ligand moved with
its protein. Symmetry-aware RMSD used all heavy atoms without fitting
the ligand. The four published complexes share a target and include
related compounds. This exploratory geometric comparison supplies no
activity measurements, performance benchmark or justification for a
default ranking change.

## What does the second receptor contribute?

**For NW1, the second receptor's clash test alone accounts for the
improvement.** The [T4 example](lysozyme_receptor_poses.md#should-a-shared-donor-come-first)
shows a different effect. There the shared donor moves a closer pose
to first place at the cost of one recovery in five.

To distinguish these effects we tried a third order on the same
571 primary matches. Start with the contacts in **either** protein.
Give first priority to contacts on poses that pass **both** clash
tests, even if only one protein has a qualifying donor. Then compare
this list with the original **shared** donor order. All three keep
the remaining poses and use the same file order to break ties.

Each triplet below follows **either / both / shared**. The first
recovery rank starts at one. The counts in the last two columns
refer to poses within 2 Å of the crystal.

| Reference | First recovery rank | In one choice | In five choices |
| --- | ---: | ---: | ---: |
| T4 tetrahydroindole (3HUA) | 1 / 1 / 1 | 1 / 1 / 1 | 4 / 4 / 3 |
| T4 thienothiophene (3HUQ) | 1 / 1 / 1 | 1 / 1 / 1 | 4 / 4 / 4 |
| CDK2 CMG | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 |
| CDK2 NW1 | 3 / 2 / 2 | 0 / 0 / 0 | 1 / 2 / 2 |
| CDK2 ZIP | 2 / 2 / 2 | 0 / 0 / 0 | 2 / 2 / 2 |
| CDK2 OLO | No recovery | 0 / 0 / 0 | 0 / 0 / 0 |

For NW1, the five contacts that survive both screens all have a shared
donor. Moving 11, 52 and 76 behind them brings 85, 87 and 93 into
the list. Only 85 adds a recovery. For ZIP, 30 replaces 19 without
changing recovery. In 3HUA, all seven contacts pass both screens.
Only the donor preference changes the list. It moves 40 ahead of 26
(first RMSD 0.912 instead of 1.729 Å) and replaces 56 with 63.

The three other T4 compounds have no crystal reference in this test.
Across both panels, every pose with a contact in each protein uses at
least one common donor. We still need examples where different atoms
make the two contacts to test whether donor identity matters.
[All changed ranks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/secondary_acceptance_moves_20261226.csv)
and the [comparison record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#secondary-acceptance-results-and-replay--2026-12-26)
include the compound identities and the verification procedure.

## Evidence and replay

The CDK2 control of 2026-12-26 belongs to
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
LMMV and dprada maintain the case. The
[source list](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/ad6a2b159e28532c3097f133b317d13f19f19db3/tests/data/cdk2_inspection/sources.tsv)
identifies the downloaded [PDB archive data](https://www.rcsb.org/pages/policies).
The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/ad6a2b159e28532c3097f133b317d13f19f19db3/devguide/pose_inspection_plan.md#cdk2-panel-before-placement--2026-12-26)
records the excluded fifth candidate and atom mapping. The
[driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/237183bf1cb0495ff86ec84b839eece57affd6fc/devtools/run_cdk2_pose_inspection.py)
needs the archived inputs. The
[execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#cdk2-results-and-replay--2026-12-26)
gives exact commands, provider identities, run paths, hashes, attribution,
independent checks and the separate file-order sensitivity analysis.
Repeat the comparison under a new run identity after changing preparation,
providers, mapping, geometry or ranking.
