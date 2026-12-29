---
summary: Test an O8x extension against two Arg144 donors and the retained Trp181 path.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/206
status: active
opened: 2026-12-29
closed:
verification: asserted
area: [modeling, screening, validation]
guard:
normative: devguide/hydration_design_plan.md
blocked_by: []
supersedes: []
---

# Can one new group replace the Arg144 water?

The parent [contact series](../archive/water_bridge_observations.md#timed-galectin-result)
and [spatial maps](../archive/galectin_hydration_sites.md#measured-comparison)
identify the original mediator without a learned site. The
[design plan](../hydration_design_plan.md#translate-a-network-into-testable-alternatives)
asks which requirements a proposed group could meet. We inspected
the parent graph and contacts before fixing this test. An analogue
has no observed pose in this experiment.

## Fixed comparison before analogue evaluation

1. Use frame 29 (2.45 ps) from the archived trajectory as the primary
   geometry. Check sensitivity on all ten frames with both indexed
   Arg144 paths and the Trp181 alternative (21–29 and 32). Also
   inspect 30 and 31 as observed interruptions. A conformer must meet
   both donor constraints in one geometry. Do not pool contacts across
   frames or use observed frequency to rank compounds.
2. Use the original explicit thiolactose SDF with neutral charge.
   Its 45 atoms follow source indices 2230–2274. O8x (2249) bonds
   to C3x (2232) and H21x (2273). Replace only that H for each
   ether. Keep all other atoms, their stereochemistry and the
   original solute coordinates fixed. Verify all ten chiral centers,
   parent bonds, valence, charge and SMARTS roles. Record the lost
   alcohol donor even when no observed donor contact is lost.
3. Keep the intact ligand and all waters as the parent. Test a methyl
   ether (O8x–CH₃) retaining O19261 and both waters on the route to
   Trp181. Test a carbamoylmethyl ether (O8x–CH₂–C(=O)–NH₂) with
   only O19261 and its hydrogens removed from the required network.
   A branched isobutyl ether (O8x–CH₂–CH(CH₃)₂) has the same number
   of new heavy atoms and lacks an arm acceptor. It is a chemical
   negative, with different volume. Also keep the exact amide volume
   and disable the acceptor role for a matched negative. Reverse both
   ideal directions at fixed positions as a diagnostic. These two
   numerical controls are not new molecules.
4. Fix an isolated set of ligand conformations without a protein
   score. Build with RDKit, use ETKDGv3 with seed 20601 and MMFF94
   constrained to the original core, up to 1,000 iterations. Use this
   step only to initialize local bond geometry. Use MolSysMT to set
   C2x–C3x–O8x–Cα from −180° through 150° in 30° increments.
   For the two longer arms cross this with C3x–O8x–Cα–Cβ at
   −60°, 60°, 180° and O8x–Cα–Cβ–X on the same 30° grid
   (X is carbonyl O or the first methyl carbon). Evaluate all 12,
   432 and 432 combinations in that order. Use a single seed geometry
   for each graph at frame 29. For the other frames move the arm with
   its local C2x, C3x and O8x fit, pin O8x exactly, and report the
   transfer error. No protein-dependent optimization. This finite
   probe does not establish strain, achievable conformers or stability.
5. Require the original direct ligand–protein hydrogen bonds in each
   frame to retain their chemical roles and geometry. Protect the
   Trp181 path 1104–1115→8929, 8929–8930→8926, 8926–8927→2249.
   Retention additionally requires 496–507→19261, 497–509→19261
   and 19261–19262→2249. Preserve the exact triples. Use the #203
   Baker–Hubbard test (H–A below 2.5 Å and D–H–A above 120°).
   Report other ligand–water losses separately.
6. For replacement use one shared acceptor feature within 1.2 Å of
   the original oxygen. Do not request two copies of one atom. Both
   Arg144 donor hydrogens must pass the same distance and angle
   conditions to that acceptor. Additionally match the two vectors
   from carbonyl O toward the two H atoms to distinct MolSysMT
   ideal carbonyl directions. Minimize the larger angle over both
   assignments. Require at most 45°, with 30° and 60° sensitivities.
   This is a conservative hypothesis. Report distance, donor and
   acceptor tests separately. The parent water position by itself
   supplies a positive positional and donor control without any
   assertion that a covalent arm can reach it.
7. Exclude new heavy-atom contacts below 0.80 times the sum of
   MolSysMT van der Waals radii against protein, scaffold, the arm
   itself and required water oxygens. Test 0.75 and 0.85 as well.
   Skip intramolecular pairs separated by three bonds or fewer.
   Reject gross overlaps involving an explicit H below 1.3 Å for
   nonexcluded pairs. Check the original periodic images. Record
   additional conflicts with other waters as possible reorganization.
   A geometric pass with such conflicts cannot be described as a
   simple one-water substitution.
8. Report denominators, failures and witnesses. For illustration
   choose the first complete pass in torsion order, otherwise the
   first conformer reaching the deepest consecutive gate, breaking
   ties by shortest target distance then torsion order. Verify the
   positional role with the public PharmacophoreMT evaluator, check
   critical geometry independently and compare both length policies.
   Publish a portable exercise and tests including a positive and
   a failure. Preserve a null outcome.

## Ownership and limits

MolSysMT owns molecular operations and local direction hypotheses.
PharmacophoreMT interprets these in a fixed coordinate system.
[BindingMT #129](https://git.uibcdf.org/MolI/bindingmt/issues/129) requests mapped
pose comparison with explicit retained waters. The case-specific
conformation inputs here do not perform docking, induced fit or
rescoring. A matched structure, analogue simulation and affinity
measurement remain separate evidence. There is no public API change.
