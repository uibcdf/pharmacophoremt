---
summary: Measure the predictive cost of FKBP class assignment and recent history at fixed present geometry.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/218
status: resolved
opened: 2026-12-31
closed: 2026-12-31
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_prediction.py
normative: devguide/fkbp_prediction_sequence.md
blocked_by: []
supersedes: []
---

# Predict a future Tyr opportunity from the current pharmacophore

Liliana M. Moreno-Vargas, 2026-12-31. The [registered comparison](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/504e401647d9916c3ba1b8598f17302969428ce2/devguide/fkbp_prediction_sequence.md)
predates the scores. [Ten decisions](../fkbp_prediction_sequence.md#decisions)
close #218 on the six previously inspected trajectories. The
[scientific case](../../docs/content/validation/fkbp_prediction.md)
reports the limits and the [lesson](../../docs/content/cookbook/fkbp_prediction.ipynb)
includes synthetic controls. Keep [#214](../pending_proposals/fixed_pose_panel.md)
open for a panel with later-only recoveries. No changes to the
library's public surface, docking engine or scientific defaults.

## Inputs and calculation

Use the [#216 retained collection](fkbp_transfer.md#shared-run-on-ixtlilton)
`phmt-transfer-20261231.LN4lf8tt`, SHA-256 of `SHA256SUMS`
`cb7da5aa2ca66f6211c65c1f286e55d173303af372156851b998a636282fb56b`.
The input guard rechecks 150 files. Keep the [source and preparation](fkbp_transfer.md#inputs-and-provenance)
of the two [ATLAS](https://doi.org/10.1093/nar/gkad1084) systems,
including the limitations of the XTC atom correspondence and
manually mapped projections. The structures contain protein only.
Respect [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Keep per-frame arrays on the shared drive. No new simulation or
reprocessing of trajectories. Both input branches already store
the canonical description in nm after independent unit runs.

The [study](../../devtools/fkbp_prediction_study.py) checks every
time, label, event, closest rival and bisector depth before fitting.
[Features and regressions](../../devtools/fkbp_prediction.py)
use the same histories and future allowances in every contrast.
At 100 ps the first fold uses the 3,980 complete training windows
and the following 1,980 validation windows. Increasing training
prefixes leave each later fold intact. Scaling, history shuffling
and penalty selection stay inside the calibration replica.
Pool Brier scores over the three 20 ns validation blocks.
No post-hoc tuning. After refitting on the entire fitting replica,
the code stores coefficients in original input units and 11
probability arrays for each of 16 system, role and horizon settings.

[Independent replay](../../devtools/verify_fkbp_prediction.py)
reconstructs the winner, closest rival from squared distances,
ordered pairs, empirical rates and probabilities from the original
coordinates and fitted coefficients, without calling the regression
predictor. Absolute tolerance 1e−9. All 176 forecasts, whole-series
and within-block differences and omitted-block ranges reproduce.
The two routes give identical reports and all 304 arrays agree
exactly. [Aggregate data](../evidence/fkbp_prediction_20261231.json)
SHA-256 `89f733b6ffb854eab79bc75adea4fb9907ce2b689b239696831e6bd99a256cb6`.
Each full report has SHA-256
`1011028d88f70230d3b2307d0bdca4893decc67b6924f1fb183826fc176b8203`.

## Interpretation

None of the four candidates meets the joint criteria. Modeling
the radial displacement explicitly matters relative to the present
event alone, particularly for FKBP12. It still fails the joint
test against the empirical class and event controls. Some ordered
class pairs have almost no support. Do not infer a pair-specific
rate from the regularized coefficients. A linear feature map and
a class lookup have different inductive assumptions.

The negative control permutes entire past vectors within the
training sample. This destroys pairing with the current observation
but retains information about that replica. It supplies a control
for extra covariates and is not an independent replicate. The
exploratory split of the Brier error uses evaluation labels for
interpretation only. A smaller squared mean residual accounts for
about 86% of the forward FKBP25 history reduction relative to the
fixed present. The reversed comparison changes the balance. Neither
the magnitude nor the direction tests establish a physical memory
time. [Next independent test](../pharmacophore_msm_plan.md#markov-state-models-in-pharmacophore-space).

## Blind panel

The [pre-disclosure commitment](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b86f9988f8022064742bb3718e9d0d08756b2636/devguide/pending_proposals/fixed_pose_panel.md#committed-decisions--2026-12-31)
uses BindingMT `6a792e346bb07f9678b9b9c7778c6b002eda5272`.
Use the [public input receipt](https://git.uibcdf.org/MolI/bindingmt/src/commit/6a792e346bb07f9678b9b9c7778c6b002eda5272/devguide/validation/data/independent_panel_2026-12-31/README.md) and
the registered search export. Only the CCD component tables from
the earlier public intake, old controls and published summaries
are additional inputs. Do not read producer archives or reference
coordinates. Preserve the published file digests and maps.
[Overlap](../../devtools/panel_overlap.py) uses NetworkX on
explicit heavy connectivity. Retain ring sizes as a descriptive
screen. [Filters](../../devtools/panel_choices.py) reproduced all
mask entries on the actual export, and after conversion to nm in a
separate check. The [bounds](../evidence/blind_limits_20261231.json)
have SHA-256 `f549b786b508bd10a95f72d939d0bda67de8acb9308eaafc75ce235c8490e83f`.
[Case](../../docs/content/validation/panel_choices.md) ·
[Lesson](../../docs/content/cookbook/panel_choices.ipynb).

From the repository root, use a clean BindingMT source checkout
at that revision (`bmt`), a new directory (`out`) and the registered
input root (`transfer`). The following paths are relative to
BindingMT's shared data root on Ixtlilton.

```bash
bdata=/fast_data_2/MolI/bindingmt/local_data
templates="$bdata/docking-workflows-20261231/results/components"
searches="$bdata/blind-searches-20261231/searches.json"
slots="$transfer/slots.json"
python -I -B "$bmt/devguide/validation/data/independent_panel_2026-12-31/check_transfer.py" "$searches"
python -m devtools.panel_overlap "$bmt" "$templates" "$slots" "$searches" "$out/overlap.json"
python -m devtools.blind_redocking choose "$slots" "$searches" "$out/choices.json"
cmp "$out/choices.json" devguide/evidence/blind_choices_20261231.json
python -m devtools.panel_choices "$slots" "$searches" "$out/limits.json"
cmp "$out/limits.json" devguide/evidence/blind_limits_20261231.json
```

After the commitment was delivered, [BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
announced the separate reference on [#214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214).
It supplied a preliminary tally with the digest. The consumer
verified the reference and commitments before opening the file.
The reference directory is `blind-outcomes-20261231` under the
BindingMT data root. SHA-256 of `SHA256SUMS` is
`74e619dae3907240be0216db8e22a1402c2b7ab1036874a5d2b01cf2445b2c77`.

```bash
reference="$bdata/blind-outcomes-20261231/outcomes.json"
published_sha256=d5d6d71f87a859496442b1fb0969f45503c9845e1d74df9842710b37ed147d61
python -m devtools.panel_choices "$slots" "$searches" "$out/measured.json" \
    --outcomes "$reference" --digest "$published_sha256"
cmp "$out/measured.json" devguide/evidence/blind_outcomes_20261231.json
```

The original evaluator reproduced the producer's comparison at
SHA-256 `08eeaf7a8831c09d4804a151575d062d96267d8217c5b00635418416ae91bdd3`.
Direct verification of every status, RMSD threshold and paired count
agrees with the [target report](../evidence/blind_outcomes_20261231.json)
at SHA-256 `4621dcd37a9415945cbbf936b2ff546c12787c7e6853b42908b4ec4658b21def`.
Both filters preserve all five first-pose recoveries, abstain on
three misses and choose one wrong pose. No later-only hits. The
[arithmetic](../../docs/content/validation/panel_choices.md#what-happened-after-disclosure)
keeps nine unavailable inputs separate. No claim of a screening
advantage follows.

## Reproduction

Use Python 3.14 from `MolI_dev@3.14`, a matching editable checkout
of the source revision accompanying the retained manifest and a
fresh work directory. Set the resource limits below. The regression
and graph checks use the scientific environment. They add no runtime
dependencies to PharmacophoreMT. Replay from the repository root.

```bash
data=/fast_data_2/MolI/pharmacophoremt/local_data
transfer="$data/phmt-transfer-20261231.LN4lf8tt"
out=$(mktemp -d)
python -m devtools.fkbp_prediction_study "$transfer" nm "$out/nm"
python -m devtools.fkbp_prediction_study "$transfer" ang "$out/ang"
python -m devtools.verify_fkbp_prediction "$transfer" "$out" "$out/projection.json"
cmp "$out/projection.json" devguide/evidence/fkbp_prediction_20261231.json
python -m pytest devtools/tests/scientific/test_fkbp_prediction.py \
    devtools/tests/scientific/test_panel_choices.py \
    devtools/tests/scientific/test_prediction_receipts.py
```

[Forward controls](../../devtools/tests/scientific/test_fkbp_prediction.py)
cover tied faces, event boundaries, partition permutations, purged
windows, training support, training-only scaling, complete past
vectors, loss thresholds and counterexamples with known delayed
signals. [Aggregate checks](../../devtools/tests/scientific/test_prediction_receipts.py)
recompute the decisions and both lesson outputs from the checkout.
[Panel tests](../../devtools/tests/scientific/test_panel_choices.py)
exhaust 64 artificial outcome assignments and keep unavailable
searches separate from incomplete measurements.

## Shared run on Ixtlilton

Use `phmt-predict-20261231.GAPFMztj` under the PharmacophoreMT
shared data root. SHA-256 of its 60-entry `SHA256SUMS` is
`5b8c9811b76c88aec298a7e671b740b4e40a38637028119e132a026a9257e666`.
The group-readable run and 32 source hashes were checked.
The source overlay follows `504e401` in the implementation commit
containing this report. The editable metadata still reports
`0.9.0+131.g12dd65f`. Use the source hashes for identity.

The measured environment used Python 3.14.10, NumPy 2.5.5,
SciPy 1.18.1, scikit-learn 1.9.1, NetworkX 3.7, Biopython 1.88,
PyUnitWizard `0185077` and MolSysMT `a76597dd3`. See
`environment.txt` for exact origins, native hashes, input identities
and the observed limits. The final scientific selection passed 391
tests in 29.70 s and the separate public selection passed 565 in
286.26 s. Reporting, evidence and navigation checks passed 6, 18
and 9 tests. Ruff and the strict Sphinx build passed. Both notebooks
executed and the panel notebook ran again after disclosure. The
earlier 390-test selection predates the added outcome test and must
not be added to the final count. `execution.txt` records selections
and commands, including the four excluded scientific modules.

The [shared data workflow](../validation_collection.md#shared-validation-data-on-ixtlilton)
applies. The retained run contains predictions, physical-unit
coefficients, fold support, pooled validation scores, SHA-256 receipts
and executed commands. Keep inputs at their original locations.
To recheck use `sha256sum -c SHA256SUMS` inside the retained
run, then resolve `source.sha256` from the root of the accompanying
checkout. Review on input, observation, fitting, assignment or
reference changes. Preserve this run.

Local Linux checks used one allowed logical CPU (18), nice 19,
idle I/O scheduling, one worker in each numerical backend, a
6 GiB address-space ceiling per process, 600 and 630 s soft and
hard CPU limits, 720 s wall limit and zero core file size. We
checked free memory and memory pressure before measurements.
These per-process ceilings do not enforce a whole-tree RSS cap.
The optional `beartype` dependency was absent. Metabasis was
needed only by adjacent scientific tests. Its archived wheel in
`phmt-geometry-kinetics-20261231.2RuVGseP/wheel` had SHA-256
`437bce8171cf1b2402fc1bcb54b4f2023cef6b90b33d91acc3bd2417ca624a43`.
The test copy was local to scratch. The active environment was
unchanged. The [validation ledger](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-prediction--2026-12-31)
retains the test scope and outstanding gates.
