# Can elastic modes reproduce an observed FKBP pocket opening?

Registered 2027-01-01 at `161e942` for [#219](https://git.uibcdf.org/MolI/pharmacophoremt/issues/219).
Follow the [flexible receptor plan](flexible_receptor_plan.md), the
[retained FKBP projections](archive/fkbp_transfer.md) and the
[ElastNetMT delivery](https://git.uibcdf.org/MolI/elastnetmt/issues/13).
Reuse the earlier three donor axes, whole-protein exclusions and directional
centers. The primary target is the third Tyr projection. The systems are
FKBP12 E60Q and mouse FKBP25. All six trajectories are development data.

## Ten milestones

1. **Select the motion from R1.** Find ordered pairs 100 ps apart with
   different directional classes, clearance ≤−0.005 nm then ≥0.005 nm,
   and tip movement of at least 0.02 nm. In the common pocket coordinate
   system measure the three components of tip displacement and change in
   clearance. Select the pair nearest the componentwise median in this
   four-component vector. Break ties by earlier origin. Keep all R1 counts
   and record the parent, destination and limiting heavy atoms. If there
   are no such pairs report the stratum empty.
2. **Check the motion in the other replicas.** Reapply the fixed criteria
   and look for the selected ordered class pair. Report counts and median
   signed motion along the R1 displacement. Do not change the target.
3. **Reopen the structures.** Use MDTraj to seek the two R1 structures by
   time and step in the original XTC. Rebuild the same topology and atom
   order with MolSysMT. Reproject both structures against the frozen
   reference and check targets, directions and clearance within 1e−6 nm,
   exact nearest witnesses and labels. Reuse the earlier mapping caveats.
4. **Measure the elastic response.** Start from the actual blocked MD
   parent. Use Cα ANM at 12 Å with positive mode ranks 0, 2 and 5 and
   component interpolation. Use signed 0.01 Å nodal RMS probes, one pair
   per mode. Check atom mapping, amplitudes and the provider projection.
   Estimate the local derivative of the aligned tip vector and clearance.
5. **Fix the guided direction.** Fit the four signed responses to the
   chosen MD displacement and clearance change by least squares, using the
   same weight for all four components in nm. Normalize coefficients by
   their Euclidean norm before sampling. Diagnose rank and residual and
   record changes of the nearest atom in the probes. Keep the sign.
6. **Use matched elastic controls.** Compare that direction with 12
   Gaussian direction vectors normalized to unit length, NumPy seed 219,
   in the same three-mode subspace. Use the same vectors at 0.2, 0.4 and
   0.8 Å Cα RMS. Keep every draw and its identifiers. Fix 0.4 Å as the
   primary amplitude. Compare against the parent as the zero-motion reference.
7. **Measure all pharmacophoric and structural outcomes.** Record the
   signed progress along the MD tip displacement and the perpendicular
   residual, label, absolute clearance, nearest heavy atom and donor
   geometry. A geometric reproduction must reach the destination class
   with positive clearance, at least half the target's signed progress,
   and perpendicular error at most half the target's tip displacement.
   Separately require no new heavy pair at 0.10 nm or below and maximum
   heavy bond change ≤0.03 nm relative to the original parent. An
   invalid X–H geometry or tied assignment remains in the denominator.
8. **Check what survives relaxation.** On the 0.4 Å batch and the parent,
   attempt up to 60 L-BFGS iterations via MolSysMT and OpenMM on one CPU,
   with requested force tolerance 10 kJ/mol/nm. Use the prepared protein
   with its available mechanics recipe. Report any refusal, failure or
   unconverged result and preserve the original draw. Recheck the projected
   motion and structural witnesses. Report same-parent displacement and
   the change relative to the independently relaxed parent. The latter
   measures a possible relaxation baseline.
9. **Reopen and challenge the measurements.** Use
   `retain_proposal_coordinates` and `inspect_sampled_motion` for provider
   lineage and geometry across both stages. Cross-check with the existing
   pharmacophore projection, level of numerical agreement, and reference,
   rigid-motion and sign controls. Report the guided rank among controls
   on the same endpoints and amplitudes. Call a direction worth following
   only if it passes both geometric and structural checks after relaxation,
   the parent fails the geometric threshold, and at most one matched
   random direction passes. These are descriptive comparisons of an
   optimized direction on development material.
10. **Retain a runnable case.** Save the draw identities and endpoints with
    their input hashes and make a cookbook with the signed motion, clearance,
    controls and relaxation. Document the result in #219 and share findings
    about the sampling and relaxation handoff on ElastNetMT #13. Keep
    conclusions at the level of geometric reproduction.

## Decisions

| Milestone | Observed result |
| --- | --- |
| 1 | R1 selects FKBP12 structures 606 and 616 (class 1 to 2). FKBP25 has no qualifying R1 pair. |
| 2 | One FKBP12 pair in R2 has the same class order and 0.36746 nm signed motion. Neither R3 nor any FKBP25 replica has a qualifying pair. |
| 3 | Reopened the original positions, physical times and atom mapping. His87 ND1 limits the starting target. Relative to its fitted pocket the Tyr82 O–H direction turns 96.4°. |
| 4 | Six +/- probes agree with the provider readback. The nearest heavy atom is His87 ND1 at all six probes. |
| 5 | The response has rank three. Its best linear residual is 0.46884 nm on a 0.69650 nm four-component goal. |
| 6 | 39 elastic proposals across the three amplitudes. The guided direction leads the twelve controls in signed motion at each amplitude. |
| 7 | Ten, three and zero structures meet the bond and close-pair tests at 0.2, 0.4 and 0.8 Å. All tips remain obstructed and in class 1. |
| 8 | All 13 relaxed draws pass the geometry filters, with three clear controls in class 1. The guided draw is still obstructed. All endpoints, including the unperturbed parent, are unconverged. |
| 9 | 117 endpoints agree on independent readback. In the alternate unit policy the unrefined archive writer is blocked by [ElastNetMT #21](https://git.uibcdf.org/MolI/elastnetmt/issues/21). |
| 10 | The [cookbook](../docs/content/cookbook/fkbp_elastic_opening.ipynb) and [evidence record](archive/fkbp_elastic_opening.md) retain the full comparison. |
