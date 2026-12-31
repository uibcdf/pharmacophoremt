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

## Measured decisions

Recorded 2026-12-31 by Liliana M. Moreno-Vargas. The
[original criteria](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/a6cc4947d3cbd67859f48f1552f565f9c83307f1/devguide/ensemble_validation_sequence.md) precede the scores. The
[trajectory lesson](../docs/content/cookbook/fkbp12_ensemble.ipynb)
and [application lesson](../docs/content/cookbook/ensemble_decisions.ipynb)
run offline. The [molecular record](archive/fkbp12_ensemble.md)
distinguishes the original tests from additional diagnostics.

| Step | Decision | Remaining boundary |
| --- | --- | --- |
| 1 | [Three zinc shells](evidence/zinc_coordination_20261231.json) preserve the local probe at every tested tolerance under both fits. | Applies only to the supported first shell. |
| 2 | [Three proposals out of twelve](evidence/fkbp12_kinetics_20261231.json) pass. All remain in class 2 with the reference. Inspect indices 1, 2 and 10. | Test whether refinement improves the yield with [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13). Retain rejected histories. |
| 3 | [The noisy observations](evidence/perturbed_pharmacophores_20261231.json) expose forced switches and severe grid-origin dependence. | Test other geometries before choosing the resolution. |
| 4 | Unknown-size grouping recovers both synthetic partitions. Selective censoring erases all 407 exchanges. | General basin inference and uncertainty remain with [Metabasis #6](https://git.uibcdf.org/MolI/metabasis/issues/6). |
| 5 | [The pharmacophore sequence](evidence/fkbp12_partition_20261231.json) reproduces all labels and counts when replayed without atom identities or protein coordinates. Retain the empirical graph. | Exit, lag and memory checks fail. Manual X–H assignments remain explicit under [MolSysMT #830](https://git.uibcdf.org/MolI/molsysmt/issues/830). |
| 6 | [Tyr82 forecast](../docs/content/validation/fkbp12_ensemble.md) gives Brier 0.080620 against 0.084280 for pocket Cα on R3. | One test replica. Neither partition qualifies kinetic cores for elastic coverage. |
| 7 | [Six coordinate inventories](pending_proposals/fkbp51_starting_waters.md) preserve a control water. The minor ligand clashes with the starting water. | Resolve chemistry and sampling before testing reversible exchange. |
| 8 | [Fixed pose audit](pending_proposals/fixed_pose_panel.md) preserves recovery bounds. No single panel tests both kinds of recovery. | A new mixed panel with an independently frozen policy is required. |
| 9 | [Guided and expert run](guided_expert_journey_receiving.md) resumed in fresh processes. Old runtime differences now identify the recovery route. | Observe a first-time participant. Automated checks cannot qualify that session. |
| 10 | [Paired replay](pending_proposals/paired_ensemble_screening.md) reproduces the historic L99A analysis and a zero repeated-static contrast. | New series, a second site and an independently qualified kinetic arm remain open. |


### Shared run on Ixtlilton

Under the [shared root](validation_collection.md#shared-validation-data-on-ixtlilton)
use `phmt-ensemble-20261231.zA2Dpxyj/`. Its 135-entry
`SHA256SUMS` has SHA-256
`ea714c23b5c6f2896d7a4d2be92c057b862a62ae17d8b5b1acec553fb14078d1`.
Every entry verified with group read access. The record includes
original ATLAS and crystal inputs, both final unit runs, XTC
hashes, mappings, transforms, models, labels, diagnostics, water
coordinates, the local guided exercise, test and failure logs and
Ackredit payloads. Use `source.sha256` at the source checkout root
and `environment.txt` for native hashes and versions. The editable
PharmacophoreMT version string predates the source. MolSysMT was
`a76597dd3dd6fb8adf6b5a955085ed9ee2563097`. ElastNetMT advanced
from `95c010845ec56468ae3e26f5992de29884e72f3e` to
`843fb31cd12658249639f7726e6b97d2838f1033` during this work.
The imported package tree was identical. Full final replays
preserved the original kinetic measurements and probe summary.
Review under the same owner at the next provider, preparation
or assignment change. Retain prior run identities.
See [local verification](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp12-and-application-controls--2026-12-31).

## Inputs and replays

- The [zinc script](../devtools/coordination_control.py) pins mmCIF
  files from `https://files.rcsb.org/download/{code}.cif`. All four
  crystals and ATLAS inputs were received on 2026-12-31. The
  [2PPP reader](../devtools/fkbp12_ensemble.py) pins the crystal
  and [ATLAS archive](https://www.dsimb.inserm.fr/ATLAS/api/ATLAS/protein/2ppp_A).
  The [ATLAS metadata](https://www.dsimb.inserm.fr/ATLAS/api/ATLAS/metadata/2ppp_A)
  and catalogue accompany the unmodified archive. Credit the
  [ATLAS team](https://doi.org/10.1093/nar/gkad1084) under
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
  The authors' README is preserved in the ZIP. No coordinates or
  per-frame derivatives from that source enter Git.
- The [molecular replay](archive/fkbp12_ensemble.md#reproduce-with-licensed-inputs)
  uses the wheel from `phmt-geometry-kinetics-20261231.2RuVGseP/wheel/`
  at Metabasis `887cfe53baa06b8d127bdf4a4bbaeb79837ad20b`.
  SHA-256 is `437bce8171cf1b2402fc1bcb54b4f2023cef6b90b33d91acc3bd2417ca624a43`.
  Its isolated installation leaves the selected environment unchanged.
  The [probe receipt](evidence/fkbp12_crosscheck_20261231.json)
  includes the largest deviations between unit policies.
- For [7APQ and 7APW](archive/fkbp51_methyl_water.md) the
  [original input hashes](evidence/fkbp51_methyl_water_20261229.json)
  bind both crystals. [BindingMT's panel](https://git.uibcdf.org/MolI/bindingmt/src/commit/41857c75ada5a2b4ad937f3b8d780cc0fd2c062d/devguide/validation/data/panel_diagnostics_2026-12-26/README.md)
  has manifest SHA-256 `cf682006e41f620f65c9c85ef645102a74f235fb4ef39b47f758f20b9768a189`.
  The [original L99A result](evidence/receptor_ensemble_l99a_paired_result_20261201.json)
  binds the three analysis inputs. Rebuilt analysis SHA-256 is
  `42c9066313b3b7fef4d1d8b543b0a8addade42b2f30b3a6226a5ed0342bef6ad`.
  The [application summary](evidence/ensemble_decisions_20261231.json)
  preserves each panel and both tie conventions.
- The [caffeine commands](guided_expert_journey_receiving.md#edited-caffeine-results--2026-12-27)
  use the original input capsule. Only run the historic context
  comparison with its original runtime. Under this checkout use the
  fresh start, resume and check commands. Independent browser
  observation and the [participant exercise](pending_proposals/qualify_public_library_workflow.md#observe-the-participant-session)
  are separate.

With the two shared component roots in `data` and `binding` and
an empty scratch directory in `work`, replay serially from the
repository root under the resource limits in the verification record.

```bash
python -m devtools.fkbp51_starting_waters "$data/phmt-fkbp51-water-20261229.JE4ugp8f/input" "$work/starts"
python -m devtools.ensemble_decisions "$binding/redocking-panel-0.4.0-20261201"
cdk="$data/phmt-cdk2-fixed-20261227.c0VPNsI5"
python -m devtools.verify_cdk2_fixed_sites "$data/phmt-cdk2-transfer-20261226.Pkb6jSRn" "$cdk/selection" "$cdk/readback" --diagnose-roundoff "$work/sensitivity.csv"
cmp "$work/sensitivity.csv" devguide/evidence/cdk2_fixed_sensitivity_20261227.csv
old="$data/phmt-l99a-compare.625pCEmQ"
python -m devtools.analyze_l99a_screen "$old/frozen/cohort.json" "$old/frozen/plan.json" "$old/screen/native-decisions.json" > "$work/analysis.json"
cmp "$old/analysis.json" "$work/analysis.json"
```
