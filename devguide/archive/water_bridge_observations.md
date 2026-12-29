---
summary: Trace directed ligand–water–protein contacts across water exchange.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/203
status: resolved
opened: 2026-12-28
closed: 2026-12-28
verification: measured
area: [modeling, dynamics, validation]
guard: devtools/tests/scientific/test_galectin_contact_series.py
normative: devguide/hydration_design_plan.md
blocked_by: []
supersedes: []
---

# Water exchange and pharmacophore observations

## What

The [hydrated complex study](../flexible_receptor_plan.md#parallel-study-of-observed-interactions)
needs observations a reader can trace back to the ligand, waters and
protein. This first deliverable ends with one independently checked
solvated example. Ranking ligand modifications is a separate experiment.

## Why

A water oxygen can occupy a site without completing a path. A different
water can take over the same role. A count of water molecules or a sum
over contacts cannot establish how often a site bridges two partners.

## Analytical control fixed before evaluation

Use a nonperiodic arrangement of explicit neutral water molecules and
small endpoint analogues. The synthetic ligand donor L and receptor
donor D are ammonia nitrogens. A is a receptor carbonyl oxygen.
S is a fixed site at the origin with radius 0.08 nm. Use a second
site T for the two-water case. Count each distinct directed path,
then count the union of structures supporting a path through S.
An arrow points from donor to acceptor. W1 and W2 identify oxygen
atoms, independently of the name of the occupied site.

| Structure index | Occupant of S | Expected ligand–receptor observations |
| ---: | --- | --- |
| 0 | W1 | L → W1 → A |
| 1 | W2 | L → W2 → A |
| 2 | W2 | L → W2 alone |
| 3 | W2 | W2 → A alone |
| 4 | Empty | None |
| 5 | Unassessed | Withhold the coordinates from the analysis even though this is a copy of 0. |
| 6 | W1 | L → W1 → A and L → W1 ← D |
| 7 | W1 | L → W1 ← D |
| 8 | W2 | L → W2 → W1 → A with W1 at T |

Expect seven occupied S observations out of eight assessed. Five
single-water paths reduce to four observations with at least one
single-water bridge. The separate order-two query adds one observation.
The combined support is 5/8 of assessed observations and 5/7 of
occupied observations. The change from 0 to 1 exchanges the mediator
without changing the directed site pattern. Indices 2 and 3 must not
be combined. At 6 the path connecting only receptor endpoints must
stay outside the ligand count.

## Acceptance

1. Use MolSysMT for explicit water paths at exact orders one and two
   with Baker–Hubbard legs. Check every accepted donor, hydrogen,
   acceptor and observation index. Keep the assessed domain distinct
   from the occurrence list. Expose ambiguity or missing coverage.
2. Repeat under nm and angstrom policies, a common rigid transform and
   a permutation of source atom indices with the maps carried along.
   Preserve an executable cookbook with independent expected values.
3. Before accepting a hydrated complex, verify the protein, ligand,
   chemical state, water model, source atom identities, times and
   periodic images. Independently inspect both a bridge and its loss
   or exchange. Reproduce a small withheld time interval from the
   original coordinates. Report exclusions, gaps and unresolved roles.
   A synthetic result alone leaves this proposal open.

## Measured control

Run `water_bridge_exchange_20261228` matched the [predeclared observations](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/68b1786ee82374259de63a98a93acc7394a3eb54/devguide/pending_proposals/water_bridge_observations.md).
See the [case](../../docs/content/validation/water_bridge_exchange.md),
[executed notebook](../../docs/content/cookbook/water_bridge_exchange.ipynb) and
[measurement and Ackredit payload](../evidence/water_bridge_exchange_20261228.json)
with SHA-256
`e29167deba49685fc7d74ea018f8123f2e65a67c8011e262d14f53ea6f6d00a5`. The
record includes the hashes of the notebook, replay helper and guard
on top of `68b1786`, versions, every site assignment, ordered atom
triples, observed features, terminal roles and the sets counted.
Each path has a list of donor–acceptor label pairs followed by the
corresponding donor–hydrogen–acceptor source indices.

- MolSysMT [950998d1](https://git.uibcdf.org/MolI/molsysmt/src/commit/950998d1e4703c7ba29ae48ba357726a6b30ad0e)
  assessed the eight requested structures for each exact order.
  S was occupied in seven. Six order-one paths include one between
  receptor endpoints. Five retained paths span four structures.
  One order-two path adds structure 8. Support is 5/8 and 5/7
  conditional on occupancy.
- PharmacophoreMT formed six models with a ligand donor and two
  valid empty models from the individual hydrogen bonds. At 2 the
  donor exists without a complete path. At 6 there are two required
  roles at S. At 8 a direct replacement would have to reach the
  protein partner of T. No placement or scoring was attempted.
- The [eight tests](../../devtools/tests/scientific/test_water_bridge_exchange.py)
  compare atom triples, pattern identity, feature coordinates and
  saved text. They also check reindexing, rigid motion, reversed
  request order, two length policies, restoring the withheld structure,
  ambiguity, boundary distances and unmapped waters.

From the checkout under the [local limits](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#water-bridge-control--2026-12-28),
run `python -m pytest devtools/tests/scientific/test_water_bridge_exchange.py`.
To inspect the data behind the record, use the same offline replay
under `MPLBACKEND=Agg` with the declared package versions.

```python
import ackredit
import json
import pharmacophoremt as phmt
from devtools.tests.scientific._cookbook import replay

with (
    ackredit.session("Hydration observations"),
    ackredit.capture("Synthetic water exchange") as capture,
    phmt.attribution(),
):
    observed = replay("water_bridge_exchange.ipynb")
credits = json.loads(capture.attribution.to_json())
for i in observed["assessed"]:
    print(i, observed["sites"][i], observed["one"][i], observed["two"][i],
          observed["required_roles"](i))
```

## Galectin inputs

Separate input review `galectin_input_review_20261228`. We inspected
[J. Choutka's galectin-3 deposit, v2](https://zenodo.org/records/20086271)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The original recipe digest refers to [the input review revision](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/7e1fc6921f6f42dd530f007f373aa868b3f0fc4f/docs/content/cookbook/galectin_water_inputs.md).
The current recipe also links to the [mapped results](#mapped-galectin-results).
The [recipe](../../docs/content/cookbook/galectin_water_inputs.md)
names the four original members. Bounded reads of the public RAR
supplied them unchanged. The archive README identifies the byte ranges
and their hashes. We inspected the supplied preparation scripts as
text. We executed only our own review. The complete 4.2 GB archive
was never needed. Its full checksum remains unverified.

On Ixtlilton, [shared root](../validation_collection.md#shared-validation-data-on-ixtlilton)
directory `phmt-galectin-inputs-20261228.RYN6154E/` has a seven-entry
`SHA256SUMS` with SHA-256
`3956e77027ec073713ffe82e4d9c4aad7263d7edea8152a1b12e6492dff67857`.
All entries verified. The input SHA-256 values are

| Source member | SHA-256 |
| --- | --- |
| `solvated_system.prmtop` | `d508d0332104472d67fc4dba03800a46cf70bd48de47491a62426e66eeb156e5` |
| `solvated_system.pdb` | `aa98baf86da3473f863a182dc77a39c89f7fa5e3eca80400dc51282c942f8545` |
| `thiolactose.sdf` | `26efa3023784ad86a4ea5cd3d6dafe3750b345cc14fdcf9223c92ace4ab199cd` |
| `rest_thiolactose_combined_10frames.dcd` | `323d61fa6c3aa3609060c4d5d4a02d714ecae549cadc704611b27401c9628f1e` |

Run the following from the trusted checkout. Inspect the manifest
digest before checking individual entries. `run.json` records the
recipe digest, Python 3.14.10, the same MolSysMT revision, OpenMM 8.6.1,
MDTraj 1.11.2, RDKit, NumPy, PyUnitWizard, Ackredit and the actual
attribution items and uses. `replay.txt` holds the original stdout.

```bash
sample=/fast_data_2/MolI/pharmacophoremt/local_data/phmt-galectin-inputs-20261228.RYN6154E
(cd "$sample" && sha256sum SHA256SUMS && sha256sum -c SHA256SUMS)
export GAL_INPUTS="$sample/input"
python -B - <<'PY'
import os
import re
from pathlib import Path
import ackredit

recipe = Path("docs/content/cookbook/galectin_water_inputs.md")
scope = {}
with ackredit.session("Galectin input review"), ackredit.capture("Thiolactose") as capture:
    for cell in re.findall(r"^```python\n(.*?)^```", recipe.read_text(), re.M | re.S):
        exec(compile(cell, str(recipe), "exec"), scope)
PY
```

The provider logs the expected chemical inconsistency on stderr.
The review preserved 10 × 23,767 finite positions and ten boxes.
The PDB element sequence agrees. The 45 mapped ligand atoms at indices
2230–2274 match the SDF elements and 46 edge pairs under the declared
order. Both the explicit MolSysMT stereo route and a separate RDKit
read with hydrogens retained gave this topology. The native projection
omits SDF property blocks. The original SDF retains them. These checks
leave the transfer of stereochemistry and protonation open.

The 7,164 three-atom water groups each have exactly two O–H bonds.
Two independent preparation questions remain.

1. AMBER declares the protein and ligand separately. The current
   reader reports the ligand as a separate connected component inside
   the protein molecule. The 2,275-atom protein selection overlaps
   all 45 ligand atoms, also with the topology alone.
   [MolSysMT #812](https://git.uibcdf.org/MolI/molsysmt/issues/812)
   owns the boundary.
2. The graph lacks formal charges, orders, covalent multiplicities
   and atom and bond aromaticity. `get_water_sites` correctly stops
   at missing formal charges. [MolSysMT #813](https://git.uibcdf.org/MolI/molsysmt/issues/813)
   requests a mapped preparation route. Preserve the original positions
   and verify every transferred atom and bond. A count of zero paths
   would be incorrect here.

The source `code/combine_and_prune_rest.py` joins three replica-zero
extracts, images, fits and subsamples them. MolSysMT returned no times.
Use this sample for structural checks only. Validate local images
against a traceable original before trusting bridges. For time-resolved
analysis acquire continuous, separately identified bound intervals.
The [other public candidate](https://zenodo.org/records/13737481)
describes selected HIF-2α unbinding paths with waters. We reviewed
metadata only. Selected exit paths could test loss of a contact.
They cannot establish equilibrium site populations by straightforward
counting.

## Structural test on the deposited images

Protocol of 2026-12-28, after the input and mapping checks and before
counting paths. Use the frozen [galectin inputs](#galectin-inputs).
Assess the supplied aligned structures as ten separate geometries.
Their adjacency carries no time or independence assumption.

- Build a separate declared graph using the AMBER partition, an explicit
  peptide template (charged termini, HID at 158, 208 and 217, HIE at
  223), the SDF and neutral O–H–H groups. The initial Pro113 H maps to
  template H3. Match every element, hydrogen parent and bond endpoint.
  Reject ambiguous maps or extra bonds. The first mapping check gave
  2,230 protein atoms and 2,256 matching bonds.
- Use the water oxygens within 0.80 nm of any ligand atom in any
  supplied structure. Keep their complete molecules. Check the bound
  from donor–H lengths for two Baker–Hubbard legs. Trace ligand–protein
  paths with one or two waters in the supplied images. Compare the
  same graph with minimum images using the supplied boxes. Flag
  differences and leave the original periodic orientation unresolved.
- Report support by distinct structure and exact order. Preserve the
  source triples, directions and ligand features. Recheck all accepted
  legs with a second reader of the DCD. Independently enumerate at
  least the one-water control from ligand hydroxyl donors through
  water to backbone carbonyl O atoms. Include negative observations.
- Define trial site centers from water positions in structure 0.
  For an illustrated one-water path, require presence at 0. Select
  the directed endpoint pattern with most supporting structures at
  indices 0–4, breaking ties by increasing ligand index, protein index
  and donor-first endpoint roles. Use the lowest matching oxygen index
  at 0. If none exists, report that result. At the frozen center check
  all 7,164 oxygens within 0.12 nm and repeat at 0.10 and 0.14 nm.
  Report occupancy, the same path there and the same path anywhere.
  Flag multiple occupancy. Report 5–9 separately without retuning.
  This is a worked geometric example, independent of elapsed time.

## Exploratory site after the empty first structure

The first run of the incident selection returned no order-one path
at 0 or 1. The criterion above therefore selects **no center**.
Keep that negative result. The sole order-two path at 0 has two ligand
endpoints. An incident query alone would give a false positive here.

As a separate teaching example, take the earliest structure among
0–4 with a complete order-one ligand–protein path. Use that structure
as the anchor instead of 0 and keep the other ranking and radius
rules unchanged. Report all outcomes including zero recoveries at
5–9. This adaptation follows inspection of incident path counts.
It has no independent predictive interpretation.

## Mapped galectin results

The [worked example](../../docs/content/cookbook/galectin_water_paths.ipynb) and
[validation case](../../docs/content/validation/galectin_water_paths.md) use a separate
declared graph on the same ten structures. Liliana M. Moreno-Vargas
owns the 2026-12-28 review. The original raw carrier check above
retains its own result. Two issues remain open for the upstream
reader and general preparation workflow.

### Model and limits

The [case driver](../../devtools/galectin_water_paths.py) pins the four original
members by digest. Their AMBER partition gives protein indices 0–2229,
thiolactose 2230–2274, then 7,164 complete waters. It never uses the
overlapping protein selection in [MolSysMT #812](https://git.uibcdf.org/MolI/molsysmt/issues/812).
The declared peptide and ligand are separate from the mechanical
model. [MolSysMT #813](https://git.uibcdf.org/MolI/molsysmt/issues/813)
owns a general recipe. The case uses existing public provider operations.
The source labels use PDB chain A residues 113–250 with the AMBER
atom indices, starting at zero.

1. Build the MolSysMT explicit peptide template in the [declared states](#structural-test-on-the-deposited-images)
   with ammonium and carboxylate termini. Match element, name and
   sequence position, including the single Pro113 naming adjustment.
   Load the pinned ligand SDF with the explicit RDKit stereochemistry
   route. Keep original properties in the file. Use MolSysMT aromaticity
   perception for the in-memory projection. Represent each retained
   water as an explicit neutral RDKit water graph. The model assumes
   these states. No protonation prediction or partial-to-formal charge
   conversion was performed.
2. The source graph matched all 16,630 edge pairs, including the
   protein, SDF and both hydrogens of every water. The longest X–H
   bond in these coordinates was 0.13360035 nm. The 0.80 nm bound
   therefore covers the first two waters along any eligible path
   in the deposited images. The local union includes 1,262 waters.
   Map the 6,061 merged atoms back to source indices and compare
   every element, edge, position and box. The last two agree within
   10⁻¹² nm. MolSysMT recovered the retained water triples.
3. Apply the two exact orders with Baker–Hubbard geometry (H–A below
   0.25 nm and D–H–A above 120°) and ligand incident scope. Both
   calculations assessed all ten structures. Reverse traversal when
   needed while preserving each donor and acceptor. Separate paths
   with both endpoints on the ligand. For each retained path require
   the corresponding role in the PharmacophoreMT model from individual
   ligand–water hydrogen bonds. The supplementary MolSysMT
   `smarts_donor_acceptor` check found no ineligible solute endpoint.
   The results of the minimum-image comparison apply to this retained
   graph and the supplied boxes only.
4. The [second reader](../../devtools/verify_galectin_paths.py) uses MDAnalysis
   2.11.0 to inspect the original AMBER and DCD in angstrom. It checks
   the ten ligand stereocenters with RDKit against the SDF in every
   structure. Independent enumeration over all water oxygens with
   indexed N/O donors and N/O acceptors found the same one-water
   triples, including zero paths from ligand hydroxyl donors to
   backbone carbonyl O via water. It verified all 276 contributing
   leg occurrences, including the ligand-only cases. Maximum H–A was
   2.48543 Å or less and minimum D–H–A exceeded 120.51°. The control
   does not independently enumerate every possible two-water path.

The [projection](../evidence/galectin_water_paths_20261228.json)
retains source atom triples for all 102 paths, the observed features,
eligibility checks and site distances. The
[independent table](../evidence/galectin_site_geometry_20261228.csv)
contains both water hydrogens and the shared Arg186 contact. The
source is [Choutka v2](https://zenodo.org/records/20086271), CC BY 4.0.
The tables are derived analysis under the same terms.
The [offline guard](../../devtools/tests/scientific/test_galectin_water_paths.py) checks their hashes, the
stored notebook output, the negative anchor and the exact role changes.

### Results by structure

| Structure index | Ligand features with waters | One water | Two waters | Ligand only |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 5 | 0 | 0 | 1 |
| 1 | 11 | 0 | 8 | 1 |
| 2 | 10 | 5 | 8 | 3 |
| 3 | 9 | 1 | 3 | 3 |
| 4 | 10 | 1 | 7 | 1 |
| 5 | 11 | 2 | 8 | 5 |
| 6 | 11 | 2 | 11 | 2 |
| 7 | 10 | 5 | 7 | 3 |
| 8 | 9 | 2 | 3 | 1 |
| 9 | 8 | 2 | 5 | 2 |

The 20 single-water and 60 two-water ligand–protein paths give
support in eight and nine structures respectively. Their union
covers nine. Ten one-water paths and twelve two-water paths start
and end on the ligand.

The strict anchor at 0 failed. The [exploratory rule](#exploratory-site-after-the-empty-first-structure)
picked oxygen 10951 at 2. Both the O7x → water → Glu165 OE1
and O7x → water ← Arg186 NH2 paths occur there. The same Glu165
path occurs at 3 through oxygen 9682. The site is also occupied
at 4 and 6 within 0.12 nm. At 4 the O7x hydrogen is 5.03 Å away.
At 6 OE2 participates. In 5–9 the exact directed OE1 pattern is
absent anywhere. At 8 the ligand accepts from a water that also
donates to OE1. Assess both roles and a carboxylate-level alternative
when testing designs. Avoid converting this single observation into
a mandatory screening feature.

### Reproduce the mapped sample

Use the [shared data root](../validation_collection.md#shared-validation-data-on-ixtlilton)
on Ixtlilton. The new directory `phmt-galectin-paths-20261228.SdOrsLZU/`
has eight verified entries in `SHA256SUMS` with SHA-256
`1b48042e7922338459766edb613b2eb256626bb6e02be84f6654bcef2861e7a4`.
`source.sha256` identifies both drivers, two derived tables and the
executed notebook. The source base was `a179d0e` with these new files.
Use the checkout containing the drivers for replay. The two unit
directories contain `observations.json` and `run.json` with the
actual atom maps, package versions and complete Ackredit attribution.
`verify.json` holds the independent checks and `geometry.csv` the
selected measurements in angstrom and degrees. No archive member
replaces the earlier input review.

Use Python 3.14.10 in `MolI_dev@3.14` under the
[local limits and check record](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#mapped-galectin--2026-12-28).
The editable sources were PharmacophoreMT on the stated base and
[MolSysMT 950998d1](https://git.uibcdf.org/MolI/molsysmt/src/commit/950998d1e4703c7ba29ae48ba357726a6b30ad0e).
The archive README records the native module digest. The run used
OpenMM 8.6.1, MDTraj 1.11.2, RDKit 2026.9.2, NumPy 2.5.5,
PyUnitWizard 0.29.5+5.g4b68ca4 and Ackredit 0.12.2+6.g7b4814d.

```bash
base=/fast_data_2/MolI/pharmacophoremt/local_data
inputs="$base/phmt-galectin-inputs-20261228.RYN6154E"
review="$base/phmt-galectin-paths-20261228.SdOrsLZU"
(cd "$inputs" && sha256sum SHA256SUMS && sha256sum -c SHA256SUMS)
(cd "$review" && sha256sum SHA256SUMS && sha256sum -c SHA256SUMS)
sha256sum -c "$review/source.sha256"
scratch=$(mktemp -d)
for unit in nm angstrom; do
    python -B -m devtools.galectin_water_paths --inputs "$inputs/input" \
        --unit "$unit" --output "$scratch/$unit"
done
cmp "$scratch/nm/observations.json" "$scratch/angstrom/observations.json"
cmp "$scratch/nm/observations.json" devguide/evidence/galectin_water_paths_20261228.json
python -B -m devtools.verify_galectin_paths --inputs "$inputs/input" \
    --run "$scratch/nm" --report "$scratch/verify.json" \
    --site-table "$scratch/geometry.csv"
cmp "$scratch/geometry.csv" devguide/evidence/galectin_site_geometry_20261228.csv
python -m pytest devtools/tests/scientific/test_galectin_water_paths.py
```

The two observations files had identical SHA-256
`de8b90ae6fa764aa182f291d6a3895e6604259b245c4f2a2c5a23585bf898817`.
The independent CSV has SHA-256
`b6be4db9ea9e18852af83178714a16e008184809e8cb30a72fa1d7147cb155ba`.
Verify the input and review manifest digests against the values above.
Follow the [scratch cleanup workflow](../validation_collection.md#run-scratch-and-cleanup)
after the comparison.

## Continuous galectin control

Protocol fixed on 2026-12-28 before launching dynamics. The objective
is to recover an observed ligand–water–protein contact and a change in
one continuous signal at known times. This tests observation, atom
identity and coverage. It cannot establish equilibrium populations,
residence times, Markovianity, screening benefit or displacement energy.

### Source and conditions

Use the original [PRMTOP and starting PDB](#galectin-inputs) with their
exact atom order. Start a **new** short trajectory. Exclude all ten
combined REST2 structures from the clock. Require identical PDB and
topology atom names, elements and parent groups. Use the cubic AMBER
cell, checking its agreement with CRYST1 to the latter's precision.
Preserve the source parameters, 7,164 explicit three-site waters, no
added ions and net charge about +4 e. This is a charged finite box.

Use OpenMM CPU on one logical processor with the deposited partial
charges and LJ parameters, PME at 1 nm and tolerance 0.0005.
Constrain X–H bonds. Verify both O–H constraints and the retained
harmonic H–O–H term for every water. The source topology supplies no
H–H distance constraint. Use a flexible angle explicitly and keep a
1 fs step. Minimize for up to 250 iterations. Run one unrestrained
constant-volume Langevin middle trajectory at 300 K with friction
1/ps, integrator seed 20301 and thermal velocity seed 20302.
Use MolSysMT to advance the simulation. Discard the first 1,000 steps
as startup. Save steps 1,000 through 3,000 inclusive at stride 50,
including coordinates, cell, step, time, replica identity and energy.
No claim of equilibration follows from this short startup. Stop on
nonfinite state, broken mapping, incomplete coverage or time gaps.

### Analysis and independent check

1. Treat the first 21 saved frames as the initial interval. Reserve
   the last 20 for verification. Do not count the edge across this
   split in the verification. Use the fixed [chemical model](#model-and-limits).
   Compare the PRMTOP molecule partition to the declared source axis.
   Recheck atom positions and stereochemistry. Analyze the unwrapped
   solute in one image. Check ligand heavy-atom RMSD against the
   starting PDB after fitting protein Cα at 144, 158, 160, 165, 174,
   181, 184 and 186. Require RMSD at most 0.30 nm for bound-pose
   eligibility. Repeat with all protein Cα. Treat disagreement as
   unassessed. Report fit residuals.
2. Use original periodic boxes, indexed hydrogen atoms and the same
   ligand and protein endpoints as in the structural test. Require
   each Baker–Hubbard leg in the **same frame**. Measure one- and
   two-water paths separately. Retain raw molecular identities,
   ligand features and owner indices. Cross-check minimum images
   by translating an entire participating water by one box vector.
3. For each adjacent pair inside the reserved interval, distinguish
   disappearance of a directed one-water endpoint pattern from
   replacement of its mediator. Identify the earliest lost pattern
   (ligand index, protein index, donor first at each end as tie rules).
   Require an actual loss or exchange, and report a null outcome
   if none occurs. Follow the previous mediator and determine which
   leg fails. Track the original Glu165 and Arg186 hypotheses separately,
   including switches of carboxylate oxygen or ligand role.
4. Independently read the original positions and times, enumerate
   single-water contacts using every water in the periodic box and
   check donor, H and acceptor geometry for reported paths. Verify
   the selected change against the stored coordinates and compare
   both length policies. Publish a small portable exercise with
   the full time axis, a negative control and the measured geometry.
   Do not infer exchange between saved samples or bridge across gaps.

## Timed galectin result

Completed 2026-12-28 against the [protocol before dynamics](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/bd8f03b3ebfdec1ea0abaa7a336e6f29da24ab49/devguide/pending_proposals/water_bridge_observations.md#continuous-galectin-control).
The [case](../../docs/content/validation/galectin_contact_series.md), [executed notebook](../../docs/content/cookbook/galectin_contact_series.ipynb)
and [guards](../../devtools/tests/scientific/test_galectin_contact_series.py) cover
`galectin_contact_series_20261228`. The [41 records](../evidence/galectin_contact_series_20261228.json)
have SHA-256 `0b23dfa619394a465c7acba8f98b2a365870e30504e93f5c67824b4fcb8874cb`.
The [measured legs](../evidence/galectin_contact_geometry_20261228.csv) have
SHA-256 `ce53ed0ccf2c7d5d66738f5438b5f94401a9ce6afb63a22b23856bdcd295051d`.

- One continuous segment `galectin-203-a` from the [starting PDB](#galectin-inputs).
  The [simulation](../../devtools/sample_galectin_interval.py) checked
  all 23,767 particle identities and the AMBER cell (6.33138334 nm)
  against the PDB, then confirmed all 14,328 water O–H constraints
  and 7,164 angle terms. The requested settings and the resulting
  model can differ. A separate probe with `rigidWater=True` also
  retained the angular term at O2275. See the consumer reproduction
  and preparation diagnostic proposal [MolSysMT #814](https://git.uibcdf.org/MolI/molsysmt/issues/814).
  The trajectory explicitly used `rigidWater=False` with X–H constraints.
  The deposited partial charges sum to approximately +4 e. We added
  no ions and made no attempt to equilibrate this finite charged cell.
- After minimization the potential energy was −359199.79 kJ/mol.
  OpenMM CPU and MolSysMT `molecular_dynamics.run_steps` reached
  step 3,000 without reinitializing velocities. Step 1,000 is
  frame and structure index 0. Index *i* corresponds to step
  1000 + 50*i* and time 1 + 0.05*i* ps. The original clock is in
  `sample/clock.json`. Time in the portable table uses the checked
  integer steps, avoiding accumulated floating-point error.
  No gap, restart, missing observation or discarded pose occurred
  among the 41 saved frames. The 20 reserved frames start at 2.05 ps.
- The [analysis](../../devtools/galectin_contact_series.py) reuses
  the [mapped chemistry](#model-and-limits). Every hydrogen parent
  and bond agreed, with longest X–H 0.1336 nm. All 132 waters in
  the periodic 0.80 nm union were retained whole. Ligand heavy-atom
  RMSD reached 0.11420 nm after the local fit and 0.11250 nm after
  the full fit. Maximum Cα residuals were 0.04127 and 0.07074 nm.
  Pose checks used the unwrapped solutes. Contact measurements
  used original positions and boxes. Both minimum-image and direct
  calculations agreed for every reported path. Moving O19261 and
  its two hydrogens by the first box vector preserved all single-water
  paths under periodicity. Ignoring periodicity lost the chosen path
  in the shifted copy. We did not fit a density map to this interval.
- Both unit policies produced identical observations, geometry and
  independent checks. Of 115 ligand–protein paths, 38 had one water
  and 77 had two. The supplementary endpoint check rejected none.
  Ten frames had no complete path. A further 34 paths were internal
  to the ligand. The [independent reader](../../devtools/verify_galectin_interval.py)
  read the AMBER file and DCD with MDAnalysis 2.11.0. The largest
  coordinate, box and time errors versus the raw series were below
  1.91 × 10⁻⁷ nm, 1.75 × 10⁻⁷ nm and 9 × 10⁻⁹ ps, respectively.
  RDKit recovered all ten ligand stereocenters in every frame.
  Enumerating all waters independently recovered the same directed
  one-water triples. All 387 reported leg occurrences passed the
  geometric check, including ligand-only paths. Two-water completeness
  still relies on the provider.
- Among 19 adjacent pairs within the reserved interval, two pairs
  show losses. From 2.45 to 2.50 ps both Arg144 nitrogens lose the
  route via O19261 to O8x. The NH1 path wins the index tie.
  Its ligand leg crosses both thresholds. At 2.55 ps only the
  distance fails, and at 2.60 ps the same atoms again form the
  path. NH1 still donates to the water at both negative samples.
  O8x retains an acceptor role through a separate two-water path
  to Trp181. The seven ligand roles and atom indices match at 2.45
  and 2.50 ps. This equality omits spatial coordinates and partners.
  From 2.90 to 2.95 ps O7x loses a path to **Glu184** OE1 via
  O7516. Neither Glu165 oxygen nor Arg186 NH2 appeared in a
  single-water path to O7x in either direction. We observed no
  complete mediator replacement for a persisting directed pattern
  within the reserved interval. The [analytical control](#measured-control)
  exercises that case.

This completes criterion 3 for observation traceability. It gives
no evidence for equilibrium weights, ligand optimization, metastability
or a transferable hydration site. The [next study](../hydration_design_plan.md#delivery-sequence)
compares spatial site definitions independently of the observed paths.
Keep the original negative outcomes and the synthetic missing-coverage
case when extending this work.

### Source and provider checks

Use Python 3.14.10 in `MolI_dev@3.14`, the PHMT source additions
over `bd8f03b` identified in `source.sha256`, OpenMM 8.6.1 (engine
`8.6.1.dev-b399af4`), RDKit 2026.9.2, NumPy 2.5.5, PyUnitWizard
0.29.5+5.g4b68ca4 and Ackredit 0.12.2+6.g7b4814d.
The measured provider is [MolSysMT d02ab624](https://git.uibcdf.org/MolI/molsysmt/src/commit/d02ab62439887324cf07e7f36104a3471e9318c2).
A temporary source snapshot on `PYTHONPATH` supplied its Python
files. The shared checkout remained at `950998d1`. There was no
Rust source change between them. We used the existing native module
with SHA-256 `baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
Installed editable version strings in `run.json` are distribution
metadata. Use these source identities and the
[execution limits](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#continuous-galectin--2026-12-28)
for replay.

For [MolSysMT #812](https://git.uibcdf.org/MolI/molsysmt/issues/812),
the [input recipe](../../docs/content/cookbook/galectin_water_inputs.md)
now checks every atom's molecule index. The PRMTOP alone, the PRMTOP
with the original DCD and the converted system preserved 7,166
molecules. Indices 2229, 2230, 2274 and 2275 mapped to 0, 1, 1 and
2 with zero ligand atoms in the protein selection. Raw water-site
perception still stopped at missing formal charges as intended.

For [MolSysMT #813](https://git.uibcdf.org/MolI/molsysmt/issues/813)
the [provider exercise](https://git.uibcdf.org/MolI/molsysmt/src/commit/d02ab62439887324cf07e7f36104a3471e9318c2/devtools/tests/test_galectin_water_sites.py)
passed for the real sample, including the separate template
assignment, the two mapped waters and H5MSM readback. The following
two provider modules passed all 18 tests together. Run in a checkout
of that revision with the original four inputs.

```bash
export MOLSYS_GALECTIN_INPUTS=/fast_data_2/MolI/pharmacophoremt/local_data/phmt-galectin-inputs-20261228.RYN6154E/input
python -B -m pytest --receptor=llm -p no:cacheprovider \
    tests/form/file_prmtop/test_molecule_partition.py devtools/tests/test_galectin_water_sites.py
```

Replaying the earlier [structural sample](#reproduce-the-mapped-sample)
in nm with this provider and the generalized drivers gave identical
observation and site geometry files. Use [the original checkout](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/7fa6c0a5aeeb7a4796cf4a7a0e96a20a85c9ca2c)
for its original source digest checks.

The shared directory `phmt-galectin-interval-20261228.BmIZ8Tl4/`
has 17 entries in `SHA256SUMS` with digest
`d8ecfa1fad42b6044e16eab86ccfbdda48b02207376fd313d3858e27b1c7e4d4`.
The two sample formats have SHA-256
`fbedab66f9c47ed4d8aa80e88028c60911ea3eb7b38c9e574e2c8df02ba81195`
for `trace.npz` and
`4519425415116a27c21f729ae7d1d2fbaa683efbe5a008f1721afbc0fe7caba7`
for `sample.dcd`. Each unit directory (`nm`, `ang`) holds
`observations.json`, `run.json` with source axis and complete Ackredit
payload, `check.json` with all leg measurements and `target.csv`.
The simulation log and provenance, provider tests, separate constraint
probe and carrier checks are retained alongside them.

### Replay the interval

Use the [shared root](../validation_collection.md#shared-validation-data-on-ixtlilton)
and the [source checksums](#galectin-inputs). In a development checkout
with the provider revision above, use one CPU and numerical thread,
including `OPENMM_CPU_THREADS=1`. Extracting from the recorded trajectory
is independent of generating a new Langevin trajectory.

```bash
base=/fast_data_2/MolI/pharmacophoremt/local_data
inputs="$base/phmt-galectin-inputs-20261228.RYN6154E"
review="$base/phmt-galectin-interval-20261228.BmIZ8Tl4"
(cd "$inputs" && sha256sum -c SHA256SUMS)
(cd "$review" && sha256sum SHA256SUMS && sha256sum -c SHA256SUMS)
sha256sum -c "$review/source.sha256"
scratch=$(mktemp -d)
for unit in nm angstrom; do
    python -B -m devtools.galectin_contact_series --inputs "$inputs/input" \
        --sample "$review/sample" --output "$scratch/$unit" --unit "$unit"
    python -B -m devtools.verify_galectin_interval --inputs "$inputs/input" \
        --sample "$review/sample" --run "$scratch/$unit"
    cmp "$scratch/$unit/observations.json" devguide/evidence/galectin_contact_series_20261228.json
    cmp "$scratch/$unit/target.csv" devguide/evidence/galectin_contact_geometry_20261228.csv
done
```

For a **new run** use the same inputs and a fresh directory.

```bash
python -B -m devtools.sample_galectin_interval --inputs "$inputs/input" \
    --output "$scratch/new"
```

Use `--sample "$scratch/new"` and new output directories for both
readers. Verify the sampling and geometric invariants. A seed does
not guarantee identical trajectories across builds. Preserve each new
result under a distinct identity even when the conditions match.
