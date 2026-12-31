---
summary: Measure loss of a known slow process in three partitions of pharmacophore space.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/211
status: resolved
opened: 2026-12-31
closed: 2026-12-31
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_pharmacophore_basins.py
normative: devguide/pharmacophore_msm_plan.md
blocked_by: []
supersedes: []
---

# Can an assignment recover two known basins?

## Frozen protocol

Use the [four native models and analytical process](../pharmacophore_msm_plan.md#four-pharmacophores-and-two-basins)
after the [segmented replay](pharmacophore_state_trajectory.md).
Freeze the dictionary without protein coordinates. Randomize identifiers
and dictionary order. Identify models from their reopened geometry.
For the exact dictionary compare the three views and the three methods.

- Use complete-set distances and radius 1/12. At coarse resolution
  choose two observed medoids by minimum sum and allow every nearest
  assignment. Enumerate ties among the six possible pairs.
- Use Euclidean k-means with one indicator per distinct complete pattern
  in the chosen view. Start at every distinct indicator for the fine
  partition. Compare all two-center starts at coarse resolution.
  Record initial ties and any uneven split. Keep complete alternatives.
- Use typed 100 pm voxels with origin zero and a coarse 400 pm grid.
  Preserve the feature type when spatial positions merge.
  Treat coincident projections as indistinguishable for decoding two
  names. Count one observed pattern for an intentionally merged state.

## Independent runs and support

Use NumPy PCG64. Use 8 independent replicas of 50,000 observations
per split. Seeds start at 1100 for discovery, 2100 for calibration,
3100 for testing and 4100 for independent uniform draws. Start from
a fair basin bit, switch independently with probability 0.001 per
step and draw the other bit uniformly at each time. Expect about 400
exits per split with relative standard error about 5%. Use the first
100 observations of each discovery replica as a short control.

Given only four anonymous nodes and directed counts from Metabasis,
compare all three balanced pairings. Minimize cross-pair flux. Require
all nodes, at least 50 exchanges in each direction, a unique best
split with crossing fraction below 0.01 and both alternatives above
0.4. Withhold the outcome, model order and transition matrix. Compare
pairwise co-membership only after fitting. Require rejection of the
short and independent controls. Use the exact matrix as a separate
arithmetic reference. General unconstrained discovery remains with
[Metabasis](https://git.uibcdf.org/MolI/metabasis/issues/5).

## Acceptance on untouched replicas

Check all four one-step rows conditional on staying (member probability
within 0.02 of 1/2), exit rate within 20% of 0.001, and first-exit
survival and endpoint agreement within 0.08 of their analytical
values at 1, 100 and 1000 steps. Use complete windows for survival.
For the [common event](../pharmacophore_msm_plan.md#predict-the-same-event-across-partitions)
calibrate both direct and one-step propagated probabilities separately
from discovery. Report Brier scores, coverage, frequency and persistence.
Require full coverage and improvement over frequency of at least 0.10
at 100 steps for each fully resolved joint partition. Report the
paired differences and standard error across the eight test replicas.
Treat the other horizons and compressed forecasts as diagnostic.
Keep unsupported rows visible. Retain seeds, measured counts and
an executable example. This test supplies neither a general basin
finder nor a conclusion about any molecular system.

## Measured comparison

2026-12-31 under [#211](https://git.uibcdf.org/MolI/pharmacophoremt/issues/211).
[Pre-run protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/ed466f6ee655decbff3ec930a22960b20ccea800/devguide/pending_proposals/pharmacophore_basins.md)
and [input dictionary](../evidence/pharmacophore_observations_20261231.json).
The anonymous vocabulary order uses seed 575. After renaming labels,
24 method and resolution trials give seven distinct partitions.
For each distinct partition the calibration counts, common event
scores and paired differences are saved once. The trial records
link to those results by profile. No row lacked support.

All three fine joint views produced identical assignments. One
Metabasis network sufficed. Given directed counts, the best of
three balanced splits crossed 206 and 201 times in the two directions.
Metabasis grouped the nodes and preserved internal transitions.
All six co-membership decisions were correct. The exact matrix gave
crossing fractions 0.001, 0.5 and 0.5 under all 24 node orders.
The short control gave just one exchange. Independent draws gave
no slow split. Both failed the frozen support or separation rule.

The test split had 385 exits in 399,992 steps. The eight-replica
mean exit probability was 0.000963 with standard error 0.000029.
At 1,000 steps survival was 0.38429 and endpoint agreement 0.57346.
All mixing and window checks met the declared tolerances. At
100 steps direct and propagated forecasts each improved by 0.17322
over the calibration frequency, with standard error 0.00318 and
full coverage. Direct calibration uses eligible future times.
The propagated forecast uses the contemporaneous probability
over all calibration times. Even a one-state predictor can therefore
give slightly different sample estimates.

All four optimal medoid pairs preserved only exclusion position.
A 400 pm grid retained only chemistry. Each coarse k-means start
had two initial ties and ended with unequal groups. The diagnostic
direct forecast retained more signal than one-step propagation.
The clean four-symbol experiment gives no preference between fine
methods for molecular data. The constrained comparator supplied
the number and size of groups. [Metabasis #6](https://git.uibcdf.org/MolI/metabasis/issues/6)
receives the proposal for general recovery. Continue with uncertain
observations, matched masks and independent apo sampling before
any molecular inference.

[Worked example](../../docs/content/cookbook/pharmacophore_basins.ipynb) ·
[Validation](../../docs/content/validation/pharmacophore_basins.md) ·
[Producer](../../devtools/pharmacophore_basins.py) ·
[Evidence](../evidence/pharmacophore_basins_20261231.json) ·
[Checks](../../devtools/tests/scientific/test_pharmacophore_basins.py)

The [shared run](../dynamics_and_msm.md#geometry-and-kinetics-receipt--2026-12-31)
records both unit policies, source hashes, versions, attribution
and reproduction commands. Its relative path is
`phmt-geometry-kinetics-20261231.2RuVGseP/`. SHA-256 of
`SHA256SUMS` is
`baec4e879939bfc3e6e3047be2f2424e2e03c29abc75ac608cd0294ba3109c33`.
