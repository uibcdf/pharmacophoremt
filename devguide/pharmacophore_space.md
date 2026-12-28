# Representation, comparison and discretization of pharmacophores

Method proposal of 2026-12-27 for the [flexible receptor study](flexible_receptor_plan.md)
and the [MSM study](pharmacophore_msm_plan.md). This is a design for
controlled comparisons. The equations below do not describe a released
comparison method. The [first replay](pending_proposals/pharmacophore_state_trajectory.md)
uses synthetic models with known answers. The [comparison audit](pharmacophore_comparison_audit.md)
records the first experiments with [three approaches](#three-ways-to-assign-microstates).

## What is an observation?

For a prepared receptor, one chemical state and a declared site in
aligned coordinates, represent one complete hypothesis as `P = (F, E)`.

| Object | Retain for comparison | Retain separately for interpretation |
| --- | --- | --- |
| Positive sites `F` | A multiset of chemical roles, center, shape, size, orientation and symmetry, required status and weight | Source atoms, residue, projection policy and recognition evidence |
| Excluded region `E` | Union of excluded volumes clipped to a common site region | Centers, radii and source atoms of individual exclusions |
| Observation `H` | Unordered set of complete alternative hypotheses in one structure | Native models, generation budget, completeness, omissions, preparation and transform |
| Occurrence | One observation with validity status and, for MD, its time and segment | Replica, step, structure ID, `structure_index`, source digests and original coordinates |

Keep a local coordinate system fixed across occurrences. Transform a
pose, centers, directions and site region consistently. Never fit each
pair to maximize overlap. That could remove the motion under study.

A role alternative at one site, two distinct simultaneous occurrences
of that role and two alternative whole models have different meanings.
Retain site multiplicity inside a hypothesis. Collapse exact duplicate
hypotheses for comparison while retaining every original ID. Repeated
MD observations still count at their own times.

**Three levels of identity.** Reopening a native model must preserve
its provenance. The flexible receptor study follows the atoms that
supply a feature. The MSM assigns states using the opportunities available
to a ligand. Changing the supplying atoms alone must preserve the last
assignment. Test this by relabeling the atoms and withholding the source
lookup, time, filenames and model IDs during geometric comparison.

The [generation report](public_receptor_generation.md) distinguishes a
complete enumeration from a truncated one. Record unsupported chemistry,
invalid input, ambiguity and budget exhaustion separately. Use an empty
symbol only for a successful assessment with genuinely no feature under
the declared scope. Missing exclusions cannot represent known free space.
An incomplete set of alternatives is unassessed in the primary analysis.
When no positive feature is found, inspect the admitted domain and
omissions before interpreting an empty generator result. If exclusions
were assessed independently, preserve their geometry with the empty
positive part for analysis. Keep that case distinct from an empty set
of hypotheses. Neither supplies a positive screening query.

## Identity, tolerance and dissimilarity

Ask three different questions about models in the same observation domain.

1. **Do the declared constraints coincide?** Compare a canonical record
   after unit conversion and a declared numerical representation. Include
   shape parameters, role alternatives, multiplicity, required flags,
   weights, orientation symmetries and exclusions. Ignore site order and
   source IDs. Compare unordered sets of complete records for alternatives.
   This strict identity can distinguish two descriptions of the same
   excluded region. Preserve both records for replay.
2. **Is every difference within tolerance?** For two complete hypotheses
   require a bijection of positive sites with identical role sets, shape,
   required status and weight under the frozen profile. Test the center,
   size and angle against their own limits on each matched pair. A valid
   comparison of the excluded unions must also pass its declared bound.
   For two observations require each alternative on either side to have
   a counterpart passing **all** tests together. Multiple counterparts
   are possible. Preserve the evidence and any ambiguity.
3. **How different are they?** Use the [graded costs](#candidate-dissimilarities)
   to rank neighbors, allowing additions and losses. Report failed hard
   limits alongside any graded result. An average can hide one large
   displacement or a local obstruction.

For the second question, normalize each discrepancy by its tolerance,
taking an exact test for any zero tolerance. For positive sites the
smallest achievable **maximum** discrepancy over bijections is a
bottleneck assignment. Equivalently, draw the edges meeting every limit
and check for a perfect matching. A bound of one on the normalized
maximum implements the test. Unequal cardinality fails it. Two known
empty positive parts pass this part. Unknown data remain unassessed.
Freeze numerical roundoff and threshold conventions separately.

Compatibility is symmetric and generally nontransitive. Only a frozen
assignment rule defines equality of assigned labels. The [audit](pharmacophore_comparison_audit.md#can-a-tolerance-alone-define-a-label)
shows why a chain of neighbors fails. If the use case requires *every*
pair in a group to pass, test complete linkage at the cutoff and verify
each group's diameter. A radius around a prototype provides a different
guarantee.

## Candidate dissimilarities

Freeze the comparison profile on development data. Use the same units,
projection choices and feature definitions throughout a comparison.
Report component costs, assignments and unresolved cases. Do not assume
that these dissimilarities satisfy the triangle inequality.

### Chemical opportunities

Start with the [existing symmetric comparison](symmetric_model_comparison.md)
as a baseline on its admitted positive Point and Sphere inputs. Its
maximum-cardinality overlap uses a center cutoff and intersecting feature
sets. It rejects directional shapes and volumes. Keep those limitations
visible and do not strip unsupported constraints to claim a full comparison.

For the proposed graded comparison, start with compatible pairs sharing
a role set, shape family, required status and orientation convention.
Freeze weights within this first profile. Refuse incompatible comparison
settings. For each admissible pair use the largest of the applicable
scaled discrepancies, capped at one.

- Center separation divided by a declared length scale.
- Absolute size differences divided by the scale for each shape parameter.
- Angular separation divided by an angular scale. Preserve the sign of
  a directed vector. For an unoriented axis use the smaller angle after
  allowing sign reversal. Ignore orientation only for isotropic shapes.

Keep these scales separate from pose acceptance tolerances. With `n`
and `m` positive sites, let `M` range over partial one-to-one assignments
and `c(i,j)` denote the pair cost. Use a unit penalty per unmatched site.

```text
d_chem = min_M [2 × sum_(i,j in M) c(i,j) + n + m − 2 × |M|] / (n + m)
```

Two assessed empty positive parts have cost zero in this definition.
One empty part against a nonempty one has cost one. A missing required
direction is an input failure. Preserve tied assignments. Compare the
graded cost with the binary overlap baseline on their common domain.

### Steric opportunities

The [native exclusions](../pharmacophoremt/modeler/excluded_volumes.py)
can contain one sphere per heavy atom. Comparing lists of centers could
therefore measure atom motion that leaves the cavity unchanged. For the
first steric comparison measure the fraction of the excluded union that
differs within a fixed site region.

```text
d_steric = volume(E₁ symmetric difference E₂) / volume(E₁ union E₂)
```

Set the cost to zero for two known empty regions. Require a positive
site-region volume. Report the region, units, volume estimator and
numerical error. If using a grid, repeat at finer spacing and shifted
origins. Keep unresolved small volumes and unstable assignments visible.
A redundant sphere wholly inside another must have no effect. A shift
that opens a narrow passage may have small volume cost. Check local
obstructions separately and defer exterior connectivity to TopoMT.

### Complete observations

Compare three views of the same supported observations. Use chemistry
alone, sterics alone and a joint cost with a fixed weight `w`.

```text
d(P,Q) = w × d_chem(P,Q) + (1 − w) × d_steric(P,Q)
D(H,K) = max( max_P in H min_Q in K d(P,Q),
              max_Q in K min_P in H d(P,Q) )
```

Combine the two terms **within each pair of complete hypotheses** before
comparing sets. This symmetric maximum of nearest costs checks whether
each alternative has a counterpart. It can be sensitive to a single
outlying hypothesis. Record the pair responsible and test sensitivity
to enumeration and feature omissions. Handle an explicitly assessed
empty set as a separate symbol, with zero cost to itself and unit cost
to a nonempty set. Do not apply either formula to an unknown.

**Check the shared-exclusion case.** If all alternatives in H share
one excluded region E and all alternatives in K share another region
E′, every pair has the same steric cost. For nonempty H and K the
constant passes through both minima and maxima, giving
`D(H,K) = w × D_chem(H,K) + (1 − w) × d_steric(E,E′)`, where
`D_chem` uses the same comparison with w = 1. Check this identity on
the [native two-face example](flexible_receptor_plan.md#two-faces-with-shared-exclusions).
The [crossed alternatives](#synthetic-examples-with-known-answers)
below violate the shared-region assumption and test the general rule.

Use the same eligible times and boundaries when attributing differences
to chemistry or sterics. Report additional coverage in a single view
separately. A steric-only signal supports a geometric interpretation.
A claim about chemical contributions needs the chemical controls.
These views compare observations. A steric-only view is insufficient
as a native positive screening query.

## Synthetic examples with known answers

Define `Pij` using chemical pattern `i` and exclusion pattern `j`.
Use three asymmetrically placed positive sites with distinct roles, one
directional. Change only the isotropic third role to a new role between
patterns 0 and 1. The two unaffected pairs have zero cost. Move a single
exclusion between disjoint positions wholly inside the region. Keep
every other parameter fixed. Use `w = 1/2` for this example only.

| Comparison | Chemical cost | Steric cost | Joint cost |
| --- | ---: | ---: | ---: |
| P00 with itself | 0 | 0 | 0 |
| P00 with P10 | 1/3 | 0 | 1/6 |
| P00 with P01 | 0 | 1 | 1/2 |
| P00 with P11 | 1/3 | 1 | 2/3 |
| {P00, P11} with {P01, P10} | 0 | 0 | 1/6 |

The last row changes which chemistry and obstruction coexist. Each
view on its own loses this distinction. A method combining the two
best scores from different alternatives would incorrectly give zero.

Require invariant values under site permutation, swapping inputs,
equivalent units and a common rigid transform. Test adding or losing
one site, a directed reversal, a sign reversal of an unoriented axis,
a covered sphere, exchange of source identities and a failed projection.
Check numerical tolerances independently of any scientific cutoff.

## Three ways to assign microstates

Develop and evaluate **all three** with the same native observations.
Keep the choice of partition separate from the chemical, steric and
joint views. Cross each method with each view. Measure loss of information
in the representation before attributing a result to the clustering
algorithm. The [audit and first experiments](pharmacophore_comparison_audit.md)
supply test cases and literature precedents.

### 1. Match to observed prototypes

Use the tolerance test to identify admissible references. Rank those
references by their largest normalized discrepancy. Compare this rule
with graded dissimilarity and an explicit assignment radius. Report when
the nearest reference violates a hard constraint. Evaluate a library
built by adding observations beyond a minimum separation and a second
one minimizing total dissimilarity to k observed medoids. Check order
and initialization dependence. Preserve tied solutions. A medoid can be
reopened directly. Keep all original time occurrences even when several
share a representative.

Use pairwise matrices only within a declared memory and comparison
budget. For longer series, compare a reduced reference set against
exhaustive results on small subsets. Retain coverage and error by rare
and frequent states. The [overlap counterexample](pharmacophore_comparison_audit.md#is-a-perfect-match-sufficient)
rules out assuming the triangle inequality. If metric indexing is
needed, separately evaluate [optimal subpattern assignment](https://doi.org/10.1109/TSP.2008.920469)
with a verified ground metric and explicit multiplicity semantics.

### 2. Cluster vectors of complete observations

With N distinct, corresponding points in aligned coordinates, positions
alone give 3N real entries. Add roles, sizes, directions, presence masks
and exclusions. Repeated roles and variable site counts make the native
model an unordered collection. Concatenating sites in file order would
make a permutation look like motion.

Start with typed coordinates when roles are unique. Otherwise test
distances to a fixed library of **whole observations** as a vector,
and presence or counts of complete patterns. Learn vocabulary, scales,
channel weights and missingness rules on development data. Preserve
direction sign, axis symmetry and coupling across alternatives. Check
for collisions, including the [crossed pair](#synthetic-examples-with-known-answers).
Encode an unknown separately from a valid absence.

Run k-means on fixed-length rows with declared scaling, k, starts and
seeds. This minimizes squared Euclidean error in the chosen representation.
A matrix of pairwise dissimilarities passed as rows would optimize distances
between profiles. Compare with medoids using the original dissimilarities.
Report empty clusters, ties and novelty relative to each learned class.
Select a real member near each centroid and measure its discrepancy from
the other members. A centroid can combine mutually exclusive constraints.

### 3. Discretize space on a grid

Compare two representations under this approach.

- In the aligned site, use sparse 3D cells by role with counts and
  declared orientation, shape and steric channels. Form one key per
  complete hypothesis and an unordered set of keys per observation.
  Keep multiplicity inside a hypothesis. Compare exact key recurrence
  with clustering rows of cell occupancies. The latter also uses the
  second approach. Preserve the individual time records in both cases.
- Bin inter-site distances with roles and an explicit correspondence
  or canonicalization rule. Check sign or chirality where relevant.
  Translation within the binding site is invisible to internal lengths.
  Check this explicitly and reuse the [pmapper controls](pmapper_analytical_controls.md).

A dense grid of b bins per coordinate over N labeled centers has
`b^(3N)` cells. Five centers and ten bins give 10¹⁵ cells. A local
3D grid with ten bins per axis needs 1,000 cells per channel, although
the number of possible patterns can still be enormous. Store occupied
cells and observed combinations. Record cell width, basis, origin,
boundary convention, site extent and overflow handling. Move the grid
with the coordinate system for invariance checks. Separately perturb
the origin by half a cell, rotate the grid relative to the site and
halve the spacing to measure sensitivity. Distinguish the grid used to
estimate steric volume from the grid used to assign states.

## Calibrate the resolution

Calibrate on controls and development replicas. Start with a profile
that declares role sets, units, site and alignment, comparison domain,
positive length and angular scales, steric bounds, numerical slack,
unmatched penalties and the treatment of required sites. Keep the
[three methods](#three-ways-to-assign-microstates) and the three views
as separate factors. The first synthetic sweep below supplies reference
cases. Molecular ranges require their own calibration.

| Change one factor at a time | Check before combining factors |
| --- | --- |
| Center, radius, directed angle or axis angle | Place a single change below, at and above each inclusive limit. Test reversed vectors and equivalent axes. Vary the scales by factors of 1/2, 1 and 2. |
| Site count, repeated roles and missing sites | Add, remove and exchange one occurrence against increasing numbers of unchanged sites. Compare strict matching with the graded rule and with doubled unmatched penalties, keeping the original denominator and capping the final chemical cost at one in that sensitivity run. |
| Exclusion geometry and weight | Vary overlap, move a local obstruction, add a redundant sphere and test `w = 0, 1/4, 1/2, 3/4, 1`. Check the [two-face control](flexible_receptor_plan.md#two-faces-with-shared-exclusions) independently of global volume. |
| Assignment resolution | Compare one, two and four centers where supported in the [four-model control](pharmacophore_msm_plan.md#four-pharmacophores-and-two-basins). Vary radius, vector scaling, seeds, grid spacing, rotation and origin. Keep collapsed inputs visible. |

**Can an average conceal the loss of a required site?** Compare four
sites with three identical survivors and unchanged exclusions. At
`w = 1/2` the joint cost is `1/14`, below the illustrative radius
`1/12`. Strict matching fails. In the strict profile a failed required
constraint excludes that reference before ranking. In the graded
profile preserve the label and the failed constraint together. Always
recheck a screening pose against the actual native query.

Use rigid copies to measure numerical false switches. Separately vary
alignment anchors, add controlled positional and angular noise, and
compare a stable molecular site with an independently mapped change.
Examine short reversals at two sampling strides over the same physical
interval. Preserve the raw series. A fast change alone cannot identify
noise. Freeze acceptable false switches, missed changes, abstentions,
transition support and uncertainty before testing on reserved replicas.
If no resolution meets both stability and sensitivity targets, retain
the unresolved comparison. Assess [common future events](pharmacophore_msm_plan.md#predict-the-same-event-across-partitions)
within development data before choosing between otherwise viable
partitions. Reserve the final replicas for the frozen comparison.

## Assign states and examine resolution

1. Split by trajectory replica before fitting. Save the comparison
   profile, development observations, software, settings, ordering,
   seeds, prototypes, vector transformations, centers and grid definitions
   for the applicable methods. Freeze the resolution series, vocabulary
   and novelty rules before projecting held-out replicas or elastic samples.
2. For prototypes or centroids, record the nearest and second nearest
   costs. Assign only a unique winner meeting the declared limits.
   For grid keys, use a frozen dictionary. Retain unseen keys separately.
   Record a label or a reason for each original occurrence. Do not use
   time to resolve ties. Reopen a real representative of each class.
3. Reproduce the [same small examples](pharmacophore_comparison_audit.md#analytical-controls)
   before expanding the comparison. Include identical, permuted, missing,
   novel, ambiguous and deliberately merged observations. Repeat with
   shifted cells, reordered inputs and alternate starts. Verify that
   learned labels replay from saved settings and pharmacophores alone.
4. Vary the tolerances, k, embedding, channel weights and grid resolution.
   On common eligible times compare co-membership, coverage, number and
   occupancy of states, singletons, runner-up margins, rapid reversals,
   instants of change and direct transition counts at several lags.
   Compare shared partitions up to label permutation. Use matched state
   counts and coverage where feasible. Report censoring and sensitivity
   to resolution with the full set of denominators.
5. Carry reproducible partitions into [kinetic validation](pharmacophore_msm_plan.md#3-count-transitions-and-look-for-basins).
   Compare held-out predictions, basins, representatives and total cost.
   Preserve any geometric partition that fails kinetic tests as a
   descriptive result. Keep an unresolved result when conclusions depend
   on the origin, seed, censoring or one unsupported resolution.

The [MSM controls for missing observations](pharmacophore_msm_plan.md#missing-observations-and-transition-bias)
apply at every resolution. A prototype represents a geometric class.
Only time-ordered data can support a conclusion about persistence.

## Scale to long trajectories

For N observations an exhaustive symmetric comparison has
`N(N − 1)/2` distinct off-diagonal pairs. At N = 100,000 this is
4,999,950,000 pairs. A full float64 matrix alone needs 80,000,000,000
bytes. One observation pair can require testing every combination of
its two sets of hypotheses. Plan those comparisons and the underlying
site assignments before allocating storage.

1. From small development subsets retain an exhaustive reference with
   repeated observations, rare states, ties and near-boundary cases.
   Record model counts, alternatives per structure, positive sites,
   exclusion counts and occupied cells. Refuse work beyond the declared
   bounds with an explicit reason.
2. Compare exact block processing, reuse of identical model comparisons,
   sparse grids and smaller reference libraries. Verify that block cuts
   preserve time order, repeated visits and segment boundaries. Blocking
   reduces live storage while exhaustive pair counts stay quadratic.
3. Measure peak memory, wall time, comparison counts and temporary
   storage as length and model complexity grow. For approximate
   neighbor searches verify missed winners, ties, rare-state coverage,
   changed labels, lagged counts and forecast error against the reference.
   Retain the exact route on the supported size range if accuracy or
   resource targets fail. Reassess at each new scale.

## Evidence for the next decision

Retain the profile, source and model identifiers, alternative membership,
pair costs, assignment table, rejection reasons, tolerances and expected
versus observed results under the [evidence workflow](validation_collection.md).
Use the existing native comparison only within its declared scope.
Evaluate the proposed costs in case studies before choosing a public
API. Molecular preparation and transforms belong to MolSysMT, model
comparison to PharmacophoreMT and generic kinetics to Metabasis.
