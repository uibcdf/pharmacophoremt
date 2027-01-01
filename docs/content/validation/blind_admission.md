# Which searches are ready to compare?

**All 18 searches awaited admission at this checkpoint.** The
[later handoff](panel_choices.md) contains 16 real poses from nine
searches. The identifiers and
preparation review come from BindingMT. The two exchanges below
use artificial searches. They verify that the choice comparison
can separate empty returns from missing measurements.

[Reproduce the accounting](../cookbook/blind_admission.ipynb) or
[inspect the geometric rules](fkbp_applications.md#keep-outcomes-away-from-choices).
Liliana M. Moreno-Vargas owns this 2026-12-31 receiving control
under [#214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214)
with [BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130).
See the [audit result](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/blind_admission_20261231.json)
and [replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/fkbp_cores.md#reproduction).

## Check the registration before any real searches arrive

The [admission snapshot](https://git.uibcdf.org/MolI/bindingmt/src/commit/497239f803b2f3d382e2ad88f391dd1e3293090c/devguide/validation/data/docking_followup_2026-12-31/README.md#admission)
covers 3MQD, 2Y71, 4B78, 4B35, 5HKO and 3SSJ. Each has three
registered seeds, 123 to 125. None repeats a PDB identifier from
the earlier [redocking controls](ensemble_decisions.md) on 181L,
5X72, 1HSG and 1STP. This is a narrow entry-level check. It says
nothing about independence of protein families or ligand series.

The snapshot reports zero protein and water hydrogens in all six
inputs. Four ligand sources are marked constructed. The remaining
two, 62W and FNU, carry unresolved conflicts. BindingMT owns the
molecular state review, correspondence and actual docking. Keep
all identifiers even if a preparation fails.

## Distinguish three denominators

Reopen the [BindingMT exercise](https://git.uibcdf.org/MolI/bindingmt/src/commit/497239f803b2f3d382e2ad88f391dd1e3293090c/devguide/validation/data/docking_followup_2026-12-31/README.md#blind-exchange-control)
and the [PharmacophoreMT exercise](fkbp_applications.md) in nm and Å.
Each table below uses one artificial set only.

| Disposition | BindingMT fixture | PharmacophoreMT fixture |
| --- | ---: | ---: |
| Complete measurement | 9 | 10 |
| Executed but empty | 1 | 2 |
| Returned with missing measurement | 1 | 2 |
| Engine failure | 1 | 2 |
| Preparation failure | 3 | 2 |
| Unavailable input | 3 | 0 |
| Registered | 18 | 18 |

Compare pose choices on 9 and 10 searches respectively. Including
known empty returns as search misses gives 10 and 12 searches with
known recovery. Keep all 18 in the registration. The same identifiers
across fixtures do not represent independent trials. No measured
ranking result follows.

Recheck overlap, prepared hashes and ordered atom maps on new input.
The [reader](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/blind_redocking.py)
first receives only the search export. Independently record the real
choice digest before requesting the separate outcome table.
