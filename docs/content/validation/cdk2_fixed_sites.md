# Does a directed donor site improve CDK2 pose selection?

**Prioritizing the directed site recovered a close pose in four files.
The previous contact rule succeeded in ten files.** Of the 48 files,
17 contained a close pose eligible for inspection. The two gains over
the previous rule came from one compound. Eight files lost their
recovery in the first five choices. We kept the original score.

## What the model can change

For each of [twelve compounds](cdk2_inspection_transfer.md) we already
had four files of 96 poses. The files differ in how the rings were
turned or shifted. They reuse four starting conformers per compound.
We asked which five poses a user should inspect **within each file**.

We kept the stored coordinates, atom maps, explicit hydrogens and
eligibility decisions. Every pose matched the aromatic disk defined
by ATP in [1HCK](https://www.rcsb.org/structure/1HCK). Requiring at
least 1.2 Å between ligand and protein heavy atoms in that receptor
left 1,372 eligible poses. A close pose has a symmetry-aware heavy-atom
RMSD of at most 2 Å from the crystal ligand after aligning the proteins.
We never fitted the ligand to its reference for this comparison.

| Stage | Files containing a close pose | Close poses |
| --- | ---: | ---: |
| All 4,608 supplied poses | 20 / 48 | 62 |
| Eligible for inspection | 17 / 48 | 55 |
| Original five choices | 10 / 48 | 11 |

A new ranking could gain at most seven files and could lose any of the
ten earlier successes. In the other 31 files the eligible set contained
no close pose. All 48 files count in the comparison.

## What each order uses

The [original order](cdk2_inspection_transfer.md#what-changed-in-the-five-choices)
prefers contacts with the Glu81 backbone oxygen in both receptors, then
other contacts. It uses protein clearance to break ties. File order is a
simple control. The binary disk test accepts every eligible pose and
therefore reproduces file order when ties favor lower structure indices.

The geometry control measures how well each qualifying ring fits the disk.
Divide the center error by 4 Å and the plane angle by 30°. The larger
fraction is the ring's error. Use the smallest error among qualifying
rings in that pose, then the lower structure index. Both measurements
must describe the same ring.

The two additional orders test a complementary hydrogen-bond donor
in the ligand. MolSysMT supplied two possible directions from the
backbone oxygen of Glu81 in 1HCK. For each direction we placed a
sphere of radius 1 Å centered 3 Å from the oxygen. These values are
model choices. We used both alternatives separately.

- The **position** test requires the donor atom inside or on a sphere.
- The **directed** test also requires the donor-to-hydrogen vector to
  lie within 30° of the direction back along that projection.

A pose with a complete match in either alternative comes first.
The ring error orders poses within each group. A donor is optional,
so the user can still inspect a ligand such as LZM, which has none.
The original contact rule uses two receptors and an oxygen distance
window. Comparing the last two orders isolates the effect of direction.

## Which files gained or lost a close pose?

Each placement column counts files recovered out of twelve. The last
column counts individual close poses among the 240 choices per rule.
Every file supplied five choices under every rule.

| Rule | Original | Turn | Shift | Combined | Files out of 48 | Close poses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Contacts first | 3 | 2 | 3 | 2 | 10 | 11 |
| File order | 2 | 3 | 1 | 2 | 8 | 11 |
| Binary disk | 2 | 3 | 1 | 2 | 8 | 11 |
| Ring geometry | 1 | 2 | 0 | 2 | 5 | 5 |
| Donor position | 0 | 3 | 0 | 2 | 5 | 7 |
| Donor position and direction | 0 | 2 | 0 | 2 | 4 | 4 |

Sorting by ring error cost three of the eight files recovered by file
order, original and shifted 09K and turned LZ7. No file gained a
recovery. Comparing the two donor rules with this control separates
the effect of the site from the effect of ordering by ring error.

Compared with contacts first, the directed rule gained **N5B** in
the turn and combined files. Both file order and ring geometry already
recovered those two files. The other two successes, turn and combined
**LZM**, were shared with contacts first.

| Placement | Lost with direction compared with contacts first |
| --- | --- |
| Original | 09K, LZM, N69 |
| Turn | LZ7 |
| Shift | 09K, LZ5, LZ8 |
| Combined | N69 |

## What did the added site contribute?

Only 67 of the 1,372 eligible poses placed a donor in either sphere.
Three of those 67 were close. For turned LZ7, structure index 8
rose from rank 31 by ring geometry to rank 2 by position. For turned
N5B, indices 8 and 48 joined a third close pose already in the first
five. In exchange the first close pose for original N69 fell from
rank 5 to rank 9. The number of files recovered stayed at five.

Requiring direction reduced 67 matches to **18, none close**. Turned
LZ7 fell back to rank 31. The first close pose for original N69 reached
rank 6. All four recoveries under the directed rule came from the
remaining places filled by ring geometry. In this case a match to
the additional site gave no direct evidence for a close pose.

## How stable is this result?

- The disk tied all eligible poses in each file. Choosing any five among
  those ties permits 0 to 17 recoveries. Its eight observed recoveries
  depend entirely on file order. No other original rule tied across
  fifth place.
- The four files for a compound share starting structures. LZM alone
  accounted for 35 of the 55 eligible close poses. Removing each
  compound in turn left the directed rule four to eight files behind
  contacts first. It never beat ring geometry in these comparisons.
- **Independent verification failed for exact ranks.** An independent
  plane calculation changed orders or ties in 13 files near perfectly
  centered, parallel rings. Both calculations selected the same five
  structures in all 288 lists. For combined LZM the first close pose
  moved from rank 1 to rank 2 under each ring-based rule.
- A separate check treated a ring as exactly matched when both errors
  were within the numerical verification limits. The calculations then
  agreed on all orders and ties. Two position-only lists changed for
  N20, which had no eligible close pose in either file. Both checks
  preserved every file recovery and the total number of close choices.

The reference outcomes were already known for this panel. We froze the
new choices before joining them to the archived errors. This retrospective
control tests one projection, explicit hydrogen geometry and one target.
The panel includes related compounds. It gives no estimate of affinity,
activity, runtime or likely benefit on other targets. The result gives
us no reason to promote this rule or to tune its thresholds on this panel.

## Evidence and replay

LMMV and dprada maintain case `cdk2_fixed_sites` under
[Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The 2026-12-27 comparison reused the
[original structures and preparation](cdk2_inspection_transfer.md#how-to-interpret-this-comparison)
and their [PDB sources](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d956025bdd6b1a34face59ed5cc19b93272d017f/tests/data/cdk2_transfer/sources.tsv).
The [selection code](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/62b3368288104d0eee44d0f5c8021057b3983c20/devtools/compare_cdk2_fixed_sites.py)
produced the [frozen choices](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/9dc7256c6a6cf31dd1e6363584c5e99231cd2fcd/devguide/evidence/cdk2_fixed_choices_20261227.csv).
Inspect the [first close ranks and decisions](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_fixed_sites_20261227.csv),
[compound and placement totals](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_fixed_summary_20261227.csv)
and [numerical checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/cdk2_fixed_sensitivity_20261227.csv).
The [execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#fixed-cdk2-sites--2026-12-27)
gives commands, hashes, attributions and review triggers.
