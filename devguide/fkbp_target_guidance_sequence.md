# Can a positional target help recover observed FKBP openings?

Registered on 2027-01-01 at `3ebba16` under
[PharmacophoreMT #224](https://git.uibcdf.org/MolI/pharmacophoremt/issues/224).
The [previous study](archive/fkbp_protection_ablation.md) retained the
full alignment, blocker and donor protection for a new comparison.
Use two proteins and two replicas per protein from the same ATLAS
dataset. The destination Tyr tip is disclosed to the guided arms.
The question is conditional reconstruction of a known feature position.

## Ten milestones

1. **Reopen the previous reserve.** Verify its full coordinate
   manifest, recorded selection and the source unit comparison.
2. **Freeze eight more paired controls.** Use the previous adverse
   and open clearance cutoffs of −0.005 and +0.005 nm, valid classes,
   an Asp blocker at the start and consecutive 10 ps frames.
   Exclude starts within 1,000 ps of any earlier #223 reserve start
   in the same replica. Choose two central pairs per replica by the
   prior median rule with the same spacing. Require all eight and
   commit their coordinates' digests and source times before scoring.
3. **Repeat the paired control test.** Apply the same two peptide
   segments with A, B and D fixed, using the blocked Asp for both
   coordinates. Use a 320-iteration cap and 10 kJ/mol/nm mobile
   force tolerance. Treat convergence and the prior geometry gate
   as prerequisites for refining proposals in each case.
4. **Enumerate the common library.** Use MolSysMT's 24 joint Tyr–Asp
   combinations from the blocked structure and retain all 24 with
   its 0.04 nm overlap setting. Preserve its first three as the
   steric baseline and document any unavailable slots.
5. **Reorder that same library.** Sort measured candidates by
   admissibility, then clearance above zero, then Euclidean Tyr
   tip error. Resolve ties by the provider order and keep three.
6. **Generate 24 guided trials.** Start from three Tyr and two Asp
   torsions in the blocked structure. Use two rounds of ten signed
   ±10° probes and two line trials at the full and half damped
   least-squares step. The four residuals are Cartesian Tyr tip
   error and a clearance shortfall below +0.005 nm. Use damping
   of 0.05 nm/radian, bound each step to ±30° and offsets to ±60°
   from the parent. Divide by the realized offset span. A probe
   missing measured geometry contributes zero derivative for that
   column. Choose the next center by lowest squared residual among
   the current center and admissible trials, preserving order for
   ties. Rank all trials by milestone 5 with trial order for ties.
   Use only the disclosed tip from the open observation in guidance.
7. **Check specificity and denominators.** Use the same library
   and positional sort for a displaced target 0.30 nm along the
   first coordinate axis. Report its fits to both positions.
   Use 0.05 nm as the primary radius and 0.025 and 0.10 nm as
   sensitivity checks. Count top-three hits as both individual
   poses and destinations recovered. Count the full populations
   for a separate support comparison. Measure distinct aligned
   tips to 0.000001 nm resolution.
8. **Refine first-ranked placements.** On cases whose controls pass,
   refine the first slot of each arm under the full mask. Fix its
   donor, blocker and alignment atoms at the candidate positions.
   Reuse identical coordinates across arms. Keep denominators,
   convergence and geometry failure reasons alongside tip recovery.
9. **Check the coordinate readback.** Recompute tip distance,
   clearance, admissibility and torsions independently. Confirm
   ranks, sampling budgets, selections and control gates. Test the
   guided search and reserve filter on small reproducible inputs.
10. **Retain a worked comparison.** Execute a cookbook with the
    individual ranks, paired controls and a stringent radius.
    Preserve inputs, raw endpoints, checksums and a compact result.
    Record the remaining limits on prediction and transfer.

## Decisions

The experiment is registered. Measurements and interpretation are pending.
