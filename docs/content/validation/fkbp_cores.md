# Does a longer visit predict a clearer target?

**Near a class boundary the pharmacophore changes class more often.**
Requiring two samples in an inner region lengthens apparent visits,
even in shuffled trajectories. The extra memory hurts the 100 ps
forecast on both proteins.

[The follow-up](fkbp_prediction.md) compares continuous geometry,
class boundaries and history on common prediction windows.

[Try a short sequence](../cookbook/fkbp_cores.ipynb) or
[choose a representative](../cookbook/fkbp_core_models.ipynb).
Liliana M. Moreno-Vargas owns this 2026-12-31 development experiment
under [#217](https://git.uibcdf.org/MolI/pharmacophoremt/issues/217).
The [registered comparison](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/0c2b9d65881060f7ee16c419eb014cf0821e0c6c/devguide/fkbp_core_sequence.md)
preserves the criteria. The [evidence](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/fkbp_cores_20261231.json)
includes the failed kinetic checks and competing forecasts.

## Measure depth before looking at time

Reuse the [three donor projections](fkbp_transfer.md#identify-the-same-three-projections)
from each positive-time frame of [ATLAS](https://doi.org/10.1093/nar/gkad1084)
2ppp_A and 3kz7_A. Each system contributes three 100 ns trajectories.
The protein-only files lack a certified selection map. Interpret the
projections conditionally on the previously checked atom order.
All replicas have been inspected. Keep R1 for defining classes, R2
for calibration and R3 for development comparisons.

Each point has nine target coordinates, three signed clearances and
nine orientation components scaled by 0.10 nm. Its depth is the
shortest distance to a class boundary in this descriptor. The nearest
rival by distance to its center need not define the closest boundary.
The first quartile of R1 depth within each class defines the boundary
band. To enter its core, reach the median depth and stay within the
95th percentile of distance to its center. Both limits include equality.

All 24 comparisons within class and replica give a higher one-step
exit rate in the boundary band. For example, FKBP12 R3 class 0 has
330 exits in 890 near-boundary starts and 621 in 2,193 other starts.
Proximity alone cannot explain the returns. Of 1,581 complete
single-sample excursions in FKBP12 R3, 464 reached the competing
core. FKBP25 has 349 such visits among 1,129. We count A–B–A runs
once, separately from visits cut short at trajectory ends.

## Observe the same intervals less often

These are overlapping windows with the same endpoints, across all
starting phases. Each row counts how many of the 9,990 R3 intervals
of 100 ps appear uninterrupted under that observation schedule.

| Sampling interval | FKBP12 | FKBP25 |
| --- | ---: | ---: |
| 10 ps | 327 | 1,729 |
| 20 ps | 956 | 2,661 |
| 50 ps | 2,820 | 4,102 |
| 100 ps | 4,568 | 5,351 |

Already at 20 ps the coarser record misses an exit in 629 and 932
windows. Excursions shorter than 10 ps could escape every schedule.

## Test the effect of memory

Keep the last confirmed label until two successive visits to another
core. A noncore observation breaks the confirmation streak. A gap
also clears the remembered label. Never change a previous assignment
when a later sample arrives.

| R3 quantity | FKBP12 | FKBP25 |
| --- | ---: | ---: |
| Confirmed label differs from current class | 4,590 | 4,073 |
| Longest time since matching core observation | 910 ps | 970 ps |
| Continuous confirmed labels over 100 ps | 6,847 / 9,985 | 7,548 / 9,986 |
| Same statistic after shuffling | 7,687 / 9,981 | 7,887 / 9,984 |

For independent uniform draws among four labels, the probability of
ten consecutive repeats is (1/4)¹⁰. With just 5% of observations
marked as core hits, confirmation makes 99,425 of 99,915 eligible
windows appear uninterrupted. Only 490 one-step changes remain over
99,924 eligible pairs. The rule itself can imitate slow exchange.

Even the molecular confirmed labels miss the kinetic criteria.
Propagating the 10 ps R2 transition matrix to 100 ps gives maximum
row errors against R3 of 0.228 and 0.125 in total variation, both
above 0.10. The preceding state still matters. In FKBP12 the
relaxation-time check alone passes after confirmation. It cannot
establish a Markov state model.

The order of operations also matters. At 20 ps, confirm the label
within each sampling phase, then compare against confirming every
10 ps and retaining just the same times. The assignments differ
at 3,463 of 9,965 shared FKBP12 observations and 3,010 of 9,980
in FKBP25. Two successive hits refer to a different elapsed time
under each schedule.

## Predict the third target independently of the labels

Use the same [geometric event](fkbp_transfer.md#predict-a-common-event)
at 100 ps. Compare direct empirical probabilities with ten steps of
the R2 transition matrix applied to the contemporaneous probability
of the event. All methods below use identical origins. Future core
membership never determines which forecasts are scored.

| R3 Brier score, lower is better | FKBP12 | FKBP25 |
| --- | ---: | ---: |
| Eligible windows | 9,985 | 9,986 |
| R2 frequency | 0.084080 | 0.042133 |
| Current event held fixed | 0.152529 | 0.078209 |
| Raw direct | 0.080578 | 0.041955 |
| Confirmed direct | 0.082235 | 0.042529 |
| Confirmed propagated | 0.082086 | 0.042694 |

The direct change is +0.001657 and +0.000574. The target was a
reduction of 0.002 with at least 95% coverage. Zero and two of ten
contiguous blocks improve. These descriptive blocks cannot replace
independent trajectories or estimate a screening effect.

The same comparison on shared origins also favors the raw class at
the three secondary horizons. Each row uses its own eligible set.
Differences below are confirmed minus raw direct Brier scores.

| Horizon | FKBP12 change | FKBP25 change |
| --- | ---: | ---: |
| 10 ps | +0.004194 | +0.000982 |
| 50 ps | +0.002230 | +0.000712 |
| 500 ps | +0.000041 | +0.000431 |

## Select a real structure

For each geometric core, choose the R1 member minimizing the sum
of unsquared descriptor distances to the other members. Inspect the
three donor pairs and all mapped exclusions in the reopened native
model. Compare its average distance to R3 members of the full class
with the original member nearest the class center.

| Protein | R1 medoid structure indices in class order | Increase in mean distance by class (nm) |
| --- | --- | --- |
| FKBP12 | 4892, 7864, 327, 3562 | 0, 0.0106, 0.0315, 0.0056 |
| FKBP25 | 4257, 7076, 9426, 2377 | 0.0246, 0.0171, 0.0291, 0.0032 |

These indices include the time-zero frame at index zero. The first
FKBP12 choice is unchanged. The remaining seven favor the original
representative for this distance measure. The two proteins have
independent class dictionaries.

All 27 accepted FKBP12 proposals from ElastNetMT remain in the
reference core. All 23 accepted FKBP25 proposals remain outside
every core, like their reference. Thirteen and eleven respectively
move deeper into the class. Preserve these as structural probes.
[Inputs, native models, implementation and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_cores.md)
remain tied to this run. Revisit on new trajectories or a different
state definition. ATLAS inputs and coordinate derivatives remain
under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
