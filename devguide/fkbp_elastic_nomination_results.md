# Matched elastic FKBP nominations and local completion

Liliana M. Moreno-Vargas, 2027-01-01. The
[protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6d222b57f87394868acac21b2fbb1f708371c2a9/devguide/fkbp_elastic_nomination_sequence.md)
and [frozen decisions](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/811bb21caa23a5016b2009d9697cab031f82a36e/devguide/evidence/fkbp_elastic_nomination_predictions_20270101.json)
precede the receiver. See the [ten milestones](fkbp_elastic_nomination_sequence.md#decisions),
[validation case](../docs/content/validation/fkbp_elastic_nomination.md) and
[executed cookbook](../docs/content/cookbook/fkbp_elastic_nomination.ipynb).
Follow the open independent qualification and finite-torsional
comparison under [PharmacophoreMT #226](pending_proposals/fkbp_elastic_nomination_replication.md).

## Reused data and matched budgets

Inputs come from the [earlier nomination study](archive/fkbp_receptor_nomination.md)
with the same ATLAS source. The isolated parent package carries
the matched atom identities, fixed pocket anchors and ordinary
three-donor class centers. Its manifest SHA-256 is
`7b4745fa47a83090d64c3fd67071bd6ebce71c51df582aabf87643651bb71be7`.
The predictor receives only that package. Outcomes on the staged
windows were previously known and the present study is development
evidence. Retain the ATLAS provenance and CC BY-NC 4.0 data terms
recorded with the parent and trajectory acquisition.

The [driver](../devtools/fkbp_elastic_nomination.py) uses
ElastNetMT's public ANM and `sample_conformations` operations.
Provider draws use component interpolation onto the complete
protein atom axis. Shared probes and each main arm have equal
opposite signs and fixed Cα RMS amplitudes. The current-pose
clearance derivative is defined on all 24 starts. The common
receiver checks heavy-atom proximity and bond lengths through
its 0.10 nm new-contact and 0.03 nm heavy-bond gates, and checks
all three donor X–H lengths. Treat the +0.005 nm clearance
threshold and the 0.025 nm diversity cutoff as separate gates.

## Measured results

The two Cartesian elastic budgets each contain 576 slots. All
576 coordinates are retained in both arms. The common stage
at 0.02 nm gives 86 admissible structures out of 192. At
0.04 nm the unguided draw set gives 0/192 and the clearance
direction gives 4/192. Both 0.08 nm sets give 0/192. All
384 slots at 0.08 nm exceed the heavy-bond tolerance, and
no direct proposal in any pool reaches +0.005 nm clearance.
Count common probes once when counting distinct generated
coordinates and once per arm when comparing equal budgets.

Both arms nominate the same shared proposal `probe-01` in
`2ppp_A-R2-35ns`. It moves the aligned Tyr oxygen by 0.0221 nm,
its O–H orientation by 2.08°, the Asp CG/OD1/OD2 centroid by
0.0271 nm and the tip by 0.0286 nm. Clearance improves by
0.0060 nm and stays negative. The local searches each evaluate
the same 24 torsional placements. Four clear the geometry and
clearance thresholds and three meet the diversity selection.
That window has no observed opening.

There are eight MD opening windows and 16 without an opening.
All direct elastic arms abstain in all 24 cases. The local
completion arms produce the same single false alert and no
spatial or same-frame class hits. The earlier library reaches
three of eight at the 0.10 nm sensitivity radius and one
of those also shares the observed class. The fixed-ring guide
reaches one of eight at that radius. Every arm gives zero
hits at the registered 0.05 nm primary radius. Keep the
Cartesian result in development and use it as a control for
any new rule.

## Covalent torsional capability check and new MD intake

The [capability driver](../devtools/fkbp_torsional_capability.py)
uses the first R2 time stratum from each protein. Its ANM
contains all Cα atoms plus the complete Tyr and Asp residues.
ElastNetMT's covalent torsional spectrum includes their five
nominal side-chain angles. Sample 10 structures per parent
using the five modes individually in both signs, with each
draw scaled to at most 15° of change on any torsion. Independent
readback confirms the angles and heavy-bond changes below
2 × 10⁻¹⁵ nm across all 20 structures. The geometry gate
admits all 20 and one FKBP25 structure passes the clearance
threshold. This two-parent check measures geometry and clearance
separately from forecast recovery. A matched torsional study can include
covalent geometry preservation as a checked property.
The provider follow-up records the reconstruction gate and the
torsional comparison route. [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13).

The fresh-replica requirement remains open. The previously
inspected local ATLAS trajectories and the 1 ns mdCATH catalogue
are documented in the [input qualification](pending_proposals/fkbp_elastic_nomination_replication.md#independent-input-qualification).
The workstation initializes OpenMM CPU, and the CUDA context
returns `CUDA_ERROR_NO_DEVICE`. There is no GROMACS executable
on the active path. The checks establish local availability.
No independent trajectory was qualified or produced.

## Shared run and local verification

Under the shared validation root use
`phmt-elastic-nomination-20270101.h0R4MnOt/`. Its inventory
contains 185 files readable by the MolI group. The SHA-256 of
`SHA256SUMS` is
`a46e77bc491db57b571bab9ca6fb94378e26dffa13515fd8d151b51cfd2b8234`.
Keep this run with the development evidence. PharmacophoreMT owns
the record and should review it after independent replication.

- `forecast/` contains the saved ElastNetMT proposals and per-case
  structures and geometry. The [Git receipt](evidence/fkbp_elastic_nomination_predictions_20270101.json)
  has SHA-256 `d55312f9991709fd39d24fb23ba00840619b6578bfc2693f0c45b1bc04e8373c`.
- `receive/` contains the [locked comparison aggregate](evidence/fkbp_elastic_nomination_20270101.json)
  at SHA-256 `c19a1191bf6e2a2d287092f03ed5c472adfef70932c5d099ce3a0103c3102274`.
  Source coordinates remain in the [earlier archive](archive/fkbp_receptor_nomination.md#shared-data-and-verification).
- `torsional/` contains both native sampled results and the
  [capability aggregate](evidence/fkbp_torsional_capability_20270101.json)
  at SHA-256 `c938b69a1da9b27f9021db83bb209d0ec6d1615e65785cc365009d0970c3147f`.
  `md-intake.log` records the platform checks.

The [independent receiver](../devtools/receive_fkbp_elastic_nomination.py)
reopens 1,008 parent or proposal structures and 1,200 future
frames. It verifies signed axes, realized node RMS and the
orientation of the shared probe basis, atom axes, heavy-bond
and contact filters, motions, torsion realization and all
acceptance decisions. Verify provider evidence at ElastNetMT
`62ad4cd3` and MolSysMT `a76597dd3`. The `source.sha256`
inventory ties the prototype and worked example to the run.

Python 3.14.10 in `MolI_dev@3.14` used editable component
sources, one backend thread and logical CPU 18. Jobs ran
serially at nice 19 with idle I/O priority, 6 GiB virtual
memory, 640 s soft CPU and 780 s wall limits. The optional
beartype dependency was unavailable. The 159 selected
scientific tests pass. Four cookbook cells execute. The
strict Sphinx job and readback cover 152 HTML pages and
17,668 local references and images. [Deferred coverage](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-elastic-nomination--2027-01-01).
