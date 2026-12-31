---
summary: Reproduce segmented transition counts directly from pharmacophore observations.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/202
status: resolved
opened: 2026-12-27
closed: 2026-12-31
verification: measured
area: [modeling, dynamics, validation]
guard: devtools/tests/scientific/test_pharmacophore_state_trajectory.py
normative: devguide/pharmacophore_msm_plan.md
blocked_by: []
supersedes: []
---

# A trajectory of pharmacophoric microstates

## What

The first deliverable of the [research plan](../pharmacophore_msm_plan.md)
is a small replayable graph. A reader must be able to recompute the
labels and counts from the saved 3D models, the time and validity records
and the frozen assignment rule, with molecular coordinates withheld.

## How

Construct the [four synthetic native hypotheses](../pharmacophore_space.md#synthetic-examples-with-known-answers)
in one coordinate system. Preserve the original steric pair. Replay
each ordered series below with the following mappings in separate runs.

| Variable | Label 0 | Label 1 | Expected to distinguish the labels |
| --- | --- | --- | --- |
| Exclusion position | P00 | P01 | Steric and joint views |
| Chemical role | P00 | P10 | Chemical and joint views |
| Both together | P00 | P11 | All three views |
| Pairing of alternatives | {P00, P11} | {P01, P10} | Joint view only |

Freeze the two references per run, units, tolerances and labels before
reading the series. For the proposed synthetic costs, a joint assignment
radius strictly between zero and 1/6 separates all four pairs. Build
the input from copies in the indicated order. Give the expected labels
only to the independent checker. A view in which both prototypes coincide
must report indistinguishability. Never break that tie using model IDs.

For each time retain the complete model or unordered alternatives, its
identifier, replica, segment, time, validity and assigned label or reason.
Keep molecular provenance separately. Stream the labels to
[Metabasis](https://git.uibcdf.org/MolI/metabasis/src/commit/887cfe53baa06b8d127bdf4a4bbaeb79837ad20b/devguide/TRANSITION_NETWORK.md)
at a common sampling interval. Check the graph against direct enumeration
of ordered pairs in the original segments. Keep the original series
available for longer lags.

### Expected counts

Count all overlapping pairs without wrapping. Rows are origins and
columns are destinations in order 0, 1. The slash starts an independent
replica. A dash represents one unknown observation and breaks a segment.

| Series | Observations (0, 1) | One-step counts | Two-step counts |
| --- | --- | --- | --- |
| `001100110` | (5, 4) | `[[2,2],[2,2]]` | `[[0,4],[3,0]]` |
| `000101110` | (5, 4) | `[[2,2],[2,2]]` | `[[2,2],[1,2]]` |
| `011-00/101` | (4, 4) | `[[1,2],[1,1]]` | `[[0,1],[0,1]]` |

### Compare with the provider

Use [TransitionNetwork](https://git.uibcdf.org/MolI/metabasis/src/commit/887cfe53baa06b8d127bdf4a4bbaeb79837ad20b/devguide/TRANSITION_NETWORK.md)
at the recorded revision for adjacent pairs. Use separate trajectories
for replicas and `-1` for an interior gap. Extend the last trajectory
only when the next block continues the same segment. Read counts by
(source, destination). The matrix convention here puts sources in rows.
For trajectory input alone, node weights count eligible origins.

- The first two series have (5, 4) observations, (4, 4) origins at
  one step and (4, 3) at two steps.
- The third has (4, 4) observations, (3, 2) origins at one step and
  (1, 1) at two steps. Check two transitions from 0 to 1 and one
  from 1 to 0 at lag one. This catches an accidental transpose.

For a check at lag k, split at every gap and replica boundary **before**
selecting offsets. In each continuous segment feed every nonempty
subsequence starting at offsets 0 through k − 1 with stride k as an
independent trajectory to the same fresh graph for lag k at
`dt = k Δt`. Together their
adjacent edges count every allowed lag-k pair exactly once. Keep the
original segments for observation counts. A single stride starting
at zero would miss origins. Changing `dt` alone preserves adjacency.

Compare with direct enumeration in the original series. This is a
proposed check via the graph interface. Keep general support for
lagged analysis in [Metabasis #5](https://git.uibcdf.org/MolI/metabasis/issues/5).

## Why

The first two series share a one-step graph but have different direct
two-step counts. Powers of the same empirical matrix predict the same
result for both. A graph alone cannot recover the observation needed
to check that prediction. [Metabasis #5](https://git.uibcdf.org/MolI/metabasis/issues/5)
shares this control without importing molecular concepts.

## What is measured and what is assumed

The table gives arithmetic expectations. The [first analytical controls](../pharmacophore_comparison_audit.md#analytical-controls)
reopened the four native hypotheses from JSON, verified the expected
costs in this restricted geometry and tested which pairs survive each
view. The [three assignment approaches](../pharmacophore_space.md#three-ways-to-assign-microstates)
also ran on the same six two-point models. Their sensitivity to grid
origin and distance bins is part of the control.

Next retain the per-occurrence records, project the three segmented
series and check actual labels and counts independently. Keep the fixed
reference replay as the counting control. Replay the alternate partitions
with their own predicted merges and gaps. The complete trajectory replay,
provider integration and kinetic inference have yet to run. The existing
[187L evidence](../dynamics_and_msm.md#shared-187l-result--2026-12-27)
covers construction and alignment only.

## Alternatives and refuted paths

Dropping exclusions collapses the first pair. Dropping the positive
features collapses the second. Both single views collapse the last
pair. These are deliberate information losses. Assigning protein cluster
labels first belongs to the separate conformational comparator.
Counting transitions between hypotheses within one observation would
manufacture elapsed time.

## Scope and exclusions

This proposal ends at the reproducible synthetic graph. Longer apo MD,
a fitted partition for real observations, metastability, screening and
any public interface need their own evidence. The [two-basin control](../pharmacophore_msm_plan.md#four-pharmacophores-and-two-basins)
uses the same native models in a subsequent study. It emits one model
per time and keeps the grouping hidden during basin discovery.

## Acceptance criteria

- Reopen the models without molecular data. Recover the three rows of
  expected counts for each distinguishing view. Verify the predicted
  collapses. Replace the unrelated protein labels and repeat. Check
  common rigid transformations, units, feature order and duplicated
  or permuted alternatives.
- Verify one novel model outside both tolerances, a true tie, a valid
  empty model and a failed observation. Retain separate statuses and
  count no invented transition across an unknown. A singleton segment
  supplies one observation and no outgoing count.
- Split the third series immediately after its first two labels.
  Continuing the block must preserve the 1 to 1 transition. Starting
  an independent segment there must remove that transition. Check the
  original gap and replica boundary at both lags. Verify totals of
  five and two pairs under continuation and four and one after the
  split. Check occupancy and orientation as [specified above](#compare-with-the-provider).
- Check the [masked transition example](../pharmacophore_msm_plan.md#missing-observations-and-transition-bias).
  Preserve the reason for losing C and show which eligible pairs were
  removed. Keep the longer censoring experiments in the research plan.
- Commit the small inputs and an independent regression test under
  the [evidence workflow](../validation_collection.md#source-of-truth-layout).
  Demonstrate actual provider replay with pinned revisions, attribution
  and a reconstruction command. An expected table alone cannot close
  this issue.

## Measured comparison

2026-12-31 under [#202](https://git.uibcdf.org/MolI/pharmacophoremt/issues/202).
The [shuffled input](../evidence/pharmacophore_observations_20261231.json)
contains 108 observations linked to four native models. Its SHA-256
is `c276bb2ecf44704aacd4b06ec426f7754275a00095d9a49a1bc8bfb7cb3450ce`.
Each trace links the per-replica observation IDs to labels in time
order. The radius is 1/12. Distinct chemical roles occupy fixed
integer-pm centers and each pair of exclusions coincides or is
disjoint. This makes the exact fixture costs applicable.

Of 108 case, series, view and method combinations, 72 distinguish
the two named references and 36 leave them indistinguishable.
The distinguishing assignments reproduce all three tables above
through Metabasis and an independent window count. Results are
stored once per common graph. The continuation check gave 5 and 2
pairs. Restart gave 4 and 1. One singleton supplied no origins.
C outside the vocabulary removed AC and CB at lag one and all
three pairs at lag two. Empty, failed and unseen observations
remain distinct. For a deliberate tie we widened the radius to
1/2 for one equally distant set of alternatives.

The tests reverse the input and feature order, duplicate and permute
alternatives, introduce unrelated protein labels and transform
centers and directions with a common rotation and translation.
They invert the known transform before comparison. Native JSON keeps
nm lengths under either runtime length policy.
[Metabasis #5](https://git.uibcdf.org/MolI/metabasis/issues/5)
tracks generic lag support. The [subsequent kinetic experiment](pharmacophore_basins.md)
uses separate seeded observations.

[Worked example](../../docs/content/cookbook/pharmacophore_state_trajectory.ipynb) ·
[Validation](../../docs/content/validation/pharmacophore_state_trajectory.md) ·
[Producer](../../devtools/pharmacophore_state_trajectory.py) ·
[Evidence](../evidence/pharmacophore_state_trajectory_20261231.json) ·
[Checks](../../devtools/tests/scientific/test_pharmacophore_state_trajectory.py)

The [shared run](../dynamics_and_msm.md#geometry-and-kinetics-receipt--2026-12-31)
records both unit policies, source hashes, versions, attribution
and reproduction commands. Its relative path is
`phmt-geometry-kinetics-20261231.2RuVGseP/`. SHA-256 of
`SHA256SUMS` is
`baec4e879939bfc3e6e3047be2f2424e2e03c29abc75ac608cd0294ba3109c33`.
