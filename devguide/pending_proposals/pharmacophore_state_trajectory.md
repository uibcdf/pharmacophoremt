---
summary: Reproduce segmented transition counts directly from pharmacophore observations.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/202
status: open
opened: 2026-12-27
closed:
verification: inspected
area: [modeling, dynamics, validation]
guard:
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

Start with two synthetic native pharmacophores in a common coordinate
system. Give them the same positive features and different exclusion
locations, far enough apart for the declared tolerance to distinguish
them. Include a typed directional feature and an asymmetric arrangement
to fix orientation. Freeze both references, units, tolerances and the
mapping of labels 0 and 1 before reading the series. Build the input
from model copies in the indicated order. Supply the expected labels
only to the independent checker.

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

## Why

The first two series share a one-step graph but have different direct
two-step counts. Powers of the same empirical matrix predict the same
result for both. A graph alone cannot recover the observation needed
to check that prediction. [Metabasis #5](https://git.uibcdf.org/MolI/metabasis/issues/5)
shares this control without importing molecular concepts.

## What is measured and what is assumed

The table gives arithmetic expectations. The native trajectory replay,
provider integration and kinetic inference have yet to run. The existing
[187L evidence](../dynamics_and_msm.md#shared-187l-result--2026-12-27)
covers construction and alignment only.

## Alternatives and refuted paths

Removing exclusions makes the two initial observations geometrically
identical. Use that as a deliberate loss of information. Assigning
protein cluster labels first belongs to the separate conformational
comparator. Counting one transition between hypotheses of a single
frame would manufacture elapsed time.

## Scope and exclusions

This proposal ends at the reproducible synthetic graph. Longer apo MD,
a fitted partition for real observations, metastability, screening and
any public interface need their own evidence.

## Acceptance criteria

- Reopen the models without molecular data and recover all three
  tables. Replace the unrelated protein labels and repeat. Check a
  common rigid transformation of references and observations, changed
  units, feature order and duplicated or permuted alternatives.
- Verify one novel model outside both tolerances, a true tie, a valid
  empty model and a failed observation. Retain separate statuses and
  count no invented transition across an unknown. A singleton segment
  supplies one observation and no outgoing count.
- Split the third series immediately after its first two labels.
  Continuing the block must preserve the 1 to 1 transition. Starting
  an independent segment there must remove that transition. Check the
  original gap and replica boundary at both lags.
- Commit the small inputs and an independent regression test under
  the [evidence workflow](../validation_collection.md#source-of-truth-layout).
  Demonstrate actual provider replay with pinned revisions, attribution
  and a reconstruction command. An expected table alone cannot close
  this issue.
