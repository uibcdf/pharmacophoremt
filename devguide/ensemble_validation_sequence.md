# Receptor ensembles and the next ten decisions

Frozen on 2026-12-31 against `8158135` before scoring these cases.
Liliana M. Moreno-Vargas owns the internal exercise. This is a
development study. Independent claims use the existing
[flexibility](flexible_receptor_plan.md), [kinetic](pharmacophore_msm_plan.md)
and [hydration](hydration_design_plan.md) criteria. Keep negative
results and unresolved cases. Publish worked examples with each result.

## Molecular controls

1. For [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194) use
   [2CBA](https://doi.org/10.2210/pdb2cba/pdb) as reference and
   [1CA2](https://doi.org/10.2210/pdb1ca2/pdb) and
   [3KS3](https://doi.org/10.2210/pdb3ks3/pdb) as two experimental
   comparisons. Restrict the negative control to the zinc first shell
   of human carbonic anhydrase II. The [coordination geometry](https://pmc.ncbi.nlm.nih.gov/articles/PMC4301431/)
   supplies an independent expectation. Fit on common Cα positions,
   omitting His94, His96 and His119. Also fit on Cα within 10 Å of
   the reference metal with the same exclusions. Use highest occupancy
   for a unique atom and report alternatives. Admit a fit only if all
   three coordinating distances are 1.8–2.4 Å and zinc displacement
   is at most 0.5 Å. Place a spherical point 2 Å from Zn opposite
   the sum of unit vectors to the three coordinating nitrogens.
   Require agreement within 0.6 Å and unchanged clearance to all
   protein heavy atoms at radius 1.2 Å. Also show 0.3 and 1 Å,
   a displaced point and a rigid copy. This is a geometric proxy.
2. Build a second ensemble on [2PPP](https://doi.org/10.2210/pdb2ppp/pdb),
   human FKBP12 E60Q. Check the mutation and absence of other
   participants against the ATLAS topology. Project Tyr26 OH–HH,
   Ile56 N–HN and Tyr82 OH–HH by 0.30 nm into complementary
   acceptors of radius 0.05 nm. The supplied geometry defines these
   hypotheses. No chemical graph perception is assumed. Preserve each
   complete member and all mapped protein heavy centers of radius
   0.12 nm. Compare the same member's clearances. Use ElastNetMT
   Cα ANM with cutoff 12 Å, signed modes 0, 2, 5 and both signs
   of the three equal pair mixtures at nodal RMS 0.4 Å. Reject
   a proposal with a mapped heavy bond length change over 0.03 nm,
   a newly coincident heavy pair below 0.10 nm or a missing map.
   Record lengths, local motion, duplicates and lineage. No refinement.
   Fit on Cα of 26, 46, 55, 56, 59, 82 and 99, checking a whole-chain
   fit separately. Freeze before evaluating trajectories.

## Discretization and kinetics

3. Under [#212](https://git.uibcdf.org/MolI/pharmacophoremt/issues/212) jitter the four simple
   [native observations](archive/pharmacophore_basins.md) using 0,
   15 and 60 pm Cartesian standard deviation. Include missing charge
   and radius/axis perturbation controls. Compare tolerance to the
   nearest prototype, complete-pattern k-means and typed voxels
   (100 pm with two origins). Preserve unknown, tied and novel cases.
   Report coverage, assignment errors and spurious switches.
4. Use Metabasis for directed counts. For a diagnostic with no supplied
   group sizes, cluster normalized transition rows by complete linkage
   at total variation 0.25 using SciPy. This is a benchmark comparator
   for [Metabasis #6](https://git.uibcdf.org/MolI/metabasis/issues/6).
   Test the four-symbol process, three unequal groups with 2, 3 and
   4 members, independent draws and short runs. Withhold group labels
   during fitting. Require at least two groups, at least 50 observed
   exits and entries per group, every row sampled at least 100 times,
   and exit fractions below 0.02. Compare masking the observation at
   each exchange with equal isolated random gaps. Break every window
   containing a gap. Hold the partition fixed when measuring censoring.
5. Read the three [ATLAS](https://doi.org/10.1093/nar/gkad1084)
   2ppp_A XTC replicas with MolSysMT. Keep explicit times, boundaries
   and the original sequence. Check step zero separately. Use positive
   times in R1 for fitting, R2 for calibration and R3 once for testing.
   Recompute all three target centers and minimum signed clearances.
   Use joint four-center k-means on the 12 components in nm.
   Compare empirical counts at 10, 50, 100 and 500 ps. Require
   replicated groups, exchange support, direct versus propagated
   transition errors at most 0.10 in each supported row (total
   variation), predecessor dependence at most 0.10 and stable slow
   times within 25% before considering Markov behavior. Require
   independent uncertainty estimates before a kinetic claim.
6. Use the same four-center procedure on the aligned pocket Cα
   coordinates separately. Predict Tyr82 target clearance and proximity
   within 0.10 nm to its initial target as a single binary event at
   100 ps. Compare Brier scores with R2 frequency and persistence.
   Report all supported rows. Freeze the MD partition before projecting
   any elastic models and retain novelty distances. Absent kinetic
   support, report only geometric coverage. The protein comparison
   is a geometric baseline until its own kinetics are established.

## Application and delivery

7. [#213](https://git.uibcdf.org/MolI/pharmacophoremt/issues/213) separates wet and depleted starts
   for 7APQ ligand positions A and B and 7APW. Record short contacts,
   retained-site controls and the two-water route to Gln85. Verify
   the small-molecule preparation and solvent requirements before MD.
8. [#214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214) tests the existing CDK2 diagnostic
   (joint distance ≤ 1e−9 nm and angle ≤ 1e−5 degrees) for order and
   ties on all 288 lists. Preserve the strict failure. Audit the
   existing BindingMT receiving panels for independent eligibility
   before testing claims of improved pose choice.
9. Use the [participant exercise](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session)
   and replay the new saved cases offline. Keep participant evidence
   and installed API qualification separate.
10. [#215](https://git.uibcdf.org/MolI/pharmacophoremt/issues/215) tests the proposed paired comparison
    on controls. Require mixed labels, disjoint series, matched
    budgets, explicit unresolved decisions and a common attainable
    false-positive rate up to 10%. Keep the static versus elastic and
    geometric versus temporal contrasts separate. Admit fresh cohorts
    and a second site under the [original study rules](flexible_receptor_plan.md#d-decide-whether-flexibility-helps-screening).

Source inputs use the [wwPDB terms](https://www.wwpdb.org/about/usage-policies)
and the ATLAS archive's CC BY-NC 4.0 terms. The latter is for internal
noncommercial research only. Keep original files and trajectory
derivatives in the controlled data location. Publish code, attribution
and summary measurements separately.
