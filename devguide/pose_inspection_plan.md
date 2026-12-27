# Choosing five placed poses for inspection

The [T4 exercise](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
ran on 2026-12-26. The [executed notebook](../docs/content/cookbook/lysozyme_paired_donors.ipynb)
uses the existing public tools without a viewer dependency. The
[prepared screening work](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38)
and native score contracts are unchanged. The original plan and
[choices before readback](#choices-before-reference-readback--2026-12-26)
are followed by the [outcome](#outcome-and-next-control).

The current proposal [compares hypotheses on fixed CDK2 poses](#comparing-hypotheses-on-fixed-cdk2-poses).
Earlier plans and readbacks below retain their original order.

## Question

Does prioritizing a donor contact seen in two receptor structures help
someone who can inspect only five accepted poses per compound? Compare
the choices with file order and the existing 1LGU distance preference
on exactly the same candidates.

Three observations constrain the design.

- All 417 [original matches](receptor_ensemble_screening.md#five-pose-results-and-replay--2026-12-11)
  have full coverage. File order, nearest ring center and diversity
  each miss all seven near-crystal 3HUA poses.
- The [1LGU distance list](receptor_ensemble_screening.md#gln102-results-and-replay--2026-12-11)
  includes both 40 (0.912 Å RMSD) and 63 (2.584 Å). The 130° requirement
  drops 40. The position of OE1 changes which other poses qualify.
- In the [rigid rotation scan](receptor_ensemble_screening.md#ring-rotation-results-and-replay--2026-12-26)
  the same 110 angles at J pass the shared distance window with or
  without the 2 Å carbon comparison. None do at P. A carbon minimum
  relative to the unrotated crystal would require knowing the answer.

## Keep eligibility, ordering and diagnostics separate

1. Verify the [paired ledgers](receptor_ensemble_screening.md#paired-exclusion-results-and-replay--2026-12-11)
   and the original placement identities. Join by the declared compound
   and `structure_index` within this matched preparation. Require exactly
   one row per receptor per placement. Retain all 480 outcomes per
   protein. Use the original 417 1LGU whole-query matches as the common
   pool. Keep the 63 vetoes visible. A 1LI2 match cannot rescue a 1LGU
   rejection. Treat missing or conflicting input as a failed comparison.
2. For each eligible pose, list the prepared donor atom indices meeting
   the inclusive 2.5–3.5 Å distance to the specified Gln102 OE1 in each
   receptor where that pose matched. Use the [existing donor definition](receptor_ensemble_screening.md#decision-fixed-before-the-contact-comparison)
   and unrounded distances in aligned coordinates. Count a donor once
   even with multiple hydrogens. An empty donor set after successful
   recognition is valid. Missing coordinates or a failed mapping stop
   the comparison.
3. Place poses with a **common donor atom** in both sets first, then
   those with a nonempty union but no common donor, then the remainder.
   Preserve original file order within each group. Take the first
   `min(5, number of matches)` distinct indices per compound. A compound
   with no donor retains its original order. Record the reason and
   position of every eligible pose, including those outside the budget.
4. Show receptor-specific matches, vetoes, donor identities, distances,
   donor–H–OE1 angles, ring offsets and nearest carbon pairs with units
   beside the list. Mark a measurement unavailable when the corresponding
   atoms do not exist. These annotations never change eligibility or
   ordering. Do not use JZ9 coordinates, transfer distances, crystal
   orientations, RMSDs or assay labels in the selection step.

For later use with a [saved run](../docs/content/cookbook/recoverable_prepared_screening.md#inspect-and-export-the-saved-view),
preserve run identity, work keys, manifest order and the explicit
mapping to compounds and poses. Repeated source keys do not establish
chemical identity. `ScreeningRunView.top_results()` orders observed
scores globally and can include valid zero scores. Truncating that
list before grouping can discard an entire compound. Read the work
and outcomes separately. Pending work, failed work, completed
nonmatches and matches need distinct counts.

## First control and acceptance criteria

The control uses one compound in file order. Each set holds
donor atom indices. A dash means the receptor vetoed the pose.

| Structure index | 1LGU | 1LI2 | Reason |
| ---: | --- | --- | --- |
| 0 | ∅ | ∅ | Fallback |
| 1 | — | {4} | Ineligible |
| 2 | ∅ | {4} | One receptor |
| 3 | {4} | {4} | Same donor |
| 4 | {4} | — | One receptor |
| 5 | {4} | {6} | Different donors |
| 6 | {6} | {6} | Same donor |

The example takes already verified donor sets keyed by structure index.
`None` means a confirmed veto. Missing measurements and failed work
must be handled before this step. Each dictionary has one entry per
index. Check for duplicate rows before building the dictionaries.

```python
from itertools import permutations


def inspect_five(order, primary, secondary):
    keys = set(order)
    if len(order) != len(keys) or keys != primary.keys() or keys != secondary.keys():
        raise ValueError("Expected one paired result per structure index")
    shared, other, fallback = [], [], []
    for index in order:
        left, right = primary[index], secondary[index]
        if left is None:
            continue
        if right is None:
            right = set()
        if left & right:
            shared.append(index)
        elif left or right:
            other.append(index)
        else:
            fallback.append(index)
    return (shared + other + fallback)[:5]


order = list(range(7))
primary = dict(enumerate([set(), None, set(), {4}, {4}, {4}, {6}]))
secondary = dict(enumerate([set(), {4}, {4}, {4}, None, {6}, {6}]))
assert inspect_five(order, primary, secondary) == [3, 6, 2, 4, 5]
assert inspect_five(order, primary, dict(reversed(secondary.items()))) == [3, 6, 2, 4, 5]
assert inspect_five([], {}, {}) == []
assert inspect_five([8, 2], {8: set(), 2: set()}, {8: set(), 2: set()}) == [8, 2]
assert inspect_five([1], {1: None}, {1: {4}}) == []

# Expected groups from the table. Structure 1 has a primary veto.
priority = {3: 0, 6: 0, 2: 1, 4: 1, 5: 1, 0: 2}
for positions in permutations(order):
    eligible = [i for i in positions if i in priority]
    expected = sorted(eligible, key=priority.__getitem__)[:5]
    assert inspect_five(positions, primary, secondary) == expected
```

The seven-row example returns **3, 6, 2, 4, 5**. Row 5 stays behind
both shared donors even though it meets the window in both proteins.
Reversing the secondary mapping leaves the list unchanged. All 5,040
file orders agree with a stable sort using the groups in the table.
The empty, vetoed and two-pose examples return only available matches.

For the molecular comparison, test multiple hydrogens, exact window
endpoints, shuffled join inputs and duplicate or missing keys. Changing
a diagnostic alone must leave the list unchanged. Keep the 1LGU file
order as an explicit field.

Reproduce the baseline and 1LGU distance lists for all five compounds.
Freeze the new ordered choices, reasons and input digests before a
separate step reads the archived reference errors. Verify the lists
independently from the per-receptor donor sets. Report overlap, first
recovery rank, best RMSD in five and best available RMSD per crystal.
Use the original ≤2 Å endpoint and the nearer 3HUQ alternative. Include
the exact chance of at least one recovery under uniform sampling without
replacement at the same budget. For the three compounds without a
reference, report only geometry and selection counts.

The two crystals are exposed development examples. Retain unchanged,
worse and better outcomes. Any claim that the rule generalizes needs
a separate panel with the protocol and selections fixed before reference
review. Defer a ranking API or default change until that comparison and
an independent use case establish the need.

## Choices before reference readback — 2026-12-26

The first pass followed the plan at
`43187df4d1ad5603442605291520797d8cfeb6f6`. Both ledgers contain
the same 480 keys. The common pool has 417 primary matches, of which
405 also match 1LI2. The original file and 1LGU distance choices
were reproduced for all five compounds. No row in this panel has
two nonempty but disjoint donor sets.

| Compound | Same donor | Other contact | Fallback | Paired choices in order |
| --- | ---: | ---: | ---: | --- |
| Thienothiophene | 0 | 0 | 89 | 0, 1, 2, 3, 4 |
| Tetrahydroindole | 2 | 5 | 76 | 40, 63, 26, 34, 51 |
| Triazolopyrimidine derivative | 11 | 6 | 64 | 19, 20, 26, 29, 37 |
| 2-Aminobenzimidazole | 13 | 7 | 63 | 10, 34, 36, 40, 42 |
| Adenine | 14 | 9 | 58 | 0, 4, 9, 10, 15 |

The selection-only notebook SHA-256 is
`1140201adaec3a5701067c50e5aee171073b4d971e1dbd6f72356e3d34506b86`.
Its `choices.json` SHA-256 is
`9c898476e0a448d30cd2fa143095d8e70ba404525872eb50183fc25933db6e77`.
It records all orders, donor sets, reasons, file positions and the
16 input digests. The notebook stops before the original
`run/result.json` is opened. Require this digest before evaluating
the lists. Retain these choices even if they fail to improve recovery.

## Outcome and next control

The [independent reconstruction and replay](receptor_ensemble_screening.md#paired-donor-results-and-replay--2026-12-26)
confirm all 15 lists. For 3HUA the paired list adds two close
placements to the one already found with 1LGU. Both enter through
1LI2 alone. The first hit and best RMSD are unchanged. All three
3HUQ lists are identical. The three remaining compounds contribute
only geometry and inspection counts.

The next question concerns the first priority group. Does putting
shared donors first change recovery compared with giving the same
priority to any eligible contact in either protein? Use the same 417
primary matches, the per-protein vetoes and the saved donor sets.
As a separate control, put the union of the two sets of preferred
poses first in file order and then fill from the remainder. Compare
the first hit, identities and number within 2 Å at budgets one and
five. Keep the original three lists intact. The [priority control](../docs/content/cookbook/lysozyme_donor_priority.ipynb)
now reports this comparison.
Results on these known examples cannot qualify a default.

## Shared priority control before reference readback — 2026-12-26

The [planned comparison](#outcome-and-next-control) at
`f641763297f7ebfd951f741813a906a4995559d5` uses the saved donor
sets and both paired ledgers. The selection pass recovered the
original three orders and all 15 lists. Of 417 eligible poses, 67
have a qualifying contact and 40 have a common donor. Both rules
preserve every primary veto and the same fallback order.

| Compound | Shared first | Either protein | Common indices in five |
| --- | --- | --- | ---: |
| Thienothiophene | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 | 5 |
| Tetrahydroindole | 40, 63, 26, 34, 51 | 26, 34, 40, 51, 56 | 4 |
| Triazolopyrimidine derivative | 19, 20, 26, 29, 37 | 6, 7, 19, 20, 26 | 3 |
| 2-Aminobenzimidazole | 10, 34, 36, 40, 42 | 0, 10, 11, 26, 28 | 1 |
| Adenine | 0, 4, 9, 10, 15 | 0, 1, 3, 4, 9 | 3 |

The first index is the one-pose choice. The selection-only input
SHA-256 is `4053256fabbe98502f4d3f25c8058ec79bf20567b771d9ce008da7a4cc9aadc8`.
Require the resulting `orders.json` digest
`63bf23fe4fd95326a8d6aed563885b062962ee5f8196f25b6797e6f70934a02e`
before reading the reference errors for this comparison.
Keep the 2 Å endpoint, nearer 3HUQ alternative and budgets one and
five. Compare the first recovery, recovered indices, count and
best RMSD in each prefix.

As a separate sensitivity check for 3HUA, apply each of the 5,040
orders of the seven qualifying indices to both rules. Preserve that
order within each priority group. Count how often either rule
recovers more close poses or ties and report mean counts at each
budget. The fallback group cannot enter either prefix. This checks
dependence on file order in a known example. It leaves the primary
lists above intact.

## What an independent test needs

The [priority results](receptor_ensemble_screening.md#shared-donor-priority-results-and-replay--2026-12-26)
show why the inspection budget matters. In 3HUA the closest pose
comes first under shared priority. The other rule recovers one more
pose in five. Only one crystal case has any qualifying donor and
reordering its seven poses cannot expand that evidence.

Inventory candidate systems outside the exposed development
panel. For each, check for a prepared donor-bearing ligand, two
alignable receptor structures with the same identifiable acceptor
and a separate reference complex. Record input provenance, chemical
states, atom mapping and any earlier use of the outcomes. Keep an
explicit record of missing inputs and ambiguous acceptor assignments.

Before opening the reference errors, fix the cohort, alignment
atoms, contact window, primary eligibility rule, original file order
and budgets one and five. Save both selections for every compound,
including those with no qualifying contact. Evaluate first-choice
RMSD, first recovery rank and number within 2 Å at each budget.
Keep the independent compound or complex as the unit of comparison.
Treat the order permutations as a sensitivity check only. No
independent recovery or activity claim follows from the T4 results.

## CDK2 panel before placement — 2026-12-26

Use human CDK2 (P24941) as a second protein for the
[inspection comparison](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
The local pose studies exposed the T4 outcomes. The repository search
found no previous CDK2 recovery results. This is a convenience sample
of published complexes. Intake checked identities, chain and residue
numbers, occupancies, alternate locations and heavy-atom names before
any comparison with a placed ligand. The four ligands include close
chemical relatives and share one protein pair.

| Role | Deposit and author chain | Component and residue | Heavy atoms |
| --- | --- | --- | ---: |
| Primary and query | [1HCK](https://www.rcsb.org/structure/1HCK) A | ATP 400 defines the site before clearing | 2366 protein |
| Secondary | [1HCL](https://www.rcsb.org/structure/1HCL) A | Protein only | 2366 protein |
| Reference | [1E1V](https://www.rcsb.org/structure/1E1V) A | CMG 401 | 18 |
| Reference | [1E1X](https://www.rcsb.org/structure/1E1X) A | NW1 401 | 18 |
| Reference | [2EXM](https://www.rcsb.org/structure/2EXM) A | ZIP 400 | 15 |
| Reference | [1W0X](https://www.rcsb.org/structure/1W0X) C | OLO 1299 | 22 |

The [acquisition list](../tests/data/cdk2_inspection/sources.tsv)
records UTC, RCSB URL, SHA-256 and path. Exclude the fifth candidate
[1H0W](https://www.rcsb.org/structure/1H0W). The title describes an
aminopurine with a cyclohexene group. The [207 graph](https://www.rcsb.org/ligand/207)
has four nitrogen atoms in total and a saturated six-carbon ring.
A reconciled identity is missing. Keep both files. All four retained
components have a complete, unique, full-occupancy heavy-atom mapping by
CCD atom ID and element. Discard the three deposited OLO hydrogens for
the comparison. Use the neutral CCD graph with its stated bond orders
and hydrogen counts. Verify InChIKeys, add explicit hydrogens and draw
fresh coordinates without either CCD or complex coordinates. Preserve
CCD heavy-atom order. Leave alternative protonation and tautomers open.

1. Fit the 31 Cα atoms at author positions 70–100 in sequence order to
   1HCK with a proper least-RMSD fit. All six chains have the same
   sequence there and one Cα per position. Select blank or A alternatives
   for protein heavy atoms. Clear water, ATP, Mg and other hetero groups.
   Fix the **backbone O** of Glu81 in each receptor. Both oxygens are
   unambiguous. Exclude side-chain OE1/OE2 from the donor rule.
2. Use the center and least-squares plane of 1HCK ATP N1, C2, N3, C4,
   C5, C6 for the 4 Å aromatic disk with 30° tolerance. Reuse the
   [T4 oriented schedule](receptor_ensemble_screening.md#polar-cavity-placement-results--2026-12-05)
   with seed 20261129, four ETKDGv3 conformers per InChIKey,
   96 placements per compound and offsets up to 1.5 Å. Cycle through
   the sorted native aromatic rings in blocks of four. Keep original
   structure indices 0–95. Fail on any missing preparation or decision.
3. For each receptor require a native disk match and veto any ligand
   heavy atom strictly within 1.2 Å of any retained protein heavy atom.
   Use only primary matches. Apply the inclusive 2.5–3.5 Å donor window
   above, with a veto contributing no donors. Freeze the full shared
   and either orders, including fallback poses, and both prefixes of
   length one and five before opening the reference coordinates for
   evaluation. Preserve all four compounds even with no eligible poses.
4. After checking the selection digest, transfer each crystal ligand
   by the protein fit alone. Use symmetry-aware RDKit CalcRMS on heavy
   atoms without fitting the ligand. Report the first RMSD, rank of
   first recovery, indices and count at ≤2 Å per prefix. Also check all
   generated and all eligible poses so sampling and rejection can be
   distinguished from ordering. Count one comparison per compound.
   Keep file order fixed. No activity endpoints or score changes.

## CDK2 choices before reference readback — 2026-12-26

The [driver](../devtools/run_cdk2_pose_inspection.py) follows
`ad6a2b159e28532c3097f133b317d13f19f19db3`. The 1HCL fit has
Cα RMSD 0.272 Å. All 384 placements matched the disk. Primary
exclusions leave 154 eligible poses. Of these, 35 have a contact
in either protein and 27 have at least one donor atom in common.
Donors below are CCD atom IDs in prepared atom order.

| Compound | Donors | Eligible | Shared | Either | Shared first | Either protein |
| --- | --- | ---: | ---: | ---: | --- | --- |
| CMG | N9, N2 | 41 | 10 | 11 | 0, 2, 9, 10, 11 | 0, 2, 9, 10, 11 |
| NW1 | N9, N2 | 37 | 5 | 8 | 7, 47, 85, 87, 93 | 7, 11, 47, 52, 76 |
| ZIP | N10, N7 | 56 | 7 | 9 | 3, 9, 18, 26, 30 | 3, 9, 18, 19, 26 |
| OLO | N4, O, N5 | 20 | 5 | 7 | 30, 36, 42, 53, 67 | 30, 36, 42, 53, 67 |

The first entry in each list is its one-pose choice. Both selection
passes gave byte-identical orders and diagnostics. Require
`orders.json` SHA-256
`2547e6379c8bdacdfd8c20995d84a914516f61eb210780214d6ac387e8992efd`
before reading any crystal coordinates for evaluation. It binds
the [source list](../tests/data/cdk2_inspection/sources.tsv),
ordered pose coordinate digests, atom maps, disk results, contacts
and vetoes, full orders and prefixes. The diagnostics SHA-256 is
`934cd03bd892d72a82a4550504e2d0a146faf7894a0ad2ee65a69cc58c234e2f`.

## Separating secondary acceptance from donor geometry

In the [CDK2 comparison](receptor_ensemble_screening.md#cdk2-results-and-replay--2026-12-26),
the extra close pose for NW1 enters when indices 11, 52 and 76 drop
behind shared contacts. All three fail the secondary exclusion test.
This leaves two possible reasons for the change. The second receptor
can veto a clash or it can accept the pose but disagree about a donor.

Compare a third order on the frozen T4 and CDK2 pools. Among
poses with any qualifying donor, put those accepted by both proteins
first. Follow with the other contacts and then the original fallback
group. Keep file order within each group. This intermediate rule
uses both exclusion decisions and only asks for a contact in one
protein. Keep all primary vetoes, original thresholds, RMSD references
and budgets. Check the resulting orders against the two existing ones
before joining errors. Report which indices move at each step, the
reason, and the change per compound in first recovery rank and number
within 2 Å. Both panels are now exposed development cases. A broader
claim still needs fresh systems.

## Secondary acceptance choices before readback — 2026-12-26

The [comparison driver](../devtools/compare_secondary_acceptance.py)
uses the plan at `bbc2ae655ccf67bb80f458cde203173a2474c86e`.
Both panels have known outcomes. This replay isolates changes to the
inspection order. It reuses the saved per-receptor donor sets and
vetoes on all 864 placements. The two existing orders were reproduced
in full for every compound, together with their one- and five-pose
prefixes. No reference error file was needed to select poses.

- **Either** pools all primary matches with a contact in either
  accepting receptor, then appends the remaining primary matches.
- **Both** puts contacts accepted by both receptors first, then
  primary contacts vetoed by the secondary receptor, then the same
  fallback group. A contact in just one receptor suffices.
- **Shared** starts with contacts using a common donor atom and
  pools all other contacts in file order ahead of the fallback.
  This last step can also change the relative positions of a
  secondary veto and a contact accepted by both. Check that
  possibility before attributing a change to donor identity.

The middle order is new. Index zero is the first structure in a
file. Rank one is the first choice. The counts include only contacts
among primary matches. A shared donor necessarily passes both screens.

| Compound | Either | Both | Shared | First five with both screens given priority |
| --- | ---: | ---: | ---: | --- |
| T4 thienothiophene | 0 | 0 | 0 | 0, 1, 2, 3, 4 |
| T4 tetrahydroindole | 7 | 7 | 2 | 26, 34, 40, 51, 56 |
| T4 triazolopyrimidine derivative | 17 | 16 | 11 | 6, 7, 19, 20, 26 |
| T4 2-aminobenzimidazole | 20 | 19 | 13 | 0, 10, 11, 26, 28 |
| T4 adenine | 23 | 23 | 14 | 0, 1, 3, 4, 9 |
| CDK2 CMG | 11 | 11 | 10 | 0, 2, 9, 10, 11 |
| CDK2 NW1 | 8 | 5 | 5 | 7, 47, 85, 87, 93 |
| CDK2 ZIP | 9 | 7 | 7 | 3, 9, 18, 26, 30 |
| CDK2 OLO | 7 | 5 | 5 | 30, 36, 42, 53, 67 |

Require `orders.json` SHA-256
`12b9798890a09642d7a51f6aa6da13c0aee556d1433b1c06d121996a307e658b`
and reproduce it from the three pinned inputs before reading errors.
The file records every changed structure index, its reason and all
three ranks. Both passes gave identical bytes. Keep the nearer 3HUQ
alternative per pose, the inclusive 2 Å threshold and the six compounds
with references. Report only ordering for the other three.

## What remains unresolved about donor identity

The [secondary acceptance control](receptor_ensemble_screening.md#secondary-acceptance-results-and-replay--2026-12-26)
reproduces the NW1 improvement without asking for a common donor.
All seven preferred 3HUA placements pass both receptors. There the
first choice changes only with the contact preference. Among the
571 primary matches, 67 have contacts in both proteins and all 67
share at least one donor atom. Row 5 in the [seven-row control](#first-control-and-acceptance-criteria)
exercises the missing case synthetically.

The [scan below](#donor-identity-scan-before-placement--2026-12-26)
checks whether available multi-donor ligands and comparable
receptor structures supply **nonempty, disjoint donor sets** under
the same window. Count the cases and the effect on one and five
choices before inspecting crystal errors. Use the same accepted
pool and file order. Compare requiring a contact in each protein
with requiring the same atom in both, keeping every other priority
group identical. If no lists differ, report that limitation. Any
panel selected for this diagnostic is enriched for disagreement
and cannot estimate its prevalence. Keep the public score unchanged.

## Donor identity scan before placement — 2026-12-26

Use the [secondary acceptance inputs](receptor_ensemble_screening.md#secondary-acceptance-results-and-replay--2026-12-26)
at `acf927cba2c9d0b15e639238bf4bbc18315a01e1`. The earlier outcomes are
known. This is a geometric sensitivity test on the seven prepared
ligands with at least two distinct donor heavy atoms. Keep explicit
hydrogens and count each donor once.

- T4 uses adenine, the triazolopyrimidine derivative and
  2-aminobenzimidazole in 1LGU and aligned 1LI2. Use Gln102 OE1.
  None has a crystal endpoint here.
- CDK2 uses CMG, NW1, ZIP and OLO. Retain 1HCK as primary and
  1HCL as the original secondary. Also test each of the three
  other ligands' cleared proteins separately as a secondary receptor.
  Use the [same 31 Cα fit](#cdk2-panel-before-placement--2026-12-26)
  and Glu81 backbone O. Exclude each ligand's own complex from
  screening it. No ligand coordinates from these deposits define
  the site, placement, contact or ordering.
- For each ligand turn the entire set of 96 oriented placements
  together about the original query disk center and signed normal.
  Take a full turn at 1° intervals, 0–359°, with a separate 360°
  closure check. Zero degrees tests the archived placements. Keep
  each angle as its own file in original structure order. Rotation
  preserves disk distances and plane angles. Recompute all heavy-atom
  vetoes (<1.2 Å) and contacts (inclusive 2.5–3.5 Å). Check the
  original pair's zero-angle donor sets and vetoes exactly.
- Retain the primary matches at each angle for both rules. First
  put poses with nonempty donor sets in **each** receptor ahead of
  single-receptor contacts and then the fallback group. For the
  **same atom** order split only that first group, putting a nonempty
  intersection ahead of disjoint sets. Preserve file order in every
  group. This keeps every other priority fixed, including the position
  of every pose outside the first group.
- Freeze all 19 ligand and receptor combinations, orders, qualifying
  donors and index changes before evaluating any rotated ligand
  against its crystal. Report disjoint poses, affected lists and
  changes to membership separately from changes to order at budgets
  one and five. Count the original and additional receptor pairs
  separately. For CDK2 use the previous protein-aligned references,
  symmetry-aware heavy-atom RMSD without fitting, and the inclusive
  2 Å endpoint. Retain unchanged and empty outcomes. Angles and
  secondary receptors reuse the same compounds. Do not use these
  repetitions as independent evidence of prevalence or prediction.

## Donor identity choices before readback — 2026-12-26

The [driver](../devtools/compare_donor_identity.py) follows
`c960cdee24a090f5f2eb1a129d088e98547011b0`. Two selection passes
gave the same `orders.json`. Require SHA-256
`f26eaf19155aed579bdc941519ff7b61179df320e2666c2f10241e36efe9012a`
before reading the aligned CDK2 references. Each comparison is
identified by compound, receptor pair and angle. Each occurrence
adds a structure index. The order called `each` requires a contact
in each protein for first priority. The order called `same` gives
precedence to poses with an atom in common within that group.

| Comparison | Lists | Disjoint occurrences | Lists containing one or more | Changed first | Changed order in five | Changed members in five |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T4 original pair | 1,080 | 72 | 65 | 1 | 25 | 25 |
| CDK2 original pair | 1,440 | 3 | 3 | 0 | 1 | 0 |
| CDK2 other secondary structures | 4,320 | 20 | 20 | 3 | 13 | 1 |

No zero-angle list contained disjoint sets. The 95 occurrences
represent 92 distinct rotated placements from 32 distinct compound
and structure-index pairs. The 39 changed five-pose lists include
13 with unchanged membership. Across the full orders, 74 lists
change. The following are all changes of first choice and the only
change of membership among CDK2 five-pose lists.

| Ligand | Secondary | Angle | Each, in order | Same atom, in order |
| --- | --- | ---: | --- | --- |
| 2-Aminobenzimidazole | 1LI2 | 247° | 6, 13, 18, 25, 30 | 13, 18, 25, 30, 32 |
| OLO | 1E1X | 247° | 16, 28, 51, 54, 66 | 28, 51, 54, 16, 66 |
| OLO | 2EXM | 113° | 41, 52, 79, 13, 0 | 52, 79, 41, 13, 0 |
| ZIP | 1W0X | 67° | 26, 50, 72, 16, 0 | 50, 72, 26, 16, 0 |
| CMG | 1W0X | 169° | 25, 56, 57, 65, 83 | 25, 56, 57, 65, 84 |

The [measured outcomes](receptor_ensemble_screening.md#donor-identity-results-and-replay--2026-12-26)
show no change to first recovery rank or counts at either budget in
CDK2. All 72 T4 occurrences lack a crystal endpoint in this panel.

## Orientation at a fixed placement budget

All 96 original OLO placements lay more than 2 Å from the crystal.
After rotation, 83 placements within 2 Å passed the primary screen.
A turn around the query axis moves an off-center ring as well as
changing the ligand orientation. Which effect survives at the
original placement budget?

For the next control use all four CDK2 ligands and 1HCK with 1HCL.
Keep the four prepared conformers, ring assignments, structure indices,
contact rules and inspection budgets fixed. Compare the original file
with three alternatives of exactly 96 placements each.

1. Turn each ligand about an axis through its selected ring center
   and parallel to the query normal. This keeps the center fixed.
2. Move only the ring center offset around the query axis by the
   same angle, translating the ligand without changing its orientation.
3. Apply both changes. Check that this reproduces a rigid turn about
   the query axis.

Freeze one common angle schedule by structure index before generating
the alternatives. Use the same schedule for every compound. The OLO
angles and errors are known, so do not tune to them or pool choices
across files. Freeze each order before evaluating crystal errors.
Report generated, primary-accepted and inspected recoveries separately
for every compound, including losses relative to the original file.
Keep this an exploratory control with no public ranking change.

## CDK2 angle schedule before placement — 2026-12-26

Use the [original CDK2 files](receptor_ensemble_screening.md#cdk2-inputs-environment-and-replay)
and the protocol above at `6da874d7935c79274697f01b2801cc6a8defa709`.
For zero-based structure index `i` in 0–95 take the positive angle
`((37 * i) % 96 + 0.5) * 3.75` degrees about the **signed** normal
in the archived disk. This visits the midpoint of every equal sector
once. Stride 37 is coprime to 96. Within each combination of conformer
and selected ring the indices recur every 4, 8 or 12 positions, so
the corresponding angles are also equally spaced around the circle.
These are increments to the prepared orientations. No phase search,
repeated draws or selection among schedules.

For each of CMG, NW1, ZIP and OLO keep four separate files in source
order. Let `c` be the selected ring centroid, `q` the disk center and
`R` the rotation for this index. Use the same transform for every atom
of the ligand, including explicit hydrogens.

| File | Position of atom x |
| --- | --- |
| Original | x |
| Turn | c + R(x − c) |
| Shift | x + R(c − q) − (c − q) |
| Combined | Turn followed by Shift, checked against q + R(x − q) |

Use the [original screen](#cdk2-panel-before-placement--2026-12-26)
with the archived disk, 1HCK and 1HCL. Retain primary matches after
the 1.2 Å veto. Use Glu81 backbone O and the inclusive 2.5–3.5 Å
window. Keep the original **shared** and **either** orders as the
main comparison. Also check the [each and same orders](#donor-identity-choices-before-readback--2026-12-26)
for continuity. Require the original file to reproduce its earlier
choices. Fix all four files and their full orders and prefixes by
digest before evaluating any alternative against a crystal ligand.

Report each compound separately. Count recoveries at or below 2 Å
before exclusions, after primary acceptance, first and within five.
Keep missing ranks and empty lists explicit. Compare gains and losses
by original structure index, remembering that an index traces the
source placement and the coordinates can change. Record best RMSD
and first recovery rank even when the counts tie. Use symmetry-aware
heavy-atom RMSD with the original protein fit and no ligand fit.
Check the geometry, exclusions, orders and crystal errors independently.

## Fixed budget choices before crystal readback — 2026-12-26

The [driver](../devtools/compare_cdk2_placement.py) applied schedule
`9443e80025b0d0619c82c4de8be62078712bfbaa`. Require SHA-256
`e20ed6f6aaf303b24d0d1dacc0dd400d01682ab4213525cd85518b0d7aa36bf3`
for `freeze/plan.json` before opening the reference complexes. This
binds the schedule and all four order files with their ordered
coordinate digests, contact decisions, complete orders and prefixes.

All 1,536 placements match the disk. Of these, 611 pass 1HCK.
No primary pool is empty. No pose has two nonempty disjoint donor
sets. The full **each** and **same** orders coincide with **shared**
in all 16 files. Below, Same in the final column repeats the five
structure indices to its left. Read the first index for budget one.

| Compound | File | Accepted | Shared | Either |
| --- | --- | ---: | --- | --- |
| CMG | Original | 41 | 0, 2, 9, 10, 11 | Same |
| NW1 | Original | 37 | 7, 47, 85, 87, 93 | 7, 11, 47, 52, 76 |
| ZIP | Original | 56 | 3, 9, 18, 26, 30 | 3, 9, 18, 19, 26 |
| OLO | Original | 20 | 30, 36, 42, 53, 67 | Same |
| CMG | Turn | 41 | 0, 15, 33, 42, 73 | 0, 15, 30, 33, 36 |
| NW1 | Turn | 36 | 7, 19, 24, 35, 53 | 7, 19, 24, 32, 35 |
| ZIP | Turn | 49 | 1, 16, 32, 43, 54 | 1, 13, 16, 32, 43 |
| OLO | Turn | 23 | 54, 87, 89, 3, 15 | Same |
| CMG | Shift | 43 | 0, 2, 9, 10, 11 | Same |
| NW1 | Shift | 41 | 11, 25, 40, 45, 47 | 7, 11, 25, 40, 45 |
| ZIP | Shift | 59 | 3, 18, 19, 29, 36 | 3, 18, 19, 29, 32 |
| OLO | Shift | 15 | 43, 67, 6, 8, 9 | Same |
| CMG | Combined | 43 | 0, 16, 17, 36, 46 | 0, 16, 17, 24, 27 |
| NW1 | Combined | 37 | 14, 19, 22, 66, 50 | 14, 19, 22, 50, 66 |
| ZIP | Combined | 53 | 1, 6, 16, 19, 24 | 1, 6, 13, 16, 19 |
| OLO | Combined | 17 | 27, 51, 3, 12, 18 | Same |

The [results](receptor_ensemble_screening.md#fixed-budget-results-and-replay--2026-12-26)
separate generation losses from inspection losses. Turning the ligand
recovered OLO at fixed ring centers. Its two close poses came eighth
and fourteenth among the poses with no qualifying donor.

## Breaking ties within contact groups

Next test whether the order within a priority group explains missed
recoveries. Keep the 16 files, 611 primary matches and the original
**shared** and **either** priority groups fixed. Compare file order
with decreasing minimum heavy-atom separation from the protein. For
each pose take the smaller of the two receptor minima already saved
in angstroms. Use structure index for exact ties. Keep the contact
groups separate and preserve all original vetoes and cutoffs.

Before joining errors, freeze the resulting orders and the number
of places left for each group at budgets one and five. For each
compound report gains, losses, best RMSD, first recovery rank and
the range of recoveries possible by permuting only ties in the
original groups. Include cases where even the most favorable order
cannot help. Higher separation could favor positions outside the
pocket. Treat this as a diagnostic on known outcomes, with no change
to the public score or defaults.

## Contact groups and choices before readback — 2026-12-26

Use the [16 fixed files](receptor_ensemble_screening.md#fixed-budget-results-and-replay--2026-12-26)
under the protocol at `cf487c762ca5b28324c0d44c4875b0482fe11976`.
The [driver](../devtools/compare_cdk2_ties.py) preserves primary
eligibility. Even a secondary veto contributes its actual minimum
distance to the tie break. Compare full precision in angstroms.
No two minima tie within a group here.

Both MolSysMT environments gave the same `orders.json`. Require
SHA-256 `552ba10464b41b6b1002e1817019cce412ba3bc95e8d6be82985d995ac1ae2e0`
before joining the archived crystal errors. The file contains both
full orders and both allocations at budgets one and five for each
method. Of 32 comparisons, 28 change first choice. All change the
ordered first five and 29 change membership.

The table shows the five slots and structure indices after breaking
ties by separation. **Shared** allocates places to common donors,
other contacts and the remaining matches. **Either** allocates them
to contacts and remaining matches. The first available group takes
the single slot at budget one. The earlier [file order](#fixed-budget-choices-before-crystal-readback--2026-12-26)
uses identical allocations.

| Compound | File | Shared slots | Shared indices | Either slots | Either indices |
| --- | --- | --- | --- | --- | --- |
| CMG | Original | 5/0/0 | 9, 25, 0, 36, 76 | 5/0 | 9, 25, 0, 36, 76 |
| NW1 | Original | 5/0/0 | 85, 7, 87, 93, 47 | 5/0 | 85, 7, 87, 93, 47 |
| ZIP | Original | 5/0/0 | 18, 9, 36, 30, 33 | 5/0 | 18, 9, 36, 30, 33 |
| OLO | Original | 5/0/0 | 53, 67, 30, 36, 42 | 5/0 | 53, 67, 30, 36, 42 |
| CMG | Turn | 5/0/0 | 91, 0, 42, 33, 15 | 5/0 | 91, 0, 42, 33, 15 |
| NW1 | Turn | 5/0/0 | 81, 64, 19, 7, 24 | 5/0 | 81, 37, 64, 19, 7 |
| ZIP | Turn | 5/0/0 | 82, 32, 65, 16, 1 | 5/0 | 82, 32, 65, 16, 1 |
| OLO | Turn | 3/0/2 | 54, 87, 89, 25, 74 | 3/2 | 54, 87, 89, 25, 74 |
| CMG | Shift | 5/0/0 | 9, 27, 64, 0, 63 | 5/0 | 75, 9, 27, 64, 51 |
| NW1 | Shift | 5/0/0 | 85, 25, 75, 40, 93 | 5/0 | 85, 25, 75, 40, 93 |
| ZIP | Shift | 5/0/0 | 18, 56, 43, 36, 46 | 5/0 | 18, 56, 43, 36, 46 |
| OLO | Shift | 2/0/3 | 43, 67, 30, 55, 90 | 2/3 | 43, 67, 30, 55, 90 |
| CMG | Combined | 5/0/0 | 64, 16, 88, 36, 0 | 5/0 | 64, 16, 88, 36, 0 |
| NW1 | Combined | 4/1/0 | 66, 22, 19, 14, 89 | 5/0 | 66, 22, 19, 14, 89 |
| ZIP | Combined | 5/0/0 | 65, 48, 24, 64, 1 | 5/0 | 65, 48, 24, 58, 82 |
| OLO | Combined | 0/2/3 | 51, 27, 25, 44, 40 | 2/3 | 51, 27, 25, 44, 40 |

For a group of size `n` with `h` recoveries and `s` inspection slots,
the count ranges from `max(0, s − (n − h))` to `min(s, h)`. Sum these
bounds across the fixed groups. In the first group with a recovery,
the first possible rank is one plus the size of all earlier groups.
The latest adds the number of misses in that group. Leave the rank
absent if no eligible pose recovers. Gains and losses refer to the
indices within 2 Å that enter or leave each inspection prefix.

The [tie-break results](receptor_ensemble_screening.md#contact-tie-results-and-replay--2026-12-26)
show more close poses in five choices under both contact rules.
Each still covers nine of the 16 files. For NW1 with both motions,
all four recoveries lie behind six contacts under either rule.

## Isolating contact priority

Remove the contact priority while keeping the same 611 primary
matches in the same 16 files. Create two complete orders per file,
one by structure index and one by decreasing minimum separation
across both proteins with structure index for exact ties. Use the
same stored minima, including secondary vetoes. No new placements,
cutoffs or donor rules are needed.

Freeze both orders and inspection prefixes before joining crystal
errors. For each ordering compare no priority, either contact and
shared donor priority at one and five choices. Report changes in
covered files separately from gains and losses in close poses, best
RMSD and first recovery rank. Track which incoming and outgoing
poses have contacts. Check whether removing priority recovers NW1
or OLO at the expense of another compound. Keep all results paired
by file and treat this as an exploratory control on known outcomes.

## Ungrouped choices before readback — 2026-12-26

The [protocol at 03c9579](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/03c9579a15856d77edba5531dad710edd244dbed/devguide/pose_inspection_plan.md#isolating-contact-priority)
fixes the comparisons. The [driver](../devtools/compare_cdk2_contact_priority.py)
checks that stable grouping of each ungrouped order reproduces both
[prior contact orders](receptor_ensemble_screening.md#contact-tie-results-and-replay--2026-12-26)
in full. Both MolSysMT imports produced the same `orders.json` with SHA-256
`b2e4cc6c0427d16215b4e44cd05f5cb0a245c1ceef0b415002ab5147ec11181e`.
It contains 96 complete lists and 192 prefixes. Each row shows the
five ungrouped structure indices in inspection order. The first
index also defines the single choice.

| Compound | Placement | Eligible | File order | Decreasing separation |
|---|---|---:|---|---|
| CMG | Original | 41 | 0, 1, 2, 4, 9 | 75, 47, 9, 25, 62 |
| NW1 | Original | 37 | 0, 3, 7, 9, 11 | 85, 7, 73, 29, 9 |
| ZIP | Original | 56 | 0, 1, 2, 3, 4 | 18, 46, 66, 9, 76 |
| OLO | Original | 20 | 7, 9, 14, 24, 30 | 55, 84, 53, 87, 67 |
| CMG | Turn | 41 | 0, 1, 2, 3, 6 | 71, 91, 47, 77, 39 |
| NW1 | Turn | 36 | 0, 2, 7, 13, 14 | 81, 37, 17, 33, 64 |
| ZIP | Turn | 49 | 0, 1, 3, 4, 10 | 60, 10, 82, 84, 44 |
| OLO | Turn | 23 | 3, 15, 17, 18, 19 | 25, 74, 38, 39, 44 |
| CMG | Shift | 43 | 0, 1, 2, 4, 6 | 75, 47, 9, 62, 27 |
| NW1 | Shift | 41 | 0, 3, 7, 9, 11 | 9, 85, 25, 75, 40 |
| ZIP | Shift | 59 | 0, 1, 2, 3, 4 | 64, 86, 18, 81, 56 |
| OLO | Shift | 15 | 6, 8, 9, 14, 30 | 30, 55, 90, 14, 43 |
| CMG | Combined | 43 | 0, 1, 2, 3, 4 | 39, 91, 77, 47, 64 |
| NW1 | Combined | 37 | 0, 2, 4, 13, 14 | 81, 77, 64, 37, 66 |
| ZIP | Combined | 53 | 0, 1, 3, 4, 6 | 10, 60, 44, 32, 65 |
| OLO | Combined | 17 | 3, 12, 18, 19, 25 | 25, 44, 40, 62, 39 |

Measure changes from each grouped order to its ungrouped counterpart.
A file gains coverage when the inspected prefix first includes a
pose within 2 Å and loses it in the reverse case. Count individual
recoveries entering or leaving the prefix even when coverage stays
fixed. Record the first recovery rank in the complete order, with
no rank if every eligible pose misses.

The [paired results](receptor_ensemble_screening.md#contact-priority-results-and-replay--2026-12-26)
show that separation alone gains turned OLO and NW1 with both
motions. It loses every CMG file relative to shared priority.

## Sharing five choices between poses with and without contacts

Measure how many of the five places each group needs. Keep
the same 611 primary matches, contacts and two ordering criteria.
For each file separate all qualifying contacts from poses without
contacts. Order the contacts by either existing priority, and keep
the same file or separation order within groups.

For each fixed number of contact places from zero through five,
take that many contacts and fill the remaining places with poses
without contacts. When either list runs short, transfer its unused
places to the other list. Record requested and actual group sizes,
the five distinct indices and the substitutions relative to taking
contacts first. Five requested contacts must reproduce the existing
grouped choices. Zero requests all five from the group without
contacts, which differs from ignoring the groups.

Freeze the full set of choices before reading crystal errors. Report
coverage, counts within 2 Å, best RMSD and recovered indices gained
and lost for every split in every file. Compare each fixed split
across all files. Do not select a split per compound using the known
errors. This is a sensitivity check on four compounds. A proposed
rule would need a separate panel before adoption.

## Five-place splits before crystal readback — 2026-12-26

The [protocol at f6b3da6](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/f6b3da686bd9450706997041a5cc8f799872b1fa/devguide/pose_inspection_plan.md#sharing-five-choices-between-poses-with-and-without-contacts)
specifies the six allocations. The [driver](../devtools/compare_cdk2_contact_splits.py)
reconstructed the [prior orders](receptor_ensemble_screening.md#contact-priority-results-and-replay--2026-12-26)
before selecting. Both MolSysMT imports produced the same `orders.json`,
SHA-256 `73c6c58bdc0f0170e5c3c6d76248f5f6ca83587cab71f8d88758c7cd26f7833a`.
It fixes all 384 lists, actual sizes and substitutions before this
readback. Each list uses five distinct structure indices. All 64
requests for five contacts reproduce the earlier grouped choices.

Each row below applies to both priorities and both orderings.
Only three OLO files have fewer than five contacts. Every file
has at least five poses without a contact. Across all 384 lists,
32 need substitutions to fill 60 places left open by contact
shortages.

| Requested contacts | Actual in 13 other files, each | Turned OLO | Shifted OLO | Combined OLO | Total contacts in 80 choices |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 1 | 1 | 1 | 1 | 16 |
| 2 | 2 | 2 | 2 | 2 | 32 |
| 3 | 3 | 3 | 2 | 2 | 46 |
| 4 | 4 | 3 | 2 | 2 | 59 |
| 5 | 5 | 3 | 2 | 2 | 72 |

A contact occupies one place even if several donors qualify.
Within each list take contacts first, then poses without contacts.
Use five requested contacts as the baseline for each file, priority
and ordering criterion. Compare each fixed allocation across the
same 16 files, including cases where the actual choices repeat.
Earlier studies already exposed the crystal outcomes for these poses.

In the [split comparison](receptor_ensemble_screening.md#contact-split-results-and-replay--2026-12-26)
reserving one place with shared priority and separation kept all
nine previously covered files and added NW1 with both motions.
Three close poses left the lists. No fixed allocation reached OLO
and all four CMG files together.

## Testing one reserved place on a separate CDK2 panel

Next freeze a new panel of CDK2 complexes before generating poses.
Record the candidate list, acquisition sources, checksums, eligibility
and exclusions. Exclude the four studied ligands, duplicate chemical
identities and unresolved mappings. Check chemical series overlap
and record close relatives. Use the [original preparation and reference
checks](#cdk2-panel-before-placement--2026-12-26) with the same two
receptors and the same four placement schemes. Keep the new panel
separate from the exploratory four.

Compare only four requested contacts plus one pose without a
contact against taking contacts first. Keep shared donor priority,
decreasing minimum separation and the existing rule for transferring
unused places. If fewer than five poses qualify, retain them all in
both lists and report the shortfall. Keep zero-match compounds in
the denominator and distinguish failed calculations.

Freeze the paired choices before joining the reference errors.
Count files gaining or losing a recovery within 2 Å per placement
scheme, with individual compound results. Record substitutions,
counts and best RMSDs as secondary outcomes. Treat the four schemes
as repeated observations per ligand. The comparison tests whether
the observed coverage gain transfers without retuning the split.

## Second CDK2 panel before placement — 2026-12-26

The [comparison at c12282e](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/c12282ea28491dea9ec81bc26a496e655533c11a/devguide/pose_inspection_plan.md#testing-one-reserved-place-on-a-separate-cdk2-panel)
fixes the two rules and the endpoint. The [source manifest](../tests/data/cdk2_transfer/sources.tsv)
records UTC, URL, SHA-256 and path. It includes the two original receptors
and the four earlier CCD entries for the identity check. The [intake
table](../tests/data/cdk2_transfer/intake.tsv) records every candidate
in acquisition order. The SHA-256 values are
`ac6be9a899b752df1aad2cd990a95c96dd4457362473451f93d92996b861b075`
and `fac05f59a34e02ff621f50140fe8e8cb3a21a7a890cf76c47acc8e77d3219cbf`
respectively.

This convenience sample from RCSB PDB uses author chain A. An initial
14 complexes left few usable ligands, so intake added ten before
generating any poses. Retain all twelve qualifying ligands in table
order. Require the same 31 Cα positions and sequence, an unambiguous
full-occupancy correspondence for every heavy atom by name and element,
and distinct neutral aromatic graphs matching the CCD InChIKey.
The archived bond reader omits stereochemistry. Exclude entries
with assigned atom or bond stereochemistry, including 106 whose
C3–N12 bond specifies Z despite an uninformative standard key.
Keep the triple bond of LZM. It has no donor and should give
identical lists. Seven deposits have partial occupancy or alternate
positions, four more have assigned stereochemistry and 1H1P repeats
CMG. Keep rejected inputs and all reasons.

| PDB | CCD | Residue | PDB | CCD | Residue |
| --- | --- | ---: | --- | --- | ---: |
| 1DI8 | DTQ | 500 | 2VTL | LZ5 | 1299 |
| 1H1Q | 2A6 | 1298 | 2VTM | LZM | 1299 |
| 1VYZ | N5B | 300 | 2VTN | LZ7 | 1299 |
| 1OI9 | N20 | 1298 | 2VTO | LZ8 | 1299 |
| 1VYW | 292 | 2300 | 2VTP | LZ9 | 1299 |
| 1W8C | N69 | 1301 | 4FKI | 09K | 301 |

RDKit radius-two Morgan bit fingerprints (2,048 bits) give
Tanimoto similarities of 0.5962 for N20 and 0.5918 for N69
against CMG. N69 shares its Murcko scaffold with CMG. Within
this panel LZ8 and LZ9 share a scaffold and score 0.7174. LZ5
and LZ7 also share a scaffold. New identities do not imply
independent series.

Use 96 placements per compound per scheme. Compare the two
five-choice lists within each file. Report all 48 pairs, with
twelve compounds per scheme and no pooled independence assumption.
Keep the aromatic disk, protein fits, exclusions, distance window,
angle schedule, sorting and inclusive 2 Å endpoint fixed.

## Second CDK2 choices before readback — 2026-12-26

The [driver](../devtools/compare_cdk2_transfer.py) used the [fixed
panel](#second-cdk2-panel-before-placement--2026-12-26) at
`d956025bdd6b1a34face59ed5cc19b93272d017f`. The [48 paired lists](evidence/cdk2_transfer_choices_20261226.csv)
fix both selections before joining reference errors. SHA-256 for
`plan.json` is `7665b2c5d0158108a93abdf270be8af3cc8ac3266e5428d11da3fa99279b5676`
and the choice table has SHA-256
`dc67cbda18116a192209f9926d5d1dfff4f3b2c876404eef4e1b9c97e4abf881`.

All 4,608 poses match the disk. In each file sort shared contacts,
then other contacts, then poses without a contact. Within each
group sort by decreasing minimum heavy-atom separation across both
receptors, with structure index for exact ties. Retain the 1HCL
minimum even when 1HCL vetoes a pose. Take up to five in that order,
or reserve one place for the leading pose without a contact.
Only the fifth place changes, and only with at least five contacts
and one pose without a contact. A short list contributes every
eligible pose in both arms. All files here fill five places.

| Placement | Primary matches | With contacts | Changed files | Fifth choice, outgoing → incoming |
| --- | ---: | ---: | ---: | --- |
| Original | 332 | 38 | 3 | 2A6 1 → 68, N69 75 → 53, LZ7 72 → 46 |
| Turn | 338 | 26 | 1 | N20 32 → 53 |
| Shift | 353 | 27 | 3 | N20 42 → 81, N69 75 → 78, LZ5 62 → 43 |
| Combined | 349 | 23 | 1 | N20 85 → 59 |

Eight files across five compounds can change recovery. Retain the
40 unchanged files in their original denominators. In particular,
LZM has no donors and gives the same five choices in each pair.

The [paired readback](receptor_ensemble_screening.md#second-cdk2-panel-results-and-replay--2026-12-26)
found no gains or losses. Six of the eight changed files had no
close generated pose. The other two already had a recovery in the
first four choices. In the seven files where both lists missed
every eligible recovery, fewer than five contacts qualified.

## Can the generated CDK2 conformers reach the reference geometry?

Next diagnose the 28 files without a generated pose within 2 Å.
Use all twelve compounds and all four searches as controls. Pin
the original four conformer identities per compound and verify
that each structure index retains its assigned internal geometry
across the searches. Keep repeats in the accounting. Use the
[existing mapping and reference errors](#second-cdk2-choices-before-readback--2026-12-26).

For each conformer, compute the smallest heavy-atom RMSD to the
reference over graph symmetries, translations and proper rotations.
Verify each minimum independently and check that it bounds every
observed pose error from below. Report how many conformers can
reach 2 Å per ligand and the best actual placement for each.
Separate misses where all four lower bounds exceed 2 Å from
those with a compatible conformer. A free fit ignores the disk
and protein, so a low bound alone cannot establish feasibility
in the pocket. Keep fitted coordinates out of selection and
the original recovery endpoint. This diagnostic uses known
reference outcomes.

### Conformer identities before the free fit — 2026-12-26

The [driver](../devtools/compare_cdk2_conformers.py) uses the
[second panel archive](receptor_ensemble_screening.md#second-cdk2-panel-results-and-replay--2026-12-26)
under manifest SHA-256 `c99a0b3e49716de1022b6e522a22afb14d162bcb4f5c4e2b09a31b60453a2fdd`.
For each accepted compound, use structure indices 0 through 3
of the original InChIKey-named file in `prepared/` as the four
conformer representatives. Compare each of its 96 structures
and all 384 placements to its representative at index modulo
four. Require ordered all-atom RMSD after proper rigid fitting
at most 10⁻⁸ Å, including hydrogens.

For the heavy-atom comparison, take the minimum over every
graph automorphism, with one proper rigid fit per mapping.
Use unrounded RMSD ≤2 Å for compatibility and original recovery.
Use 10⁻⁸ Å absolute tolerance to check the bounds and independent
fits. Retain the first structure index for an exact tie. Verify
each observation against the earlier readback. Keep every
conformer even when other indices give similar shapes.

The [free fit results](receptor_ensemble_screening.md#cdk2-conformer-results-and-replay--2026-12-26)
show that every compound has at least two compatible conformers.
For LZ9 all four fit within 1 Å but all 384 generated placements
miss the 2 Å cutoff.

## Checking the disk and protein at the free fits

Next reconstruct the proper rigid fit for each of the 224 mappings.
Apply the motion to the original ordered ligand, including hydrogens.
Check the mapped heavy-atom error against the saved value and
retain the complete symmetry-aware error separately. Compare
the existing ATP disk and 1HCK heavy-atom exclusion at the same
coordinates. Record the 1HCL outcome separately as before.

Report the number of compounds and conformers with at least one
fit within 2 Å that passes both primary checks. Show the four
compounds that missed every search separately and keep all
rejected fits. A passing fit demonstrates an allowed placement
under those checks. Failure at an optimal alignment leaves other
orientations and translations untested. These crystal-guided
coordinates must stay outside the original inspection lists,
generation counts and scoring.

### Fit checks before measuring the pocket — 2026-12-26

Use the [two saved panels](receptor_ensemble_screening.md#cdk2-conformer-results-and-replay--2026-12-26)
and the [constraint driver](../devtools/compare_cdk2_fit_constraints.py).
Within each compound keep the four conformers in order, then the
saved permutations within each conformer. Permutation entry j
identifies the ligand atom corresponding to reference atom j.
Move all atoms using the heavy-atom fit. Require agreement with
every mapped error within 10⁻⁸ Å. At the resulting coordinates
minimize over the same permutations again without moving any atom.
Use that unrounded symmetry-aware RMSD for the inclusive 2 Å test.

Evaluate every fit with the original aromatic disk and each
2,366-atom protein, including fits above the error cutoff.
A single aromatic ring must meet both the 4 Å center and 30°
unoriented plane conditions. Record each nearest heavy-atom pair.
Require a minimum separation of at least 1.2 Å in 1HCK. Check
1HCL independently. Count a conformer once if any one mapping
passes all three conditions together. Count compounds by the
same rule over their four conformers. Keep 2A6, N20, 292 and LZ9
visible as the four without a close pose in any original search.
The [local tests](../devtools/tests/scientific/test_cdk2_fit_constraints.py)
cover the mapping direction, unused hydrogens in the fit, unit
changes, independent vetoes, disk geometry and corrupted inputs.

At least one [free fit](receptor_ensemble_screening.md#cdk2-disk-and-protein-at-the-free-fits--2026-12-26)
passes both primary checks within 2 Å for ten compounds including
2A6, N20, 292 and LZ9. In those four compounds the matching rings
of these passing fits are all farther than 1.5 Å from the disk
center. The original searches held each selected ring parallel
to the disk within a 1.5 Å displacement.

## Can parallel rings reach the cutoff?

For all twelve compounds compare the original 1.5 Å center limit
with the full 4 Å disk radius, keeping the selected ring parallel
to the disk. Use every starting conformer, ring, mapping and both
orientations of the plane normal. Start from each ring's first
oriented placement in the original file. Turn about the disk
normal in 0.1° steps over a full circle. For each turn choose
the center displacement minimizing the mapped heavy-atom RMSD
within each radius. This comparison uses the reference.

Keep the best placement per conformer and radius, its generating
indices and a lower bound for all intermediate angles. A half-step
turn moves an atom by at most twice its distance from the ring
center times the sine of a quarter step. Use the RMS of those
bounds to bracket the optimum. A grid RMSD ≤2 Å demonstrates
reachability. A lower bound above 2 Å excludes it within this
parallel family. Classify a straddling interval as unresolved.
Verify against all original generated errors and both free and
rigid fit controls. Test the disk and receptor minima at each
retained position. A failed clearance there cannot exclude other
placements. Preserve all search outcomes and inspection choices.

### Parallel ring checks before measurement — 2026-12-26

Use the [panel and conformer inputs](receptor_ensemble_screening.md#replaying-the-fitted-positions).
The [driver](../devtools/compare_cdk2_parallel.py) uses the same
MolSysMT rotation convention as the original placements. For the
second direction first turn 180° about the cross product of the
disk normal and its least aligned Cartesian axis. Positive azimuth
follows the right hand rule about the stored disk normal.

Project the difference of heavy-atom means onto the closed ball
about the disk center. Add the squared projection residual to
the centered mean squared error. Keep both exact grid minima
and the coordinates of each winning placement. Limit the latter
to 10⁻¹⁰ Å inside the radius at the boundary to absorb unit
conversion roundoff. Require agreement between the two errors
within 10⁻⁸ Å. Use the actual coordinates for the upper bound,
disk, RMSD and protein decisions. Use the full radius for the
lower bound. Take the minimum over all rings after subtracting
each ring's own angular allowance.

Keep every grid minimum and index in conformer, ring, direction,
mapping and radius order. Resolve exact ties by the first index
along those axes, then by the first angle. Keep the winning
coordinates in conformer and radius order. Check both proteins
even for positions outside the cutoff. The [local controls](../devtools/tests/scientific/test_cdk2_parallel.py)
include a known optimum halfway between two angles across 360°.

The orientation guard stopped the first attempt at `d8c205c` before
any scan. The InChIKey file in the fit metadata precedes ring
orientation. Use `freeze/original/<compound>.h5msm` and require
its pinned digest to equal that of `prepared/<compound>.h5msm`.
Check the starting planes again with the same tolerance. The
earlier rigid fits allow any starting orientation.

The [parallel comparison](receptor_ensemble_screening.md#cdk2-parallel-ring-limits--2026-12-26)
finds 33 compatible conformers at either radius. The original
searches reached 17 of them. 292 and LZ9 have close parallel
placements that clear both proteins at 1.5 Å. For 2A6 and N20
the lower bounds exceed 2 Å even at 4 Å.

## Does tilt help at 96 placements?

Compare four searches on the same twelve compounds. Cross the
original and expanded center limits with parallel and tilted
rings. Use the original 96 structures as the common input.
Keep conformers, selected rings, structure indices and atom
order fixed. Multiply each selected ring's displacement from
the disk center by 1 or 4/1.5 as appropriate. Verify that
the unchanged arm recovers the original coordinates and choices.

For the tilted arms, sample the 30° cone in equal solid-angle
intervals. For zero-based structure index i use
`u = ((53*i) % 96 + 0.5) / 96` and
`cos(tilt) = 1 - u*(1 - cos(30°))`. Turn the ligand about the
selected ring center. Use an axis in the disk plane, starting
at the tangent defined for the half turn above and advancing
by the golden angle `π*(3 - sqrt(5))` per index about the stored
normal. Keep the same tilt at both center limits.

Use the existing ATP disk, both proteins and the contacts-first
ordering from the [transfer comparison](#testing-one-reserved-place-on-a-separate-cdk2-panel).
Freeze coordinates, decisions, complete orders and five choices by
digest before reading the reference ligands. Keep all reference
fits, bounds and measured errors out of generation and selection.
Report close compounds and positions before exclusions, after
1HCK and within five, including gains, losses and short lists.
Show all compounds and the four earlier misses separately.
The earlier outcomes informed this design. Treat it as a
retrospective comparison on this panel.

### Paired tilt controls before generation — 2026-12-26

The [driver](../devtools/compare_cdk2_tilt.py) reads the pinned
[transfer inputs](receptor_ensemble_screening.md#replaying-the-second-panel).
The four files per compound are `original`, `tilt`, `wide` and
`wide_tilt`. For the original file retain the exact coordinates
and screens. Recompute its contact order and require agreement
with the original choices. Screen each new position with the
same native disk, exclusion and donor distance checks. Ring
displacements include the component along the disk normal.

Report changes at fixed radius when adding tilt and at fixed
orientation when expanding the radius. Use compounds with any
recovery as the main comparison within each stage. Also report
the number of positions recovered and corresponding indices
that enter or leave the recovered set. A shared index identifies
a starting placement across the four files. Coordinates can
differ at the same index. Keep empty pools in the denominator.

The plan binds both angle schedules, the two center limits,
input manifests and four decision files. The latter retain
SHA-256 of the ordered little-endian float64 coordinates in Å
alongside the earlier rounded digest. Check both digests,
structure order and the full contact ranking for all 48 files
before loading any crystal. The [offline controls](../devtools/tests/scientific/test_cdk2_tilt.py)
cover the cone and tangent convention, unit changes, matched
transformations, empty pools and altered schedules, decisions
and coordinates.

### Tilt choices before crystal readback — 2026-12-26

The [schedule](#does-tilt-help-at-96-placements) at
`aa3baf199e89b8eee56b95a65065f5f758d3a3c1` and the driver at
`c47cf5dfd84dea8835ebab6c79f59d1cd7b9c96f` preceded generation. For the
first execution, the [48 lists](evidence/cdk2_tilt_choices_20261226.csv)
are fixed before opening the reference complexes. The original
lists agree with the [prior choices](evidence/cdk2_transfer_choices_20261226.csv)
for all twelve compounds. Each file has 96 disk matches and at
least five primary matches. LZ9 has exactly five in `wide_tilt`.

| Placement | 1HCK eligible | With contact | Same donor in both | Unfilled places |
| --- | ---: | ---: | ---: | ---: |
| Original | 332 | 38 | 23 | 0 |
| Tilt | 289 | 24 | 14 | 0 |
| Wide | 222 | 13 | 10 | 0 |
| Wide and tilted | 187 | 14 | 9 | 0 |

Each row covers 1,152 placements and 60 choices. The two donor
columns count positions in the primary pool. Only the last one
requires the same donor to qualify in both proteins.

| Frozen record | SHA-256 |
| --- | --- |
| Transfer input manifest | `c99a0b3e49716de1022b6e522a22afb14d162bcb4f5c4e2b09a31b60453a2fdd` |
| `freeze/plan.json` | `fcee306de17915514c2cc733f14ef8cb015583d45ca48d014de8b000af75dc3c` |
| `original/orders.json` | `d7aca81a40912b6891b4a73efd36b61ed2a6850c4a55e1594aa9c3d70d0efb8a` |
| `tilt/orders.json` | `a0f9516ddaf12fbc3e64030d897d27af76b21ce742b8fdd946516e04f23f20e5` |
| `wide/orders.json` | `ec1e13121d999ae6e9f330631fb026adbd8c67cfd8010a6a964ff4b8b616fab5` |
| `wide_tilt/orders.json` | `b5939efcdef00c89e1407fa33e382d4b272cba0ce70e3ba692e4008edcd30884` |
| `choices.csv` | `500a2389fab2a9f676bbb6651f775cb960da7341ab916d49ae770107fcbc4b72` |

For the second provider require the same plan digest and
complete choices before measuring either set of RMSDs.

### Additional translation diagnostic before readback — 2026-12-26

Once the [fixed choices](#tilt-choices-before-crystal-readback--2026-12-26)
have been evaluated, ask whether each of those 96 orientations
can reach 2 Å with the best translation alone. This secondary
question was added after seeing the numbers of primary matches.
Keep the original results, the selected ring, orientation and
radius fixed. Use the crystal only in this separate calculation.

For each placement subtract the squared separation of the
heavy-atom centroids from the measured squared RMSD. This
contribution is identical for every mapping. Find where the
selected ring center would be with coincident centroids. Add
back the squared distance of that point from the closed ball
of allowed centers. Take the square root to obtain the minimum
error over translations. Check by directly translating each
ligand and enumerating its mappings. Count positions within
2 Å before protein exclusion. A passing minimum leaves protein
clearance and selection unresolved. A failure excludes that
fixed orientation and ring at the corresponding center limit.

The [calculation](../devtools/compare_cdk2_tilt_centers.py) reads
a separate digest for the evaluated results and checks the
selection again. The [three local controls](../devtools/tests/scientific/test_cdk2_tilt_centers.py)
check the direction of the shift, mapping invariance, equality
at the cutoff, impossible errors and mismatched inputs.

### Attribution check after readback — 2026-12-26

At `ee5affd9e87bdd889b1b51e0d96941c3567c1b4b` both providers
returned identical errors and translation bounds. The detached
readback credited RDKit alone and the translation capture was
empty. Keep these initial captures and outputs. Explicitly
record the direct MolSysMT operations for the protein fit and
the ring and ligand centers at completion of their respective
stages. Repeat both calculations against the unchanged selection
and compare all four scientific result files byte for byte.
Check the two bibliographies separately in a fresh process.

### What the tilted searches recovered

Both providers reproduced the [fixed choices](#tilt-choices-before-crystal-readback--2026-12-26)
and [measured results](receptor_ensemble_screening.md#cdk2-tilt-at-96-placements--2026-12-26).
Tilting reduced recovery in five choices from three compounds
to zero at 1.5 Å. Both wide searches recovered LZ7 and N69.
Among the four earlier misses, only the parallel direction at
LZ9 index 7 can reach 2 Å by translation alone. For 292 the
earlier parallel scan already demonstrated a close placement
with another turn. Keep the original comparator and public score.

## Can a turn alone rescue the sampled centers?

Use the same 48 files. Keep each selected ring center, plane,
conformer and atom order fixed. For each placement test the full
circle about the selected ring normal, including the tilted
normal when applicable. Compare the original error with the best
possible error under this turn alone and the existing translation
bound. Count indices at or below 2 Å under either motion, both
separately, or neither. Report all compounds and distinguish the
four earlier misses.

For a fixed atom mapping the squared error is a constant plus
one cosine and one sine of the turn angle. Recover those terms
from quarter turns and minimize over the circle and all original
graph symmetries. Check the unchanged angle against the frozen
error. Verify minima independently at the resulting coordinates.
Test the disk and both clearances at retained close minima and
keep failures visible. Other angles may clear the protein even
if the minimum fails. This is a reference-guided diagnostic.
Keep these turns out of the inspection lists.

### Turn comparison protocol — 2026-12-27

The [driver](../devtools/compare_cdk2_turns.py) reads three
pinned manifests for the [transfer panel](receptor_ensemble_screening.md#second-cdk2-panel-results-and-replay--2026-12-26),
[conformer fits](receptor_ensemble_screening.md#cdk2-conformer-results-and-replay--2026-12-26)
and [paired tilt searches](receptor_ensemble_screening.md#cdk2-tilt-at-96-placements--2026-12-26).
Use the same archived editable input bytes with each provider.
Check the frozen plan, choices, atom and structure order, coordinates,
reference identities and prior errors before interpreting any results.

For each of 96 indices in each file use the centroid and signed
least-squares normal of its scheduled ring from MolSysMT. Evaluate
the mean squared heavy-atom error at 0°, 90°, 180° and 270° for
each archived graph permutation. For samples `q0` through `q3`,
let `c = (q0 + q2) / 2`, `a = (q0 - q2) / 2` and
`b = (q1 - q3) / 2`. The minimum of
`c + a cos(t) + b sin(t)` is `c - hypot(a, b)`.
Use `atan2(-b, -a)` in radians, zero for a constant error and
the first mapping in archive order for an exact tie. Apply
the winning turn to all atoms. Recompute the unrounded RMSD
from those coordinates. Check the predicted squared error within
1e-10 Å² and the starting and free-fit bounds within 1e-8 Å.

Use 2 Å inclusively. Partition each file into turn alone,
translation alone, either independently, and neither. Compare
before any protein checks. At each qualifying turn minimum test
the original 4 Å ATP disk and the 1.2 Å heavy-atom clearance
independently in 1HCK and 1HCL. Keep both nearest pairs and
the matched ring, which can differ from the rotation ring.
A file with zero qualifying turns has no minimum to screen.
Do not count a missing screen as evidence of clearance.

Verify each minimum independently by projecting centered probe
and target vectors perpendicular to the ring axis and maximizing
their correlation. Check the resulting coordinates, RMSDs and
nearest distances within 1e-8 Å, and require exact agreement on
cutoff membership and group indices. Keep this retrospective
diagnostic separate from pose generation, contact order and the
public score.

### Another angle after a veto — 2026-12-27

The [first calculation](../devtools/compare_cdk2_turns.py) at
`86a3f317c10f9db83e13d87673f9fcac260ee140` found
[273 close minima](evidence/cdk2_turn_minima_20261227.csv) in
[48 files](evidence/cdk2_turns_20261227.csv). The two providers
agreed on results SHA-256
`26ca5245392a108fbbfe415f50584e45467c4fb69a3c28f06ba70513cceb9365`.
All 273 matched the ATP disk. Of these, 208 passed both proteins.
After seeing those counts, add a [control](../devtools/compare_cdk2_turn_clearance.py)
for the other 65. Ask whether a **single turn** at the same center
can reach 2 Å and clear **both** proteins by at least 1.2 Å.
This extra test leaves the primary-only inspection rule unchanged.

Start with 16 equal arcs in increasing order from −π to π.
At each midpoint, try all heavy-atom mappings. For half-width
`h` and maximum heavy-atom distance `r` from the center, every atom
moves at most `2 r sin(h/2)` from its midpoint position. This
bounds the change in RMSD under every permutation and in every
pair distance. Drop a whole arc only if even that allowance
plus 1e-8 Å cannot satisfy a threshold. Protein atoms farther
than `r + 1.2 Å + 1e-8 Å` from the center cannot veto any turn.

Keep the first passing midpoint, then recheck the original disk
and each full protein separately. Otherwise bisect the remaining
arcs. An empty set excludes the whole circle. Stop with an
unresolved result after 17 levels or before a level with more
than 128 arcs. Independently check witnesses and exclusions using
the angles where a squared RMSD or squared pair distance reaches
its threshold. No alternate angle enters the five choices.

### What the turns establish

At 1.5 Å both orientations at 292 index 86 admit a close turn
that clears both proteins. LZ9 needs a different center for
the known parallel translation at index 7. For 2A6 and N20
neither motion alone reaches 2 Å. A failed clearance at the
best angle excluded 65 minima from the joint check, yet 36
of those starting positions admit another common angle. The
[verified tables](receptor_ensemble_screening.md#cdk2-turns-at-frozen-centers--2026-12-27)
keep every outcome. Keep the existing score and inspection
budget. A crystal-guided angle cannot be used in selection.

## Do the sampled planes permit a turn and a translation together?

The 4,180 starting positions where neither motion suffices
on its own still admit both motions together as a test. First
resolve whether any sampled planes work for 2A6 and N20.
Use 292 and LZ9 as controls, then report the whole panel.
Keep each scheduled ring, normal direction, conformer, mapping
set and center limit. The original six degrees of freedom of a
rigid ligand are restricted here to one turn and a translation
inside the center ball.

Use a full-circle angular grid and project the ideal center
onto the ball at each angle as in the [parallel comparison](receptor_ensemble_screening.md#cdk2-parallel-ring-limits--2026-12-26).
Bound the gaps with the heavy-atom displacement to the nearest
grid angle at unchanged translation. Include the zero turn
and the [best fixed-center turn](#turn-comparison-protocol--2026-12-27)
as controls. The combined minimum must be no worse than either
separate minimum and no better than the free fit. Deduplicate
equivalent parallel scans only after checking conformer, ring
and direction. Preserve per-index counts and any unresolved cases.

Independently reconstruct the bounds and screen the attaining
positions. A clash there leaves clearance elsewhere open. Keep
this test separate from the five choices. If the sampled planes
exclude 2A6 or N20 even with both motions, revisit the direction
schedule. If they work, test a finite allocation of centers and
turns with the original budget and no crystal access.

### Combined motion protocol — 2026-12-27

The [combined driver](../devtools/compare_cdk2_combined.py)
reads the four checked archives for the transfer panel, free fits,
tilt and [fixed centers](receptor_ensemble_screening.md#cdk2-turns-at-frozen-centers--2026-12-27).
Use the same 48 files and all 4,608 indices. Process 2A6 and N20
first, then 292 and LZ9 and the other eight compounds. Keep
repeated parallel planes as distinct starting indices. Every
sample rotates in the original direction family about its own
signed least-squares normal. No plane flips or ring changes.

Use the [same four quarter turns](../devtools/compare_cdk2_turns.py)
to recover the centered squared error per mapping and the ideal
ring offset in each dimension. Both are a constant plus a cosine
and a sine term. The ideal offset aligns the heavy-atom means.
At each angle project it onto the ball of radius 1.5 or 4 Å
about the ATP disk center. Add the squared projection residual
to each centered error. Measure the original angle with its
optimal translation and reproduce the earlier translation bound.

Start with 3,600 equal intervals. Include angle zero and append
the best fixed-center angle as one extra trial at each resolution.
Break exact ties by angle index, then mapping index. Subtract
`2 r sin(π / (2 m))` and 1e-8 Å from the regular grid minimum
and clamp at zero. Here `m` is the number of intervals and `r`
is the RMS heavy-atom distance to the scheduled ring center.
This lower bound covers any intervening turn at its optimal
translation. If the sampled minimum exceeds 2 Å but the bound
does not, double the grid up to 115,200 intervals.

Rebuild the winning position in original atom order, including
hydrogens, with the [parallel control's](../devtools/compare_cdk2_parallel.py)
1e-10 Å boundary inset. Use its measured error as the upper
bound. Require agreement with the prediction within 1e-8 Å.
Keep unresolved brackets explicit. No index previously within
2 Å by one motion may be lost. Check the ATP disk and both
protein clearances at every retained position, even outside
2 Å. Always distinguish those passing at the measured position
from geometric reachability. These positions depend on the crystal.

Independently reconstruct the bounds using the deposited complexes
and another rotation calculation. Require agreement within 1e-8 Å
for positions, RMSDs and distances and exact classification and
index agreement. Compare all four searches per compound and keep
the earlier controls separate from indices requiring both motions.

### Another turn at the fitted center — 2026-12-27

The combined motions reached 2 Å at 1,297 indices. Of those,
258 failed at least one clearance at the selected position.
For N20 at 1.5 Å the only close position failed in 1HCL.
After seeing these results, use the [alternate turn driver](../devtools/compare_cdk2_turn_clearance.py)
with `--combined` on **all 258** vetoes. Start from the archived
coordinates and turn about the scheduled ring through its newly
fitted center. Hold that center fixed. Keep both earlier checks
as separate controls.

Use the [same interval test](#another-angle-after-a-veto--2026-12-27)
and independently solve the angular inequalities at these centers.
Confirm the ATP disk, the 2 Å limit and both 1.2 Å separations at
each new witness. Report unresolved intervals and exclusions at
these centers separately. Count the union with the earlier
fixed-center witnesses by file and structure index. Failure
at one or both centers leaves clearance at other centers open.
Neither the placement budget nor the five choices change.

### What the sampled planes allow — 2026-12-27

The [combined results](receptor_ensemble_screening.md#cdk2-combined-motions--2026-12-27)
settle the question for this panel. A parallel ring still
excludes 2A6 and N20 even at 4 Å. At 1.5 Å, the existing tilted
planes admit at least one close position per compound passing
both proteins, including N20 after an additional turn. Of 4,608
indices, 869 require both motions to reach 2 Å and 839 of those
have a position clearing both proteins. The best sampled fit can
clash when another turn at the same center works. No angle works
at 32 fitted centers. Other translations remain open there.

### Next test at 96 placements

**Deferred on 2026-12-27.** This proposal changes the population of poses.
The [fixed comparison](#decision-on-the-added-site--2026-12-27) gives
no reason to reopen sampling. Review any future site sampling with
BindingMT. The original design follows.

Start with the 1.5 Å tilted arm, where the five frozen choices
miss every compound despite the geometric result. For each of the
96 indices keep the conformer, ring and tilt unchanged. Compare
the existing schedule with a different allocation of centers,
a change of in-plane turns and both changes together. Retain
the parallel search as a reference. Use one deterministic rule
across all compounds. Specify it and the paired comparisons before
generation. Never select angles or offsets from the fitted
positions, their indices or the reference ligand.

Reproduce the original orders. Keep the ATP disk, 1HCK eligibility
and contacts-first ordering. Freeze the new coordinates, checks,
orders and choices by digest before reading ligand references.
Compare coverage before exclusion, after 1HCK and in the first
five. Retain short lists, gains and losses. Report both index
counts and compounds. Keep the joint protein check separate.
Prior results informed the design, so even without crystal
access during generation this remains a retrospective panel.

## Comparing hypotheses on fixed CDK2 poses

Proposed on 2026-12-27 after the [design review](pharmacophore_strategy.md).
Does a more specific pharmacophore move a close pose into the first five
when the input structures and eligibility are identical? This is a
retrospective test. The transfer outcomes were known when we wrote this
plan. See the [decision](#decision-on-the-added-site--2026-12-27) for
the subsequent measurements.

### Recover the comparison population

Start from the [transfer archive and hashes](receptor_ensemble_screening.md#second-cdk2-panel-results-and-replay--2026-12-26),
[original choices](evidence/cdk2_transfer_choices_20261226.csv) and
[paired outcomes](evidence/cdk2_transfer_20261226.csv). Verify the manifest,
plan and coordinate digests before use. Keep all twelve compounds and all
four placement schemes (original, turn, shift and combined), with 96
structures in each file. Join by compound, scheme and `structure_index`.
Check each structure ID, chemical state, conformer, atom map and coordinate
system against its source. Keep the earlier four compounds, the tilt panel
and the crystal-guided positions out of this population.

Reproduce the native ATP disk decisions and 1HCK heavy-atom clearance
of at least 1.2 Å. Keep the same eligible indices in every comparison.
A 1HCL veto only affects secondary evidence. Reproduce the complete
[contacts-first order](#second-cdk2-choices-before-readback--2026-12-26)
and both archived prefixes. Stop on any disagreement. No pose generation,
ligand fitting, change of protonation, new exclusion or docking is needed.

### Separate site information from tie breaking

Commit the exact queries, numerical tolerances, provider identities, score
directions and tie rules before evaluating any new order. Keep one rule
for all compounds. Use the same eligible structures in each file.

1. **References.** Keep the original contacts-first order as the practical
   reference. Include file order and the essential 1HCK ATP disk alone.
   All 4,608 structures matched the disk. With structure index as the
   final tie breaker its binary decision must reproduce eligible file order.
2. **Geometry control.** For each matching ring compute the larger of its
   center distance divided by 4 Å and its plane angle divided by 30°.
   Use the smaller angle over both signs of the normal. Take the minimum
   of these per-ring maxima. Sort ascending, then by structure index.
   Both measurements must come from the same ring. Save all qualifying
   ring identities, raw values and ties. The native evaluator can choose
   another valid assignment. Preserve its record separately. This proposed
   order tests how much information the binary disk decision discards.
   It leaves native coverage unchanged.
3. **Added site.** Test the disk with one optional donor–H site facing the
   backbone O of Glu81 in **1HCK**. Require a verified recognition context
   and [carbonyl directions](public_cached_carbonyl_generation.md) before
   constructing complementary sites. Freeze projection distance, radius
   and target direction from the receptor and stated assumptions. Use unit
   weights and `min_fit_value=0`. The [evaluator](../pharmacophoremt/screening/pose_evaluation.py)
   shares one angular tolerance across sites. Keep it at 30° to preserve
   the disk test. Keep the two supported directions as separate complete
   hypotheses. Give priority to poses satisfying both sites in at
   least one hypothesis, then apply the geometry control order. Record each
   hypothesis and the actual donor–H and ring assignments. Never combine
   partial matches across hypotheses or proteins.
4. **Orientation control.** Repeat step 3 with a donor sphere at each
   corresponding center with the same radius. Compare the two to isolate
   the effect of orientation. The original 2.5–3.5 Å oxygen distance window
   remains a distinct contact heuristic. A verified donorless ligand such
   as LZM gives no donor support and must retain the geometry control order.
   Missing maps, unsupported geometry or missing required hydrogens leave
   the affected comparison unresolved. Preserve the independent controls.

### Decide what the evidence supports

Freeze full orders, tied groups, explanations, failures and the first five
eligible indices per file by digest before joining the known reference
errors. Retain every available choice in a short list. Use the original
symmetry-aware heavy-atom RMSD of at most 2 Å in protein-aligned coordinates.
Check the following [baseline](../docs/content/validation/cdk2_inspection_transfer.md#where-did-the-other-38-files-lose-coverage)
before interpreting any difference.

| Stage | Files with a close pose | Close poses |
| --- | ---: | ---: |
| Supplied | 20 / 48 | 62 |
| Eligible | 17 / 48 | 55 |
| Contacts first, up to five | 10 / 48 | 11 |

The primary comparison is the number of files recovered in five choices
using the directed query versus contacts first. Also compare each successive
control to isolate the source of a change. List every gain and loss, including
losses among the ten current successes. Report the first close rank, the
conditional result among the 17 recoverable files, the effect of ties at the
cutoff and all missing decisions. Distinguish the 28 files without a close
pose from the three that lost every close pose at clearance.

Summarize by placement scheme and by compound. The four schemes reuse input
structures. N5B accounts for four of seven recoverable misses and LZM for 35
of 55 eligible close poses. Show results with each compound omitted in turn.
Require independent replay of identities, orders and outcomes. Leave an
incomplete comparison open. Record a null or adverse result as such. Take an
added-site rule to an independent panel only if it improves on both the
practical reference and the geometry control across more than one compound.
A gain on this panel alone cannot justify a new public score.

### Fixed CDK2 rules before comparison — 2026-12-27

The [input replay](../devtools/check_cdk2_fixed_inputs.py) verifies the
original transfer manifest and plan, each H5MSM, chemical graph and
ordered conformer assignment, all disk decisions, both receptors' minima
and donor sets, the entire contact order and both original selections.
Keep all 48 files. The four archived eligible counts in scheme order are
332, 338, 353 and 349. Require these 1,372 poses for every new order.

The raw 1HCK mmCIF supplied the expected Glu81 backbone O but lacked
complete chemical connectivity for recognition. Prepare only the contiguous
observed chain A fragment 41–298 with MolSysMT. Use the charged termini,
HIE histidines, standard GLU, no disulfides and stored hydrogen counts in
the explicit peptide template. These are local model assumptions. Require
its graph definition SHA-256
`5ee7b54b865e2aa15565cc4d66d4b4bd2ae270f8cd7ae4bb513c8361b8daec2c`.
The name-for-name ARG map conflicts with the observed bond orders. Use
the [reviewed NH1/NH2 exchange](../tests/data/eralpha_interface/manifest.json)
and require complete one-to-one agreement on 2,079 atoms, including all
coordinates after preparation. Preserve the original 2,366 protein atoms
per receptor for clearance. The fragment only supplies a local direction.

Select Glu81 O (source index 611, fragment index 324) with support C and CA.
The preflight gave two supported carbonyl directions in 1HCK. Use both
separately with the experimental cached carbonyl profile. Project the donor
heavy atom 3 Å along each direction, the midpoint of the original contact
window. A 1 Å sphere permits a transverse displacement about the projected
point. This is an explicit geometric choice without calibration. Use the
opposite unit vector for D→H and the shared 30° tolerance. The positional
control removes just that vector. Keep the disk essential, donor optional,
unit weights and zero minimum coverage. Preserve all four native queries.

Use the minimum of the larger normalized center and angle errors over
qualifying rings as specified above. Apply the evaluator's numerical
slacks at the boundaries. Use the full precision key, then ascending
structure index. For each added-site order, prefer a complete match in
either direction, with no extra credit for both. Then use the same ring
key and index. Record ties before the final index and the possible range
of recovery at the fifth position. Count file order as a deterministic
control. The disk-only decision ties the entire eligible set.

Save assignments and complete orders before joining previously measured
reference errors. Independently reconstruct the geometry and choices,
using 1e-8 Å for length agreement and 1e-5 degrees for the angle near
parallel planes. Require exact agreement on admissions, complete orders,
tie groups and results. An increase over both references must occur in
at least two distinct compounds, with positive net file gains against
each comparator, to support another panel.

#### Inputs admitted for selection

The [input replay](../devtools/check_cdk2_fixed_inputs.py) committed in `1173710`
reproduced all decisions and both ordered prefixes in all 48 files.
The input ledger `baseline/inputs.json` in
`phmt-cdk2-fixed-20261227.c0VPNsI5` has SHA-256
`c62e23696325cdc0d419fefb36be321695b89f9dc6cf37ec551af1b232bde66b`. Use
[MolSysMT](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1)
for preparation and recognition. The [selection driver](../devtools/compare_cdk2_fixed_sites.py)
checks this ledger against the archived files and reloads the four native
queries before applying them. Keep the six orders for every file. The
`contacts` reference uses the original priorities, decreasing separation
and index. The `file` and `disk` controls differ only in their tie groups.

#### Fixed choices before readback — 2026-12-27

At `62b3368` the [selection driver](../devtools/compare_cdk2_fixed_sites.py)
completed 5,488 native evaluations on 1,372 eligible poses. The
[choices](evidence/cdk2_fixed_choices_20261227.csv) cover all 48 files.
The digest of `selection/freeze.json` is
`15ce19ed69b77a24420d7e3e93d058e53550346247c8c2f6512bb4077f6944b9`. It binds the
input ledger, receptor map, four native queries, explanations, complete
orders, ties and the choices CSV with SHA-256
`1ad9760c1e782506749d49f5ff3d225c0a1dc54bcf5356d9838d9a98478c1fca`. Use the
[readback](../devtools/read_cdk2_fixed_sites.py) and [independent checks](../devtools/verify_cdk2_fixed_sites.py)
only after recording the selection. Keep the retrospective interpretation.

#### Numerical sensitivity after readback — 2026-12-27

At `9dc7256`, [strict replay](../devtools/verify_cdk2_fixed_sites.py)
first stopped on the original LZ5 geometry order. Its first two
structures by ring error exchange ranks. Native arccos and an independent
covariance-plane calculation using atan2 disagree near a perfectly
parallel plane. The archived orders fail the exact agreement criterion.
Keep the original comparison, its failure and its thresholds.

For a separate sensitivity check, reconstruct all orders from the
saved distances and angles, independently verify the geometry, and
count changes in orders, ties, top-five membership, first close rank
and coverage. Repeat ordering with a ring error of zero **only when**
both the center distance is at most 1e-8 Å and the angle is at most
1e-5 degrees, the numerical agreement limits declared above. Compare
the two calculations independently under this rule. Retain ties and
explicitly bound recovery when they span the fifth place. Report every
disagreement at full precision. Keep the activation of this check
separate from strict replay. This diagnostic was designed after seeing
the results. It cannot qualify a new score.

### Decision on the added site — 2026-12-27

The [comparison](../docs/content/validation/cdk2_fixed_sites.md) gives
an adverse result. Contacts first recovered ten files, geometry five,
position five and direction four of the 17 with eligible close poses.
The two gains against contacts came from N5B. Eight files lost coverage.
None of the 18 directed matches was close. Keep this study retrospective
and the public score unchanged. The rule fails both advancement criteria.

[Exact order verification](receptor_ensemble_screening.md#independent-reconstruction-and-exact-rank-failure)
remains open for nearly parallel rings. The independent calculations
preserved membership in all 288 five-pose lists. The separate numerical
check preserved every coverage decision. Do not promote an exact rank
claim on this evidence. Continue with the [guided and expert task](pharmacophore_strategy.md#order-of-work-and-acceptance).
