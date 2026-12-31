# Can three partitions recover the same slow signal?

**All three fine joint partitions recover it on this synthetic
process.** Using either the chemical role or the steric position
alone loses the signal. The three successful partitions produce
the same labels up to renaming. The experiment cannot rank them
on noisy geometries.

[Run the worked example](../cookbook/pharmacophore_basins.ipynb)
or [reconstruct the counts](pharmacophore_state_trajectory.md#reproduce-the-network)
with Metabasis. The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/ed466f6ee655decbff3ec930a22960b20ccea800/devguide/pending_proposals/pharmacophore_basins.md)
was fixed before the experiment.

## Hide the pairing

Use the [four models](pharmacophore_state_trajectory.md) as the only
possible observations. Each occurs with probability 1/4. Two models
share a basin when both bits agree or both disagree. At a time step,
switch basins with probability 0.001, then choose one member uniformly.
The expected time to first exit is 1,000 steps. The step has no
physical time unit.

A fixed vocabulary, a tolerance of 1/12, k-means on complete-pattern
indicators and a 100 pm grid each preserve all four joint models.
For each distinct encoding we compared three possible ways to put
four anonymous nodes into two equal pairs. Only directed counts
entered the comparison. Metabasis counted and grouped the network.
The experiment supplies the number and sizes of the groups.

Eight discovery replicas of 50,000 observations yielded 206 and 201
exchanges in the two directions. The best pairing crossed with
frequency 0.001018. Each other pairing crossed about half the time.
All six co-membership decisions matched the hidden grouping.
The first 100 observations per replica supplied just one exchange.
Independent uniform draws showed no slow split. Both controls were
rejected. [Metabasis #6](https://git.uibcdf.org/MolI/metabasis/issues/6)
proposes removing the size constraint.

## Check kinetics on new replicas

Eight independent test replicas gave 385 exits. Conditional on
staying, the probability of the first member from each starting
model lay between 0.499 and 0.503. For lag k the probability of no
exit is 0.999 to the power k. The probability of ending in the
original basin is (1 + 0.998 to the power k) / 2. Count complete
windows within replicas.

| Steps | No exit measured | Exact | Same basin at end measured | Exact |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0.99904 | 0.99900 | 0.99904 | 0.99900 |
| 100 | 0.90882 | 0.90479 | 0.91360 | 0.90928 |
| 1,000 | 0.38429 | 0.36770 | 0.57346 | 0.56753 |

## Predict an event with the same meaning

Ask whether the future charge and exclusion bits agree. Use another
eight replicas for calibration. Score on the same 399,200 eligible
test windows at 100 steps. Every partition covers them all. Smaller
Brier scores mean better predictions.

| Partition or baseline | Direct 100-step frequency | Propagated one-step model |
| --- | ---: | ---: |
| Joint tolerance, k-means with four centers or fine grid | 0.07902 | 0.07902 |
| Chemical view or coarse joint grid at 400 pm | 0.25224 | 0.25225 |
| Steric view or any of the four optimal medoid pairs | 0.25224 | 0.25225 |
| Two k-means centers, initial nodes 0 and 1 | 0.19461 | 0.25225 |
| Calibration frequency | 0.25224 | — |
| Repeat the current event | 0.08640 | — |

For the resolved joint partition the direct improvement over
frequency was 0.17322 with paired standard error 0.00318 across
eight test replicas. The score at 1,000 steps rises to 0.24609.
Two-center k-means had two initial ties for every start and gave
unequal groups. A direct forecast retains some information that
one-step propagation loses. The geometric medoids minimize distance
by preserving the exclusion position, discarding the slow signal.

These results concern exact synthetic emissions. A real receptor
requires independent sampling, stable state definitions and separate
checks of mixing, exits and predictive value before screening.

## Reproduction record

This computational control was run on 2026-12-31 for
[PharmacophoreMT #211](https://git.uibcdf.org/MolI/pharmacophoremt/issues/211)
under Liliana M. Moreno-Vargas. The [generator](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/pharmacophore_basins.py),
[portable result](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/pharmacophore_basins_20261231.json),
[independent checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_pharmacophore_basins.py) and
[run record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/pharmacophore_basins.md#measured-comparison)
refer to the development checkout. The record links the run manifest,
input provenance and limits. No installed workflow or performance claim
follows from these measurements.
