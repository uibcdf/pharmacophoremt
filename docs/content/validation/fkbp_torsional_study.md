# Comparing finite torsional modes and direct angles on FKBP openings

The four-mode arm recovered two of eight observed Tyr openings
within 0.05 nm. The preregistered five-mode and five-angle
arms recovered one apiece, and the rotamer library recovered
none. A supplemental four-angle direct search also recovered
two. The two four-degree-of-freedom methods matched different
FKBP25 windows.

## Match three slots and the same clearance

Each main arm evaluates 24 structures per parent. The control
library contains the frozen joint Tyr–Asp rotamers. The
torsional arms apply signed directions at 15° and 45° maximum
changes. The full mode and direct arms include Tyr χ1, χ2
and hydroxyl plus Asp χ1 and χ2. The restricted arm holds
the internal hydroxyl angle fixed during backbone-aligned
sampling. The primary ranking keeps up to three admissible
tips separated by at least 0.025 nm and with clearance at
least +0.005 nm. A second library ranking preserves steric
order under the same filters.

All 1,728 generated structures preserve exterior coordinates
after pocket alignment, covalent bond lengths and boundary
valence angles within the registered tolerances. The separate
contact filter admits 570/576 direct, 576/576 full modal and
570/576 restricted modal structures. The frozen library has
416/576 admissible structures.

## Compare the same 500 ps windows

Eight of 24 windows have a qualifying Tyr opening. Count
the pharmacophore class only when it matches the same frame
as a spatial hit.

| Arm | Spatial hits at 0.05 / 0.10 nm | Same-frame class hits at 0.05 / 0.10 nm | Alerts in 16 windows without an opening |
| --- | ---: | ---: | ---: |
| Clearance-ranked library | 0 / 3 | 0 / 1 | 16 |
| Steric-ranked library | 0 / 3 | 0 / 1 | 16 |
| Direct, five angles | 1 / 3 | 0 / 0 | 16 |
| Modes, five angles | 1 / 3 | 0 / 2 | 16 |
| Modes, hydroxyl torsion fixed | 2 / 4 | 0 / 0 | 16 |
| Supplemental direct, hydroxyl torsion fixed | 2 / 4 | 0 / 0 | 16 |

The 0.025 nm sensitivity check gives no hits. Both restricted
approaches match the FKBP12 R3 80 ns window. The mode arm also
matches FKBP25 R2 65 ns, and the supplemental direct arm
matches FKBP25 R2 35 ns. No arm matches the whole directional
class at the primary radius. A proposed clear position in
every window leaves the timing question unresolved.

## Reuse the structures as development evidence

The restricted mode arm passes the registered comparison
against the five-angle direct and library controls on these
previously observed trajectories. Holding the hydroxyl angle
fixed in the direct control reaches the same aggregate results.
Keep both as coordinate-generation alternatives. The different
matched windows warrant an independent comparison at fixed
proposal budgets.

[Run the cookbook](../cookbook/fkbp_torsional_study.ipynb) ·
[Protocol and findings](https://git.uibcdf.org/MolI/pharmacophoremt/issues/228).
