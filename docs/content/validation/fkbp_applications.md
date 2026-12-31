# How much evidence can a panel supply?

**Only the FKBP51 starting geometries in this exercise are
experimental inputs.** The pose choices use fabricated coordinates
and outcomes to test the receiver. The paired power calculation
explores explicit assumptions.

[Follow the three examples](../cookbook/fkbp_applications.ipynb)
or read the [measurements](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/fkbp_applications_20261231.json).
Liliana M. Moreno-Vargas owns this 2026-12-31 follow-up to the
[application controls](ensemble_decisions.md) under
[#213](https://git.uibcdf.org/MolI/pharmacophoremt/issues/213),
[#214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214) and
[#215](https://git.uibcdf.org/MolI/pharmacophoremt/issues/215).

## Keep alternative residues intact

Read the [paired water inventories](fkbp51_methyl_water.md) and
separate the two ligand positions in 7APQ. Choose all atoms from
one alternative of each local residue together with its common atoms.
Count a residue as local when any alternative has a heavy atom
within 5 Å of the ligand, site water or control oxygen.

| Crystal | Local alternatives | Possible combinations over the protein | Local choices per starting inventory |
| --- | --- | ---: | ---: |
| 7APQ | Ser80 and Ile122 | 128 | 4 |
| 7APW | Arg73 and Ser80 | 16,384 | 4 |

The six inventories give 24 coordinate sets. All retain the four
control contacts at 3.5 Å and avoid protein heavy contacts below
2 Å to ligand or site water. The separate 2.202 Å ligand carbon to
water contact remains in wet 7APQ B under every local choice.
These combinations enumerate possibilities. Their occupancies do
not establish the joint probability of a choice. Distant alternatives,
solvent, hydrogen placement and ligand parameters still need review.

## Keep outcomes away from choices

BindingMT [registered 18 searches](https://git.uibcdf.org/MolI/bindingmt/issues/130)
across six entries. At registration there were no search or recovery
results. The [receiver](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/blind_redocking.py) accepts a
separate mapped search table and creates choices without reading
any reference. The registration and search exports are bound by
digest. Keep the choice digest before opening outcomes.

The center rule selects the first ligand heavy-atom centroid within
4 Å of the registered box center. The directional rule additionally
requires an oxygen 2.5–3.5 Å from a supplied receptor N or O along
its hydrogen direction within 30°. This tests placement only. Both
rules keep the native order. A zero choice is an abstention. An
unavailable donor inventory leaves the directional choice unknown.

In the **synthetic** check two later poses rescue misses and two
alternatives lose a first success under the directional rule.
Abstentions lose two further successes. The other searches include
missing references and simulated failures. The receiving tests also
reject leaked labels and changed pose order. [Actual evaluation](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/pending_proposals/fixed_pose_panel.md)
requires BindingMT exports with the original correspondence.

## Size the paired comparison

With a fixed net gain of 0.10 and discordance probability *d*,
wins have probability (*d* + 0.10)/2 and losses have probability
(*d* − 0.10)/2. Average the exact two-sided binomial test over the
possible number of discordant pairs at a 5% significance level.

| Discordance | Power at 100 positive pairs | Power at 200 | First size reaching 80% among those tried |
| --- | ---: | ---: | ---: |
| 10% | 94.2% | 100.0% | 100 |
| 20% | 54.4% | 87.5% | 200 |
| 40% | 29.9% | 56.9% | 400 |
| 60% | 21.4% | 41.2% | 800 |

With four positives, even four wins have a two-sided probability
of 0.125 under the null. Power is zero for this particular test.
The historical 15 negative labels allow only 1.5 expected false
positives at 10%. This illustration assumes independent positive
cases and fixed thresholds. It cannot size the final series-based
study with estimated thresholds. Reserve independent negatives,
keep related compounds together and verify actual costs before
[admitting a screening panel](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/pending_proposals/paired_ensemble_screening.md).
The [run record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_transfer.md)
retains the sources, controls, checks and update conditions.
