---
summary: Compare spatial water labels with complete paths across four systems.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/210
status: active
opened: 2026-12-31
closed:
verification: asserted
area: [modeling, validation]
guard:
normative: devguide/hydration_design_plan.md
blocked_by: []
supersedes: []
---

# When is a positional water label misleading?

## Question and controls

Use the [pre-existing evidence](../hydration_design_plan.md#delivery-sequence)
without adjusting thresholds to match the results. At each original
fit and radius compare membership of the relevant oxygen with contacts
to the original partners. Count disagreements within each system,
including the direction of disagreement. Keep absent modeled waters
distinct from unknown chemistry and from unassigned MD observations.
Keep the second Hsp90 site, alternate positions and secondary FKBP51
comparison identifiable. Retain the real time axis in galectin.
There is no combined error rate across dependent fits or structures.

## Acceptance

Publish input digests, an offline comparison, regression checks and a
worked example. Separate direct contacts, chemical roles and conflicts
from path continuity. Name a candidate pair for dynamic follow-up
and the main ambiguity to resolve before simulation. This retrospective
analysis is conditional on the original measurements and rights.
It cannot rank ligands or attribute free energy.
