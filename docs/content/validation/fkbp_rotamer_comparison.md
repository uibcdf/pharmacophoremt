# Can a Tyr rotamer recreate a recurring FKBP opening?

Rotating Tyr created 14 clear points out of 24 attempts. Seven
also met the bond and contact criteria. The closest of those
seven was 0.308 nm from its observed destination. The declared
match tolerance was 0.05 nm.

[Run the cookbook](../cookbook/fkbp_rotamer_comparison.ipynb) ·
[Read the protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/fkbp_rotamer_sequence.md) ·
[Reproduce the evidence](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_rotamer_comparison.md)

This development comparison belongs to Liliana M. Moreno-Vargas,
2027-01-01, [PharmacophoreMT #220](https://git.uibcdf.org/MolI/pharmacophoremt/issues/220).
It follows the [less frequent Tyr82 case](fkbp_elastic_opening.md).
Use the [ATLAS](https://doi.org/10.1093/nar/gkad1084) protein-only
trajectories under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
The [original map caveats](fkbp_transfer.md#identify-the-same-three-projections)
carry through both series.

## Sample a recurring event

Use the first donor, Tyr26 in FKBP12 E60Q and Tyr30 in mouse FKBP25.
Project 0.30 nm along O–H and measure clearance against all protein
heavy atoms with the fixed 0.12 nm radius. Search adjacent 10 ps
observations for a change from clearance ≤−0.005 nm to ≥0.005 nm.

| Protein | Counts in R1, R2, R3 | R1 donor translation | R1 donor rotation | R1 blocker motion |
| --- | --- | ---: | ---: | ---: |
| FKBP12 | 208, 170, 223 | 44 | 93 | 71 |
| FKBP25 | 130, 160, 257 | 33 | 71 | 26 |

Counts describe adjacent windows in the same simulations. They
can include returns to the same condition. They are neither
independent trials nor dwell-time estimates.

For each pair fix the identity of the atom nearest to the starting
point. The change in distance to it depends on motion of the Tyr
oxygen, change of the O–H vector and motion of the limiting atom.
Average each effect over all six orders of applying the motions.
Then restore the minimum over all heavy atoms. In three selected
cases a new nearest atom reduces the predicted gain by 0.059
to 0.118 nm. Every selected limiting atom belongs to Asp37 or
Asp41. Choose one observed pair per dominant term per protein
around the R1 median. The original endpoint is a positive
geometric control in all six cases.

## Compare the same allocation per parent

Use four directions at 0.4 Å Cα RMS from the same three-mode
ElastNetMT subspace as the [earlier experiment](fkbp_elastic_opening.md).
MolSysMT evaluates four library rotamers per complete Tyr. Keep
its top two, and pair each with the original O–H torsion and
a 180° rotation. Apply those same four angular settings to the
four elastic structures for the combined arm. Reopen the
achieved angles and verify the local edits preserve the fixed atoms.

| Proposal | Clear | Meets bond and contact filters | Clear and structurally admissible | Reproduces the observed point |
| --- | ---: | ---: | ---: | ---: |
| Elastic | 0/24 | 0/24 | 0/24 | 0/24 |
| Local Tyr | 14/24 | 14/24 | 7/24 | 0/24 |
| Elastic and local | 17/24 | 0/24 | 0/24 | 0/24 |

A hit requires positive clearance, ≤0.05 nm from the observed
destination, plausible donor bond lengths, ≤0.03 nm maximum change
in a heavy bond and no new heavy pair at or below 0.10 nm.
The hit counts are also zero at 0.025 and 0.10 nm. The starting
and destination classes are recorded separately. The two elastic
arms fail at 0.4 Å under these directions and thresholds. In each
arm 23 of 24 draws exceed the heavy-bond limit.

For a counterfactual, copy the three Tyr torsions directly from
the observed destination onto its blocked parent. This uses the
answer. Two resulting tips are clear. The closest of the two
is 0.078 nm from the desired point in FKBP25, which passes the
0.10 nm sensitivity cutoff. All six actual MD destinations
satisfy the 0.05 nm endpoint and structure criteria. The
environment and backbone participate in those observed changes.

## Check relaxation separately

Use the same 60-iteration budget for the original parent and
slot zero of each arm. All 24 endpoints meet the bond and contact
limits. Two local and three combined endpoints are clear.
None reaches the registered destination. Every relaxation stops
above the requested force tolerance. These geometric outcomes
evaluate a bounded protocol on development trajectories.

The independent replay checks 114 recorded endpoints, including
the realized torsions and every clash, clearance and match flag.
Keep the [aggregate](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/fkbp_rotamer_comparison_20270101.json)
and the original proposal and source axes together. The role of
the Asp blocker motivates a paired Tyr and Asp control with
the same target, explicit correspondence and a relaxed parent.
