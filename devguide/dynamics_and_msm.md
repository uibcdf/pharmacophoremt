# Pharmacophores for a flexible receptor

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
owns hypothesis construction, matching and interpretation. Keep Markov
state models, transition rates, thermodynamic selection and adaptive sampling
as future research questions requiring independent evidence.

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
