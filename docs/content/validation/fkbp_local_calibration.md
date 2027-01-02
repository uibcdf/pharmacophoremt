# Can local relaxation repair the pocket and keep the open control?

**Only protected peptide segments preserve all six blocked and all
six open FKBP controls.** The selection fixes the observed donor,
blocker atoms and alignment anchors. It repairs all three initially
inadmissible placements, while preserving the one match within 0.05 nm.

[Run the cookbook](../cookbook/fkbp_local_calibration.ipynb) ·
[Read the protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/fkbp_local_minimization_sequence.md) ·
[Reproduce the experiment](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_local_calibration.md)

Liliana M. Moreno-Vargas, 2027-01-01,
[PharmacophoreMT #222](https://git.uibcdf.org/MolI/pharmacophoremt/issues/222).
The [previous coupled-motion study](fkbp_coupled_motion.md)
found one placeable match and showed that whole-protein dry
relaxation closed all six observed open controls.

## Keep the mechanical model fixed across masks

The six observed pairs come from [ATLAS](https://doi.org/10.1093/nar/gkad1084)
FKBP12 E60Q and mouse FKBP25. The frames differ by 10 ps.
Keep the same atom mapping, projected Tyr donor and heavy-atom
exclusions. Use MolSysMT's public local minimizer, a dry
nonperiodic unconstrained AMBER14 model and one OpenMM CPU
thread. This is a matched comparison of mobility policies. The
earlier whole-protein procedure used H-bond constraints.

| Mobile atoms at a 160-iteration budget | Blocked controls preserved | Open controls preserved | Converged open controls |
| --- | ---: | ---: | ---: |
| Distal Tyr and Asp side chains | 6/6 | 0/6 | 6/6 |
| Tyr, Asp and their peptide neighbors | 4/6 | 0/6 | 4/6 |
| Same segments with protected atoms | 6/6 | 6/6 | 5/6 |
| Entire structure | 0/6 | 0/6 | 0/6 |

The unprotected distal runs close all six open observations
despite meeting the force tolerance. The unprotected segments
and all-atom runs also close those observations. The all-atom
blocked controls stay blocked and fail the 0.02 nm
alignment-anchor movement limit. The blocked gate includes
geometry and anchor checks as well as negative or zero clearance.

Protected segments allow motion in the same local residues,
with the first Tyr O–H pair, both observed limiting heavy atoms
and the seven original pocket anchors fixed. A matching open
control remains clear and within 0.05 nm of its original point,
preserves plausible X–H geometry and passes the registered
bond and close-pair tests. We verified the fixed atoms exactly.
The donor and alignment pins preserve the location of the
target. Movements within the mask can still introduce other
obstructions or change peptide bonds at the mask boundary.

## Extend the budget and check the six placements

At 320 iterations the protected control runs all meet the
10 kJ/mol/nm mobile-force criterion. All twelve controls also
retain their registered geometry. Apply that selection and
budget to the six prespecified Tyr–Asp placements.

| Placement outcome | Starting structures | After protected relaxation |
| --- | ---: | ---: |
| Admissible bond and contact geometry | 3/6 | 6/6 |
| Clear first Tyr tip | 5/6 | 5/6 |
| Match at 0.025 nm | 0/6 | 0/6 |
| Match at 0.05 nm | 1/6 | 1/6 |
| Match at 0.10 nm | 1/6 | 3/6 |

All six minimizations converge under the mobile-force definition.
The FKBP12 rotation-dominant placement had a 0.08073 nm excess
in the Phe36 C to Asp37 N length relative to the blocked parent.
After refinement the largest absolute change among its four original
placement boundaries is 0.00259 nm. Its tip remains 0.1575 nm
from the destination. The FKBP12 blocker-dominant placement
keeps the original match, with 0.04285 nm target error and
+0.01902 nm clearance. The protocol repairs geometry around
an imposed site. Positive retention under these pins leaves site
stability and transfer to independent pockets as separate questions.

## Verify every comparison

The [independent reader](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_fkbp_local_calibration.py)
reopens all 66 endpoints. It checks clearance, target distance,
fixed atoms, mobile and original placement seams, the numerical
criterion and the control gate. Atoms used in the two selections
are stored on the original sequence and topology axes. Run the
[worked example](../cookbook/fkbp_local_calibration.ipynb) to
compare structural admissibility with recapture and vary the
radius used for scoring. The provider feedback is retained in
[MolSysMT #832](https://git.uibcdf.org/MolI/molsysmt/issues/832).
