# Can an aromatic target change while one face stays clear?

**Yes.** The positive target becomes clear when the moving atom
changes sides. An observer who records only the availability of
either face misses that change.

[Generate and check both alternatives](../cookbook/shared_exclusions.ipynb)
with the native receptor modeler. The exercise uses a synthetic
ring, six mapped centers at radius 0.14 nm in the xy plane and one
additional atom on the z axis. No molecular preparation is needed.

## Follow a fixed point

The generator returns both requested targets at z = ±0.30 nm,
with a query radius of 0.02 nm. Both alternatives in each structure
carry the same seven exclusions of radius 0.12 nm. For this point
test subtract only the exclusion radius from the center distance.
A negative value indicates overlap.

| Structure index | Blocker z (nm) | Positive target (nm) | Negative target (nm) | Clear face |
| --- | ---: | ---: | ---: | --- |
| 0 | +0.34 | −0.08 | +0.52 | Negative |
| 1 | −0.34 | +0.52 | −0.08 | Positive |

The table gives margins to the moving atom alone. On the clear side
the six ring atoms are closer. The resulting minimum is
√(0.14² + 0.30²) − 0.12 = 0.211 nm. All six tie. On the other side
atom 6 limits clearance. The test reopens the two native models,
checks all seven source indices and coordinates and repeats after
a rigid change of coordinates, reversing the supplied normal and
changing the length policy. A missing atom leaves the exercise
unassessed.

Use the aligned positive point as a local event in a future
trajectory. To test a whole ligand, inspect the
[fixed-pose exercise](../cookbook/lysozyme_crystal_contrast.ipynb).

## Reproduction record

This analytical control was run on 2026-12-31 for
[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
under Liliana M. Moreno-Vargas. The [generator](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/shared_exclusions.py),
[portable result](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/shared_exclusions_20261231.json),
[independent checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_shared_exclusions.py) and
[run record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/dynamics_and_msm.md#shared-exclusions--2026-12-31)
refer to the development checkout. The record links the run manifest,
input provenance and limits. No installed workflow or performance claim
follows from these measurements.
