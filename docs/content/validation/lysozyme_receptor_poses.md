# T4 lysozyme receptor structures and pose recovery

These studies exercise receptor-specific exclusions, placed-pose
evaluation and matched-budget placement against experimental cavities.
The case includes the apolar L99A mutant and the polar L99A/M102Q mutant.
Their assay outcomes belong to their respective variants.

## L99A receptor structures

The benzene-bound `181L` reference and three sampled protein structures
form the archived BindingMT handoff. The experimental 0.1 export
reproduced the 192 archived decisions after binding each receptor to its
query by occurrence ID. The separate 19-compound comparison completed
3,648 evaluations and gave identical static and ensemble binary calls.

The deposited-pose controls compared closed `4W52`, intermediate `4W57`
and open `4W59` cavity structures. Three deposited open-state ligands
passed the open reference and clashed with Val111 in the closed and
intermediate references. Centering and orienting generated aromatic
rings improved the best accepted pose in five crystal controls. One
`7LX6` placement at 1.98 Å RMSD passed only the open primary reference.
[Cavity structures](https://doi.org/10.1073/pnas.1500806112) ·
[Prospective structural data](https://doi.org/10.1073/pnas.2106195118) ·
[Mapped handoff and original measurements](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md)

The [saved BindingMT poses](181l_pose_annotations.md) test a different
question. Can the same receptor-specific queries explain poses that
are already placed? Eight of the nine poses with a verified geometry
binding passed. One para-xylene pose missed the aromatic disk.

## Which crystal conformation admits the longer tail?

[Run the cookbook](../cookbook/lysozyme_crystal_contrast.ipynb) with
the small inputs in the checkout. This test holds the 181L aromatic
disk and the two deposited poses fixed. It changes only the receptor
exclusion positions. [4W52](https://www.rcsb.org/structure/4W52)
supplies benzene and [4W59](https://www.rcsb.org/structure/4W59)
supplies n-hexylbenzene. The alternate identifiers in the table
refer to the protein. Both crystals use chain A.

| Receptor | F-helix RMSD to 4W52 A (Å) | Benzene | n-Hexylbenzene | Closest protein atom to n-hexylbenzene (Å) |
| --- | ---: | --- | --- | --- |
| 4W52 A | 0.000 | Pass | 2 clashes | Val111 CG2, 1.141 |
| 4W59 A | 2.621 | Pass | Pass | Leu118 CD2, 3.441 |
| 4W59 B | 0.169 | Pass | 2 clashes | Val111 CG2, 1.108 |

All six evaluations assign the required aromatic feature. Two carbons
of the longer tail approach Val111 CG2 and CB within the 1.2 Å exclusion
radius in both smaller cavities. The other observed protein heavy atoms
add no clashes. A common rotation and translation preserve the decisions.

[Merski et al.](https://doi.org/10.1073/pnas.1500806112) describe both
conformations in 4W59. The same deposit gives different results depending
on the selected coordinates. The 0.70 and 0.30 crystal occupancies are
not solution populations. The comparison tests these two placements.
It cannot establish how a ligand enters the cavity or predict its affinity.

The [measurement record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/dynamics_and_msm.md#crystal-contrast-result--2026-12-28)
links the original inputs, alignment and all six results. For the
complementary question of how an individual pharmacophore point moves,
see [187L](flexible_receptors.md).

## Polar cavity pilot

The geometric query uses the protein heavy-atom coordinates of `1LGU`
with the β-mercaptoethanol removed from its cavity. The phenol ring in
`1LI2` defines the reference center and plane. Each arm uses the same
96 placements per compound, with the same conformers and ring centers.
The oriented arm rotates the selected ring normal toward the query
normal. Test crystal poses provide RMSD references.

| Experimental case | Accepted poses, centered | Accepted poses, oriented | Best accepted RMSD, centered → oriented |
| --- | ---: | ---: | ---: |
| Thieno[3,2-b]thiophene, `3HUQ` | 10 | 89 | 1.16 → 0.85 Å |
| 4,5,6,7-Tetrahydroindole, `3HUA` | 9 | 83 | 1.66 → 0.91 Å |
| 7-Amino-5-hydroxy-s-triazolo[1,5-a]pyrimidine, binding not detected | 9 | 81 | — |
| 2-Aminobenzimidazole, binding not detected | 9 | 83 | — |
| Adenine, binding not detected | 6 | 81 | — |

The two `3HUQ` alternatives both enter the symmetry-aware RMSD check.
The weak binder `3HTF` has two simultaneous ligand instances. In the
separate single-ligand diagnostic for its canonical instance, the
accepted count rose from 10 to 94 and the best RMSD fell from 1.99 to
0.75 Å. Joint recovery of the two ligands was outside the diagnostic.

Independent checks reproduced all 1,152 pose decisions and the crystal
RMSDs. Orientation improved pose recovery for the two primary binders
and increased geometric matches for all three nondetections. Both arms
accepted at least one pose for every primary compound. The measurements
describe this small cohort under its reported assay conditions.
[Boyce et al., crystal binders](https://doi.org/10.1016/j.jmb.2009.09.049) ·
[Graves et al., experimental nondetections](https://doi.org/10.1021/jm0491187) ·
[Pilot records and replay instructions](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#polar-cavity-placement-results--2026-12-05)

## Which five poses would you inspect?

The [worked notebook](../cookbook/lysozyme_pose_selection.ipynb) rebuilds
the query with public APIs and evaluates the 480 oriented placements of
the five primary compounds. All 417 accepted poses have coverage 1.
The other 63 cover the ring but clash with the receptor. We selected
five matches per compound by file order and five by distance from the
assigned aromatic center to the query center. Only then did we read the
archived crystal errors. This development panel had already been examined.

| Crystal | Accepted within 2 Å | Best of first five | Best of five nearest centers | Best available | Chance of ≥1 within 2 Å in five random picks |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3HUQ | 40/89 | 1.048 Å | 1.048 Å | 0.845 Å | 95.4% |
| 3HUA | 7/83 | 2.633 Å | 2.633 Å | 0.912 Å | 36.4% |

The two rules share four of five choices for each crystal. Both miss
all seven near-crystal placements of 3HUA. The match closest to the
crystal has a ring center 1.272 Å from the query center. Its nitrogen
lies 3.13 Å from Gln102 OE1 in 1LGU, compared with 5.36 Å for the first
pick and 2.90 Å for the aligned crystal ligand. These distances describe
one geometry. Assigning a hydrogen bond would require further evidence.

The random comparison samples five distinct accepted indices uniformly.
The best available RMSD is the smallest error in the accepted sample.
The three assay nondetections provide no reference pose in this comparison.
[Protocol and results](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#choosing-five-poses-for-inspection--2026-12-11)

## Five diverse poses

The [second notebook](../cookbook/lysozyme_pose_diversity.ipynb) starts
with the first accepted pose. Each new pick is as far as possible from
its nearest previous pick. We compare heavy atoms in the receptor
coordinates, accounting for molecular symmetry without superposing
the ligands. The five picks reduce the largest distance from any
accepted pose to its nearest representative in four of five compounds
compared with file order.

Does that help recover either crystal? The first pick already recovered
3HUQ. The five diverse picks still missed all seven close poses of 3HUA.
We repeated the rule from every accepted starting pose to see how often
the next four picks recovered a pose within 2 Å after an initial miss.

| Crystal | Best of five from the first accepted pose | Recoveries after an initial miss | Chance with four uniform picks after a miss |
| --- | ---: | ---: | ---: |
| 3HUQ | 1.132 Å | 40/49 (81.6%) | 91.7% |
| 3HUA | 2.633 Å | 8/76 (10.5%) | 30.5% |

The closest 3HUA pose (structure index 40, 0.912 Å) appeared only
when chosen first. The uniform comparison draws from the remaining
accepted indices without replacement. These lists overlap and cover
only two known crystal examples. We would use diversity to explore
alternative placements here. It gave us no reason to prioritize a
pose as more likely to match the crystal.
[Diversity protocol and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#five-diverse-poses--2026-12-11)

## Does the donor point toward Gln102?

The [third notebook](../cookbook/lysozyme_gln102.ipynb) keeps the same
417 matches. It gives priority to poses with a donor 2.5–3.5 Å from
Gln102 OE1, then tests the effect of also requiring a donor–H–OE1
angle of at least 130°. Each list keeps file order within the preferred
and remaining groups. Each ligand still gets five inspections.

| 3HUA structure index | N–OE1 distance | N–H–OE1 angle | Crystal RMSD | Why inspect it? |
| ---: | ---: | ---: | ---: | --- |
| 40 | 3.132 Å | 123.99° | 0.912 Å | Closest available pose, first by distance preference |
| 51 | 3.512 Å | 166.10° | 1.173 Å | Passes the angle check, just outside the distance window |
| 63 | 3.182 Å | 117.54° | 2.584 Å | Similar separation to index 40, different crystal error |

Only indices 40 and 63 pass the distance check for 3HUA. Adding the
angle leaves no preferred pose, so file order fills all five slots
and misses the crystal. The donor-free 3HUQ control keeps its original
five poses, four within 2 Å. All three assay nondetections also have
poses satisfying both conditions.

The archived receptor lacks a declaration of complete connectivity.
We checked the deposited residue, coordinates and carbonyl assignment
and specified OE1 as a putative acceptor. Results depend on that
amide orientation and the modeled ligand hydrogens. They establish
neither a hydrogen bond nor activity. The two crystal examples had
already been examined when the comparison was designed.
[Gln102 protocol and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#optional-gln102-contact--2026-12-11)

## What changes when the oxygen moves?

The [fourth notebook](../cookbook/lysozyme_oe1_position.ipynb)
compares the deposited Gln102 OE1 positions after aligning the 81
Cα atoms of residues 80–160. The oxygen in 1LI2 lies 0.327 Å from
its counterpart in 1LGU. Only this point changes. We keep all 417
accepted ligand placements, their hydrogen coordinates, the original
steric vetoes and the same thresholds.

| Preference for 3HUA | Within 2 Å in five with 1LGU OE1 | Within 2 Å in five with 1LI2 OE1 | Best RMSD with 1LGU → 1LI2 |
| --- | ---: | ---: | ---: |
| Distance | 1 | 4 | 0.912 → 0.912 Å |
| Distance and angle | 0 | 2 | 2.633 → 1.173 Å |

Indices 26 and 51 already met the angular requirement. With the aligned
1LI2 oxygen, both distances fall below 3.5 Å. Index 40 still misses
the angle despite its small crystal error. The donor-free 3HUQ list
stays unchanged with four close poses. All three assay nondetections
retain preferred poses with both oxygen positions.

These results show how one coordinate can change a short list. A full
screen with 1LI2 would also need its own prepared receptor and steric
checks. The two structures are insufficient to establish which
orientation is more common or to predict affinity.
[Comparison protocol and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#sensitivity-to-the-position-of-oe1--2026-12-11)

## Does the modeled hydrogen explain the missed pose?

The [fifth notebook](../cookbook/lysozyme_h11.ipynb) traces H11 on
the aromatic nitrogen of tetrahydroindole. Each of four conformers
supplied 24 placements. Fitting only the nine heavy atoms reproduced
H11 throughout placement to within 10⁻⁶ Å. We then rebuilt H11 from
the same chemical state using MolSysMT with RDKit local placement.
The hydrogen moved 0.031–0.040 Å. All heavy atoms stayed fixed.

Index 40 has the smallest 3HUA error (0.912 Å). Its angle improved
with both oxygen positions, but remained below 130°.

| Gln102 OE1 source | Original N–H–O | Rebuilt direction at original length | Rebuilt N–H–O |
| --- | ---: | ---: | ---: |
| 1LGU | 123.99° | 125.34° | 125.85° |
| Aligned 1LI2 | 121.16° | 122.52° | 123.13° |

None of the 83 accepted poses crossed the angular threshold with
either oxygen position. All five inspection slots stayed the same.
This comparison tests two modeled hydrogen placements for one
chemical state. The crystal reference measures heavy-atom agreement
and provides no experimental check of H11 here.
[Hydrogen audit and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#tetrahydroindole-donor-geometry--2026-12-11)

## Do poses 26 and 51 survive the 1LI2 exclusions?

**Yes.** The [paired receptor notebook](../cookbook/lysozyme_paired_receptors.ipynb)
uses each protein's own coordinates for both the Gln102 contact and
the exclusion spheres. Both deposits contain the same 1,290 protein
heavy atoms in chain A residues 1–162. Residues 163 and 164 are
unobserved. We kept the same phenol disk and 480 ligand placements.

| Protein | Exclusions within 8 Å | Accepted placements | 3HUA directional choices | Within 2 Å in five |
| --- | ---: | ---: | --- | ---: |
| 1LGU | 107 | 417 | 0, 1, 2, 3, 4 | 0 |
| Aligned 1LI2 | 101 | 414 | 26, 51, 0, 1, 2 | 2 |

Indices 26 and 51 pass the steric check in both proteins. The oxygen
position explains why they gain priority with 1LI2. Its remaining
exclusions leave the two crystal ligands' five-pose lists unchanged
from the oxygen-only comparison.

Across all five compounds, nine poses gain a match and twelve lose
one. Eight losses involve Gln102 OE1, including a near-crystal 3HUQ
pose at index 23. Checking every ligand heavy atom against all observed
protein atoms found no extra clashes outside either shell.

One limit matters for interpretation. At index 26 the closest
ligand carbon lies only 1.915 Å from Val103 CG2 in 1LI2. It passes
the 1.2 Å exclusion rule. Assessing physical packing requires a
separate check of the atoms in contact.
[Paired exclusions and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#paired-receptor-exclusions--2026-12-11)

## Does the crystal show the same short carbon contacts?

**No.** In the [contact notebook](../cookbook/lysozyme_short_contacts.ipynb)
we followed the same ligand carbon, CAD, and the same Val103 carbon,
CG2. In 3HUA they are 3.542 Å apart in the deposited complex and
1.828 Å apart with pose 26. With that pose the distance stays below
2 Å in both screening proteins. Val103 CG2 has one fully occupied
position in 3HUA.

The table gives the shortest **carbon–carbon** distance in each
combination. The nearest atoms can change between columns. Only JZ9
in 3HUA is the observed complex. The other cells measure transferred
or generated ligand coordinates.

| Ligand placement | 3HUA A and B (Å) | 1LGU (Å) | 1LI2 (Å) |
| --- | ---: | ---: | ---: |
| Deposited JZ9 | 3.216 | 3.082 | 3.149 |
| 26 | 1.828 | 1.876 | 1.915 |
| 40 | 2.845 | 2.817 | 2.776 |
| 51 | 2.558 | 2.442 | 2.592 |

At index 51 the closest pair is CAI and Ala99 CB. Those atoms are
3.509 Å apart in the original complex. Index 40 has the largest
minimum carbon separation among the three poses and the lowest
crystal RMSD (0.912 Å). Even here the nearest protein carbon changes
from Val103 in 3HUA to Ile78 in the screening proteins.

The nine JZ9 atoms have occupancy 0.50 with no alternate label.
Combining shared protein positions with A or B gives the same carbon
minima. The closest heavy atoms in the deposited complex are JZ9 NAG
and Gln102 OE1, at 2.935 Å with A and 3.003 Å with B. The table uses
the original Cα alignment. Repeating the alignment with B preserves
the closest atom identities. These examples justify inspecting local
contacts before recommending a pose. They leave the original 1.2 Å
screen and the five-pose choices unchanged.
[Contact measurements and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#short-contact-results-and-replay--2026-12-12)

## How common are short carbon contacts among the matches?

**About one in three matches** have a ligand carbon within 2 Å of
a protein carbon in this tetrahydroindole exercise. We measured the
shortest carbon–carbon distance for each of the same 96 placements
in each protein. The [distribution notebook](../cookbook/lysozyme_carbon_distribution.ipynb)
keeps the original 1.2 Å exclusions and every decision. The 2 Å
comparison describes contacts like the one at index 26.

| Protein | Matches below 2 Å | Rejected poses below 2 Å | Median among matches | Largest minimum in 96 | JZ9 transfer |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1LGU | 30/83 | 13/13 | 2.157 Å | 2.952 Å | 3.082 Å |
| 1LI2 | 30/84 | 11/12 | 2.202 Å | 3.094 Å | 3.149 Å |

Of 82 placements accepted in both proteins, **27 have a carbon pair
below 2 Å in both**. Seven placements have a crystal RMSD at most
2 Å. All seven are accepted in both proteins. Only index 26 also
has a carbon minimum below 2 Å. A small overall coordinate error
can coexist with an unusually short local contact.

This matters when choosing five poses to inspect. In 1LI2 the
distance preference selects four low-RMSD poses and includes two
short carbon contacts (26 and 34). The directional preference
selects two low-RMSD poses and includes one short contact (26).
The lists overlap. A carbon-only check also misses other close
approaches. For example, 1LI2 rejects index 64 because a ligand
carbon is 1.060 Å from Gln102 OE1, even though the nearest carbon
pair is 2.262 Å apart.

Every generated placement has a shorter carbon minimum than JZ9
transferred into the same protein. Using the transferred distance
as a hard lower bound would discard all 96 poses in each protein.
This single ligand offers a way to investigate the placement method
before choosing a physical packing criterion.
[Distribution checks and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#carbon-distribution-results-and-replay--2026-12-12)

## Does the crystal geometry resolve the short contacts?

**Most short contacts persist when we change the ligand shape.**
The [shape and placement notebook](../cookbook/lysozyme_shape_and_placement.ipynb)
fits the deposited JZ9 geometry onto each of the 96 generated poses.
It also tests the reverse exchange by fitting each of the four
generated conformers onto JZ9 in the crystal position. Both proteins
stay fixed. A fit uses all nine heavy atoms with equal weights.

Each cell below gives the shortest carbon–carbon distance in Å, or
the range of those minima across the specified set of placements.

| Ligand geometry and position | 1LGU | 1LI2 |
| --- | ---: | ---: |
| Transferred crystal ligand | 3.082 | 3.149 |
| Four generated shapes at the crystal position | 2.940–3.212 | 3.117–3.130 |
| Original 96 generated poses | 0.797–2.952 | 0.846–3.094 |
| Crystal geometry at those 96 positions | 0.808–2.851 | 0.801–3.036 |

With JZ9 geometry, 40 of the 43 poses with a carbon pair below 2 Å
in 1LGU still have one. In 1LI2 the count is 35 of 41. At index 26,
the same CAD–Val103 CG2 distance changes from 1.876 to 1.960 Å
in 1LGU and from 1.915 to 1.972 Å in 1LI2.

Defining the position by just the five aromatic ring atoms changes
some individual results. For example, in 1LGU three of the four
generated conformers reach the transferred minimum with the nine-atom
fit and none do with the ring fit. With either fit, **all 96 generated
positions give a shorter minimum than the transferred crystal ligand**
even when they carry the crystal geometry.

These observations make rigid placement a priority for investigation.
The fits use the known structure of one partially occupied ligand.
They leave all original decisions and inspection lists unchanged.
[Fit controls and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#shape-and-placement-results-and-replay--2026-12-14)

## Does moving the ring to the crystal center help?

**It lengthens the shortest carbon distance for all seven poses
originally within 2 Å RMSD of the crystal.** Across all 96 poses
the number of very short contacts increases. The
[ring center notebook](../cookbook/lysozyme_ring_centers.ipynb)
explains why these results can coexist.

The phenol center and the transferred JZ9 center are 1.86845 Å
apart. Only indices 0–3 start exactly at the phenol center. The
other 92 ring centers are displaced by 0.193–1.498 Å. We translated
each ligand without rotating it, keeping or removing its original
displacement at each reference center.

The table counts poses with a carbon pair below 2 Å. Each row
uses the same 96 generated poses. The last two columns restrict
the count to the original matches.

| Ring positions | 1LGU, all 96 | 1LI2, all 96 | 1LGU, 83 matches | 1LI2, 84 matches |
| --- | ---: | ---: | ---: | ---: |
| Phenol with original offsets | 43 | 41 | 30 | 30 |
| JZ9 with original offsets | 54 | 50 | 46 | 43 |
| Exactly at phenol | 40 | 36 | 30 | 26 |
| Exactly at JZ9 | 48 | 51 | 42 | 45 |

At index 26 the CAD–Val103 CG2 distance increases from 1.876 to
2.587 Å in 1LGU and from 1.915 to 2.660 Å in 1LI2 when centered
exactly on JZ9. In the reverse control, moving JZ9 in its crystal
orientation to the phenol center shortens its minimum from 3.082
to 2.098 Å in 1LGU and from 3.149 to 2.140 Å in 1LI2.

Orientation matters even when the center and molecular shape are
fixed. At the exact JZ9 center only seven of the 96 ring-fitted
copies of JZ9 in 1LGU and four in 1LI2 reach the carbon minimum of
the crystal orientation. These controls use known ligand coordinates.
All matches and RMSDs above refer to the original screening run.
[Center checks and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#ring-center-results-and-replay--2026-12-14)

## Can rotation compensate for moving the ring?

**At the phenol center, none of the 360 turns bring the JZ9 nitrogen
within 3.5 Å of Gln102 OE1 in either protein.** The shortest sampled
distances are 4.175 Å in 1LGU and 3.851 Å in 1LI2. Yet this center
has fewer turns with a carbon pair closer than 2 Å in each protein.
Looking at the carbon distances alone would miss that trade-off.

The [rotation notebook](../cookbook/lysozyme_ring_rotation.ipynb)
turns the nine heavy atoms of the crystal ligand together in steps
of 1°. Both centers use the same starting orientation, the same ring
plane orientation and the same fixed proteins. Each row counts 360
angles including the original orientation at 0°.

| Center | Protein | Shortest C–C below 2 Å | NAG–OE1 in 2.5–3.5 Å | In window and shortest C–C at least 2 Å |
| --- | --- | ---: | ---: | ---: |
| JZ9 | 1LGU | 164 | 110 | 110 |
| JZ9 | 1LI2 | 182 | 139 | 139 |
| Phenol | 1LGU | 132 | 0 | 0 |
| Phenol | 1LI2 | 104 | 0 | 0 |

At the JZ9 center **110 angles** meet both conditions in both
proteins, from 298° through 0° to 47° inclusive. Within the shared
window the 2 Å comparison removes no angles. Only **19 angles**,
0° through 18°, also preserve or increase both unrotated carbon
minima of 3.082 and 3.149 Å. That stricter comparison needs the
known crystal orientation.

These counts describe one rigid ligand on a discrete grid. The
distance window leaves many orientations and gives no hydrogen-bond
direction. The 96 original poses, their exclusions and their inspection
lists are unchanged.
[Rotation checks and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#ring-rotation-results-and-replay--2026-12-26)

## Does a second protein change the five choices?

**For 3HUA the paired list recovers three poses within 2 Å of the
crystal. The 1LGU list recovers one. Both start with the same best
pose.** The [paired donor notebook](../cookbook/lysozyme_paired_donors.ipynb)
shows what happens to the remaining four places.

Keep the 417 original 1LGU matches across the five compounds. In
each protein, consider only donors 2.5–3.5 Å from Gln102 OE1 in a
pose that passed that protein's exclusions. First take poses with
the same donor atom in range in both proteins. Then take the other
poses with a donor in range in either protein. Fill any open places
from the remaining matches. Keep file order within each group.

| Crystal | Rule | Structure indices in inspection order | Within 2 Å | First recovery | Best RMSD |
| --- | --- | --- | ---: | ---: | ---: |
| 3HUA | File order | 0, 1, 2, 3, 4 | 0/5 | — | 2.633 Å |
| 3HUA | 1LGU distance | 40, 63, 0, 1, 2 | 1/5 | 1 | 0.912 Å |
| 3HUA | Paired | 40, 63, 26, 34, 51 | 3/5 | 1 | 0.912 Å |
| 3HUQ | All three | 0, 1, 2, 3, 4 | 4/5 | 1 | 1.048 Å |

Indices 40 and 63 have the same donor in range in both proteins.
Only 40 is close to the crystal. The two extra recoveries, **26 and
51**, enter through 1LI2 alone. Their donor distances change from
3.576 to 3.274 Å and from 3.512 to 3.197 Å, respectively. Index 34
also enters through 1LI2 and has an RMSD of 3.456 Å. At index 26
the closest carbon pair is still only 1.876 Å apart in 1LGU and
1.915 Å apart in 1LI2.

The extra recoveries show the value of inspecting a second protein
in this example. They leave open whether prioritizing a shared donor
helps. The prepared 3HUQ ligand has no donor and retains file order.
The remaining compounds have no crystal reference in this comparison.
These development examples do not establish a general ranking rule.
[Selection record, independent check and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#paired-donor-results-and-replay--2026-12-26)

## Should a shared donor come first?

**For 3HUA, giving shared donors priority puts the closest pose
first. Giving all qualifying contacts equal priority recovers one
more close pose in five.** The [priority notebook](../cookbook/lysozyme_donor_priority.ipynb)
keeps the same 417 primary matches, contact window and receptor
vetoes. Both rules use file order within each priority group.

| Priority for 3HUA | First choice and RMSD | Five indices in order | Within 2 Å | Best of five |
| --- | --- | --- | ---: | ---: |
| Shared donor first | 40 at 0.912 Å | 40, 63, 26, 34, 51 | 3/5 | 0.912 Å |
| Contact in either protein | 26 at 1.729 Å | 26, 34, 40, 51, 56 | 4/5 | 0.912 Å |

Both first choices are within 2 Å. Pooling the contacts moves 40 to
third place and replaces 63 (2.584 Å) with 56 (1.260 Å). Index 26
still has the short carbon contacts described above. For 3HUQ,
both rules keep indices 0–4, recover the first pose at 1.132 Å and
recover four in five. The best of five is 1.048 Å.

How much depends on the order in the file? We gave both rules the
same 5,040 possible orders of the seven qualifying 3HUA poses. With
five places, the recovery counts tie in 3,696 orders. Pooling the
contacts recovers more poses in 1,104 orders and fewer in 240.
These permutations reuse the same seven poses. Only one of the two
crystal controls has a qualifying donor. The [CDK2 comparison](cdk2_pose_inspection.md)
applies the two orders to four further compounds with separate crystal
references.
[Fixed choices and verification](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#shared-donor-priority-results-and-replay--2026-12-26)

All seven 3HUA contacts pass the clash tests in both proteins. Giving
those poses priority therefore preserves the pooled order. The
[comparison with CDK2](cdk2_pose_inspection.md#what-does-the-second-receptor-contribute)
shows why the same step changes the NW1 list.
The [rotation experiment](cdk2_pose_inspection.md#do-both-contacts-need-the-same-donor)
found 72 cases where different donor atoms qualify in the two T4
proteins. They all involve 2-aminobenzimidazole or the
triazolopyrimidine derivative, which lack crystal references here.

For the public entry points behind these studies, see
[receptor hypotheses](../cookbook/prepared_receptor_workflow.md),
[excluded volumes](../cookbook/excluded_volumes.md) and
[prepared pose search](../cookbook/prepared_search_workflow.md).
