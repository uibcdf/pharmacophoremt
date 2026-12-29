---
summary: Compare frozen spatial maps with the interrupted Arg144 water bridge.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/204
status: active
opened: 2026-12-28
closed:
verification: asserted
area: [modeling, dynamics, validation]
guard:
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
