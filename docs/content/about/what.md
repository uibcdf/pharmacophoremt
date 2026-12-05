# What is PharmacophoreMT?

PharmacophoreMT is an open-source Python library for pharmacophore modeling and
screening. You can build hypotheses from prepared molecular systems, compare
pharmacophoric features and evaluate how well a prepared molecular pose satisfies
a model.

## From chemical features to testable hypotheses

A pharmacophoric site combines a chemical feature with a spatial shape. Depending
on the selected workflow, you can retain orientation, source atom mappings,
weights, essential-site requirements and exclusion constraints. Saved models keep
their scientific definitions and original provenance.

| Task | What the current source provides |
| --- | --- |
| Build a query | Start from a prepared ligand, observed ligand–receptor interactions or complementary projections of cached receptor features. Add exclusions and curate site geometry, weights and required assignments. |
| Build and compare ligand models | Find consensus in prepared aligned or rigid unaligned ligands. Inspect supporting structures, atom correspondences and alternative hypotheses. |
| Evaluate prepared molecules | Check placed poses, search rigid placements or screen supplied conformers. Inspect geometric matches, missing essential sites, clashes, empty results and failures. |
| Work with prepared libraries | Capture and reuse feature inventories, run screening incrementally, resume from saved work and inspect resolved rankings. Examine assay-labelled cohorts with explicit treatment of ties and unscored cases. |
| Save and exchange results | Save native queries, inspections and screening evidence with their provenance. Read or write supported query fields in other formats with explicit interchange reports. |
| Inspect the result in MolSysViewer | Use the PharmacophoreMT panel under Add-ons to inspect model sites, saved rankings and available poses. |

The [case catalog](../showcase/index.md) lists the systems and workflows
that have been exercised. Use the [user guide](../user/index.md) and
[cookbook](../cookbook/index.md) for the corresponding inputs, tools and steps.
Check each recipe's version requirements against your installation.

## Molecular systems belong to MolSysMT

[MolSysMT](https://github.com/uibcdf/molsysmt) owns the molecular-system model,
preparation, selection, chemical recognition, coordinate manipulation and
transformations. PharmacophoreMT consumes prepared systems or cached observations
and makes decisions about pharmacophoric hypotheses and their evaluation.
Preparation, hydrogen geometry and conformer generation must be explicit
provider-supported input steps. They are not implicit consequences of building
a pharmacophore.

A geometric fit value measures the selected model's coverage. It is not a binding
affinity or an activity prediction. The [validation collection](../validation/index.md)
separates analytical controls, prepared chemical cases, biological questions and
computational comparisons.

## Project and contribution

PharmacophoreMT is developed within [UIBCDF](https://www.uibcdf.org/) and shared
under the [MIT license](https://github.com/uibcdf/pharmacophoremt/blob/main/LICENSE).
Use the [project repository](https://github.com/uibcdf/pharmacophoremt) to report a
problem or propose an improvement. See the [developer guide](../developer/index.md)
for contributor entry points and the [citation guide](citation.md) for software,
method and data references.
