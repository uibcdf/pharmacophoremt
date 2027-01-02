---
summary: Compare fixed-budget target-guided Tyr and Asp torsions with two rankings of the complete rotamer library.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/224
status: resolved
opened: 2027-01-01
closed: 2027-01-01
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_target_guidance.py
normative: devguide/fkbp_target_guidance_sequence.md
blocked_by: []
supersedes: []
---

# Compare target-guided Tyr–Asp proposals on reserved FKBP pairs

Liliana M. Moreno-Vargas, 2027-01-01. The
[registration](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/cc9d7398251824cfbd4d98708bb2fa6d1e52ee38/devguide/fkbp_target_guidance_sequence.md)
and [reserve](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/c6057ab5689e34efc6396c7792b4434699e2fe00/devguide/evidence/fkbp_target_guidance_reserve_20270101.json)
were committed before proposal generation. See the
[ten decisions](../fkbp_target_guidance_sequence.md#decisions),
[validation case](../../docs/content/validation/fkbp_target_guidance.md)
and [executed cookbook](../../docs/content/cookbook/fkbp_target_guidance.ipynb).

## Source and budgets

Reopen the [transfer run and original trajectories](fkbp_transfer.md)
and [previous replica reserve](fkbp_protection_ablation.md).
The [selection driver](../../devtools/fkbp_target_guidance_inputs.py)
checks the earlier manifest, reopens both unit routes and projects
the selected coordinates. Each of four strata supplies two pairs.
The source collection is [ATLAS](https://doi.org/10.1093/nar/gkad1084)
under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
The new pairs are distinct within the same inspected trajectories.

The [input receipt](../evidence/fkbp_target_guidance_inputs_20270101.json)
binds the four NPZ archives and the selections. The selected
adjacent observations are from 2PPP A and 3KZ7 A in R2/R3.
Their starting times in ps are 72900, 97250, 28320 and 13350
for FKBP12, and 34650, 96960, 15200 and 39230 for FKBP25.
The tip displacement was measured in the common pocket axes.

The [driver](../../devtools/fkbp_target_guidance.py) uses the
same 24-evaluation budget per blocked parent for the complete
Tyr–Asp library and the two-round torsion scheme. Positional
ranking and torsion guidance use the observed open tip as a
target. Torsion guidance uses three Tyr and two Asp angles.
All other atoms retain their blocked-start positions during
placement. The full mask for the later two-segment relaxation
fixes A, B and D at each candidate's own coordinates. The
same OpenMM one-thread CPU AMBER14 configuration uses at most
320 iterations and requires a mobile physical force RMS of at
most 10 kJ/mol/nm.

## Results

Of 192 library trials, 147 are structurally admissible and
110 have positive clearance. The guided 192 are all admissible
and 90 have positive clearance. Each library group contains
five distinct aligned Tyr tips and each guided group contains
17 at six decimal places in nm. Positional ranking alone fills
24 clear slots compared with 15 by sterics. The guide fills 23.
Both library arms recover zero targets at all three radii.
The selected guided slots have 4, 10 and 21 individual hits
over 24 slots at 0.025, 0.05 and 0.10 nm. They recover 2, 4
and 7 of the eight targets, respectively.

The displaced target changes two of the positional library
lists and matches neither position at 0.05 nm. The most difficult
guided case clears the point but the first-ranked position is
0.1150 nm away. The closest first-ranked point has an error of
0.0105 nm. Three primary first-slot matches also retain the
observed pharmacophore class. The positive control pairs all
preserve their open or blocked state and converge. The 22
distinct first-slot refinements cover all 24 slots and converge.
The four primary guided matches persist. The mask fixes the
aligned Tyr tip, so only its surrounding clearance, local
geometry and force can change in this relaxation.

Follow the target nomination under
[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The reserve comparison gives the generator a measured destination.
Lock receptor-derived target nominations before opening their held-back
observations to test prospective recovery. The MolSysMT feedback
records the library coverage and the potential for a bounded
neighborhood around supplied angles. [MolSysMT #738](https://git.uibcdf.org/MolI/molsysmt/issues/738).

## Shared run and verification

Under the shared validation root, use
`phmt-target-guidance-20270101.7DaGj2I4/`. The MolI group can
read all 449 files listed in `SHA256SUMS` whose own SHA-256 is
`def4caced37518d988df03934d3e65f15df06f1691d6f5f0bfe293c391d24505`.
Keep this run as PharmacophoreMT validation evidence and review
its retention at the next FKBP reserve replication.

The [aggregate](../evidence/fkbp_target_guidance_20270101.json)
matches `verify/lesson.json` at SHA-256
`6eddfda8f6d02d9bc6549c26f494bae1b7fe9885a644044bf138f921a90f670c`.
Keep the source commit receipts and working-source checksums in
`source.sha256`. `reserve/` contains the selection and source
coordinate pairs. `run/controls/` contains all paired controls,
and `run/proposals/` retains 384 initial and 22 refined
structures. `verify/verified.json` has the derived ranks and
per-endpoint checks. The [verifier](../../devtools/verify_fkbp_target_guidance.py)
reconstructs the aligned tip, steric clearance and admissibility,
checks torsions by independent coordinates and reproduces the
refinement gates. It checked 422 coordinate endpoints.

Python 3.14.10 used `MolI_dev@3.14` with the editable
PharmacophoreMT source and MolSysMT `a76597dd3`, NumPy 2.5.5,
SciPy 1.18.1 and OpenMM 8.6.1. Scientific and documentation
jobs ran serially on logical CPU 18 at nice 19 and idle I/O
priority with one numerical thread. The run had a 6 GiB virtual
address limit, 640 s soft CPU limit and 780 s wall limit.
Runtime beartype checking was unavailable in this environment.
The 150 selected scientific tests passed, four notebook cells
executed and the warnings-as-errors Sphinx build passed.
Readback covered 148 HTML pages and 16,933 internal references
and images. Use the [verification backlog](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-target-guidance--2027-01-01)
for deferred source, installed, remote and publication gates.
