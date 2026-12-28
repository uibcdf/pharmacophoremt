# How does a receptor model change as the protein moves?

A binding site can change shape while keeping the same residues. We
built a model for each of seven structures of T4 lysozyme L99A. The
largest change in a distance inside the site was 0.084 Å in the elastic
samples and 0.026 Å in the short trajectory. **Each comparison uses
its own reference.** The systems have different preparations and the
trajectory covers only 0.02 ps.

## What belongs to a single structure?

We tracked the backbone N–H groups in Leu84, Val87, Ala99, Val111 and
Leu118. Each defines a test position for a ligand acceptor 3 Å from
the nitrogen along the N–H direction. Each position has a tolerance
of 0.5 Å. We also placed an exclusion sphere of radius 1.2 Å on each of
the 35 heavy atoms in those residues. These radii are test settings.

The distinction matters when a cavity opens. Imagine a pose that
places an acceptor at the target position in the first structure but clashes there.
In the second structure the clash clears and the position moves out of
reach. That pose fails in both structures. We [test this case explicitly](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6439b79c1ebad814d74c51e484099b43fcbc16b5/tests/test_public_receptor_generation.py).
A union of the two sets of favorable observations would be misleading.

## What moved?

For each structure we measured all 175 distances between the five centers
and the 35 exclusion centers. Translating or rotating the entire structure
preserves these distances. The table gives the root mean square change
and the signed change for the pair that changed most. A positive value
means that the two centers moved apart.

| Series and member | RMS change (Å) | Largest change (Å) | Source of probe | Exclusion atom |
| --- | ---: | ---: | --- | --- |
| 181L reference | 0 | 0 | — | — |
| Elastic sample 1 | 0.0201 | +0.0464 | Val111 | Leu118 O |
| Elastic sample 2 | 0.0342 | +0.0839 | Ala99 | Val111 O |
| Elastic sample 3 | 0.0185 | +0.0555 | Ala99 | Leu118 O |
| 187L at 0 ps | 0 | 0 | — | — |
| MD at 0.01 ps | 0.0035 | −0.0098 | Val111 | Ala99 N |
| MD at 0.02 ps | 0.0070 | +0.0257 | Val87 | Leu84 C |

The [181L samples](https://git.uibcdf.org/MolI/elastnetmt/src/commit/b61276ffaa2601f633024c8e9718cff8abf22666/devguide/anm_sampling_plan.md#181l-archive-site-projection-and-exclusion-pilot)
combine three elastic modes. The site was originally defined using
observed benzene contacts. We used the four mapped receptors from
BindingMT. MolSysMT identified all five donor pairs on each receptor.
PharmacophoreMT generated and reopened the corresponding models.

The [187L trajectory](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/molsysmt/data/gromacs/187l.json)
contains three frames of a solvated system with para-xylene. We used
explicitly mapped N–H pairs as geometric probes. The topology read from
the TPR file has partial connectivity. [Automatic identification of the
donors](https://git.uibcdf.org/MolI/molsysmt/issues/799) remains unverified
on that trajectory. The three molecular dynamics models record that limit.

## What can we conclude?

All seven models kept their own source identities and coordinates under
both length policies. None of the five centers lay inside the 35 spheres.
These controls leave the rest of the protein, ligand size, competing
interactions and simultaneous satisfaction of the probes untested.
They cannot establish accessibility, equilibrium populations or an
improvement in screening.

The [driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6439b79c1ebad814d74c51e484099b43fcbc16b5/devtools/compare_receptor_geometry.py)
and [data in nm](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6439b79c1ebad814d74c51e484099b43fcbc16b5/devguide/evidence/flexible_receptors_20261227.csv)
retain source IDs, local structure indices and times. To test a benefit
for screening, the next study needs the same prepared receptor and site,
a static baseline and a common set of independent poses.
