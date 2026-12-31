# Comparing complete pharmacophores before assigning microstates

Audit of 2026-12-27 for [PharmacophoreMT #202](https://git.uibcdf.org/MolI/pharmacophoremt/issues/202).
The [experiments](../devtools/tests/scientific/test_pharmacophore_space.py)
use synthetic native models reopened from JSON. The [study design](pharmacophore_space.md#three-ways-to-assign-microstates)
keeps three approaches under evaluation. Each must give one decision per
observation, even when several alternative pharmacophores are available.

## What the existing tools answer

| Operation | Reuse | Limit for state assignment |
| --- | --- | --- |
| [Pharmacophore.similarity](../pharmacophoremt/pharmacophore.py) | Reproduce earlier scores. | The default greedy order gives 0.5 and 1 after swapping the same two inputs in the [regression test](../tests/test_symmetric_comparison.py). |
| [compare_pharmacophores](symmetric_model_comparison.md) | Maximum number of one-to-one matches, unmatched indices and symmetric Dice score in aligned coordinates. | A shared role and nearby centers suffice. Point and Sphere can match. Radius, weight and required status do not affect the score. Two empty models score zero. Directional sites and volumes are refused. |
| [get_distance_matrix](../pharmacophoremt/pharmacophore.py) | Inter-site lengths for a single model. | These distances survive a translation inside the aligned site. Retain roles and check position separately. A reflection also preserves lengths. |
| [get_aligned_feature_matches](../pharmacophoremt/modeler/aligned_consensus.py) | Type, angle and distance gates, followed by maximum cardinality and minimum summed distance. | Inputs are feature inventories. Donor vectors and aromatic axes have different symmetries. Summed distance and the largest displacement answer different questions. |
| [compose_pharmacophores](../pharmacophoremt/modeler/composition.py) | Detect conflicts when merging observations of the same participant. | Participant identity depends on supplying atoms. Its numerical tolerance protects representation consistency. A state may survive replacement of the supplying atoms. |
| [Pose evaluation](placed_pose_workflow.md) and [exclusions](../pharmacophoremt/modeler/excluded_volumes.py) | Check a ligand against a query and preserve steric vetoes. | Query acceptance is directional. A list of atom-centered spheres can change while its union stays fixed. |

Keep the existing contracts and defaults. A future general comparison belongs in
PharmacophoreMT, with explicit bounds on assignments, pairs of alternatives and
spatial work. Reuse supported numerical solvers. Retain the separate records of
unassessed inputs and incomplete enumeration. Dropping unsupported constraints
would change the observation.

## What we can borrow from the literature

| Precedent | Transfer to this experiment |
| --- | --- |
| [Zhou, Griffith and Gaeta (2014)](https://link.springer.com/article/10.1186/1471-2105-15-S16-S5) combine structural and chemical distances for hierarchical pharmacophore clustering. | Compare both contributions separately and together. Their structural alignment addresses a different question. Pairwise refitting could erase motion in an already aligned site. |
| [Polishchuk et al. (2019)](https://www.mdpi.com/1422-0067/20/23/5834) use pmapper signatures with binned interfeature distances to identify recurring pharmacophores in MD of complexes. | Compare repeated signatures with continuous matching. Preserve every time of occurrence when selecting representatives. |
| [Schuetz et al. (2018), GRAIL](https://pubmed.ncbi.nlm.nih.gov/30075621/) map interaction fields on spatial grids and analyze their changes in MD. | Test separate channels for roles and exclusions in aligned coordinates. Keep the whole pattern at each time before calculating any average. |
| [TeachOpenCADD T009](https://projects.volkamerlab.org/teachopencadd/talktorials/T009_compound_ensemble_pharmacophores.html) demonstrates k-means on feature locations by type. | This is a useful control for finding common sites. To group pharmacophores, give k-means one row per complete observation. |
| [Regular space clustering in PyEMMA](https://www.emma-project.org/latest/api/generated/pyemma.coordinates.cluster_regspace.html) places centers with a minimum separation before assigning observations. [Schubert and Rousseeuw](https://arxiv.org/abs/1810.05691) study clustering around medoids. | Compare covering the space at a fixed resolution with choosing a fixed number of observed representatives. Test sensitivity to input order and state count. |

The [earlier pmapper controls](pmapper_analytical_controls.md) already demonstrate
a match across a bin boundary and an incompatible pair inside the same bins.
The distance-bin experiment below uses one length. It does not reproduce a
pmapper signature or a GRAIL field. These precedents inform discretization.
The [kinetic tests](pharmacophore_msm_plan.md#3-count-transitions-and-look-for-basins)
remain necessary.

## Analytical controls

Run from the checkout with the scientific environment.

```bash
python -m pytest --receptor=llm devtools/tests/scientific/test_pharmacophore_space.py tests/test_symmetric_comparison.py tests/test_pmapper_control_oracles.py
```

### Is a perfect match sufficient?

At zero center tolerance a donor point scores 1 against either a point
allowing donor or acceptor, or a donor sphere of radius 50 pm. Both
queries have changed. Also consider a donor A, a hydrophobic site C
and the two-site model B containing both. For A–B, B–C and A–C,
`1 − Dice` gives 1/3, 1/3 and 1. The triangle inequality fails. The
[proposed graded cost](pharmacophore_space.md#chemical-opportunities)
has the same counterexample when common pairs have zero cost. Avoid
methods that require a metric unless their assumptions are established.

### Can a tolerance alone define a label?

Keep one hydrophobic point fixed and move a positive charge along x.
At 70, 100 and 130 pm the successive models pass a 40 pm cutoff and
the endpoints fail. Merging all connected neighbors would join them.
With the two endpoints as references, x = 99 and 101 pm are within
both radii but have different nearest references. At 100 pm there is
a tie. At 220 pm neither reference is within range. Distinguish all
four outcomes.

### Do three partitions agree?

Both point centers have y = z = 25 pm. The hydrophobic point stays at
x = 325 pm. Read the charge at x = 60, 70, 120, 130, 80 and 140 pm
in that order. This is an ordered mathematical example. The parameters
below are chosen for the control and have no molecular calibration.

| Method | Settings | Sequence up to relabeling | Changes between neighbors |
| --- | --- | --- | ---: |
| Nearest observed prototype | Enumerate the 15 medoid pairs and use a 40 pm radius | `001101` | 3 |
| [SciPy k-means](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.vq.kmeans2.html) | Two typed xyz triples per row, starts at (60, 140) and (60, 70) pm | `001101` | 3 |
| Typed Cartesian cells | Width 100 pm, origin at zero | `001101` | 3 |
| Same cells after shifting the origin | Shift 50 pm along each axis | `000000` | 0 |
| Internal distance bins | Width 100 pm, lower edge at zero | `000101` | 3 |

The optimal medoids and fitted centroids both occur at 70 and 130 pm
in this symmetric example. Only one scalar moves, so Euclidean row
distance equals the largest center displacement here. K-means converged
to the same groups after reversing input order and starting both centers
in the same group. Reversing site order and switching between nm and pm
standard units gave the same partitions across methods. Translating
both points by 100 pm changes the aligned
pattern while preserving the internal distance.

The shifted grid removes every apparent change. The internal bins
preserve the **number** of changes while moving the first switch by one
observation. Check which times change label in addition to counting states.

### Which alternatives coexist?

The [four hypotheses](pharmacophore_space.md#synthetic-examples-with-known-answers)
contain a directed donor, a hydrophobic sphere, a positive or negative
charge and one excluded sphere. All radii are 40 pm. The two possible
exclusion centers are 200 pm apart. This makes the union comparison
exact by inspection. The five expected cost triples were recovered using
the fixed roles and the disjoint or identical spheres.

For `{P00, P11}` and `{P01, P10}` the separate chemical and steric
costs are both zero. The joint cost is 1/6. Typed cells of width 100 pm
retain the difference when each exclusion stays with its own model.
Pooling the chemical and steric channels across alternatives loses it.
A four-column presence vector for complete patterns gives `[1,0,0,1]`
and `[0,1,1,0]`. K-means with those rows as initial centers preserves
the distinction when alternatives are repeated or reordered. This
tests information retention with a known vocabulary. Compressing these
rows to a single cluster gives four entries of 0.5, a vector never
observed. Discovery of the vocabulary on unseen data remains open.

For all four [reference pairs](archive/pharmacophore_state_trajectory.md#how),
the projected presence vectors, typed cells and a dimensionless
radius of 1/12 applied to each view's cost reproduced the predicted
separations and collapses. Coincident projected inputs were recorded
as indistinguishable. This checks the encoding before fitting any
partition on a trajectory.

### Scope of the follow-up studies

The 2026-12-28 review distinguishes the existing tests of encoding from
learning an assignment on independent observations. The four-pair
test compares input vectors. The six-point series and known crossed
alternatives exercise k-means. Neither establishes recovery of a slow
process. The [shared-exclusion example](flexible_receptor_plan.md#two-faces-with-shared-exclusions)
checks the generator's geometry and the [four-state process](pharmacophore_msm_plan.md#four-pharmacophores-and-two-basins)
tests what early clustering can lose. The [two faces](dynamics_and_msm.md#shared-exclusions--2026-12-31),
[segmented replay](archive/pharmacophore_state_trajectory.md#measured-comparison)
and [two-basin test](archive/pharmacophore_basins.md#measured-comparison)
now cover these exact inputs. At full resolution the three partitions
agree. The best two medoids drop chemistry, the 400 pm grid drops
exclusion position and two-center k-means gives an uneven split.
Continue with perturbations, uncertain assignments and matched masks.

The [verification record](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#pharmacophore-partitions--2026-12-27)
covers these small controls. No general solver for arbitrary shapes,
real trajectory partition, kinetic validation or screening gain follows
from the examples.
