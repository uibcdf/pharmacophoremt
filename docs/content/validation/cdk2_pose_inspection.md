# Which CDK2 poses are worth inspecting?

Both donor rules recovered a pose within 2 Å of the crystal for **one of
four compounds on the first choice** and **three of four within five
choices**. Requiring the same donor to qualify in both receptor structures
for first priority moved the first recovery for NW1 from third to second.
It also brought in one extra pose at 1.9993 Å. That small margin matters
when interpreting the difference.

## What the reviewer would see

In each row, the two rules start with the same pose. Rank counts from
one. Structure indices count from zero. A dash indicates that no
generated pose met the 2 Å threshold. The last two columns count
recoveries in the first five eligible poses.

| Compound and crystal | Eligible out of 96 | First RMSD (Å) | First recovery rank, shared / either | Shared first | Either protein |
| --- | ---: | ---: | ---: | ---: | ---: |
| CMG [1E1V](https://www.rcsb.org/structure/1E1V) | 41 | 1.180 | 1 / 1 | 1 | 1 |
| NW1 [1E1X](https://www.rcsb.org/structure/1E1X) | 37 | 3.160 | 2 / 3 | 2 | 1 |
| ZIP [2EXM](https://www.rcsb.org/structure/2EXM) | 56 | 2.202 | 2 / 2 | 2 | 2 |
| OLO [1W0X](https://www.rcsb.org/structure/1W0X) | 20 | 5.216 | — | 0 | 0 |

For NW1 the shared list starts with **7, 47, 85, 87, 93**. Giving
every contact the same priority yields **7, 11, 47, 52, 76**. Indices
47 and 85 put donor N9 in range in both proteins. Indices 11, 52
and 76 pass only the primary receptor. Both lists recover the same
best eligible pose, index 47 at 1.962 Å. The extra recovery at index
85 is less than 0.001 Å inside the threshold. In the
[earlier T4 example](../cookbook/lysozyme_donor_priority.ipynb)
the extra recovery went to the other rule.

## Where close poses were lost

The 384 generated poses included 11 within 2 Å. Nine survived the
primary receptor. All 384 matched the aromatic disk. Both receptor
checks completed for every pose, with no missing or failed compounds.

- **Exclusions** removed NW1 index 45 despite its 0.844 Å RMSD.
  Its N2 is only 0.689 Å from the Leu83 backbone oxygen in 1HCK
  and 0.426 Å in 1HCL. ZIP index 40 passed 1HCL but fell below
  the primary 1.2 Å limit at 1.167 Å.
- **Ordering** left three close ZIP poses (35, 44, 86) outside
  both lists. None has a qualifying contact. The two lists recover
  9 and 18, including the best available pose at 0.892 Å.
- **Sampling** limited OLO. Its best generated pose had RMSD
  2.174 Å. Even inspecting every eligible pose would miss the cutoff.

## How the test was set up

We used the ATP ring in [1HCK](https://www.rcsb.org/structure/1HCK)
to define a 4 Å aromatic disk with a 30° tolerance and then removed
all nonprotein atoms. [1HCL](https://www.rcsb.org/structure/1HCL)
provided a second receptor. We aligned each protein to 1HCK on the
same 31 Cα atoms. The Glu81 backbone oxygen moved by 0.112 Å between
the aligned receptors.

Four neutral ligand graphs came from the PDB Chemical Component
Dictionary. We generated four conformers per compound with explicit
hydrogens and placed each compound 96 times. A pose required a disk
match and no heavy-atom separation below 1.2 Å in 1HCK. A donor
qualified at 2.5–3.5 Å from the specified oxygen in a receptor that
accepted the pose. This distance alone says nothing about the hydrogen
bond angle. Shared priority promotes poses with a common donor atom
ahead of other contacts. The second rule pools all contacts. Both
preserve file order within groups and append the remaining matches.

We saved [both orders](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/237183bf1cb0495ff86ec84b839eece57affd6fc/devguide/pose_inspection_plan.md#cdk2-choices-before-reference-readback--2026-12-26)
before calculating crystal errors. The reference ligand moved with
its protein. Symmetry-aware RMSD used all heavy atoms without fitting
the ligand. The four published complexes share a target and include
related compounds. This exploratory geometric comparison supplies no
activity measurements, performance benchmark or justification for a
default ranking change.

## What does the second receptor contribute?

**For NW1, the second receptor's clash test alone accounts for the
improvement.** The [T4 example](lysozyme_receptor_poses.md#should-a-shared-donor-come-first)
shows a different effect. There the shared donor moves a closer pose
to first place at the cost of one recovery in five.

To distinguish these effects we tried a third order on the same
571 primary matches. Start with the contacts in **either** protein.
Give first priority to contacts on poses that pass **both** clash
tests, even if only one protein has a qualifying donor. Then compare
this list with the original **shared** donor order. All three keep
the remaining poses and use the same file order to break ties.

Each triplet below follows **either / both / shared**. The first
recovery rank starts at one. The counts in the last two columns
refer to poses within 2 Å of the crystal.

| Reference | First recovery rank | In one choice | In five choices |
| --- | ---: | ---: | ---: |
| T4 tetrahydroindole (3HUA) | 1 / 1 / 1 | 1 / 1 / 1 | 4 / 4 / 3 |
| T4 thienothiophene (3HUQ) | 1 / 1 / 1 | 1 / 1 / 1 | 4 / 4 / 4 |
| CDK2 CMG | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 |
| CDK2 NW1 | 3 / 2 / 2 | 0 / 0 / 0 | 1 / 2 / 2 |
| CDK2 ZIP | 2 / 2 / 2 | 0 / 0 / 0 | 2 / 2 / 2 |
| CDK2 OLO | No recovery | 0 / 0 / 0 | 0 / 0 / 0 |

For NW1, the five contacts that survive both screens all have a shared
donor. Moving 11, 52 and 76 behind them brings 85, 87 and 93 into
the list. Only 85 adds a recovery. For ZIP, 30 replaces 19 without
changing recovery. In 3HUA, all seven contacts pass both screens.
Only the donor preference changes the list. It moves 40 ahead of 26
(first RMSD 0.912 instead of 1.729 Å) and replaces 56 with 63.

The three other T4 compounds have no crystal reference in this test.
In the original files, all 67 poses with a contact in each protein
use at least one common donor.
[All changed ranks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/secondary_acceptance_moves_20261226.csv)
and the [comparison record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#secondary-acceptance-results-and-replay--2026-12-26)
include the compound identities and the verification procedure.

## Do both contacts need the same donor?

**Giving the same atom priority changed which poses came first, but
never changed the number of CDK2 recoveries in one or five choices.**
Here is a case where donor identity makes a difference to the order.
For ZIP at 67°, structure index 26 passes the clash tests in 1HCK
and in the protein from 1W0X. Each receptor has exactly one donor
within 2.5–3.5 Å of the Glu81 oxygen.

| ZIP donor | Distance in 1HCK (Å) | Distance in 1W0X (Å) |
| --- | ---: | ---: |
| N10 | 3.545 | **3.443** |
| N7 | **3.472** | 3.526 |

If a contact in each protein suffices, index 26 comes first at
7.315 Å RMSD. Giving a shared atom priority moves 26 to third and
puts 50 first at 5.026 Å. The same five indices remain in the list.
The first pose within 2 Å of the ZIP crystal is still at rank 34.

To find cases like this we took the seven compounds with multiple
donors and rotated each set of 96 placements around its query disk
axis in 1° steps. Each angle gave a separate list. We kept the
original protein pairs and also tried each of the other three CDK2
complexes as a second receptor after removing all nonprotein atoms.
Each ligand's own complex served only as its reference. Both rules
put contacts in both proteins first, then contacts in one protein,
then the remaining primary matches. Only the first group was reordered.

We found [95 cases with different donors](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/disjoint_donors_20261226.csv).
The 72 T4 cases lack a crystal reference here. None of the 23 CDK2
cases was within 2 Å. Across all 5,760 CDK2 lists the first recovery
rank also stayed the same. These rotations reuse four CDK2 compounds,
so the comparison cannot tell us how often this happens in new ligands.

**OLO shows why sampling matters.** The original 96 placements missed
the cutoff. Across 360 rotations, 83 of 34,560 placements passed the
primary screen and fell within 2 Å. With 1HCL as the second receptor,
14 of the 360 lists recovered one in five choices. All 14 recoveries
came from the group with no qualifying contact in either receptor.
The closest was index 1 at 209° (1.801 Å), fourth under both rules.
The [rotation record and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#donor-identity-results-and-replay--2026-12-26)
give the full counts and independent checks.

## What changes with only 96 placements?

**Turning OLO around its own ring center produced two poses within
2 Å. Both passed the clash tests. Neither reached the first five.**
Across the four compounds the original files still recovered the
most close poses in five choices with shared donor priority.

We gave each original structure index one [predetermined angle](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/9443e80025b0d0619c82c4de8be62078712bfbaa/devguide/pose_inspection_plan.md#cdk2-angle-schedule-before-placement--2026-12-26).
**Turn** rotates the ligand in place about the selected ring center.
**Shift** moves that center around the query axis without changing
the ligand's orientation. **Combined** does both. Each row represents
a separate search with the same 96 starting poses per compound,
1HCK and 1HCL. We kept five choices per compound in each search.

| Search | Within 2 Å out of 384 | Within 2 Å after 1HCK | Within 2 Å in 20 choices, shared / either | Compounds recovered in five, both rules |
| --- | ---: | ---: | ---: | ---: |
| Original | 11 | 9 | 5 / 4 | 3 of 4 |
| Turn | 12 | 12 | 2 / 2 | 2 of 4 |
| Shift | 10 | 10 | 4 / 3 | 3 of 4 |
| Combined | 14 | 14 | 1 / 1 | 1 of 4 |

CMG was the only first-choice recovery in every search. With both
motions, all four compounds had a close pose available. For NW1,
ZIP and OLO the first close poses ranked eighth, tenth and eighth
with shared donor priority. For NW1 the shift alone brought index 45
back through the primary screen. It ranked fourth at 0.974 Å.

### Why the close OLO poses were missed

| Search | Best generated RMSD (Å) | Accepted by 1HCK | Close structure indices and ranks |
| --- | ---: | ---: | --- |
| Original | 2.174 | 20 | None |
| Turn | 1.955 | 23 | 38 at rank 11, 62 at rank 17 |
| Shift | 2.276 | 15 | None |
| Combined | 1.929 | 17 | 38 at rank 8 |

After the turn, three qualifying contacts took the first three
places. Indices 38 and 62 lacked a contact in either protein and
came eighth and fourteenth among the remaining 20 poses. With both
motions, two contacts came first and index 38 ranked sixth among
the remaining 15 poses. Index 62 passed
both clash tests again, but its RMSD moved from 1.997 to 2.020 Å.
This distinction matters when deciding whether to change generation,
exclusions or inspection order.

These four compounds and the earlier rotation results were already
known. One schedule cannot establish a general sampling advantage.
The [selection record](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/44a004dbe52b8601caa7295fa678e2f43d1b9df5/devguide/pose_inspection_plan.md#fixed-budget-choices-before-crystal-readback--2026-12-26),
[compound results](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_placement_20261226.csv)
and [independent check and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#fixed-budget-results-and-replay--2026-12-26)
include all losses as well as gains.

## Can a different tie break rescue missed poses?

**The distance tie break put more close poses in the first five.
Coverage stayed at nine of the 16 files.** A file here means one
compound under one placement scheme. The four schemes reuse the
same four compounds.

We kept all 611 primary matches and the original contact priorities.
Within a group, we compared file order with putting poses farther
from their nearest protein atom first. For each pose we took the
shortest heavy-atom separation in each protein and used the smaller
value, even when 1HCL rejected the pose. Each list still had five
places. A recovery means a heavy-atom RMSD of at most 2 Å.

| Priority | Close poses in 80 choices, file → distance | Files with a recovery, file → distance | Most files recoverable within these groups |
| --- | ---: | ---: | ---: |
| Shared donor first | 12 → 18 | 9 → 9 | 12 of 16 |
| Contact in either protein | 10 → 17 | 9 → 9 | 13 of 16 |

The last column asks what a perfect ordering **within** each contact
group could achieve if we already knew the crystal errors. It helps
distinguish a missed opportunity from a limit of the priority rule.

- **ZIP with both motions** gains two recoveries with shared priority.
  Index 65 moves from eleventh to first at 1.569 Å and 64 moves
  from tenth to fourth at 1.778 Å.
- **NW1 after the shift** loses two recoveries with shared priority.
  Indices 45 and 47 move from fourth and fifth to ninth and sixth.
  The best RMSD in five rises from 0.974 to 2.657 Å.
- **NW1 with both motions** has four close poses. All lack contacts.
  Six contacts come first under either rule, so the earliest
  possible recovery is seventh.
- **OLO after the turn** has room for two poses without contacts.
  Distance moves index 38 from eleventh to sixth. The fifth choice
  is 74 at 2.062 Å. With both motions, 38 drops from eighth to
  fourteenth.

With just one choice, both methods go from four to five successful
files. ZIP gains all four and CMG loses all four. The extra success
is original NW1 index 85 at 1.9993 Å. These tradeoffs on known
compounds leave the default ordering unchanged.

The [frozen choices](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/83cad10b03502e33b14000c7d7ba68ef9f156474/devguide/pose_inspection_plan.md#contact-groups-and-choices-before-readback--2026-12-26),
[paired results](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_contact_ties_20261226.csv)
and [verification and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#contact-tie-results-and-replay--2026-12-26)
give both inspection budgets, substitutions and attainable ranges.

## What if we remove contact priority?

**Ordering by separation alone recovered turned OLO and NW1 with
both motions. It also missed CMG in every search.** The 611 eligible
poses stayed fixed. We removed the contact groups and applied the
same two ordering criteria across each whole file. A file counts
as covered if at least one inspected pose is within 2 Å of its
crystal reference.

| Order | Contact priority | Files covered with one choice (of 16) | Files covered with five choices (of 16) | Close poses in 80 choices |
| --- | --- | ---: | ---: | ---: |
| File | Shared donor | 4 | 9 | 12 |
| File | Either protein | 4 | 9 | 10 |
| File | None | 4 | 6 | 6 |
| Separation | Shared donor | 5 | 9 | 18 |
| Separation | Either protein | 5 | 9 | 17 |
| Separation | None | 3 | 8 | 14 |

With five choices, removing **shared donor priority** from the
separation order gained three files and lost four. The change from
nine to eight hides which poses a reviewer would see.

- **NW1 with both motions** has no qualifying contact in any of its
  four close poses. Index 81 moves from seventh to first (1.957 Å).
  Index 37 now comes fourth and is closer still (1.515 Å).
- **OLO after turning** moves index 38 from sixth to third (1.955 Å)
  when the three contacts lose priority. With both motions the best
  of five is still outside the cutoff at 2.020 Å.
- **NW1 after turning** moves index 37 from ninth to second (1.813 Å).
  This pose already ranked second when a contact in either protein
  was enough for first priority.
- **CMG** loses all six close poses in the four shortlists. In the
  original file the first recovery moves from third to eighth and
  the best RMSD in five rises from 1.180 to 2.085 Å.

In file order, dropping either priority gains two NW1 files and
loses two other NW1 files plus three ZIP files. These are repeated
searches on four known compounds. The results give no basis for
changing the public score.

The [frozen choices](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/46dd14b9d30e190b2c73cfd265a55bafe604695f/devguide/pose_inspection_plan.md#ungrouped-choices-before-readback--2026-12-26),
[paired results](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_contact_priority_20261226.csv)
and [independent replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#contact-priority-results-and-replay--2026-12-26)
identify every pose entering or leaving the first one or five choices.

## Should we reserve a place for a pose without a contact?

**Reserving one place recovered NW1 with both motions and kept
all four CMG files covered** when we used separation and gave
shared donors priority. It also cost three close poses elsewhere.
Coverage rose from nine to ten files, while the number of poses
within 2 Å fell from 18 to 16.

We divided five places between poses with and without a qualifying
contact. Within each group we used file order or decreasing minimum
separation. The shared rule puts common donors ahead of other
contacts. The either rule pools the contacts. If one group ran
short, the other filled the list. Requesting zero contacts takes
five poses without contacts, whereas ignoring priority lets both
groups compete for all five places.

Each cell gives **files covered out of 16 / close poses out of 80**.
Every row applies the same request to all four searches for each
of the four compounds.

| Places requested with / without contact | File, shared | File, either | Separation, shared | Separation, either |
| --- | ---: | ---: | ---: | ---: |
| 0 / 5 | 2 / 2 | 2 / 2 | 6 / 12 | 6 / 12 |
| 1 / 4 | 6 / 6 | 6 / 6 | 7 / 13 | 7 / 13 |
| 2 / 3 | 9 / 9 | 8 / 8 | 8 / 12 | 9 / 13 |
| 3 / 2 | 10 / 12 | 9 / 10 | 9 / 14 | 10 / 15 |
| 4 / 1 | 9 / 11 | 8 / 9 | 10 / 16 | 10 / 15 |
| 5 / 0 | 9 / 12 | 9 / 10 | 9 / 18 | 9 / 17 |

With separation and shared priority, the **4 / 1** split replaces
NW1 index 89 with index 81 after both motions. The best RMSD in
five improves from 2.184 to 1.957 Å. The three lost recoveries
are original NW1 index 47, shifted ZIP index 46 and combined CMG
index 0. Each of those files still has another close pose.

**Why does OLO still miss?** Turned OLO has just three contacts.
Asking for four leaves two places for poses without contacts.
Index 38 (1.955 Å) comes third in that group, so it enters only
when we request at most two contacts. Shifted CMG needs at least
four contacts to reach index 0 (1.180 Å) under shared priority.
Pooling contacts misses shifted CMG at every split in separation
order. File order misses OLO throughout.

No fixed split recovered OLO while retaining all four CMG files.
These outcomes describe known placements and leave the default
score unchanged. The [frozen selections](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/2e0b8c998f606def6260ec11fa4f71e6d9bf922a/devguide/pose_inspection_plan.md#five-place-splits-before-crystal-readback--2026-12-26),
[384 lists](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_contact_splits_20261226.csv)
and [verification and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#contact-split-results-and-replay--2026-12-26)
show the actual allocations and all gains and losses.

On [twelve additional CDK2 compounds](cdk2_inspection_transfer.md),
the same four plus one allocation changed eight lists. Both rules
recovered the same poses in all 48 files.

## Evidence and replay

The CDK2 control of 2026-12-26 belongs to
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
LMMV and dprada maintain the case. The
[source list](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/ad6a2b159e28532c3097f133b317d13f19f19db3/tests/data/cdk2_inspection/sources.tsv)
identifies the downloaded [PDB archive data](https://www.rcsb.org/pages/policies).
The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/ad6a2b159e28532c3097f133b317d13f19f19db3/devguide/pose_inspection_plan.md#cdk2-panel-before-placement--2026-12-26)
records the excluded fifth candidate and atom mapping. The
[driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/237183bf1cb0495ff86ec84b839eece57affd6fc/devtools/run_cdk2_pose_inspection.py)
needs the archived inputs. The
[execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#cdk2-results-and-replay--2026-12-26)
gives exact commands, provider identities, run paths, hashes, attribution,
independent checks and the separate file-order sensitivity analysis.
Repeat the comparison under a new run identity after changing preparation,
providers, mapping, geometry or ranking.
