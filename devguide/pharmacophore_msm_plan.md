# Markov state models in pharmacophore space

Research plan of 2026-12-27. [PharmacophoreMT #202](https://git.uibcdf.org/MolI/pharmacophoremt/issues/202)
owns the first reproducible trajectory and graph. Later steps are
research proposals. No molecular basin, validated Markov state model
(MSM) or screening benefit is established here.

**Do the interaction opportunities in a binding site form metastable
states? Does selecting pharmacophores from those states improve screening?**
Begin with molecular dynamics (MD) of a receptor without ligand. A
separate study can ask the same kinetic question about observed
interactions in a complex.
The [hydration study](hydration_design_plan.md#connection-to-pharmacophore-states)
compares the same bound intervals with and without directed water paths.
Exclude water identities and proposed ligand changes from the state labels.

The [2026-12-31 molecular experiment](archive/fkbp12_ensemble.md)
recovers the whole partition and transition counts without protein
coordinates after projection. It stops at the empirical network.
The elapsed times in ATLAS permit a kinetic test. The predecessor,
exit and lag checks fail. Reserve fresh data for the next test.

The [directional follow-up](archive/fkbp_transfer.md) finds many
interrupted visits among intervals with equal endpoints.
[The core experiment](archive/fkbp_cores.md) measures boundary
distances and time resolution. The two-sample rule creates long
apparent residence on permuted and independent observations and
raises both prediction errors. Keep all six trajectories as
development evidence.

The [prediction comparison](fkbp_prediction_sequence.md#decisions)
holds evaluation times fixed and compares the class, closest face,
continuous geometry and recent history. No candidate clears both
protein tests at 100 ps. The small history effect in FKBP25 includes
a reduction in squared mean error. Its magnitude is sensitive to
the calibration replica. Keep the raw class rate as a reference,
and retain the [block and reversal results](archive/fkbp_prediction.md).

**Next independent test.** Obtain separately initialized replicas
for the same preparation with explicit atom correspondence. Register
the fixed projection and a primary event, then report the training
and test event frequencies and paired changes by trajectory. Freeze
the existing classifier and a raw frequency comparator before
opening endpoints. A change of species, pocket or chemical state
tests transfer separately. Replication of a single event score
would still leave conditional independence, lag stability, observed
basins and screening benefit to be tested on their own.

## Which space defines the states?

For a fixed preparation and binding site, let `X(t)` be the molecular
coordinates at time `t`. Project each frame independently to a complete
pharmacophore observation `H(t)`, possibly a set of whole hypotheses.
Discretize the series with a fixed assignment rule `q` to obtain a
microstate label `s(t) = q(H(t))` or a reason to leave it unassigned.
Estimate transitions between those labels. A basin is a group of
pharmacophoric microstates supported by their dynamics.

```text
MD frame → 3D receptor pharmacophore → pharmacophoric microstate
               ordered microstates → transition network → candidate basins
             validated basin cores → observed pharmacophores → screening
```

**Decisive test.** After projection, withhold molecular coordinates,
protein cluster labels, residue identities and ligand outcomes. The
saved pharmacophores, time and validity records, and frozen analysis
settings must suffice to reproduce the state definitions, assignments,
transition counts and basin analysis up to label permutation. Restore
the source map only to explain a result. Changing protein cluster labels
must have no effect on this analysis.

A separate comparator builds an MSM from protein coordinates and then
extracts pharmacophores from its representatives. Measure how often one
protein basin contains several pharmacophoric basins and vice versa on
the same held-out times. Report the joint occupancy table and ambiguous
memberships. Many-to-one mappings in either direction are plausible.

| Decision | Evidence required | If the evidence falls short |
| --- | --- | --- |
| Can we identify recurring models? | A reproducible partition and [exact counting controls](archive/pharmacophore_state_trajectory.md) | Revise the observation or resolution before modeling kinetics. |
| Do states form persistent basins? | Internal mixing faster than escape, repeated visits and held-out support | Report a descriptive graph, including a possible single unresolved region. |
| Can an MSM predict their evolution? | Lag-dependent predictions agree with independent observations within declared uncertainty | Retain measured transitions and explicitly limit kinetic claims. |
| Does temporal order help select models? | A paired comparison with geometry, frequency and shuffled trajectories | Keep the descriptive result and existing screening defaults. |

## Order of experiments

Revision of 2026-12-28. A microstate groups geometrically similar
observations at a chosen resolution. A macrostate groups microstates
whose transitions support a basin. Decide the two partitions separately.
A nearby pair can straddle a basin boundary, and a single basin can
contain distant pharmacophores.

| Stage | Question | Evidence to carry forward |
| --- | --- | --- |
| 1. Calibrate comparisons | What can the representation resolve? | [Calibrated ranges](pharmacophore_space.md#calibrate-the-resolution) and known failures for chemical, steric and joint views. |
| 2. Reconstruct trajectories | Can the observations reproduce a graph? | [Exact segmented replay](archive/pharmacophore_state_trajectory.md) at two lags, followed by a process with known dynamics. |
| 3. Discretize | What is lost by each of the [three methods](pharmacophore_space.md#three-ways-to-assign-microstates)? | Frozen assignments, coverage, ambiguities, [cost](pharmacophore_space.md#scale-to-long-trajectories) and the effect of early compression. |
| 4. Recover known basins | Which partitions retain the slow exchange? | [Four-state control](#four-pharmacophores-and-two-basins), independent draws, a short series and [forecasts of one event](#predict-the-same-event-across-partitions). |
| 5. Study apo MD | Do the states recur on new replicas? | Independent kinetic validation or a documented limit on inference. |
| 6. Compare with protein states | Do the two spaces resolve the same changes? | Joint occupancies and predictive tests on identical times with protein labels withheld during pharmacophore fitting. |
| 7. Project elastic proposals | Which supported cores can the modes reach? | [Coverage beyond the reference](flexible_receptor_plan.md#can-elastic-modes-cover-the-md-basins) under matched budgets. |
| 8. Test screening | Does the temporal analysis improve selection? | [Paired study](#6-does-time-order-improve-screening) on independent series and replication at another site. |

The [187L control](dynamics_and_msm.md#whole-protein-clearance-and-signed-modes--2026-12-28)
supplies obstruction and repeated-proposal cases. Its signed paths
cannot supply transitions. The fixed synthetic replay has known
answers before molecular calibration. [The dated evidence](archive/pharmacophore_state_trajectory.md#measured-comparison)
covers the replay. Retain failed methods as controls. If kinetic
support is weak, continue the separate geometric ensemble study.

## 1. Define one observation at each time

Reuse the [flexible receptor construction](flexible_receptor_plan.md#c-build-and-inspect-an-ensemble-of-models)
and [site checks](flexible_receptor_plan.md#a-check-each-point-against-the-whole-protein).
Choose the site, chemical state, local coordinate system, alignment,
projection recipe and steric policy before the comparison. Record
directions, tolerances, shapes, required features and exclusions together.

- Treat each complete 3D model as one observation of a possible state.
  If the recipe yields several mutually exclusive models for one frame,
  store the unordered set of valid hypotheses. Preserve each conjunction.
  A larger set earns neither extra time nor transitions inside a frame.
- Distinguish a successfully assessed site with no features from failed
  recognition, ambiguous assignments and missing data. Give a valid
  empty observation an explicit meaning. Break continuity at an unknown.
- Retain native model IDs, replica, segment, time, step, structure ID,
  `structure_index`, coordinate transform, projection settings, source
  digests and validity reason. Keep atom provenance in a separate lookup
  so the same chemical opportunities supplied by different atoms can
  receive the same label.
- Start with independent, consistently sampled, unbiased apo MD segments.
  Record equilibration choices and source history. The [187L control](dynamics_and_msm.md#shared-187l-result--2026-12-27)
  covers 0.02 ps of a simulation containing para-xylene. It can test
  projection only. Elastic proposals can test geometric coverage.
  Their enumeration order has no molecular time interpretation.

**First molecular case.** Use the [shared reference systems](flexible_receptor_plan.md#reference-systems-and-their-roles).
Seek independent apo MD replicas of the mapped L99A site to reuse
the geometric controls. Check licensing,
topology, site identity, MD time resolution and coverage of repeated
changes before selecting this case. If the trajectory is unsuitable,
retain L99A as a construction control and qualify another site. Reserve
complete replicas for validation before fitting the state vocabulary.

## 2. Define a pharmacophoric microstate

Use the [shared representation and dissimilarities](pharmacophore_space.md#candidate-dissimilarities).
Evaluate [three ways to assign microstates](pharmacophore_space.md#three-ways-to-assign-microstates)
on the same development replicas. Use tolerance and graded dissimilarity
to observed prototypes, k-means on complete observations, and recurrent
grid patterns. Include an internal distance signature alongside typed
Cartesian cells. Keep one local coordinate system. Freeze each
[assignment rule and resolution series](pharmacophore_space.md#assign-states-and-examine-resolution)
before inspecting validation replicas or compound ranks.

The [first controls](pharmacophore_comparison_audit.md#do-three-partitions-agree)
give two partitions with the same number of switches at different
times. Measure switches and direct lagged counts for each assignment.
Report the effects of grid origin, scaling, k, radius and ties before
interpreting any timescale. Choose the microstate resolution without
prescribing the number of metastable basins.

**Which changes explain the basins?** On the same eligible observations
repeat each method using positive chemistry, excluded regions and
complete hypotheses separately. Include the [crossed controls](pharmacophore_space.md#synthetic-examples-with-known-answers).
An exchange of supplying residues alone must leave state identity
unchanged. Compare occupancy, support for transitions, basin membership
and predictions on common held-out times. Report the resolution and
number of states in each view. Check the conclusion at comparable
partition sizes so a finer partition alone cannot explain a difference.

If the steric view reproduces the joint result, report how much the
excluded geometry explains. If only the joint view distinguishes two
states, inspect the coexisting features and obstructions. Keep the
atom map for interpretation after the comparison. Adding molecular
coordinates to resolve hidden slow variables would change the question.

## 3. Count transitions and look for basins

For each lag `τ = k Δt`, count all pairs `s(t) = i, s(t + τ) = j`
within a single uninterrupted segment, including self-transitions.
Require every intervening observation to be valid. Never join replicas,
independent fragments, discontinuities in time or incompatible sampling
intervals. Keep the series and segment boundaries so each lag can be
measured directly. Compare those counts against the [Metabasis graph contract](https://git.uibcdf.org/MolI/metabasis/src/commit/887cfe53baa06b8d127bdf4a4bbaeb79837ad20b/devguide/TRANSITION_NETWORK.md).

Report the count matrix `C(τ)`, the number of eligible origins per row,
and `T(i,j;τ) = C(i,j;τ) / sum_j C(i,j;τ)` for supported rows.
A zero denominator leaves the row unresolved. Record frame occupancy
separately because the last observation in a segment has no successor.
Preserve disconnected sets, censoring and rare exits. A lack of observed
exits alone cannot establish a trap or a residence time. The
[provider replay](archive/pharmacophore_state_trajectory.md#compare-with-the-provider)
checks the source and destination convention, graph weights and
overlapping lagged pairs on asymmetric examples.

### Missing observations and transition bias

Track why each time is unavailable. A missing frame, an invalid
projection, an incomplete enumeration, a tie and a valid observation
outside the learned vocabulary need different remedies. None permits
a shortcut edge across the break. A valid empty observation can be a
defined state if specified before fitting.

**Exact control.** The complete sequence `A A C B B` has one occurrence
each of AA, AC, CB and BB. With C unassigned, `A A ? B B` retains
only AA and BB at one step and no eligible pair at two steps. It
supplies no evidence about the route through C. The apparent lack
of exits is an artifact of censoring in this example.

- Start with complete synthetic series. Mask transition observations
  deliberately, then mask the same number of observations at random
  within segments. Match gap lengths. Refit and replay separately to
  distinguish vocabulary changes from loss of observed pairs.
- On held-out data, tabulate requested and assigned times, eligible
  origins at each lag, censored exits, gap lengths, and the preceding
  and following assessed states for each reason. Compare the fraction
  of gaps flanked by different labels against intervals of the same
  length in complete data. Flanking labels are diagnostic only.
- Repeat with frozen alternative resolutions and the same time mask
  across views. Show the effect on supported edges, first exits,
  persistence and the proposed partition. Predeclare acceptable loss
  of support. If a split depends on missing observations or vanishes
  under plausible resolutions, label it unresolved. Report observed
  kinetics as conditional on coverage.

The [Metabasis counting case](https://git.uibcdf.org/MolI/metabasis/issues/5)
tests discontinuities. PharmacophoreMT must additionally explain why
its observations were lost.

### Candidate partitions

Compare the classic stochastic steepest descent (SSD) reference with
a Metabasis method that tests mixing and escape when those methods
are available. Include the unsplit graph.
Where equilibrium and kinetic validation support a spectral MSM, compare
PCCA+ memberships on the same pharmacophoric states. Never fix the
number of basins from the number of queries desired for screening.

### Four pharmacophores and two basins

Combine the [Metabasis example in sections 5 and 30](https://git.uibcdf.org/MolI/metabasis/src/commit/887cfe53baa06b8d127bdf4a4bbaeb79837ad20b/devguide/drafts/ssd-successor/ssd-successor-es.pdf)
with the [four native hypotheses](pharmacophore_space.md#synthetic-examples-with-known-answers).
Emit **one** Pij per time. The first index records chemistry and the
second the exclusion. Basin A contains P00 and P11. Basin B contains
P01 and P10. The earlier crossed example puts two alternatives at one
time. Here the grouping describes motion over time.

Start uniformly. Remain in the current basin with probability 0.999
or change basin with probability 0.001, then draw either member of
the destination basin uniformly. In order P00, P01, P10, P11 the
matrix below has origins in rows.

```text
        ⎡ 999    1    1  999 ⎤
T =     ⎢   1  999  999    1 ⎥ / 2000
        ⎢   1  999  999    1 ⎥
        ⎣ 999    1    1  999 ⎦
```

Each model has stationary probability 1/4. Either index alone retains
its value with probability 1/2 from every starting model. The slow
signal lies in whether the indices agree. The basin mixes internally
in one step and the mean time to first exit is 1,000 steps. At lag k
the probability of no exit is `0.999^k`. The probability of ending in
the original basin is `(1 + 0.998^k) / 2`, including returns.

**What can geometry discard?** Give each model one copy and set
`w = 1/2`. A change in chemistry costs 1/6, a change in sterics 1/2
and a change in both 2/3. For two observed medoids with no rejection
radius, sum the four distances to the nearest medoid.

| Medoid choice | Pairs | Sum | Resulting split |
| --- | ---: | ---: | --- |
| Different exclusion positions | 4 | 1/3 | By exclusion |
| Same exclusion position | 2 | 1 | By chemistry |

Every optimum loses the slow signal. Keep this early compression as a
negative control. With all four microstates retained, ask Metabasis
to recover the diagonal grouping from transitions. Withhold indices,
basin labels, generation order of the vocabulary and the transition
matrix during fitting. Randomize model IDs. Score co-membership after
fitting, allowing label permutation. Compare each assignment method at
several resolutions, including one resolving four models.

Check the exact matrix first. Then generate independent stationary
replicas with recorded seeds, lengths, expected precision and minimum
exchange support fixed in advance. Compare estimated memberships,
mixing and first exits with the analytical targets. Use independent
uniform draws with the same populations to check for invented basins.
A short series with too few exchanges should yield insufficient
evidence.

The [2026-12-31 measurement](archive/pharmacophore_basins.md#measured-comparison)
compared the three partitions on exact symbols with a fixed dictionary.
The 100 pm grid, 1/12 tolerance and four-center joint fit gave the
same encoding. All six co-membership comparisons agreed for the
best balanced pairing of anonymous nodes. The 400 pm grid and
optimal two-medoid compression each lost the slow signal.
[Inspect the event forecasts](../docs/content/cookbook/pharmacophore_basins.ipynb).
The baseline supplied the number and sizes of the groups.
[Metabasis #6](https://git.uibcdf.org/MolI/metabasis/issues/6)
proposes removing this constraint. Next test perturbed emissions
and matched censoring before moving to molecular inference.

### Validate basin membership and survival

On new replicas check that trajectories started in different parts of
each candidate core lose their initial differences well before they
typically leave the basin. Compare the time to mix within each basin
with its time to first exit under a common starting distribution.
Report both scales, returns, survival, membership uncertainty and
sensitivity to time resolution. Distinguish
remaining in a basin throughout an interval from leaving and returning.
Examine competing partitions when support is weak.

## 4. Decide whether an MSM is justified

A projection may hide memory. Two visits to the same pharmacophore can
have different futures depending on where the system came from.
[Projected Markov models](https://arxiv.org/abs/1309.3220) describe this
problem. Use the [generation and validation framework](https://pubmed.ncbi.nlm.nih.gov/21548671/)
and compare the following on independent data.

1. Check stability across replicas and time blocks, sampling support in
   each communicating set and sensitivity to the chosen lag. Assess
   stationarity and reversibility before imposing detailed balance or
   interpreting populations thermodynamically.
2. Compare observed conditional transitions given different predecessor
   states. Check implied relaxation times across lags. Compare predictions
   `T(τ)^n` with **directly counted** transitions at `nτ` for multiple
   horizons, including a Chapman–Kolmogorov test on basin populations.
   Check survival separately. Repeat at the resolution used for any
   claimed kinetics.
3. Before testing, specify physical time scales of interest, lag range,
   minimum transition support, acceptable prediction errors and interval
   precision. Estimate uncertainty by independent replicas or blocks long
   enough for the observed correlations. Keep underpowered tests
   inconclusive. Report failed lags and unsupported states.

If memory persists, retain the empirical network. Consider history or
hidden states as separate hypotheses with their own validation. A
kinetically useful model might exist at only some time resolutions.
Preserve the option of reporting no validated MSM.

### Predict the same event across partitions

A partition with one state predicts its own label perfectly. Compare
different partitions on a target with a fixed meaning outside their
labels. Declare the event, horizon, loss, coverage requirement and
minimum useful improvement before testing.

- In the four-state control let Y be one when the indices of the
  **future** observation agree. The independent evaluator knows this
  target. Discovery sees only the pharmacophores and time ordering.
- On apo MD choose a fixed role and probe in aligned coordinates on
  development data. At the future time ask whether one hypothesis both
  supplies that opportunity within the frozen tolerances and leaves
  the probe clear. Use the [shared-exclusion control](flexible_receptor_plan.md#two-faces-with-shared-exclusions)
  to check the event detector. Keep unknown assessments out of the
  binary outcomes. This event tests a local opportunity.
- Freeze each partition before revealing calibration outcomes. On
  separate development blocks estimate the event probability at each
  horizon conditional on the current microstate. For an MSM also
  forecast with `T(τ)^n g`, where `gᵢ` is the calibrated contemporaneous
  event probability in state i. Retain both forecasts and unsupported
  rows. Hold out whole replicas for final comparison.

At each horizon report the [binary Brier score](https://www.data.jma.go.jp/tcc/tcc/library/library2021/items/textbook.pdf#page=54),
the mean of `(p − Y)²` for predicted probability p. Lower is better.
Compare with the development frequency and persistence of the current
event. Use the same eligible origins and endpoints across methods, report
each method's coverage on all requested times and apply the gap policy.
Use paired uncertainty across replicas. For the exact stationary
four-state example the optimal one-step risk given the full current
state is `0.999 × 0.001 = 0.000999`. Given either single index it is
`0.5 × 0.5 = 0.25`. These are population values without sampling error.
A forecast can be accurate for one event and miss other slow changes.
Keep the tests of mixing and escape even when this score improves.

For reversible equilibrium data also use [variational cross-validation](https://arxiv.org/abs/1407.8083)
of the slow modes within development replicas. Fix lag, rank and folds
for each comparison. Refit all learned transformations inside each fold.
Record where the requested rank lacks support. Keep the event forecasts,
memory tests and independent validation separate from model selection.

## 5. Represent each basin and its internal variation

For every supported basin retain its full membership and source links.
Estimate populations only when the sampling supports them. Under a
qualified equilibrium model with stationary probabilities `πᵢ`, the
discrete free energy is `Fᵢ = −k_B T ln(πᵢ) + constant` for that partition
at temperature `T`. Record the resolution, uncertainty and tied minima.
A heavily populated state and a slowly escaping basin answer different
questions.

For each supported basin compare the following choices on development
data. Freeze the tie rule and map each choice to an observed member.

| Choice | Selection rule | Interpretation |
| --- | --- | --- |
| Most frequently sampled state | Maximize assessed visits within the basin. | Depends on how trajectories were sampled. |
| Discrete free-energy minimum | Maximize supported equilibrium probability within the basin. | Coincides with the population maximum for the same probabilities and partition. |
| Geometric medoid | Minimize summed dissimilarity to basin members under frozen weights. | Captures typical geometry. |
| Kinetic core member | Among supported members maximize the estimated probability of remaining in the basin throughout a fixed interval. | Tests retention up to a declared horizon. Include exit censoring and uncertainty. |

Record equivalent choices once. Changing cell sizes can change the
discrete minimum. Avoid inferring a continuous energy minimum from
cell masses. In the four-state control both members of each basin tie
in equilibrium probability and survival. Preserve those ties. Compare
single representatives with a small set covering distinct arrangements
at matched query budgets. Keep the primary core-medoid comparison in
section 6 fixed.

- Within each basin show how centers, directions, coexisting features
  and steric boundaries vary. Compare the interior with entry and exit
  intervals. Record switches of the supplying residues after restoring
  provenance. Report which features discriminate neighboring basins.
- Keep every proposed query recoverable from one observed hypothesis
  with its own exclusions. For a representative containing alternatives,
  preserve the full set for analysis. Declare the rule for choosing or
  expanding actual queries before screening and charge each query.
  Apply the [compression test](flexible_receptor_plan.md#compression-and-selection)
  only when claiming that representatives preserve an existing result.

After validating MD basins, [test elastic coverage](flexible_receptor_plan.md#can-elastic-modes-cover-the-md-basins)
against the frozen cores. Keep the proposals outside the time series
and the MD population estimates. Preserve the learned partition.

## 6. Does time order improve screening?

Run a separate preregistered comparison using the [paired screening rules](flexible_receptor_plan.md#d-decide-whether-flexibility-helps-screening).
This is a selection experiment. Retain any observed differences from
full replay, including lost hits. A useful reduced set may change decisions.
Keep the original elastic study and its primary endpoint unchanged.
Use development data to set the number of queries, representative rule,
aggregation, cost limits and minimum useful gain. Hold out entire
trajectories for kinetic validation and independent chemical series for
screening. Reserve a second site for replication.

| Selection rule | What the comparison tests |
| --- | --- |
| Static reference, repeated in the same schedule | Baseline and duplicated-query control |
| Random MD observations from the same eligible pool | Benefit of a deliberate selection |
| Protein conformational basins followed by projection | Effect of the space used to discover states |
| Pharmacophore medoids by similarity alone | Value of geometry and diversity |
| Most frequent pharmacophoric microstates | Value of occupancy |
| Pharmacophores chosen from kinetic basin cores | Value of the temporal partition |
| Same temporal analysis on repeatedly shuffled observations | Structure recoverable after destroying temporal order |

**Primary contrast proposed for this study.** Compare one observed
medoid per supported core with the same number of geometry-only
pharmacophore medoids. Use paired binder recovery at the same attainable
false-positive rate capped at 10%. Give all arms identical compounds,
pose budgets, total query slots and wall-time limits. Count complete
hypotheses individually. Freeze how to handle too few supported cores.
Do not silently fill missing slots from another arm.

Shuffle within comparable stationary segments, preserving observation
multiplicities, gaps, replica boundaries and the complete models. Repeat
the full temporal selection on each shuffle with fixed settings and
record null runs without resolved basins. When selection fails, report
its frequency separately. An unrun screen has no measured recovery.
If a comparable shuffled arm cannot be built, limit the claim to the
supported comparisons.

Report uncertainty across chemical series and across trajectory repeats,
early enrichment, recovered and lost chemotypes, abstentions, false
positives and total cost. Require a reproducible gain over the matched
geometric control and evidence beyond frequency and shuffling before
crediting time order. A useful basin description can survive a null
screening result. Retain the baseline if the evidence is inconclusive.

## Literature and scope of the claim

The [March design](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/67a4436930eb10ac3a9c9d81ba5dccf9f758f2aa/devguide/dynamics_and_msm.md)
already proposed pharmacophores as kinetic nodes. The present plan gives
that idea explicit tests and routes general inference to Metabasis.

For each precedent ask **what defines the two endpoints of a counted
transition**, which features are retained, and whether the resulting
basins determine screening queries. The targeted review of 2026-12-27
covered dynamic pharmacophores, Dynophores, interaction fingerprints,
apo ensembles, Markov chains, transition networks, metastable states
and virtual screening.

| Precedent | What the accessible methods establish |
| --- | --- |
| [Prada-Gracia et al. (2009)](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1000415) | A trajectory network can be studied for attraction basins and temporal hierarchies. The original examples concern conformational states. |
| [Zhou et al. (2014)](https://link.springer.com/article/10.1186/1471-2105-15-S16-S5) | A combined chemical and structural comparison groups pharmacophores hierarchically. |
| [GRAIL (2018)](https://pubmed.ncbi.nlm.nih.gov/30075621/) | Spatial interaction fields describe MD variation. A kinetic analysis additionally requires whole observations at individual times. |
| [Polishchuk et al. (2019)](https://www.mdpi.com/1422-0067/20/23/5834) | Three-dimensional signatures with binned interfeature distances remove repeated models from complexes for screening. Keep each occurrence for transition counting. |
| [Flexi-pharma (2020)](https://link.springer.com/article/10.1007/s10822-020-00329-7) | Ligand-free receptor conformations yield pharmacophores and votes per conformation. The vote does not depend on temporal order. |
| [Kleber (2022), master's thesis](https://refubium.fu-berlin.de/handle/fub188/34785?show=full) | The repository abstract reports combining Dynophores and Markov modeling for complexes. The precise state definition and validation require full-text review. |
| [OpenMMDL (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11863370/) | Interaction fingerprints define binding modes in a complex, with transitions between modes. This is a close precedent for the observed-contact branch. |
| [PUS7 study (2026), sections 4.2–4.4](https://www.mdpi.com/1424-8247/19/12/1880) | The kinetic analysis uses interhelical distances. Spatial density across apo frames supplies the pharmacophore. The two representations serve different steps. |

These sources support individual parts of the proposal. This review
has yet to verify an end-to-end example of direct apo 3D pharmacophore
states, validated basins and screening by their representatives. It
cannot establish priority. Review full methods and forward citations
before making a novelty claim.

## Ownership and evidence

- MolSysMT provides molecular structures, geometry and mapping.
  PharmacophoreMT owns the pharmacophore observations, assignment,
  traceability, representative queries and screening evaluation.
  BindingMT retains docking. Any [observed-contact study](flexible_receptor_plan.md#parallel-study-of-observed-interactions)
  uses its own states, time series and hypotheses.
- Metabasis consumes generic label sequences. At [the reviewed revision](https://git.uibcdf.org/MolI/metabasis/src/commit/887cfe53baa06b8d127bdf4a4bbaeb79837ad20b/devguide/ROADMAP.md)
  graph construction is available. Basin discovery and spectral MSM
  validation are development milestones. [Metabasis #5](https://git.uibcdf.org/MolI/metabasis/issues/5)
  carries the lag-counting control. Check provider availability before
  each study. Keep reusable kinetic algorithms in their owning library.
- Begin with the [synthetic handoff](archive/pharmacophore_state_trajectory.md).
  For each subsequent study freeze the protocol and archive the inputs,
  partitions, series, predictions, settings, attribution, negative results
  and reproduction commands under the [evidence workflow](validation_collection.md).
  No public API, mandatory dependency or change in screening defaults
  is implied by this plan.
