# Which atoms need protection during FKBP pocket relaxation?

Keeping the Tyr donor and Asp blocker fixed passes all twelve
development controls. Adding pins to the seven pocket alignment
anchors gives the same count and fixes one additional mobile
atom per pair. The development rule selects Tyr and Asp only.
The [executed cookbook](../cookbook/fkbp_protection_ablation.ipynb)
replays that choice and the reserved cases.

Liliana M. Moreno-Vargas, 2027-01-01,
[PharmacophoreMT #223](https://git.uibcdf.org/MolI/pharmacophoremt/issues/223).
See the [ten milestones](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/fkbp_protection_sequence.md)
and [replay receipt](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_protection_ablation.md).

## Protect the donor, blocker and anchors separately

Use the same segments and dry unconstrained AMBER14 recipe as
the [calibration study](fkbp_local_calibration.md). Each
experiment begins at a measured open or blocked observation.
Test protections A for the original seven alignment Cα atoms,
B for Asp CG, OD1 and OD2, and D for the first Tyr O–H pair.
Identify Asp using the blocked structure's limiting atom. The
indices are common to the two starts even though their actual
positions differ. All seven anchors are in the pocket frame,
and only one is mobile in the segment selection.

A passing open control converges within 320 iterations at
10 kJ/mol/nm, remains clear at the measured location within
0.05 nm, keeps heavy bonds and contacts in bounds and moves
its alignment anchors by at most 0.02 nm. Its blocked partner
must converge, remain obstructed and meet the structure and
anchor criteria. Compare the same six pairs under every mask.

| Fixed groups | Extra fixed atoms per pair | Passing blocked controls | Passing open controls |
| --- | ---: | ---: | ---: |
| None | 0 | 4/6 | 0/6 |
| A | 1 | 6/6 | 0/6 |
| B | 3 | 3/6 | 0/6 |
| D | 2 | 5/6 | 2/6 |
| A and B | 4 | 6/6 | 0/6 |
| A and D | 3 | 5/6 | 3/6 |
| B and D | 5 | 6/6 | 6/6 |
| A, B and D | 6 | 6/6 | 6/6 |

According to the registered fewest-fixed-atoms criterion,
select B and D. The donor pins preserve the local Tyr axis.
The control still checks the anchor movement, whole-protein
clearance and heavy-atom geometry. The observed B and D
coordinates are properties of each start.

## Reserve controls in R2 and R3

Use the [ATLAS](https://doi.org/10.1093/nar/gkad1084) FKBP12
E60Q and mouse FKBP25 series. Select eight pairs from the other
replicas before scoring any mask on them. Each retained pair
crosses the registered obstruction threshold at 10 ps.
Select two per protein and replica near the center of the
observed movement and clearance distribution. Keep their
origins at least 1 ns apart within each replica and preserve
the original source atom indices. The same frozen cases run
under the selected and full masks. The final target states
are used for evaluation. Source data and coordinate derivatives
retain [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
These are controls held aside from minimizer calibration within
the same previously inspected MD dataset.

## Transfer exposes movement of the alignment anchors

| Mask | Blocked controls passed | Open controls passed | Converged |
| --- | ---: | ---: | ---: |
| Locked B and D | 7/8 | 6/8 | 16/16 |
| Full A, B and D | 8/8 | 8/8 | 16/16 |

All the B and D outputs retain the sign of the initial clearance
and have admissible structural geometry. The three failures come
from the common Cα anchor movement limit. The FKBP12 R2 first
blocked control moved a pocket anchor by 0.02158 nm. The second
FKBP12 R2 open control and first FKBP25 R3 open control reach
0.03391 and 0.02734 nm. Their matched open points remain within
0.006 nm of their targets. The distinction matters for using a
common coordinate system to compare several points in the pocket.

## Count the new joint Tyr–Asp proposals

The steric library enumerates 24 combinations per blocked
structure within the 32-attempt cap. Keep its first three
proposals per parent. All 24 slots are measured with unchanged
external atoms. Seven points clear their exclusions. At the
0.025 and 0.05 nm cutoffs there are zero reproductions. At
0.10 nm there are two, both in FKBP25 R3 case 1. These two
structures use the same Tyr rotamer and give the same projected
point 0.07008 nm from the destination. The Asp choice gives
different clearances, 0.05972 and 0.06388 nm. Keep both structure
records and count one target case.

The locked policy falls short of the predeclared transfer gate.
Retain all 24 placements before refinement. The full mask is a
measured reference on the withheld controls and a method to
register prospectively for a new test. The
[independent verifier](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_fkbp_protection_ablation.py)
reopens 152 coordinate endpoints and reproduces the atom-axis,
selection, geometry, force and convergence checks.
