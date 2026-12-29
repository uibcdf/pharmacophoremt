# How does a receptor model change as the protein moves?

**Two of five projected acceptor centers clear the whole protein**
on the 187L reference and every alternative we examined. Looking
only at the 35 local heavy atoms would have left all five clear.
The difference comes from three backbone oxygens outside the selected
site. We can trace the result to individual atoms without docking a
ligand.

[Work through the 187L data](../cookbook/lysozyme_elastic_probes.ipynb)
to reconstruct these decisions from the measured distances. Then
[compare two fixed ligand poses](../cookbook/lysozyme_crystal_contrast.ipynb)
in two crystals. Both exercises use files in the checkout.

## What changes within the selected site?

On one preparation of 187L, all five reference points stayed within
their corresponding 0.5 Å spheres and outside the 35 local exclusions
on each of the first four alternatives. The largest shift in this
comparison was 0.093 Å for the Leu84 probe.

[MolSysMT's protein projection](https://git.uibcdf.org/MolI/molsysmt/src/commit/cf41abf8ebc88d30859e352e81f9dbe2341a4d41/devguide/pending_proposals/mapped_187l_protein.md)
preserves 2,637 protein atoms, including the hydrogens, with a mapped
chemical state. We checked the coordinates against the original
trajectory. The first structure serves as the common reference.
ElastNetMT generated two elastic alternatives from it. The two later
trajectory frames provide the MD alternatives. BindingMT mapped the
same site to each structure. All five models used automatic donor
recognition.

We tracked the backbone N–H groups in Leu84, Val87, Ala99, Val111 and
Leu118. Each acceptor center lies 3 Å from the nitrogen along the N–H
direction. Each of the 35 heavy atoms carries a 1.2 Å exclusion sphere.
We superposed the 15 backbone N, Cα and C atoms of the five residues
with MolSysMT. Each entry below measures how far a projected acceptor
center moved from its reference after that fit. A change in N–H
orientation can move a center even if the nitrogen barely moves.

| Alternative | Leu84 (Å) | Val87 (Å) | Ala99 (Å) | Val111 (Å) | Leu118 (Å) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Elastic sample 1 | 0.0135 | 0.0094 | 0.0241 | 0.0583 | 0.0131 |
| Elastic sample 2 | 0.0929 | 0.0229 | 0.0572 | 0.0592 | 0.0422 |
| MD at 0.01 ps | 0.0050 | 0.0092 | 0.0028 | 0.0100 | 0.0042 |
| MD at 0.02 ps | 0.0092 | 0.0252 | 0.0052 | 0.0199 | 0.0084 |

The elastic samples use a prescribed Cα RMS displacement of 0.40 Å.
All atoms, including hydrogens, follow the interpolated motion without
relaxation. The MD trajectory spans only 0.02 ps and was simulated
with para-xylene present. These conditions cannot establish which
method samples more realistic conformations.

The [driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b5762e229e5ee973675dc15b4d97e0e73bb018d0/devtools/compare_187l_receptors.py)
and [results in nm](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b5762e229e5ee973675dc15b4d97e0e73bb018d0/devguide/evidence/187l_common_receptor_20261227.csv)
include fit residuals, internal changes and bond length checks.
The earlier comparison below measured internal distances without a fit.

## Does the rest of the protein leave these points clear?

We checked each position against all 1,306 protein heavy atoms.
For each atom we used the same 1.2 Å exclusion radius as in the local
test. **Clearance** is the distance to the nearest heavy atom minus
that radius. A negative value places the center inside an exclusion.
All five nearest atoms lie outside the 35-atom selection.

| Projection from | Nearest protein atom | Reference clearance (Å) | What happens within the allowed 0.5 Å? |
| --- | --- | ---: | --- |
| Leu84 | Asn81 OD1 | +0.073 | The center is clear. Part of the sphere overlaps an exclusion. |
| Val87 | Lys83 O | +0.668 | The whole sphere is clear. |
| Ala99 | Arg95 O | −0.504 | One exclusion covers the sphere. |
| Val111 | Gly107 O | −0.803 | One exclusion covers the sphere. |
| Leu118 | Phe114 O | −0.800 | One exclusion covers the sphere. |

For example, the acceptor projected from Val111 lies only 0.397 Å
from the oxygen of Gly107. Even a shift of 0.5 Å directly away from
that oxygen leaves the point less than 1.2 Å away. This obstruction
persists across all the structures examined. The five points are
required together, so the original hypothesis cannot be satisfied
under this whole-protein rule. The result concerns these projections,
this preparation and these radii. Other binding geometries remain possible.

The [25 paired observations](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/9fee97c58680c5d55c4ef9bb13f7cc70eeb60302/devguide/evidence/187l_clearance_20261228.csv)
test two positions against each current structure. **Fixed** asks whether
the original position still fits the moving sphere and clears the
protein. **Moving** asks whether the newly projected center clears the
protein. Both checks leave the same two positions clear throughout.
We retained the original local models and recorded these checks
separately.

## How much does the direction of motion matter?

We traversed each of three elastic modes in both directions at Cα RMS
displacements of 0.20 and 0.40 Å. The sign refers to the stored mode
direction. The zero-displacement reference is shared by all three
paths. One of the twelve displaced structures reproduced the first
elastic sample above.

The largest shift of a projected center was 0.101 Å for Leu84 in
mode 2. Its newly projected center can move away from Asn81 OD1 even
when that oxygen approaches the original point.

| Mode 2 displacement (Å) | Leu84 fixed clearance (Å) | Leu84 moving clearance (Å) |
| ---: | ---: | ---: |
| −0.40 | +0.0058 | +0.0855 |
| −0.20 | +0.0389 | +0.0789 |
| 0.00 | +0.0729 | +0.0729 |
| +0.20 | +0.1076 | +0.0677 |
| +0.40 | +0.1428 | +0.0631 |

The [60 measurements](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/9fee97c58680c5d55c4ef9bb13f7cc70eeb60302/devguide/evidence/187l_modes_20261228.csv)
show no change in which centers clear the protein. At one extreme
of mode 5 the Ala99 sphere extends about 0.00014 Å beyond the nearest
exclusion. A change that small depends on the exact coordinates and
radii. The center remains blocked. These displacements do not establish
an opening, a transition rate or the frequency of a conformation.

The [driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/9fee97c58680c5d55c4ef9bb13f7cc70eeb60302/devtools/measure_187l_modes.py)
and [reproduction record](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/9fee97c58680c5d55c4ef9bb13f7cc70eeb60302/devguide/dynamics_and_msm.md#whole-protein-clearance-and-signed-modes--2026-12-28)
describe the signed directions, repeated structure, atom mapping and
independent distance checks.

## How does this relate to dynamic pharmacophores?

[Flexi-pharma](https://doi.org/10.1007/s10822-020-00329-7) starts with
ligand-free receptor MD. [PyRod](https://doi.org/10.1021/acs.jcim.9b00281)
studies the environment of water molecules. Both are useful precedents
for proposing features from a pocket. [Dynophores](https://dynophores.readthedocs.io/en/latest/tutorials/dynophore.html)
groups observed ligand interactions over time. Their interpretation
requires the ligand, its atom identities and the partners observed at
each time. The present experiment tracks potential acceptor positions.
It makes no claim that a ligand occupied them.

[ClustENM](https://doi.org/10.1021/acs.jctc.6b00319) provides an
elastic-network sampling precedent. A sample is a structural
alternative. Its occurrence in a list has no time or population
interpretation.

## Earlier control with two preparations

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

In the earlier two-preparation comparison, all seven models kept their
own source identities and coordinates under both length policies.
None of the five centers lay inside the 35 local spheres. The later
[whole-protein check](#does-the-rest-of-the-protein-leave-these-points-clear)
shows why the local result alone cannot establish accessibility.
Ligand size, competing interactions, equilibrium populations and any
improvement in screening still need independent tests.

The [driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6439b79c1ebad814d74c51e484099b43fcbc16b5/devtools/compare_receptor_geometry.py)
and [data in nm](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6439b79c1ebad814d74c51e484099b43fcbc16b5/devguide/evidence/flexible_receptors_20261227.csv)
retain source IDs, local structure indices and times. The common
187L comparison above addresses the shared preparation. A screening
study still needs independent poses and a check of site accessibility.
