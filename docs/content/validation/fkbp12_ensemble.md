# Does FKBP12 support a Markov model here?

**Keep the transition counts.** The four geometric classes predict a
local event in one held-out replica. Their estimated slow time changes
with lag and the previous class still carries information. We cannot
identify metastable pharmacophores from this experiment.

[Run the worked example](../cookbook/fkbp12_ensemble.ipynb) or read
the [design frozen before scoring](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/a6cc4947d3cbd67859f48f1552f565f9c83307f1/devguide/ensemble_validation_sequence.md).
Liliana M. Moreno-Vargas owns the 2026-12-31 development comparison
for [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
and [#212](https://git.uibcdf.org/MolI/pharmacophoremt/issues/212).

## How much does a stable feature move?

Use the zinc coordination shell of human carbonic anhydrase II as
a control. The [geometry of the metal site](https://pmc.ncbi.nlm.nih.gov/articles/PMC4301431/)
motivates the expectation of a small change. Compare
[1CA2](https://doi.org/10.2210/pdb1ca2/pdb) and
[3KS3](https://doi.org/10.2210/pdb3ks3/pdb) with
[2CBA](https://doi.org/10.2210/pdb2cba/pdb). Fit the whole chain
and the Cα atoms within 10 Å of the reference zinc separately.
Omit the three coordinating histidines from both fits.

The zinc moves at most 0.095 Å. A point 2 Å from zinc opposite the
three nitrogens moves less than 0.106 Å. The nearest protein heavy
atom is Thr199 OG1 in every case. Native point tests at 0.3, 0.6
and 1 Å agree with [direct measurements](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/zinc_coordination_20261231.json).
Rotating and translating both points preserves each decision.
Shifting the control by 1.5 Å fails the 0.6 Å test. The experiment
checks alignment and one geometric probe. It does not validate a
whole pocket or a metal binding model.

## Which opportunities coexist?

Use the three 100 ns [ATLAS](https://doi.org/10.1093/nar/gkad1084)
replicas of human FKBP12 E60Q, based on
[2PPP](https://doi.org/10.2210/pdb2ppp/pdb). The analyzed topology
contains only 107 protein residues. Identify Tyr26 OH–HH, Ile56 N–HN
and Tyr82 OH–HH from supplied atom names, verify each bond and its
length, and place a possible ligand acceptor 3 Å from its donor.
The mapping is manual. The PDB bond graph is incomplete for general
chemical perception. The model stores each 0.5 Å feature and the
same structure's heavy atoms as 1.2 Å exclusions.

Fit seven pocket Cα atoms. Count a center when it clears every
exclusion and remains within 1 Å of its original position.
Each replica contributes 10,000 frames at 10 ps intervals after
checking and removing time zero.

| Replica and use | Tyr26 | Ile56 | Tyr82 | All three together |
| --- | ---: | ---: | ---: | ---: |
| R1 for fitting | 68 | 2482 | 642 | 4 |
| R2 for calibration | 37 | 2016 | 626 | 1 |
| R3 for evaluation | 59 | 3831 | 917 | 3 |

A whole-chain fit changes the Tyr82 decision on 466 R3 frames.
Combining individual frequencies would miss the rarity of the joint
observation. [Independent probes](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/fkbp12_crosscheck_20261231.json)
checked atom order, times, nearest atoms and aligned coordinates on
ten frames. The ångström and nanometer runs give identical labels.

## Is the partition predictive?

Cluster the three aligned centers and their three signed clearances
in nm together. Fit four centers on R1. Compare a separate four-center
partition of the seven pocket Cα coordinates. In each space use the
R2 frequency of the Tyr82 event 100 ps later within each starting
class to predict the R3 outcome. Lower mean squared probability error
is better.

| Predictor | Brier score over 9,990 common windows |
| --- | ---: |
| Pharmacophore | 0.080620 |
| Pocket Cα | 0.084280 |
| R2 frequency | 0.084039 |
| Persistence | 0.152553 |

The pharmacophore includes the Tyr82 geometry used to define the event.
All ten consecutive 10 ns blocks favor it descriptively after excluding
cross-boundary windows. This is one test replica with overlapping
windows and a shared calibration. The result cannot establish a general
predictive advantage.

At 100 ps in R3 the largest difference between observed and propagated
transition rows is 0.105 in total variation. At 50 ps the predecessor
effect reaches 0.151. Both exceed 0.10. The slow time estimate rises
from 112 to 251 ps across the tested lags. All three replicas fail the
slow-exit condition. See the [counts and diagnostics](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/fkbp12_kinetics_20261231.json)
and [missing-data controls](ensemble_decisions.md).

## What do elastic modes add?

ElastNetMT sampled twelve signed single and pair combinations at
0.4 Å nodal RMS. Nine exceeded a 0.3 Å change in a mapped heavy bond.
Four of those also introduced a heavy pair within 1 Å. The three
passing proposals and the reference fall in class 2. Each obstructs
the Tyr26 target. These proposals add no geometric class here.
The four representative structures are actual R1 occurrences
at indices 4892, 2383, 5700 and 2799 in label order. None has an
assigned basin weight.

The [run record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp12_ensemble.md) links
the inputs, attribution, code and reproduction route. The
[ATLAS source](https://www.dsimb.inserm.fr/ATLAS/) uses
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Coordinates and derived trajectories stay with the licensed inputs.
This case measures scientific controls only. Revisit with independently
sampled systems and a new frozen test before making kinetic or
screening claims.
