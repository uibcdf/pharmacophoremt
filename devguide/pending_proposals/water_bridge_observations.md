---
summary: Trace directed ligand–water–protein contacts across water exchange.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/203
status: partial
opened: 2026-12-28
closed:
verification: measured
area: [modeling, dynamics, validation]
guard: devtools/tests/scientific/test_water_bridge_exchange.py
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

## Next check

Follow the [hydration plan](../hydration_design_plan.md#admit-a-solvated-complex).
Repeat the input recipe after the two provider follow-ups. Independently
inspect a positive and an interrupted or exchanged path on a held-out
time interval with a verified atom map and periodic images. The missing
time axis and chemistry leave criterion 3 open. Preserve each later run
under a distinct identity and link its worked example.
