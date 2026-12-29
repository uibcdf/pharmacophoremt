---
summary: Distinguish water retention from positional overlap in concanavalin A crystals.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/208
status: active
opened: 2026-12-29
closed:
verification: asserted
area: [modeling, validation]
guard:
normative: devguide/hydration_design_plan.md
blocked_by: []
supersedes: []
---

# Does a shifted water still connect the modified sugar to concanavalin A?

## Question and prior knowledge

[The structural test](../hydration_design_plan.md#test-each-prediction-separately)
needs a counterexample to the [Hsp90 replacement](../archive/hsp90_water_replacement.md).
[Kadirvelraj et al.](https://doi.org/10.1021/ja8039663) report
retention of a water after a hydroxyethyl substitution. The paper's
interpretation, including the partners in Table 3, is known. This
is retrospective. We inspected the coordinates of the parent
[1CVN](https://www.rcsb.org/structure/1CVN) before fixing this
test for the derivative [3D4K](https://www.rcsb.org/structure/3D4K).

## Protocol from the original sugar

1. Include every ligand-bearing pocket in model 1. In 1CVN the four
   protein to sugar chain assignments are A/E, B/F, C/G and D/H.
   Verify physical proximity, the two glycosidic links from the
   central mannose O3 and O6, substituent connectivity, mapped
   stereocenters, calcium and manganese. Keep the original heavy
   atoms. Inspect alternate locations, experiment, occupancy,
   displacement parameters and available density evidence. Use
   author identifiers for locations and record component names.
2. Use each original pocket as a separate reference. Compare it to
   the other original copies and to every derivative copy. Fit only
   Cα positions for residues within 5 Å by any heavy atom of the
   complete sugar in all four original copies. These are 12–16,
   97–100, 207–208 and 226–228. Repeat with all common Cα atoms
   by residue name and number. Do not fit the sugar or water.
   Report the RMSD of the three mapped six-member rings.
3. Start at central C2. Follow O2 for the original, the terminal
   hydroxyl O on the new arm for the derivative. Find each water
   oxygen within 3.5 Å of Asn14 ND2, either Asp16 carboxylate O
   and either Arg228 terminal N. Require the **same oxygen** to
   lie within 3.5 Å of the selected ligand O for a complete
   contact network. Report the two Asp and Arg distances and
   names separately. Also test 3.2 and 3.8 Å. These are proximity
   tests without assigned hydrogens. The original waters at 3.5 Å
   are A268, B257, C256 and D249. C279 is near the ligand but
   fails the full requirement.
4. Center a 1.2 Å sphere on each reference oxygen. Test radii
   0.8 and 1.6 Å as well. Report every water inside and the
   nearest water. Check crystal symmetry and neighboring copies.
   Distinguish a complete network inside the sphere, a complete
   network outside it, incomplete contacts, competing candidates
   and unresolved absence. Inspect motion of the Arg228 end group
   and the Asp16–Arg228 contact after the fit. Multiple fits of
   one structure are dependent observations.
5. Ask whether the specified ligand oxygen matches an essential
   acceptor feature at the original water position. Measure its
   direct distances to all three protein partners as well. Check
   recognition with a sphere on the observed ligand oxygen and
   a role-disabled control. A positional match alone cannot
   establish displacement. Flag a possible direct substitute only
   with compatible contacts to all three partners, no competing
   water and no recovered bridge. Report other outcomes explicitly.
6. Preserve any failures, check units and geometry independently,
   and include an offline lesson. MolSysMT supplies the protein
   alignment. PharmacophoreMT owns the feature test and structural
   interpretation. No docking or free-energy calculation. Separate
   crystals cannot track an individual water, a residence time,
   a thermodynamic contribution or the route between endpoints.
