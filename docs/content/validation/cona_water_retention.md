# Can a water move and still bridge a sugar?

**Yes.** In concanavalin A, the new arm of a modified sugar reaches
two of the protein partners of a water. A water still connects the
sugar to all three partners in every copy of the complex. A search
restricted to the original position can easily miss this connection.

[Run the offline comparison](../cookbook/cona_water_retention.ipynb)
and try changing the radius or the protein alignment.
[Kadirvelraj et al., 2008](https://doi.org/10.1021/ja8039663)
reported this case. We knew their interpretation when we
[specified the protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/e485771f535875af49307ce3bb37ed49d461a193/devguide/pending_proposals/cona_water_retention.md#protocol-from-the-original-sugar)
from the parent crystal. This is a retrospective test of how to
recognize retention.

## Follow the contacts first

Each crystal contains four copies of the protein, A through D,
paired with sugar chains E through H. In the [original complex](https://doi.org/10.1074/jbc.271.2.972)
the central mannose bears a hydroxyl on C2. In the derivative this
position bears a hydroxyethyl arm. Follow its terminal oxygen O8.
Count a path only if the **same water oxygen** comes within 3.5 Å
of the ligand oxygen and all three protein groups below.

| Crystal and ligand atom | Waters in protein order | To ligand O (Å) | To Asn14 ND2 (Å) | To closest Asp16 O (Å) | To closest Arg228 N (Å) |
| --- | --- | ---: | ---: | ---: | ---: |
| [1CVN](https://www.rcsb.org/structure/1CVN) MAN O2 | A268, B257, C256, D249 | 2.37–2.58 | 2.54–2.82 | 2.61–2.90 | 2.76–3.45 |
| [3D4K](https://www.rcsb.org/structure/3D4K) H1M O8 | A390, B279, C448, D297 | 2.69–2.97 | 2.64–2.82 | 2.52–2.65 | 2.92–3.14 |

These are author chain and residue identifiers. The closest terminal
nitrogen of Arg228 is NH2 in 1CVN and NH1 in 3D4K. The deposited labels
matter when checking [Table 3 of the paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC2626182/).
Using only NH2 would miss all four derivative contacts. Two other
waters, C279 in 1CVN and D580 in 3D4K, lie close to the ligand but
too far from Asn14. At 3.2 Å the Arg228 contact fails in parent
copies C and D. All four derivative paths survive. At 3.8 Å both
crystals give the original four paths each.

Could O8 replace the bridge directly? It comes within 2.54–2.97 Å
of Asp16 and 3.14–3.38 Å of Arg228, yet stays 5.22–5.37 Å from
Asn14. The O8 acceptor passes a feature test centered on itself.
It misses the original water site even at a radius of 1.6 Å.
The [Hsp90 nitrile example](hsp90_water_replacement.md) illustrates
the different outcome when a new atom occupies the water position.

## Change the alignment

Fit the protein using 14 Cα atoms from the original pocket.
Repeat with all common Cα positions of positive occupancy.
For each original water, measure how far the derivative bridge
lies from the center of that sphere.

![Water offsets for all sixteen choices of parent and derivative. Eight cells exceed 1.2 Å when the whole protein is aligned. All local fits stay inside.](figures/cona_water_retention.png)

| Protein fit | Parent to parent (Å) | Parent to derivative (Å) | Inside 0.8 Å | Inside 1.2 Å | Inside 1.6 Å |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pocket | 0.072–0.631 | 0.443–1.121 | 4/16 | 16/16 | 16/16 |
| All shared Cα | 0.121–0.753 | 0.642–1.337 | 3/16 | 8/16 | 16/16 |

The baseline covers 12 ordered pairs of different parent copies.
The last three columns reuse the same four derivative pockets
against four references. They measure sensitivity to alignment
and radius. Even the four local hits at 0.8 Å all come from
reference B257, the water with the weakest real-space correlation
in the parent set (0.788). A small offset can fall within the
variation between copies of the same crystal.

For pharmacophore screening, keep **two observations**. Where is
the water relative to the query? Which partners can it connect?
A missed sphere alone cannot tell you whether a new substituent
took over a contact.

## Weigh the evidence

| Crystal | Resolution (Å) | Collection (K) | Crystal growth pH | Water B (Å²) | Water RSCC | Density at water O (σ) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1CVN | 2.30 | 298 | 9.0 | 17.39–25.29 | 0.788–0.943 | 1.15–2.13 |
| 3D4K | 1.80 | 100 | 6.8 | 23.44–33.36 | 0.887–0.975 | 1.77–2.72 |

All eight waters have modeled occupancy one. The displacement
parameter B, [real-space correlation coefficient](https://www.wwpdb.org/validation/2016/XrayValidationReportHelp)
and normalized PDBe map values describe the refined models.
The printed offsets allow decisions near a cutoff to be checked.
They do not give the precision of the atomic positions.

The two models also differ at O1, where only 3D4K includes a methyl.
The crystal conditions differ, and the sugar validation reports
include geometry warnings. No hydrogen orientations are assigned.
A retained path in these crystals cannot identify an individual
water across structures, its exchange rate or its contribution to
binding free energy. To follow water identities through time,
[try the galectin trajectory](../cookbook/galectin_contact_series.ipynb).

## Reproduce the comparison

Liliana M. Moreno-Vargas owns study `cona_water_retention_20261229`,
measured on 2026-12-29 for [#208](https://git.uibcdf.org/MolI/pharmacophoremt/issues/208).
Credit the depositors, [wwPDB](https://www.wwpdb.org/about/usage-policies)
and [PDBe](https://www.ebi.ac.uk/pdbe/about/public-data-access-statement).
The [reader](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/cona_crystal_inputs.py),
[comparison](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/cona_water_retention.py) and
[second measurement](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_cona_water.py)
use the inputs, units and commands in the
[replay record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/cona_water_retention.md#evidence-and-replay).
