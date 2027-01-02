# Can local minimization preserve both FKBP pocket controls?

Registered on 2027-01-01 at `a52148d`, under
[PharmacophoreMT #222](https://git.uibcdf.org/MolI/pharmacophoremt/issues/222).
Use the six fixed FKBP pairs from the [coupled study](archive/fkbp_coupled_motion.md).
That dry whole-protein workflow closed all six observed open
controls. This study calibrates atom mobility as a geometric
refinement condition for these structures.

## Ten milestones

1. **Bind the control inputs.** Recheck #221 and #220 manifests.
   Reuse all six blocked and open coordinate pairs with the source
   atom axes, directions, tip, clearance, nearest heavy atom and
   dimensional thresholds. Reproduce the positive and negative
   controls before any minimization.
2. **Build four paired mobility policies.** Use the union of the
   existing distal Tyr and Asp torsion atom sets, the complete two
   residues plus their immediate peptide-linked neighbors, the
   same two segments with protected atoms fixed, and all atoms.
   The protected set is the first mapped donor pair, both observed
   limiting heavy atoms and the original seven pocket alignment
   anchors. Use the same mask for open and blocked starts and for
   the placements. Record the atom indices and crossing bonds.
3. **Keep the mechanical comparison matched.** Use MolSysMT
   `potential_energy_minimization` with an explicit `mobile_selection`
   and the unconstrained, dry, nonperiodic AMBER14 recipe. Use a
   one-thread OpenMM CPU. Log source-to-particle correspondence,
   force definition and the effective settings. Compare with the
   archived whole-protein constrained recipe as historical context.
4. **Measure the paired controls.** Use a 160-iteration L-BFGS
   cap and 10 kJ/mol/nm criterion for each of the 48 primary
   attempts. Track every endpoint, stop reason and failure.
   Keep original coordinates unchanged. Verify each fixed atom
   against its starting coordinates.
5. **Score position and continuity.** Use the #221 tip radius
   and structure criteria relative to each pair's original blocked
   reference. Keep tip error, clearance, class and limiting heavy
   atom. Record crossing peptide bonds and whole-protein checks.
   Use 0.05 nm as the primary radius, with 0.025 and 0.10 nm as
   descriptive alternatives. Track force convergence separately.
6. **Calibrate before using the candidates.** At 160 iterations
   an eligible mask retains all six open observations as
   admissible matches and all six blocked observations with
   clearance ≤0 and admissible geometry. Both maxima include
   a 0.02 nm limit on movement of the alignment anchors.
   Only the two peptide-segment masks can qualify for placement
   refinement. Prefer segments without protection when both pass.
7. **Challenge the selected policy with more iterations.** Rerun
   the selected mask from the original 12 control structures at
   320 iterations. Require the same gate at both budgets. If
   neither mask qualifies or the repeat fails, preserve the
   failure and withhold placement relaxation. Convergence is
   required for a fully minimized claim.
8. **Use the calibrated protocol on fixed interventions.** If the
   gate passes, apply exactly the chosen 320-iteration protocol to
   all six `placed_11` structures from #221. Keep all starting
   candidates, including distorted seams. Assess whether the
   initially matched candidate stays clear and whether any
   previously inadmissible candidate becomes admissible and matches.
9. **Independently reopen the structures and receipts.** Recompute
   tip geometry, bond and contact thresholds and peak seam changes.
   Verify the mobile masks, axes, fixed coordinates, denominator,
   gates and available refinement attempts. Include analytical
   checks for crossing and unchanged bonds.
10. **Retain and share evidence.** Save the input identities, full
    outcomes, independent replay and cookbook. Report provider
    feedback on [MolSysMT #832](https://git.uibcdf.org/MolI/molsysmt/issues/832)
    and relate qualification to the [FKBP plans](flexible_receptor_plan.md).

## Decisions

| Milestone | Observed result |
| --- | --- |
| 1 | All 12 original controls reproduce their class, projected point, heavy blocker and expected open or blocked geometry. |
| 2 | Paired masks contain 19, 95–105, 90–101 and 1,665–1,904 mobile atoms. Fixed atoms agree exactly. |
| 3 | The tested AMBER14 recipe gives zero constraints, no periodicity and an identity source-to-particle map. |
| 4 | Completed every primary control. All six open distal runs converge and all six close. |
| 5 | Open and blocked states survive together only with the protected segments. The six blocked all-atom controls fail the anchor drift limit despite staying blocked. |
| 6 | Protected segments pass all 12 geometric controls at 160 iterations, with 11 converged. |
| 7 | All 12 controls pass and converge at 320 iterations. |
| 8 | Every placement converges and passes the structural criteria. The 0.05 nm tally stays at 1/6. The 0.10 nm tally rises from 1/6 to 3/6. |
| 9 | Independently verified 66 outputs. The largest projected-point discrepancy is 8.78e−15 nm. |
| 10 | [Executed recipe](../docs/content/cookbook/fkbp_local_calibration.ipynb), [measured case](../docs/content/validation/fkbp_local_calibration.md) and [run](archive/fkbp_local_calibration.md). |
