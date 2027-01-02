# Validation and benchmarks

This collection links declared inputs, executable workflows, original measured
results and their limits. The recipes in the [cookbook](../cookbook/index.md)
teach public operations; the cases here explain what the evidence establishes.
Archive checks preserve original results, including empty and failed outcomes.
They do not rerun scientific calculations.

## Evidence available

| Class | Existing evidence | Current boundary |
| --- | --- | --- |
| Analytical controls | [Public cached-carbonyl generation](public_carbonyl_generation.md); [carbonyl acceptor receiving](carbonyl_acceptor_receiving.md); [native TYR dual-donor constraints](tyr_cardinality.md); [receptor contribution comparison](receptor_contribution.md); [receptor hypothesis generation](receptor_hypothesis_pilot.md); [receptor projection sensitivity](receptor_sensitivity.md); [prepared end-to-end workflow](prepared_workflow.md); [ranking and retrospective accounting](https://github.com/uibcdf/pharmacophoremt/blob/main/devguide/archive/ranking_and_retrospective_accounting.md), [pmapper screening-stage controls](pmapper_controls.md), [typed-distance retrieval](retrieval_controls.md), [native feature snapshots](feature_snapshots.md), [snapshot ingestion into retrieval](snapshot_retrieval.md), [six-family numerical controls](typed_retrieval.md), [driver interruption controls](retrieval_checkpoints.md); independent RDKit/oracle comparisons | Known geometry/rankings and declared fixtures, not activity prediction |
| Scientific preparation/workflow controls | [Three-record PubChem3D workflow](pubchem3d_library_pilot.md); [prepared CCD EST/DES case](prepared_ccd.md); [cached ERα receptor controls](prepared_receptor_workflow.md) and [prespecified sensitivity](prepared_receptor_workflow.md#prepared-receptor-sensitivity-extension); [ERα training gates and frozen consensus](esr1_consensus_comparison.md) | Bounded real inputs and source-linked recovery, not a general connector or biological binding acceptance |
| Retrospective screening | [Frozen ERα assay and binary development replay](esr1_activity_pilot.md); [paired frozen-reference/consensus evaluation](esr1_consensus_comparison.md); [validation recipe](../cookbook/retrospective_validation.md) | Paired AUC 0.485/0.553 on 45 common inputs, 19 unscored; descriptive same-assay evidence without chemical-series/predictive qualification |
| Receptor structures and pose recovery | [T4 lysozyme L99A and L99A/M102Q](lysozyme_receptor_poses.md) | Mapped receptor handoff, cavity-dependent clashes and paired recovery against crystal structures. Both arms matched every compound in the small polar primary panel. |
| Analytical water paths | [Does a water bridge survive molecular exchange?](water_bridge_exchange.md) | In eight assessed synthetic structures the site is occupied in seven and connects the partners in five. |
| Solvated complex | [Which contacts would a water replacement have to recover?](galectin_water_paths.md) | Nine of ten supplied galectin-3 structures have a complete one- or two-water path. The illustrated endpoint pattern is absent in the second half. |
| Continuous solvated interval | [Can the ligand keep its role while a bridge breaks?](galectin_contact_series.md) | The Arg144 bridge fails in two consecutive frames. O8x still accepts from another water. |
| Spatial hydration maps | [Does a missing bridge mean the water moved away?](galectin_hydration_sites.md) | The original oxygen stays within 0.45 Å at both sampled failures. Neither map assigns a site to its earlier position. |
| Ligand extension | [Can one acceptor replace the Arg144 water?](galectin_ligand_extension.md) | An amide reaches the target but fails the combined geometry test. A methyl ether leaves space for the original waters. |
| Hsp90α co-crystals | [Can a nitrile take the place of a water?](hsp90_water_replacement.md) | Two nitriles occupy the original site. Both approach Asn51 at an angle that fails a 120° filter. |
| Concanavalin A and two sugars | [Can a water move and still bridge a sugar?](cona_water_retention.md) | Four modified sugars keep the water contact. A positional test depends on the alignment. |
| FKBP51 and two methyl pairs | [Can a methyl push water aside without taking its place?](fkbp51_methyl_water.md) | An added carbon approaches the original oxygen. The position of a nearby water makes the result sensitive to the site radius. |
| Four hydration controls | [Which water labels miss a change?](hydration_comparison.md) | An oxygen inside a sphere can lose its partners. An oxygen outside can keep them. |
| Aromatic targets | [Which face stays clear?](shared_exclusions.md) | Two alternatives share the same seven exclusions in each structure. |
| Discrete trajectories | [Can we replay the graph?](pharmacophore_state_trajectory.md) | Two series share the one-step graph and differ at two steps. |
| Synthetic kinetics | [Can three partitions retain a slow signal?](pharmacophore_basins.md) | All three fine joint partitions resolve a balanced two-pair control. |
| Receptor dynamics | [Does FKBP12 support slow states?](fkbp12_ensemble.md) | Compare protein and pharmacophore forecasts on one untouched replica. |
| Decision controls | [When should we withhold a conclusion?](ensemble_decisions.md) | Inspect missing exchanges, water conflicts, pose opportunities and paired recovery. |
| Transfer within a family | [Can donor directions improve the forecast?](fkbp_transfer.md) | Six trajectories expose the difference between staying and returning. |
| Study planning | [How much evidence can a panel supply?](fkbp_applications.md) | Keep alternatives, lock choices and calculate power under explicit assumptions. |
| State assignment | [Does a longer visit predict a clearer target?](fkbp_cores.md) | Compare raw and confirmed predictions with shuffled observations and core medoids. |
| Search denominators | [Which searches are ready to compare?](blind_admission.md) | Audit preparation and separate empty results from missing measurements on two artificial fixtures. |
| Pharmacophore prediction | [What does the class discard?](fkbp_prediction.md) | Compare geometry, boundary depth and history in two FKBP systems. |
| Guided elastic motion | [Can elastic modes reproduce a Tyr opening?](fkbp_elastic_opening.md) | Track the same donor through matched proposals and relaxation. |
| Side-chain alternatives | [Can a rotamer recreate a recurring opening?](fkbp_rotamer_comparison.md) | Compare donor and blocker motion and keep the observed destinations as positive controls. |
| Coupled pocket motion | [Which motions reproduce an FKBP opening?](fkbp_coupled_motion.md) | Substitute observed torsions in both backgrounds and check local placement and relaxation. |
| Local pocket repair | [Can relaxation keep the open control?](fkbp_local_calibration.md) | Compare fixed selections, measure force convergence and follow peptide seams after repair. |
| Protection transfer | [Which atoms need to stay fixed?](fkbp_protection_ablation.md) | Freeze a minimal policy on R1 and check the reserved R2 and R3 pairs. |
| Guided Tyr–Asp proposals | [Can a disclosed target guide an opening?](fkbp_target_guidance.md) | Compare two library rankings and a guided torsion search under equal budgets. |
| Receptor-only nomination | [Can a starting receptor suggest an opening?](fkbp_receptor_nomination.md) | Freeze suggestions before checking opening and no-opening MD windows. |
| Elastic nomination | [Can a displaced receptor nominate an opening?](fkbp_elastic_nomination.md) | Compare matched elastic budgets and a selective local completion stage. |
| Finite torsional modes | [Do covalent torsions recover a future opening?](fkbp_torsional_study.md) | Match geometry, comparison budgets, spatial tolerances and class receipts. |
| Blind pose choices | [Can either filter rescue a later pose?](panel_choices.md) | Check the rank decisions on 16 real poses before opening outcomes. |
| Receptor flexibility | [How does a receptor model change as the protein moves?](flexible_receptors.md) | On 187L all five centers clear the local exclusions. Two clear the whole protein in the reference, two MD frames and all elastic proposals. |
| Crystal pose contrast | [Which cavity conformation admits the longer tail?](lysozyme_receptor_poses.md#which-crystal-conformation-admits-the-longer-tail) | All six pose tests assign the aromatic ring. Val111 blocks the longer tail in two structures. |
| Fixed poses from BindingMT | [Which saved 181L poses match the aromatic site?](181l_pose_annotations.md) | The first match preserved all 13 first-pose benzene recoveries and made no selection in the other job. |
| Later poses from BindingMT | [Can a pharmacophore recover a later 5X72 pose?](5x72_first_match.md) | Seven recoveries, nine choices outside the cutoff and eight abstentions in 24 searches. |
| Pose inspection on a second target | [Four CDK2 complexes](cdk2_pose_inspection.md), [secondary exclusions](cdk2_pose_inspection.md#what-does-the-second-receptor-contribute) and [donor identity](cdk2_pose_inspection.md#do-both-contacts-need-the-same-donor) | The second clash test accounts for the extra NW1 recovery. Changing donor priority after rotation preserves CDK2 recovery counts. The wider search finds close OLO poses. |
| Placement and inspection budgets | [Turning and shifting 96 CDK2 poses](cdk2_pose_inspection.md#what-changes-with-only-96-placements) | Turning OLO about the ring center produces two close poses. They rank eleventh and seventeenth. Combining both motions gives the most close poses across the panel and the fewest in five choices. |
| Inspection order | [Breaking ties in CDK2 contact groups](cdk2_pose_inspection.md#can-a-different-tie-break-rescue-missed-poses) and [removing contact priority](cdk2_pose_inspection.md#what-if-we-remove-contact-priority) | With contact priority, both tie breaks cover nine of 16 files in five choices. Separation alone covers eight, gaining turned OLO and losing all four CMG files relative to shared priority. |
| Sharing five inspection places | [Six CDK2 contact allocations](cdk2_pose_inspection.md#should-we-reserve-a-place-for-a-pose-without-a-contact) | With shared priority and separation, reserving one place for a pose without a contact raises coverage from nine to ten files. Close poses fall from 18 to 16. |
| Testing the allocation on new compounds | [Twelve more CDK2 complexes](cdk2_inspection_transfer.md) | Reserving the fifth place changes eight lists. Both rules recover the same 11 poses in ten of 48 files. |
| Conformation and placement | [How close could the starting conformers get?](cdk2_inspection_transfer.md#how-close-could-the-starting-conformers-get) | A free fit reaches 2 Å for 43 of 48 conformers. The four searches reach it for 17. |
| Constraints at the free fits | [Testing the disk and both CDK2 proteins](cdk2_inspection_transfer.md#which-free-fits-pass-the-disk-and-protein-checks) | Ten compounds have a close fit passing both primary checks, including all four missed by generation. |
| Parallel ring placement | [Varying the center limit](cdk2_inspection_transfer.md#does-a-wider-center-limit-help-parallel-rings) | The same 33 conformers reach 2 Å with either center limit. A parallel ring rules out 2A6 and N20 even at 4 Å. |
| Tilt and center displacement | [Comparing four searches at 96 placements](cdk2_inspection_transfer.md#does-tilting-the-ring-help-at-96-placements) | Tilting reduces recoveries in five choices from three compounds to zero at 1.5 Å. Both 4 Å searches recover LZ7 and N69. |
| Turning at fixed centers | [Finding a common angle for both proteins](cdk2_inspection_transfer.md#can-a-turn-alone-recover-a-missed-pose) | Of 273 positions that can reach 2 Å, 208 clear both proteins at the minimum and 36 more at another angle. Only 292 reaches the cutoff by turning among the four earlier misses. |
| Turning and moving the ring center | [Testing the existing CDK2 tilts](cdk2_inspection_transfer.md#can-the-sampled-tilts-work-if-we-change-both-the-center-and-the-turn) | Using the crystal, all twelve compounds can reach 2 Å and clear both proteins with a 1.5 Å center limit. N20 needs a different angle at the fitted center. |
| Comparing sites on fixed CDK2 poses | [Does a directed donor improve the five choices?](cdk2_fixed_sites.md) | Contacts first recovered 10 of 17 eligible files with a close pose. The directed rule recovered four. Independent ranks differed near zero. |
| Vertical pilot | [Declared ERα interface](../cookbook/prepared_eralpha_interface.md) and [diagnostic evidence](https://github.com/uibcdf/pharmacophoremt/blob/main/devguide/eralpha_interaction_diagnostics.md) | Environmental hydrogen refinement and biological acceptance remain open |
| Computational benchmarks | [Native retrieval cost calibration](retrieval_costs.md), [Saved-run inspection/export scaling](saved_run_scaling.md), [Cached receptor-generation scaling](cached_generation_scaling.md), [rigid strategy comparison](https://github.com/uibcdf/pharmacophoremt/blob/main/devguide/rigid_strategy_comparison.md), [refinement comparisons](https://github.com/uibcdf/pharmacophoremt/blob/main/devguide/rigid_refinement_workflow.md#expanded-validation-and-measurement-contract) | Scoped analytical workloads with original timing/memory records; cached generation uses one CPU and separate traced-allocation samples |

These classes remain distinct. Returned hypotheses and geometric coverage do
not establish affinity, activity, binding modes or prospective enrichment.
Historical timings from different environments do not isolate an improvement.

```{toctree}
:maxdepth: 1

symmetric_model_comparison

prepared_ccd
rdkit_bounds_comparison
pmapper_controls
retrieval_controls
feature_snapshots
snapshot_retrieval
typed_retrieval
retrieval_checkpoints
retrieval_costs
pharmer_p1
pubchem3d_library_pilot
reused_feature_inventories
prepared_workflow
prepared_search_workflow
prepared_consensus_workflow
prepared_receptor_workflow
receptor_sensitivity
receptor_hypothesis_pilot
receptor_contribution
tyr_cardinality
carbonyl_acceptor_receiving
public_carbonyl_generation
binding_interface_handoff
cached_generation_scaling
saved_run_scaling
esr1_activity_pilot
esr1_consensus_comparison
lysozyme_receptor_poses
flexible_receptors
water_bridge_exchange
galectin_water_paths
galectin_contact_series
galectin_hydration_sites
galectin_ligand_extension
hsp90_water_replacement
cona_water_retention
fkbp51_methyl_water
hydration_comparison
shared_exclusions
pharmacophore_state_trajectory
pharmacophore_basins
fkbp12_ensemble
ensemble_decisions
fkbp_transfer
fkbp_applications
fkbp_cores
blind_admission
fkbp_prediction
fkbp_elastic_opening
fkbp_rotamer_comparison
fkbp_coupled_motion
fkbp_local_calibration
fkbp_protection_ablation
fkbp_target_guidance
fkbp_receptor_nomination
fkbp_elastic_nomination
fkbp_torsional_study
panel_choices
181l_pose_annotations
5x72_first_match
cdk2_pose_inspection
cdk2_inspection_transfer
cdk2_fixed_sites
```

## Contribute a case

The [collection decision and maintenance policy](https://github.com/uibcdf/pharmacophoremt/blob/main/devguide/validation_collection.md)
defines ownership, source locations and execution/review triggers. Start with
the [case template](https://github.com/uibcdf/pharmacophoremt/blob/main/devguide/templates/evidence_case.md)
and an owning issue. Retain immutable input/results, measured failures and
actual references; link existing commands and recipes. Large scientific drivers
and benchmarks run explicitly when their claims need new evidence. The small
archive controls run independently of scientific dependencies.
