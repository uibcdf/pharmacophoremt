# Do continuous pharmacophores or recent observations predict more?

**Keep the four-class rate as the reference for this event.** At
100 ps, moving from the class to a linear predictor of the full
geometry raises the error in FKBP12 and lowers it slightly in FKBP25.
Adding recent history helps in nine of ten FKBP25 blocks. The effect
falls short of the [registered threshold](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/504e401647d9916c3ba1b8598f17302969428ce2/devguide/fkbp_prediction_sequence.md)
in both proteins.

[Run the example](../cookbook/fkbp_prediction.ipynb) ·
[Inspect the scores and checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/fkbp_prediction_20261231.json) ·
[Reproduce the study](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_prediction.md)

This development experiment belongs to Liliana M. Moreno-Vargas,
2026-12-31, [#218](https://git.uibcdf.org/MolI/pharmacophoremt/issues/218).
It tests one future interaction opportunity in a protein. A ligand
pose, activity, dwell time or Markov state would require separate
evidence.

## Define the outcome before the predictor

Follow the third Tyr donor projection in the
[aligned ATLAS series](fkbp_transfer.md#identify-the-same-three-projections)
for FKBP12 E60Q (2ppp_A) and mouse FKBP25 (3kz7_A).
Three 100 ns trajectories per protein give 60,000 positive-time
MD frames. The projected target must lie within 0.10 nm of its
reference and have strictly positive clearance at the endpoint.
An [interrupted visit](fkbp_cores.md) can still end in success.

Keep the three mapped X–H axes, heavy exclusions and atom-order
assumptions from the [original preparation](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_transfer.md#inputs-and-provenance).
Each observation has nine target coordinates, three signed margins
and nine direction components scaled by 0.10 nm. R1 defines four
centers independently for each protein. The closest rival defines
the nearest boundary plane. A more distant center can own that
plane. Preserve all raw labels, including distant observations.

## Compare the same origins

Every predictor starts at 110 ps or later so the whole prior 100 ps
is available. At 100 ps that leaves 9,980 of 9,990 possible origins
per evaluation trajectory. Each training prefix has at least 50
examples per current class and binary event value. Some ordered
class and rival pairs are rare or absent. One FKBP12 pair occurs
once in the final training set. Interpret the regularized predictor
as a whole. It cannot supply reliable rates for such pairs.

Use empirical probabilities for the controls. For each regression
scale within the training prefix, then choose L2 regularization
using the next 20 ns. Training prefixes end at 40, 60 and 80 ns
of R2. Both ends of every window and the complete history must
fit within its block. Refit on R2 and predict R3. Reverse these
two roles as a check. All replicas were previously inspected.

| Probability at 100 ps, measured by Brier score | FKBP12 | FKBP25 |
| --- | ---: | ---: |
| Training frequency | 0.084122 | 0.042160 |
| Present event carried forward | 0.152505 | 0.078156 |
| Rate given the present event | 0.083485 | 0.041949 |
| Rate given the raw class | 0.080610 | 0.041983 |
| Regularized class | 0.080611 | 0.041879 |
| Class, rival and depth | 0.080685 | 0.041811 |
| Continuous geometry, 21 components | 0.081473 | 0.041756 |
| Displacement, margin and event | 0.080715 | 0.041763 |
| Fixed present, geometry plus displacement and event | 0.081476 | 0.041650 |
| Fixed present plus history | 0.081448 | 0.041299 |
| History shuffled in training | 0.081340 | 0.041510 |

Smaller scores indicate lower mean squared probability error.
R3 contains 915 and 429 positive endpoints respectively. The R2
counts are 625 and 748. The large frequency shifts matter. A
linear function of positions cannot in general reproduce the
radial threshold or a four-cell lookup. This comparison concerns
the fitted predictors. It cannot show that discretization preserved
all the information in the coordinates.

## How large is the history effect?

Hold the present fixed. Append the same descriptors from 10, 50
and 100 ps earlier. Shuffle those histories together within each
training set for a negative control. Evaluate both fits with the
original test histories. Negative differences favor the history
model over the present alone.

| Horizon | FKBP12 | FKBP25 |
| --- | ---: | ---: |
| 10 ps | +0.000929 | −0.000353 |
| 50 ps | +0.000134 | −0.000347 |
| 100 ps | −0.000028 | −0.000351 |
| 500 ps | −0.000062 | −0.000321 |

At 100 ps the history model improves 4 and 9 of ten 10 ns blocks
respectively. Each block contains 980 complete windows. Omitting
one block at a time gives ranges of −0.000196 to +0.000162 and
−0.000419 to −0.000271. These ranges describe sensitivity to time
segments. Neighboring windows share observations. The reverse
comparisons give −0.000338 and −0.000486. Against shuffled histories
the primary changes are +0.000108 and −0.000211.

After seeing the scores we separated the squared mean error from
the variance of the residuals. In FKBP25 those changes are −0.000302
and −0.000048. The first accounts for about 86% of the forward
difference. In FKBP12 they have opposite signs. We used this check
only to interpret the measurements.

## Decision

No candidate clears the primary reduction of 0.002 on both
proteins, 95% coverage, seven improved blocks per protein and
agreement in direction after reversing the replicas. Secondary
horizons cannot change this decision. Freeze a new independent
study before testing a different event, preparation or model.
Keep the [ATLAS](https://doi.org/10.1093/nar/gkad1084) inputs and
per-frame derivatives under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
The [aggregate checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_prediction_receipts.py)
and [artificial controls](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_fkbp_prediction.py) need no trajectory download.
