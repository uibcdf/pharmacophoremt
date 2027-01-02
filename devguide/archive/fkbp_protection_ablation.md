---
summary: Test all subsets of local Tyr, Asp and anchor protection against reserved FKBP control pairs.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/223
status: resolved
opened: 2027-01-01
closed: 2027-01-01
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_protection_ablation.py
normative: devguide/fkbp_protection_sequence.md
blocked_by: []
supersedes: []
---

# Separate and transfer FKBP protection groups

Liliana M. Moreno-Vargas, 2027-01-01.
[Protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/fe273b8444f6acaec18a3a716813cdda00d1b17e/devguide/fkbp_protection_sequence.md)
and [reserved control selection](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/cd0665f15af89971f4ff59d0bece341d623e6e43/devguide/evidence/fkbp_protection_reserve_20270101.json)
precede minimization. See the [decisions](../fkbp_protection_sequence.md#decisions),
[validation case](../../docs/content/validation/fkbp_protection_ablation.md)
and [executed cookbook](../../docs/content/cookbook/fkbp_protection_ablation.ipynb).

## Inputs and frozen selection

Reuse the [paired FKBP coordinates](fkbp_coupled_motion.md#shared-run-and-local-verification),
[structured R1 selection](fkbp_rotamer_comparison.md#shared-run-and-verification)
and [calibrated configuration](fkbp_local_calibration.md#shared-run-and-local-checks).
Check the three original manifests, then the 150-file transfer
manifest and original protein ZIP digests. The [ATLAS](https://doi.org/10.1093/nar/gkad1084)
inputs retain their [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)
terms and previously stated chemical and atom-axis assumptions.

The [reserve selector](../../devtools/fkbp_protection_reserve.py)
reproduces the earlier unit branches and independently reopens
the retained source frames. The positive-time arrays and MD
source coordinate axis differ by the reference at index zero.
MDTraj reopens the exact times and steps in R2 and R3 before
reconstructing the targets. The frozen selection has SHA-256
`881085a6b60b1dcc637895a0483e24a50ba427c2acd2f691b8d6267ed8f778c3`.
The four source coordinate archives have a
[checksum record](../evidence/fkbp_protection_reserve_source_20270101.json)
at SHA-256
`fc3258a0e8175c555774f97b763409c64dcacd8dd2896e2df0287d459a739b69`.
Within each protein and R2/R3 stratum use the pairs nearest the
three-component median with a minimum within-replica spacing of
1 ns. Both thresholds refer to the already projected donor.
All four strata provide two pairs. These trajectories were
previously inspected. Their paired refinement results were
withheld from R1 calibration.

## Stage boundaries and mechanics

Use the [driver](../../devtools/fkbp_protection_ablation.py) to
reopen the R1 inputs and measure the eight masks. Derive the
protected Asp indices from the blocked structure irrespective
of which heavy atom limits the open target. The original and
paired control coordinates use the same protected source indices.
Count only newly fixed atoms within the originally mobile
peptide segments. MolSysMT owns local minimization and the
joint side-chain search. The consumer retains the dry
unconstrained AMBER14 recipe, the measured atom masks, finite
320-iteration CPU budget and explicit mobile force tolerance
of 10 kJ/mol/nm. The earlier replay contract includes a fixed
environment, unchanged source, and independently checked
source-to-particle indices.

The development choice is saved to `development_decision.json`
before the first reserve minimization. The original reserve
control rechecks and selected-mask comparison precede the
joint Tyr–Asp search. The search starts on blocked structures.
Its first three retained alternatives come from MolSysMT's
steric ranking within a 32-attempt budget. Keep the slots
without a retained alternative. Any candidate relaxation
uses the locked policy and its recorded transfer gate.
Containment of the edits outside the two side chains and
within the full structure was verified independently.

## Measured decisions

All 96 numerical endpoints on R1 converge at the declared
force tolerance. Only the B and D and full A, B and D masks
also preserve the 12 geometric controls. The selected mask
fixes 30 additional atoms across the six pairs, against 36
under the full mask. It mobilizes the single pocket Cα that
lies inside the peptide segments. The other six alignment
anchors are already outside that mobile selection.

On the reserved pairs, the selected mask preserves the
clearances by sign in all 16 cases. Its three failures of
the registered gate are at the 0.02 nm maximum movement
of a pocket Cα. The full reference passes every control.
No mask is promoted after observing the reserve. The
independent verifier reopens all 128 minimization endpoints
and their mobile/fixed atom axes, force criteria and geometry.

All eight joint library searches examine 24 combinations.
Retrieve all 24 requested ranked structures, with no
unavailable entries. Keep seven clear positions and no
reproductions at the 0.05 nm radius. Two proposals in a
single FKBP25 R3 pocket give the same point within 0.10 nm.
The Asp alternatives change the clearance at that point.
The 24 placement outcomes and 128 control endpoints make
152 independent coordinate checks. Largest projected-tip
difference is 7.89e−15 nm. The [aggregate](../evidence/fkbp_protection_ablation_20270101.json)
has SHA-256 `66b2e29749ef49084b98cec4dc07e39f0930cbae3ff3eb2ba207ef17fdbceffc`.
The stage gates and unexecuted candidate refinement are
visible separately. Local convergence and stability of the
alignment frame require separate checks.

## Reproduction

Use the recorded Python environment and effective CPU limits.
From the implementation checkout, use fresh work paths. The
registered development and reserve phases are serial within the
comparison. The standard length is nm. Input manifests bind
the same outside-Git coordinate artifacts on replay.

```bash
data=/fast_data_2/MolI/pharmacophoremt/local_data
transfer="$data/phmt-transfer-20261231.LN4lf8tt"
old="$data/phmt-ensemble-20261231.zA2Dpxyj"
selected="$data/phmt-rotamer-comparison-20270101.K2UG9w9P"
prior="$data/phmt-coupled-motion-20270101.YC8LsRGK"
calibration="$data/phmt-local-calibration-20270101.c1Bfoc2X"
scratch=$(mktemp -d)
reserve=devguide/evidence/fkbp_protection_reserve_20270101.json
source=devguide/evidence/fkbp_protection_reserve_source_20270101.json
export OPENMM_CPU_THREADS=1
python -m devtools.fkbp_protection_reserve "$transfer" "$old" "$scratch/reserve"
cmp "$reserve" "$scratch/reserve/reserve.json"
python -m devtools.fkbp_protection_ablation "$transfer" "$old" "$prior" "$selected" "$calibration" \
    "$scratch/reserve" "$reserve" "$source" "$scratch/measured"
python -m devtools.verify_fkbp_protection_ablation "$transfer" "$prior" "$selected" "$scratch/reserve" \
    "$scratch/measured" "$scratch/result.json"
python -m pytest devtools/tests/scientific/test_fkbp_protection_ablation.py
```

## Retained run and local verification

Use `phmt-protection-ablation-20270101.Kq3rzXH6` under the
[shared root](../validation_collection.md#shared-validation-data-on-ixtlilton).
Its 181-file manifest has SHA-256
`de9f242718dc5022c26b71d3ecd0a0c8fc12382d85c85d7010209625cf0ee827`.
Verify `SHA256SUMS` there and `source.sha256` in the measured
implementation checkout. Preserve the frozen pairs, per-stage
outcomes and retained proposal geometry. Review on changes to
the molecular inputs, mobility masks, timing criteria, recipe,
rotamer budget or projection. Send the comparison of geometric
frame retention and force convergence to
[MolSysMT #832](https://git.uibcdf.org/MolI/molsysmt/issues/832).

Python 3.14.10 in `MolI_dev@3.14`, MolSysMT `a76597dd3`,
PyUnitWizard `0185077`, OpenMM 8.6.1, NumPy 2.5.5, SciPy
1.18.1 and MDTraj 1.11.2. `environment.txt` preserves actual
import origins, provider native identity and thread settings.
Logical CPU 18, one numeric and OpenMM thread, nice 19 and
idle I/O priority. Address-space and CPU limits were 6 GiB
and 640/680 s per process. The wall limit was 780 s and
core-file size was zero. Memory availability and pressure
were checked before the scientific runs.

147 selected scientific tests passed. Five focused tests
replayed the final notebook. Reporting, archive integrity
and navigation passed 6, 18 and 9 tests. Ruff and warning-fatal
Sphinx passed, and the HTML inspection checked 16,569 internal
references and images in 146 pages. The
[validation ledger](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-protection-transfer--2027-01-01)
retains deferred source, installed and release qualifications.
