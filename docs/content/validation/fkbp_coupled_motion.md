# Which Tyr and Asp motions reproduce a recurring FKBP opening?

Moving Tyr and Asp together clears three of six initially blocked
sites. The tip remains too far from the observed MD destination
in each case. Adding the placement of the two residues recovers the
**FKBP12 blocker-dominant case** at 0.0429 nm from the desired point.

[Run the cookbook](../cookbook/fkbp_coupled_motion.ipynb) ·
[Read the registered decisions](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/fkbp_coupled_sequence.md) ·
[Reproduce the measurement](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_coupled_motion.md)

Liliana M. Moreno-Vargas, 2027-01-01,
[PharmacophoreMT #221](https://git.uibcdf.org/MolI/pharmacophoremt/issues/221).
The two FKBP proteins and six observations come from the
[recurrent-opening study](fkbp_rotamer_comparison.md). Each pair
has a blocked and a clear observation 10 ps apart. Use the same
mapped donor axes, coordinate alignment and heavy exclusions.
The [ATLAS](https://doi.org/10.1093/nar/gkad1084) protein-only
inputs and coordinate derivatives remain under
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

## Change each side chain in both observed environments

On the blocked structure, apply Tyr χ1, χ2 and the O–H torsion,
or Asp χ1 and χ2 from the observed open structure. Compare both
changes together. Then reverse the substitutions on the actual
open scaffold. Unchanged residues retain each background's
observed geometry. The interventions use the observed answer.

A match requires a clear tip within 0.05 nm of the target. The
structure must have no new heavy pair at or below 0.10 nm and
no heavy bond change above 0.03 nm relative to the blocked parent.
The three donor X–H lengths must stay within the earlier limits.

| Background | Open Tyr torsions | Open Asp torsions | Clear | Matches |
| --- | --- | --- | ---: | ---: |
| Blocked | No | No | 0/6 | 0/6 |
| Blocked | Yes | No | 2/6 | 0/6 |
| Blocked | No | Yes | 1/6 | 0/6 |
| Blocked | Yes | Yes | 3/6 | 0/6 |
| Observed open | No | No | 2/6 | 0/6 |
| Observed open | Yes | No | 6/6 | 6/6 |
| Observed open | No | Yes | 2/6 | 0/6 |
| Observed open | Yes | Yes | 6/6 | 6/6 |

All 48 factorial structures pass the structural filters. In the
observed open background, returning Asp to the blocked torsions
preserves all six openings when the observed Tyr stays in place.
By contrast, both observed side-chain settings leave only three
clear sites on the blocked background. The two coordinate
backgrounds also differ away from the two residues. They do not
isolate which unchanged environmental displacement matters most.

The clearance contrast
`clearance11 − clearance10 − clearance01 + clearance00`
ranges from −0.122 to −0.006 nm on the blocked background.
On the open background it ranges from −0.088 to +0.039 nm.
These are geometric interactions between coordinate edits.
Changing the Asp oxygen used for the χ2 phase changes individual
clearances by up to 0.032 nm and preserves the match counts.

## Move the placements of the two residues

Fit the N, CA and C atoms of each Tyr and Asp to the corresponding
open observation in the common pocket axes. Apply the rigid fits
to the whole residues. With observed torsions, five tips are
clear and three structures pass the geometry filters. The
FKBP12 blocker-dominant pair (43.37 to 43.38 ns) gives the single
0.05 nm match. It has clearance +0.0190 nm. The largest of its
four boundary peptide-bond changes is 0.0104 nm.

The FKBP12 rotation-dominant case illustrates a failure. Its tip
is clear by 0.1800 nm, while the Phe36 C to Asp37 N bond lengthens
by 0.0807 nm. Keep that distortion with the rejected structure.
In the separate placement control with blocked torsions, three
tips are clear and no structure meets the 0.05 nm target test.

## Include the unperturbed open control in relaxation

Relax the blocked parent, joint torsion edit, joint edit with
placement and actual open control for each pair. Use the same
dry AMBER14 model, one OpenMM CPU thread and a 240-iteration
L-BFGS budget. All 24 endpoints exceed the 10 kJ/mol/nm force
criterion. They pass the bond and contact thresholds, but all
tips are blocked. Even the unedited open controls end with
clearance between −0.0793 and −0.0561 nm. These endpoints
show that this change of mechanics and finite relaxation does
not preserve the measured MD opportunity.

The unsolvated relaxation, transferred conformations and
previously inspected trajectories limit the comparison to
geometric sufficiency. The [readback](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_fkbp_coupled_motion.py)
checks 90 endpoints independently and reproduces the direct
geometry and decisions with Å as standard length. A useful
follow-up is local restrained relaxation tested first on
the still-open MD controls, with motions of the surrounding
peptide segments tracked at the same boundaries.
