---
summary: Preserve viewer-owned tags and explicit lengths in cached pharmacophore overlays.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/192
status: resolved
opened: 2026-11-24
closed: 2026-11-24
severity: medium
verification: measured
area: [viewer, geometry, arguments]
guard: tests/test_molsysviewer_pharmacophoremt_addon.py::test_cached_model_overlay_reaches_provider_with_explicit_lengths
normative: docs/content/cookbook/viewer_addon.md
blocked_by: []
supersedes: []
---

# Cached MolSysViewer overlay contract

`Pharmacophore.add_to_molsysviewer()` previously emitted an ArgDigest warning
for `tag`. It also stripped the units from the lengths it sent to the public
viewer method. The active MolSysViewer provider rejected the resulting bare
center array before producing a shape payload.

The wrapper now has closed definition-owned admission. It keeps the existing
positional arguments, forwards the original tag and sends explicit center and
radius quantities. The viewer applies its ordinary digestion and converts
the lengths to angstroms for display. Directions, feature kinds, model name
and empty-model behavior retain their contracts.

## Evidence on 2026-11-24

Seven focused baseline cases reproduced the wrapper or provider-boundary
failures. The same guards passed after the change. All 167 selected source
cases passed. Python-side cases use MolSysViewer's actual `ShapesManager` and
a recording transport to verify the wire payload from a pm configuration.
The manual example gives identical payloads with omitted, false and true
wrapper controls. This evidence covers the Python path.

The [receipt](../evidence/molsysviewer_cached_overlay_contract_20261124.json)
records source verification, exact viewer source identity and strict offline
HTML in `MolI_dev@3.14`. The separate linked-system failure in
`Pharmacophore.show()` is tracked in
[Forgejo #193](https://git.uibcdf.org/MolI/pharmacophoremt/issues/193).
Browser and installed/public qualification retain their separate scopes.
