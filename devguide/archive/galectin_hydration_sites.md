---
summary: Compare frozen spatial maps with the interrupted Arg144 water bridge.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/204
status: resolved
opened: 2026-12-28
closed: 2026-12-29
verification: measured
area: [modeling, dynamics, validation]
guard: devtools/tests/scientific/test_galectin_hydration_sites.py
normative: devguide/hydration_design_plan.md
blocked_by: []
supersedes: []
---

# Does a bridge interruption leave an empty hydration site?

The [timed control](../archive/water_bridge_observations.md#timed-galectin-result)
found that O19261 still accepts from Arg144 NH1 when donation to
thiolactose O8x fails. The roles of ligand atoms alone miss this loss.
We know the path outcome. This is a retrospective spatial comparison.
The [study plan](../hydration_design_plan.md#measure-sites-and-simultaneous-paths)
keeps independent prediction, ligand changes and energetics separate.

## Protocol before fitting the maps

1. Reuse the original 41 frames of `galectin-203-a`, in source order,
   with their cell, clock and explicit waters. Check the prior hashes.
   Use the starting PDB and its 23 ligand heavy atoms as a fixed
   spatial reference. Choose each oxygen's nearest periodic image
   around the reference ligand centroid before alignment, using each
   original cubic cell. Carry its integer shift to both hydrogens.
   Keep the unwrapped solutes together. Transform all coordinates
   with the [same two protein fits](../archive/water_bridge_observations.md#analysis-and-independent-check).
   Primary alignment uses eight local Cα, sensitivity uses all 138.
   Retain the source axis, image offsets and fit residuals.
2. Quantize aligned coordinates to 0.000001 nm for this comparison.
   In frames 0–20 take all oxygens within 0.45 nm of any reference
   ligand heavy atom. Do not read hydrogen-bond labels to fit the
   maps. Order points by frame, then source oxygen index. Freeze all
   centers before evaluating frames 21–40. Keep the latter separate
   from support used to define centers. This is one correlated segment.
3. **Density peaks.** Histogram the fitting positions on a cubic grid
   with the reference ligand centroid at a cell center. Use 0.05 nm
   spacing and repeat at 0.075 nm. Half-open bins give an exact edge
   to the higher bin. Smooth counts with an isotropic Gaussian of
   standard deviation 0.06 nm, truncated at four standard deviations,
   with zero exterior. Consider positive 26-neighbor maxima including
   ties. Order by decreasing smoothed count then increasing x, y, z.
4. **Spatial clusters.** Use MolSysMT complete linkage on Euclidean
   distances, with maximum diameter 0.20 nm and a second run at
   0.24 nm. Use each medoid, order by decreasing cluster size then
   source order. Use MolSysMT's earliest-member ties for merging
   and medoids. Stop beyond 1,500 input positions per fit.
5. **Common rule.** Retain candidates in the pocket with at least
   five distinct fitting frames within 0.12 nm. In the declared order
   skip candidates closer than 0.20 nm to an already retained center.
   Record support and RMS distance over those supporting positions.
   Do not pick a winning map by the Arg144 result. Repeat assignment
   at radii 0.10, 0.12 (primary) and 0.14 nm without moving centers.
   Length thresholds include equality unless stated otherwise.
6. **Assignment.** Consider every oxygen, including those outside
   the fitting region. Keep all radius hits. No hits means empty.
   Multiple waters at one center or one water within several centers
   makes the affected sites ambiguous. Exclude these site observations
   from both positive and negative counts. Keep unassigned pocket
   oxygens identifiable. Never carry assignments over a missing frame.
   Report occupied, empty, ambiguous and unassigned counts for each
   map. Count a site at most once per frame for each bridge order or
   their union. Use the [indexed paths](../evidence/galectin_contact_series_20261228.json)
   from #203 after assignment. Track a path through a site when one
   of its mediators is the unique occupant. A two-water path may
   touch two sites. Do not sum across sites to count paths.
7. **Event.** Freeze the unique site containing O19261 at 2.45 ps,
   if one exists. Follow that site through 2.50, 2.55 and 2.60 ps.
   Report absent or ambiguous anchors explicitly. Distinguish empty,
   same occupant, other occupant and ambiguous observations. Include
   an independent local check of displacement from the 2.45 ps
   oxygen position and every oxygen within 0.12 nm of that position.
   This event-centered sphere is descriptive. It cannot supply a
   missing fitted center. Also retain the Trp181 alternative.

## Acceptance and ownership

Require agreement of both length policies and verify the map assignment
against an independent DCD read, imaging and fitting procedure. Check
positions within 0.00001 nm and report any disagreements in membership.
Test a whole-water image shift, missing coverage, overlapping assignments
and an occupant exchange. Publish both frozen maps, the portable
positions and an executable comparison even if the event has no
supported site. Do not infer residence, stable sites or displacement
benefit from this case.

MolSysMT owns general molecular analysis. Reuse its periodic, fitting
and clustering operations. [MolSysMT #816](https://git.uibcdf.org/MolI/molsysmt/issues/816)
requests a supported spatial assignment recipe alongside chemical
water identity. For [PHMT #204](https://git.uibcdf.org/MolI/pharmacophoremt/issues/204)
the histogram and comparison are specific to this galectin case.
There is no public API change. LMMV owns review of this temporary
comparison by 2027-03-31 or at provider delivery, whichever comes
first. Replace matching steps once the provider reproduces assignments
and ambiguity on the controls. Preserve measured revisions.

## Measured comparison

Measurement `galectin_hydration_sites_20261228` on 2026-12-28,
reviewed on 2026-12-29. The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6c11f42846ae2070423c1221a222074123e97f24/devguide/pending_proposals/galectin_hydration_sites.md#protocol-before-fitting-the-maps)
precedes the computation. The [case](../../docs/content/validation/galectin_hydration_sites.md) and
[executed notebook](../../docs/content/cookbook/galectin_hydration_sites.ipynb) explain the two maps.
The [guard](../../devtools/tests/scientific/test_galectin_hydration_sites.py) rebuilds all centers and fit
statistics from the first 21 frames of the portable projection.
It also checks incomplete coverage, the cutoff, competing centers,
multiple occupancy, exchange, the raw interrupted path and support
without counting a shared leg twice.

The primary fit gives 362 pocket oxygen observations at indices
0–20 and 436 at 21–40. The full Cα fit gives 356 and 412. Each
map below used the same input within a fit. The column for waters
outside all sites counts **pocket** observations in the later
20 frames at 1.0, 1.2 and 1.4 Å respectively. Empty, occupied and
ambiguous count **site** observations there at the primary 1.2 Å.
A water outside the pocket may still occupy a boundary site. The
two denominators are different.

| Fit | Method and parameter (Å) | Centers | Outside at the three radii | Empty | Occupied | Ambiguous |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Local | Grid 0.50 | 22 | 367 / 330 / 282 | 307 | 133 | 0 |
| Local | Grid 0.75 | 21 | 392 / 351 / 305 | 314 | 106 | 0 |
| Local | Cluster 2.0 | 25 | 337 / 287 / 245 | 314 | 186 | 0 |
| Local | Cluster 2.4 | 24 | 327 / 281 / 236 | 281 | 199 | 0 |
| All | Grid 0.50 | 21 | 311 / 257 / 223 | 252 | 168 | 0 |
| All | Grid 0.75 | 22 | 322 / 273 / 233 | 264 | 176 | 0 |
| All | Cluster 2.0 | 24 | 282 / 229 / 199 | 264 | 216 | 0 |
| All | Cluster 2.4 | 24 | 293 / 236 / 203 | 268 | 210 | 2 |

**Arg144.** O19261 lay outside every fitted site at index 29 in
all 24 comparisons. Its closest center across maps was 1.916 Å
away. The primary local maps missed it by distances of 2.19 and
2.25 Å to the nearest center. There is no assigned site to follow.
Even the 1.4 Å radius gave no anchor. Do not code this as an empty
site or as an absent water. Zero single-water paths in the later
site support of the primary maps coexists with 18 later observations
of the directed NH1 path in the full trace.

**Separate position check.** Only fitting indices 19 and 20 placed
any oxygen within 1.2 Å of the later local event position. Only 20
did under the full fit. The minimum support was five. In the event
sphere at each index from 29 through 32, both fits found exactly
O19261. Maximum displacement from index 29 at the two failed samples
was 0.441 Å or less. This is compatible with the same nearby water
losing a hydrogen bond. It does not identify the cause of that change
or exclude exchange between frames.

**Trp181.** At index 30 the two-water path reaches O8x via O8929
and O8926. The latter occupied local grid site 1 and cluster site 4
under the primary settings. The other mediator was outside both.
At index 26 grid site 1 was empty while cluster site 4 contained
O8926. Later bridge support through these sites was 9/20 and 10/20,
respectively, or 9/17 and 10/18 among occupied observations. The
counts cover any ligand–protein bridge through the site. At radius
1.4 Å four grid and eight cluster site observations became ambiguous
in the same local comparison. A reduction in the number of unassigned
waters is insufficient to choose a better map.

This resolves [#204](https://git.uibcdf.org/MolI/pharmacophoremt/issues/204) for this case.
Keep raw directed paths, including unassigned mediators, when
[comparing ligand alternatives](../hydration_design_plan.md#translate-a-network-into-testable-alternatives).
The comparison does not establish transferability, equilibrium
populations, kinetic states or an energetic preference.

## Evidence and replay

The [driver](../../devtools/galectin_hydration_sites.py) uses the [original sources](water_bridge_observations.md#galectin-inputs)
and [continuous clock](water_bridge_observations.md#timed-galectin-result).
Source data are from [J. Choutka, v2](https://zenodo.org/records/20086271)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
No new MD or chemical assignment was performed. The 41 source boxes
and the full trajectory check use 7,164 waters per frame. Translating
every water by one box length changed image shifts by exactly one and
preserved reconstructed positions within 10⁻¹⁰ nm. The whole complex
was fitted together. The prior pose residuals agreed to 10⁻⁷ nm.
The activation of the original geometric paths remains governed by
#203. These maps do not redefine a hydrogen bond.

The [second reader](../../devtools/verify_galectin_sites.py) used MDAnalysis 2.11.0
and the DCD with its original PDB, minimum images and a separate
SciPy rotation fit. It confirmed clock alignment, every image shift,
pocket counts, the event neighborhood and all 11,316 local and
11,193 full-fit site observations across the radii, including
conflicts. The largest absolute coordinate differences in the
portable data were below 6.43 × 10⁻⁷ nm. This checks assignments
given frozen centers. Rebuilding the centers in the regression
test reuses the fitting implementation. The independent checks do
not establish map optimality. Both policies gave byte-identical
positions, images, sites and independent reports.

The [maps](../evidence/galectin_hydration_sites_20261228.json) have
SHA-256 `8dbab39309c37f5a6ad3b93e354ced1ccd81d2ca2f0aa955ad92d68d679865aa`.
The [portable positions](../evidence/galectin_water_positions_20261228.npz)
have SHA-256 `33c4397f8f249f105e4c14cdcaa6ef05ca3ee8abcd62e440dd2ab0cc6ba59130`.
In `points.npz`, `ligand_nm` contains the reference heavy atoms.
Each row of `local` and `all` holds frame index, source oxygen,
aligned x, y and z as integers in 10⁻⁶ nm, then three integer image
offsets. Retain all points within 0.60 nm of a ligand heavy atom,
which covers every center plus the largest radius. Also include the
descriptive check sphere and the three tracked waters. No such
subset limits the original assignment. In `sites.json`, each map
contains center coordinates in nm, fit support, spread in nm and
assignments for all three radii in nm. The grid and cluster parameter
suffixes are also in nm. Site indices start at zero within a map.
A source oxygen identifies a unique occupant, -1 means empty, and
null refers to the conflicts list. For unassigned pocket identities
use the complete pocket positions minus all sphere hits.

The [shared data root](../validation_collection.md#shared-validation-data-on-ixtlilton)
contains `phmt-galectin-sites-20261228.6wviYTXk/` with 12 files verified
against `SHA256SUMS` of SHA-256
`f9ba5cb6beb3bbe8d9a288907453ae77363d792dc7d8157d6dee361102b2ed80`.
Both `nm` and `angstrom` retain the two portable files,
`independent.json`, the full image offsets in `images.npz` and
`run.json` with versions and the actual Ackredit payload.
`offsets[i,j]` multiplies the original cell of frame i for water
oxygen 2275 + 3j and both of its hydrogens. The manifest covers
`source.sha256` with producer files over `6c11f42`, tests and lesson.

Use the [same isolated provider snapshot](water_bridge_observations.md#source-and-provider-checks)
at [d02ab624](https://git.uibcdf.org/MolI/molsysmt/src/commit/d02ab62439887324cf07e7f36104a3471e9318c2), including the recorded native
module. We used the editable PHMT checkout, Python 3.14.10 in
`MolI_dev@3.14`, OpenMM 8.6.1, SciPy 1.18.1, NumPy 2.5.5,
PyUnitWizard 0.29.5+5.g4b68ca4 and Ackredit 0.12.2+6.g7b4814d.
The [execution limits and tests](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#galectin-hydration-maps--2026-12-29)
apply to these steps. With the provider source on `PYTHONPATH` and
the matching compiled module, run the following from the checkout.

```bash
base=/fast_data_2/MolI/pharmacophoremt/local_data
inputs="$base/phmt-galectin-inputs-20261228.RYN6154E"
trajectory="$base/phmt-galectin-interval-20261228.BmIZ8Tl4"
review="$base/phmt-galectin-sites-20261228.6wviYTXk"
for folder in "$inputs" "$trajectory" "$review"; do
    (cd "$folder" && sha256sum SHA256SUMS && sha256sum -c SHA256SUMS)
done
sha256sum -c "$review/source.sha256"
scratch=$(mktemp -d)
for unit in nm angstrom; do
    python -B -m devtools.galectin_hydration_sites --inputs "$inputs/input" \
        --sample "$trajectory/sample" --output "$scratch/$unit" --unit "$unit"
    python -B -m devtools.verify_galectin_sites --inputs "$inputs/input" \
        --sample "$trajectory/sample" --run "$scratch/$unit"
    for file in sites.json points.npz images.npz independent.json; do
        cmp "$review/$unit/$file" "$scratch/$unit/$file"
    done
done
```

Changes in the provider, trajectory, alignment, radius or map
definition need a new run identity. Preserve the negative anchor
result if another map later assigns this water.
