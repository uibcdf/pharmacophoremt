---
summary: Test an O8x extension against two Arg144 donors and the retained Trp181 path.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/206
status: resolved
opened: 2026-12-29
closed: 2026-12-29
verification: measured
area: [modeling, screening, validation]
guard: devtools/tests/scientific/test_galectin_ligand_extension.py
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

## Measured comparison

Run `galectin_ligand_extension_20261229`, 2026-12-29. Liliana
M. Moreno-Vargas owns review of this geometric control. The
[protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/69cb2b4373c98a78bc7df9c033c87112dbe77e9d/devguide/pending_proposals/galectin_ligand_extension.md#fixed-comparison-before-analogue-evaluation)
precedes the analogue calculations. The [case](../../docs/content/validation/galectin_ligand_extension.md)
and [executed lesson](../../docs/content/cookbook/galectin_ligand_extension.ipynb) show the complete
comparison and its limitations. A negative result was admissible.

### Chemical and structural checks

The [input builder](../../devtools/galectin_ligand_controls.py) creates three neutral
explicit molecules with 48, 52 and 57 atoms. RDKit sanitization
and fixed-core initialization succeeded for all three. Removing
source H2273 maps source H2274 to local 43. Atom 19 remains O8x.
All bonds among retained atoms, ordered neighborhoods and chiral
tags at ten centers survived. An initial check of identical CIP
labels stopped at C4x (source 2233). Etherification changes chemical
priority there from R to S without an inversion. We checked the
mapped neighbors and reassigned from coordinates. The independent
SDF read also detects just this one label change. At torsions
near 0° and 180° the readback differed by up to 1.21 × 10⁻⁶° in
setup. Use a numerical 10⁻⁵° tolerance on the grid initializer.
Neither diagnostic changed a design cutoff.

The [case driver](../../devtools/galectin_ligand_extension.py) uses the original
[AMBER mapping](water_bridge_observations.md#timed-galectin-result),
the entire periodic trajectory and its verified atom axis. The
12 selected frames supplied all original direct contacts, external
ligand–water contacts and the indexed paths. We used the shared
O19261 directly, independently of spatial site assignment. All
three graphs keep the original ligand roles on every direct
protein contact and keep O8x as an acceptor. No recorded donor
triplet in these frames used H2273. This leaves chemical and
solvent reorientation costs open.

For each frame, the core is exactly the parent after deletion of
H2273. Across the fits the largest residual of the three anchor
atoms after pinning O8x was 0.01694108 nm. Torsions are exact
grid labels at frame 29. A fitted arm can differ in other frames.
We did not relax the transfer. All 10,512 placements were assessed
per unit policy, without missing rows. They are 876 trial rotations
applied 12 times. The parent is a separate observed control.

### What the gates select

Counts are consecutive. Each structure must satisfy all previous
requirements. The two interruptions are controls for the absence
of a parent bridge and are kept out of the ten-frame comparison.

| Frames | Amide placements | Within 1.2 Å | Both donors | Both directions | Pass sterics | No other water conflict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 only | 432 | 5 | 3 | 0 | 0 | 0 |
| 21–29 and 32, including 29 | 4,320 | 132 | 84 | 3 | 0 | 0 |
| 30–31 | 864 | 14 | 3 | 0 | 0 | 0 |

At the anchor, the five close carbonyl oxygens are 169, 170, 204,
215 and 250. The three passing both donors are 170, 204 and 215.
Their limiting ratios are 0.727, 0.680 and 0.509. None passes
even without the ideal direction test at the primary steric cutoff.
Five of the 432 amide conformations pass the required overlap test
in isolation. None of these five reaches the sphere.

The single-site public evaluator checks atom 46 for 215 and
isobutyl 129. The former matches and the latter fails despite the
shorter distance. Twelve isobutyl conformations reach the sphere
at the anchor. Carbon is never eligible. These are different
volumes. The role-disabled amide holds geometry fixed. Reversing
both carbonyl directions eliminates all three directional passes
from frames 21 and 22. The reversed controls and the role-disabled
controls count no passes across all 12 frames.

At 2.05 ps, conformation 170 (−60°, 180°, −120° at the anchor)
is the sole complete pass at 0.75 and 60° together. It has a
53.816° worst error, limiting ratio 0.76466 and 1.33809 Å minimum
involving H in the independent read. No other setting admits it.
Sensitivity changes the required heavy-atom cutoff. The additional
water screen remains fixed at 0.80. The specific clashes of the
examples include the NH2 partner for 215 and a different original
water contact, 8728–8729→2247, for isobutyl 129. These identify
possible losses if a pose were imposed rigidly.

Methyl 0 and 7 retain both paths with no additional conflicts
in frame 29. At the same time, the 0.75 and 0.85 alternatives
admit three and one, respectively. Across the ten parent-positive
frames 17 of 120 placements pass at 0.80. No one rotation fits
all ten frames. The two interrupted frames contribute 24 separate
retention failures already at the parent requirement. These are
conditional geometry checks. Neither the original water orientations
nor the ether hydrogen-bond geometry have equilibrated as analogues.

### Cross-checks

The [independent verifier](../../devtools/verify_galectin_extension.py) reads the DCD
in angstroms with MDAnalysis 2.11.0 and the original PRMTOP. It
rechecks each time, parent contact geometry, the fixed scaffold,
both donors, periodic distances, indexed retained waters, other
solvent overlaps and all sensitivity counts. It reconstructs the
trigonal directions with cross products from atoms 44–46. At the
anchor it checks grid readback, all limiting distances and pairs,
both orientations and all donor geometry. This reuses the supplied
analogue coordinates, graph connectivity and radii. It does not
independently generate conformations, infer chemical roles or
prove that a model of two ideal directions is physically necessary.

The independent comparison uses 10⁻⁵ Å for mapped core positions,
10⁻⁵ nm or 10⁻⁵ in ratio for stored steric minima, 10⁻³° for
torsions, 0.002° for angles and 10⁻⁶ ps for times. Both policies
yield the same verified report, gates, examples, contacts, atom
assignments, water conflicts and sensitivity counts. The amide
initializer differs slightly between unit policies. The largest
absolute coordinate component difference is 3.325 × 10⁻⁶ nm
and the largest atom displacement is 3.362 × 10⁻⁶ nm. We retained
both runs. The portable copy uses the nm measurements. We checked
their numerical agreement at 10⁻⁵ nm, 10⁻⁵ for dimensionless data
and 0.002° for angle outputs. Byte equality applies to the
independent report alone.

## Evidence and replay

Use the [shared data root](../validation_collection.md#shared-validation-data-on-ixtlilton).
All three manifests passed SHA-256 verification.

| Shared directory | SHA-256 of SHA256SUMS |
| --- | --- |
| `phmt-galectin-inputs-20261228.RYN6154E` | `3956e77027ec073713ffe82e4d9c4aad7263d7edea8152a1b12e6492dff67857` |
| `phmt-galectin-interval-20261228.BmIZ8Tl4` | `d8ecfa1fad42b6044e16eab86ccfbdda48b02207376fd313d3858e27b1c7e4d4` |
| `phmt-galectin-design-20261229.U9NUbkkY` | `026494e04c98c6c641019382cc9a83609829efb4a4bfff71436de6168864419f` |

The [source files](water_bridge_observations.md#galectin-inputs)
derive from [J. Choutka, v2](https://zenodo.org/records/20086271)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The new trajectory, graphs and geometry tables are derivatives.
The last directory has 18 verified files. Each unit folder contains
the three initializer SDFs in angstroms with the inherited parent
title, `conformations.npz` (all coordinates in nm, frame order,
environment radii in nm and H flags), `run.json` with full evaluator
responses, versions and Ackredit capture (17 items, 33 uses),
and the next three numerical files. Use the filename to identify
the SDF. Source hashes cover the overlay on `69cb2b4`, inputs from
earlier scripts, guards and lesson.

| Portable record | SHA-256 |
| --- | --- |
| [results.json](../evidence/galectin_ligand_extension_20261229.json) | `c12c73629abd9a07e5c79d01dfbb9b48192602a89d3e1448eb65cf670af72575` |
| [geometry.npz](../evidence/galectin_ligand_geometry_20261229.npz) | `c979c059b3737922569a270ccf88f0a49940b5d926bb5fba9b3a6b5c935bead3` |
| [verified.json](../evidence/galectin_ligand_checks_20261229.json) | `750647ec1a91c5e9b100855cffafd1f3d9958b2d761e260df1856ec94a6b5395` |
| [Combined SDF with graph names](../evidence/galectin_ligand_seeds_20261229.sdf) | `c18d571e40dc097e8cfe2ed50955d8d9ee37174e389e00c9d234376dbf177b54` |

In `results.json`, each parent contact is a source D,H,A triple.
Arm records use local indices for donors and acceptors. Frame keys
refer to original zero-based trajectory positions. Each sensitivity
entry gives the counts after required sterics and after additional
water checks. Each key contains the heavy-atom ratio and direction
limit in degrees. `independent_counts` considers one predicate at a
time. `counts` applies all prior predicates in protocol order.
Conflicts and contacts at risk refer to the selected example.
All geometry arrays use nm and degrees. In `geometry.npz`, join
`core` to each arm at local index 44. `arg` holds 496, 507, 497,
509. `lobes` are unit vectors. Heavy and H witness columns give
minimum ratio or distance, local atom, other source index or
negated arm index, and distance. `verified.json` gives the actual
passing indices and the relaxed example.

Use the [same provider snapshot](water_bridge_observations.md#source-and-provider-checks)
as the trajectory case. The development interpreter was Python
3.14.10 in `MolI_dev@3.14`, editable PHMT, MolSysMT
[d02ab624](https://git.uibcdf.org/MolI/molsysmt/src/commit/d02ab62439887324cf07e7f36104a3471e9318c2)
on a temporary `PYTHONPATH`, the recorded native module, RDKit
2026.9.2, OpenMM 8.6.1, NumPy 2.5.5, SciPy 1.18.1, PyUnitWizard
0.29.5+5.g4b68ca4 and Ackredit 0.12.2+6.g7b4814d. The version
strings of editables refer to installed distribution metadata.
Use the [recorded limits](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#galectin-ligand-extension--2026-12-29)
and prepare that source snapshot for the full producer commands.
The notebook and its tests use the regular editable environment.

```bash
base=/fast_data_2/MolI/pharmacophoremt/local_data
inputs="$base/phmt-galectin-inputs-20261228.RYN6154E"
trajectory="$base/phmt-galectin-interval-20261228.BmIZ8Tl4"
review="$base/phmt-galectin-design-20261229.U9NUbkkY"
for folder in "$inputs" "$trajectory" "$review"; do
    (cd "$folder" && sha256sum SHA256SUMS && sha256sum -c SHA256SUMS)
done
sha256sum -c "$review/source.sha256"
scratch=$(mktemp -d)
for unit in nm angstrom; do
    python -B -m devtools.galectin_ligand_extension --inputs "$inputs/input" \
        --sample "$trajectory/sample" --output "$scratch/$unit" --unit "$unit"
    python -B -m devtools.verify_galectin_extension --inputs "$inputs/input" \
        --sample "$trajectory/sample" --output "$scratch/$unit"
    cmp "$review/$unit/verified.json" "$scratch/$unit/verified.json"
done
python -m pytest devtools/tests/scientific/test_galectin_ligand_extension.py
```

Repeat under a new identity if the parent trajectory, provider,
arm chemistry, mapping, grids, solvent selection or cutoffs change.
Keep this first negative comparison. The [next structural test](../hydration_design_plan.md#test-each-prediction-separately)
needs a measured parent and analogue. A restrained pose study is
separate and belongs with [BindingMT #129](https://git.uibcdf.org/MolI/bindingmt/issues/129).

### Temporary case operations

[MolSysMT #821](https://git.uibcdf.org/MolI/molsysmt/issues/821) tracks the per-structure limiting
distance normalized by the sum of radii. The public overlap method
describes signed lengths on one structure. Its bounded witness
list need not contain the minimum ratio. Until there is a supported
recipe, [PHMT #206](https://git.uibcdf.org/MolI/pharmacophoremt/issues/206) computes this specific decision
only for the fixed graphs, frames and water identities above. LMMV
owns the comparison and will review by 2027-03-31 or at provider
delivery, whichever comes first. Replace the case calculation once
a provider route reproduces pair identities, exclusions, H minima,
periodic images and control decisions. Review the arm transfer at
the same time against the BindingMT pose route. Keep the measured
inputs and independent verifier for regression.
