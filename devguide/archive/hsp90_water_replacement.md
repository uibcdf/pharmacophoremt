---
summary: Test the proposed replacement of an Asn51 water in Hsp90α co-crystals.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/207
status: resolved
opened: 2026-12-29
closed: 2026-12-29
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_hsp90_water_replacement.py
normative: devguide/hydration_design_plan.md
blocked_by: []
supersedes: []
---

# Does a nitrile recover the protein end of a water bridge?

## Question and prior knowledge

The [thiolactose exercise](../archive/galectin_ligand_extension.md)
used hypothetical analogues. For the [next test](../hydration_design_plan.md#test-each-prediction-separately)
we need a deposited parent, a modified ligand in the same pocket
and evidence beyond a missing water. [Davies et al., Fig. 4](https://doi.org/10.1016/j.bmc.2012.08.050)
describe the replacement of water 2 in Hsp90α. We know that
interpretation and the identities of the three ligands. This is
a retrospective test of a geometric rule, with several changes to
the ligand. It cannot isolate the contribution of the nitrile.

## Protocol from the parent

We inspected only the coordinates and water evidence for
[4FCP](https://www.rcsb.org/structure/4FCP) before fixing this
protocol. Use model 1 and both author chains A and B separately.
Keep the deposited heavy atoms in angstroms. Never match waters by
their serial numbers across structures.

- Locate a unique oxygen within 3.5 Å of both Asn51 ND2 and
  ligand 42C N7. In the parent these are HOH A408 and B401.
  The deposited [42C graph](https://www.rcsb.org/ligand/42C)
  assigns HN7 to N7. The paper instead models donation from
  water to an imidazole nitrogen. Keep the 7H graph and the
  alternative N9-protonated interpretation explicit. Do not
  infer a measured donor direction from these X-ray positions.
- A separate control site has water within 3.5 Å of 42C N4,
  Asp93 OD1 and Gly97 N in both parents (A433 and B403).
  Test retention by position and check these partners independently.
  Record water oxygen positions at either site even if a chemical
  leg fails.
- For each parent fit every ligand-bearing copy of
  [4FCQ](https://www.rcsb.org/structure/4FCQ), the illustrated
  analogue, and [4FCR](https://www.rcsb.org/structure/4FCR),
  the other co-deposit. Use only protein Cα atoms common by
  residue number and name. The primary fit uses residues within
  5 Å by any heavy atom of 42C in **both** parent copies,
  namely 48, 51, 52, 55, 93, 96, 97, 98, 107, 138, 184 and 186.
  Repeat with all common Cα atoms. Record alternate positions,
  gaps and fit error. No ligand-based alignment. Check the shared
  ring correspondence and report the chemical changes.
- Center one essential acceptor sphere at the parent water oxygen.
  Use 1.2 Å as for the [earlier screen](../archive/galectin_ligand_extension.md#fixed-comparison-before-analogue-evaluation).
  Report sensitivity at 0.8 and 1.6 Å. Test the actual nitrile
  nitrogen and an exact-position negative with its acceptor role
  disabled. Evaluate the unmodified parent as a positional negative.
- Ask separately if the nitrile nitrogen lies 2.4–3.5 Å from
  Asn51 ND2 in its own crystal and if C≡N···ND2 is at least 120°.
  Show the angle and test 135° as well. Report the side-chain O
  distance to flag assignment sensitivity. No observed hydrogens
  or computed affinity are required.
- Report the nearest modeled water and any competing occupant
  within each radius. Distinguish a new group at the site with
  retained protein contact, occupation without the contact,
  retained water, ambiguous occupancy and an unresolved absence.
  A group occupying the site and contacting the same protein
  partner supports structural replacement. A missing water alone
  cannot. Check the alternative water and the other parent as
  retention controls. Never infer a residence time.
- Inspect the experiment, protein identity, ligand dictionaries,
  occupancy, displacement parameters and local density agreement
  from deposited validation data. Flag missing data or outliers.
  Verify geometry independently, compare both application length
  policies, retain the raw evidence and publish an offline exercise.
  Keep all copies and failures. Shared crystals and fits are
  sensitivity checks on the same structures.

MolSysMT supplies structural alignment. PharmacophoreMT owns the
positional test and case interpretation. No docking, refinement,
mutagenesis, simulation or API change is planned.

## Measured comparison

`hsp90_water_replacement_20261229`, measured on 2026-12-29,
is a retrospective structural control. Liliana M. Moreno-Vargas
owns its review. The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/7f9907ee2beec752893b2524cf1b31a28a314290/devguide/pending_proposals/hsp90_water_replacement.md#protocol-from-the-parent)
predates measurement of the derivatives. See the [case page](../../docs/content/validation/hsp90_water_replacement.md)
and [executed notebook](../../docs/content/cookbook/hsp90_water_replacement.ipynb). The reported
outcome was known. Do not use this comparison to estimate
prospective accuracy.

### Candidate selection and scope

The aim was to find the same protein partner first near a ligand
through a water, then near a new ligand acceptor in a real crystal.
[Chen et al.](https://pubmed.ncbi.nlm.nih.gov/9922139/) report
a strong precedent with two Tyr residues. [3STD](https://www.rcsb.org/structure/3STD)
contains a cyanocinnoline while the earlier [1STD](https://www.rcsb.org/structure/1STD)
has a salicylamide. These entries alone would not provide a
single-edit control. We chose the Davies series for the two
copies of a starting fragment, two measured nitrile ligands,
a neighboring water and accessible validation evidence.
[The other candidates](../hydration_design_plan.md#delivery-sequence)
cover retention despite the intended replacement and methyl
substitution. We have not measured them in this run.

All three structures have the same 236-residue Hsp90α sequence
(P07900), reported pH 6.5, growth at 298 K and diffraction at
100 K. All used hanging drops with PEG MME 2000, sodium cacodylate
and magnesium chloride. The space group changes from P 21 21 2 to
I 2 2 2. The PDB models have residues 16–223, with 112 missing
in 4FCR. No modeled hydrogens or alternate positions occur at the
probes. ASN105 in 4FCQ and GLU199 in 4FCR each have two 0.50
Cα positions. Their discovery triggered a separate all-Cα fit
with each alternative. Neither belongs to the local fit.

| Copy | Resolution (Å) | Depositor R free | Waters | Ligand | CCD ring mapping in 42C order | Nitrile |
| --- | ---: | ---: | ---: | --- | --- | --- |
| 4FCP A / B | 2.000 | 0.29153 | 179 / 197 | 42C 301 | C1 C2 C3 N4 C5 N6 N7 C8 N9 | Absent |
| 4FCQ A | 2.151 | 0.24732 | 136 | 2N6 301 | C4 C8 C9 N3 C2 N1 C12 C11 N10 | C20≡N21 |
| 4FCR A | 1.698 | 0.24276 | 351 | 0TM 301 | C7 C9 C10 N2 C8 N1 C12 C11 N3 | C13≡N4 |

The [reader](../../devtools/hsp90_crystal_inputs.py) checks every original digest,
heavy-atom name and element, fused-ring connectivity, N7→C12
substitution and nitrile attachment. All CCD graphs are neutral.
The derivatives also change the groups at the positions mapped
to C1 and C5. The measured coordinates stay fixed. RDKit assigns
the CCD hydrogen counts without adding hydrogen positions.
Swapping N7 and N9 protonation and moving the C8 double bond
gives a 9H sensitivity. Only that graph accepts at N7 in the
centered atom test. Neither form places an acceptor inside
the other parent copy's water sphere. Replacing terminal
nitrile N with CH at identical coordinates disables the match
for both derivatives. These numerical negatives do not claim
bound ethynyl poses.

### Recovered positions and controls

The [driver](../../devtools/hsp90_water_replacement.py) applies MolSysMT
`least_rmsd_fit` in double precision with one CPU thread. Only
the specified Cα atoms enter the fit. The same transform carries
the ligand and every water. The original protein and ligand
coordinates give the internal distances and angles. Each original
water becomes one PHMT acceptor sphere. `PoseEvaluator` checks
the nitrile tip explicitly and the entire ligand for the parents.

| Reference → mobile | Local Cα RMSD (Å) | Mapped ring RMSD (Å) | N to original water (Å) | Nearest new water (Å) | Control water offset (Å) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4FCP A → 4FCQ | 0.344 | 0.781 | 0.320 | 3.116 | 0.376 |
| 4FCP B → 4FCQ | 0.798 | 1.120 | 0.414 | 3.103 | 0.481 |
| 4FCP A → 4FCR | 0.788 | 0.660 | 0.488 | 3.930 | 0.426 |
| 4FCP B → 4FCR | 0.280 | 1.001 | 0.355 | 3.962 | 0.552 |

Across 12 parent-to-derivative fits (four local and eight
alternative global fits) the terminal N is 0.260–0.488 Å from
the original target. All 36 radius tests identify an acceptor
and no water inside the sphere. The 12 radius tests on four
parent-to-parent fits retain a unique water without a positional
ligand match. At 1.2 Å all 16 negative controls fail. The control
water keeps all three partners within 3.5 Å in every copy.
No missing structures, excluded copies or unassessed probes.
The two independently measured contact geometries remain two
observations regardless of the number of fits.

`site_replacement` describes an acceptor at the original oxygen,
no competing modeled water and the required heavy-atom distance.
N21 to Asn51 ND2 is 3.098 Å and N4 to ND2 is 3.160 Å. OD1 is
4.995 and 4.996 Å away. An amide flip would change the chemical
assignment. The carbon–nitrogen–ND2 angles of 103.96° and
103.31° fail both cutoffs. Keep distance, acceptor-axis angle
and the unknown donor–H–acceptor angle distinct. A threshold
of 100° in the notebook is a post hoc illustration. Neither
directional rule has been calibrated by this case.

### Evidence strength and independent check

HOH A408 and B401 have unit modeled occupancies, B values
18.46 and 21.16 Å², and real-space correlations 0.991 and
0.970. The four control oxygens have correlations from 0.975
to 0.988. All ligand heavy atoms have occupancy 1.00.
[wwPDB validation](https://www.wwpdb.org/validation/2016/XrayValidationReportHelp)
flags both parent ligand geometries, including angles involving
N7. All derivatives have geometry warnings too. The
[case table](../../docs/content/validation/hsp90_water_replacement.md#weigh-the-experimental-evidence)
distinguishes the 4FCQ atom with weaker local density from the
better-supported 4FCR tip. No added protons, omit calculation,
re-refinement or energetic interpretation.

The [verifier](../../devtools/verify_hsp90_pair.py) reads the mmCIF files through
Biopython and the full orthorhombic CCP4 grids through their
headers and float32 data. SciPy aligns the original Cα rows,
transforms the two sites back to the mobile crystal and checks
distances and RMSDs within 10⁻⁶ Å and approach angles within
10⁻⁵°. It checks both chains where present, all map symmetry
operators and the closest lattice translations. All nearest
waters agree with the chain-local read. The closest second
occupant across either site and all fits is 2.851 Å away.
This reuses the selected mapping and graphs. It cannot verify
the correct tautomer or the physical definition of a hydrogen bond.

Linear interpolation of 863 water positions, 24 protein atoms
and four ligand atoms agreed with the normalized Gemmi values
to 0.0006 grid standard deviations. Each saved plane samples
the original grid every 0.05 Å. Positive x points from the water
or nitrile nitrogen to ND2. Negative y faces N7 or the nitrile
carbon. Oversampling does not change experimental resolution.
These are sections of PDBe maps, with no new map refinement.
The [figure](../../docs/content/validation/figures/hsp90_density.png) is the executed notebook PNG.

## Evidence and replay

Acquired from the [wwPDB archive](https://www.wwpdb.org/about/usage-policies)
and [PDBe](https://www.ebi.ac.uk/pdbe/about/public-data-access-statement)
on 2026-12-29 under CC0. Credit Davies et al. and the depositors
of [4FCP](https://doi.org/10.2210/pdb4fcp/pdb),
[4FCQ](https://doi.org/10.2210/pdb4fcq/pdb) and
[4FCR](https://doi.org/10.2210/pdb4fcr/pdb).
The [shared data root](../validation_collection.md#shared-validation-data-on-ixtlilton)
contains `phmt-hsp90-water-20261229.ay87zEo8/`. Its `SHA256SUMS`
has SHA-256 `b442d5979cf4c2ea070573adbed1632f6ecbb427d6158cf197e89ee57e2431fa`.
All 23 members verified. `input-urls.tsv` links the 12 original
files. For each entry the archive contains an mmCIF, the CCD
CIF, validation XML gzip and PDBe CCP4 map. The reader pins
all input SHA-256 values. `source.sha256` covers the measurement
overlay on `7f9907e`, portable files, figure, tests and notebook.

Each unit directory contains `run.json` with full primary queries,
negatives, versions and Ackredit data (11 items and 15 uses).
The following three files agreed byte for byte under both length
policies. The copies in Git support the [replay tests](../../devtools/tests/scientific/test_hsp90_water_replacement.py).

| Result | SHA-256 |
| --- | --- |
| [series.json](../evidence/hsp90_water_replacement_20261229.json) | `51bdd1ff2d7ba3d04a8bee549f27b0ec5ec09376413d85bd8f6a2b20640d07b0` |
| [verified.json](../evidence/hsp90_crystal_checks_20261229.json) | `d8cabf096ca2247e0bd7e22bcdf1a2480f0b58dd9036993c9ec59434d7d50663` |
| [planes.npz](../evidence/hsp90_density_planes_20261229.npz) | `5901932148d050aa0c7bf957cc8e3be2563862a5405a4cfb8fd79590d4001897` |

Coordinates, distances and plane axes use angstroms. B values
use Å². Angles use degrees. Keys concatenate the PDB entry
and author chain. Ligand indices are positions in the copy's
`order` array. Water keys use author numbers within that copy.
Each fit key is reference/mobile. `all_A` selects the first
Cα alternative, `all_B` the second. Each `tests` pair gives
the positional match and structural classification at the
keyed radius. Independent checks list the first two water
distances across crystal neighbors.

Use Python 3.14.10 in `MolI_dev@3.14`, editable PHMT and
[MolSysMT 950998d1](https://git.uibcdf.org/MolI/molsysmt/src/commit/950998d1e4703c7ba29ae48ba357726a6b30ad0e),
Gemmi 0.7.5, Biopython 1.88, SciPy 1.18.1, RDKit 2026.9.2,
NumPy 2.5.5, PyUnitWizard 0.29.5+5.g4b68ca4 and Ackredit
0.12.2+6.g7b4814d. Editable distribution versions alone do
not identify the checkout. Use the [recorded execution limits](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#hsp90-water-replacement--2026-12-29)
and run from the source root.

```bash
review=/fast_data_2/MolI/pharmacophoremt/local_data/phmt-hsp90-water-20261229.ay87zEo8
(cd "$review" && sha256sum SHA256SUMS && sha256sum -c SHA256SUMS)
sha256sum -c "$review/source.sha256"
scratch=$(mktemp -d)
for unit in nm angstrom; do
    python -B -m devtools.hsp90_water_replacement --inputs "$review/input" \
        --output "$scratch/$unit" --unit "$unit"
    python -B -m devtools.verify_hsp90_pair --inputs "$review/input" \
        --output "$scratch/$unit"
    for file in series.json verified.json planes.npz; do
        cmp "$review/$unit/$file" "$scratch/$unit/$file"
    done
done
python -m pytest devtools/tests/scientific/test_hsp90_water_replacement.py
```

Retain this run. New inputs, fits, providers, chemical assignments,
density or eligibility criteria require a new identity. The
experimental series leaves binding thermodynamics, solution
occupancy, kinetics and prospective performance open.
