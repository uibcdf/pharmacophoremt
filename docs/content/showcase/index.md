# Worked cases

Choose a case by the input you have and the result you want to inspect.
Each entry links a recipe, an evidence record or both. The
[validation collection](../validation/index.md) has the complete evidence
index, and the [cookbook](../cookbook/index.md) has the task-specific recipes.

## Start with a model or prepared ligands

| Inputs | What was exercised | Where to start |
| --- | --- | --- |
| Bundled two-site model and a small Pharmer query | Native save and reload, enabled imported points and the fields retained during interchange | [Bundled query](../user/index.md#try-the-bundled-query) · [Format interchange](../user/pharmer_interoperability.md) · [Spherical-query check](../validation/pharmer_p1.md) |
| Deterministic prepared ligand poses and supplied conformers | Query construction, curation, native persistence, rigid recovery, negative geometry and search-budget accounting | [Construction to screening](../cookbook/prepared_workflow.md) · [Prepared search](../cookbook/prepared_search_workflow.md) · [Search evidence](../validation/prepared_search_workflow.md) |
| CCD ideal estradiol (EST) and diethylstilbestrol (DES) | Traceable chemical preparation, rigid placement and cross-ligand consensus with atom maps | [Prepared CCD ligands](../cookbook/prepared_ccd_ligands.md) · [Consensus recipe](../cookbook/prepared_consensus_workflow.md) · [CCD evidence](../validation/prepared_ccd.md) · [Consensus evidence](../validation/prepared_consensus_workflow.md) |
| Prepared PubChem3D acetaminophen, aspirin and caffeine | Feature capture and reuse, screening with a caffeine query, saved rankings, recovery and independent pose inspection in MolSysViewer | [Library screening](../user/chemical_libraries.md) · [Viewer exercise](../cookbook/viewer_addon.md#practice-with-a-prepared-pubchem3d-run-folder) · [Three-record pilot](../validation/pubchem3d_library_pilot.md) |

## Work with a receptor or assay

| System | What was exercised | Case |
| --- | --- | --- |
| Human CDK2 with four donor-bearing ligands | Compare the first pose and the first five using two receptors. Trace missed crystal poses to sampling, exclusions or ordering. | [CDK2 pose inspection](../validation/cdk2_pose_inspection.md) |
| ERα with deposited estradiol (1QKU) | Explicit preparation, observed interactions, receptor projections, excluded volumes, model curation and displaced-pose controls | [Prepared ERα interface](../cookbook/prepared_eralpha_interface.md) · [Receptor and contact evidence](../validation/prepared_receptor_workflow.md) · [Receptor contribution](../validation/receptor_contribution.md) |
| Tox21 ERα signaling, PubChem AID 743075 | Reference ligand and frozen consensus evaluated on common scored inputs, with ties and missing inputs visible | [Ligand-reference pilot](../validation/esr1_activity_pilot.md) · [Paired reference and consensus](../validation/esr1_consensus_comparison.md) |
| Two waters and three synthetic fragments | Follow a change of water identity and recover the roles required at the protein end of a bridge. | [Water exchange](../cookbook/water_bridge_exchange.ipynb) · [Analytical counts](../validation/water_bridge_exchange.md) |
| Galectin-3 and thiolactose | Inspect a shared water and see which contact changes when a neighboring oxygen takes over. | [Check inputs](../cookbook/galectin_water_inputs.md) · [Follow the paths](../cookbook/galectin_water_paths.ipynb) · [Structural evidence](../validation/galectin_water_paths.md) |
| Galectin-3 in short molecular dynamics | Find the first loss of a bridge and the alternative partner of the same ligand oxygen. | [Time series](../cookbook/galectin_contact_series.ipynb) · [Measured geometry](../validation/galectin_contact_series.md) |
| Galectin-3 hydration sites | Track the water oxygen independently of a bridge and compare the coverage of two maps. | [Grid and clusters](../cookbook/galectin_hydration_sites.ipynb) · [Site assignments](../validation/galectin_hydration_sites.md) |
| Thiolactose with three different extensions | Test whether a single oxygen can replace a water shared by both Arg144 donors while preserving the path to Trp181. | [Build the query](../cookbook/galectin_ligand_extension.ipynb) · [Controls and results](../validation/galectin_ligand_extension.md) |
| Hsp90α and three ligands | Follow a water bridge from a purine to two nitrile analogues. Examine the density and test whether the same protein contact survives. | [Run the comparison](../cookbook/hsp90_water_replacement.ipynb) · [Crystal evidence](../validation/hsp90_water_replacement.md) |
| Concanavalin A and two sugars | See the water bridge in the modified complex even when a search around the original site misses it. | [Change the alignment](../cookbook/cona_water_retention.ipynb) · [Water contacts](../validation/cona_water_retention.md) |
| Methyl groups in FKBP51 | Check whether a single carbon crowds a water position even when a centered hydrophobic feature misses it. | [Transfer the waters](../cookbook/fkbp51_methyl_water.ipynb) · [Compare two pairs](../validation/fkbp51_methyl_water.md) |
| Four hydration controls | Compare a positional label and the original contacts in three crystal comparisons and a galectin trajectory. | [Count disagreements](../cookbook/hydration_comparison.ipynb) · [Interpret the controls](../validation/hydration_comparison.md) |
| Two faces of an aromatic ring | Follow one target when a blocker moves. | [Generate both faces](../cookbook/shared_exclusions.ipynb) · [Check clearance](../validation/shared_exclusions.md) |
| Native pharmacophores through time | Reconstruct transitions across incomplete observations. | [Count windows](../cookbook/pharmacophore_state_trajectory.ipynb) · [Verify the graph](../validation/pharmacophore_state_trajectory.md) |
| Known kinetic basins | Compare partitions on the same future event. | [Recover the split](../cookbook/pharmacophore_basins.ipynb) · [Check the forecasts](../validation/pharmacophore_basins.md) |
| FKBP12 dynamics | Look for a lag where a Markov description holds. | [Read the three replicas](../cookbook/fkbp12_ensemble.ipynb) · [Inspect the elastic proposals](../validation/fkbp12_ensemble.md) |
| Paired controls | Decide what a negative result can rule out. | [Compare the cases](../cookbook/ensemble_decisions.ipynb) · [Review their limits](../validation/ensemble_decisions.md) |
| FKBP family transfer | Count exits even if a trajectory returns. | [Compare the proteins](../cookbook/fkbp_transfer.ipynb) · [Read the forecasts](../validation/fkbp_transfer.md) |
| Blind choices | Separate a selection from the outcomes used to judge it. | [Try the mock panel](../cookbook/fkbp_applications.ipynb) · [Review the assumptions](../validation/fkbp_applications.md) |
| FKBP12 and FKBP25 core visits | Test for false persistence and compare observed members with elastic proposals. | [Examine the returns](../cookbook/fkbp_cores.ipynb) · [Select a model](../cookbook/fkbp_core_models.ipynb) · [Inspect the evidence](../validation/fkbp_cores.md) |
| Registered six-entry comparison | Track a search from admission to measurement. | [Count the outcomes](../cookbook/blind_admission.ipynb) · [Review the limits](../validation/blind_admission.md) |
| Forecast a Tyr target | Test for memory at fixed present geometry. | [Compare predictions](../cookbook/fkbp_prediction.ipynb) · [Read the two-protein result](../validation/fkbp_prediction.md) |
| Guided elastic motion | Follow a Tyr82 opening, with matched directions and a parent control. | [Inspect the endpoints](../cookbook/fkbp_elastic_opening.ipynb) · [Read the experiment](../validation/fkbp_elastic_opening.md) |
| Recurring FKBP openings | Track clear points and their agreement with MD after rotating Tyr. | [Run the comparison](../cookbook/fkbp_rotamer_comparison.ipynb) · [Review the evidence](../validation/fkbp_rotamer_comparison.md) |
| Coupled FKBP motions | Intervene on Tyr and Asp in the open and blocked pockets. | [Inspect the controls](../cookbook/fkbp_coupled_motion.ipynb) · [Review the result](../validation/fkbp_coupled_motion.md) |
| Local pocket repair | Compare protected and unprotected minimization with paired controls. | [Calibrate the geometry](../cookbook/fkbp_local_calibration.ipynb) · [Read the measured cases](../validation/fkbp_local_calibration.md) |
| Protection transfer | Remove donor, blocker and alignment pins before testing a locked choice on other replicas. | [Replay the choice](../cookbook/fkbp_protection_ablation.ipynb) · [Inspect the reserve](../validation/fkbp_protection_ablation.md) |
| Target-guided Tyr–Asp motion | Reorder a rotamer library and probe new coupled torsion proposals for the same destination. | [Compare the budgets](../cookbook/fkbp_target_guidance.ipynb) · [Read the validation](../validation/fkbp_target_guidance.md) |
| Receptor-only nomination | Freeze suggested Tyr tips before receiving the future windows and count both spatial and class matches. | [Replay the windows](../cookbook/fkbp_receptor_nomination.ipynb) · [Read the validation](../validation/fkbp_receptor_nomination.md) |
| Elastic receptor nomination | Compare atomistic reconstruction under equal budgets and examine when the elastic arms abstain. | [Replay the proposals](../cookbook/fkbp_elastic_nomination.ipynb) · [Read the validation](../validation/fkbp_elastic_nomination.md) |
| Finite torsional modes | Verify covalent geometry and compare limited-angle proposal bases against the same MD windows. | [Reopen the comparison](../cookbook/fkbp_torsional_study.ipynb) · [Read the validation](../validation/fkbp_torsional_study.md) |
| Nine returned searches | Bound gains and losses before opening the answers. | [Inspect choices](../cookbook/panel_choices.ipynb) · [Review the actual panel](../validation/panel_choices.md) |
| Flexible T4 lysozyme L99A | Follow points on 187L elastic paths and locate the Val111 clashes for a fixed n-hexylbenzene pose. | [Elastic probes](../cookbook/lysozyme_elastic_probes.ipynb) · [Crystal poses](../cookbook/lysozyme_crystal_contrast.ipynb) · [Whole-protein checks](../validation/flexible_receptors.md) |
| T4 lysozyme L99A, starting from benzene-bound 181L | Mapped BindingMT handoff, native exclusions and paired static and ensemble evaluation. Crystal structures also probe cavity-state and ligand-pose recovery. | [Lysozyme receptor and pose studies](../validation/lysozyme_receptor_poses.md) |
| Inspect saved poses from BindingMT | Check the receptor occurrence and ligand map, then explain matches and a rejected para-xylene pose without moving any atoms. | [Nine mapped 181L poses](../validation/181l_pose_annotations.md) |
| Polar T4 lysozyme variant L99A/M102Q | Screen five compounds with a phenol query. Choose poses for inspection and test the effects of receptor coordinates, donor geometry and steric exclusions. | [Initial selection](../cookbook/lysozyme_pose_selection.ipynb) · [Pose diversity](../cookbook/lysozyme_pose_diversity.ipynb) · [Gln102](../cookbook/lysozyme_gln102.ipynb) · [Oxygen position](../cookbook/lysozyme_oe1_position.ipynb) · [Ligand hydrogen](../cookbook/lysozyme_h11.ipynb) · [Paired receptors](../cookbook/lysozyme_paired_receptors.ipynb) · [Five choices using both receptors](../cookbook/lysozyme_paired_donors.ipynb) · [Shared donor priority](../cookbook/lysozyme_donor_priority.ipynb) |
| Tetrahydroindole in T4 lysozyme L99A/M102Q | Inspect short carbon contacts across 96 placements. Test ligand shape, orientation and the choice of aromatic center. | [Crystal contacts](../cookbook/lysozyme_short_contacts.ipynb) · [Contact distributions](../cookbook/lysozyme_carbon_distribution.ipynb) · [Shape and placement](../cookbook/lysozyme_shape_and_placement.ipynb) · [Ring centers](../cookbook/lysozyme_ring_centers.ipynb) · [Ring rotation](../cookbook/lysozyme_ring_rotation.ipynb) · [Polar-cavity pilot](../validation/lysozyme_receptor_poses.md#polar-cavity-pilot) |
| Analytical receptor features and ligand contacts | Donor and acceptor directions, charged and aromatic contacts, required assignments, atom participation and exclusion sensitivity | [Receptor hypotheses](../cookbook/prepared_receptor_workflow.md) · [Projection sensitivity](../validation/receptor_sensitivity.md) · [Tyrosine control](../validation/tyr_cardinality.md) · [Carbonyl control](../validation/carbonyl_acceptor_receiving.md) |

The ERα assay case is retrospective. Use the observed ERα interface to
follow receptor preparation and model construction, or the prepared
PubChem3D example to follow a small library through saved result inspection.
The lysozyme cases document geometric recovery and the outcomes for the
reported assays.

## Compare methods or costs

| Workload | What was measured | Case |
| --- | --- | --- |
| Typed feature distances and feature snapshots | Candidate recall and agreement with native evaluation, cache/retrieval costs and restart behavior | [Distance retrieval](../validation/retrieval_controls.md) · [Snapshot retrieval](../validation/snapshot_retrieval.md) · [Six-family checks](../validation/typed_retrieval.md) · [Retrieval costs](../validation/retrieval_costs.md) · [Interruption controls](../validation/retrieval_checkpoints.md) |
| Repeated queries and saved runs | Feature reuse across queries, cached receptor-generation costs and saved-run inspection and export scaling | [Feature reuse](../validation/reused_feature_inventories.md) · [Cached generation](../validation/cached_generation_scaling.md) · [Saved-run scaling](../validation/saved_run_scaling.md) |
| Matched query and geometry controls | Spherical query interchange, pmapper filtering, RDKit Pharm3D distance bounds and comparison of symmetric models | [Pharmer case](../validation/pharmer_p1.md) · [pmapper controls](../validation/pmapper_controls.md) · [RDKit comparison](../validation/rdkit_bounds_comparison.md) · [Model comparison](../validation/symmetric_model_comparison.md) |

Consult each case for its executable entry point, original inputs and
recorded environment. The [contributor validation guide](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/testing_and_validation.md)
describes the source tests and benchmark checks that support these cases.
