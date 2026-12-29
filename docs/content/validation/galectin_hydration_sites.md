# Does a missing bridge mean the water moved away?

The same oxygen stayed within **0.45 Å** of its earlier position at
both sampled interruptions of the Arg144 bridge. The grid and cluster
maps could not assign that position to a fitted site. The [worked
example](../cookbook/galectin_hydration_sites.ipynb) shows how both
statements can be true.

## Follow the molecule first

Use the [short galectin-3 trajectory](galectin_contact_series.md).
In this table each distance is the displacement of oxygen 19261 from
its position at 2.45 ps after fitting the protein to the starting PDB.
The last column follows the explicit Arg144 NH1 → water → thiolactose
O8x hydrogen bonds.

| Time (ps) | Eight local Cα (Å) | All 138 Cα (Å) | Complete path |
| ---: | ---: | ---: | --- |
| 2.45 | 0.000 | 0.000 | Yes |
| 2.50 | 0.356 | 0.342 | No |
| 2.55 | 0.440 | 0.383 | No |
| 2.60 | 0.346 | 0.386 | Yes |

Under both fits, 19261 was the only oxygen within 1.2 Å of the
reference position at these four times. The water still accepted from
NH1 at the two negative samples. Its donation to O8x failed. The
radius check uses the known event as a reference and cannot establish
a recurrent hydration site. Motion between saved times remains unknown.

## Ask what the earlier positions could predict

We already knew the contact result. For this retrospective comparison
we fixed the [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6c11f42846ae2070423c1221a222074123e97f24/devguide/pending_proposals/galectin_hydration_sites.md#protocol-before-fitting-the-maps)
before fitting any maps. We used all pocket water oxygens in the first
21 frames, without using contact labels. The pocket extends 4.5 Å
from the starting ligand heavy atoms. A center required nearby water
in five distinct fitting frames. The 1.2 Å sphere at the later Arg144
event position contained a water in only two earlier frames with
the local fit and one with the full fit.

The local fit yielded 362 pocket oxygen observations for fitting and
436 in the 20 later frames. One observation is a single oxygen at
one saved time. These counts include repeated molecular identities.

| Local fit, 1.2 Å radius | Centers | Pocket observations outside all sites | Nearest center to O19261 at 2.45 ps |
| --- | ---: | ---: | ---: |
| Grid with 0.5 Å spacing | 22 | 330 of 436 | 2.19 Å |
| Complete linkage with 2 Å diameter | 25 | 287 of 436 | 2.25 Å |

A larger number of centers may cover more positions. These counts
do not rank the methods. Across two protein fits, two methods, two
resolutions per method and three radii, **all 24 configurations left
O19261 unassigned at 2.45 ps**. An empty site requires an actual
center with no oxygen in range. Here there was no such assigned
center to follow. Retain the original bridge in a pharmacophore
series even when no site label is available.

## Check an alternative path

At 2.50 ps Trp181 donates through waters 8929 and 8926 to O8x.
Both primary maps place 8926 at a site. At 2.30 ps the corresponding
grid site is empty while the cluster site contains 8926. Map indices
refer to different centers. These counts cover the later 20 frames
and include any complete ligand–protein path through the unique
occupant, counted once per frame.

| Map and center | Assessed | Occupied | With a complete path | Fraction when occupied |
| --- | ---: | ---: | ---: | ---: |
| Grid 1 | 20 | 17 | 9 | 9/17 |
| Cluster 4 | 20 | 18 | 10 | 10/18 |

All the supported paths at these two sites used two waters. The
maps also left the other mediator 8929 unassigned at 2.50 ps.
Using only site labels would omit part of this network. The notebook
shows how enlarging the radius can introduce ambiguous assignments.

## Use the observed contacts to test a design

Even without a fitted site, the two paths specify an experiment.
[Try placing one new acceptor](galectin_ligand_extension.md) where
oxygen 19261 sat. Keep waters 8926 and 8929 in place and check which
contacts and volumes the new group can preserve.

## Replay and scope

This is the geometric control `galectin_hydration_sites_20261228`
under [#204](https://git.uibcdf.org/MolI/pharmacophoremt/issues/204), measured on 2026-12-28 and
reviewed on 2026-12-29. Liliana M. Moreno-Vargas owns the review.
The input is the [archived run](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/water_bridge_observations.md#timed-galectin-result)
derived from [J. Choutka's galectin-3 deposit, v2](https://zenodo.org/records/20086271)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/galectin_hydration_sites.py) preserves the original cubic cells,
source indices, chemical model and times. The [independent check](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_galectin_sites.py)
used the DCD and PDB directly. It reproduced all 22,509 individual
site observations across the full comparison using the frozen centers.
It checked assignment and geometry, without independently refitting
the grid or clusters. Both length policies gave identical maps.

The [maps](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_hydration_sites_20261228.json), [portable positions](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_water_positions_20261228.npz)
and [tests](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_galectin_hydration_sites.py) are in the checkout. The [execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/galectin_hydration_sites.md#measured-comparison)
gives commands, raw data location, units, versions, digests and
Ackredit records. Recheck after changing the input, sampling, fit,
provider or assignment rule. One short trajectory in a charged cell
cannot establish a preferred hydration site, water residence, a
metastable state or a binding benefit from displacement.
