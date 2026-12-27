# Testing and scientific validation

Reviewed 2026-11-06 for onboarding. The [capability inventory](capability_inventory.md)
identifies implemented APIs; the [validation collection](validation_collection.md)
governs evidence. Historical results retain their producer and environment.
Passing software controls does not establish experimental predictive accuracy.

The [worked cases](../docs/content/showcase/index.md) connect molecular
inputs to recipes and original evidence. For an applied pilot, start from
the case with the closest preparation and evaluation requirements and
record its expected output before choosing which source controls to run.
The [T4 lysozyme exercise](receptor_ensemble_screening.md#five-pose-results-and-replay--2026-12-11)
connects a predeclared five-pose inspection budget to an executed
notebook, independent checks and an offline replay.
The [diversity comparison](receptor_ensemble_screening.md#diversity-results-and-replay--2026-12-11)
reuses those decisions to separate coverage of the accepted structures
from recovery of a crystal pose. It also checks how hydrogen removal
can change the allowed atom correspondences.
The [Gln102 contact exercise](receptor_ensemble_screening.md#gln102-results-and-replay--2026-12-11)
checks a specified local acceptor and prepared ligand donors. It reports
the sensitivity of five-pose selection to a directional requirement.
The [paired OE1 comparison](receptor_ensemble_screening.md#oe1-position-results-and-replay--2026-12-11)
then varies one receptor coordinate while holding all screening
decisions fixed. Its checker reconstructs the alignment independently.
The [H11 exercise](receptor_ensemble_screening.md#h11-results-and-replay--2026-12-11)
then checks the original ligand hydrogen by fitting only the heavy
atoms and compares two modeled hydrogen placements at the same
chemical state.
The [paired exclusion check](receptor_ensemble_screening.md#paired-exclusion-results-and-replay--2026-12-11)
rebuilds the exclusion sets separately, verifies the original ledger
and compares every clash against the entire observed protein.
The [3HUA contact check](receptor_ensemble_screening.md#short-contact-results-and-replay--2026-12-12)
compares the same atom pairs and the nearest neighbours across ligand
placements. It verifies the chemical component mapping, both protein
alternate labels and the effect of changing the alignment atoms.
The [carbon distributions](receptor_ensemble_screening.md#carbon-distribution-results-and-replay--2026-12-12)
place those examples among all 96 original tetrahydroindole placements
per screening protein. The check reproduces vetoes involving any
heavy atom, identifies the closest carbon pairs and keeps each
five-pose list in its original order.
The [shape and placement comparison](receptor_ensemble_screening.md#shape-and-placement-results-and-replay--2026-12-14)
exchanges the crystal and generated ligand geometries. The verifier
fits the crystal ligand directly to all 96 original placements, using
both the nine heavy atoms and the five aromatic ring atoms, and checks
the contacts against the original protein deposits.
The [ring center comparison](receptor_ensemble_screening.md#ring-center-results-and-replay--2026-12-14)
recovers the sampled displacements and tests two reference centers
with and without those displacements. The checker reproduces the
distances by translating the protein in the opposite direction.
The [ring rotation comparison](receptor_ensemble_screening.md#ring-rotation-results-and-replay--2026-12-26)
keeps both centers fixed in separate scans. The independent check
reconstructs the two controls from the deposits and rotates the
proteins backwards. It checks every nearest carbon pair, NAG–OE1
distance and joint angle range, including the one crossing 0°.
The [paired donor comparison](receptor_ensemble_screening.md#paired-donor-results-and-replay--2026-12-26)
fixes the original 1LGU matches as the common inspection pool. It
checks the saved choices before reading crystal errors. A separate
verifier reconstructs the proteins, donor sets, exclusions and ranks,
then recomputes symmetry-aware RMSDs without fitting the ligands.
The [shared donor priority control](receptor_ensemble_screening.md#shared-donor-priority-results-and-replay--2026-12-26)
isolates the ordering step at budgets one and five. It checks sensitivity
to file order by enumeration and verifies the counts independently by
grouping orders that start with the same set of indices.

The [CDK2 control](receptor_ensemble_screening.md#cdk2-results-and-replay--2026-12-26)
fixes the panel before placement and both orders before measuring
recovery. The independent verifier reads the original atom tables,
fits Cα atoms, recomputes all 768 receptor decisions and enumerates
the graph correspondences for 384 heavy-atom RMSDs. Run the
[focused tests](../devtools/tests/scientific/test_cdk2_pose_inspection.py)
for vetoes, inclusive cutoffs, tie order, empty pools and the digest
guard. The molecular replay requires the shared data bundle.

The [secondary acceptance replay](receptor_ensemble_screening.md#secondary-acceptance-results-and-replay--2026-12-26)
checks all 27 full orders, 54 prefixes and 36 scored prefixes on the
two panels. The [local controls](../devtools/tests/scientific/test_secondary_acceptance.py)
include all 5,040 permutations of the seven-row example, secondary
vetoes, different donors, incomplete panels, altered orders and
the 2 Å threshold under a picometer application policy.

The [donor identity replay](receptor_ensemble_screening.md#donor-identity-results-and-replay--2026-12-26)
checks 6,840 paired orders and reconstructs every disjoint contact
from coordinates. The [six local controls](../devtools/tests/scientific/test_donor_identity.py)
exercise the order split under all 5,040 permutations, empty pools,
the difference between order and membership, contact and recovery
boundaries, rotation in alternate units and the selection digest.

The [fixed-budget replay](receptor_ensemble_screening.md#fixed-budget-results-and-replay--2026-12-26)
reconstructs turns and shifts for all 1,536 CDK2 poses and checks
3,072 receptor decisions, 64 orders and 128 inspection prefixes.
The [local controls](../devtools/tests/scientific/test_cdk2_placement.py)
cover the angular schedule, transformations in alternate units,
ring assignment, common primary pool and rejection of altered plans
and prefixes before reference access.

The [contact tie replay](receptor_ensemble_screening.md#contact-tie-results-and-replay--2026-12-26)
rechecks the placement archive, computes heavy-atom distances directly
and constructs the best and worst orders allowed within each priority
group. The [six offline tests](../devtools/tests/scientific/test_cdk2_ties.py)
cover exact ties, secondary vetoes, alternate units, empty groups,
short lists, substitutions with equal counts and altered inputs.
They compare achievable count and rank bounds with explicit permutations.

The [contact priority replay](receptor_ensemble_screening.md#contact-priority-results-and-replay--2026-12-26)
checks that stable grouping of each ungrouped order recovers the
earlier lists in full. It verifies 96 orders, 192 prefixes and 128
paired comparisons. The [six offline tests](../devtools/tests/scientific/test_cdk2_contact_priority.py)
exercise exact and near ties in alternate units, empty and short
lists, changes in coverage, substitutions at equal counts, altered
order tails, overlapping groups and selection checks before readback.

The [contact split replay](receptor_ensemble_screening.md#contact-split-results-and-replay--2026-12-26)
reconstructs 384 lists by enumerating feasible allocations and
checks all 64 contact-first baselines. The [six offline controls](../devtools/tests/scientific/test_cdk2_contact_splits.py)
exercise every pair of group sizes from zero through seven,
transfers in both directions, order preservation, repeated indices,
the inclusive cutoff in alternate units, coverage changes and
selection or reference mismatches.

The [second CDK2 panel](receptor_ensemble_screening.md#second-cdk2-panel-results-and-replay--2026-12-26)
checks all 48 paired choices and 4,608 pose errors against the molecular
files. The [driver controls](../devtools/tests/scientific/test_cdk2_transfer.py)
exercise intake, the nitrile bond, a donorless ligand, vetoes, short
lists, units, ties and rejection of changed selections. The [table
checks](../devtools/tests/scientific/test_cdk2_transfer_tables.py)
use the standard library to reconcile the two CSVs against the twelve
accepted compounds without loading a molecular file.

The [conformer diagnostic](receptor_ensemble_screening.md#cdk2-conformer-results-and-replay--2026-12-26)
checks all 5,760 assignments, 224 mapping fits and 4,608 placement
errors. Its [six local controls](../devtools/tests/scientific/test_cdk2_conformers.py)
cover reflection, equivalent atoms, conformer order, alternative
units, bounds, the inclusive cutoff, incomplete input and a
changed manifest.

The [disk and protein replay](receptor_ensemble_screening.md#cdk2-disk-and-protein-at-the-free-fits--2026-12-26)
reconstructs all fits from the deposits, enumerates the 524 ring
geometries and checks both nearest pairs per position. The
[six local tests](../devtools/tests/scientific/test_cdk2_fit_constraints.py)
cover non-self-inverse mappings, hydrogen motion, alternative units,
disk geometry, independent vetoes, cutoff equality and input integrity.

The [parallel ring replay](receptor_ensemble_screening.md#cdk2-parallel-ring-limits--2026-12-26)
checks the angular minima independently using four quarter turns
and compares the lower bounds against all 4,608 original poses.
The [eight controls](../devtools/tests/scientific/test_cdk2_parallel.py)
cover shifts, both directions, an optimum between angles, ring
choice, archived bounds, protein clearance and input identity.
The [two offline tests](../devtools/tests/scientific/test_cdk2_constraint_tables.py)
join the conformer, free fit, ring and parallel tables without
requiring the shared archives.

The [tilt replay](receptor_ensemble_screening.md#cdk2-tilt-at-96-placements--2026-12-26)
reconstructs all 4,608 placements and both screens, then checks
every order, RMSD and translation bound. The [placement tests](../devtools/tests/scientific/test_cdk2_tilt.py)
cover the cone, transformations, short lists and digests. The
[translation tests](../devtools/tests/scientific/test_cdk2_tilt_centers.py)
cover projection, graph symmetry, paired inputs and the separate
attributions. The [five table tests](../devtools/tests/scientific/test_cdk2_tilt_tables.py)
check the unchanged arm, eligibility, ranks, gains and losses,
translation limits and reported counts without the shared files.

The [turn replay](receptor_ensemble_screening.md#cdk2-turns-at-frozen-centers--2026-12-27)
uses projected correlations to check 21,504 mapping minima.
The [eight controls](../devtools/tests/scientific/test_cdk2_turns.py)
cover mapping changes, tilted axes, zero turns, constant errors,
cutoffs, non-default units, selected indices and archive integrity.
The [five clearance controls](../devtools/tests/scientific/test_cdk2_turn_clearance.py)
cover a narrow angular interval, a tangency, inconsistent
clearances, full witness checks and source pairing. The
[five table checks](../devtools/tests/scientific/test_cdk2_turn_tables.py)
reconcile the two motions, every close minimum and all alternate
outcomes with the frozen tables using only the standard library.

The [combined replay](receptor_ensemble_screening.md#cdk2-combined-motions--2026-12-27)
checks every grid resolution, mapped error, selected position,
assignment and nearest pair at all 4,608 starting indices. It
solves the angular inequalities separately at 258 fitted centers.
The [six placement controls](../devtools/tests/scientific/test_cdk2_combined.py)
cover coupled motion, rotation-dependent offsets, refinement,
a symmetry change, bounds and source pairing. The [clearance
tests](../devtools/tests/scientific/test_cdk2_turn_clearance.py)
also cover absolute indices in the full panel, immutable inputs
and the separate result digest. The [seven offline tests](../devtools/tests/scientific/test_cdk2_combined_tables.py)
reconcile the five new tables with both single-motion controls,
the full set of vetoes and the union of passing positions.

## Select the verification scope

| Scope | Evidence | Starting point |
| --- | --- | --- |
| Reporting/archive integrity | Issue records, indexes and original bytes | Commands below; [reporting protocol](reporting_protocol.md) |
| Selected source controls | Exercised code and actual provider combination | Tests linked from the capability inventory |
| Complete source qualification | Applicable complete suite on supported environments | [CI workflow](../.github/workflows/CI.yaml), #9/#23 |
| Installed/public delivery | Exact distributed file and dependency closure | [Release readiness](release_0_5_0_readiness.md), #10/#23/#95 |
| Scientific study | Declared inputs, labels, comparisons and uncertainty | Owning protocol and original evidence |

For documentation/report changes, run from the repository root:

```bash
python -B devtools/devguide_index.py --check
python -B -m unittest discover -s tests -p test_reporting_protocol.py
python -B -m unittest discover -s tests -p test_evidence_archive.py
git diff --check
```

After changing a queued report, first regenerate indexes with
`python -B devtools/devguide_index.py`. Archive checks do not execute science or
certify its conclusions. For Sphinx builds, follow the
[documentation contributor guide](../docs/README.md); notebook execution is off.

In a qualified Python 3.14 development environment, a focused selection is:

```bash
python -m pytest --receptor=llm tests/test_validation_metrics.py tests/test_retrospective.py
```

Select other tests by changed code, inputs and provider boundaries. Check actual
import origins and the matching dependency context first. The
[environment guide](../devtools/conda-envs/README.md) distinguishes ordinary,
controlled-source and public-provider routes. A justified optional-provider skip
does not satisfy its designated installed gate.

The complete source command is `python -m pytest --receptor=llm`; it requires
the complete selected dependency route and sufficient resources. Follow root
shared-workstation instructions: serial heavy phases, one allowed CPU/backend
thread, bounded memory and low priority. Select an available CPU on the new
machine and verify enforcement; do not copy CPU19 from an old receipt. Interrupted
or resource-limited attempts remain incomplete. Retain recovery under #9 rather
than increasing limits or presenting selected controls as a full-suite pass.

## Software and numerical controls

Use independent expected values and relevant positive, negative, degenerate and
failure cases. Existing modules are starting points, not a list of missing code:

| Boundary | Preserve | Starting controls |
| --- | --- | --- |
| Ligand consensus | Explicit native method, prepared inputs, distinct support, budgets and empty/failed distinction | [Ligand facade](../tests/test_ligand_based_facade.py), [rigid consensus](../tests/test_rigid_consensus.py) |
| Receptor projections | Complementary kinds, direction/frame/unit custody, exclusions and provider ownership | [Projections](../tests/test_receptor_projections.py), [aromatic-N receiving](public_cached_aromatic_n_generation.md) |
| Complex facade | Explicit cached observations/selection, same-source/frame coverage and failures | [Complex facade](../tests/test_complex_based_facade.py), [ERalpha interface](../tests/test_eralpha_interface.py) |
| Screening/ranking | Known geometric answers, valid zero/negative results, ties, budgets and failed-input accounting | [Pose evaluation](../tests/test_pose_evaluation.py), [rigid search](../tests/test_rigid_search.py), [virtual screening](../tests/test_virtual_screening.py) |
| Persistence | Declared field/schema fidelity and unsupported cases | [Native schema](native_schema.md), [fidelity matrix](persistence_fidelity.md) |
| Retrospective reporting | Original/evaluable counts, labels/scores, settings and failures | [Result contract](retrospective_result_contracts.md), [metric controls](../tests/test_validation_metrics.py) |

Test translation/rotation covariance of sites and invariance of relevant
distances, angles, matching and scores. Check equivalent physical units at
declared boundaries. Tolerances belong to the operation and quantity; one global
coordinate/angle tolerance cannot qualify every serializer or method. MolSysMT
owns molecular transforms and inspection; PHMT owns pharmacophore interpretation.

Assert independently known answers for analytical controls. Do not require every
real active to outrank every weak compound or update baselines merely to obtain
a green test. Changed scientific answers require investigation and an owning
issue. Format availability does not establish lossless support for every shape,
constraint, provenance field or molecular reference.

## Current scientific evaluation APIs

Actual exports are `validation.enrichment_factor`, `roc_auc`, `bedroc`,
`RetrospectiveValidator` and `LeaveOneOutValidator`; see the
[module exports](../pharmacophoremt/validation/__init__.py) and capability inventory.
Earlier `compute_*`, `validate_loo` and `load_benchmark` names in this document
were implementation sketches, not supported API instructions.

Scores rank higher first and must be finite; binary labels are explicit study
inputs. Native EF uses `ceil(fraction * N)` with shared credit at boundary ties.
AUC gives half credit to tied active/weak pairs. AUC/BEDROC return NaN when the
required class comparison is undefined. Declare score direction, fractions,
BEDROC alpha and ties before evaluation. The
[metric implementation](../pharmacophoremt/validation/metrics.py) and its controls
own exact definitions and edge cases.

LOO rebuilds from prepared inputs, requires an explicit evaluator factory and
selects the first native hypothesis. Its recall measures self-consistency; it
does not alone demonstrate generalization or supply a negative comparison.
Conformers, states and observations from one ligand are not independent examples.
Declare grouping and model selection before predictive claims.

For each study, qualify original assay methods, label/censoring semantics,
provenance/rights, molecular/series overlap, preparation assumptions, comparisons,
finite budgets and uncertainty. Keep tuning separate from evaluation. Report
original/evaluated denominators, valid negative scores and unscored failures;
failed calculations are not inactivity. Identity/scaffold/state work belongs to
MolSysMT.

No universal LOO-recall, EF or AUC cutoff defines a scientifically valid study or
successful library. Compare with a declared baseline and quantify uncertainty;
retain negative/inconclusive results. Property-matched decoys are not automatically
experimentally inactive, and a fixed active:decoy ratio is not a universal design.
Select comparators for the scientific question and explain the resulting limits.

## Current studies and future work

The [ERalpha review](receptor_validation_evidence_review.md) separates geometric/
preparation controls, the earlier cellular ligand-reference cohort and unqualified
binding sources under #66. The [first-study protocol](receptor_study1_admission_protocol.md)
and [BRD4 admission record](pending_proposals/qualify_brd4_second_receptor_study.md)
retain distinct gates. Both full studies under #103 are unfinished; follow the
[checkpoint](checkpoint.md). Existing ERalpha, DHFR and thrombin files/notebooks
are not an automatically admitted active/decoy benchmark collection.

Use the [case template](templates/evidence_case.md), retaining original inputs,
executable code, measured results, source/native identities and actual attribution.
Reading an archive differs from reexecuting science on new providers. Larger
workflows are opt-in and preserve failed/partial attempts.

Dynamics/MSM, specialized covalent/peptide/water methods and AI validation remain
future work. They will need their own questions, numerical controls and study
protocols when implemented; present receptor/software controls do not qualify them.
