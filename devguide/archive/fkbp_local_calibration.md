---
summary: Calibrate fixed-atom minimization on twelve measured FKBP controls and repair six placed structures.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/222
status: resolved
opened: 2027-01-01
closed: 2027-01-01
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_local_calibration.py
normative: devguide/fkbp_local_minimization_sequence.md
blocked_by: []
supersedes: []
---

# Calibrate protected local minimization on the FKBP openings

Liliana M. Moreno-Vargas, 2027-01-01.
[Registration](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/e2f7005b239069c50912cc31b9504b0aee576bff/devguide/fkbp_local_minimization_sequence.md)
preceded model construction and sampling. The
[ten decisions](../fkbp_local_minimization_sequence.md#decisions),
[case](../../docs/content/validation/fkbp_local_calibration.md) and
[executed notebook](../../docs/content/cookbook/fkbp_local_calibration.ipynb)
record the calibration. [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
owns generalization beyond the selected targets.

## Inputs and constraints

Read the six controls and initial placed structures from the
[#221 shared run](fkbp_coupled_motion.md#shared-run-and-local-verification)
`phmt-coupled-motion-20270101.YC8LsRGK` and the
[#220 source selection](fkbp_rotamer_comparison.md#shared-run-and-verification)
`phmt-rotamer-comparison-20270101.K2UG9w9P`. The corresponding
manifest SHA-256 values are
`bcb966bb4c9ea5f9252676c74a13fa1838f281939feb6bcdb30aa0483813be36`
and `d28fc04fdff03401705daec4b2a695edc3c71f9b0d28e2a5d9e759e3b7277051`.
Recheck both inventories and the 150-file #216 manifest.
The six paired targets retain SHA-256
`7451472be5d61be3b04a80f1ee12860434f29068dc77656c3bc7962324d89fb0`.
Original [ATLAS](https://doi.org/10.1093/nar/gkad1084) input and
derived coordinates carry the original
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)
conditions and conditional XTC atom correspondence. All six pairs
come from previously inspected development trajectories.

The [driver](../../devtools/fkbp_local_calibration.py) receives
MolSysMT topology and prepared Cartesian coordinates, applies the
same source-axis selections to each pair and records exact fixed
coordinates. Each distal mask has 19 mobile atoms. The unprotected
segments have 95 in FKBP12 and 105 in FKBP25. The protected masks
have 90–91 and 100–101 mobile atoms. Use the two central residues
and their directly peptide-bonded neighbors. Keep the original
source–particle bijection. An independent reconstruction using
the public OpenMM model builder verifies 1,665 and 1,904 particles,
no constraints, no periodicity and identity mapping at model
construction. The measured minimizations request
`potential_energy_minimization` with those atom selections and
the same unconstrained AMBER14 recipe in all arms. The common
recipe removes the constraints that were present in #221.
`physical.json` holds the sampled model inspection.

## Selection and endpoint test

The geometry gate requires the six open matches and six blocked
controls under the same masks and thresholds, including the
absolute 0.02 nm anchor limit. At 160 iterations the protected
mask qualifies with 11 converged controls. At 320 iterations all
12 qualify and converge. All six distal open controls converge at
the shorter budget with negative clearance. All twelve distal
class labels still agree with their source labels. Persistence of
a discrete class does not establish retention of the tip geometry.

Use the protected 320-iteration mask on each of the frozen six
placements. All six converge in 89–152 iterations with final
mobile force RMS 4.53–5.62 kJ/mol/nm. The three previously
inadmissible placements now pass structural filters. Both the
first Tyr axis and the alignment anchor coordinates are fixed,
so the target error is unchanged. The more permissive 0.10 nm
tally changes from 1/6 to 3/6 because the structural filters
admit repaired variants. At 0.05 nm the original 1/6 result
is retained. The protected blocker indices are selected using
both observed controls. This selection tests repair with known
geometry, conditional on specified atom positions.

Use the [independent verifier](../../devtools/verify_fkbp_local_calibration.py)
to reopen 66 structures. It independently checks the geometry,
fixed coordinates, force criterion, peptide boundaries,
calibration denominator and authorization of the candidate stage.
The largest tip discrepancy is 8.78e−15 nm.
The [aggregate](../evidence/fkbp_local_calibration_20270101.json) has
SHA-256 `37988bc9510e4479f3c6160e1a084022754e78d619d7747c23bdcc6d424dcb77`.
The staged primary, extension and decision files are retained
separately from candidate results. The recheck uses the recorded
nm standard policy. Capacity and physical interpretation for
independent structures remain separate from this fixed experiment.

## Reproduction

Use `MolI_dev@3.14` and one logical CPU with one OpenMM and
numerical worker. Run from the implementation checkout and set
a fresh directory for measurements. The data root resolves the
source archives and both #220 and #221 artifacts.

```bash
data=/fast_data_2/MolI/pharmacophoremt/local_data
transfer="$data/phmt-transfer-20261231.LN4lf8tt"
original="$data/phmt-ensemble-20261231.zA2Dpxyj"
prior="$data/phmt-coupled-motion-20270101.YC8LsRGK"
selected="$data/phmt-rotamer-comparison-20270101.K2UG9w9P"
scratch=$(mktemp -d)
export OPENMM_CPU_THREADS=1
python -m devtools.fkbp_local_calibration "$transfer" "$original" "$prior" "$selected" "$scratch/measured"
python -m devtools.verify_fkbp_local_calibration "$transfer" "$prior" "$selected" "$scratch/measured" "$scratch/review.json"
python -m pytest devtools/tests/scientific/test_fkbp_local_calibration.py
```

The controls support a bounded repair on these prepared molecules.
A different conformation, mask or recipe needs separate qualification.
[MolSysMT #832](https://git.uibcdf.org/MolI/molsysmt/issues/832)
owns feedback to the local mechanics example.

## Shared run and local checks

Use `phmt-local-calibration-20270101.c1Bfoc2X` under the
[shared data root](../validation_collection.md#shared-validation-data-on-ixtlilton).
The 88 manifest entries have SHA-256
`c658c23af10f445d918b9ec67e2894e2ce60885b87a553498cfc6679fc2845fc`.
Verify `SHA256SUMS` in that directory and `source.sha256` from
the measured implementation checkout. The files preserve the
calibration and extension outputs, raw decisions, physical recipe
audit, candidate outcomes, commands and checks. Review if the
mapping, force recipe, selected atoms, tolerance or input states
change. Retain these runs as original evidence.

Use the recorded Python 3.14.10, MolSysMT `a76597dd3`,
PyUnitWizard `0185077`, OpenMM 8.6.1, NumPy 2.5.5, SciPy 1.18.1
and MDTraj 1.11.2 identities from `environment.txt`. Execution used
logical CPU 18, one OpenMM and numerical worker, nice 19 and idle
I/O priority, 6 GiB address space per process, 640 and 680 s CPU
limits, 780 s wall limit and zero core size. Resource availability
and memory pressure were checked before substantial runs. The
resource limits are per process.

142 selected scientific tests passed, including replay of the
four executed notebook cells. Reporting, archive integrity and
navigation passed 6, 18 and 9 checks. Ruff and the warning-fatal
documentation build passed. The HTML check verified 16,207 internal
links and image paths over 144 pages. The
[validation ledger](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-local-minimization--2027-01-01)
preserves the deferred full checks.
