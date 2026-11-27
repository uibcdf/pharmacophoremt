---
summary: Open linked and detached pharmacophores with MolSysViewer and preserve palette and dependency diagnostics.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/193
status: resolved
opened: 2026-11-24
closed: 2026-11-26
severity: medium
verification: measured
area: [viewer, addon, dependencies]
guard: tests/test_molsysviewer_pharmacophoremt_addon.py::test_show_draws_cached_sites_with_the_requested_palette
normative: docs/content/cookbook/viewer_addon.md
blocked_by: []
supersedes: []
---

# Pharmacophore.show viewer dispatch

The original linked call passed an undeclared `standardize` option to
MolSysMT and sent the resulting view to the NGLView renderer. The addon
redesign in `23bfbae` switched linked models to the public MolSysMT
factory with `viewer="MolSysViewer"` and uses the addon's renderer.
A detached model opens an empty MolSysViewer canvas. Both routes accept
the existing positional color palette.

The missing-viewer control at `1f6f657` reached the MolSysMT diagnostic
for a linked model and the PharmacophoreMT diagnostic for a detached
model. Both routes now enter through PharmacophoreMT's existing
DepDigest guard. The fresh-process control blocks MolSysViewer before
import and verifies `PHMT-E001` and its installation hint in both cases.
The initial failing Receptor run
`3fec7a2ddb884d27a560b5d22b11c248` has event digest
`0a3c9877a1a1faaee9e4007c86e6985f217176ef24bee7d28abd407df6266497`.

The native source test opens a cached model on an empty canvas and on
a prepared three-atom propane system. It checks the literal palette
colors, exact centers and radii, original source coordinates and the
detached model's empty molecular canvas. The separate linked ligand
control builds an aromatic query on the view and evaluates it against
the original ligand.

The contract, addon and reference-ligand modules passed 98 cases in
51.89 seconds on Python 3.14.10 in `MolI_dev@3.14` with MolSysViewer
`44893ded` and MolSysMT `be9aadc06`. There was one existing legacy H5MSM
warning. Peak process RSS was 510,932 KiB with one allowed CPU, one
numerical thread and a 3 GiB per-process address-space limit.
The Receptor run `a5e34c8ecf8d457ab2cd332199db5144` has event digest
`fa7afa33315fa49150c7279b9605e39f9e4f8470b182bc7315959de5ade0c5ef`.
The four-file code and test patch against `1f6f657` has SHA-256
`7771967f3854838b78324aa6c779936a05c0e745072767faa660f1a6f1808220`.

In a separate Chromium 158.0.8127.36 run inside Jupyter, the Case H
notebook started with the linked `Pharmacophore.show()` route and
displayed its original system and overlay. Subsequent panel actions
imported and displayed the verified hypothesis, remounted, and retained
the linked view. The browser reported zero page errors. Peak observed
process-family RSS was 2,176 MiB under the 3 GiB monitored threshold,
on one logical CPU with one numerical thread. The receipt SHA-256 is
`b46146c0215463e8fae6a75fe65ecd9b0d6eb5a153c5a222ad2d3103f7c6f3e4`.
[Case H control](../viewer_addon_workflow.md#open-the-saved-bindingsite-case-h)

Full-candidate source and installed checks remain in
[Forgejo #41](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41).
