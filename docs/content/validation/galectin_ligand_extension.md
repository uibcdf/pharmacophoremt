# Can one acceptor replace the Arg144 water?

**A carbonyl can reach the water position and still fail the design.**
Five of 432 conformations put the new oxygen within 1.2 Å of the
observed water oxygen. Three also pass the tests at both Arg144
donors. All three clash with the fixed environment, even without
a cutoff on the carbonyl directions.

[Run the exercise](../cookbook/galectin_ligand_extension.ipynb) to
build the one-site pharmacophore, compare a carbon with an oxygen,
and see the three-dimensional measurements behind each rejection.

## Start with two simultaneous paths

At 2.45 ps in the [parent complex](galectin_contact_series.md),
Arg144 NH1 and NH2 donate to water 19261. It donates to O8x of
thiolactose. Trp181 donates through waters 8929 and 8926 to the
same O8x. We can follow this geometry even though the
[hydration maps](galectin_hydration_sites.md) gave 19261 no site.

We chose the parent event before designing the comparison and
[fixed the protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/69cb2b4373c98a78bc7df9c033c87112dbe77e9d/devguide/pending_proposals/galectin_ligand_extension.md#fixed-comparison-before-analogue-evaluation)
before measuring the analogues. We kept the protein, all 44 common
ligand atoms and the Trp181 waters fixed. Only the hydroxyl hydrogen
on O8x was substituted. Each ether loses an alcohol donor and retains
an acceptor at O8x. The parent made seven direct hydrogen bonds to
the protein in this frame. All retain their roles and coordinates.

| O8x substituent | Water 19261 | Question | Result at 2.45 ps |
| --- | --- | --- | --- |
| H, parent | Present | Do both donors reach the same water? | Yes, with H–O distances of 2.04 and 2.10 Å. |
| Methyl | Present | Is there room for an ether? | 2 of 12 rotations pass with both water paths intact. |
| Carbamoylmethyl | Removed | Can the new carbonyl receive both contacts directly? | 0 of 432 pass all tests. |
| Isobutyl | Removed | Does getting close suffice? | The chosen methyl carbon reaches the sphere in 12 of 432 cases. It cannot accept a hydrogen bond. |

## Inspect a positional match

Conformation 215 places the amide oxygen 0.987 Å from the target.
PharmacophoreMT matches the essential acceptor. The isobutyl carbon
in conformation 129 comes closer at 0.939 Å and fails the role test.
We also repeated the geometric decision with the amide acceptor
role disabled, keeping every coordinate identical. It fails as expected.

| Amide 215 | Measured | Criterion | Pass |
| --- | ---: | --- | --- |
| NH1 hydrogen to oxygen | 2.43 Å, 130.1° | Below 2.5 Å and above 120° | Yes |
| NH2 hydrogen to oxygen | 1.69 Å, 149.1° | Below 2.5 Å and above 120° | Yes |
| Worse of the two assigned carbonyl directions | 94.1° | At most 45° | No |
| Amide nitrogen to Arg144 NH2 | 1.58 Å | At least 0.80 of the radii sum | No, ratio 0.509 |
| Amide nitrogen to the NH2 hydrogen | 1.03 Å | At least 1.30 Å | No |

The first two angles are N–H–O. For the third row we compared
each O→H vector with a different ideal carbonyl direction and
chose the assignment with the smaller worst error. The three
nearby conformations passing both donor tests give errors of
75.3°, 73.5° and 94.1°. The closest approach to the water therefore
does poorly on orientation. A separate contact can also be at
risk. The illustrated isobutyl arm overlaps water 8728, which
donates to ligand atom 2247 in the parent.

## Change the snapshot and the tolerances

Frames 21–32 cover 2.05–2.60 ps in one short trajectory. The
same arm grid was transferred with the local attachment in each
frame. These are correlated geometric trials. No analogue was
simulated. A row counts combinations of a frame and an arm
conformation, so the same rotation can contribute repeatedly.

| Parent bridge | Amide trials | Near | Also passes both donors | Also passes both directions | Also fits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Present in ten frames | 4,320 | 132 | 84 | 3 | 0 |
| Interrupted in two frames | 864 | 14 | 3 | 0 | 0 |

In frames 21 and 22, three amide placements meet the direction
requirement before the overlap check. Reversing both ideal
directions eliminates all three. One placement passes the whole
test **only** at the joint 60° and 0.75 limits. It is conformation
170 at 2.05 ps with a 53.8° error and a 0.765 ratio. Relaxing
either limit alone gives no complete pass.

The methyl ether fits in 17 of the 120 trials starting with a
complete bridge. Every one of those ten frames has a passing
rotation. At the two interruptions even the parent lacks the
required water-to-O8x leg, so all 24 retention trials there fail.
A fixed acceptor role cannot establish how the actual ether or its
waters would reorient. Keep this retention control for a future
pose comparison. The test leaves other linkers, solvent
reorganization, strain, kinetics and binding affinity open.

## Compare with a measured analogue

The [Hsp90α case](hsp90_water_replacement.md) tests the same
positional idea with real co-crystals. It also shows how a strict
acceptor angle can reject a contact seen in two deposited poses.

## Evidence and replay

This geometric control is `galectin_ligand_extension_20261229`,
measured on 2026-12-29 under [#206](https://git.uibcdf.org/MolI/pharmacophoremt/issues/206).
Liliana M. Moreno-Vargas owns the review. The inputs derive from
[J. Choutka's galectin-3 deposit, v2](https://zenodo.org/records/20086271)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We used a [new, timed parent trajectory](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/water_bridge_observations.md#timed-galectin-result)
and generated three modified ligand graphs and their coordinates.
The [grid generator](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/galectin_ligand_controls.py) and
[comparison](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/galectin_ligand_extension.py) use RDKit,
MolSysMT and PharmacophoreMT. The [independent check](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_galectin_extension.py)
uses MDAnalysis with the original DCD and supplied analogue
coordinates, graphs and radii. All decision counts agree between
the two unit policies. Small coordinate differences remain.

The [graphs](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_ligand_seeds_20261229.sdf), [geometry](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_ligand_geometry_20261229.npz),
[counts](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_ligand_extension_20261229.json) and [checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_ligand_checks_20261229.json)
support [offline replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_galectin_ligand_extension.py).
The [execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/galectin_ligand_extension.md#evidence-and-replay)
gives exact commands, versions, parameters, checksums, attribution,
full data locations and rerun conditions.
