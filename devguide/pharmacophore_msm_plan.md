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
| Can we identify recurring models? | A reproducible partition and [exact counting controls](pending_proposals/pharmacophore_state_trajectory.md) | Revise the observation or resolution before modeling kinetics. |
| Do states form persistent basins? | Internal mixing faster than escape, repeated visits and held-out support | Report a descriptive graph, including a possible single unresolved region. |
| Can an MSM predict their evolution? | Lag-dependent predictions agree with independent observations within declared uncertainty | Retain measured transitions and explicitly limit kinetic claims. |
| Does temporal order help select models? | A paired comparison with geometry, frequency and shuffled trajectories | Keep the descriptive result and existing screening defaults. |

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
exits alone cannot establish a trap or a residence time.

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

**Basin controls.** Follow the [Metabasis research draft, sections 5 and 30](https://git.uibcdf.org/MolI/metabasis/src/commit/887cfe53baa06b8d127bdf4a4bbaeb79837ad20b/devguide/drafts/ssd-successor/ssd-successor-es.pdf).
In its flat four-state example each state has probability 1/4. At each
step the system stays in the same pair with probability 0.999 and
chooses either member of the selected pair equally. The two pairs mix
internally in one step and the mean first exit takes 1,000 steps. There
is no unique most populated member. Test two controls with different
interpretations. Independent uniform draws from the same four states
have no temporal persistence. A short trajectory with too few exchanges
can leave the question unresolved.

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

## 5. Represent each basin and its internal variation

For every supported basin retain its full membership and source links.
Estimate populations only when the sampling supports them. Under a
qualified equilibrium model with stationary probabilities `πᵢ`, the
discrete free energy is `Fᵢ = −k_B T ln(πᵢ) + constant` for that partition
at temperature `T`. Record the resolution, uncertainty and tied minima.
A heavily populated state and a slowly escaping basin answer different
questions.

- Try the observed pharmacophore of the most populated microstate,
  an observed medoid in the basin core and a small set covering
  distinct internal arrangements. For a microstate with several
  observations choose an actual member by a frozen tie rule.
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
- Begin with the [synthetic handoff](pending_proposals/pharmacophore_state_trajectory.md).
  For each subsequent study freeze the protocol and archive the inputs,
  partitions, series, predictions, settings, attribution, negative results
  and reproduction commands under the [evidence workflow](validation_collection.md).
  No public API, mandatory dependency or change in screening defaults
  is implied by this plan.
