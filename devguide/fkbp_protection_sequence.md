# Which pocket protections transfer across FKBP replica controls?

Registered on 2027-01-01 at `e4996ee` under
[PharmacophoreMT #223](https://git.uibcdf.org/MolI/pharmacophoremt/issues/223).
Use the [local calibration](archive/fkbp_local_calibration.md) and its
six R1 pairs for development. Both other replicas of each
protein have been studied, but their paired open and blocked
observations have not been tested under local minimization.
Treat this as a within-dataset transfer study.

## Ten milestones

1. **Reopen development controls.** Verify the prior three
   manifests and all six R1 coordinate pairs. Recover the two
   peptide-linked segments, initial ligand-position probe, atom
   order and registered criteria. Use the same dry unconstrained
   AMBER14 and one-thread CPU minimization.
2. **Define protections without the open target.** Use the initial
   Tyr O and H (D), Asp CG, OD1 and OD2 (B) and seven pocket
   alignment Cα atoms (A). Identify Asp by the limiting atom of
   the blocked Tyr tip. Use the same source indices on the open
   and blocked coordinates. Count only protection atoms inside
   the peptide segments as newly fixed. This redefines the
   blocker protection from #222.
3. **Freeze replica pairs.** For each protein and R2/R3 use the
   first Tyr donor and the previous adjacent-frame clearance
   thresholds (≤−0.005 and ≥0.005 nm). Require an Asp blocker at
   the start and valid classes at both ends. Among eligible
   pairs select the two closest to the median of the two margins
   and the tip displacement magnitude, keeping at least 1,000 ps
   between their starts. Use earlier times for ties. Reopen the
   MD coordinates and write both branch hashes before evaluating
   the mask on these pairs. Record coverage and any shortages.
4. **Measure every protection subset on R1.** Test all eight
   combinations of D, B and A against the same two peptide
   segments in all six paired controls. Use a 320-iteration cap
   and 10 kJ/mol/nm mobile force tolerance. Distinguish
   convergence, fixed atoms, continuity, clearance, tip error
   and class. Disclose that a donor pin also pins the observed
   tip when all alignment anchors stay fixed.
5. **Choose a policy on development only.** Require every R1
   open and blocked control to pass the #222 geometry and
   anchor gate and the mobile force criterion. Among passing
   masks choose the lowest sum of newly fixed atom counts over
   the six cases, then fewest groups, then alphabetical order
   of the names. Record the complete table before opening the
   transfer comparisons. Keep the full mask as the reference.
6. **Transfer to the reserved pairs.** Apply the locked mask and
   full mask to the eight pairs before considering any generated
   candidate. Avoid duplicate runs when the masks coincide.
   Preserve every denominator. Report eligibility, failures,
   anchors, force and geometry per protein and replica. Do not
   change the locked mask after seeing transfer.
7. **Generate bounded coupled placements.** Use only the
   blocked observations. Sample the joint Tyr and Asp rotamer
   choices from MolSysMT with up to 32 attempts and retain its
   first three by steric ranking. Retain missing slots and
   the original atom map. Keep both local residues' backbones
   and all external atoms fixed during generation. Compare
   accessibility and matching on the same 24-slot budget.
8. **Evaluate refinement against the controls.** If the locked
   policy preserves every reserved control and reaches the force
   threshold, refine the available candidates with that mask.
   Report both stages. If the policy fails transfer, keep every
   original placement and report the remaining refinement as
   unqualified. Do not substitute a mask selected on the
   reserve results.
9. **Independently check readback.** Reopen inputs and endpoints,
   reconstruct projection, seams, exact fixed atoms and all
   decisions independently. Verify preservation of the reserved
   declaration and the selection made on R1. Test numerical and
   placement edge cases. Preserve convergence and unavailable
   rows in the same denominators.
10. **Deliver reproducible evidence.** Execute a cookbook and
    retain the original inputs, outputs, versions and hashes in
    shared storage. State which groups were needed under these
    masks and whether transfer passed. Share implementation
    findings on [MolSysMT #832](https://git.uibcdf.org/MolI/molsysmt/issues/832)
    and record the next independent comparison.

## Decisions

| Milestone | Observed result |
| --- | --- |
| 1 | All six inherited R1 pairs reproduce their original geometry. The same 320-iteration local recipe is used for all masks. |
| 2 | The blocked-start Asp identity determines the same three atoms on both endpoints. A fixes one otherwise mobile anchor per pair. |
| 3 | Two openings per R2/R3 and protein, with eight total. Their source times, map and coordinate digests were committed before scoring. |
| 4 | All 96 R1 minimizations converge. Only the B and D and the full mask pass all twelve geometry controls. |
| 5 | B and D fixes five extra atoms per pair and is locked before reserve minimization. |
| 6 | The locked mask passes 7/8 blocked and 6/8 open controls. The full reference passes 8/8 and 8/8. All three failures exceed 0.02 nm anchor movement. |
| 7 | The joint library completes 24 combinations per parent and produces 24 ranked slots. Seven are clear; none match at 0.05 nm. |
| 8 | The locked mask fails the reserve gate. The unrefined proposals remain the measured branch. The two loose matches at 0.10 nm belong to one target and have the same tip. |
| 9 | Independent readback verifies all 152 coordinate endpoints and the staged decisions. |
| 10 | [Cookbook](../docs/content/cookbook/fkbp_protection_ablation.ipynb), [validation case](../docs/content/validation/fkbp_protection_ablation.md) and [evidence](archive/fkbp_protection_ablation.md). |
