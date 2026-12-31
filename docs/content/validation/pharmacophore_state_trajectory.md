# Can a pharmacophore trajectory reproduce its graph?

**The ordered models preserve information the one-step graph loses.**
[Rebuild the labels and count windows](../cookbook/pharmacophore_state_trajectory.ipynb)
without a protein structure or a cluster assignment.

## What counts as one observation?

The [synthetic inputs](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/pharmacophore_observations_20261231.json)
contain four native 3D models. Each has a directed donor, a hydrophobic
feature, one positive or negative charge and one exclusion. Only the
charge sign and the exclusion position change. The spheres have
radius 40 pm. The two possible exclusion centers differ by 200 pm.

For each of three strings, change just the exclusion, just the charge,
both together, or which exclusion accompanies which charge in an
unordered pair of alternatives. Each pair occupies one time step.
Each observation points to its entire native record. We reordered
rows, changed unrelated protein labels and reversed and duplicated
alternatives to check the assignments.

| Difference between the two references | Chemical view | Steric view | Joint view |
| --- | --- | --- | --- |
| Exclusion only | Tied | Distinct | Distinct |
| Charge only | Distinct | Tied | Distinct |
| Both | Distinct | Distinct | Distinct |
| Pairing within alternatives | Tied | Tied | Distinct |

All three fine partitions gave this table. The first uses a radius
of 1/12 on the [complete-set distance](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/pharmacophore_space.md).
The second fits k-means to the two distinct indicator vectors. The
third uses 100 pm voxels with origin zero. A coincident projection
leaves the requested distinction unresolved. The fixed dictionary
contains no noisy observations.

## Read the measured transitions

Each row of a matrix counts moves from one origin, in order 0, 1.
A dash is an unknown observation and a slash starts a new replica.
Include self-loops. Every point in the window must be known.

| Series | Observations | One step | Two steps |
| --- | --- | --- | --- |
| `001100110` | 5, 4 | `[[2,2],[2,2]]` | `[[0,4],[3,0]]` |
| `000101110` | 5, 4 | `[[2,2],[2,2]]` | `[[2,2],[1,2]]` |
| `011-00/101` | 4, 4 | `[[1,2],[1,1]]` | `[[0,1],[0,1]]` |

The third series has three eligible origins in state 0 and two in
state 1 at one step. Starting a new segment after the first two
labels removes the 1 to 1 observation. The two totals fall from
five and two pairs to four and one. Masking C in `AACBB` removes
AC and CB and leaves no eligible two-step pairs. The apparent
absence of exits is an artifact of missing data.

## Reproduce the network

Use the [recorded Metabasis revision](https://git.uibcdf.org/MolI/metabasis/src/commit/887cfe53baa06b8d127bdf4a4bbaeb79837ad20b/devguide/TRANSITION_NETWORK.md)
in a development environment and run from the checkout.

```bash
python -m devtools.pharmacophore_state_trajectory
python -m devtools.pharmacophore_basins
```

Metabasis counts adjacent pairs directly. For lag two, split at gaps
and replica boundaries first. Supply both offsets with stride two
as independent trajectories at two-step intervals. The notebook checks
the saved matrices with direct windows and needs no provider installation.
Short strings test bookkeeping. For kinetic evidence with an exact
answer, continue to [two known basins](pharmacophore_basins.md).

## Reproduction record

This analytical control was run on 2026-12-31 for
[PharmacophoreMT #202](https://git.uibcdf.org/MolI/pharmacophoremt/issues/202)
under Liliana M. Moreno-Vargas. The [generator](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/pharmacophore_state_trajectory.py),
[portable result](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/pharmacophore_state_trajectory_20261231.json),
[independent checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_pharmacophore_state_trajectory.py) and
[run record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/pharmacophore_state_trajectory.md#measured-comparison)
refer to the development checkout. The record links the run manifest,
input provenance and limits. No installed workflow or performance claim
follows from these measurements.
