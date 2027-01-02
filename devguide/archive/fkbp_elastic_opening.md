---
summary: Test whether a guided elastic direction and relaxation reproduce a measured FKBP pocket opening.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/219
status: resolved
opened: 2027-01-01
closed: 2027-01-01
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_elastic_opening.py
normative: devguide/fkbp_elastic_sequence.md
blocked_by: []
supersedes: []
---

# Guide an elastic displacement toward an observed Tyr opening

2027-01-01, Liliana M. Moreno-Vargas. The
[registration](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/dc33a99232574328038545c05a25af79b50d74b1/devguide/fkbp_elastic_sequence.md)
preceded target selection and fitting. See the
[ten decisions](../fkbp_elastic_sequence.md#decisions), the
[validation case](../../docs/content/validation/fkbp_elastic_opening.md) and
[executed cookbook](../../docs/content/cookbook/fkbp_elastic_opening.ipynb).
Related work stays with [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
and [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13).

## Inputs and endpoints

Use the [FKBP transfer collection](fkbp_transfer.md#shared-run-on-ixtlilton)
and the original [FKBP12 archive](../ensemble_validation_sequence.md#shared-run-on-ixtlilton).
Their [ATLAS](https://doi.org/10.1093/nar/gkad1084) inputs and coordinate
derivatives remain under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
The selection command rechecks all 150 files in the transfer manifest.
Its SHA-256 is
`cb7da5aa2ca66f6211c65c1f286e55d173303af372156851b998a636282fb56b`.
The original archive checks are in the target reader. The study
uses the same three chemically mapped X–H geometry probes on the
protein-only trajectories. The XTC atom axis still has the earlier
producer-certification gap.

The [frozen target](../evidence/fkbp_elastic_targets_20270101.json)
has SHA-256 `7b03b9f0df47bf9d095bfd2504f850246fe9bec85680dfa4e81a023d97b9cd34`.
The two unit routes returned identical selection bytes.
MDTraj sought indices 0, 606 and 616 in the FKBP12 R1 XTC.
MolSysMT reopened the 1,665-atom topology. Compare the initial
coordinates and preserve the same CA anchor indices and all three
X–H bonds. Project the two selected structures against the
original reference and compare the independent read with the
retained features and nearest atom identities.

## Sample and relax

The [driver](../../devtools/fkbp_elastic_opening.py) calls
ElastNetMT for signed probes, atomistic interpolation from the
Cα model, sampling and persistence. The six local probes cancel
a constant offset in the first-order response estimate. Keep the
ordered weights in the three basis modes, including negative
weights. The controls are directions with the same modal dimension
and nodal RMS, from an explicit seed. The parent is the original MD
structure in the unrefined and archived refined branches.

The primary batch and an independent copy of the original parent
use 60 iterations, a one-thread OpenMM CPU platform and the
MolSysMT defaults named in the [case](../../docs/content/validation/fkbp_elastic_opening.md).
The recipe inspection found 1,665 particles and 833 H-bond
constraints, AMBER14 with TIP3P parameters available and no
solvent particles, implicit solvent or periodic box. The provider
records the last objective gradient RMS including penalty terms.
All 13 draws and the parent reached the iteration budget. Force
measures range from 46.35 to 99.51 kJ/mol/nm among children.
Use the reported endpoint and stop reason together. An initial
direct call with explicit CPU platform properties was refused by
MolSysMT's local-model option guard. The measured calls use
`OPENMM_CPU_THREADS=1` and the process CPU pin. A first run
completed the geometry but failed to serialize the quantity-valued
force report. The rerun exports the forces in explicit units.

The [readback](../../devtools/verify_fkbp_elastic_opening.py) reopens
each retained endpoint and uses SciPy's independent rigid alignment
and target-to-heavy distances. All 117 checks agree to at most
6.67e−15 nm with exact limiting atoms. The [aggregate](../evidence/fkbp_elastic_opening_20270101.json)
keeps all 39 proposals, 13 relaxed endpoints and the parent
through the scores, clearance statuses and paired summaries.
Its SHA-256 is
`f4ae1c5f120d87acb4364dc60018655eb3c89070e16be25d679274fdab4e63d1`.
The original arrays and proposal ledger are in shared storage.
At 0.4 Å the relaxed parent closes part of the apparent gap in
progress. Three control endpoints clear the target but remain in
the starting class. No candidate satisfies the full target test.
Any next experiment should pose a new question about the side
chain and choose a frequently observed motion before generating
proposals. Keep the rare Tyr82 opening as a demanding control.

## Unit policy and provider record

Using the immutable `e41ffbc` ElastNetMT Python package tree and
the same installed native companion, re-running with angstrom
as the PyUnitWizard standard length fails during the first
unrefined archive save. The guard requires exact equality between
saved proposal coordinates and the final geometry in nm. A minimal
HP35 example reproduces the error on a 1.11e−16 nm discrepancy in
429 scalar entries. The nm example saves with zero discrepancy.
The transfer replay and stage calculations for PharmacophoreMT
use the working nm policy. Record the [provider issue](https://git.uibcdf.org/MolI/elastnetmt/issues/21)
and preserve its reproducible input and original diagnostic.
The failed run is separate from the successful open and readback.

## Reproduction

Activate `MolI_dev@3.14`. Use the source and native identities
in the retained manifest and the execution limits in the
[workspace guide](../../AGENTS.md). Run from the source checkout
with one CPU, one numerical/OpenMM thread and a fresh scratch
directory. The main comparison assumes standard length nm.

```bash
data=/fast_data_2/MolI/pharmacophoremt/local_data
transfer="$data/phmt-transfer-20261231.LN4lf8tt"
original="$data/phmt-ensemble-20261231.zA2Dpxyj"
export OPENMM_CPU_THREADS=1
scratch=$(mktemp -d)
python -m devtools.fkbp_elastic_targets "$transfer" nm "$scratch/targets.json"
cmp "$scratch/targets.json" devguide/evidence/fkbp_elastic_targets_20270101.json
python -m devtools.fkbp_elastic_opening "$transfer" "$original" "$scratch/targets.json" "$scratch/run"
python -m devtools.verify_fkbp_elastic_opening "$transfer" "$original" "$scratch/run" "$scratch/result.json"
python -m pytest devtools/tests/scientific/test_fkbp_elastic_opening.py
```

The tested MD structures are snapshots before and after the
observed change. All other structures in the sample archive are
geometric proposals or diagnostic relaxation endpoints.

## Retained run and verification

Use `phmt-elastic-opening-20270101.xFWup6L5` under the
[shared data root](../validation_collection.md#shared-validation-data-on-ixtlilton).
The 40 group-readable entries in `SHA256SUMS` have manifest SHA-256
`083bc810c02dd2d5f05f2dbbc6b2cd5477ed4c70b1bf8f16dfb6e04802750f42`.
Verify `SHA256SUMS` from the run and `source.sha256` from the
implementation checkout. Retain both runs and the pre-measurement
target when revisiting sampling, equivalence tolerances or the
force criterion. The archived original and clean nm replay at
ElastNetMT `e41ffbc` give zero numerical differences in the full
reports and aggregate results.

Python 3.14.10 in `MolI_dev@3.14`, MolSysMT `a76597dd3`,
OpenMM 8.6.1, MDTraj 1.11.2, NumPy 2.5.5 and SciPy 1.18.1.
The ElastNetMT companion binary hash and imported paths are in
`environment.txt`. Measured on logical CPU 18 at nice 19 with
idle I/O scheduling and one numerical and OpenMM CPU thread.
The address-space limit was 6 GiB per process, CPU limits 640
and 680 s, wall limit 780 s and core file size zero. Memory
pressure and availability were checked before each substantial
run. These are process limits. The run did not measure total
resident memory across a process tree.

125 selected scientific tests passed. Reporting, evidence and
navigation passed 6, 18 and 9 checks. The notebook executed
four code cells and replayed in pytest. Ruff and strict Sphinx
passed. The HTML inspection checked 15,148 internal references
and image paths in 138 pages. See the
[local validation ledger](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#guided-elastic-motion--2027-01-01).
