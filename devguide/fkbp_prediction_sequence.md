# What information does the pharmacophore label discard?

2026-12-31, Liliana M. Moreno-Vargas. [#218](https://git.uibcdf.org/MolI/pharmacophoremt/issues/218)
follows [#217](archive/fkbp_cores.md) and the
[pharmacophore MSM plan](pharmacophore_msm_plan.md). Register the
comparison at `b86f998` before calculating the new scores. All six
protein-only ATLAS trajectories have been examined. This is a
development study. Keep FKBP12 E60Q and mouse FKBP25 separate.
No new molecular claims, ligand dynamics or external test set.

## Ten decisions

1. **Review independent pose inputs.** Preserve the [protein,
   ligand and pocket audit](pending_proposals/fixed_pose_panel.md#consumer-review-before-selection--2026-12-31)
   on the six registered targets. Check its graph and shell logic on
   artificial controls. This separate application has no role in fitting.
2. **Freeze the blind choices.** [Commitment](pending_proposals/fixed_pose_panel.md#committed-decisions--2026-12-31)
   on all 18 slots. Independently replay the two filters and bound
   possible gains and losses before release. On delivery verify
   the digest, original masks, ranks and identities, then use the
   unchanged receiver and report paired counts per target. Keep
   the full denominator and the provider dependency visible.
3. **Reconstruct the observations.** Use both [unit replays](archive/fkbp_transfer.md#shared-run-on-ixtlilton)
   at all 10,000 positive 10 ps times per trajectory. Check all
   R1 directional centers' assignments, the third projected Tyr
   event (distance to its original target ≤0.10 nm and signed
   clearance >0), and physical times against the original arrays.
   Use the raw four classes including remote observations. Stop
   on gaps, ties, duplicate centers, missing data or inconsistent
   provenance rather than joining incomplete intervals.
4. **Separate time windows.** Give all models the same origins from
   110 ps through the last time with an observed endpoint at +10,
   +50, +100 (primary) or +500 ps. Fit only on R2. Within it use
   expanding prefixes of 40, 60 and 80 ns for model selection. In
   each fold, the origin, previous 100 ps and future endpoint must
   lie inside the training prefix or the subsequent 20 ns validation
   block, respectively. No window may straddle a split. Refit once
   using all eligible R2 times. Evaluate on R3.
5. **Controls and raw class.** Use the training endpoint frequency,
   present event carried forward, event-conditioned and class-conditioned
   empirical endpoint rates. Check a regularized one-hot class model
   against the latter. Require at least 50 training samples of each
   current class and event value, and both endpoint outcomes, including
   in folds. Stop for insufficient support. No label extrapolation.
6. **Recover boundary information.** Compare the class model with a
   one-hot ordered (winner, closest face rival) pair plus depth per
   winning class. Use the [bisector distance](fkbp_core_sequence.md#ten-decisions).
   Tolerance for equal nearest faces is 1e−10 nm. Count rival support.
   Check the rival with a different formula and after relabeling.
   Use training-only standardization and L2 logistic regression
   (unpenalized intercept, Newton–Cholesky, tolerance 1e−10, 100
   iterations, C = 0.001, 0.1, 10) for every fitted feature set.
   Minimize pooled validation Brier score. Prefer smaller C within
   1e−12. Fail on nonconvergence. Apply no post-hoc recalibration.
7. **Separate geometry from the event definition.** Fit the 21
   coordinates (three projected points, three margins and three
   signed directions scaled by 0.10 nm), the event geometry alone
   (third target radial displacement, margin and event bit), and
   the 21 coordinates with displacement and event bit. This last
   representation defines the fixed present for the memory test.
   A linear predictor of Cartesian positions lacks a radial term.
8. **Look for memory at fixed present.** Append the same 23
   features at 10, 50 and 100 ps in the past. For the negative
   control permute whole history rows only within each fitting
   set (NumPy default RNG, seed 218), holding present features,
   endpoints and evaluation histories fixed. Tune separately.
   Include synthetic processes with and without predictive
   history. Never use future labels to select an origin.
9. **Measure stability.** Compute paired Brier differences on the
   same times. Lower is better. Include all eligible windows for
   the main score. Report ten contiguous 10 ns evaluation blocks
   with windows wholly inside each, numbers improved, and the
   range when leaving one block out of the pooled internal windows.
   These are sensitivity checks, without independent-sample error
   bars. Exchange R2 and R3 and rerun tuning and fitting as a
   sensitivity analysis, preserving R1. Save per-origin predictions
   and check their independently reconstructed summaries in both units.
10. **Decide what merits replication.** Compare boundary versus
    empirical class, continuous versus empirical class, fixed
    present versus both empirical class and current-event rate,
    and history versus both fixed present and shuffled training.
    To advance any contrast require ≥95% of all possible forward
    windows, Brier decrease ≥0.002 at 100 ps on both proteins,
    improvement in ≥7/10 blocks each, and the same direction in
    both reversed comparisons. Require both contrasts for a joint
    decision. Secondary horizons cannot rescue failure. Even a pass
    only motivates fresh data. Document portable cookbook examples
    and any unfinished external handoff. No choice of MSM lag, basin,
    screening model or public default follows from these tests.

## Decisions

| Step | Finding |
| --- | --- |
| 1 | No identical nonempty heavy skeleton in 30 comparisons. Local similarity remains possible. |
| 2 | Nine returns, nine unavailable. Both filters abstain on three misses and select rank one six times. [After disclosure](pending_proposals/fixed_pose_panel.md#paired-result-after-disclosure--2026-12-31) every method recovers 5/9. |
| 3 | All 60,000 observations, labels and events agree with the retained transfer experiment on both unit routes. |
| 4 | Every 100 ps prediction uses 9,980 common origins. Each of ten internal blocks retains 980 windows. |
| 5 | Empirical class Brier scores are 0.080610 and 0.041983. Carrying forward the present event gives 0.152505 and 0.078156. |
| 6 | Class, depth and rival change the primary errors by +0.000075 and −0.000172 relative to empirical class. |
| 7 | The continuous predictors change the same errors by +0.000863 and −0.000227. Geometry with the event bit and radius gives +0.000866 and −0.000333. |
| 8 | Adding history changes error by −0.000028 and −0.000351 relative to fixed present. Against shuffled training the changes are +0.000108 and −0.000211. |
| 9 | History improves four and nine blocks against present. Reversal preserves the sign on the whole series. Reopening 176 forecasts and 304 pairs of unit arrays reproduces the results. |
| 10 | No representation passes. Retain raw empirical rates for this event and require independent evidence for kinetics. |

[Scores and blocks](evidence/fkbp_prediction_20261231.json) ·
[Measured case](../docs/content/validation/fkbp_prediction.md) ·
[Run record](archive/fkbp_prediction.md). The error decomposition in
the case is descriptive and was added after inspecting the scores.
