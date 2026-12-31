---
summary: Test pharmacophore grouping, censoring and the first FKBP12 trajectory.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/212
status: resolved
opened: 2026-12-31
closed: 2026-12-31
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_ensemble_study.py
normative: devguide/pharmacophore_msm_plan.md
blocked_by: []
supersedes: []
---

# Can this partition describe molecular kinetics?

The [frozen protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/a6cc4947d3cbd67859f48f1552f565f9c83307f1/devguide/ensemble_validation_sequence.md) follows
[the balanced control](pharmacophore_basins.md). This report closes
the registered experiment with a negative decision on the molecular
MSM. [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
keeps the larger ensemble comparison. See [the ten decisions](../ensemble_validation_sequence.md#measured-decisions)
for the shared archive, source revisions, failures and verification.

## Synthetic checks

[Run the controls](../../docs/content/cookbook/ensemble_decisions.ipynb).
The [observations](../evidence/perturbed_pharmacophores_20261231.json)
use the four saved native patterns, common Cartesian perturbations
and the same thresholds for each underlying model. Synthetic axes
and radii test the sensitivity of the descriptor. Withhold every
fifth observation in the missing-charge case. A tie has its own
status. All 4,000 observations at the midpoint tie for tolerance
and nearest center. Voxel assignment depends strongly on origin.
The [results](../../docs/content/validation/ensemble_decisions.md)
report missed assignments as well as errors.

The [blind comparator](../../devtools/ensemble_kinetics.py) gets
only directed counts from Metabasis after an ID permutation.
Eight independent 50,000-step sequences per full generator supply
the counts. Symmetric group switching at 0.003 and uniform choice
within groups give the second process unequal state populations.
Complete linkage recovers both partitions, including groups of
sizes 2, 3 and 4. The sparse and independent controls fail admission.
Keep the fixed grouping when masking exchanges. Removing the same
number of isolated samples selectively or at random leaves zero
or 406 one-step crossings. Count by continuous runs and check every
offset against direct enumeration. The threshold is a comparator.
General inference belongs to [Metabasis #6](https://git.uibcdf.org/MolI/metabasis/issues/6).

## Molecular checks

The [trajectory lesson](../../docs/content/cookbook/fkbp12_ensemble.ipynb)
reports distances, fit sensitivity and the [decision](../../docs/content/validation/fkbp12_ensemble.md).
The [coordinate builder](../../devtools/fkbp12_ensemble.py) reads
2PPP chain A and the protein-only ATLAS topology. Check Gln60, all
107 Cα positions, atom order, three X–H edges and lengths. The
PDB gives 1,684 bonds, of which 851 join heavy atoms. MolSysMT
declines graph-based feature perception here. Its native TPR
profile does not establish this 2019.6 input. Keep the chemistry
limitation and [MolSysMT #830](https://git.uibcdf.org/MolI/molsysmt/issues/830).
Use the supplied directions with 832 exclusions per model. No
protonation inference, rebuilding, wrapping or refinement was used.

The three initial entries agree with the supplied coordinates to
3.63 × 10⁻⁷ nm. The remaining 10,000 steps per replica are separated
by 5,000 simulation steps and 10 ps. Fit Cα at 26, 46, 55, 56, 59,
82 and 99. Preserve a second fit on all Cα atoms. The trajectory
stores the three targets, clearances, limiting atoms, transforms and
the seven fitted positions. The source map plus the original XTC
recover all heavy centers. Native JSON round trips cover the
reference, three accepted proposals, the first positive time of
each replica and four R1 representatives. Preserve the elastic
archive, ordered coefficients, rejected geometries and parent map.

Fit four centers separately in each space on R1, with SciPy
k-means++ seed 592 and 60 iterations. The analysis uses nanometers,
including the three signed margins. Only the protein comparator uses
the fitted Cα coordinates. [Replaying](../../devtools/verify_pharmacophore_partition.py)
the ordered targets, margins and times alone reproduces every label,
all twelve matrices by direct enumeration and the three discovery
decisions. [Outside the class-specific 95th percentile](../evidence/fkbp12_partition_20261231.json)
are 502, 401 and 1,344 observations. These are post-fit diagnostics.
All observations remain assigned. [Independent coordinate probes](../../devtools/verify_fkbp12_ensemble.py)
read the first and last positive times plus the four representatives
with MDTraj, align with SciPy, verify order with Gemmi and check
limiting atoms against the saved calculations.

All [directed counts](../evidence/fkbp12_kinetics_20261231.json)
use separate replicas. Row propagation starts at 10 ps. Compare
conditional distributions with at least 100 histories, reporting
the maximum. The second largest eigenvalue magnitude supplies
the implied slow time. Paired ten-block errors were added after
the main result. No replicate-level confidence interval is available.
All six discovery checks return fast exchange. No accepted core
exists for an elastic or temporal screening comparison. A new
study should vary the representation on development data, validate
protein kinetics separately and reserve fresh replicas for testing.

## Reproduce with licensed inputs

Set `work` to an empty run directory containing the preserved
`input/`. Use the recorded environment and isolated Metabasis wheel
from the shared record. Follow the shared resource limits for each
serial process. The saved summaries omit separate attribution
payloads. Compare numerical arrays and labels, allowing 1e−9 absolute
difference for floating unit conversion. The software test exercises
the offline lessons and the optional provider check.

```bash
python -m devtools.coordination_control "$work/input" > "$work/zinc.json"
python -m devtools.perturbed_pharmacophores > "$work/noise.json"
python -m devtools.fkbp12_ensemble "$work/input" "$work/q2" --unit nm
python -m devtools.fkbp12_ensemble "$work/input" "$work/qA" --unit angstrom
python -m devtools.ensemble_kinetics "$work/q2" "$work/k2"
python -m devtools.ensemble_kinetics "$work/qA" "$work/kA"
python -m devtools.verify_pharmacophore_partition "$work/q2" "$work/k2"
python -m devtools.verify_fkbp12_ensemble "$work"
python -m pytest devtools/tests/scientific/test_ensemble_study.py
```
