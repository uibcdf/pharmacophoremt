# Vision and scope

Reviewed 2026-12-27. PharmacophoreMT helps a user build, inspect and test
a pharmacophore hypothesis. The user should be able to trace an answer back
to a structure, a chemical state, its assigned features and the criteria that
accepted or rejected it. The [scientific review](pharmacophore_strategy.md)
sets priorities across ligand, complex and receptor workflows. The
[capability inventory](capability_inventory.md) records their current limits.

## Immediate scientific objective

Measure what each site contributes when candidates stay fixed. In the
[CDK2 comparison](../docs/content/validation/cdk2_fixed_sites.md) none of
the 18 directed matches was close to its reference. The next [guided
and expert task](pharmacophore_strategy.md#order-of-work-and-acceptance)
should let users inspect why a pose matched and how the choice of sites
affected selection.
PharmacophoreMT can also align supplied conformers to a query independently
of docking. BindingMT owns exploration and refinement of binding poses.

The [receptor studies](pending_proposals/qualify_receptor_screening_studies.md)
have a separate biological objective. The ERα study and the proposed
BRD4 BD1 study still need source and assay admission, leakage controls,
baselines and a plan for reporting failures and uncertainty. Geometric
coverage alone cannot establish affinity.
Negative or inconclusive findings are valid outcomes.

Public 0.4.0, the [internal 0.9.0 validation](evidence/manual_ci_090_20261203.json)
and later development source have separate qualification. Follow the
[checkpoint](checkpoint.md) and the [accepted 0.x plan](roadmap.md#accepted-destination-a-mature-pre-10-0x)
for next steps and delivery criteria.

## Design principles

On 2026-11-06 the maintainer reaffirmed the goals of powerful pharmacophore
methods, measured performance, an intuitive workflow and a coherent public API
for users who need detailed control. Quality takes precedence over a fixed
delivery date.

Provide a short guided workflow with inspectable settings and results.
Expose the same scientific operations as documented, composable public tools.
Expert control must include the choices that affect the answer, such as feature
definitions, chemical preparation, conformer coverage, query constraints, finite
search budgets, scoring and failure handling. Convenient defaults need explicit
meaning and reproducible provenance.

For public-library support, compare established tools and workflows before
committing to the API or an indexing strategy. Use the
[workflow survey](pharmacophore_library_workflow_survey.md) and #108 to derive
requirements, alternatives and experiments. Measure library build/preparation,
storage, query latency, throughput and memory separately under declared inputs
and scientific criteria. A fast incomplete calculation and an indexed search
over a prepared library have different scope. Raw timing alone cannot choose
the design. A tiny demonstration does not establish large-library performance.

- MolSysMT owns molecular forms/formats, inspection, preparation, chemistry,
  state/identity maps and general molecular calculations. PHMT owns pharmacophore
  construction, constraints, matching and interpretation. Propose missing
  reusable molecular capabilities upstream.
- Keep prepared inputs, explicit profiles, structures, units, finite budgets
  and alternative hypotheses visible. Preserve essential sites, weights and
  exclusion semantics.
- Separate feature kinds from geometric shapes, with support declared per
  builder, evaluator and serializer. Extensions need contracts and evidence.
- Retain inputs, source/provider identities, failed/partial results, original and
  evaluated denominators and actual attribution. Software controls alone do not
  establish biological validation.
- Use ArgDigest, SMonitor, DepDigest, PyUnitWizard and optional Ackredit at their
  owned boundaries. Check each [component handoff](pharmacophore_strategy.md#where-a-new-operation-belongs)
  against its actual provider contract and receiving evidence.

See [core architecture](core_architecture.md) and
[testing/validation](testing_and_validation.md). The
[viewer addon plan](viewer_addon_redesign_plan.md) describes authoring and
scientific workflows in the PharmacophoreMT panel and Python, with separate browser qualification.

## Longer-term directions

Each of these research directions needs its own acceptance evidence.

| Direction | Intended question | Required future work |
| --- | --- | --- |
| [Dynamics and kinetics](pharmacophore_msm_plan.md) | Do the changing pharmacophores themselves form metastable states? | Reproducible state trajectories, independent kinetic validation and a test of representative selection for screening |
| Specialized modeling | How should peptide, macrocycle, covalent or water-dependent hypotheses be evaluated? | Domain constraints and provider-owned molecular preparation |
| AI/data representations | Which graph, tensor or spatial representations support useful downstream models? | Representation semantics, leakage controls, benchmarks and validation |
| Electronic enrichment | When do electronic observables improve a hypothesis? | Reusable provider calculations, quantity/provenance contracts and controlled comparisons |
| Flexibility/visualization | How should structural uncertainty and interaction inform interpretation? | Owning-component delivery, receiving and scientific/UI evidence |

The [roadmap](roadmap.md) ties scope and version decisions to measured progress.
