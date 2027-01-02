---
summary: Test observed Tyr, Asp and backbone placement interventions on six fixed FKBP opening pairs.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/221
status: resolved
opened: 2027-01-01
closed: 2027-01-01
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_coupled_motion.py
normative: devguide/fkbp_coupled_sequence.md
blocked_by: []
supersedes: []
---

# Disentangle Tyr, Asp and residue placement in observed FKBP openings

Liliana M. Moreno-Vargas, 2027-01-01.
The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/ff2c9714ea443aa44ce8700cba80a6c13b029ec8/devguide/fkbp_coupled_sequence.md)
was committed before generating structures. The
[ten decisions](../fkbp_coupled_sequence.md#decisions),
[validation case](../../docs/content/validation/fkbp_coupled_motion.md)
and [cookbook](../../docs/content/cookbook/fkbp_coupled_motion.ipynb)
retain measured controls and the relaxed endpoints. The wider
comparison remains under [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).

## Inputs

Use the [#220 input and result archive](fkbp_rotamer_comparison.md)
`phmt-rotamer-comparison-20270101.K2UG9w9P`. Its 49 file
manifest has SHA-256
`d28fc04fdff03401705daec4b2a695edc3c71f9b0d28e2a5d9e759e3b7277051`.
Verify every entry and the 150-file #216 manifest. The
[fixed six-pair selection](../evidence/fkbp_rotamer_targets_20270101.json)
hash remains
`7451472be5d61be3b04a80f1ee12860434f29068dc77656c3bc7962324d89fb0`.
The six ATLAS pairs and topology are immutable inputs. Retain the
earlier conditional molecular atom correspondence and the role of
the first replica in design. All endpoint coordinates derive from
the noncommercial study. See [ATLAS](https://doi.org/10.1093/nar/gkad1084)
and [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

Reopen the frozen topology with MolSysMT. Require that the observed
blocked and open coordinates agree with the preceding case and
that the tip, clearance, closest heavy atom and class match.
The blocked-background Tyr intervention reproduces the archived
Tyr-only oracle coordinates to the 1e−9 nm tolerance.

## Interventions and controls

The [driver](../../devtools/fkbp_coupled_motion.py) uses the same
MolSysMT torsion operations and projected-point geometry as #220.
Use N–CA–CB–CG and CA–CB–CG–OD1 for Asp. In the separate phase
control read the observed OD2 torsion and apply it to the named
OD1 quartet without remapping the atom axis. The two-residue
placement uses fits to the observed N, CA and C positions in the
same pocket axes. Test both original and observed torsions at
those local placements. Place the rest of the coordinates exactly
as in the blocked structure. Report geometric stress at the
boundaries instead of assuming the resulting peptide is valid.

All 48 structures with measured background and substituted
torsions pass the structural rules. Clearance depends on the
background. All six observed open structures retain their target
when Asp alone reverts to blocked torsions. On the blocked
background the joint edit gives three clear tips but zero
reproductions. The single FKBP12 match with joint local placement
has target error 0.04285395 nm and clearance +0.01901832 nm.
Its largest peptide-bond change at the four boundaries is
0.01041304 nm. Three cases exceed the structural limits after
placement. The largest recorded boundary change is 0.08072949 nm
at the FKBP12 Phe36 C to Asp37 N bond.

The 24 relaxed comparisons reuse MolSysMT and OpenMM's dry
AMBER14 CPU model. The unperturbed blocked and open observations
receive the same budget as the edited structures. The counterfactual
endpoints retain the original geometry measurement. All recorded
force measures at the stop are above the requested 10 kJ/mol/nm
(15.04 to 96.02 kJ/mol/nm). These are finite dry endpoints.
Relaxation closes all six unedited positives. A future comparison
should qualify the relaxation on those controls before applying
it to the local placements. This result does not test solvent
stability of an opening.

## Verification and replay

The [independent verifier](../../devtools/verify_fkbp_coupled_motion.py)
recalculates the tip, nearest atoms, bond and contact flags and
angular targets. It checks rigid placement, fixed atoms and the
length change at every peptide seam. It reads 90 endpoints, 66
direct and 24 relaxed. Aggregate SHA-256
`7786a92eed6ab6defcc188e40e7088cd4733ba53e6b240340903a3f0c3c4db99`.
The [stored case table](../evidence/fkbp_coupled_motion_20270101.json)
keeps stable geometry fields and the full set of decisions.
The two unit policies agree to 1.78e−15 nm on all 66 direct
coordinate arrays. Their structural, label, closest atom and
distance-threshold decisions agree. This repeat excludes
relaxation. The largest readback discrepancy of the
projection is 4.08e−15 nm.

From the implementation checkout, use the selected development
environment. Run serially with one numeric and OpenMM worker.
Use the recorded `execution.txt` to reproduce both unit policies
and the notebook. The nm run including relaxation is:

```bash
data=/fast_data_2/MolI/pharmacophoremt/local_data
transfer="$data/phmt-transfer-20261231.LN4lf8tt"
old="$data/phmt-ensemble-20261231.zA2Dpxyj"
prior="$data/phmt-rotamer-comparison-20270101.K2UG9w9P"
target=devguide/evidence/fkbp_rotamer_targets_20270101.json
scratch=$(mktemp -d)
export OPENMM_CPU_THREADS=1
python -m devtools.fkbp_coupled_motion "$transfer" "$old" "$prior" "$target" "$scratch/nm"
python -m devtools.fkbp_coupled_motion "$transfer" "$old" "$prior" "$target" "$scratch/geometry" --geometry-only
python -m devtools.verify_fkbp_coupled_motion "$transfer" "$prior/selected" "$scratch/nm" "$scratch/geometry" "$scratch/verified.json"
python -m pytest devtools/tests/scientific/test_fkbp_coupled_motion.py
```

The final two commands permit a direct-geometry repeat in nm.
Use the recorded Å policy to reproduce the exact unit check.
Read the [verification ledger](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#coupled-fkbp-motions--2027-01-01)
for local test scope and deferred qualifications.

## Shared run and local verification

Use `phmt-coupled-motion-20270101.YC8LsRGK` under the
[shared data root](../validation_collection.md#shared-validation-data-on-ixtlilton).
The SHA-256 of its 31-entry `SHA256SUMS` is
`bcb966bb4c9ea5f9252676c74a13fa1838f281939feb6bcdb30aa0483813be36`.
Verify that manifest in the run and `source.sha256` at the root
of the implementation checkout. Keep this run if the force model,
restraints, selected observations or coordinate mappings change.
The local mechanics follow-up is recorded in
[MolSysMT #832](https://git.uibcdf.org/MolI/molsysmt/issues/832).

The environment was Python 3.14.10 in `MolI_dev@3.14`,
MolSysMT `a76597dd3`, PyUnitWizard `0185077`, OpenMM 8.6.1,
NumPy 2.5.5, SciPy 1.18.1 and MDTraj 1.11.2. See
`environment.txt` for the active paths and the native binary
digest. The measured run and tests use one logical CPU (18),
one OpenMM and numerical thread, nice 19 and idle I/O priority.
Limits were 6 GiB address space per process, 640 and 680 s CPU,
780 s wall time and zero core file size. Available memory and
memory pressure were checked before substantial runs. These
limits apply per process.

The selected scientific run passed 137 tests. Six focused tests
replayed the final notebook and its checks. Reporting, archive
integrity and navigation passed 6, 18 and 9 checks. Ruff and
warning-fatal Sphinx passed. The final document check verified
15,850 internal references and image paths over 142 pages.
