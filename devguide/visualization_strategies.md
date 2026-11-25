# Visualization Strategies

The [addon redesign and implementation plan](viewer_addon_redesign_plan.md)
owns the current development direction. This page preserves the earlier
visualization proposals and the October delivery checkpoint. See the
[capability inventory](capability_inventory.md) for delivered scope.

## Delivered contract — 2026-10-13

The minimal addon is bundled in the `pharmacophoremt` distribution as
`molsysviewer_pharmacophoremt`, with a `molsysviewer.addons` entry point.
It reads an attached cached native model, summarizes its features and renders
spherical sites through the public viewer shape API. Exact owned-tag clearing,
explicit input/error feedback and frontend teardown are delivered under #56/#59.
See the [maintained workflow and measured scope](viewer_addon_workflow.md).

General molecular work belongs to MolSysMT. Host navigation, transport and
general visualization belong to MolSysViewer. At the October checkpoint,
shape-only addon navigation was blocked by MolSysViewer #240 under historical
PharmacophoreMT #58. The redesign plan calls for receiving the newer host
contract. Installed and public matrices, session persistence and hardware or
Qt remain separate acceptance work.

The plans and naming table below retain earlier design proposals. Vectorized
bulk transfer, site editing, molecular recognition context actions and labels
are not advertised addon capabilities. The current integration does not require
the historical proposed API renaming as a prerequisite.

## Earlier design proposals

## Strategy 1: Programmatic Native Bridge
*Target: Power users and developers working in Jupyter Notebooks.*

The core `Pharmacophore` class will implement a direct bridge to the Mol* engine via MolSysViewer.

### Implementation Plan:
1. **Vectorized Data Transfer**: Implement `Pharmacophore.add_to_molsysviewer(view)`. Instead of drawing sites one by one, it will prepare a single payload containing centers, radii, and directions for all sites.
2. **Dynamic Updates**: Ensure that if the pharmacophore is modified in Python, the viewer can update the specific "layer" or "tag" without reloading the whole scene.
3. **Smart Defaults**: Automatic mapping of `InteractionSite` features to the official `PHARM_COLORS` of the Suite.

## Strategy 2: Specialized UI Add-on (`molsysviewer-pharmacophoremt`)
*Target: End users performing interactive analysis and modeling.*

A dedicated Python package that extends the MolSysViewer interface with specific GUI components.

### Implementation Plan:
1. **Interaction Panel**: A side panel to list all `InteractionSites`, toggle their visibility by type, and adjust global parameters (e.g., "Show only essential sites").
2. **Contextual Actions**:
    - Right-click on a ligand: *"Generate Complex-Based Pharmacophore"*.
    - Right-click on a pocket: *"Extract Structure-Based Projections"*.
3. **Interactive Labeling**: Linking 3D glyphs to their biological origin (residues/atoms) via Mol* tooltips.

## Proposed Changes for MolSysViewer API

To maintain consistency with the new **InteractionSite** terminology, we propose the following changes to the `molsysviewer.shapes` module:

| Current Method | Proposed Method | Justification |
| :--- | :--- | :--- |
| `add_pharmacophore_features` | `add_interaction_sites` | "Feature" now refers only to the chemical identity. The visual glyph represents the whole "Site". |
| `PHARM_COLORS` | `INTERACTION_COLORS` | Align with the new naming convention. |

**Historical proposal status:** This table is not a current API inventory or
a blocker to the delivered addon. Further general viewer capabilities belong
in MolSysViewer proposals, with linked consumer evidence.
