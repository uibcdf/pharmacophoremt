# Representation, comparison and discretization of pharmacophores

Method proposal of 2026-12-27 for the [flexible receptor study](flexible_receptor_plan.md)
and the [MSM study](pharmacophore_msm_plan.md). This is a design for
controlled comparisons. The equations below do not describe a released
comparison method. The [first replay](pending_proposals/pharmacophore_state_trajectory.md)
uses synthetic models with known answers.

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

## Assign states and examine resolution

1. Select actual prototypes on development trajectories. Save their
   native models, the selection algorithm, parameters, ordering and
   seed. Freeze the comparison profile and assignment radius before
   projecting held-out replicas or elastic samples.
2. Assign to the unique nearest prototype within the declared radius.
   Flag ties within the numerical tolerance as ambiguous. Keep distance
   to the winner and runner-up, the source of disagreement and any
   out-of-range observation. Do not use neighbors in time to settle ties.
3. Check a chain A, B, C where successive models pass a pairwise cutoff
   but A and C fail. Threshold connectivity alone cannot define the
   intended equivalence. Require stable assignments under input order
   changes and a replay from the saved models alone.
4. Vary spatial and angular scales, steric resolution, relative weights
   and assignment radius over a declared range. Compare assignment
   coverage, state counts, repeated visits, rapid reversals, transition
   support, basin memberships and representative decisions. Compare
   partitions on shared times after accounting for label permutations.
   Report unstable results and unsupported resolutions.

The [MSM controls for missing observations](pharmacophore_msm_plan.md#missing-observations-and-transition-bias)
apply at every resolution. A prototype represents a geometric class.
Only time-ordered data can support a conclusion about persistence.

## Evidence for the next decision

Retain the profile, source and model identifiers, alternative membership,
pair costs, assignment table, rejection reasons, tolerances and expected
versus observed results under the [evidence workflow](validation_collection.md).
Use the existing native comparison only within its declared scope.
Evaluate the proposed costs in case studies before choosing a public
API. Molecular preparation and transforms belong to MolSysMT, model
comparison to PharmacophoreMT and generic kinetics to Metabasis.
