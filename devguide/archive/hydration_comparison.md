---
summary: Compare spatial water labels with complete paths across four systems.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/210
status: resolved
opened: 2026-12-31
closed: 2026-12-31
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_hydration_comparison.py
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

## Measured comparison

2026-12-31 under [#210](https://git.uibcdf.org/MolI/pharmacophoremt/issues/210).
The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/ed466f6ee655decbff3ec930a22960b20ccea800/devguide/pending_proposals/hydration_comparison.md)
precedes this synthesis. Use the five input SHA-256 values in the
result to reopen the original measurements. The case records preserve
the source rights, preparation, independent checks and prior knowledge
for [Hsp90](hsp90_water_replacement.md),
[concanavalin A](cona_water_retention.md), [FKBP51](fkbp51_methyl_water.md),
[galectin paths](water_bridge_observations.md) and [galectin maps](galectin_hydration_sites.md).

The 1.2 Å Hsp90 site and contact tests agree in all 12 fits per site.
A short nitrile contact still fails the 120° approach in both analogues.
Concanavalin A has 8/16 whole-chain misses and 0/16 local misses at
1.2 Å. At 1.6 Å the nearest FKBP51 oxygen in 7APW gives 6/6 apparent
retentions relative to the 7APQ major position. Its water path to
Gln85 O fails in all six. Galectin has 2/20 apparent retentions in
each retrospective fit. A fixed-sphere decision is available at
2.45 ps even though all 24 learned maps leave O19261 unassigned.

For a paired crowding experiment prioritize 7APQ major A and 7APW.
The parent path begins at a water. A direct ligand hydrogen bond
has not been established. Keep the minor-position conflict and
independent starting hydrations separate. Retain galectin as the
explicit ligand bridge control. No production MD was run for this
comparison. No public water label has been selected.

[Worked example](../../docs/content/cookbook/hydration_comparison.ipynb) ·
[Validation](../../docs/content/validation/hydration_comparison.md) ·
[Producer](../../devtools/hydration_comparison.py) ·
[Evidence](../evidence/hydration_comparison_20261231.json) ·
[Checks](../../devtools/tests/scientific/test_hydration_comparison.py)

The [shared run](../dynamics_and_msm.md#geometry-and-kinetics-receipt--2026-12-31)
records both unit policies, source hashes, versions, attribution
and reproduction commands. Its relative path is
`phmt-geometry-kinetics-20261231.2RuVGseP/`. SHA-256 of
`SHA256SUMS` is
`baec4e879939bfc3e6e3047be2f2424e2e03c29abc75ac608cd0294ba3109c33`.
