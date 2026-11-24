---
summary: Verify progress and paired score interpretation for an archived screening run and linked children.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/184
status: resolved
opened: 2026-11-23
closed: 2026-11-23
verification: measured
area: [screening, recovery, documentation, analysis]
guard:
normative: docs/content/cookbook/saved_run_comparison.md
blocked_by: []
supersedes: []
---

# Comparing an archived and linked screening run

The [new recipe](../../docs/content/cookbook/saved_run_comparison.md#compare-an-archived-run-with-its-linked-run)
shows how to inspect the parent link, saved identities and progress without
labels. Paired analysis uses the existing `compare_screening_runs` operation
with caller-supplied labels and explicit mappings for each arm. The recorded
configuration remains part of each detached summary. This increment belongs to
[Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38).

## Exercise on 2026-11-23

The checks use the same retained store copies from [Forgejo #183](https://git.uibcdf.org/MolI/pharmacophoremt/issues/183).
Input bytes match the original receipt. The source difference is in the results
companion. Original and linked configurations agree on query, manifest and
ordered work hashes. An independent SQLite read confirms the counts.

| Saved run | Evaluated | Pending | Scored originals shared in a parent/child pair |
| --- | ---: | ---: | ---: |
| Original | 1 | 1 | 1 |
| Guided child | 2 | 0 | 1 |
| Expert child | 2 | 0 | 1 |

Both pairs use one shared score of 1.0 on each side. The synthetic labels leave
one label class in that intersection and paired AUC/BEDROC deltas remain
`None`. The synthetic EF delta is zero. The second original item remains
pending with `None` outcome and score. The recipe rejects a sibling pair as a
parent and child and refuses an incomplete mapping. All three saved stores
retain their original hashes with molecular reads and pose evaluations blocked.

The original example, the new examples, 107 selected source tests and strict
offline HTML passed. The [receipt](../evidence/prepared_linked_comparison_20261123.json)
records the two checked pairs, resource limits and retained originals. The
checked case uses synthetic labels and one editable source context.
