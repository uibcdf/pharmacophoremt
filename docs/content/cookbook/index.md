# Cookbook

These recipes introduce the current native classical workflows. Each recipe
contains a small executable example and explains its inputs and evidence limits.
Most use analytical geometry; the CCD recipe uses traceable ideal coordinates of
real chemical components; the observed EST recipe retains a deposited ligand pose.
These fixtures are not biological benchmarks or
qualified molecular conformer ensembles.

The native classical workflows include delivered 0.4.0 tools and later
development-source additions; each recipe states its version/evidence scope.
For a library task, start with the [chemical-library guide](../user/chemical_libraries.md)
to choose the prepared-input lifecycle and understand current source-operation
coverage before selecting a recipe.
Use the [worked cases](../showcase/index.md) to choose by molecular system
or to find the corresponding validation and benchmark records.

[Does a water bridge survive molecular exchange?](water_bridge_exchange.ipynb)
Follow two explicit waters through nine synthetic structures. Find the
case where one replacement would have to both accept and donate a
hydrogen bond. You can run the example offline.
Then [check the input files for a real solvated complex](galectin_water_inputs.md).
Identify the missing chemical information in a galectin-3 example.
Next, [follow a shared water in galectin-3](galectin_water_paths.ipynb).
Test whether the same contacts survive when a different water occupies
the site. The notebook uses small local files.
Then [follow a bridge through time](galectin_contact_series.ipynb).
Discover how two paths to Arg144 can disappear together while the
ligand keeps its acceptor role.
Use [two hydration maps](galectin_hydration_sites.ipynb) to check
whether that water moved and how to read an unassigned position.
Next, [test an extension of thiolactose](galectin_ligand_extension.ipynb).
Compare retaining the bridge with replacing it by a single acceptor
and inspect what prevents both Arg144 contacts from fitting.
[Test a water replacement in three Hsp90 crystals](hsp90_water_replacement.ipynb).
Check the original bridge, inspect electron density and find the
criterion that rejects both nitrile contacts.
Then [follow a water that stays in concanavalin A](cona_water_retention.ipynb).
See how a different protein alignment can hide a bridge.
[Compare two FKBP51 methyl pairs](fkbp51_methyl_water.ipynb) to
find a short contact even when a feature misses the water center.
[Compare all four systems](hydration_comparison.ipynb) to see when
a sphere and a complete water path give different answers.

For **pharmacophore trajectories**, compare a known process with a real trajectory.

1. [Track a fixed aromatic face](shared_exclusions.ipynb) under shared exclusions.
2. [Count transitions between complete models](pharmacophore_state_trajectory.ipynb) across gaps.
3. [Recover a known slow process](pharmacophore_basins.ipynb) and forecast a shared event.
4. [Follow FKBP12 through three replicas](fkbp12_ensemble.ipynb) and inspect the elastic proposals.
5. [Test what can change the answer](ensemble_decisions.ipynb) from missing transitions to paired screening.
6. [Transfer the directional model to FKBP25](fkbp_transfer.ipynb) and distinguish returns from continuous occupancy.
7. [Choose before revealing the answers](fkbp_applications.ipynb) and plan an independent paired comparison.
8. [Count rapid returns](fkbp_cores.ipynb) and test whether confirming labels creates persistence.
9. [Select an observed core model](fkbp_core_models.ipynb) and check elastic coverage.
10. [Check an independent panel](blind_admission.ipynb) before comparing pose choices.
11. [Compare the present with recent history](fkbp_prediction.ipynb) on identical prediction windows.
12. [Bound the change in pose recoveries](panel_choices.ipynb) before opening any reference.
13. [Follow an observed opening through elastic sampling](fkbp_elastic_opening.ipynb) with matched controls and a relaxed parent.
14. [Compare Tyr rotamers and modes](fkbp_rotamer_comparison.ipynb) on recurring openings.
15. [Separate Tyr, Asp and local placement](fkbp_coupled_motion.ipynb) and check what relaxation does to the open controls.
16. [Calibrate local relaxation](fkbp_local_calibration.ipynb) using both open and blocked controls.
17. [Test which atoms require protection](fkbp_protection_ablation.ipynb) and replay the selected policy on replica controls.
18. [Compare target-guided pocket proposals](fkbp_target_guidance.ipynb) and count both the matching poses and the recovered destinations.
19. [Nominate openings before reading MD](fkbp_receptor_nomination.ipynb) and compare spatial hits, class matches and false alerts.
20. [Compare matched elastic nominations](fkbp_elastic_nomination.ipynb) and check whether local torsions complete an opening.
21. [Benchmark finite torsional modes](fkbp_torsional_study.ipynb) against direct angles and rotamers at the same budget.

Two **flexible receptor** exercises run from a source checkout. You
can also read their saved outputs.

1. [Follow a projected point as the receptor moves](lysozyme_elastic_probes.ipynb).
   Use the 187L elastic paths and MD frames to find a blocker outside
   the site and compare a fixed point with a moving one.
2. [Test the same ligand pose in different cavity conformations](lysozyme_crystal_contrast.ipynb).
   Build three queries from two crystals, trace each rejected pose to
   the protein atoms responsible and check the result after a rigid move.

The next T4 lysozyme series follows one practical decision. Which five
poses should you inspect for each ligand? Read the saved results or
run each notebook with the development installation and its archived inputs.

1. [Build the query and choose five poses](lysozyme_pose_selection.ipynb)
   using an experimental receptor and the phenol from a second structure.
2. [Select diverse poses](lysozyme_pose_diversity.ipynb) and check
   whether they bring you closer to the crystal.
3. [Test a contact with Gln102](lysozyme_gln102.ipynb) by comparing
   distance alone with a directional preference.
4. [Change the position of one oxygen](lysozyme_oe1_position.ipynb)
   and follow the same ligand poses across the two deposited structures.
5. [Trace and rebuild the ligand hydrogen](lysozyme_h11.ipynb)
   to test whether its placement explains a missed pose.
6. [Compare the two receptor exclusion sets](lysozyme_paired_receptors.ipynb)
   to see which poses survive when all observed protein atoms are considered.
7. [Inspect short contacts against the crystal](lysozyme_short_contacts.ipynb)
   to see how a pose with low RMSD can bring two carbons unusually close.
8. [Compare carbon contacts across all 96 placements](lysozyme_carbon_distribution.ipynb)
   to see how often the same issue occurs among matches and in each five-pose list.
9. [Separate ligand shape from placement](lysozyme_shape_and_placement.ipynb)
   by fitting the generated conformers to the crystal ligand and the crystal ligand to the generated poses.
10. [Move the aromatic center without rotating the ligand](lysozyme_ring_centers.ipynb)
    and separate the choice of center from the sampled displacement of each pose.
11. [Turn JZ9 around its ring normal](lysozyme_ring_rotation.ipynb)
    at each fixed center and follow two contacts through a full turn in both proteins.
12. [Compare five choices using both receptors](lysozyme_paired_donors.ipynb)
    and trace which donor, protein and inspection rank account for each recovery.
13. [Test whether shared donors should come first](lysozyme_donor_priority.ipynb)
    when inspecting one pose or five, and check how file order affects the answer.

The [CDK2 validation case](../validation/cdk2_pose_inspection.md)
applies the last comparison to four other compounds and shows how to
distinguish a sampling miss from an exclusion or a ranking decision.

Start with the [qualified installation context](../about/installation.md). Recipes that import
`devtools` use source-checkout fixtures, which are not installed runtime modules.
Use your own prepared inputs in an application, and retain each recipe's declared
provider, preparation and evidence limits. An archived execution does not qualify
every later provider version.

```{toctree}
:maxdepth: 1

reference_ligand
observed_interactions
water_bridge_exchange
galectin_water_inputs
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
fkbp_core_models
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
ionic_interactions
aromatic_interactions
interaction_composition
complex_based_modeler
structure_based_modeler
ccd_interactions
pharmacophore_curation
cached_model_inspection
symmetric_model_comparison
prepared_workflow
prepared_search_workflow
prepared_consensus_workflow
prepared_receptor_workflow
prepared_conformers
prepared_incremental_screening
recoverable_prepared_screening
edited_caffeine_query
saved_work_inspection
saved_inspection_exercise
prepared_run_plan_inspection
aligned_consensus
aligned_cliques
rigid_consensus
ligand_based_modeler
modular_rigid_tools
ranked_seeds
rigid_refinement
prepared_ccd_ligands
observed_est_template
observed_est_hydrogens
observed_receptor_coverage
prepared_eralpha_interface
lysozyme_elastic_probes
lysozyme_crystal_contrast
lysozyme_pose_selection
lysozyme_pose_diversity
lysozyme_gln102
lysozyme_oe1_position
lysozyme_h11
lysozyme_paired_receptors
lysozyme_short_contacts
lysozyme_carbon_distribution
lysozyme_shape_and_placement
lysozyme_ring_centers
lysozyme_ring_rotation
lysozyme_paired_donors
lysozyme_donor_priority
excluded_volumes
retrospective_validation
saved_run_analysis
saved_run_comparison
attribution
viewer_addon
eralpha_input_audit
```

## Choose a workflow

| Task | Recipe and public tools |
| --- | --- |
| Explain a receptor change at fixed positions | [187L clearance](lysozyme_elastic_probes.ipynb) starts from measured distances. [Crystal poses](lysozyme_crystal_contrast.ipynb) uses `Pharmacophore`, `InteractionSite` and `PoseEvaluator`. |
| Build from one prepared reference ligand | [Reference ligand](reference_ligand.md): `get_features()`, `from_ligand()` |
| Build from observed ligand–receptor interactions | [Observed interactions](observed_interactions.md): `from_interactions()` |
| Trace a path through one or two waters | [Water exchange](water_bridge_exchange.ipynb) distinguishes site occupancy, ligand contacts and complete bridges. |
| Identify the contacts a water replacement would need | [Galectin-3](galectin_water_paths.ipynb) traces the simultaneous contacts with Glu165 and Arg186. |
| Distinguish a lost bridge from a change of water | [Time series](galectin_contact_series.ipynb) compares both legs and shows when a distance-only rule fails. |
| Compare a grid and spatial clusters | [Hydration maps](galectin_hydration_sites.ipynb) show why a water can stay near a contact and fall outside every fitted site. |
| Test an acceptor at a water position | [Ligand extension](galectin_ligand_extension.ipynb) checks two simultaneous contacts, alternative waters and steric overlap. |
| Compare a proposed water replacement with a measured pose | [Hsp90 crystals](hsp90_water_replacement.ipynb) test a nitrile against one water site and track the neighboring site. |
| Decide if a shifted water still mediates a contact | [Concanavalin A and two sugars](cona_water_retention.ipynb) separate pocket alignment, water position and shared partners. |
| Test whether a new methyl crowds an original water site | [Two FKBP51 pairs](fkbp51_methyl_water.ipynb) show the effect of site radius, ligand alternatives and chemical recognition. |
| Build charge sites from observed ionic contacts | [Ionic observations](ionic_interactions.md): shared charge recognition, `from_interactions()`, persistence and independent exclusions |
| Build ring or charge sites from pi-pi/cation-pi observations | [Aromatic observations](aromatic_interactions.md): selectable native profiles, orientation controls, explicit participant mapping and method credits |
| Combine independently observed interaction families | [Joint hypotheses](interaction_composition.md): `from_interaction_collection()`, `compose_pharmacophores()`, labeled evidence and explicit participant reuse |
| Exercise joint hypotheses on complete traceable molecular graphs | [CCD interactions](ccd_interactions.md): explicit public MolSysMT placements, both participant roles, retained empty families and independent steric veto |
| Create and evaluate independent hypothesis variants | [Pharmacophore curation](pharmacophore_curation.md): exact cached site selection, copying, extraction and declared radius/sigma/weight/essential edits with original evidence |
| Inspect native geometry and the existing ordered comparison | [Cached model inspection](cached_model_inspection.md): distance matrices, unit-preserving tables and explicit limits of greedy similarity |
| Evaluate an existing placement | [Reference ligand](reference_ligand.md): `PoseEvaluator` |
| Search prepared frames or request an explicitly chosen native hit list | [Prepared conformers](prepared_conformers.md): `RigidPoseSearch`, `ConformerScreening`, `VirtualScreening` |
| Screen prepared files incrementally and export every source-linked outcome | [Incremental prepared screening](prepared_incremental_screening.md): `PreparedInput`, `screen_prepared`, caller-owned JSONL/CSV exports |
| Keep confirmed progress, resume prepared screening and export the full saved view | [Recoverable prepared screening](recoverable_prepared_screening.md): `PreparedScreeningRun`, `build_prepared_run_plan`, independent `ScreeningRunView` |
| Explain a changed fit with the same score | [Tighten a caffeine site and inspect the new aspirin assignment](edited_caffeine_query.md) |
| Browse sources, inspect counts and read selected work details | [Saved-work inspection](saved_work_inspection.md): [complete discovery and inspection](saved_work_inspection.md#discover-a-source-and-inspect-its-work-in-one-snapshot), original labels/counts and public progress/status/detail composition; [source-specific journey](saved_work_inspection.md#inspect-one-source-in-one-python-snapshot) with complete selected counts and bounded display |
| Practice discovery, status/detail inspection and literal-key recovery | [Saved-inspection exercise](saved_inspection_exercise.md): downloadable synthetic fixture, CLI and public API |
| Inspect exact query identity and captured settings before creating a run | [Prepared-run plan inspection](prepared_run_plan_inspection.md): compact `PreparedRunPlan` and detached `describe()` |
| Build consensus in a common prepared coordinate frame | [Aligned ligands](aligned_consensus.md): `from_aligned_ligands()`, `get_aligned_feature_matches()`, `get_consensus_sites()` |
| Discover consensus without a reference anchor and inspect alternative models | [Aligned cliques](aligned_cliques.md): `get_aligned_feature_cliques()`, `get_aligned_consensus_hypotheses()`, `from_aligned_ligand_cliques()` |
| Build alternative consensus models from prepared rigid unaligned ligands | [Rigid unaligned consensus](rigid_consensus.md): `get_rigid_feature_correspondences()`, `from_rigid_ligands()` |
| Use the historical class with an explicit native method | [Ligand-based modeler](ligand_based_modeler.md): `LigandBasedModeler`, `phmt.model(method='ligand-based')`, prepared inputs and full native reports |
| Build through the complex class or default dispatcher | [Complex-based modeler](complex_based_modeler.md): explicit prepared source, ligand selection and named cached native observations |
| Project declared complementary receptor hypotheses | [Structure-based modeler](structure_based_modeler.md): `from_receptor_projections()`, cached native features, explicit projection/orientation choices and optional cached exclusions |
| Compose rigid steps and compare evidence | [Modular rigid tools](modular_rigid_tools.md): `from_feature_inventory()`, `get_rigid_feature_placements()`, `summarize_rigid_consensus()` |
| Prioritize guesses using typed feature neighborhoods | [Ranked rigid seeds](ranked_seeds.md): `get_feature_pair_dissimilarities()`, `rank_rigid_feature_correspondences()` |
| Grow supplied rigid mappings and compare angular policies | [Rigid refinement](rigid_refinement.md): `evaluate_feature_correspondence()`, `refine_rigid_feature_correspondences()` |
| Model prepared real chemical components with traceable source and citations | [Prepared CCD ligands](prepared_ccd_ligands.md): molecular preparation through MolSysMT, public seed/refinement/consensus composition and Ackredit sessions |
| Apply declared chemistry to a deposited ligand while preserving its pose | [Observed EST template](observed_est_template.md): public MolSysMT assessment/application, native reference query and fixed-frame controls |
| Include generated donor-H geometry in an observed ligand workflow | [Observed EST hydrogens](observed_est_hydrogens.md): explicit fixed-state MolSysMT placement, directional evaluation, persistence and modular rigid recovery |
| Inspect receptor coverage before constructing a complex-based hypothesis | [Observed receptor coverage](observed_receptor_coverage.md): public MolSysMT audits, spatial scopes and preserved calculation failures |
| Compose a declared prepared receptor/EST interface with independent controls | [Prepared ERα interface](prepared_eralpha_interface.md): public preparation, observed/reference composition, explicit curation, exclusions and saved readers |
| Build exclusion spheres as an independent modeling step | [Excluded volumes](excluded_volumes.md): `get_excluded_volume_sites()` from cached heavy-atom geometry, composed with positive query sites |
| Rank labeled molecules and inspect calculation failures | [Retrospective validation](retrospective_validation.md): `RetrospectiveValidator` |
| Analyze a complete or interrupted saved run against an explicit labelled cohort | [Saved-run analysis](saved_run_analysis.md): `work_items()`, `summarize_screening_run` |
| Compare two saved runs on the same scored original samples | [Paired saved-run analysis](saved_run_comparison.md): `compare_screening_runs` |
| Keep software/method references and render a final bibliography | [Scientific attribution](attribution.md): `attribution()`, `attribution_report()` and Ackredit |
| Inspect cached spherical pharmacophoric sites | [MolSysViewer addon](viewer_addon.md): installed discovery, explicit-unit rendering and exact owned-tag cleanup |
| Audit the existing ERalpha snapshot before native modeling | [ERalpha input audit](eralpha_input_audit.ipynb): executed source-checkout notebook, with an explicit preparation gate |

MolSysMT supplies molecular conversion, selection, coordinates, declared chemical
states, recognition and molecular transformations. PharmacophoreMT builds
Feature + Shape sites, searches pharmacophoric correspondences and evaluates
the resulting hypotheses. Preparation, hydrogen addition and conformer/state
generation belong to MolSysMT-supported workflows and are explicit input choices.

Lengths and angles have explicit units. Molecular inputs remain unchanged by the
evaluation/search tools. A fit value describes weighted geometric coverage;
`status` additionally accounts for essential sites, exclusions and the configured
threshold. Coverage is not predicted affinity.
