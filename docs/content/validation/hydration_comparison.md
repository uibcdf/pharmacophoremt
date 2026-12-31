# When does the water position give the wrong answer?

**Two kinds of disagreement matter.** A water can move outside a
sphere and still connect its partners. It can also stay inside while
the path breaks. [Compare all four systems](../cookbook/hydration_comparison.ipynb)
from the saved measurements.

## Keep the denominator with the question

The first three cases align crystal structures. The last follows
one oxygen in a reserved interval of a simulation. The table counts
disagreements under the indicated rule. Fits share structures.
Successive frames are correlated. Adding the rows would obscure
what each comparison measures.

| Case and original partners | Spatial rule | What the contact check finds |
| --- | --- | --- |
| [Hsp90α](hsp90_water_replacement.md), ligand N7 and Asn51 ND2 | 1.2 Å, all 12 fits to nitrile analogues | No water in the sphere and no retained path in 12/12. The second water keeps the ligand, Asp93 and Gly97 contacts in 12/12. |
| [Concanavalin A](cona_water_retention.md), sugar, Asn14, Asp16 and Arg228 | 1.2 Å, whole chain or local | The same oxygen keeps the bridge in all 16 comparisons per fit. Whole-chain alignment misses 8/16, local alignment misses 0/16. |
| [FKBP51](fkbp51_methyl_water.md), A372 through A364 to Gln85 O in 7APQ | 1.2 or 1.6 Å, major ligand position | A541 lies outside the smaller sphere in all six fits to 7APW. It lies inside the larger one in 6/6 yet fails the two-water path in all six. |
| [Galectin-3](galectin_contact_series.md), Arg144 NH1 and NH2 through O19261 to O8x | 1.2 Å around the position at 2.45 ps, each fit separately | It stays inside in 20/20 reserved frames. Both paths fail at 2.50 and 2.55 ps, giving 2/20 disagreements for each fit. |

Crystal paths use the original heavy-atom rules at 3.5 Å.
At 0.8 Å the concanavalin misses rise to 13/16 for whole-chain
alignment and 12/16 for the local fit. Both fall to zero at 1.6 Å.
In galectin the paths require explicit hydrogen geometry. At 2.45 ps
all 24 [learned maps](galectin_hydration_sites.md) leave O19261
unassigned although both paths exist. The retrospective sphere and
the learned maps answer different questions.

## Decide what the ligand would need to replace

The Hsp90 nitriles occupy the original site but miss the 120°
approach criterion. The parent imidazole proton assignment remains
uncertain. In concanavalin A, sugar O8 stays over 5 Å from Asn14 ND2.
In FKBP51 a methyl carbon approaches the old oxygen within 2.53 Å
without supplying a polar group. The original FKBP51 path starts
at the water itself. A hydrogen bond from that water to the ligand
has not been established. Galectin provides the direct example of
a ligand bridge. Its [fixed-core exercise](galectin_ligand_extension.md)
also checks steric conflicts.

For a future paired dynamic test, prioritize 7APQ major A and
7APW as a test of crowding. The minor B position already conflicts
with A372. Keep it as a separate starting hypothesis. In 7APT
the starting path is absent and 7APS also changes a bond order.
Its two copies remain unassessed for retention of this path.
No comparison here establishes displacement energetics or affinity.

The four linked cases document their original inputs, preparation
and redistribution terms. This retrospective comparison reuses the
saved geometry without fetching or fitting the structures again.

## Reproduction record

This retrospective control was run on 2026-12-31 for
[PharmacophoreMT #210](https://git.uibcdf.org/MolI/pharmacophoremt/issues/210)
under Liliana M. Moreno-Vargas. The [generator](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/hydration_comparison.py),
[portable result](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/hydration_comparison_20261231.json),
[independent checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_hydration_comparison.py) and
[run record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/hydration_comparison.md#measured-comparison)
refer to the development checkout. The record links the run manifest,
input provenance and limits. No installed workflow or performance claim
follows from these measurements.
