# Recovering an FKBP opening with Tyr–Asp torsion guidance

The same 24-trial budget recovered 4/8 observed Tyr tip destinations
within 0.05 nm with the coordinate-guided method. The joint rotamer
library recovered 0/8 with either ordering. Reordering the library
by the disclosed position raised its count of admissible, clear
top-three slots from 15 to 24 without reaching the destinations.

## Which structures enter the comparison?

Two adjacent MD frame pairs per protein and replica were frozen
before proposal scoring. The eight pairs span FKBP12 and FKBP25,
each in replicas R2 and R3 of the previously inspected
[ATLAS](https://doi.org/10.1093/nar/gkad1084) dataset. Each pocket
started with a Tyr donor tip obstructed by Asp. The sampling rule
required a projected clearance of at most −0.005 nm in the blocked
frame and at least +0.005 nm 10 ps later. Starts are separated by
at least 1 ns from one another and from earlier reserve starts
in the same replica.

The blocked coordinates supplied the atom identities, starting
angles and ordinary geometry constraints. The two guided rankings
received the tip coordinates in the aligned open observation.
The guided torsion search used three Tyr and two Asp torsions,
with ten signed probes and two damped least-squares steps in each
of two rounds. The MolSysMT library used 24 joint combinations in
its complete steric ordering. Both arm comparisons kept three
slots per parent. The common receiver tested donor bond lengths,
new heavy-atom contacts, bond-length changes, clearance and
distance to the selected point.

## What did the same budget recover?

| First three slots per case | Clear and admissible out of 24 | Pose hits at 0.025 / 0.05 / 0.10 nm | Destinations out of 8 at those radii |
| --- | ---: | ---: | ---: |
| Steric-ranked library | 15 | 0 / 0 / 0 | 0 / 0 / 0 |
| Position-ranked library | 24 | 0 / 0 / 0 | 0 / 0 / 0 |
| Guided torsions | 23 | 4 / 10 / 21 | 2 / 4 / 7 |

The complete library populations have 110 admissible and clear
poses out of 192 and no hits at 0.10 nm. The guided pools have
90 admissible and clear poses out of 192 and hits in seven targets
at the same radius. The library provides five distinct aligned
tip positions per case at 0.000001 nm resolution. Guided torsions
provide 17 in each case. Multiple Asp positions may accompany
the same Tyr tip. Three of the four guided first slots that hit
at 0.05 nm also have the observed complete pharmacophore class.
Reranking the library against a position displaced by 0.30 nm
changes two of eight selected lists and gives zero hits to either
position at 0.05 nm.

## How were the first choices refined?

The full alignment, blocked Asp carboxylate and Tyr donor masks
preserved all eight blocked and eight open controls.
The [protection study](fkbp_protection_ablation.md) explains the
mask choice. Each arm's first slot was eligible for the same
bounded local minimization. There are 22 distinct minimizations
across the 24 first slots. Every run reached the registered
mobile force tolerance. Under the mask the Tyr tip stays at the
same aligned position. The number of converged and geometrically
admissible matches at 0.05 nm stays at 0/8, 0/8 and 4/8.

This comparison gives evidence for conditional recovery of an
observed point. A prospective evaluation needs a way to nominate
the coordinates before the open frame is inspected. The eight
controls share two proteins and a source collection.

[Run the cookbook](../cookbook/fkbp_target_guidance.ipynb) ·
[Registration and evidence](https://git.uibcdf.org/MolI/pharmacophoremt/issues/224).
