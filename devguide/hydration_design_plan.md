# From water bridges to ligand design

Research plan of 2026-12-28. [PharmacophoreMT #203](https://git.uibcdf.org/MolI/pharmacophoremt/issues/203)
covers observation through the first independently checked solvated
complex with a timed trace. The [analytical control](../docs/content/validation/water_bridge_exchange.md),
[galectin-3 structural pilot](../docs/content/validation/galectin_water_paths.md),
[continuous interval](../docs/content/validation/galectin_contact_series.md)
and [hydration map comparison](../docs/content/validation/galectin_hydration_sites.md)
are complete. The [three crystal comparisons](#delivery-sequence)
test separate structural hypotheses. Prospective design, kinetic
and affinity studies remain proposals.

**Can a chemically accessible extension of a bound ligand reproduce the
contacts that exchanging waters make with the protein?** Keep the parent
ligand as a reference. Deliver a map of the observed networks, the
alternative roles that a modification would have to satisfy and the
specific observations that could refute each alternative.

## Precedents and scope

[Water Pharmacophore](https://pubmed.ncbi.nlm.nih.gov/29991756/) and
[PyRod](https://arxiv.org/abs/1904.01903) derive pharmacophoric information
from water environments sampled by molecular dynamics (MD).
[WatFinder](https://pmc.ncbi.nlm.nih.gov/articles/PMC11349191/) analyzes
water interactions and bridges, including trajectories. Here we start
with a particular bound ligand, trace its paths through exchanging
waters and test alternatives at the same scaffold. We make no priority claim.

The [flexible receptor study](flexible_receptor_plan.md#parallel-study-of-observed-interactions)
under [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194) can
supply receptor conformations for geometric checks. A protein projection
such as the 187L pilot loses the water observations. Elastic displacements
alone supply neither hydration statistics nor elapsed time.

## Admit a solvated complex

1. **Freeze a source and a reference before analysis.** Choose a trace
   with redistribution or documented retrieval rights, explicit water
   hydrogens, a polar ligand of known connectivity and at least one
   inspectable bridge and an interruption or exchange. Preserve source
   checksums, preprocessing, chemical states, water and force-field
   models, sampling conditions, time step, saved stride, units and boxes.
   Document alternate locations, ions, cofactors and protonation choices.
   Keep incompatible chemical states in separate analyses.
2. **Preserve the atom and time maps.** Bind protein and ligand atoms
   to source identities including chain, residue, hydrogen and ligand
   symmetry. Store each replica, continuous segment, time, frame index
   and analyzed structure index. Record equilibration cuts, bias,
   exclusions, missing atoms, gaps and failures. Separate bound, unbound
   and unresolved intervals under a prespecified pose criterion.
   Analyze apo and different ligand simulations separately.
3. **Check geometry before pooling.** Reconstruct molecules and the
   binding site with consistent periodic images. Verify each path in
   its original box. Carry image offsets and apply one local receptor
   fit to the whole complex, including waters and direction vectors.
   Inspect fit residuals and repeat with a second stable selection.
   Check a boundary-crossing path against an equivalent unwrapped copy.
4. **Hold out observations.** Reserve whole replicas or contiguous
   intervals separated from fitting data. On a short held-out excerpt
   have an independent reader check a positive and a lost or exchanged
   path from the coordinates, including hydrogens, angles and images.
   Publish the atom-level comparison and resolve disagreements before
   scaling. A single excerpt establishes traceability only.

## Measure sites and simultaneous paths

Define sites from **all** pocket water oxygens on the fitting subset
before filtering for hydrogen bonds. Compare a fixed grid density peak
with a spatial cluster in aligned coordinates. Save the region, centers,
support, spread, assignment rule and sensitivity to fit, resolution and
radius. Freeze the map before assigning held-out frames. Retain unassigned
waters and flag overlapping or multiply occupied sites for review.
A water identity tracks molecular exchange. A site label tracks a region.

Use MolSysMT for chemistry, periodic geometry, direct contacts and indexed
water paths at [order one](https://git.uibcdf.org/MolI/molsysmt/issues/246)
and [order two](https://git.uibcdf.org/MolI/molsysmt/issues/247). Query
each order separately. Record hydrogen-bond definition, thresholds and
provider revision. Keep the graph of directed donor–hydrogen–acceptor
triples per frame. Follow paths from ligand to protein while preserving
the chemical direction of each leg. Reject paths assembled across
frames. Keep protein-only links as context. Preserve shared edges,
branches, direct contacts and alternative partners.

For every observation retain the original atom path and its equivalent
pattern with site labels in place of water identities. Link each to the
aligned coordinates, time and coverage record. Distinguish replacement
of a molecule at a site, rotation without exchange, partner changes,
loss of the bridge with the site occupied and an empty site.

For equally spaced bound frames with complete assessment of site S and
both orders let E be the eligible set, O the subset occupied at S, and
B₁ and B₂ the subsets with a complete ligand–protein path through S at
each order. Report counts, coverage and exclusions alongside

- occupancy |O| / |E|,
- bridge support |B₁ ∪ B₂| / |E| and support by exact order,
- conditional support |B₁ ∪ B₂| / |O| and simultaneous role frequencies.

Count a frame once in each applicable set. Empty denominators are
undefined. Show coverage for each order and the common domain. A missing
or ambiguous assignment stays unknown. Report unresolved paths even if
other paths are recoverable. Use explicit exposure weights for irregular
sampling or restrict the analysis to comparable segments. Do not span gaps.

Measure continuous episodes for a molecular identity and for a site
pattern separately. Censor at segment boundaries, test the effect of
stride and declare any tolerated interruptions. Use replica estimates
and contiguous blocks longer than the observed correlation time for
uncertainty. With poor mixing or too few blocks report descriptive counts
and seek independent sampling. Check sensitivity to the water model,
protonation, alignment, site assignment and hydrogen-bond convention.

## Translate a network into testable alternatives

Keep the observed ligand pharmacophore, hydrated paths and proposed
extensions separately addressable. The observed ligand donor stays on
the ligand. For an extension, read the cut through the contact network.

| Contact to be recovered | Requirement on the proposed group |
| --- | --- |
| Water donated to a protein acceptor | Donate toward that acceptor. |
| A protein donor donated to water | Accept along that donor's observed hydrogen direction. |
| Both held together | Satisfy both in one conformer and chemical state, or record the lost contact. |
| Only the proximal water of a pair is displaced | Recover its contact to the retained distal water and check the rest of that path. |
| Both waters are displaced | Recover the terminal protein contact. The first oxygen can be far from it. |

For each mapped scaffold attachment and sampled pocket state compare

1. **Retain** the bridge and protect the water volume, including a parent
   reference with no modification.
2. **Replace** the selected waters and seek direct ligand–protein
   contacts while preserving essential contacts of the parent.
3. **Reorganize** the network, including a shorter bridge, alternate
   endpoint or shifted site. Specify which original contacts can be lost.
4. **Abstain** when data, sampling or allowed chemistry cannot distinguish
   the alternatives. Record why a candidate was rejected or left untested.

Store the attachment atom, exit direction, allowed chemical states,
protein partners, water sites kept or removed, supporting frames,
required and optional contacts, forbidden volumes and counterexamples.
Fit positional and angular distributions within each joint pattern.
Use the observed oxygen cloud as a search region. Derive a feasible
feature center and direction from the new group's own bond geometry.
Check the actual scaffold, available valence, reach, torsions, steric
clearance, unsatisfied polar groups and loss of parent interactions.
Never average mutually exclusive patterns into a single requirement.

PharmacophoreMT owns the interpretation and geometric evaluation of
supplied poses. Keep molecular operations in MolSysMT, pose generation
and docking in BindingMT and thermodynamic estimates in a separately
validated workflow. Introduce a reusable interface only after the real
example establishes the inputs, output trace and failure cases.

## Test each prediction separately

- **Structural test.** Freeze proposed contacts from a parent complex
  before examining a matched analogue. Compare against parent retention,
  the nearest occupied oxygen and a volume-matched control lacking the
  proposed role. Check aligned pose, direct contact, water retained,
  shifted or displaced, and reorganized contacts independently. Missing
  density alone leaves displacement unresolved. Candidate historical
  controls include [observed displacement](https://pubmed.ncbi.nlm.nih.gov/9922139/)
  and [a water retained despite the design intent](https://pmc.ncbi.nlm.nih.gov/articles/PMC2626182/).
  Review source structures, conditions and rights before admission.
- **Dynamic test.** Resample parent and analogue with explicit solvent
  and independent initial hydration. Measure recovery of the target
  contacts, occupancy of each site and changes elsewhere in the network.
  Check reversibility of wetting and drying. A trapped initial water
  state leaves the result unresolved.
- **Binding test.** Report matched experimental affinity differences
  under comparable conditions or independently qualified relative binding
  free energies with uncertainties. Include ligand solvation, bound and
  solution legs, strain and coupled solvent rearrangements. A favorable
  contact can coexist with worse binding. [Water thermodynamics](https://doi.org/10.1002/jmr.2810)
  requires evidence beyond occupancy or residence.
- **Decision.** Report every admitted pair, failed preparation and
  unresolved prediction. Hold out complete chemical series for comparisons
  of hit rate or ranking at equal budgets. Separate structural accuracy,
  network recovery and affinity. Drop any claimed gain that disappears
  against simpler controls or under the prespecified sensitivity checks.

## Connection to pharmacophore states

For the same bound MD intervals, compare a ligand-contact projection
against one augmented with directed site patterns. Keep water atom IDs
as provenance only. Use the [pharmacophore MSM plan](pharmacophore_msm_plan.md)
under [#202](https://git.uibcdf.org/MolI/pharmacophoremt/issues/202)
for state assignment, lag diagnostics, replica boundaries and uncertainty.
Ask whether hydration improves held-out prediction of a future contact
or pose change beyond present contacts, geometry and site occupancy.
Choose the outcome independently of the clustering labels. Keep suggested
extensions outside the observed series. A site can be useful for design
even when the kinetic model fails.

## Delivery sequence

1. [Synthetic cookbook](../docs/content/cookbook/water_bridge_exchange.ipynb)
   and [measured control](archive/water_bridge_observations.md)
   completed on 2026-12-28. These structures have no kinetic meaning.
   The [galectin-3 input review](archive/water_bridge_observations.md#galectin-inputs)
   verifies solvent and ligand records. The [mapped example](../docs/content/cookbook/galectin_water_paths.ipynb)
   recovers simultaneous Glu165 and Arg186 contacts. Its first
   anchor failed and the exploratory pattern did not recur in the
   second half. Keep both the exact oxygen identity and a separately
   declared carboxylate-level comparison in the next study.
   The combined REST2 series lacks a continuous time axis.
2. [Continuous observation control](archive/water_bridge_observations.md#timed-galectin-result)
   completed on 2026-12-28. The [worked example](../docs/content/cookbook/galectin_contact_series.ipynb)
   follows an independently checked loss and return of an Arg144
   bridge. At 2.45 and 2.50 ps the ligand role and source-index
   lists agree while the observed network changes. Keep both views
   in state comparisons. The two Arg144 paths share a ligand leg.
   Treat its loss as one shared failure. The earlier O7x patterns
   through one water to Glu165 and Arg186 were absent in this run.
   The first deliverable under [#203](https://git.uibcdf.org/MolI/pharmacophoremt/issues/203)
   establishes observation traceability. The continuous case has
   no density-based site assignment or kinetic interpretation.
3. [Spatial comparison #204](archive/galectin_hydration_sites.md#measured-comparison)
   completed on 2026-12-29. The [worked example](../docs/content/cookbook/galectin_hydration_sites.ipynb)
   fits density peaks and complete-linkage medoids from all pocket
   water oxygens at indices 0–20. All 24 assignments leave water
   19261 outside the frozen map at 2.45 ps. The oxygen is still nearby
   at the two interruptions. Both primary maps locate water 8926 on
   the alternative Trp181 path at 2.50 ps, but they disagree on site
   occupancy at 2.30 ps. Keep the original paths and explicit unknown
   site labels alongside site counts. Never infer a vacant site from
   an unassigned mediator. The current segment is known. Reserve
   independent data for predictive tests.
4. [Fixed-scaffold comparison](archive/galectin_ligand_extension.md#measured-comparison)
   under [#206](https://git.uibcdf.org/MolI/pharmacophoremt/issues/206) uses a parent, a methyl ether, an
   amide, an isobutyl ether and two numerical controls. At 2.45 ps,
   three nearby amide oxygens pass both Arg144 donor tests, each
   in a separate conformation. All three clash. Two methyl rotations
   keep the original network geometrically possible. The [lesson](../docs/content/cookbook/galectin_ligand_extension.ipynb)
   compares ten parent-positive frames with two interruptions and
   exposes the one amide that passes only at relaxed thresholds.
   Preserve the Trp181 route as a constraint. Keep Glu165 and
   Arg186 from the earlier structures separate from this interval.
   [MolSysMT #821](https://git.uibcdf.org/MolI/molsysmt/issues/821) tracks relative steric distances.
5. [Hsp90α crystal comparison](archive/hsp90_water_replacement.md#measured-comparison)
   under [#207](https://git.uibcdf.org/MolI/pharmacophoremt/issues/207) reproduces the reported site
   replacement in a measured series. The [exercise](../docs/content/cookbook/hsp90_water_replacement.ipynb)
   compares the two 4FCP pockets with 4FCQ and 4FCR. Position,
   proximity to Asn51 and the neighboring water agree. The
   proposed directional criterion fails. Keep eligibility,
   observed heavy-atom geometry and inferred proton roles as
   separate fields. Several substituents and one ring atom
   change. This comparison cannot isolate the nitrile's benefit.
6. [Concanavalin A](archive/cona_water_retention.md#measured-comparison)
   under [#208](https://git.uibcdf.org/MolI/pharmacophoremt/issues/208) reproduces the retention reported by
   [Kadirvelraj et al.](https://doi.org/10.1021/ja8039663).
   The [exercise](../docs/content/cookbook/cona_water_retention.ipynb)
   compares 1CVN and 3D4K. All four derivative waters still reach
   the ligand and the same three groups at 3.5 Å. At 1.2 Å the site
   test finds the water in 16/16 local and 8/16 whole-protein fits.
   Store a site match, a complete path through one water, and direct
   contacts separately. Keep both terminal atom names for Arg228
   and record the group criterion. A missed site can coexist
   with a complete bridge.
7. The [FKBP51 comparison](archive/fkbp51_methyl_water.md#measured-comparison)
   under [#209](https://git.uibcdf.org/MolI/pharmacophoremt/issues/209) checks the
   [reported methyl effect](https://doi.org/10.1039/D1SC04638A).
   The [lesson](../docs/content/cookbook/fkbp51_methyl_water.ipynb) uses
   7APQ and 7APW as the cleaner chemical pair. Account for the
   minority ligand conflict. The added methyl approaches the
   original oxygen within 2.53 Å. The next water lies outside
   1.2 Å but inside 1.6 Å. The water path to Gln85 changes.
   7APT and 7APS keep the mapped stereochemistry but have an
   additional CCD bond-order change. Keep both copies, including
   the neighboring chain's waters. Record a short carbon contact
   separately from hydrophobic recognition. [MolSysMT #822](https://git.uibcdf.org/MolI/molsysmt/issues/822)
   discusses a separate opt-in profile.
8. The [four-system comparison](archive/hydration_comparison.md#measured-comparison)
   counts missed paths and apparent retentions separately.
   [Run it offline](../docs/content/cookbook/hydration_comparison.ipynb).
   Keep the original partner and water identities for interpretation.
   Learned-map assignment, geometry and chemical replacement remain
   separate. A shared public API needs validation beyond these cases.
9. The [six starting inventories](pending_proposals/fkbp51_starting_waters.md)
   retain the minority ligand position as a conflict and isolate
   one water per alternative. The [24 local sets](pending_proposals/fkbp51_starting_waters.md#local-coordinates--2026-12-31)
   enumerate nearby alternatives. Next resolve the remaining choices
   and ligand parameters for 7APQ A and 7APW, then qualify solvent
   preparation and repeat sampling. The original path starts at
   water. Keep galectin for the direct ligand bridge question.
   For every new case record prior knowledge, rights, registration,
   negative controls and missing data. Keep the later pose comparison
   with [BindingMT #129](https://git.uibcdf.org/MolI/bindingmt/issues/129) distinct from observing a
   bound analogue. Pursue the separate MD, affinity and kinetic
   studies only with their own data and controls.
