# Nominating an FKBP opening from its starting receptor

The receptor-only rule found a reachable Tyr target in every
window. Its guided conformations recovered none of the eight
observed openings within 0.05 nm. At 0.10 nm, guided torsions
matched one opening and the joint rotamer library matched three.
These 24 windows come from four previously inspected ATLAS
replicas and serve as a development test.

## Choose from the blocked receptor

Six regularly spaced strata in each FKBP12 and FKBP25 replica
R2/R3 supply a starting structure. Eligibility uses only the
current Tyr probe, its limiting Asp atom and a valid
three-donor directional class. The starts avoid the earlier
scored windows. The first three eligible distinct proposals
in the steric library provide one baseline, with a second
baseline using the same library sorted by the nominated point.
Both use the same 24-structure library. A static blocked
receptor supplies a no-opening control.

The nomination evaluates twelve rotations of the Tyr O–H vector
around the phenolic C–O bond, up to ±60°. It rejects targets
obstructed by any fixed heavy atom, lets the Asp carboxylate
move in the generated structures, and prefers the best clearance
at the initial Asp position among surviving targets. The guide
uses 24 coupled Tyr–Asp torsion trials for the nominated point.
The virtual probe evaluations are separate from the budgets for
generated structures. In all 24 cases the guide places a clear
admissible point within 0.05 nm of the nomination. Twenty-two
nominations fall at ±60°.

## Open the 500 ps MD windows after locking the predictions

Require two successive frames with Tyr tip clearance at least
0.005 nm to call an opening. A matching proposal must be within
the distance criterion of a frame in such a run. Count a class
match only if the same frame also has the proposal's
three-donor directional class.

| Method | Suggestions in 24 windows | Alerts in 16 windows without an observed opening | Spatial matches at 0.05 / 0.10 nm | Same-frame class matches at 0.05 / 0.10 nm |
| --- | ---: | ---: | ---: | ---: |
| Static blocked receptor | 0 | 0 | 0 / 0 | 0 / 0 |
| Steric library | 24 | 16 | 0 / 3 | 0 / 1 |
| Position-ranked library | 24 | 16 | 0 / 3 | 0 / 1 |
| Guided torsions | 24 | 16 | 0 / 1 | 0 / 0 |

The closest guided recovery is 0.0762 nm away in FKBP25 R2 and
has a different directional class. The steric library's
0.0874 nm match in FKBP25 R3 also matches the class. A suggestion
in a window without an observed opening could still occur
outside the 500 ps interval.

The next test can vary the receptor conformation when proposing
a point. It should retain the fixed-ring and library baselines
and allow abstention. A separate validation requires new
trajectories and an independently delivered outcome package.

[Run the cookbook](../cookbook/fkbp_receptor_nomination.ipynb) ·
[Protocol and evidence](https://git.uibcdf.org/MolI/pharmacophoremt/issues/225).
