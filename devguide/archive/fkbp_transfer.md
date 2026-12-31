---
summary: Compare directional observations, kinetic persistence and FKBP family transfer.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/216
status: resolved
opened: 2026-12-31
closed: 2026-12-31
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_transfer.py
normative: devguide/fkbp_transfer_sequence.md
blocked_by: []
supersedes: []
---

# Does a directional representation transfer?

The [ten registered follow-ups](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/cd425d1a59e4a2e0778d28e85bd6bc2d7b422b4c/devguide/fkbp_transfer_sequence.md)
precede the scores and preserve the experimental decision rules.
This closes the bounded [#216](https://git.uibcdf.org/MolI/pharmacophoremt/issues/216)
experiment. It does not establish an MSM, screening benefit or
certified chemical graph. The [molecular lesson](../../docs/content/cookbook/fkbp_transfer.ipynb)
and [application lesson](../../docs/content/cookbook/fkbp_applications.ipynb)
are offline replays. The [checkpoint](../checkpoint.md) records
the next decision. Liliana M. Moreno-Vargas owns the 2026-12-31
record. Review on changes to input correspondence, sampling or the
state definition. Retain this run separately from any later test.

## Inputs and provenance

The [prior archive](../ensemble_validation_sequence.md#shared-run-on-ixtlilton)
binds the original FKBP12 and FKBP51 inputs. For the new protein
we received the [3KZ7 crystal](https://files.rcsb.org/download/3KZ7.cif),
[ATLAS descriptor](https://www.dsimb.inserm.fr/ATLAS/api/ATLAS/metadata/3kz7_A)
and [ATLAS protein archive](https://www.dsimb.inserm.fr/ATLAS/api/ATLAS/protein/3kz7_A)
on 2026-12-31. Credit the [ATLAS authors](https://doi.org/10.1093/nar/gkad1084).
Original data and coordinate derivatives remain in shared storage
under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Preserve the provider README in the archive and the [wwPDB terms](https://www.wwpdb.org/about/usage-policies).

The [input reader](../../devtools/fkbp_directions.py) verifies four
source hashes. The two crystallographic sequences have a unique
optimal alignment under the specified gap and substitution scores.
Both trajectories have a shorter coordinate inventory than their
compiled runs. Under [MolSysMT #830](https://git.uibcdf.org/MolI/molsysmt/issues/830)
we confirmed the unsupported native atom inventory on all six TPRs.
Compare [counts and hashes](../evidence/fkbp_inventory_20261231.json)
against the MDAnalysis protein selection, atom sequence, masses, internal
edges and absence of cut edges. The 3KZ7 hydrogen labels move an
initial digit to the end in 178 positions. No other differences are
permitted. The missing producer map limits the interpretation of
the apparent prefix match. Check every frame time and step, verify
the initial positions and independently read indices 0, 1, 5000
and 10000 with MDTraj per replica. Retain positive times only.

## Molecular results

1. The [full comparison](../../docs/content/validation/fkbp_transfer.md)
   uses three local targets, three signed clearances and optional
   donor axes. Each target already projects the bond direction.
   The reproducible paired changes for the extra directions fail
   the declared improvement test. Retain the simpler baseline for
   this event. Keep whole-chain and eight-center controls visible.
2. [Assignment and forecasting](../../devtools/fkbp_partition.py)
   use the first uncovered observation for each radius prototype
   and reject tied nearest centers within 1e−10 nm. Keep unseen
   cells and tied dominant axis components unevaluable. A negative
   label interrupts every crossing prediction window. On 9,990
   requested R3 windows, exact intersection of all methods gives
   only 3,484 and 4,910. Compare methods on identical times.
3. Metabasis records directed counts. SciPy supplies the earlier
   complete-linkage comparator. Shuffling R3 labels reduces the
   candidate grouping to one group for each protein. Counting
   equal endpoints at 100 ps includes 4,241 and 3,622 interrupted
   visits. A predictor conditioned on the previous and current class
   changes error by −0.000149 and +0.000111 against the current class
   alone. Kinetic support fails. No inter-protein state ID matching
   is assumed for independently fitted models.
4. [Transfer](../../devtools/fkbp_transfer.py) transforms positions
   with rotation and translation and rotates vectors only. Across
   30,000 FKBP25 observations, 9,799 exceed the frozen FKBP12 class
   distance limits. The model stays unchanged. Report all windows
   and also the subset inside the limits at the origin. Transfer
   fails to outperform the FKBP12 frequency predictor consistently.
5. [Elastic sampling](../../devtools/fkbp12_ensemble.py) uses the
   same twelve coefficient rows at each amplitude. Test retained
   structure, draw, index and coefficients on readback. Store the
   limiting bond, original and displaced lengths and every new
   close pair in each history. Counts include both kinds of failure
   when they overlap. No accepted proposal adds a class.
   See [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13).
6. The [independent replay](../../devtools/verify_fkbp_transfer.py)
   checks all labels and predictions under both unit policies,
   compares each of 24 matrices by direct enumeration, and checks
   each R1 representative from a separate trajectory read. The
   eight reopened native models retain three target centers and
   all mapped heavy exclusions. Per-frame data, detailed witnesses,
   individual models and Ackredit captures stay with the inputs.
   [Summary](../evidence/fkbp_transfer_20261231.json).

## Application controls

The [paired alternatives](../pending_proposals/fkbp51_starting_waters.md),
[blind receiver](../pending_proposals/fixed_pose_panel.md) and
[power scenarios](../pending_proposals/paired_ensemble_screening.md)
share [one set of outputs](../evidence/fkbp_applications_20261231.json).
Only the coordinate alternatives use measured molecular data in this
part. The pose fixtures are synthetic. BindingMT retains all searches
and references. [Tests](../../devtools/tests/scientific/test_fkbp_applications.py)
check label leakage, altered inputs, missing searches, reversed
reference order, abstentions, units and exact power by direct small
sample enumeration. The four related external issues remain separate
from the local kinetic result.

## Shared run on Ixtlilton

Under the [shared root](../validation_collection.md#shared-validation-data-on-ixtlilton)
use `phmt-transfer-20261231.LN4lf8tt`. Its verified
`SHA256SUMS` has 150 entries and SHA-256
`cb7da5aa2ca66f6211c65c1f286e55d173303af372156851b998a636282fb56b`.
The group-readable archive contains the original inputs, both unit
runs, predictions, proposal histories, independent probes, local
coordinate variants, registration, mock ledgers, attribution and
execution logs. From that directory run `sha256sum -c SHA256SUMS`.
From the implementation checkout verify the 22 files listed by
`sha256sum -c "$run/source.sha256"`. The failed trial saw string
step identifiers. The corrected comparison checks every converted
integer against the expected step sequence.

`environment.txt` records the Python 3.14.10 environment, native
hashes and editable origins at retention. The design commit was
checked out with the implementation in the worktree. Use the file
hashes to identify that code. The editable version string predates
this work. MolSysMT was at `a76597dd3dd6fb8adf6b5a955085ed9ee2563097`.
The independent reads used MDAnalysis 2.11.0 and MDTraj 1.11.2.
The ElastNetMT package tree `6335510f4398e99e6519f3d72fc29e986592e27c`
was identical at `5deb288` and `9fc0aa5` around the sampling run.
The sibling checkout advanced to `86ede4d` by archival. For replay
use the sampling tree. The separate Metabasis 0.1.0.dev0 wheel
remains in the earlier archive.

## Reproduction

Use `MolI_dev@3.14` on Ixtlilton with the limits in the
[verification record](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-transfer--2026-12-31).
From the checkout root set `data` to the PharmacophoreMT shared data
root, `run` to this run and `work` to an empty scratch directory.
The original Metabasis wheel and hash are in the
[previous record](../ensemble_validation_sequence.md#inputs-and-replays).
The registration comes from [BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
at `a07a9c513d9c9c2fdd30699ceabc3f59a131d547`.

```bash
old="$data/phmt-ensemble-20261231.zA2Dpxyj"
wheel="$data/phmt-geometry-kinetics-20261231.2RuVGseP/wheel"
python -m pip install --no-index --no-deps --target "$work/vendor" "$wheel"/*.whl
export PYTHONPATH="$work/vendor:$PWD"
python -m devtools.fkbp_directions "$old/input" "$run/input" "$work/nm" --unit nm
python -m devtools.fkbp_directions "$old/input" "$run/input" "$work/ang" --unit angstrom
for u in nm ang
do
    python -m devtools.fkbp_transfer "$work/$u" "$work/$u-kin" --previous "$old"
done
python -m devtools.verify_fkbp_transfer "$old/input" "$run/input" "$work" "$work/probes"
python -m devtools.fkbp_application_controls "$old/starts" "$run/slots.json" "$work/final-app"
python -m pytest devtools/tests/scientific/test_fkbp_transfer.py devtools/tests/scientific/test_fkbp_applications.py
```

Use the exact seeds and single-threaded CPU implementations in the
receipt. Reproduction checks floating arrays to absolute tolerance
1e−9 and categorical outcomes exactly. Preserve initial failed
runs and corrected code separately. These are scientific controls.
We did not measure comparative runtime or qualify installed software.
