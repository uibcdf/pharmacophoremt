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
