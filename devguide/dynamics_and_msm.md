# Pharmacophores for a flexible receptor

The [flexible receptor plan](flexible_receptor_plan.md) sets the order
of experiments and the criteria for advancing. This page retains the
construction rules, literature, protocols and measured outcomes.

## A model for each structure

[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
tracks this priority. Start with a possible binding site and a prepared
receptor. A static model is the one-member case. Repeat the same construction
on an ensemble from elastic modes or a molecular dynamics trajectory. A
ligand or a docking run is optional for this step.

1. Identify the reference, chemical state and ordered receptor atom map.
   Keep a stable site identity across structures. Record missing atoms,
   hydrogen placement, protonation changes and unusable members explicitly.
2. For each usable structure build complementary ligand features and steric
   exclusions from **that structure**. Preserve the source atom pairs,
   query parameters, native model, structure index and external ID separately.
   Alternative hypotheses within one structure count as one observation
   for support. Preserve the alternatives behind any match.
3. Compare internal distances before comparing positions. To superpose
   models or test poses from other coordinate systems, make the molecule
   whole, check periodic images, fit a declared stable local selection with
   MolSysMT and retain both the transform and residuals. Apply the same
   transform to centers, rotate directions and transport the pose consistently.
4. A pose needs every required feature and clearance **together** in one
   structure. Report the static decision, supporting members, failed checks,
   unassessed members and total denominators. Test against the
   [two-structure control](../tests/test_public_receptor_generation.py)
   where combining evidence across structures would accept an impossible pose.
5. Summarize persistent and alternative features by chemical identity,
   mapped source atoms and geometry. Preserve which features coexist and
   return representative observed models. An average of incompatible
   geometries can describe a site that never occurred.

| Source | Evidence to retain | What support means |
| --- | --- | --- |
| Static reference | Preparation, site definition, coordinates and exclusions | Baseline for the same system and recipe |
| ElastNetMT | Reference, modes, amplitudes, sign or sampling rule, seed, accepted and rejected geometries | Sensitivity to the sampled displacements. Equal counts have no equilibrium interpretation. |
| Molecular dynamics via MolSysMT | Topology and trajectory digests, structure indices, step IDs, times, units, periodic cell, preparation, replica, stride and analyzed intervals | Descriptive support on the chosen frames. Population estimates require equilibration, weighting, autocorrelation and uncertainty checks across independent blocks or replicas. |

ElastNetMT owns elastic sampling. MolSysMT owns chemistry, trajectory access
and molecular geometry. BindingMT supplies mapped receptor occurrences and
any docking studies. TopoMT may supply pocket definitions. PharmacophoreMT
owns hypothesis construction, matching and interpretation.

## Kinetics in pharmacophore space

The [companion MSM plan](pharmacophore_msm_plan.md) defines microstates
directly from the 3D pharmacophores using the [shared comparison rules](pharmacophore_space.md).
The [first handoff](archive/pharmacophore_state_trajectory.md)
sent discrete synthetic sequences to Metabasis for transition counting.
The [known-pair control](archive/pharmacophore_basins.md#measured-comparison)
tests a constrained split. [Metabasis #6](https://git.uibcdf.org/MolI/metabasis/issues/6)
tracks recovery without that constraint.
A protein conformational MSM followed by pharmacophore extraction is
a separate comparator. Basin discovery, predictive kinetics and any
benefit in screening each require independent evidence. Adaptive
sampling remains a separate research question. The 187L results below
address the projection step only.

## Predict a future opportunity — 2026-12-31

[The time-split lesson](../docs/content/cookbook/fkbp_prediction.ipynb)
uses the same past allowance even for predictors that see only
the current observation. At 100 ps the full linear geometry
helps FKBP25 slightly and hurts FKBP12 relative to the raw class.
Adding history improves FKBP25 in nine blocks. About 86% of that
mean reduction comes from a smaller squared average error. This
[exploratory split](archive/fkbp_prediction.md) motivates measuring
replica variability. It gives no estimate of a physical memory time.

## Boundary visits and apparent persistence — 2026-12-31

For [#217](https://git.uibcdf.org/MolI/pharmacophoremt/issues/217)
the [recrossing lesson](../docs/content/cookbook/fkbp_cores.ipynb)
shows the effect of hiding observations or requiring confirmation.
An observed exit, a return and a repeated label have different
denominators. Retain the raw trajectory, gap mask, core evidence,
confirmation times and age since the most recent supporting
observation. Neither a retained label nor the chosen medoid implies
a long-lived physical state. [Measurements and decision](archive/fkbp_cores.md).

## Donor directions and transfer — 2026-12-31

The [follow-up](archive/fkbp_transfer.md) scores the same event
in FKBP12 and FKBP25. The fitted models gain less than 0.002 in
Brier score when explicit signed axes are added. At 100 ps only
327 of 4,568 FKBP12 intervals with equal endpoints lack an observed
exit. In FKBP25 the count is 1,729 of 5,351. Preserve the distinction
in studies of recrossing and commitment. [Inspect the comparison](../docs/content/cookbook/fkbp_transfer.ipynb).

## Direct molecular partition — 2026-12-31

In [FKBP12 E60Q](archive/fkbp12_ensemble.md) the same target and
exclusion observations reproduce 30,000 assignments, twelve transition
matrices and three group decisions without protein labels. Three out
of twelve elastic proposals pass the geometric checks. All map to
the starting class. See [measurements and replay](ensemble_validation_sequence.md#measured-decisions)
and the [predictive comparison](../docs/content/validation/fkbp12_ensemble.md).
Keep these geometric labels separate from kinetic basins.

## Shared exclusions — 2026-12-31

[Recompute both faces](../docs/content/cookbook/shared_exclusions.ipynb)
for [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194) with
[the native generator control](../devtools/shared_exclusions.py).
The [saved output](evidence/shared_exclusions_20261231.json) shows
the expected −0.08 and +0.52 nm margins to atom 6 in opposite order
for the two structures. The six ring atoms jointly limit the free
face to 0.211 nm. The [independent test](../devtools/tests/scientific/test_shared_exclusions.py)
checks the limiting identities, enumeration, shared geometry, reversal,
rotation, translation, both unit policies and an incomplete inventory.
Only the position-specific event changes.
[Interpretation](../docs/content/validation/shared_exclusions.md)
and [next stable-site test](flexible_receptor_plan.md#two-faces-with-shared-exclusions)
remain separate from the molecular ensemble qualification.

## Geometry and kinetics receipt — 2026-12-31

The [hydration comparison](archive/hydration_comparison.md#measured-comparison),
[two faces](#shared-exclusions--2026-12-31),
[segmented replay](archive/pharmacophore_state_trajectory.md#measured-comparison)
and [two-basin test](archive/pharmacophore_basins.md#measured-comparison)
share one environment record. Liliana M. Moreno-Vargas owns the
2026-12-31 internal measurement. Review it on an assignment or
provider change and preserve this original run.

Under the [shared data root](validation_collection.md#shared-validation-data-on-ixtlilton)
use `phmt-geometry-kinetics-20261231.2RuVGseP/`, SHA-256 of
`SHA256SUMS` `baec4e879939bfc3e6e3047be2f2424e2e03c29abc75ac608cd0294ba3109c33`.
All 20 members verified. The four portable results were byte
identical between nm and angstrom policies and matched the copies
under `devguide/evidence`. Each `run.json` retains versions and the
Ackredit payload for the executed branches. The upstream hydration
measurements carry their own attribution. See the [check record](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#geometry-and-kinetics--2026-12-31)
for resource limits, QA and deferred gates.

Base `ed466f6ee655decbff3ec930a22960b20ccea800` plus the new
drivers and controls identified by `source.sha256` ran on Python
3.14.10 in `MolI_dev@3.14` with NumPy 2.5.5 and SciPy 1.18.1.
The existing editable PHMT version string still reported `12dd65f`.
Use `environment.txt` for provider Git revisions, including MolSysMT
`a76597d`, and for the native library and lockfile digests.
[Metabasis](https://git.uibcdf.org/MolI/metabasis/src/commit/887cfe53baa06b8d127bdf4a4bbaeb79837ad20b/devguide/TRANSITION_NETWORK.md)
was built in an isolated temporary directory with the locked Rust
dependencies and installed into a temporary target. The retained
0.1.0.dev0 Linux wheel has SHA-256
`437bce8171cf1b2402fc1bcb54b4f2023cef6b90b33d91acc3bd2417ca624a43`.
The runtime package and shared development environment were unchanged.

Run from a checkout with the same development dependencies. Each
command prints one portable result. The last two need the provider
on the Python import path. The run README and `reconstruct.py` give
the isolated wheel route and both policies. The original shuffled
observations are committed. Use their saved native metadata for
exact replay. The bundle also preserves the initial emitter.

```bash
python -m devtools.hydration_comparison
python -m devtools.shared_exclusions
python -m devtools.pharmacophore_state_trajectory
python -m devtools.pharmacophore_basins
```

Without Metabasis, the notebooks and tests check the dated network
outputs against the models and independent counts. With the provider
the two kinetic test modules also reconstruct the outputs.

## One prepared 187L site — protocol 2026-12-27

The first series above used different preparations. For
[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
use [MolSysMT's mapped protein](https://git.uibcdf.org/MolI/molsysmt/src/commit/cf41abf8ebc88d30859e352e81f9dbe2341a4d41/devguide/pending_proposals/mapped_187l_protein.md)
for all branches. The received files have a pinned manifest and the
expected three structure IDs. The incoming TPR alone remains partial.

1. Count the initial MD structure once, as the static model and the
   root of both series. Keep steps 10 and 20 (0.01 and 0.02 ps).
   Verify the H5MSM, the original trajectory positions, times, step IDs,
   cells, bond continuity and the declared state. Keep ligand, ions
   and solvent out of the projection. The original MD system contained
   para-xylene. Removing it for analysis cannot turn this into apo MD.
2. Generate two proposals from the same initial structure through
   ElastNetMT. Use a 164 Cα ANM, 12 Å cutoff, nonperiodic, positive
   mode indices 0, 2 and 5 with coefficients (1, 0, 0) and (0, 1, −0.4).
   These are the first two settings of the [181L example](https://git.uibcdf.org/MolI/elastnetmt/src/commit/ef376ef07f1d6bdc6edf22191d323d86a8744622/examples/ensemble_interface_181l.py).
   Use one generation, 0.40 Å Cα RMS, component interpolation to all
   atoms including H, average linkage at 0.001 Å and two representatives.
   Retain the source map and lineage. No rebuilding, minimization or MD
   steps in this branch. Equal member counts imply neither equal
   displacements nor equivalent probabilities.
3. Require the same 35 mapped site heavy atoms and five bonded hydrogens
   as before. Resolve the declared site through BindingMT. Fit on the
   15 backbone N, Cα and C atoms with MolSysMT, save the proper rotation,
   translation and residual and verify all transformed coordinates.
   Generate the same five complementary positions and 35 exclusions on
   each member by automatic donor recognition. Verify the actual centers
   and retain both aligned and internal measurements. Keep native atom
   order separate from the named order used in the first table.
4. Measure the displacement of each projected center after fitting, the
   change in all 175 internal distances and the N–H lengths. Independently
   verify the three earlier MD measurements. Test each fixed reference
   probe against its corresponding 0.05 nm sphere and **all** local
   exclusions in that member. Keep failed or unavailable geometry
   separate from a miss. Do not substitute another sample if a check
   fails. This is a sensitivity test of receptor geometry. It does not
   test a whole ligand, binding affinity or equilibrium support.
5. Reopen all models and repeat under nm and angstrom length policies.
   Keep the original manual 187L and elastic 181L receipts unchanged.

The [new receiver](../devtools/compare_187l_receptors.py) reopens
the elastic sample archive, verifies each BindingMT region and
regenerates the five models. The [measured shifts](evidence/187l_common_receptor_20261227.csv)
retain independent molecular dynamics step IDs and sample indices.
The [offline checks](../devtools/tests/scientific/test_187l_receptors.py)
cover broken maps, periodic images, fit transforms, probe decisions
and the original MD controls.

## Shared 187L result — 2026-12-27

[Measured positions](evidence/187l_common_receptor_20261227.csv)
· [Interpretation](../docs/content/validation/flexible_receptors.md)
· [Protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/73fcf966f16e3d100ff21b5556b9a7a6481d77e3/devguide/dynamics_and_msm.md#one-prepared-187l-site--protocol-2026-12-27)

All five structures preserved the five donor pairs and the 35 heavy
atoms of the reference site. All 20 checks on the four alternatives
passed. The static model verifies its own five points separately.
The largest displacement was 0.009285351 nm at Leu84 on elastic
sample 2. In MD the largest was 0.002521670 nm at Val87 at step 20.
The fit RMSDs ranged from 0.000039996 to 0.003783913 nm on the
alternatives. The five N–H lengths stayed between 0.10061 and 0.10116 nm.
No case failed or needed a replacement. The two samples do not represent
an open and a closed state by construction.

### Input and checks

Use `qualification/187l-799-20261227/` under
`/fast_data_2/MolI/molsysmt/local_data/`. [MolSysMT #799](https://git.uibcdf.org/MolI/molsysmt/issues/799)
provides a separately prepared protein in an explicit state. The
[original MD demo](https://git.uibcdf.org/MolI/molsysmt/src/commit/cf41abf8ebc88d30859e352e81f9dbe2341a4d41/molsysmt/data/gromacs/187l.json)
retains inputs and the solvent and ligand history. We checked both
TPR and TRR digests. All 2,637 positions, cells, times and step IDs
were verified against the mapped TRR. The TPR connectivity guard
remains intact. The binding site is a prior declared selection from
181L, mapped by residue and atom name on 187L. This tests transfer of
a known region. It does not identify a new pocket.

| Source | SHA-256 |
| --- | --- |
| SHA256SUMS | `31eb10479d19810419fcdf0abaa32eb147b48f1d2bf3e138d8702c4c64d52894` |
| mapping.json | `ee3705f9beb0703b452f793ed733d52d461dd2a327f6ddb3512d0f70e90c40e2` |
| protein.h5msm | `cd22b0486bcb515d253315b88e993e8f5b411220d2cced2215a877373dd31875` |

The [driver](../devtools/compare_187l_receptors.py) checks 2,657 bonds,
periodic images when a box is present, atom and group identity,
formal charges, bond orders, aromatic flags and the source chemical
state. Each declared BindingMT occurrence carries its own state.
The explicit atom view uses `listed_atoms`. A group expansion was
rejected during setup. The initial attempt to use only length and
time standards also failed on the default force tolerance. The
executed contexts supply mechanical units in both policies even
though this case requests no mechanical refinement.

The 15 anchors are ordered by residue and name. Every transformed
atom and fit residual agreed within 1e-11 nm. The driver checks
automatically recognized centers and exclusion radii at 1e-12 nm.
Earlier manual MD models used a different order for side-chain
centers. Reorder by atom index before transforming. The archived
`readback.py` checks the original manual models in
`phmt-receptor-controls-20261227.ZxNXNDnO/` against the
[earlier manifest](receptor_ensemble_screening.md#replay-of-the-two-receptor-controls).
The largest residual over 120 centers was 1.67e-15 nm or less under
nm and 3.47e-15 nm or less under angstroms. The 200 centers of the
five new models agreed across policies within 5.57e-15 nm.

### Reproduction

[PHMT source](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b5762e229e5ee973675dc15b4d97e0e73bb018d0/devtools/compare_187l_receptors.py)
used clean exports of [MolSysMT](https://git.uibcdf.org/MolI/molsysmt/src/commit/cf41abf8ebc88d30859e352e81f9dbe2341a4d41/molsysmt),
[BindingMT](https://git.uibcdf.org/MolI/bindingmt/src/commit/f0e1a257841b1e6d03a27a11e650b4460ec79941/bindingmt)
and [ElastNetMT](https://git.uibcdf.org/MolI/elastnetmt/src/commit/ef376ef07f1d6bdc6edf22191d323d86a8744622/elastnetmt).
We used the [same MolSysMT wheel and extension](receptor_ensemble_screening.md#replay-of-the-two-receptor-controls)
after checking the Rust sources and toolchain. The Linux ElastNetMT
extension came from the local build, SHA-256
`0af3a8168f86540a06598e55db39ca2360256bee46c46f4c4cb2293f000cf449`.
The receipt includes this binary compressed for local replay. No
provider working-tree Python edits entered the run. Use these
revisions for identity. Native version metadata includes
`0+unknown` for MolSysMT and earlier editable versions for PHMT
and BindingMT.

Under the [shared PHMT root](validation_collection.md#shared-validation-data-on-ixtlilton)
the directory is `phmt-187l-receptor-20261227.gT5gPEAN/`.
All 73 entries in `SHA256SUMS` passed. Its SHA-256 is
`fb209c49ade5956d779a42d2213288078487aa036279276a53e24ddc18cdc13e`.
Both units and both executions produced the
[CSV](evidence/187l_common_receptor_20261227.csv) with SHA-256
`2922ffbac54e7402f1308ea1bc5a4dc238857e89d6ee8ebdaf63281b15f55673`.
Verify the manifest before running the archived scripts. Use the
source revision above and `MolI_dev@3.14` on Ixtlilton, with a free
CPU 18 and the [scratch procedure](validation_collection.md#run-scratch-and-cleanup).

```bash
run=/fast_data_2/MolI/pharmacophoremt/local_data/phmt-187l-receptor-20261227.gT5gPEAN
(cd "$run" && sha256sum SHA256SUMS && sha256sum -c --quiet SHA256SUMS)
python -B "$run/readback.py"
work=$(mktemp -d)
bash "$run/reproduce.sh" "$work/replay"
PYTHONPATH="$work/replay/provider" python -B "$run/compare.py"
```

The first script checks saved observations. The second reconstructs
both policies from source, then verifies them against the prior MD
controls. The third compares the two archived executions. For each
policy the five PHMT models, table and Ackredit capture were identical
byte for byte. Each capture has 12 items and 24 uses. BindingMT
generated fresh site and region IDs and digests. All other compared
fields agreed. The two elastic archives have different bytes but their
reopened coordinates, selected chemistry, lineage, parameters and
attribution agreed exactly. Keep the original files and identities.

[Local verification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#one-187l-receptor--2026-12-27)
covers this control. Reexecute under a new identity after a provider,
input, mapping, projection, sampling, fit or scoring change. No
performance, activity or public qualification follows.

## Whole-protein clearance and signed modes — 2026-12-28

[Paired observations](evidence/187l_clearance_20261228.csv)
· [Single modes](evidence/187l_modes_20261228.csv)
· [Case driver](../devtools/measure_187l_modes.py)
· [Offline checks](../devtools/tests/scientific/test_187l_modes.py)
· [PHMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)

**Two of the five centers clear the whole protein in each structure.**
All five pass against the 35 local exclusions. The nearest heavy atom
for every point lies among the other 1,271. The same atom limits each
probe across all the original members and all three signed paths.
The negative margins below identify the three local decisions that
change. Units in both CSV files are nm.

| Projected from | Limiting atom | Protein atom index | Reference clearance (Å) | Moving sphere at the reference |
| --- | --- | ---: | ---: | --- |
| Leu84 | Asn81 OD1 | 1285 | +0.07294 | Intersects the nearest exclusion |
| Val87 | Lys83 O | 1322 | +0.66770 | Clear throughout |
| Ala99 | Arg95 O | 1518 | −0.50433 | Inside one exclusion |
| Val111 | Gly107 O | 1699 | −0.80280 | Inside one exclusion |
| Leu118 | Phe114 O | 1788 | −0.80017 | Inside one exclusion |

### Fixed points and moving centers

The [declared comparison](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d7291bf670a8fe58ac7289f39624be34b9331213/devguide/flexible_receptor_plan.md#a-check-each-point-against-the-whole-protein)
changes only the atoms used for the clearance check. We reopened the
five [original models](#shared-187l-result--2026-12-27), including the
two MD frames at 0.01 and 0.02 ps. The trajectory included para-xylene.
We tested only the prepared protein. The native queries keep their
35 local exclusions. Whole-protein clearance is a separate diagnostic.

After the same 15-atom fit, compare the fixed reference location and
the current N–H projection to the **same** current protein. MolSysMT
measures the distances without periodic wrapping after bond and image
checks. Split the 1,306 heavy atoms by their zero-based indices in the
2,637-atom protein. For each position and set, retain the minimum,
all limiting indices within 1e-12 nm and the gap from 0.12 nm. Stop
for an ambiguous boundary within 1e-12 nm. Classify before rounding.

A fixed point must also be within 0.05 nm of its current center. All
25 pass that test and the local exclusions. Ten pass the whole-protein
test. The moving centers give the same ten clear positions. Agreement
in this example does not make the distances interchangeable.

**Exploratory sphere check.** After observing the center clashes we
asked whether any allowed offset could evade the nearest exclusion.
For a moving center with signed gap `g`, a positive sphere of radius
0.05 nm lies wholly inside one exclusion if `g < −0.05 nm`. It clears
all exclusions if `g > 0.05 nm`. Otherwise the nearest exclusion cuts
the sphere. This last case alone cannot establish how much of the
sphere the union covers. The same ambiguity guard applies at tangency.

The Val111 and Leu118 spheres lie inside single exclusions in every
member. The five required acceptor positions therefore cannot all be
satisfied under this extended point rule. Preserve the failed hypotheses.
There is no evidence here for deleting individual sites, changing radii
or classifying the pocket as closed. No ligand was fitted.

### A bounded check of signed displacements

Using the same reference, displace each of the three existing positive
ANM mode indices 0, 2 and 5 separately. These are zero-based indices.
Use 164 Cα nodes, a 12 Å cutoff, no periodic images, the `component` scope for
`lindelint` interpolation to all atoms and no relaxation. Each saved
ElastNetMT `traverse_modes` path has signed coefficients −0.40, −0.20,
0, +0.20 and +0.40 Å along a unit nodal RMS direction. The reference
at structure index 2 is shared. The 12 nonzero proposals yield 60 rows.
The driver verifies nominal and realized coefficients, nodal RMS,
off-subspace error, source and node maps and the actual displacements
after loading. Each proposal has a BindingMT site projection and a
reopened PHMT model. The original preparation and bond checks still apply.

| Mode | Coefficient with largest projected shift (Å) | Probe | Shift (Å) |
| ---: | ---: | --- | ---: |
| 0 | −0.40 | Val111 | 0.0583 |
| 2 | −0.40 | Leu84 | 0.1010 |
| 5 | +0.40 | Ala99 | 0.0591 |

All 60 shifts are below 0.5 Å. The same 24 of 60 positions clear the
protein under the fixed and moving tests. At −0.40 and +0.40 Å along
mode 2 the Leu84 **fixed** gaps are +0.00580 and +0.14278 Å. The
**moving** gaps are +0.08553 and +0.06312 Å. The acceptor projection
moves relative to Asn81 OD1. Both definitions remain clear. At −0.40 Å
along mode 5 the Ala99 center is blocked, but the sphere extends
0.000142 Å past the nearest exclusion. Treat this as sensitivity to
the exact geometry. It supplies no reliable evidence of an opening.

The first two proposals in the earlier archive used
`sample_conformations`, which orients each mode by its largest absolute
Cartesian component before applying relative coefficients. The signed
paths preserve the eigensolver's directions. We projected the archived
root-relative displacements on the same ordered Cα nodes before fitting.
The normalized projections in the saved basis were approximately
`(−1, 0, 0)` and `(0, −0.928477, −0.371391)`. All 2,637 positions of
`anm-1` match `mode-0-0` within 1e-12 nm. This leaves **11 additional proposals**. Preserve both records and count this occurrence once when
combining sets. The eigenvalues around these modes were separated in
this run. Compare subspaces if a degenerate block is encountered.
[ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13)
tracks the handoff. Signed directions belong to the saved basis. Path
order and repeat counts carry no kinetic or population information.

### Reproduce the clearance and mode checks

Use the [same source inputs, clean provider exports and native extensions](#reproduction)
as the original comparison. The PHMT working source was based on
`d7291bf670a8fe58ac7289f39624be34b9331213` with the new driver. Its
SHA-256 is `106b9f8f4ada079c8647f76faf942dcc2e4ea860512a01c65532fb4e4252cb17`.
Use the revision containing these two tables. The [shared PHMT root](validation_collection.md#shared-validation-data-on-ixtlilton)
holds `phmt-187l-modes-20261228.DMHWaKFP/`. All 137 entries
verified. The manifest digest is checked in the commands below.

| File | SHA-256 |
| --- | --- |
| clearance.csv | `40f43fc7b46e6bd9c2c1fe8f3d84ab773cf74817352a6f2c2bb0e6d9b57f7cf9` |
| modes.csv | `a0aef4803088c80e73c1fdcb1531ff508ca815a89882aa4f28d5ffaf1dcbec3a` |

From the PHMT checkout on Ixtlilton in `MolI_dev@3.14`, check available
memory and CPU 18, then follow the [scratch procedure](validation_collection.md#run-scratch-and-cleanup).

```bash
run=/fast_data_2/MolI/pharmacophoremt/local_data/phmt-187l-modes-20261228.DMHWaKFP
(cd "$run" && echo "5a6e8664f6ab60e3427f6e3f258911812a62b42040f94dc58d826bccbba8b3ec  SHA256SUMS" | sha256sum --check - && sha256sum -c --quiet SHA256SUMS)
work=$(mktemp -d)
bash "$run/reproduce.sh" "$work/verification"
```

The script verifies the driver and previous archive, reproduces the
five original models, runs the new driver twice per unit policy and
checks against both committed tables. The original comparison table
was byte-identical to the earlier run. The two new tables matched
byte for byte in every run, including a fresh execution of the script
with a second provider export. Each Ackredit capture has 10 items and
23 uses. See `versions.txt`, `setup.log`, `readback.log` and `repeat.log`
for execution details.

The archived `readback.py` uses the saved transforms and raw provider
coordinates to reconstruct each N–H projection, map limiting atoms and
recompute distances with `math.dist`. All 85 rows per execution agreed
within the CSV rounding error (maximum 4.98e-10 nm). The maximum
coordinate component difference across unit policies was 5.33e-15 nm
over 680 serialized centers. For each policy the repeated models,
projections in `overlap.json` and attribution were byte-identical.
Reopened elastic coordinates matched exactly across repetitions.
BindingMT regions agreed after ignoring generated record identities
and their digests. Retain the original identifiers for provenance.

The [local checks](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#187l-clearance--2026-12-28)
cover this case. Repeat under a new identity if any preparation,
provider, sampling, alignment, projection or clearance rule changes.

### Next experiment

The [fixed crystal test](#crystal-contrast-result--2026-12-28) supplies
a mapped contrast. Keep the 187L obstructions and duplicate proposal as
regressions. A stable site still needs separate evidence.

## Two crystal poses at a fixed aromatic site — protocol 2026-12-28

[PHMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
· [Contrast criteria](flexible_receptor_plan.md#b-qualify-a-contrast-before-sampling-more-structures)

Can the same placed ligand satisfy the same aromatic feature while
a mapped protein atom prevents a match in only one conformation?
[Merski et al.](https://doi.org/10.1073/pnas.1500806112) report a
smaller cavity with [benzene in 4W52](https://www.rcsb.org/structure/4W52).
The [4W59 deposit](https://www.rcsb.org/structure/4W59) contains an
expanded F helix compatible with n-hexylbenzene and a minor closed
conformation. These are independent structural assignments. Previous
[transferred poses](receptor_ensemble_screening.md#deposited-poses-across-receptor-states--2026-12-04)
and [alternate checks](receptor_ensemble_screening.md#open-crystal-poses-and-receptor-alternates--2026-12-04)
already informed development. This pair can test geometric sensitivity
but cannot supply a blind evaluation of generalization or a test of a
path from solvent.

Before evaluating the two cognate ligands, fix the following choices.

1. Use the crystallographic heavy atoms of 4W52 BNZ and 4W59 3GZ A
   at the deposited positions. Check atom names, alternate labels and
   occupancies against the original mmCIF records. Keep the poses rigid
   through all comparisons. No search, minimization or choice by score.
2. Reuse the 181L disk (radius 0.40 nm, normal tolerance 30°), the
   ordered 35 heavy-atom keys and 0.12 nm exclusions from the
   [archived comparison](receptor_ensemble_screening.md#deposited-poses-across-receptor-states--2026-12-04).
   Fit each primary chain A to the same 181L core using the archived
   150 common Cα atoms outside residues 107–115. Use alternate A at
   protein splits. Use the 4W59 fit unchanged for a third receptor
   with B at residues 106–114. Keep chain IDs and alternate IDs separate.
   Compare the aligned F-helix Cα positions at 107–115 without refitting.
3. Expect BNZ to pass all three as a small-pose control. Expect 3GZ
   to pass in 4W59 A and encounter a Val111 veto in 4W52 A and 4W59 B.
   Require the aromatic assignment in every case. Preserve any failed
   expectation and the identity of every clash. Use the native pose
   evaluator. Independently check each atom pair and separately examine
   all observed protein heavy atoms for additional clashes at the
   same radius. Preserve missing atoms as missing.
4. Repeat after a common proper rotation and translation, rotating the
   disk normal as a vector. Use nm and angstrom standard units. Require
   the same decisions and clash identities. Flag distances within
   1e-12 nm of a threshold for review. Keep the resulting small input
   and executable cookbook together with their source and verification.

The positive site is a disk. The preceding sphere containment diagnostic
does not apply directly. A passing pose supplies a witness for that
structure. A veto concerns only that placement. The benzene control
does not replace a second experimentally stable site.

## Crystal contrast result — 2026-12-28

[PHMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
· [Fixed protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/da7c8b3b45192fe83e49419e0329597d9fe6cd1a/devguide/dynamics_and_msm.md#two-crystal-poses-at-a-fixed-aromatic-site--protocol-2026-12-28)
· [Six decisions](evidence/l99a_crystal_contrast_20261228.csv)
· [Executable cookbook](../docs/content/cookbook/lysozyme_crystal_contrast.ipynb)
· [Interpretation](../docs/content/validation/lysozyme_receptor_poses.md#which-crystal-conformation-admits-the-longer-tail)

**Use these coordinates as a mapped pose contrast.** All six pairs
assigned the aromatic disk. BNZ matched every receptor. 3GZ matched
4W59 A. In 4W52 A and 4W59 B, CAA clashed with Val111 CG2 and CAG
with Val111 CB. The minimum 3GZ distances in those two rejections
were 0.114102 and 0.110775 nm. In 4W59 A the minimum was 0.344142 nm.
The 35 exclusions and all observed protein heavy atoms agreed on the
atom pairs. The 4W59 A and B helix Cα RMSDs to 4W52 A were respectively
2.621 and 0.169 Å after the common core fit. A change of the selected
alternate in one deposit suffices to change the 3GZ decision.

The [independent structural assignment](https://doi.org/10.1073/pnas.1500806112)
concerns cavity geometry. In 4W59 the F-helix alternatives used here
carry 0.70 and 0.30 occupancies. Only 3GZ A is the observed ligand pose.
The transfer to B is a counterfactual placement. We did not infer
solution populations, association routes, activity, affinity or
screening gains. Previous inspection of these structures limits their
use to development. There was no search or selection by rank. An
independently supported stable site is still required under [B](flexible_receptor_plan.md#b-qualify-a-contrast-before-sampling-more-structures).

### Inputs and checks for the two poses

The [case inputs](../tests/data/flexible_receptor/README.md) are derived
from the [2026-12-04 archive](receptor_ensemble_screening.md#deposited-poses-across-receptor-states--2026-12-04).
Its manifest covers the original mmCIF records, 181L reference, ordered
site keys, old queries and the remaining fit panel. The [extractor](../devtools/prepare_l99a_contrast.py)
checked all 31 files, used MolSysMT for alternate selection and fitting,
and independently verified every selected position against the mmCIF.
We verified both neutral carbon skeletons against the deposited bonds
and names. The primary site coordinates agreed with the earlier
queries within 1e-9 nm. The same transform moves each ligand with its
source protein. Retain 1,287 observed heavy atoms for 4W52 and 1,295
for each 4W59 alternative. No hydrogen placement was needed.

An initial integer list of group IDs selected zero atoms. The original
coordinate comparison rejected that B attempt before evaluation.
Using string labels returned the intended 59 atoms. The extractor
requires that count and compares to the deposited alternate records.
[MolSysMT #808](https://git.uibcdf.org/MolI/molsysmt/issues/808)
has the reproduction. The second successful extraction reproduced
the three small input files byte for byte.

The [scientific guard](../devtools/tests/scientific/test_flexible_cookbook.py)
checks the file digests, replays both notebooks and checks the crystal
results in nm and angstrom standard units. The two poses were each
tested against the same three receptors before and after a common 90°
rotation around z and translation by (0.6, −0.4, 0.9) nm. The disk
normal was rotated with the coordinates. Reopening the three native
models and changing coordinates preserved all decisions, assigned atom
sets and clash identities. Independent ring planes, center distances
and direct protein–ligand distances agreed. The two unit policies gave
the same CSV bytes with SHA-256
`970f8d94de6171d370778adc2ffcf7963a528341d8a621aeee193159c8cc1f7a`.
The [187L notebook](../docs/content/cookbook/lysozyme_elastic_probes.ipynb)
recomputes the earlier 85 pairs of decisions from their measured
distances. It does not rerun the original molecular simulation.

### Reproduce the crystal contrast

Use the [source revision containing the table and original replay helper](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/0d16263b1bf4082d34c82bfd33466c62564e1deb)
and [local test limits](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#flexible-receptor-cookbook--2026-12-28).
The offline test needs only the development environment and checkout.
The preparation and capture steps additionally use the [shared PHMT root](validation_collection.md#shared-validation-data-on-ixtlilton)
on Ixtlilton. Use a fresh [scratch directory](validation_collection.md#run-scratch-and-cleanup).
The case directory is `phmt-l99a-contrast-20261228.VcvHb1eH/`.
Its 19 manifest entries verified. See the scripts and execution versions
in that directory. Use the source digests in `source.sha256` with
PHMT parent `da7c8b3b45192fe83e49419e0329597d9fe6cd1a` and
MolSysMT `950998d1e4703c7ba29ae48ba357726a6b30ad0e`.
The MolSysMT extension SHA-256 was
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
Both editable version strings predate these revisions.

```bash
python -m pytest --receptor=llm devtools/tests/scientific/test_flexible_cookbook.py
data=/fast_data_2/MolI/pharmacophoremt/local_data
run="$data/phmt-l99a-contrast-20261228.VcvHb1eH"
(cd "$run" && echo "4b8f0ca79dcbf3c34438781209662f507cbc7323cb40f34cf18da8b2861bb425  SHA256SUMS" | sha256sum -c - && sha256sum --quiet -c SHA256SUMS)
sha256sum -c "$run/source.sha256"
work=$(mktemp -d)
python -B -m devtools.prepare_l99a_contrast "$data/phmt-l99a-state-challenge-20261204" "$work/extracted"
for f in protein.csv poses.json transforms.json; do
    cmp "$work/extracted/$f" "tests/data/flexible_receptor/$f"
done
PYTHONPATH="$PWD" python -B "$run/capture.py" "$work/replay"
for unit in nm angstrom; do
    cmp "$work/replay/$unit/contrast.csv" devguide/evidence/l99a_crystal_contrast_20261228.csv
done
```

Each capture under `runs/<unit>/` contains the three native queries,
full pose reports, table and Ackredit output (eight items, twelve uses).
The data and literature citations above are separate from this capture.
Repeat under a new run identity after any input, model, provider, fit,
unit, atom-map or evaluation change. These are geometric controls only.

## Literature and implementation choices — 2026-12-27

The question determines what a feature represents. A potential site on
the protein, an observed ligand interaction and a hydration site need
different inputs and denominators.

| Precedent | What it supports | Implication for PharmacophoreMT |
| --- | --- | --- |
| [Flexi-pharma (2020)](https://doi.org/10.1007/s10822-020-00329-7) | Generate pharmacophores from conformations sampled in ligand-free receptor MD. | Closest precedent for the receptor-only question. Keep one model per conformation and a static comparator. |
| [PyRod (2019)](https://doi.org/10.1021/acs.jcim.9b00281) | Derive interaction fields and pharmacophore features from water environments in MD. | A separate solvent-aware experiment requires the water trajectory. The projected peptide alone cannot support it. |
| [Dynophore application (2021)](https://doi.org/10.3390/ijms222413474) and [Dynophores tutorial](https://dynophores.readthedocs.io/en/latest/tutorials/dynophore.html) | Group observed interactions by ligand feature type and atoms, tracking positions, partners and occurrence over MD frames. | For a complex, retain per-frame interaction partners, aligned centers, time and co-occurrence. Missing observations and actual absences need distinct masks. |
| [ClustENM (2016)](https://doi.org/10.1021/acs.jctc.6b00319) and [ENM conformers for docking (2016)](https://doi.org/10.1371/journal.pone.0158063) | Sample alternative receptor structures with normal modes and evaluate conformers in separate workflows. | Test receptor-derived models on elastic proposals with explicit geometry checks. The small unrelaxed ANM control here is a different protocol. |

[Common Hits Approach (2017)](https://doi.org/10.1021/acs.jcim.6b00674)
screens with representative MD pharmacophores and combines results.
This motivates a separate comparison of any-member matching and
support across representative structures. Track redundant structures
and the original denominators before trying either rule. The
[software registry](pharmacophore_tools_registry.md#dynamic-pharmacophore-software--2026-12-27)
also records PharMD, PyRod and the historical OpenPharmacophore lead.

The [conda-forge record](https://anaconda.org/channels/conda-forge/packages/dynophores/overview)
identifies `wolberlab/dynophores`. Its [documentation](https://dynophores.readthedocs.io/en/latest/)
describes a Python viewer and statistics for outputs of `DynophoreApp`.
Keep generation and visualization separate when evaluating possible
interoperability. We did not install or run either program.

The literature search combined pharmacophore generation, receptor
ensembles and ligand-free MD with normal modes, elastic networks,
ANM, Dynophores and hydration. The elastic-network papers above establish
sampling precedents. We did not verify a direct comparison of the same
prepared site under static, ANM and MD pharmacophores in this search.
That limited finding cannot establish novelty.

## First comparison protocol — 2026-12-27

Compare each source **only with its own first reference**. Use the mapped
181L reference and all three received elastic samples from
[the BindingMT pilot](receptor_ensemble_screening.md), plus the three
frames of MolSysMT's 187L GROMACS TPR and TRR demonstration. The systems
and preparations differ. The 187L starting frame is a geometric baseline.

- Identify the 35 heavy atoms of LEU84, VAL87, ALA99, VAL111 and LEU118
  by residue ID, name and atom name. Verify the five explicit backbone N–H
  pairs, actual atom elements and distances. Fail on ambiguous or missing
  mappings or a split site. Never reuse atom indices between preparations.
- Use five **geometric probes** for complementary acceptors along N to H
  at 0.30 nm with 0.05 nm radius and 35 heavy-atom exclusions of 0.12 nm.
  Use MolSysMT directions. Verify every projected center and exclusion
  against its own coordinates. For 181L compare the result with native
  donor recognition and receptor generation. The TPR declares partial
  connectivity. Treat 187L as manually specified geometry only and keep
  automatic chemistry unassessed. Never mark its graph complete.
- Reopen each native model. Compare the 175 probe-to-exclusion distances
  with the source baseline. Report the root mean square and largest
  absolute change in nm and count probe centers inside exclusions.
  Check both nm and angstrom policies. A blocked probe stays visible.
  Accessibility to a ligand and a simultaneous five-contact hypothesis
  remain untested. These local distances require no superposition.

The [driver](../devtools/compare_receptor_geometry.py) records the probe
and exclusion responsible for the largest change, with its sign. The
[table](evidence/flexible_receptors_20261227.csv) retains the structure
index in each carrier separately from source identity.
[MolSysMT #799](https://git.uibcdf.org/MolI/molsysmt/issues/799) includes
the isolated reproduction for the missing qualified chemical topology.

The next comparison needs a common preparation for the reference, elastic
samples and an independently prepared trajectory. Check chemical eligibility
and site access first. Then lock an external pose panel, compare the static
model with matched-size ensembles, include gains, losses and missing members
and evaluate dependence on ensemble size and redundant structures.

## Local changes in the two receptor series — 2026-12-27

The [measured distances](../docs/content/validation/flexible_receptors.md)
show local changes even after removing the effect of rigid motion.
In elastic sample 2 the distance between the Ala99 probe and the Val111
oxygen increased by 0.008389 nm. In the third MD frame the Val87 probe
and Leu84 carbonyl carbon moved apart by 0.002574 nm relative to the
initial frame. No probe center was inside a selected sphere. These
measurements have no affinity, accessibility or kinetic endpoint.

### Inputs and checks

- [ElastNetMT's 181L site](https://git.uibcdf.org/MolI/elastnetmt/src/commit/b61276ffaa2601f633024c8e9718cff8abf22666/devguide/anm_sampling_plan.md#181l-archive-site-projection-and-exclusion-pilot)
  used benzene contacts and three mixtures of ANM modes 0, 2 and 5
  at 0.40 Å Cα RMS. Read [BindingMT's exchange](https://git.uibcdf.org/MolI/bindingmt/issues/103)
  in `phmt-bindingmt-01.VRjeXioH/181l-site-ensemble-0.1/` under the
  [shared root](validation_collection.md#shared-validation-data-on-ixtlilton).
  The [receipt](evidence/receptor_ensemble_bindingmt_01_receiving_20261130.json)
  pins `ensemble.json` to SHA-256
  `cc7e82af3bbcb009f3c4ae837e899b5c7f3782e3c7928b19f285430863d8f571`.
  The reference is second in the file list. All four receptors have
  local structure index zero and chemical state index zero. Key by
  occurrence and retain each archive structure index.
- [MolSysMT's 187L demo](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/molsysmt/data/gromacs/187l.json)
  provides both input digests and the GROMACS setup. Steps 0, 10
  and 20 occupy positions 0, 1 and 2 in the 38,280-atom system.
  Only coordinates and the cell, structure IDs and times enter the
  geometric comparison. The composite reader warns that it drops
  velocities from the single reference. The site spans less than half
  a cell in each fractional coordinate. This check rejects a split
  site and supplies no general periodic reconstruction.
- The first direct comparison of atom order failed on GROMACS side
  chains. Verify unique atom identities and the five bonded hydrogens,
  then associate each exclusion with its own atom before reordering
  to the common site. The driver rejects ambiguous names. It checks
  each pair length in the open interval 0.07–0.14 nm and compares
  MolSysMT vector projections with direct Cartesian differences.
- All four 181L inventories gave the five explicit donor pairs and one
  complete model each. The three 187L models are marked
  `manual_geometry`. Keep them separate from recognized donors.
  All seven models preserved source metadata and all 40 centers and
  radii on JSON readback within 1e-12 nm. The largest difference
  between length policies over 280 centers was 1.78e-15 nm.

The [execution record](receptor_ensemble_screening.md#replay-of-the-two-receptor-controls)
covers both series and the independent 5X72 diagnostic. Repeat on
any preparation, mapping, projection or trajectory change. A useful
follow-up for [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13)
is to project the same prepared reference used by an MD trajectory,
with explicit treatment of the mapped donor hydrogens and rejected
samples. Verify the external handoff before comparing methods.
