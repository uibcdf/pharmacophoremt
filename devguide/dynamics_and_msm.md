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
The [first handoff](pending_proposals/pharmacophore_state_trajectory.md)
will send discrete sequences to Metabasis for transition counting.
A protein conformational MSM followed by pharmacophore extraction is
a separate comparator. Basin discovery, predictive kinetics and any
benefit in screening each require independent evidence. Adaptive
sampling remains a separate research question. The 187L results below
address the projection step only.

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

### Next experiment

The [whole-protein check](flexible_receptor_plan.md#a-check-each-point-against-the-whole-protein)
retains the same preparation and compares fixed and moving points.
Keep point clearance separate from exterior connectivity and whole-pose
acceptance. The [mapped contrast](flexible_receptor_plan.md#b-qualify-a-contrast-before-sampling-more-structures)
precedes a larger elastic or MD study.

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
