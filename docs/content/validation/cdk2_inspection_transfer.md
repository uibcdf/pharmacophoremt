# Does reserving a fifth place help on new CDK2 compounds?

**Both rules recovered the same 11 poses in 10 of 48 files.** In the
[first four compounds](cdk2_pose_inspection.md#should-we-reserve-a-place-for-a-pose-without-a-contact),
reserving one of five places for a pose without a qualifying contact
recovered NW1 in one more search. We tested that allocation unchanged
on twelve other compounds. Each compound had four searches. Six
compounds had a recovery in at least one search.

The [fixed-pose comparison](cdk2_fixed_sites.md) uses these same
48 files to isolate the effect of adding a donor site.

## What changed in the five choices?

Taking contacts first fills up to five places. Reserving one place
limits contacts to four when a pose without a contact is available.
Either group fills unused places. Both rules prefer contacts made by
the same donor in both proteins, followed by other qualifying contacts.
Within groups, larger minimum separations from the two proteins come
first. Structure index breaks exact ties.

Only **eight files** changed, each at the fifth choice. Six contained
no generated pose within 2 Å of the crystal. In the other two, the
first four choices already covered the file. Original N69 recovered
structure index 9 in second place (1.984 Å) and shifted LZ5 recovered
index 29 first (1.615 Å). None of the eight incoming or outgoing poses
met the cutoff. Consequently this panel gives little information about
the value of reserving a place when a fifth choice could add coverage.

Each search used 96 placements per compound and kept five. Each pair
of counts gives **files with a recovery / poses within 2 Å**. Every
row has twelve files, 1,152 generated poses and 60 choices per rule.

| Search | Generated | After 1HCK | Contacts first | One reserved | Files changed | Files gained / lost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 5 / 14 | 4 / 11 | 3 / 3 | 3 / 3 | 3 | 0 / 0 |
| Turn | 4 / 15 | 3 / 14 | 2 / 2 | 2 / 2 | 1 | 0 / 0 |
| Shift | 6 / 16 | 6 / 14 | 3 / 4 | 3 / 4 | 3 | 0 / 0 |
| Combined | 5 / 17 | 4 / 16 | 2 / 2 | 2 / 2 | 1 | 0 / 0 |

The best RMSD in five changed twice. For shifted N69 it rose from
3.247 to 3.974 Å. For N20 with both motions it fell from 6.397 to
5.868 Å. Both changes stayed outside the recovery threshold.

## Where did the other 38 files lose coverage?

Each cell counts close poses **generated / accepted by 1HCK / chosen
in five**. The last count holds for both rules. All calculations
completed and every list had five choices.

| Compound and crystal | Original | Turn | Shift | Combined |
| --- | ---: | ---: | ---: | ---: |
| DTQ [1DI8](https://www.rcsb.org/structure/1DI8) | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 1 / 0 | 0 / 0 / 0 |
| 2A6 [1H1Q](https://www.rcsb.org/structure/1H1Q) | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| N5B [1VYZ](https://www.rcsb.org/structure/1VYZ) | 1 / 1 / 0 | 3 / 3 / 0 | 3 / 2 / 0 | 3 / 3 / 0 |
| N20 [1OI9](https://www.rcsb.org/structure/1OI9) | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 292 [1VYW](https://www.rcsb.org/structure/1VYW) | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| N69 [1W8C](https://www.rcsb.org/structure/1W8C) | 2 / 2 / 1 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 1 / 1 |
| LZ5 [2VTL](https://www.rcsb.org/structure/2VTL) | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 1 / 1 | 1 / 1 / 0 |
| LZM [2VTM](https://www.rcsb.org/structure/2VTM) | 7 / 7 / 1 | 10 / 10 / 1 | 7 / 7 / 0 | 11 / 11 / 1 |
| LZ7 [2VTN](https://www.rcsb.org/structure/2VTN) | 0 / 0 / 0 | 1 / 1 / 1 | 0 / 0 / 0 | 1 / 0 / 0 |
| LZ8 [2VTO](https://www.rcsb.org/structure/2VTO) | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 1 / 1 | 0 / 0 / 0 |
| LZ9 [2VTP](https://www.rcsb.org/structure/2VTP) | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 09K [4FKI](https://www.rcsb.org/structure/4FKI) | 3 / 1 / 1 | 0 / 0 / 0 | 3 / 2 / 2 | 0 / 0 / 0 |

- **Generation** yielded no close pose in 28 files. For 2A6, N20,
  292 and LZ9 all four searches missed.
- **Exclusion** removed every close pose in three further files.
  These were original and turned DTQ and LZ7 with both motions.
- **Inspection** missed seven files with a close pose still available.
  All seven had fewer than five contacts, so both rules gave identical
  lists. For N5B the first close poses ranked 45th, 12th, 8th and
  10th in table order. For shifted DTQ, combined LZ5 and shifted LZM
  they ranked 12th, 13th and 17th respectively.

LZM has no donor. It contributes 35 of the 55 eligible close poses.
Counting poses alone would give this single compound considerable
weight. The four searches also reuse the same starting structures.

## How close could the starting conformers get?

**Every compound had at least two conformers that could reach
2 Å under a free rigid fit.** This includes all 28 files in which
generation missed the cutoff. Internal geometry alone cannot
explain any of those complete misses.

After evaluating the two rules, we let each starting conformer
translate and rotate freely onto the crystal ligand. We allowed
equivalent heavy atoms to exchange places and kept all internal
distances fixed. This gives a lower bound on placement error.
The fit uses the answer and ignores both the ATP disk and the
protein. Only the original placements count toward recovery.

Of 48 starting conformers, 43 had a lower bound at or below 2 Å.
Only 17 produced a pose that close in the four searches. Four
compounds missed in every search. Indices start at zero. The
last column gives the best actual placement over all conformers
and searches, before exclusions.

| Compound | Conformers able to reach 2 Å | Best free fit (Å) | Best placement (Å) |
| --- | --- | ---: | ---: |
| 2A6 | 1, 3 | 1.728 | 2.513 |
| N20 | 2, 3 | 1.585 | 3.028 |
| 292 | 0, 2, 3 | 1.365 | 2.628 |
| LZ9 | 0, 1, 2, 3 | 0.810 | 2.424 |

For **LZ9**, even the least favorable free fit was 0.943 Å.
For **2A6**, the closest actual placement came from conformer 2.
Its best free fit was 2.163 Å, so improving its rigid placement
alone cannot recover 2A6. Conformers 1 and 3 could reach the
cutoff in free space. The next check tests the pocket and disk
at those positions.

The [fixed conformer identities](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/e5439a9e277a509acfa9809bde85700dea492470/devguide/pose_inspection_plan.md#conformer-identities-before-the-free-fit--2026-12-26),
[per-conformer results](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_conformers_20261226.csv)
and [independent check](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#cdk2-conformer-results-and-replay--2026-12-26)
keep this diagnostic separate from the original comparison.

## Which free fits pass the disk and protein checks?

**All four compounds missed by generation admit a position within
2 Å that passes both primary checks.** These examples use the
crystal coordinates. They demonstrate that the checks allow such
positions. Finding them without the reference is a separate task.

For each of the 224 fits we moved the entire ligand with its
heavy-atom alignment. We then tested all equivalent atom mappings
at those fixed coordinates. That last step moved 11 errors inside
the cutoff, eight for 09K and three for 2A6. We required one ring
to satisfy both the 4 Å center distance and 30° plane tolerance.
The closest heavy-atom pair had to be at least 1.2 Å apart.

| Conditions met together | Fits | Conformers | Compounds |
| --- | ---: | ---: | ---: |
| Within 2 Å | 206 | 43 | 12 |
| Within 2 Å and disk match | 110 | 33 | 11 |
| Both conditions and 1HCK clearance | 107 | 30 | 10 |
| Both conditions and 1HCL clearance | 90 | 26 | 9 |

Each conformer and compound counts once per row. A molecule with
many symmetries contributes many fits. For example, 09K supplies
96 of the 224 fits. We checked 1HCL separately. All 90 of its
passing fits also passed 1HCK. For N20, the O6 atom is only
1.153–1.161 Å from Lys33 NZ in 1HCL in all four fits that pass
1HCK.

### What did the four searches miss?

The last two columns give the smallest center distances and plane
angles across all matching rings in passing 1HCK fits. The two
minima can come from different rings. Conformer indices start at
zero.

| Compound | Passing fits in 1HCK / 1HCL | Passing conformers in 1HCK | Smallest offset (Å) | Smallest angle |
| --- | ---: | --- | ---: | ---: |
| 2A6 | 7 / 7 | 1, 3 | 1.721 | 23.04° |
| N20 | 4 / 0 | 3 | 2.145 | 24.47° |
| 292 | 2 / 2 | 0 | 1.572 | 28.48° |
| LZ9 | 16 / 12 | 0, 1, 2, 3 | 1.508 | 6.42° |

The original generator kept the selected ring parallel to the
disk and its center within 1.5 Å. None of these passing fits has
a matching ring that close to the center. A different orientation
or displacement could still meet the same RMSD cutoff.

### Why a failed free fit cannot exclude a compound

- For **DTQ**, three close fits matched the disk but had a
  heavy atom within 1.105 Å of Asp145 in 1HCK. The fourth missed
  the disk. In the original shifted search, index 74 passed at
  1.468 Å RMSD.
- For **LZ5**, every free fit was close. Each ring within 4 Å
  missed the angle cutoff by at least 4.85°. Shifted index 29
  passed at 1.615 Å RMSD and ranked first.

The [fit table](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_fit_constraints_20261226.csv),
[all ring measurements](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_fit_rings_20261226.csv)
and [replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#cdk2-disk-and-protein-at-the-free-fits--2026-12-26)
include every rejected position. No fit entered the five choices.

## Does a wider center limit help parallel rings?

**The same 33 of 48 conformers can reach 2 Å at either radius.**
These conformers belong to ten compounds. Of the four compounds
missed by all searches, **292 and LZ9** already have close
positions within the original limits. **2A6 and N20** cannot
reach the cutoff with a parallel ring even at 4 Å. Their passing
free fits show that allowing tilt within the disk tolerance can
make a difference.

We kept the selected ring parallel to the ATP disk. For each
starting conformer, aromatic ring, normal direction and equivalent
atom mapping, we tried a full turn in 0.1° steps. At each angle,
we chose the center displacement closest to the crystal ligand
within the allowed radius. A measured placement supplies each
upper bound. The lower bound allows for any improvement
between sampled angles. Each interval covers the best possible
RMSD in this family, **before protein exclusion**. Values in the
table are rounded outwards in Å.

| Compound | Original 1.5 Å limit | Full 4 Å limit | Conformers passing 1HCK at their best sampled positions, both limits |
| --- | ---: | ---: | --- |
| 2A6 | 2.128–2.132 | 2.099–2.105 | None |
| N20 | 2.163–2.168 | 2.021–2.027 | None |
| 292 | 1.917–1.923 | 1.917–1.923 | 2 |
| LZ9 | 1.162–1.168 | 0.996–1.002 | 0, 2, 3 |

For **292**, the successful parallel placement uses conformer 2,
with a ring offset of 1.464 Å. The earlier passing free fits used
conformer 0. For **LZ9**, increasing the radius improves the best
RMSD by about 0.17 Å, with the same three conformers passing the
protein checks.

At each radius, all 48 retained positions matched the disk. Of
the 33 close ones, 28 passed the 1HCK clearance and 27 passed
1HCL. We tested clearance only at the positions minimizing RMSD
on the grid. For example, the best parallel position for **DTQ**
at 1.5 Å has 0.674 Å RMSD and comes within 0.614 Å of Asp145.
The original shifted search found a less accurate position that
clears the protein.

The [calculation](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d2c0c9a753dd4e823e252aa6bf4d245fe15c9c73/devtools/compare_cdk2_parallel.py),
[96 placement results and bounds](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_parallel_20261226.csv)
and [independent check](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#cdk2-parallel-ring-limits--2026-12-26)
use the reference ligand. The original searches reached the cutoff
for 17 of the 33 conformers. The other 16 illustrate room to improve
sampling under the original constraints.

## Does tilting the ring help at 96 placements?

**With the 1.5 Å center limit, tilting reduced the number of
compounds recovered in five choices from three to zero.** With
the 4 Å limit, both orientations recovered the same two compounds.
None of the four searches recovered 2A6, N20, 292 or LZ9 even
before exclusions.

We kept the starting conformer and selected ring at each index.
For the tilted placements we rotated the ligand about the ring
center, sampling directions within the 30° disk tolerance. For
the wider search we multiplied each displacement from the disk
center by 4/1.5. We used the same tilt at both radii and kept the
contacts-first inspection rule. The [frozen lists](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/dd7363d81ca1f36c0b9795ec7b5db6f1d80331ca/devguide/evidence/cdk2_tilt_choices_20261226.csv)
preceded reference evaluation. Each row covers 12 compounds,
1,152 placements and 60 choices. Each pair of counts gives
**compounds with a recovery / positions within 2 Å**.

| Center limit and orientation | Passed 1HCK | Generated | After 1HCK | In five | Compounds recovered in five |
| --- | ---: | ---: | ---: | ---: | --- |
| 1.5 Å, parallel | 332 | 5 / 14 | 4 / 11 | 3 / 3 | 09K, LZM, N69 |
| 1.5 Å, tilted | 289 | 4 / 9 | 2 / 7 | 0 / 0 | None |
| 4 Å, parallel | 222 | 3 / 3 | 3 / 3 | 2 / 2 | LZ7, N69 |
| 4 Å, tilted | 187 | 3 / 3 | 3 / 3 | 2 / 2 | LZ7, N69 |

All 4,608 placements matched the disk. Every list had five
choices. At 1.5 Å, tilting left seven close placements after
the protein check. The only close **09K** position ranked
seventh and the first of six close **LZM** positions ranked
eighth. The closest LZM pose improved from 0.383 to 0.368 Å
but moved from third to fourteenth. The sole close **N69**
position after tilting failed the protein check.

At 4 Å, **LZ7** index 58 ranked first with either orientation.
**N69** index 76 ranked first with a parallel ring and fourth
with a tilted ring. **LZM** index 48 passed the protein check
but ranked 25th and 28th. The [per-compound results](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_tilt_20261226.csv)
and [gains and losses](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_tilt_changes_20261226.csv)
show which starting indices changed status at each stage.

### Can a different center rescue the four misses?

After measuring recovery we allowed each placed ligand to
translate to its best position within the same center limit.
We kept its orientation and selected ring fixed. This calculation
uses the crystal coordinates and ignores protein clearance.
It gives the lowest possible RMSD in Å for those 96 orientations.

| Compound | 1.5 Å, parallel | 1.5 Å, tilted | 4 Å, parallel | 4 Å, tilted |
| --- | ---: | ---: | ---: | ---: |
| 2A6 | 2.535 | 2.446 | 2.415 | 2.434 |
| N20 | 2.442 | 2.572 | 2.050 | 2.473 |
| 292 | 2.270 | 2.371 | 2.270 | 2.371 |
| LZ9 | 1.733 | 2.292 | 1.719 | 2.071 |

**LZ9** has one such orientation within 2 Å, at parallel index 7.
Its actual RMSD was 2.779 Å at the smaller radius and 4.268 Å
at the larger radius. Changing the center could help here.
For **292**, the earlier parallel scan reached 1.922 Å with a
different turn. For **2A6 and N20**, the tilted free fits pass
the primary checks, but the sampled orientations still miss.

These [translation limits](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_tilt_centers_20261226.csv)
and the [independent reconstruction](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#cdk2-tilt-at-96-placements--2026-12-26)
apply to this panel and this deterministic schedule. The results
give no reason to replace all parallel placements with these
tilted ones. Other angular schedules remain untested.

## Can a turn alone recover a missed pose?

**Of the four earlier misses, only 292 reached 2 Å by turning at a
fixed center.** At structure index 86, a 100.74° turn about the
parallel ring normal reduced its RMSD from 8.224 to 1.978 Å.
With the tilted ring at the same center, a 97.84° turn reduced it
from 8.132 to 1.955 Å. Both positions matched the ATP disk and
cleared both proteins.

For each of the 4,608 placements in the tilt comparison, we
held the selected ring center and plane fixed and tried the
full circle about its normal. We used the crystal to find the
best turn across all equivalent heavy-atom mappings. **These
angles are diagnostic.** They were unavailable when we chose
the five poses for inspection.

| Compound | 1.5 Å, parallel | 1.5 Å, tilted | 4 Å, parallel | 4 Å, tilted |
| --- | ---: | ---: | ---: | ---: |
| 2A6 | 2.340 | 2.101 | 2.762 | 2.421 |
| N20 | 2.445 | 2.777 | 2.596 | 3.165 |
| 292 | 1.978 | 1.955 | 2.327 | 2.252 |
| LZ9 | 2.207 | 2.631 | 2.393 | 2.403 |

The table shows the best RMSD in Å across each set of 96
starting positions. For **LZ9** a different center can reach
the threshold with a parallel ring at index 7, before checking
clearance. For **2A6 and N20**, neither motion alone reached
the threshold anywhere in these four searches.

### Turning or moving the center

Each row partitions 1,152 starting positions before protein
checks. The [two independent calculations](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_turns_20261227.csv)
keep the center fixed for a turn and the orientation fixed for
a translation. “Either” means that each motion by itself can
reach 2 Å from the same starting position.

| Center limit and orientation | Turn only | Translation only | Either | Neither |
| --- | ---: | ---: | ---: | ---: |
| 1.5 Å, parallel | 96 | 22 | 29 | 1,005 |
| 1.5 Å, tilted | 76 | 18 | 24 | 1,034 |
| 4 Å, parallel | 22 | 63 | 4 | 1,063 |
| 4 Å, tilted | 18 | 52 | 4 | 1,078 |

With the smaller limit, more positions benefited from turning.
With the wider limit, more benefited from translating. The
wide searches also start farther from the disk center.

### Does the closest turn clear both proteins?

All [273 close minima](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_turn_minima_20261227.csv)
matched the disk. At the minimum RMSD, 226 cleared 1HCK, 213
cleared 1HCL and 208 cleared both. We revisited the other 65
positions to ask whether one angle could meet the 2 Å cutoff
and keep every heavy-atom pair at least 1.2 Å apart in both
proteins. This additional check leaves the original 1HCK
eligibility rule unchanged.

| Center limit and orientation | Within 2 Å | Clear both at minimum | Additional positions at another angle | Clear both at some angle |
| --- | ---: | ---: | ---: | ---: |
| 1.5 Å, parallel | 125 | 97 | 19 | 116 |
| 1.5 Å, tilted | 100 | 77 | 11 | 88 |
| 4 Å, parallel | 26 | 19 | 4 | 23 |
| 4 Å, tilted | 22 | 15 | 2 | 17 |

[Another angle worked](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_turn_clearance_20261227.csv)
in 36 cases, bringing the total to **244 starting positions**.
The other 29 admit no common angle under these constraints.
Only one additional compound in one search gained a joint
match. For **LZ8** at parallel index 4 with the 4 Å center
limit, the closest turn gave 1.861 Å RMSD but left a 0.662 Å
separation in 1HCL. Another turn gave 1.983 Å RMSD and
separations of 1.419 Å in 1HCK and 1.321 Å in 1HCL.

The [December 27 replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#cdk2-turns-at-frozen-centers--2026-12-27)
checks both calculations independently. These results describe
what is geometrically possible with these centers and planes.
They do not measure the chance of finding such angles without
the crystal.

## Can the sampled tilts work if we change both the center and the turn?

**All twelve compounds have a close position that clears both
proteins with the existing tilts and a 1.5 Å center limit.**
The parallel planes still rule out [2A6 and N20](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_combined_tilt_20261227.csv)
even at 4 Å. This calculation used the crystal to choose each
turn and center. The earlier search with 96 placements and five
choices still recovered **zero** compounds with the smaller
limit and tilted rings.

We kept the conformer, ring and direction of its normal at each
[starting position](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_combined_20261227.csv).
At each turn we moved the ring center to the best allowed position
for the crystal. A bound on the error between sampled angles let us
classify every index. Of 4,608 starting indices, 428 could reach
2 Å with at least one motion alone. **869 more needed both.**
Repeated planes count separately, once per index in each file.

| Center limit and orientation | Within 2 Å | Need both motions | Clear both at best sampled fit | More at another angle | Compounds clearing both |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1.5 Å, parallel | 283 | 136 | 244 | 39 | 10 / 12 |
| 1.5 Å, tilted | 250 | 132 | 199 | 44 | 12 / 12 |
| 4 Å, parallel | 406 | 317 | 336 | 66 | 10 / 12 |
| 4 Å, tilted | 358 | 284 | 260 | 77 | 12 / 12 |

For **2A6** at 1.5 Å, four tilted positions cleared both proteins.
The [closest sampled fit](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_combined_best_20261227.csv)
gave 1.818 Å RMSD. **N20** had just one close starting index, 79.
Its best fit gave 1.860 Å RMSD but left only 1.135 Å to the nearest
heavy atom in 1HCL. Keeping that center and turning another
−8.4375° gave **1.9987 Å RMSD**. The new separations were 1.449 Å
in 1HCK and 1.280 Å in 1HCL, both above the 1.2 Å threshold.

We checked [all 258 clashes](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_combined_alternates_20261227.csv)
this way. Another angle worked for 226, bringing the total to
**1,265 positions**. No angle works at the fitted centers for
the remaining 32. Other centers could still work. The
[independent replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#cdk2-combined-motions--2026-12-27)
checks the geometry and both clearances. The next test is whether
a different allocation of the same 96 placements can find these
positions without using the crystal.

## How to interpret this comparison

We retained twelve of 24 candidates from the [PDB archive](https://www.rcsb.org/pages/policies).
The [source list](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d956025bdd6b1a34face59ed5cc19b93272d017f/tests/data/cdk2_transfer/sources.tsv)
and [intake decisions](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d956025bdd6b1a34face59ed5cc19b93272d017f/tests/data/cdk2_transfer/intake.tsv)
record the original deposits, checksums, exclusions and chemical
overlap. The twelve neutral ligand graphs have distinct identities.
N69 shares a scaffold with the earlier CMG. Related compounds also
occur within the new panel.

We generated four conformers with explicit hydrogens per ligand from
the Chemical Component Dictionary. We reused the [ATP disk, protein
fits and Glu81 distance test](cdk2_pose_inspection.md#how-the-test-was-set-up)
and the [four placement schemes](cdk2_pose_inspection.md#what-changes-with-only-96-placements).
All 4,608 poses in the original transfer panel matched the disk.
Of these, 1,372 passed the 1HCK
exclusion test. Either receptor can contribute a donor contact after
its own exclusion test. We kept both minimum distances for ordering.

We [fixed the choices](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/1a186350b3fb8b438180270ce1678bac4524ae2e/devguide/evidence/cdk2_transfer_choices_20261226.csv)
before measuring symmetry-aware heavy-atom RMSD in the aligned
protein coordinates, without fitting the ligand. The cutoff includes
2 Å. This is a geometric control on one target. Activity, binding
affinity and runtime were outside the comparison. The public scoring
rule remains unchanged.

## Evidence and replay

LMMV and dprada maintain this 2026-12-26 case under
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The [driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/1a186350b3fb8b438180270ce1678bac4524ae2e/devtools/compare_cdk2_transfer.py),
[48 paired results](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_transfer_20261226.csv)
and [execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#second-cdk2-panel-results-and-replay--2026-12-26)
give the pose identities, environment, attributions, commands, run
hashes and independent checks. Repeat under a new run identity if
inputs, providers, preparation, geometry or ordering change.
