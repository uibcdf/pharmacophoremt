# Compare receptor-only elastic nominations and local completion

Registered on 2027-01-01 from `76ca7f0` for
[PharmacophoreMT #226](https://git.uibcdf.org/MolI/pharmacophoremt/issues/226).
Reuse the 24 parent structures and 500 ps windows from the
[receptor-only development test](archive/fkbp_receptor_nomination.md).
Their outcomes are already known. This is a paired development
comparison. The algorithms receive only the isolated parent package.
New trajectories and a separate outcome handoff remain necessary
for independent validation.

## Ten milestones

1. **Reopen the recipe and the inputs.** Verify the original
   parent receipt, previous prediction receipt and run manifest.
   Configure the active environment and record provider revisions,
   atom axes and the seven pocket alignment anchors. Stop on
   an incompatible parent or class map.
2. **Bind the experimental arms.** Retain the frozen static,
   library, position-ranked library and fixed-ring guided arms
   from #225. Add two equal-budget elastic arms. Both share
   eight signed probes at 0.02 nm Cα RMS displacement. Use axes
   0, 2 and 5 in the positive spectrum and their normalized
   all-positive sum, each in both signs. Use a Cα ANM with a
   1.2 nm cutoff and component interpolation onto all atoms.
3. **Define elastic guidance from current geometry.** Compute
   the central finite difference of Tyr tip clearance across
   the first three signed pairs. If incomplete or below
   1e−8 in magnitude, retain the eight probe slots and mark
   further guided draws unavailable. Otherwise normalize the
   gradient. Take four axes `u, u+0.5v, u−0.5v, u+0.5w` with
   `v` a unit cross product with the least aligned Cartesian
   basis vector and `w = u × v`. Sample each unit axis in
   both signs at 0.04 and 0.08 nm Cα RMS. The unguided arm
   uses four Gaussian axes from NumPy seed 226, normalized
   and evaluated with the same signs and amplitudes.
4. **Check structures and track physical motion.** Retain every
   proposal slot and reason for missing geometry. Require the
   previous X–H, heavy-bond and contact gates. Measure the
   aligned Tyr oxygen, O–H direction, blocked Asp carboxylate
   centroid, tip and clearance changes. Check provider node RMS
   and atom order independently. Use at most three admissible
   tips with clearance at least +0.005 nm, ordered by decreasing
   clearance with slot order for ties and 0.025 nm separation.
5. **Compare selective nomination and abstention.** Before
   local completion, nominate at most one structurally
   admissible elastic candidate per arm. Require a clearance
   gain of at least 0.005 nm and an aligned tip displacement
   of at least 0.025 nm. Take the largest resulting clearance
   and use the original slot order for ties. Without a
   qualifying candidate the completion arm abstains.
6. **Attempt matched local completion.** From the nominated
   elastic structure run the same 24 Tyr–Asp torsion trials
   as #225 toward its own tip, letting clearance improve.
   Use the blocked-start Asp identity and retain the original
   parent for the structural comparison. Apply the direct
   arm's +0.005 nm threshold and three-slot diversity rule.
   Rank first by distance to the nominated tip. Track this
   as a separate two-stage budget with no minimization or MD.
7. **Freeze and receive.** Hash all proposals and independent
   geometry receipts before receiving the MD windows in this
   run. Use the same positive and negative cases, 500 ps
   horizon and two consecutive open frames from #225. Score
   the same three distance radii and require the same-frame
   three-donor class for a class match. Report alerts, misses
   and population coverage per protein and replica.
8. **Reproduce the decisions independently.** Reopen source
   structures, verify every retained candidate and reconstruct
   signed bases, clearance ranking, abstention, slot counts
   and all receiver decisions. Retain code tests covering
   degenerate guidance, ineligible proposals and budget ties.
9. **Retain a runnable comparison.** Execute a cookbook with
   the strongest recovery or closest available miss, an
   abstention and a no-opening window. Record checksummed
   parent, proposal and outcome references in shared storage.
10. **Decide on promotion and independent intake.** Require
    a spatial match at 0.05 nm and an improvement over the
    fixed-ring and library comparators at the same slot cap
    to advance a rule. Keep alerts on the 16 no-opening
    windows visible and never treat sensitivity at 0.10 nm
    as the primary endpoint. Record whether fresh mapped
    input is available and the exact intake conditions
    before any independent execution.

## Decisions

| Milestone | Observed result |
| --- | --- |
| 1 | Reopened all 24 isolated parents and their #225 baselines. MolSysMT and ElastNetMT atom maps agree. |
| 2 | Each arm evaluates 576 structures. The eight signed probes per parent are shared. |
| 3 | The signed response is numerically defined in all 24 cases. Each arm completes the matched ± draws. |
| 4 | 86 unguided and 90 clearance-guided structures are admissible. No direct proposal reaches clearance +0.005 nm. |
| 5 | Both arms nominate the same shared probe in one case and abstain in the other 23. |
| 6 | The two local searches recover the same four clear structures and retain the same three tips. |
| 7 | The only new alert occurs in a no-opening window. None of the eight observed openings matches either elastic proposal arm or its local completion at any radius. |
| 8 | Independently reopened 1,008 parent and proposal coordinates and 1,200 future frames. Recovered all locked baseline decisions. |
| 9 | [Result receipt](fkbp_elastic_nomination_results.md), [validation case](../docs/content/validation/fkbp_elastic_nomination.md) and [executed cookbook](../docs/content/cookbook/fkbp_elastic_nomination.ipynb). |
| 10 | The Cartesian rule misses the promotion criterion. A separate finite torsional check preserves all 20 structures' bonds and yields one clear tip. Independent input and execution remain [under #226](pending_proposals/fkbp_elastic_nomination_replication.md#independent-input-qualification). |
