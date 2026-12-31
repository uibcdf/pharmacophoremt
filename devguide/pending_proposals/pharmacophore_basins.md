---
summary: Measure loss of a known slow process in three partitions of pharmacophore space.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/211
status: active
opened: 2026-12-31
closed:
verification: asserted
area: [modeling, validation]
guard:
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
