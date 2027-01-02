# Do Tyr rotamers reproduce recurring FKBP pharmacophore openings?

Registered at `457d823` on 2027-01-01 for
[PharmacophoreMT #220](https://git.uibcdf.org/MolI/pharmacophoremt/issues/220).
Follow the [guided experiment](archive/fkbp_elastic_opening.md).
An inventory of the earlier projected arrays found adjacent
blocked-to-clear openings for the first Tyr donor in all six
replicas. Use that donor (Tyr26 in FKBP12 E60Q and Tyr30 in
mouse FKBP25). Apply the previous projected-point and exclusion
definitions. The endpoint is a geometric opportunity in the
protein-only trajectory.

## Ten milestones

1. **Count recurring openings.** At 10 ps identify consecutive
   observations with clearance ≤−0.005 nm then ≥0.005 nm. Keep
   the directional class before and after as evidence. R1 supplies
   candidate pairs and R2/R3 supply counts only.
2. **Decompose the motion.** Reopen the R1 candidates and align to
   the existing pocket reference. Hold the identity of the heavy
   atom limiting the blocked point fixed. Decompose the clearance
   change into translation of the donor O, change of its 0.30 nm
   direction vector and movement of this heavy atom. Average each
   term over all six orders. Measure the additional change from
   switching to the true nearest heavy atom at the endpoint.
3. **Freeze representative cases.** Within each protein and each
   dominant contribution, choose the candidate nearest the median
   three-component contribution vector. Prefer earlier observations
   for ties. Exclude a pair sharing either structure with a case
   already chosen, in order donor translation, rotation and blocker.
   Retain up to six cases, including any empty strata. Freeze before
   sampling. R1 targets and the earlier unit branches must agree.
4. **Control the structure and atom axis.** Reproduce both points
   and their limiting atoms from the source XTC files. Detect
   ambiguous or missing topology. Measure the observed Tyr chi1,
   chi2 and C–O torsion. Check periodic angular differences with
   rigid transforms and a single-factor synthetic opening.
5. **Establish a local upper comparison.** On each unchanged MD
   parent, use MolSysMT to set the three Tyr torsions to those of
   the observed successor. Measure the result as an oracle using
   the answer. Keep it outside the equal-budget alternatives.
6. **Compare matched elastic directions.** Use Cα mode ranks
   0, 2, 5, the same 12 Å ANM and component interpolation as
   in #219. Generate four directions at 0.4 Å Cα RMS using
   normalized Gaussian vectors from seed 220. No endpoint guides
   the directions. Preserve every draw and the original parent.
7. **Compare local and combined proposals.** Use up to 32 checked
   MolSysMT library attempts and the first two alternatives by its
   steric ranking on the original parent. With each alternative
   apply its chi1 and chi2 and test the parent's hydroxyl torsion
   and the same angle plus 180°. Apply the same four torsion choices
   on the same four elastic samples for the combined arm. Check
   the achieved angles and constant atoms. Missing rotamers and
   provider refusals leave explicit unavailable slots.
8. **Measure and recheck finite relaxation.** Screen each proposal
   for a clear tip within 0.05 nm of the MD destination, a maximum
   heavy bond change of 0.03 nm, no new heavy pair at or below
   0.10 nm, and all three plausible X–H lengths as in #219.
   Also report clearance, destination class and individual
   witnesses. Apply the same 60-iteration OpenMM minimization
   to the parent and slot zero of each arm. Track convergence.
   Preserve original proposals that fail or are unavailable.
9. **Evaluate matching budgets and robust claims.** Count results
   per parent out of four opportunities in each arm, with separate
   tallies of measured and available slots. Compare the relaxed
   first choices and parent on the same questions. Reopen the
   saved arrays, check geometry with an independent projection
   and track membership at 0.025, 0.05 and 0.10 nm.
10. **Keep a reproducible study.** Publish the executed cookbook,
    the input and run manifests, test results and any provider
    feedback. Interpret differences by donor and blocker mechanism.
    The retained trajectories are development data.

## Decisions

| Milestone | Observed result |
| --- | --- |
| 1 | FKBP12 registers 208, 170 and 223 openings. FKBP25 registers 130, 160 and 257. |
| 2 | Both R1 samples contain all three dominant terms. All selected blockers belong to Asp37 or Asp41. Three changes of nearest atom reduce the clearance gain. |
| 3 | Six selected pairs with distinct source positions. The selection replay produces identical bytes. |
| 4 | Source identities, times, projections and axes check. The independent torsion calculation agrees with the provider on the applied angles. |
| 5 | Copying the observed Tyr torsions produces two clear points. One matches within 0.10 nm but none within 0.05 nm. All six MD destinations pass the stricter criteria. |
| 6 | Twenty-four matched elastic directions. All tips remain obstructed and all structures fail the recorded steric or bond criteria at 0.4 Å. |
| 7 | Local moves clear 14 of 24 tips, with seven also meeting the structural limits. Combined moves clear 17 of 24 tips, with zero also meeting the structural limits. |
| 8 | At the 24 finite relaxation endpoints all pass the structural limits. Two local and three combined tips are clear. Every run stops at the iteration budget above tolerance. |
| 9 | No proposal reaches the observed open point within 0.025, 0.05 or 0.10 nm under all acceptance checks. The 114 readback checks agree. |
| 10 | [Executed recipe](../docs/content/cookbook/fkbp_rotamer_comparison.ipynb), [case](../docs/content/validation/fkbp_rotamer_comparison.md) and [retained evidence](archive/fkbp_rotamer_comparison.md). |
