# Do elastic receptor alternatives nominate FKBP openings?

Neither elastic arm recovered an opening among the eight observed
500 ps windows in the development panel. All 24 starts were eligible
for both arms. The result covers a Cα network with component
interpolation at three registered amplitudes and the subsequent
selective torsion search.

## Compare equal proposal budgets

The unguided arm and the arm guided by clearance share eight
signed 0.02 nm Cα RMS proposals. The clearance-guided arm derives
its direction from the change in Tyr tip clearance in three
signed probe pairs. The unguided arm uses a fixed random seed.
Each then samples eight signed combinations at 0.04 and 0.08 nm
Cα RMS. Both start from the same blocked receptor and use the
same prospective location and class metrics from the
[receiver experiment](fkbp_receptor_nomination.md).

Under the bond and contact checks, 86 of 576 unguided and 90 of
576 clearance-guided slots are admissible. The shared 0.02 nm
stage contributes 86 admissible structures. At 0.04 nm only four
guided structures are admissible. At 0.08 nm none from either
arm is admissible. No elastic structure, including the strained
ones, clears the registered +0.005 nm margin.

## Interpret abstention with the opening controls

| Arm | Alert windows out of 24 | Alerts on the 16 no-opening windows | Spatial matches at 0.05 / 0.10 nm |
| --- | ---: | ---: | ---: |
| Static blocked receptor | 0 | 0 | 0 / 0 |
| Steric library | 24 | 16 | 0 / 3 |
| Position-ranked library | 24 | 16 | 0 / 3 |
| Fixed-ring nomination and torsions | 24 | 16 | 0 / 1 |
| Elastic unguided | 0 | 0 | 0 / 0 |
| Elastic clearance-guided | 0 | 0 | 0 / 0 |
| Unguided elastic with local torsions | 1 | 1 | 0 / 0 |
| Clearance-guided elastic with local torsions | 1 | 1 | 0 / 0 |

Both elastic arms choose the same shared proposal at the
FKBP12 R2 35 ns start. The elastic change moves the aligned Tyr
oxygen by 0.0221 nm and the blocked Asp carboxylate centroid
by 0.0271 nm. The O–H direction changes by 2.08°, and the
clearance improves by 0.0060 nm but remains negative.
Each local search evaluates 24 identical structures and produces
four clear candidates, of which three satisfy the slot rule.
That MD window has no observed opening. The library reports
the only same-frame directional class match at 0.10 nm.

## Check a bond-preserving alternative

A separate API check uses five Tyr and Asp torsions and two start
structures, one per protein. ElastNetMT builds a torsional spectrum
on the starting coordinates and samples each mode in both signs
with at most 15° change. All 20 structures pass the geometry
gate. The maximum heavy-bond change is below 2 × 10⁻¹⁵ nm and
one structure clears the +0.005 nm threshold. This check measures
covalent geometry and clearance only.

The 24 development windows reuse the previously studied ATLAS
trajectories. A new matched comparison should freeze the
covalent torsional search before evaluating it and use fresh
replicas for independent validation.

[Run the cookbook](../cookbook/fkbp_elastic_nomination.ipynb) ·
[Tracking issue](https://git.uibcdf.org/MolI/pharmacophoremt/issues/226).
