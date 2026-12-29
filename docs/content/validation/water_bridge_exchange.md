# Does a water bridge survive molecular exchange?

In the [worked example](../cookbook/water_bridge_exchange.ipynb), two
different waters connect the same ligand donor to the same receptor
acceptor in successive structures. The site stays occupied when one
hydrogen bond is broken. This lets us test three different questions
against [expectations recorded before execution](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/68b1786ee82374259de63a98a93acc7394a3eb54/devguide/pending_proposals/water_bridge_observations.md).

| Question | Observed structure indices | Result |
| --- | --- | --- |
| Does an oxygen occupy site S? | 0, 1, 2, 3, 6, 7, 8 | 7/8 |
| Does the ligand donate a hydrogen bond? | 0, 1, 2, 6, 7, 8 | 6/8 |
| Is there a complete path through S to the receptor? | 0, 1, 6, 7, 8 | 5/8 |

These are analytical counts in deliberately constructed geometries.
The conditional fraction with a path when S is occupied is 5/7.
There is no time axis, kinetic estimate or predicted binding effect.

## How to read the differences

- At indices 0 and 1 the oxygen index changes from 4 to 5. The
  ligand → S → receptor acceptor pattern survives.
- At 2 only the ligand donates to the water. At 3 only the water
  donates to the receptor. Joining these observations would invent a
  bridge. At 4 the site is empty. The two empty ligand models at 3
  and 4 are valid results.
- We withheld index 5, an exact copy of 0. Including it changes the
  occupied count to 8/9 and bridge support to 6/9.
- At 6 the ligand reaches both a receptor acceptor and a receptor
  donor through S. A third path joins only the two receptor endpoints.
  A replacement that preserves both ligand paths must donate and accept
  in the same geometry. At 7 only the acceptor role remains for the
  proposed group.
- At 8 the path contains two waters. The water at T makes the terminal
  contact with the receptor. Replacing the first water alone would leave
  a water-mediated contact.

Five ligand paths of order one occur in **four** structures. The
order-two query adds one structure. Overlapping paths count once per
structure in the combined support. Each path in the [measurement record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/water_bridge_exchange_20261228.json)
retains its ordered site pattern and original donor, hydrogen and
acceptor indices.

## Reproduce the control

The checkout contains the complete input generator and saved notebook
outputs. It builds 18 atoms using RDKit with explicit hydrogens. Two
ammonia molecules represent the ligand and receptor donors. Formaldehyde
provides a receptor acceptor. Both water molecules are neutral. These
are original synthetic coordinates with no external structure files,
random sampling, activity labels or downloads.

MolSysMT evaluates Baker–Hubbard hydrogen bonds (H–A distance below
0.25 nm and D–H–A angle above 120°) without periodic boundaries.
Each path requires all legs in one structure. S and T are fixed at
(0, 0, 0) and (0.26, 0.145, 0) nm. An oxygen must be strictly inside
0.08 nm. The example stops within 10⁻¹² nm of the boundary or on
ambiguous assignments. PharmacophoreMT builds the observed model from
individual hydrogen bonds at the ligand. The proposed roles are read
from the protein end of each path.

Run the notebook in order or use the [independent checks](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_water_bridge_exchange.py)
from the repository root in the [development environment](../about/installation.md)
with pytest, RDKit, NumPy, Matplotlib and MolSysMT with indexed water bridges.

```bash
python -m pytest devtools/tests/scientific/test_water_bridge_exchange.py
```

All eight checks passed. The tests compare saved text, hand-labeled
atom triples, ligand feature centers within 10⁻¹² nm and site patterns
under nm and angstrom policies. They also repeat detection after a
rigid move and reversal of atom numbering and structure request order.
Missing mappings and ambiguous sites stop the example.

## What can we check in a real complex?

The separate [galectin-3 exercise](../cookbook/galectin_water_inputs.md)
uses ten structures from [J. Choutka's simulation deposit](https://zenodo.org/records/20086271).
In the thiolactose example all 23,767 atoms have finite coordinates
in all ten structures. We verified the ligand's 45 elements and 46
bond endpoint pairs against the SDF and the 14,328 O–H bonds against
the 7,164 water groups. The [input review](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/water_bridge_observations.md#galectin-inputs)
records the recipe, versions, checksums and measured counts.

MolSysMT `950998d1` included the ligand in the protein selection.
The [updated reader](../cookbook/galectin_water_inputs.md#check-the-coordinates-and-the-ligand)
separates them. The raw carrier still lacks formal charges and
chemical bond information. Its result remains **unassessed**. The
[mapped follow-up](galectin_water_paths.md) uses a separately declared
chemical graph and checks both positive and negative observations.
[Trace a shared water](../cookbook/galectin_water_paths.ipynb) to see
how ligand features and terminal roles differ. A separate
[timed simulation](galectin_contact_series.md) captures a bridge
interruption. The synthetic example above provides a known exchange.

## Evidence and limits

Analytical control `water_bridge_exchange_20261228`, reviewed on
2026-12-28 under [#203](https://git.uibcdf.org/MolI/pharmacophoremt/issues/203).
Liliana M. Moreno-Vargas owns the review. The [execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/water_bridge_observations.md#measured-control)
identifies the development sources, provider version, execution limits,
source checksums and the portable Ackredit items and uses. The run used
Python 3.14.10. Recheck under a new identity after changing the
chemistry, geometry, site assignment or provider.

The synthetic example tests observation and role assignment. The real
example checks input readiness. Neither evaluates a ligand modification,
affinity, chemical feasibility, performance or an installed release.
The [hydration study](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/hydration_design_plan.md)
sets out how to check an actual solvated complex and test alternative
designs.
