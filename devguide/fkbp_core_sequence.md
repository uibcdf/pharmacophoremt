# Can brief returns explain the FKBP pharmacophore network?

Frozen on 2026-12-31 against `e156e87` by Liliana M. Moreno-Vargas.
[PharmacophoreMT #217](https://git.uibcdf.org/MolI/pharmacophoremt/issues/217)
follows the [directional comparison](archive/fkbp_transfer.md).
These six ATLAS trajectories are development data. No new trajectories
or slow-state evidence are assumed. Keep the two frozen four-center
directional partitions, physical units and R1/R2/R3 roles. Preserve
both unit replays. Treat a tie or missing observation as a break.
Assess the existing unfiltered assignment, including observations
beyond its R1 distance limits, before introducing a core.

## Ten decisions

1. **Distance to a boundary.** In the 21-component vector of projected
   centers, clearances and signed axes scaled by 0.10 nm, use the least
   distance to any bisector of the winning center. For rival j and
   winner i it is (d²j − d²i) / (2 ||cᵢ − cⱼ||). Check normalized
   distances against an independent projection. Use the R1 lower
   quartile of depth within each label for the near-boundary band.
   Compare exit frequencies inside and outside the band per state.
2. **Excursions.** Compare depths immediately before an exit and at
   origins with no observed exit over 100 ps. Count A–B–A returns
   by duration of the complete intervening run. Preserve terminal
   censoring. Report one and two sample excursions separately and
   how often they enter the competing core.
3. **Causal labels.** A geometric core requires depth at least the
   R1 median for that label and distance at most its R1 95th percentile
   from the center. Contrast raw, core visits only, last core entered,
   two successive observations in the same core, and a two-sample
   confirmation without cores. Confirm at the last required sample,
   never backdate. Noncore observations break confirmation. Reset
   memory at gaps and replica starts. Record carried labels separately
   from observed visits and quantify stale assignments.
4. **False persistence.** Apply the rules to permutations of each
   replica (seed 217) and synthetic four-label processes with self
   probabilities 0.25, 0.5 and 0.99 and uniform other destinations.
   Use 100,000 observations per process, independent core probability
   0.5 and seeds 2171–2173. Check raw analytical 100 ps survival
   and return probabilities. Include an adverse 5% core subset.
   Disallow claims based on slower exits alone, even in a positive
   control. Check exact gap handling with known missing observations.
5. **Sampling.** On the original 100 ps intervals compare observed
   exits with observations at strides 2, 5 and 10 (20–100 ps). Count
   every phase, use identical endpoints, never skip a gap. Compare
   time subsampling before and after two-sample core confirmation.
6. **Kinetic diagnostics.** Check [Metabasis](https://git.uibcdf.org/MolI/metabasis/issues/6)
   counts against enumeration. Keep the [existing support and lag
   criteria](ensemble_validation_sequence.md#discretization-and-kinetics)
   at 10, 50, 100 and 500 ps, including history and cross-replica
   propagation. Show unsupported rows, censoring and relaxation times.
   Require the same grouping on all replicas and reject evidence
   created by the label rule. No validated MSM from this diagnostic.
7. **Predictive utility.** On the fixed third-target event compare
   R2 direct calibration and propagated event probabilities on R3
   at all four horizons with raw direct, frequency and persistence.
   Use at least 50 calibration origins per label. Report coverage
   and scores on common windows, with 10 contiguous blocks at 100 ps.
   The primary comparison is two-sample core versus raw direct at
   100 ps. Require 95% coverage and a Brier reduction of 0.002 in
   both proteins. Report the effect of restricting to core visits
   separately. Never use future core membership to select origins
   for the primary comparison.
8. **Representative models.** Choose one observed R1 medoid per
   geometric core minimizing summed Euclidean distance inside that
   core, earliest structure on ties within 1e−10 nm. Compare with
   the original nearest-center member on R3 within the raw class.
   Reopen native models against the source trajectory. Preserve the
   link to the donor identities, exclusions and actual event.
9. **Elastic reach.** Reopen the 72 [ElastNetMT proposals](https://git.uibcdf.org/MolI/elastnetmt/issues/13).
   Compare their core membership and distance to the closest
   boundary with the reference, respecting the existing geometric
   exclusions. A change in depth is distinct from a new core visit.
   Elastic proposals have no clock.
10. **Blind panel readiness.** Under [#214](pending_proposals/fixed_pose_panel.md)
    check the six registered IDs against prior redocking controls,
    reconcile the three seeds with [BindingMT admission](https://git.uibcdf.org/MolI/bindingmt/src/commit/497239f803b2f3d382e2ad88f391dd1e3293090c/devguide/validation/data/docking_followup_2026-12-31/README.md#admission)
    and distinguish unavailable, empty and missing measurements.
    Keep reference data private and the frozen choices unchanged.
    An entry-level audit cannot rule out protein or series overlap.
    Publish executable examples, including adverse cases.

## Decisions

| Decision | Observed result |
| --- | --- |
| 1 | The near-boundary exit rate exceeds the other rate in 24 of 24 class and replica comparisons. |
| 2 | In R3, 464 of 1,581 and 349 of 1,129 one-sample returns reach the competing core. |
| 3 | Confirmed labels disagree with the current geometry 4,590 and 4,073 times in R3. |
| 4 | Shuffling yields even more uninterrupted confirmed intervals. Rare core hits make independent labels appear slow. |
| 5 | At 20 ps sampling, 629 and 932 R3 windows hide exits seen at 10 ps. |
| 6 | No assignment meets all kinetic checks. Retain the empirical networks. |
| 7 | Direct 100 ps errors increase by 0.001657 and 0.000574 after confirmation. |
| 8 | Eight observed core medoids tie once and otherwise increase mean descriptor distance on R3. |
| 9 | The 50 accepted proposals reach no new core. |
| 10 | No PDB overlap with four controls. Admission pending for all six entries. Both synthetic exchanges replay. |

Read the [run record](archive/fkbp_cores.md), [molecular comparison](../docs/content/validation/fkbp_cores.md)
and [blind audit](../docs/content/validation/blind_admission.md).
[Next comparison](pharmacophore_msm_plan.md#markov-state-models-in-pharmacophore-space)
tests the information contained in a single observation before adding more history.
