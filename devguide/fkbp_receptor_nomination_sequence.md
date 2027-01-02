# Nominate Tyr openings from the receptor before receiving MD windows

Registered on 2027-01-01 from `c103209` under
[PharmacophoreMT #225](https://git.uibcdf.org/MolI/pharmacophoremt/issues/225).
The [conditional comparison](archive/fkbp_target_guidance.md) used
the observed open tip. This increment freezes a receptor-only target
and predictions before computing window outcomes. The six local
FKBP12 and FKBP25 ATLAS replicas were already inspected. They are
development data. A separate replication requires new trajectories.

## Ten decisions to deliver

1. Freeze six 15 ns strata starting at 5, 20, 35, 50, 65 and
   80 ns in each R2/R3 of both proteins. In each stratum take
   the first 500 ps grid point with a valid starting class,
   Tyr tip clearance at most −0.005 nm, and an Asp limiting
   atom. Require a complete 500 ps future window in its
   stratum. Exclude any window whose start or future lies less
   than 1 ns from a previously scored #223 or #224 reserve
   start in that replica. Keep empty strata in the input
   inventory. Use only the starting coordinates for eligibility.
2. Reopen the raw parent coordinates and verify nm/Å eligibility,
   timing, alignment and witnesses. Freeze an isolated parent
   package with topology, reference, fixed class centers and
   selected parent snapshots. The predictor accepts this
   package and has no trajectory input.
3. Nominate a point by rotating the blocked Tyr O–H unit vector
   around the CZ→OH axis on a fixed-coordinate receptor. Use
   the twelve angles −10°, +10°, …, −60°, +60° and project
   0.30 nm from the oxygen. Require at least +0.005 nm of
   clearance from protein heavy atoms other than the blocked
   Asp CG/OD1/OD2. Among those tips choose the best remaining
   clearance when the three Asp atoms are restored and break
   ties by the declared angle order. Abstain if every tip
   fails the first gate. Save both margins and the raw angular
   rule for replay.
4. Retain the blocked static model as the no-opening control.
   Compare the first admissible and clear placements in the
   24-trial MolSysMT library, the same library ordered toward
   the nominated point and 24 target-guided torsion trials.
   Use the #224 two-round algorithm. Sort guided and reordered
   library candidates by distance after the geometry and
   positive-clearance gates. Use original order for ties.
   Retain up to three per arm, with minimum 0.025 nm separation
   between retained tips. With no nomination the target-guided
   arms abstain. Report the 12 virtual probes separately from
   generated structures. Score the unrefined proposals for
   this experiment.
5. Record candidate coordinates, class assignments, budgets,
   rankings and abstentions. Commit their receipt, hashes and
   source before opening future MD frames.
6. Use a 500 ps future window at the 10 ps source cadence, with
   observed opening defined by a run of at least two consecutive
   frames each with clearance at least +0.005 nm. Retain the
   complete paired cohort before scoring. All eligible blocked
   starts contribute, including those without a qualifying run.
7. A recovered window must have at least one selected tip within
   0.05 nm of a frame in a qualifying run. Report distances
   of 0.025 and 0.10 nm as sensitivity checks. Count class
   agreement among those same-frame spatial hits using the
   frozen three-donor directional representation. Report the
   number of windows with any admissible suggestion, hits,
   false alerts on no-opening windows and misses on opening
   windows. A missed future opening can coexist with an alert
   to the wrong position.
8. Reopen the held future windows directly from the source
   archives and verify timing, alignment, margins and class
   assignments against both unit routes. Independently verify
   the committed candidate coordinates, clearances and receiver
   decisions. Keep counts grouped by protein and replica.
9. Execute the worked example with a spatial hit or the closest
   miss, and a blocked control. Preserve the committed blind
   interface, scientific tests, raw outputs and readback checks.
10. Register independent input requirements for replication.
    A new trajectory needs a mapped donor and blocker, atom
    order and units, preparation provenance, periodicity and
    cadence compatible with the registered receiver, and
    outcome custody until nomination is frozen. Use the
    development counts to decide what merits further study.

## Decisions

| Milestone | Observed result |
| --- | --- |
| 1 | All 24 time strata supply an eligible blocked parent using only start information. |
| 2 | Both unit routes agree. The isolated package with fixed class centers and no trajectories was committed at `aee5285`. |
| 3 | All 24 parents yield a virtual nomination. Twenty-two choose one of the two angular limits. |
| 4 | The two library rankings retain 64 distinct slots each and the guide retains 72. Both searches evaluate 24 structures per parent. |
| 5 | Locked positional proposals, classes and coordinate digests at `9059085` before reading endpoints. |
| 6 | Eight future windows have a qualifying opening and 16 have none, including all six FKBP12 R2 windows. |
| 7 | All active methods alert in all 24 windows. None matches at 0.05 nm. At 0.10 nm the two library rankings recover three windows and the guide recovers one. One library window also matches the class. |
| 8 | Independently checked 1,176 parent and proposal coordinates and all 1,200 future frames. Results are available by protein and replica. |
| 9 | [Run record](archive/fkbp_receptor_nomination.md), [validation case](../docs/content/validation/fkbp_receptor_nomination.md) and [executed cookbook](../docs/content/cookbook/fkbp_receptor_nomination.ipynb). |
| 10 | [Elastic nomination and independent replication](pending_proposals/fkbp_elastic_nomination_replication.md) records the next comparison and outstanding source qualification. |
