# Ten follow-ups to the first molecular partition

Frozen against `db67c53` on 2026-12-31. Owner Liliana M. Moreno-Vargas.
[The previous receipt](ensemble_validation_sequence.md#measured-decisions)
and [kinetic plan](pharmacophore_msm_plan.md) set the limits.
The new [#216 experiment](https://git.uibcdf.org/MolI/pharmacophoremt/issues/216)
uses [ATLAS](https://doi.org/10.1093/nar/gkad1084) noncommercial data.
We reviewed sequences, archive inventory and topology before scoring.
Keep licensed inputs and derived trajectories in shared storage.

## Molecular design

1. **Atom identity.** Check both legacy TPRs against the supplied
   protein PDB and XTC, including counts, time zero and a direct
   XTC probe. Test the [MolSysMT #830](https://git.uibcdf.org/MolI/molsysmt/issues/830)
   boundary. Keep the producer order assumption visible. An
   independent decoder can falsify an order without certifying the
   fitted subset. Keep graph-based donor recognition disabled here.
2. **Directional observations.** Use the three mapped X–H donors and
   all heavy exclusions as in [#212](archive/fkbp12_ensemble.md).
   Store the signed unit vector of each bond in aligned coordinates.
   Use local pocket and whole-chain fits separately. Keep the local
   12-component descriptor as baseline. Add the nine signed components
   scaled by 0.10 nm. Fit four centers per representation with the
   earlier seed 592 and 60 iterations. Include a local eight-center
   sensitivity and the seven aligned pocket Cα positions as controls.
3. **Discretization.** Compare the directional four-center labels with
   greedy radius 0.35 nm prototypes in time order, capped at 64.
   Assign the nearest prototype inside the radius. For exact voxel
   keys, bin positions relative to each initial target at 0.4 nm,
   using origins offset by 0.2 and 0.1 nm, plus the signs of the
   three clearances and the largest signed axis per donor. Lock all
   dictionaries after R1. Retain unseen and tied observations, the
   effect of missing windows and the number of supported forecasts.
4. **Predictive check.** Use R1 to fit, R2 to calibrate and R3 to
   test within each system. Predict a clear third target within
   0.10 nm of its own starting position under the local fit at 100 ps.
   Require at least 50 calibration origins per label. Compare Brier
   scores on common windows, with frequency, persistence and a
   shuffled-origin control. Show coverage per method. The primary
   paired difference is directional minus baseline on at least 95%
   of requested origins. A useful reduction here is 0.002 or more.
   Record ten contiguous blocks and remove crossing windows. Keep
   block results descriptive. Inspected 2PPP R3 stays development data.
5. **Kinetic check.** For the directional partition count at 10,
   50, 100 and 500 ps on each replica with Metabasis. Repeat the
   [original gates](ensemble_validation_sequence.md#discretization-and-kinetics).
   Also compare multi-step predictions with direct counts from
   another replica, retention with uninterrupted survival, a history
   predictor with the current label, and reversals on shuffled
   controls. Unsupported rows and missing windows stay visible.
   No validated MSM without replication, mixing and uncertainty.
6. **Independent protein.** Replicate the recipe on the previously
   unscored [3KZ7](https://www.rcsb.org/structure/3KZ7) mouse FKBP25
   trajectories. The starting crystal contains rapamycin. Use a
   global BLOSUM62 alignment with gap open −10 and extension −0.5.
   Pocket Cα positions 26/46/55/56/59/82/99 in FKBP12 correspond to
   deposited residues 135/162/171/172/175/198/216 and ATLAS positions
   30/57/66/67/70/93/111. Separately transfer FKBP12 directional
   centers and probabilities unchanged after fitting homologous
   pocket Cα atoms to the FKBP12 reference. Measure all three
   FKBP25 replicas, assignment distances outside the R1 class
   95th percentile and predictive error. This is a family transfer
   test. A fresh replicate of FKBP12 remains a separate requirement.
7. **Elastic coverage.** Use the original twelve ElastNetMT
   proposals per system at each of 0.1, 0.2 and 0.4 Å nodal RMS,
   no refinement. Keep the original 0.30 Å mapped heavy bond change
   and new 1 Å pair rejection criteria. Report source atom witnesses,
   retained classes within R1 p95 and classes beyond the reference.
   Never count proposals as time observations.

## Application controls

8. **BindingMT handoff.** Under [#214](pending_proposals/fixed_pose_panel.md)
   use [the registration](https://git.uibcdf.org/MolI/bindingmt/src/commit/a07a9c513d9c9c2fdd30699ceabc3f59a131d547/devguide/validation/data/docking_workflows_2026-12-31/slots.json)
   with SHA-256 `cd41d3c42c9f4b3c699dc09f8a96a78dd5ed2fdde63d48785aa5dba0f25c07cf`.
   Preserve all 18 searches and native ranks. Compare the first
   pose, the first with heavy-atom centroid within 0.4 nm of the
   registered box center, and the first satisfying that condition
   plus one directional match. A supplied receptor N–H or O–H
   must point toward a mapped ligand oxygen within 30° of the
   donor–oxygen vector at 0.25–0.35 nm from the donor. All limits
   inclusive. This is an oxygen-position proxy. Preserve native
   order for ties, abstain on no match, withhold for unavailable
   inputs, bind choices to the exact blind ledger before opening
   references. BindingMT owns all searches and positional heavy
   RMSD at 2 Å without fitting or permutations.
9. **Water alternatives.** From [#213](pending_proposals/fkbp51_starting_waters.md)
   enumerate protein alternatives by residue, never mix atoms within
   a residue. Count local ambiguity within 5 Å of ligand, site or
   control across all alternatives. Check heavy contacts below 2 Å
   to ligand and site water, and control retention at 3.5 Å.
   Keep 7APQ B as a conflict. Coordinate review cannot assign
   protonation or qualify solvent dynamics.
10. **Paired evidence and replay.** Under
    [#215](pending_proposals/paired_ensemble_screening.md) test the
    proposed comparison with synthetic independent series. Report
    how power varies with paired discordance at a fixed net 10
    percentage point gain with a two-sided exact 5% test and a
    target of 80% power. Show the expected false-positive budget.
    Keep the original series bootstrap and cost gate for real data.
    Provide offline lessons and adverse cases. Human observation
    and independent assays must remain separate.

## Decisions

The [replay](archive/fkbp_transfer.md) contains the commands,
source record and ownership. [Run the molecular example](../docs/content/cookbook/fkbp_transfer.ipynb)
and [test the application logic](../docs/content/cookbook/fkbp_applications.ipynb).

| Step | What the measurements support |
| --- | --- |
| 1 | The TPR protein subset is consistent with the proposed order. Producer correspondence is unverified. |
| 2 | Three signed donor axes per observation, six replicas, 60,000 positive times, two fits, two unit policies and eight native representative models are preserved. |
| 3 | The intersection of supported windows is 3,484 and 4,910 of 9,990. Keep the effect of missing windows when comparing assignments. |
| 4 | Signed directions miss the 0.002 improvement goal in both systems. |
| 5 | All six directional partitions fail the slow-exit test. Count returns separately. No validated MSM. |
| 6 | Transferred probabilities beat the FKBP12 frequency predictor twice and lose once on FKBP25. |
| 7 | Of 72 unrefined proposals, 50 pass the geometric checks. None adds a new supported class. |
| 8 | [Blind choices](pending_proposals/fixed_pose_panel.md#blind-receiving-contract--2026-12-31) tested on artificial data. Real two-ledger study pending. |
| 9 | [Local alternatives](pending_proposals/fkbp51_starting_waters.md#local-coordinates--2026-12-31) preserve the control. Chemistry and solvent qualification pending. |
| 10 | [Power scenarios](pending_proposals/paired_ensemble_screening.md#precision-check--2026-12-31) measured for independent pairs. Real matched-cost screens and human observation remain open. |
