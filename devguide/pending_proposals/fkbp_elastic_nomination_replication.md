---
summary: Compare elastic receptor nominations with fixed-ring probes and qualify independent FKBP MD inputs.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/226
status: partial
opened: 2027-01-01
closed:
verification: measured
area: [modeling, validation, elastnetmt]
guard: devtools/tests/scientific/test_fkbp_elastic_nomination.py
normative: devguide/fkbp_elastic_nomination_sequence.md
blocked_by: []
supersedes: []
---

# Compare elastic receptor nominations before independent validation

The [development receiver](../archive/fkbp_receptor_nomination.md)
retained all 24 windows. The fixed-ring rule chooses the angular
limit in 22 cases and has no hits among eight observed openings
at 0.05 nm. Guided torsions reach every nominated location at
this radius. Use the fixed-ring nominations and the steric
library as baselines when comparing targets from alternate
receptor structures.

## Development decision

Use the public ElastNetMT sampling API and frozen homologous
Cα maps. Include an equal-budget unguided elastic control.
Vary the Tyr donor position and the motion of its nearby
environment. Report donor O, O–H direction and Asp motion
for each candidate. Match the number of proposed structures and
ranked pharmacophore slots. Let the policy abstain based on
declared physical and geometric checks. Freeze the nomination
rule and abstention criteria on development data before reuse.
Keep the existing 500 ps receiver and class metric unless a
new protocol declares a physical reason to change them.

## Independent input qualification

Seek new apo FKBP12 and FKBP25 production replicas with
independent seeds and equilibration. Retain chemical states,
sequence and atom correspondence, solvent and simulation
metadata, periodic box or preprocessing evidence, and the
publication or generation record. Prefer the same 10 ps cadence
and complete 500 ps windows. Prefer exchanging a parent-only
package and a separately held trajectory or outcome package.
Choose the family mapping, controls, slots and thresholds
before inspecting future frames.

The local FKBP trajectory inputs come from the previously
inspected [ATLAS collection](https://doi.org/10.1093/nar/gkad1084).
No additional matched input was located during the development
increment. [mdCATH](https://doi.org/10.1038/s41597-024-04140-z)
publishes 1 ns snapshots, which cannot resolve this 10 ps
two-frame criterion. If an external archive lacks homologous
inputs at the agreed cadence, produce new explicitly solvated
replicas with the registered preparation, seeds and timing
instead. Use crystal structures and solution ensembles only for
their distinct static or structural transfer endpoints.

## Development result and next decision

The [2027-01-01 experiment](../fkbp_elastic_nomination_results.md)
retains all 24 structures per arm and case. Neither Cartesian elastic
arm proposes an admissible open point. The single shared nomination
allows an open local proposal in a window without an observed
opening. The rule remains a development baseline.

The [finite-torsion benchmark](../archive/fkbp_torsional_study.md)
extends the API check to 24 parents. Both methods holding the
hydroxyl rotation fixed recover two of eight openings at
0.05 nm. The two methods reach different FKBP25 windows.
Every method alerts in all 16 no-opening windows. Retain both
geometric alternatives for a matched independent comparison.
Separate validation still needs qualified MD data and a receiving handoff.
The local OpenMM CPU platform initializes. No accessible CUDA
device or callable GROMACS was found on the workstation during
the development run. No production trajectories were generated.
