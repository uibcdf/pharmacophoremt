---
summary: Distinguish water retention from positional overlap in concanavalin A crystals.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/208
status: resolved
opened: 2026-12-29
closed: 2026-12-29
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_cona_water_retention.py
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

## Measured comparison

`cona_water_retention_20261229`, measured on 2026-12-29,
is a retrospective structural control owned by Liliana M. Moreno-Vargas.
The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/e485771f535875af49307ce3bb37ed49d461a193/devguide/pending_proposals/cona_water_retention.md#protocol-from-the-original-sugar)
predates measurement of 3D4K. The known interpretation made this a
useful test of the difference between water position and contact
partners. No accuracy estimate follows from this choice. See the
[case](../../docs/content/validation/cona_water_retention.md) and the
[executed lesson](../../docs/content/cookbook/cona_water_retention.ipynb).

### Structure and chemical mapping

The [reader](../../devtools/cona_crystal_inputs.py) verifies the input digests
and uses Gemmi on the mmCIF files. In each asymmetric unit the
four copies of P02866 pair with E, F, G and H in that order by
distance from Asn14 ND2 to central C2. Each has 237 modeled
residues. There are no alternate positions or explicit H atoms.
The 1CVN model has 332 zero-occupancy atoms, including 6, 8,
9 and 9 Cα positions in A–D, respectively. We omit zero
occupancies from the neighborhood search and both fits.
The only such sugar atom, F MAN 2 O6, remains in the chemical
graph at its deposited position. It enters neither the mapped
ring comparison nor the terminal oxygen query. The 14 pocket
residues are unchanged. All 3D4K occupancies are one. The
derivative crystal also contains glycerol.

Each chain has Mn238 and Ca239. Six and seven same-chain
heavy atoms, respectively, lie within 2.8 Å. These include
Asn14 OD1 in the calcium shell in all eight cases. The water
test uses ND2 as deposited. No side-chain flip was modeled.
Both metals have unit occupancy. The metal environment is a
structural check without assigning a coordination energy.

In each sugar, MAN 2 C1 links to residue 1 O3 and MAN 3 C1
to residue 1 O6. We checked the two deposited covalent links
per copy and used the neutral [MAN](https://www.rcsb.org/ligand/MAN)
and [H1M](https://www.rcsb.org/ligand/H1M) CCD heavy-atom
graphs with terminal O1 removed from each outer branch.
The resulting sugars have 34 and 37 heavy atoms. At each
C1–C5, the signed triple product of the three ordered heavy
neighbor vectors agrees with the ideal CCD sign. The bridging
oxygen takes the place of O1 at terminal C1. At the central C2,
C7 takes the place of O2. All 120 signs agree. In the deposited
models H1M also has O1–C9. This is a comparison of deposited
graphs and cannot by itself identify the species in solution.

The validation XML flags an angle involving the parent F1 O2
and a C1–C2 bond in H1M H1, among other geometry warnings.
Central sugar real-space correlations span 0.821–0.909 for
MAN and 0.832–0.910 for H1M. The map at F1 O2 is 0.796 σ.
R-free is 0.255 and 0.238, respectively. The [case table](../../docs/content/validation/cona_water_retention.md#weigh-the-evidence)
lists the different crystal conditions, water density and
displacement parameters. Density values are interpolated on
normalized full-cell PDBe maps. No omit calculation or refinement.

### Path and position

The [comparison](../../devtools/cona_water_retention.py) searches every water
oxygen in the asymmetric unit. At 3.5 and 3.8 Å each pocket
has exactly one complete path. At 3.2 Å the 1CVN paths via
C256 and D249 lose the Arg228 contact. In 3D4K A390, B279,
C448 and D297 pass all three contact cutoffs. B257 is the
reference for all four local 0.8 Å hits and has the lowest
parent water correlation. A second oxygen near the sugar in
1CVN C and 3D4K D fails the path test in each case.

The mean ligand O to water distances are 2.45 and 2.81 Å.
They agree with [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC2626182/)
at that precision. Its NH2 label cannot be used literally
for both structures. The closer terminal nitrogen is NH2 for
1CVN and NH1 for 3D4K. The distance from that N to the nearest
Asp16 carboxylate oxygen spans 2.69–3.29 Å in the parent and
2.92–3.53 Å in the derivative. At 3.5 Å, 3D4K D thus retains
the water path without passing this separate Arg–Asp criterion.
The label-independent Arg228 CZ shift is 0.919–1.285 Å between
the crystals after the local fit, compared with 0.115–0.241 Å
between parent copies. A change of terminal atom label alone
would be insufficient evidence of motion.

MolSysMT `structure.least_rmsd_fit` uses double precision,
one CPU thread, no GPU and no ligand or water fit weights.
We transform the other coordinates with the protein. For
the 16 cross-crystal comparisons the local Cα RMSD is
0.107–0.185 Å. For all 228–231 shared occupied Cα atoms it
is 0.295–0.368 Å. The corresponding RMSDs over 18 sugar ring
atoms are 0.306–0.565 and 0.301–0.455 Å. The [offset grid](../../docs/content/validation/figures/cona_water_retention.png)
and [table](../../docs/content/validation/cona_water_retention.md#change-the-alignment)
include the parent baseline and sensitivity to both fit and radius.
A water is inside the 1.2 Å sphere in 16 local and eight whole-protein
fits. The remaining eight still have a complete path at 3.5 Å.

RDKit uses implicit H and the deposited stereochemistry.
MolSysMT converts each graph to `molsysmt.MolSys`.
PharmacophoreMT `PoseEvaluator` tests one essential
`hb acceptor` sphere and just the specified terminal atom
in structure 0. The 56 fits at three radii give no such match.
The eight on-oxygen tests pass and all eight carbon controls
fail as intended. Those substitutions at identical coordinates
only check recognition. O8 approaches Asp16 and Arg228 directly
but stays over 5 Å from Asn14. No derivative qualifies for direct
substitution of this network. No timing or memory benchmark.

### Independent check

The [second reader](../../devtools/verify_cona_water.py) uses Biopython
for the original mmCIF coordinates and SciPy for rotations,
distances and interpolation. It reads the two CCP4 files as
full XYZ grids. The monoclinic cell basis accounts for the
different β angles. It checks both P 1 21 1 operations and nearby
translations for the complete paths and the two nearest waters
around every transformed reference. Within 10 Å the reciprocal
basis bounds each fractional difference below 0.5, so rounding
selects every relevant translation. The second-nearest water is
at least 3.671 Å away. No symmetry copy changes the conclusion.

All 56 fits agree within 10⁻⁶ Å for the reported coordinate
measurements and 10⁻⁵ Å for crystal neighbor distances.
Interpolation agrees within 0.0006 grid standard deviations for
845 waters, 56 protein positions, 16 metal ions and eight ligand
tips. This checks the geometry under the specified atom mapping.
It cannot validate a chemical role or infer the orientation of H.

## Evidence and replay

On 2026-12-29 we acquired the original files from the
[wwPDB archive](https://www.wwpdb.org/about/usage-policies)
and [PDBe](https://www.ebi.ac.uk/pdbe/about/public-data-access-statement)
under CC0. Credit [Naismith and Field](https://doi.org/10.1074/jbc.271.2.972),
[Kadirvelraj et al.](https://doi.org/10.1021/ja8039663) and the
depositors of [1CVN](https://doi.org/10.2210/pdb1cvn/pdb)
and [3D4K](https://doi.org/10.2210/pdb3d4k/pdb).
The [shared data root](../validation_collection.md#shared-validation-data-on-ixtlilton)
contains `phmt-cona-water-20261229.RCS8v0yN/`. Its `SHA256SUMS`
has SHA-256 `082942ed82b90149679061679b8bff6ebf055c1e861895f5f28d1938e8b62c73`.
All 17 members verified. The eight originals are two mmCIF
files, two CCD files, two validation XML gzip files and two
PDBe CCP4 maps. `input-urls.tsv` lists the retrieval paths.
The reader pins their individual SHA-256 digests. The archive
includes the source digests in `source.sha256` for the checkout
used on top of the protocol commit.

Both length policies produce byte-identical [measurements](../evidence/cona_water_retention_20261229.json)
and [independent summaries](../evidence/cona_water_checks_20261229.json).
Each unit directory also has a separate `run.json` with 184
queries, distribution versions and Ackredit attribution.
Coordinates and lengths in the portable files are in Å, B in
Å², temperature in K and the last three cell parameters in degrees.
Copy keys combine the entry and author protein chain. The `chain`
field gives the author sugar chain. Water IDs combine their author
chain and number within the crystal. Local atom keys combine
residue number and atom name. The zero-based ligand atom index
for each query follows the sorted graph element keys. Each
reference/mobile pair has two fits. Tests record the sphere
radius first and contact cutoff second. The ordered nearest
pairs contain distance and water ID.

Use Python 3.14.10 in `MolI_dev@3.14`, editable PHMT and
[MolSysMT 950998d1](https://git.uibcdf.org/MolI/molsysmt/src/commit/950998d1e4703c7ba29ae48ba357726a6b30ad0e),
Gemmi 0.7.5, Biopython 1.88, SciPy 1.18.1, RDKit 2026.9.2,
NumPy 2.5.5, PyUnitWizard 0.29.5+5.g4b68ca4 and Ackredit
0.12.2+6.g7b4814d. Editable distribution versions alone cannot
identify the source. Use the [recorded limits](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#concanavalin-a-water-retention--2026-12-29)
and run from the source root.

```bash
review=/fast_data_2/MolI/pharmacophoremt/local_data/phmt-cona-water-20261229.RCS8v0yN
(cd "$review" && sha256sum SHA256SUMS && sha256sum -c SHA256SUMS)
sha256sum -c "$review/source.sha256"
scratch=$(mktemp -d)
for unit in nm angstrom; do
    python -B -m devtools.cona_water_retention --inputs "$review/input" \
        --output "$scratch/$unit" --unit "$unit"
    python -B -m devtools.verify_cona_water --inputs "$review/input" \
        --output "$scratch/$unit"
    for file in series.json verified.json; do
        cmp "$review/$unit/$file" "$scratch/$unit/$file"
    done
done
python -m pytest devtools/tests/scientific/test_cona_water_retention.py
```

Retain this run for review when the input structures, mappings,
providers, geometry or acceptance criteria change. Give any new
measurement a distinct identity. Kinetic, thermodynamic and
prospective claims and installed delivery remain outside this control.
