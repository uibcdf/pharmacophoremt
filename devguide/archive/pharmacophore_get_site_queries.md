---
summary: Fix cached site selection and directional queries in Pharmacophore.get.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/191
status: resolved
opened: 2026-11-24
closed: 2026-11-24
severity: medium
verification: measured
area: [core, geometry, arguments]
guard: tests/test_pharmacophore.py::test_get_preserves_explicit_selection_order_and_live_sites
normative: docs/content/cookbook/cached_model_inspection.md
blocked_by: []
supersedes: []
---

# Cached site selection and properties

The old `Pharmacophore.get()` compared every selection to the literal string
`"all"`. NumPy index arrays triggered ambiguous truth-value errors. The
directional path passed a plain fallback list to PyUnitWizard for a sphere
without a stored direction. This raised in direct queries and in the cached
viewer batch.

The query now resolves explicit integer selections against the current native
site list, preserving index order, repeats, negative offsets and live site
references. It reports invalid selections and missing requested centers or
radii. Direction output uses a dimensionless zero vector for nondirectional
sites and the stored vector for directional sites. The center, radius,
direction and feature tuple order and the original feature-list identities
are preserved. The closed definition-owned contract digests boolean flags
and optional filter names while keeping the positional control.

## Evidence on 2026-11-24

The baseline reported 10 failures and three passes in the focused module.
The same guards and the broader selected scope passed all 212 cases after
the change. Tests exercise both control modes, nm and pm unit policies, mixed
geometry and the exact cached batch sent to a recording viewer double. The
manual example returns the same sites and properties across modes.

The [receipt](../evidence/pharmacophore_get_site_queries_20261124.json) records
source checks and strict offline HTML in `MolI_dev@3.14`. The
`add_to_molsysviewer()` wrapper still emits an ArgDigest warning for `tag`.
That wrapper and broader ecosystem adoption remain under
[Forgejo #40](https://git.uibcdf.org/MolI/pharmacophoremt/issues/40).
