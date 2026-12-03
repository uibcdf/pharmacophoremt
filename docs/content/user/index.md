# User guide

Start with [installation](../about/installation.md) and
[the scope of PharmacophoreMT](../about/what.md). The native workflows take
explicitly prepared molecular systems or cached pharmacophoric observations.
Choose the scientific route that matches the inputs you already have.

## Try the bundled query

With a current development installation, save and recover a small query
without downloading molecular data.

```python
from pharmacophoremt import demo, io

io.to_json(demo.pharmacophore, "example-query.json")
query = io.load("example-query.json")
print([site.features for site in query.interaction_sites])
# [['hydrophobicity'], ['hb acceptor']]
```

The query contains two synthetic spheres for inspecting native model fields.
The [reference-ligand recipe](../cookbook/reference_ligand.md) shows how to
construct and evaluate a query using a prepared ligand.

## Choose a modeling route

| Your starting point | Where to begin |
| --- | --- |
| One prepared ligand | [Reference-ligand query](../cookbook/reference_ligand.md) |
| Prepared aligned ligands | [Aligned consensus](../cookbook/aligned_consensus.md) and [clique hypotheses](../cookbook/aligned_cliques.md) |
| Prepared rigid unaligned ligands | [Rigid consensus](../cookbook/rigid_consensus.md) |
| Declared ligand–receptor interaction observations | [Observed-complex construction](../cookbook/complex_based_modeler.md) |
| Cached receptor features and explicit projection choices | [Structure-based hypotheses](../cookbook/structure_based_modeler.md) |

The historical modeling classes require explicit native choices and prepared
inputs. Each recipe explains the corresponding class or public tool contract.

## Evaluate, screen and retain evidence

- Inspect [saved feature archives](feature_archives.md) to page declared feature
  evidence while retaining original bytes and a pinned generation.
- [Capture new features](feature_capture.md) with their effective evaluation
  provenance, then save or archive them without repeating the requested families.
- [Retain features from prepared library records](prepared_library_features.md)
  through capture/archive/reconstruction, then run and recover fixed-frame
  screening with the retained query and export the complete saved results.
- Try the [feature-evidence exercise](feature_archive_exercise.md) to explore
  inspection, reuse, capture and native publication with small analytical inputs.
- Start with [chemical-library screening](chemical_libraries.md) to distinguish
  prepared-input support, the PubChem3D pilot and candidate libraries, then choose
  incremental or recoverable screening and its public expert composition.
- Read [constraint semantics](constraint_semantics.md) to interpret feature
  alternatives, shared participants, essential sites and construction defaults.
- Follow the [prepared workflow](../cookbook/prepared_workflow.md) to connect a
  query, model curation, saved formats and placed-pose evaluation.
- Use [prepared search](../cookbook/prepared_search_workflow.md) for rigid recovery
  and caller-supplied conformer frames. A search budget failure is not a negative hit.
- Use [model curation](../cookbook/pharmacophore_curation.md) to declare independent
  hypotheses, essential sites, weights and geometric tolerances.
- Use [retrospective validation](../cookbook/retrospective_validation.md) to rank
  resolved molecule results while keeping ties and failed calculations visible.
- Preserve the [scientific attribution](../cookbook/attribution.md) from the methods
  and data actually used, including when you save and reload a model.
- Exchange prepared [pharmacophore fields with RDKit](rdkit_interoperability.md)
  using explicit radii and a report of omitted fields.
- Read [enabled Pharmer points](pharmer_interoperability.md), preserving original
  point mappings and the declared limits of query interchange.
- Write [Pharmer JSON and LigandScout PML](pharmer_interoperability.md#write-pharmer-json-and-ligandscout-pml)
  with explicit reports for any projected query fields.

Lengths and angles have explicit units. Molecular preparation and transformations
are MolSysMT operations; the recipes identify the inputs the consumer must supply.
Geometric coverage alone does not establish affinity or activity discrimination.

```{toctree}
:hidden:

constraint_semantics
rdkit_interoperability
pharmer_interoperability
chemical_libraries
prepared_feature_reuse
feature_archives
native_feature_reuse
feature_archive_writing
native_feature_payloads
native_feature_archives
feature_capture
prepared_library_features
feature_archive_exercise
```

## Find examples and reference material

The [cookbook](../cookbook/index.md) is the task-oriented recipe catalog.
The [showcase](../showcase/index.md) groups existing workflows by what you can
inspect, and [validation and benchmarks](../validation/index.md) explains the
measured evidence and its limits. Use the [API reference](../../api/index.md)
for object and function signatures.
