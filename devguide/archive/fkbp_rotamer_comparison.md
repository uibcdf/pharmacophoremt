---
summary: Compare local Tyr choices and elastic directions on six recurrent FKBP openings.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/220
status: resolved
opened: 2027-01-01
closed: 2027-01-01
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_rotamer_comparison.py
normative: devguide/fkbp_rotamer_sequence.md
blocked_by: []
supersedes: []
---

# Compare explicit Tyr rotations with a recurring pharmacophore opening

Liliana M. Moreno-Vargas, 2027-01-01.
[Protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/04bb51389dc98fadf8134d44ac9e8cbc21b528b4/devguide/fkbp_rotamer_sequence.md)
and [frozen targets](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/4108c43b54c4f9d0737ca8998084c0c8575a0612/devguide/evidence/fkbp_rotamer_targets_20270101.json)
precede the proposal generation. The
[ten decisions](../fkbp_rotamer_sequence.md#decisions),
[validation case](../../docs/content/validation/fkbp_rotamer_comparison.md)
and [executed cookbook](../../docs/content/cookbook/fkbp_rotamer_comparison.ipynb)
record the experiment. The joint side-chain and backbone comparisons
remain in [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).

## Inputs and preparation

Use the [transfer collection](fkbp_transfer.md#shared-run-on-ixtlilton)
`phmt-transfer-20261231.LN4lf8tt`, with checked manifest SHA-256
`cb7da5aa2ca66f6211c65c1f286e55d173303af372156851b998a636282fb56b`
and the [original FKBP12 archive](../ensemble_validation_sequence.md#shared-run-on-ixtlilton).
The [ATLAS](https://doi.org/10.1093/nar/gkad1084) projections
reuse the original manually assigned X–H identities, selection,
steric radius, protein-only atom order and chain registration.
Use the original acquisition and use terms, including
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
No new trajectories, systems or fitted coordinates from another
preparation entered this comparison.

The selection checks all 150 entries of the transfer manifest,
original compressed inputs and source-atom inventories. MDTraj
reopens the indexed MD structures in both FKBP proteins.
Compare the retained numerical projections and times in nm and Å
before selecting. The first local implementation tried to broadcast
an extra dimension when applying the saved translation.
Correcting the broadcast reopens the intended structures.
The coordinates of the original 338 R1 candidates' endpoints
agree with the saved projections, nearest atoms and time indices.
Count 338 pairs, with shared snapshots allowed in that inventory.
The six selected pairs use distinct snapshots.

The [registered target file](../evidence/fkbp_rotamer_targets_20270101.json)
has SHA-256 `7451472be5d61be3b04a80f1ee12860434f29068dc77656c3bc7962324d89fb0`.
The compressed selected-position inventories retain the original
reference and coordinates. The files `2ppp_A.npz` and `3kz7_A.npz`
have respective SHA-256 values
`108558d7405262cbded860d6940f09473d3b8ec1246732a230c36cdc61fb56a3`
and `168520b292c5571c889c8e035f478796d36006c44ec2550eba59cd811a4afe54`.
The comparison checks those identities before evaluating the matched arms.

## Readouts and controls

The [target reader](../../devtools/fkbp_rotamer_targets.py) averages
distance marginal effects over all orders of the three terms. It
then accounts for any change of the nearest heavy atom. These are
descriptive coordinate contributions. Removing a factor in this
decomposition does not prescribe a physically realizable motion.
Each dominant stratum supplies one observed pair per protein from
R1. R2 and R3 provide occurrence counts. All six trajectories had
been inspected in preceding experiments.

The [comparison](../../devtools/fkbp_rotamer_comparison.py) uses
`sample_side_chain_rotamers` on complete Tyr groups and
`set_dihedral_angles` for the mapped interventions. The MolSysMT
rotamer library has SHA-256
`e135199d1dc5784c9e2a685784f11c49d5748f866b30fb4166261942a63b9d8e`.
All six library calls complete all four alternatives under the
same 32-attempt cap. The top two by the provider's local contact
ranking are selected per parent. Circular angle checks and the
frozen coordinates outside the Tyr side chain verify the edits.
The same absolute angles are used in the combined arm. The elastic
samples and proposal ledgers stay with ElastNetMT. MolSysMT and
OpenMM own the L-BFGS relaxations. Use the same dry mechanics as
in [#219](fkbp_elastic_opening.md#sample-and-relax). Every measured
relaxation stops at 60 iterations without declared convergence.

At the main 0.05 nm radius, none of the 72 proposals or 24 finite
relaxation endpoints reproduces the observed site. All six observed
destinations pass the physical geometry screen. The 14 clear
local alternatives include seven structurally admissible poses at
0.308 to 1.295 nm from the target. The 17 clear combined points
are removed by the structural filters. Almost every elastic
proposal at the chosen amplitude exceeds the heavy-bond threshold.
The evidence does not separate the elastic representation from
that amplitude and the fixed directions chosen for the comparison.

Copying the observed Tyr torsions gives two clear points with the
fixed receptor. The FKBP25 rotation-dominant case passes the
0.10 nm sensitivity cutoff and misses the stricter cutoffs.
The full MD destinations preserve a positive control for each
case. The [independent replay](../../devtools/verify_fkbp_rotamer_comparison.py)
reconstructs signed torsions, the three contributions with subset
weights, nearest atom identities, contacts and projections with
an alternative fit. It verifies 114 structures, with maximum
projected-point difference 5.57e−15 nm. The [aggregate](../evidence/fkbp_rotamer_comparison_20270101.json)
SHA-256 is `e8679223eb992c95744e8651c4f3bf4ba5222dd2abb7440a83ff8eb1936f8f7c`.

## Replay

Use the recorded source and native identities with Python in
`MolI_dev@3.14` and standard length nm for the original provider
archive. The unit limitation in [ElastNetMT #21](https://git.uibcdf.org/MolI/elastnetmt/issues/21)
is separate from checking the retained input features in both
units. Execute with one CPU and one numerical worker.

```bash
data=/fast_data_2/MolI/pharmacophoremt/local_data
transfer="$data/phmt-transfer-20261231.LN4lf8tt"
original="$data/phmt-ensemble-20261231.zA2Dpxyj"
work=$(mktemp -d)
target=devguide/evidence/fkbp_rotamer_targets_20270101.json
export OPENMM_CPU_THREADS=1
python -m devtools.fkbp_rotamer_targets "$transfer" "$original" "$work/selected"
cmp "$target" "$work/selected/targets.json"
python -m devtools.fkbp_rotamer_comparison "$transfer" "$original" "$work/selected" "$target" "$work/measured"
python -m devtools.verify_fkbp_rotamer_comparison "$transfer" "$work/selected" "$work/measured" "$work/report.json"
cmp "$work/report.json" devguide/evidence/fkbp_rotamer_comparison_20270101.json
python -m pytest devtools/tests/scientific/test_fkbp_rotamer_comparison.py
```

[The validation ledger](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-side-chain-comparison--2027-01-01)
retains the deferred full and installed checks.

## Shared run and verification

Use `phmt-rotamer-comparison-20270101.K2UG9w9P` under the
[shared root](../validation_collection.md#shared-validation-data-on-ixtlilton).
Its 49-entry `SHA256SUMS` has SHA-256
`d28fc04fdff03401705daec4b2a695edc3c71f9b0d28e2a5d9e759e3b7277051`.
The manifest binds the original proposals, relaxed structures,
the independent repeated run and the reference snapshots.
Use `source.sha256` from the implementation checkout.
The original and repeated full reports and aggregate summaries
agree byte for byte. Review if changing the preparation,
trajectory axis, accepted torsions, amplitude or clearance.

The runtime used Python 3.14.10 in `MolI_dev@3.14`, the
ElastNetMT package tree at `e41ffbc`, MolSysMT `a76597dd3`,
PyUnitWizard `0185077`, MDTraj 1.11.2, OpenMM 8.6.1, NumPy
2.5.5 and SciPy 1.18.1. See `environment.txt` for editable
paths and the native binary identity. Tests using the optional
Metabasis wheel kept a temporary copy. The optional `beartype`
dependency was absent.

Execution used logical CPU 18, one numerical and OpenMM CPU
thread, nice 19, idle I/O priority, a 6 GiB per-process address
space, 640 and 680 s CPU limits, 780 s wall limit and zero core
file size. Available memory and pressure were checked before
the scientific runs. The process limit does not cap combined
RSS of an arbitrary child process tree.

131 selected scientific tests passed, including cookbook replay.
Reporting, archive integrity and navigation passed 6, 18 and
9 checks. Ruff and warning-fatal Sphinx passed. The notebook ran
four code cells. The HTML check verified 15,498 internal links
and image paths across 140 pages. The comparison and follow-ups
are shared with [MolSysMT #738](https://git.uibcdf.org/MolI/molsysmt/issues/738)
and [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13).
