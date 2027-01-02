# Which movements reproduce the six observed FKBP openings?

Registered at `b888f9b` on 2027-01-01 under
[PharmacophoreMT #221](https://git.uibcdf.org/MolI/pharmacophoremt/issues/221).
Keep the [six fixed targets](evidence/fkbp_rotamer_targets_20270101.json)
from [#220](archive/fkbp_rotamer_comparison.md). The transfer uses the
observed destination geometry. It tests which coordinate changes suffice
under a counterfactual and how the starting environment changes the result.

## Ten milestones

1. **Verify the six pairs.** Check the retained #220 manifest, frozen
   target digest, topology, coordinates, source structure indices, times,
   clearance, limiting atoms and directional labels. Use the same three
   donor axes and exclusions. Preserve the atoms outside the edited groups.
2. **Define independent torsion interventions.** Use the first Tyr and
   the Asp limiting its blocked target. Set named Tyr χ1, χ2 and hydroxyl
   torsion and named Asp χ1, χ2 from the observed endpoints through
   MolSysMT. Test exact fixed atoms, periodic angle wrapping and realized
   torsions. Preserve the Asp OD1 and OD2 correspondence.
3. **Factorial test on the blocked scaffold.** Measure the original
   blocked parent, destination Tyr torsions alone, destination Asp torsions
   alone and both together. Compare distance to the observed tip, clearance,
   directional class and structural filters.
4. **Reverse the test on the observed open scaffold.** Start from the
   measured open structure and substitute blocked Tyr, blocked Asp or both.
   Keep the unedited open endpoint. Treat changes elsewhere in the protein
   as part of the two observed backgrounds. Record what this controls.
5. **Check which Asp oxygen defines the result.** On the blocked scaffold
   with destination Tyr torsions, evaluate a separate intervention using
   the destination OD2 angle as the target for the named OD1 quartet.
   Preserve the primary named-atom route regardless of outcome.
6. **Transfer local backbone placement.** In the same fitted pocket,
   position the whole Tyr and Asp residues using a least-squares rigid
   fit of their N, CA and C atoms onto the observed destination triads.
   Do this with blocked and destination torsions. Preserve all coordinates
   outside the two residues. Measure boundary bonds as well as internal
   geometry. These geometric controls may introduce peptide distortions.
7. **Compare like outcomes.** Apply the #220 cutoffs on a common parent
   baseline. Require positive clearance, tip distance ≤0.05 nm, mapped
   heavy bond changes ≤0.03 nm, no new heavy pair at or below 0.10 nm
   and plausible lengths for all three X–H bonds. Keep the 0.025 and
   0.10 nm sensitivity results, observed class agreements and exact
   witnesses. Calculate the four-cell interaction contrast in clearance
   in each observed environment.
8. **Track relaxation of four matched structures per pair.** Use the original
   blocked structure, the joint torsion intervention, the joint intervention
   with local placement and the actual open observation. Use the same dry
   MolSysMT/OpenMM model and CPU route as #220, with at most 240 L-BFGS
   iterations and a 10 kJ/mol/nm force criterion. Report failures, force
   measures and convergence separately. Keep every pre-relaxation endpoint
   and the unedited MD reference for scoring.
9. **Verify the results independently.** Reopen each numeric endpoint,
   check its independent projection and realized angles, and compare a
   second geometry run from the same immutable inputs. Report geometry
   before and after relaxation on the same denominators and note which
   criteria change. Keep the six MD pairs as development material.
10. **Retain a working case.** Save the atom-mapped data, report and checksums
    in the shared run. Execute a source-independent cookbook on its portable
    projection with a positive case and an adverse case. Share measured
    provider feedback as appropriate. Update the roadmap and owning issues.

## Decisions

| Milestone | Observed result |
| --- | --- |
| 1 | The six inherited pairs agree with the original structures, identities and projections. The blocked-to-open observations retain their labels and distances. |
| 2 | All named torsions reproduce on independent readback. Atoms outside the edited axes remain fixed on both backgrounds. |
| 3 | On the blocked background, Tyr, Asp and both clear 2, 1 and 3 tips of six. Zero destination matches at 0.05 nm. |
| 4 | On the open background, returning Asp to its blocked torsions preserves all six open targets. Returning Tyr to its blocked torsions leaves two clear tips and zero matches. |
| 5 | The OD2 phase sensitivity changes some individual clearances by up to 0.03213 nm. It preserves the joint match and clearance counts. |
| 6 | Five joint placement tips are clear. The FKBP12 blocker case passes all tests with 0.04285 nm target error. Three placements fail the structural screen. |
| 7 | Clearance interactions are negative on the blocked background for all six cases. On the observed open background the signs vary. |
| 8 | All 24 finite dry relaxations are unconverged. They close all six actual open controls as well as the intervention endpoints. |
| 9 | The 90 endpoint checks agree. The nm and Å input policies reproduce all 66 direct structures within 1.78e−15 nm and preserve their decisions. |
| 10 | [Executed lesson](../docs/content/cookbook/fkbp_coupled_motion.ipynb), [measured case](../docs/content/validation/fkbp_coupled_motion.md) and [run](archive/fkbp_coupled_motion.md). |
