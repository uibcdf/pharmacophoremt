# Which comparisons can support a decision?

**Keep a record of what could have been observed.** Removing
observations at transitions can erase every crossing. A pose panel
with no first-pose successes cannot tell us how often a new rule loses one.

[Run the offline comparison](../cookbook/ensemble_decisions.ipynb).
Liliana M. Moreno-Vargas owns this 2026-12-31 development review.
The [registered sequence](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/a6cc4947d3cbd67859f48f1552f565f9c83307f1/devguide/ensemble_validation_sequence.md) separates the synthetic
diagnostics, the crystal controls and two retrospective studies.
The original measurements retain their own dates and definitions.

## Perturb the same four observations

Start from the four [complete patterns](pharmacophore_basins.md).
Encode the positions in pm, a 200 pm contrast between charge types,
a unit axis scaled by 40 pm and a radius in pm. Compare a 100 pm
joint tolerance with k-means initialized at the four clean prototypes
and exact matches in typed 100 pm grid cells. This k-means exercise
uses a known vocabulary. Only the later grouping hides the partition.

| Cartesian noise | Tolerance assigned | K-means wrong out of 4000 | Grid assigned, origin 0 | Grid assigned, origin 25 pm |
| --- | ---: | ---: | ---: | ---: |
| None | 4000 | 0 | 4000 | 4000 |
| 15 pm | 4000 | 0 | 2239 | 1 |
| 60 pm | 22 | 220 | 1 | 1 |

With 60 pm noise k-means produces 411 switches within constant
runs. The tolerance accepts very few observations and makes no
errors among them. Moving a grid boundary can drastically alter
coverage. A missing required charge leaves 800 entries unevaluable.
The axis and radius perturbations are synthetic sensitivity checks.

Group the normalized transition rows by complete linkage at total
variation 0.25 using SciPy. Metabasis supplies directed counts on
separate continuous stretches. The control recovers two pairs and
a second process with groups of sizes 2, 3 and 4 after permuting
state IDs. Independent draws yield one group. The short control
has insufficient support. In the first process, equal numbers of
isolated missing observations at random and at exchanges leave 406
and zero crossings respectively, out of 407 originally. Inspect the
[full measurements](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/perturbed_pharmacophores_20261231.json)
before interpreting long residence times. Compare the
[real FKBP12 result](fkbp12_ensemble.md).

## Which waters would we remove?

Use the [FKBP51 input inventory](fkbp51_methyl_water.md) and
[retain six coordinate sets](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/fkbp51_starting_waters_20261231.json).
Each pair differs by one crystallographic oxygen. The ligand
alternatives remain separate. Protein alternatives remain unresolved.

| Crystal and ligand position | Site removed | Control kept | Water count before and after | Wet path to Gln85 O at 3.5 Å |
| --- | --- | --- | --- | --- |
| 7APQ A | A372 | A313 | 122 to 121 | via A364 |
| 7APQ B | A372 | A313 | 122 to 121 | via A364 |
| 7APW | A541 | A343 | 278 to 277 | absent |

7APQ B places carbon C1 only 2.202 Å from A372. Keep B as a conflict.
For 7APW the closest link from A541 to a water reaching Gln85 O is
3.956 Å. The retained control keeps all four residue contacts in
each pair. No hydrogen directions are inferred from these distances.
The proposed experiment concerns crowding near a water network.
[Galectin](galectin_water_paths.md) remains the direct bridge control.
Hydrogen assignment, ligand parameters, compatible protein alternatives
and independent wet and depleted trajectories remain outstanding.

## Can a new pose choice gain and lose recovery?

All docking here belongs to BindingMT. Count each search once
under its original endpoint. Keep the 2 Å positional 1HSG and
1STP controls separate from [181L](181l_pose_annotations.md)
and [5X72](5x72_first_match.md). The latter two use different
symmetry conventions.

| Searches | First pose recovered | Later only | None |
| --- | ---: | ---: | ---: |
| 1HSG | 8 | 0 | 4 |
| 1STP | 9 | 0 | 3 |
| 181L | 13 | 0 | 1 |
| 5X72 | 0 | 7 | 17 |

On 5X72 center distance alone selects all seven recoveries. Adding
direction reduces wrong selections from 14 to 9 and raises abstentions
from 3 to 8. No single panel can measure gain and loss together.

In the independent [CDK2 replay](cdk2_fixed_sites.md) 13 files
change order or tie membership. All 288 sets of five stay intact.
Rounding only when **both** distance and angle are nearly zero
makes the two computations agree. Against the frozen order this
changes two sets for N20. Seventeen lists retain ambiguity at the
cutoff. The recovery bounds agree under both computations.

## Can a paired study establish an improvement?

Replaying the 19-compound L99A ledger reproduces 1,824 calls per
arm and 83 versus 79 matches. The repeated-static control has an
exactly zero contrast. The original geometric ensemble yields an
expected binder recovery fraction of 0.1875 versus zero for static
at 1.5 expected false positives. The paired series interval from
1,975 usable draws out of 2,000 extends from 0 to 0.524. This historical
experiment does not test the new elastic or temporal models.

The [application summary](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/ensemble_decisions_20261231.json)
and [run record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/ensemble_validation_sequence.md)
link the controls and original sources. Keep the score unchanged.
Revisit for a new panel and independent assay series at a second
site. Runtime and installed delivery were outside this comparison.
