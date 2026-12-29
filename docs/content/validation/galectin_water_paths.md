# Which contacts would a water replacement have to recover?

In structure 2 of the galectin-3 example, a single water accepts a
hydrogen bond from thiolactose and another from Arg186. It also
donates to Glu165. A group replacing this water would have to accept
from Arg186 and donate to Glu165 in the same geometry to recover
both protein contacts. The [offline exercise](../cookbook/galectin_water_paths.ipynb)
shows the shared water and tests how the answer changes across structures.
The [timed follow-up](galectin_contact_series.md) starts a separate
simulation and checks a lost bridge against the saved coordinates.

## Trace the atoms

The source atom indices below start at zero. The hydrogen–acceptor
distances and donor–hydrogen–acceptor angles come from a separate
read of the deposited coordinates.

| Donor | Hydrogen | Acceptor | H–A (Å) | D–H–A (°) |
| --- | ---: | --- | ---: | ---: |
| Thiolactose O7x (2248) | 2274 | Water O (10951) | 1.75 | 172.9 |
| Arg186 NH2 (1191) | 1203 | Water O (10951) | 1.96 | 159.1 |
| Water O (10951) | 10952 | Glu165 OE1 (841) | 1.75 | 160.1 |

The two ligand–protein paths share the first leg. These geometric
requirements alone cannot establish that an extension can reach the
two partners or that removing the water improves binding.

## Count structures and paths separately

All ten structures were assessed in the declared chemical model.
There were no failed structures or time weights.

| Observation | Path occurrences | Structures with at least one |
| --- | ---: | --- |
| One water between ligand and protein | 20 | 8 of 10, indices 2–9 |
| Two waters between ligand and protein | 60 | 9 of 10, indices 1–9 |
| Either order | 80 | 9 of 10, indices 1–9 |
| Both endpoints on the ligand | 22 | Excluded from the protein counts |

Index 0 has five observed ligand features with waters. Its sole
two-water path connects O7x to O9x on the ligand. The prespecified
one-water example at index 0 therefore had **no eligible site**.

### An exploratory site

The [original rule](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b0c484609e182b015a49084573e7bedc1857645b/devguide/pending_proposals/water_bridge_observations.md#structural-test-on-the-deposited-images)
and the [subsequent example](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/a179d0e1b2b4cfae53c87ff4e8b17cd389b6b595/devguide/pending_proposals/water_bridge_observations.md#exploratory-site-after-the-empty-first-structure)
are separate. For the example we used the first structure with a
complete one-water path among indices 0–4. Rank its directed endpoint
patterns by distinct support there, then by increasing ligand and
protein index and donor before acceptor. Take the lowest matching
oxygen index at the anchor. This gives oxygen 10951 at index 2.
Check all 7,164 water oxygens in each supplied structure at that fixed
location. The counts describe this position in the deposited alignment.

| Site radius | Exactly one occupant | Two candidates | O7x donates through the site to OE1 |
| --- | --- | --- | --- |
| 0.10 nm | 2, 6 | None | 2 |
| 0.12 nm | 2, 3, 4, 6 | None | 2, 3 |
| 0.14 nm | 2, 3, 4, 6 | 5 | 2, 3 |

The table entries are structure indices. At 0.12 nm, oxygen 9682
plays the same role in structure 3. At 4 the hydrogen of O7x is
5.03 Å from water oxygen 18322. The bridge fails even though a water
is present. At 6 the terminal contact is to OE2 of the same Glu165.
Counting either oxygen with the same direction adds 6. At 8 the
water donates to both O7x and OE1, changing the ligand role.

The exact pattern is absent throughout 5–9, even when we search
outside the chosen site. This is a useful limit on the example.
Neither the split nor these differences in water identity establish
independent replication or molecular exchange over time.

## Reproduce the molecular analysis

Use the four [original inputs](../cookbook/galectin_water_inputs.md)
from [J. Choutka, galectin-3 simulations, v2](https://zenodo.org/records/20086271)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/water_bridge_observations.md#mapped-galectin-results)
gives hashes, exact commands, versions, limits and archived Ackredit records.
The [prepared model](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/galectin_water_paths.py) uses the AMBER partition,
a MolSysMT peptide template with all hydrogens indexed, the SDF and
neutral three-atom waters. It checks source connectivity, elements,
hydrogen parents, coordinates and boxes. The raw AMBER reader alone
still lacks the required chemical declarations.

For the stored images two Baker–Hubbard legs span less than 0.80 nm
from the ligand. The longest X–H bond is 0.13361 nm or less and each
H–A distance must be below 0.25 nm. The union of complete waters within
0.80 nm of any ligand atom across the ten structures contains 1,262
waters. MolSysMT evaluates the two exact orders separately, requiring
angles above 120°. A second SMARTS check of donor and acceptor roles on
the solutes rejects none of the 80 retained paths. PharmacophoreMT
builds ligand features from the individual observed ligand–water bonds.

[Independent readback](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_galectin_paths.py)
verified the ten ligand stereocenters in each structure. A separate
single-water enumeration recovered the same 20 paths, including
the original hydrogen indices. It also checked all 276 leg occurrences
including those within the ligand. Completeness of the two-water search
has no independent enumeration here.

The [path data](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_water_paths_20261228.json) and
[site geometry](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_site_geometry_20261228.csv) are derived from the cited deposit.
Identical paths were observed for the retained graph with and without
minimum images using the supplied boxes. The original simulations were
combined, imaged, fitted and subsampled. Their original image histories
and time intervals have not been reconstructed.

**Scope.** Structural pilot `galectin_water_paths_20261228`, reviewed
2026-12-28 under [#203](https://git.uibcdf.org/MolI/pharmacophoremt/issues/203).
Liliana M. Moreno-Vargas owns the review. Repeat under a new identity
after a preparation, provider, source, alignment or site change.
No ligand was redesigned or docked. Kinetics, affinity, binding
free energy, screening performance and installed delivery remain open.
