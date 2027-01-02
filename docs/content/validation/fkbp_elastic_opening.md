# Can the elastic modes reproduce a Tyr opening?

At 0.4 Å Cα RMS the guided FKBP12 proposal moved 0.028 nm
toward the observed MD destination. After relaxation it moved
0.173 nm, still short of the registered 0.322 nm requirement.
The projected target remained blocked and in the starting class.

[Run the cookbook](../cookbook/fkbp_elastic_opening.ipynb) ·
[Read the ten decisions](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/fkbp_elastic_sequence.md) ·
[Reproduce the measurement](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_elastic_opening.md)

Liliana M. Moreno-Vargas, 2027-01-01, [PharmacophoreMT #219](https://git.uibcdf.org/MolI/pharmacophoremt/issues/219).
This is a structural development experiment on the [ATLAS](https://doi.org/10.1093/nar/gkad1084)
FKBP12 E60Q and mouse FKBP25 trajectories. All replicas had been used
in previous experiments. The atom order carries the
[original correspondence caveat](fkbp_transfer.md#identify-the-same-three-projections).

## Select an observed opening

A putative oxygen lies 0.30 nm along the Tyr O–H bond. Its clearance
is the distance to the nearest protein heavy atom minus 0.12 nm.
Look for a change from blocked to clear beyond ±0.005 nm, a tip
displacement of at least 0.02 nm and a different directional
class after 100 ps. R1 sets the target before generating proposals.

| Protein | Qualifying pairs in R1, R2, R3 | Selected R1 observations |
| --- | --- | --- |
| FKBP12 E60Q | 1, 1, 0 | 6.06 to 6.16 ns, class 1 to 2 |
| Mouse FKBP25 | 0, 0, 0 | No qualifying pair |

The blocked FKBP12 tip is 0.0355 nm from His87 ND1.
After the Tyr82 O–H axis moves, the closest heavy atom is its own
OH, 0.30 nm from the tip. The O atom moves 0.286 nm in the
aligned pocket and the O–H direction turns by 96.4°. The total
tip displacement is 0.6443 nm. The one alternative FKBP12 event
in R2 follows the same ordered class pair and advances 0.3675 nm
along the R1 direction. The number of observed events limits comparison.

## Follow the direction at equal amplitude

ElastNetMT uses positive mode ranks 0, 2 and 5 in a Cα ANM with a
12 Å cutoff. Six signed probes at 0.01 Å nodal RMS estimate the
response of the projected point and clearance. Fit that local
response to the chosen MD displacement and clearance change.
The norm of the best linear residual is 0.469 nm for a requested
four-component change of norm 0.696 nm. For each amplitude compare
the resulting direction with 12 seeded directions in the same
subspace. The controls share the input protein and RMS budget.

| Stage | Cα proposal RMS | Guided signed progress (nm) | Best control (nm) | Geometrically admissible structures |
| --- | ---: | ---: | ---: | ---: |
| Elastic | 0.2 Å | 0.01390 | 0.01106 | 10/13 |
| Elastic | 0.4 Å | 0.02818 | 0.02238 | 3/13 |
| Elastic | 0.8 Å | 0.05783 | 0.04577 | 0/13 |
| After relaxation | 0.4 Å | 0.17340 | 0.16636 | 13/13 |

Here admissibility requires no new close heavy pairs at or below
0.10 nm, a maximum heavy bond change of 0.03 nm and plausible
donor X–H lengths. The primary guided proposal fails the bond
test before relaxation (0.03827 nm maximum change). Its final
maximum change is 0.01160 nm and its clearance is −0.02574 nm.
Relaxing the parent alone advances the point 0.07590 nm and
leaves a clearance of −0.03290 nm. The difference in signed
progress between the relaxed guided structure and relaxed parent
is 0.09750 nm. Three relaxed controls reach positive clearance
within the initial class. None of the draws reaches class 2.

The 13 relaxed proposals and the parent reached the 60-iteration
budget above the 10 kJ/mol/nm force criterion. At the finite
endpoints we can compare geometric filters and direction. The
mechanics used dry nonperiodic AMBER14 through MolSysMT and
OpenMM. The original ATLAS trajectory used a different preparation.
This test concerns a large displacement and donor rotation,
and a fixed three-mode subspace.

## Readback and limitations

The original structure identities and targets agree using both
stored projection branches. The nm sampling run reopens 117
endpoints with matching independently calculated tip positions
and limiting atoms. OpenMM convergence and new independent MD
observations are still needed for conclusions about physical access
or state populations. The archive save guard failed under the
Å standard-length policy. A minimal HP35 replay identified an
absolute roundoff difference of 1.11 × 10⁻¹⁶ nm. The recorded
sampling result uses the working nm policy.
[ElastNetMT #21](https://git.uibcdf.org/MolI/elastnetmt/issues/21)
