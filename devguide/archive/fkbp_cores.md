---
summary: Test short returns, core assignments and prediction in FKBP pharmacophore space.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/217
status: resolved
opened: 2026-12-31
closed: 2026-12-31
verification: measured
area: [modeling, validation]
guard: devtools/tests/scientific/test_fkbp_cores.py
normative: devguide/fkbp_core_sequence.md
blocked_by: []
supersedes: []
---

# When do repeated labels imply a continuous visit?

The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/0c2b9d65881060f7ee16c419eb014cf0821e0c6c/devguide/fkbp_core_sequence.md)
was committed before the new measurements. The [decisions](../fkbp_core_sequence.md#decisions)
and [molecular case](../../docs/content/validation/fkbp_cores.md)
close the recrossing experiment. [#194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
retains the search for relevant elastic motions. [#214](../pending_proposals/fixed_pose_panel.md)
retains actual pose selection. Liliana M. Moreno-Vargas owns these
2026-12-31 measurements. Review on new inputs, changes to feature
definitions or changes to assignment or prediction. Keep this run.

## Inputs

The [prior manifest](fkbp_transfer.md#shared-run-on-ixtlilton)
binds all 150 files rechecked before replay. Use the original
[FKBP12 archive](../ensemble_validation_sequence.md#shared-run-on-ixtlilton)
and the [FKBP25 inputs](fkbp_transfer.md#inputs-and-provenance).
Credit [ATLAS](https://doi.org/10.1093/nar/gkad1084). Retain inputs,
derived coordinates and per-frame arrays in shared storage under
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
The original series consist of protein-only observations every
10 ps. R1 supplies the frozen four-class geometry and inner regions,
R2 supplies calibration and R3 is reused for comparison. No complete
chemical graph or producer-certified XTC correspondence is implied.
The three hand-mapped X–H axes and each structure's heavy exclusions
still define the observation. See [conditional correspondence](../../docs/content/validation/fkbp_transfer.md#identify-the-same-three-projections).

## Checks on the molecular results

The [geometry code](../../devtools/fkbp_cores.py) compares the nearest
class against every competitor. The [driver](../../devtools/fkbp_recurrence.py)
checks bisectors with independent normal projections, every class
ID and the event against the original assignment. This uses a
geometric descriptor in nm, including scaled directions. A
negative raw label breaks continuity. A point outside a core
can carry the previous label. Keep that distinction and reset
at the start of each replica. Never delay a known gap.

The [forecast and kinetics code](../../devtools/fkbp_commitment.py)
passes complete directed strands at all offsets to Metabasis.
The [verifier](../../devtools/verify_fkbp_recurrence.py) uses cumulative
gap counts and run lengths to verify all 96 matrices and survival
counts. It checks direct empirical rates and propagates event
probabilities by iterating conditional means on R2. This reproduces
72 forecast arrays across two proteins. The two unit replays agree
on 104 arrays, using zero relative tolerance and 1e−9 absolute
tolerance on floating arrays and exact discrete decisions. The
largest finite difference in the numerical reports is below 2e−15.
The [summary](../evidence/fkbp_cores_20261231.json) keeps all failure
decisions. The full files retain counts, selected origins, predecessor
support and proposal details.

- For kinetics, compare raw, last core, two core confirmations
  and two raw confirmations. For instantaneous core visits report
  censored intervals and direct forecasts at core origins separately.
  A projected 100 ps forecast uses ten 10 ps steps. Leave unsupported
  rows visible. Compare conditional rows using both predecessor-matched
  and all eligible origins. The relaxation diagnostic compares the
  largest and smallest implied times within each replica. All
  candidate groupings fail at least one necessary check.
- [Metabasis #6](https://git.uibcdf.org/MolI/metabasis/issues/6)
  tracks the general kinetic question. These comparisons use the
  earlier SciPy complete-linkage control. Output from a label rule
  can be more persistent on shuffled observations than on the
  ordered data. [Run the negative control](../../docs/content/cookbook/fkbp_cores.ipynb).
  Do not infer an MSM or use residence weights for screening here.
- [Eight native medoids](../../docs/content/cookbook/fkbp_core_models.ipynb)
  were read from their original R1 indices in each unit run.
  Verify positions and mapped exclusions on JSON readback.
  [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13)
  owns sampling questions. The study reloads six original archives,
  checks lineage, atom order and descriptor values and keeps the
  original rejection decisions. It does not introduce elapsed times
  for the proposals.
- The [blind control](../../docs/content/validation/blind_admission.md)
  uses the BindingMT [admission review and producer](https://git.uibcdf.org/MolI/bindingmt/src/commit/497239f803b2f3d382e2ad88f391dd1e3293090c/devguide/validation/data/docking_followup_2026-12-31/README.md)
  and [earlier panels](../evidence/ensemble_decisions_20261231.json).
  The [audit](../../devtools/blind_admission.py) checks both unit
  exports and reopens the producer's artificial choices separately
  from our earlier synthetic fixture. [Counts](../evidence/blind_admission_20261231.json)
  and [lesson](../../docs/content/cookbook/blind_admission.ipynb)
  keep preparation outside the pose recovery comparison. Actual
  blind searches remain with [BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130).

## Shared run on Ixtlilton

Use `phmt-cores-20261231.MK2iMA76` under the
[shared root](../validation_collection.md#shared-validation-data-on-ixtlilton).
The 72 entries in `SHA256SUMS` were verified. Its SHA-256 is
`240918b264fb46d6748f574520a4736c63005a6e028288253ced36debbdf6a3a`.
The directory and files grant the project group traversal and
reading access. Run `sha256sum -c SHA256SUMS` there. Check the 24
source and result files from the implementation checkout with
`sha256sum -c "$run/source.sha256"`.

`execution.txt` records the commands. `environment.txt` records
the native hashes, upstream revisions, resource limits and
Python 3.14.10 origins. The worktree at `0c2b9d6` contained the
implementation. Editable distribution metadata predates this
checkout. The FKBP study used MolSysMT at
`a76597dd3dd6fb8adf6b5a955085ed9ee2563097`. The Metabasis wheel
comes from the [earlier record](../ensemble_validation_sequence.md#inputs-and-replays).
The first attempt encountered an incomplete concurrent ElastNetMT
edit. An isolated export of its original sampling tree
`6335510f4398e99e6519f3d72fc29e986592e27c` used the original native
extension hash. The root extension belongs to ElastNetMT.
The separate carbonyl build and its logs are in `carbonyl/`.
The two unit directories contain the full results, per-observation
arrays, forecast probabilities, medoid JSON and Ackredit records.
The retained producer round trip contains synthetic data only.

## Historical carbonyl checks

Two separate opt-in carbonyl studies have an earlier
[provider declaration](../../tests/data/carbonyl_acceptor_receiving/provider_review.json).
The active MolSysMT source changed the `chemical_graph_context`
call in `_hbond_directions.py` to request `with_structures=False`.
The frozen source check rejected it before evaluating those
molecules. This concerns another experiment. The current FKBP
comparison intentionally keeps MolSysMT `a76597dd3`.

For just these two modules, reconstruct the four exact reviewed
files and their original package from local Git. Use a new scratch
directory `prior` and the cached Rust dependencies. The recorded
Linux build used Cargo and Rust 1.100.0, one job and an unoptimized
debug profile with debug symbols disabled.

```bash
git -C ../molsysmt archive 0faf1584d molsysmt rust devguide/hbond_site_directions.md \
    tests/interactions/hbonds/test_get_hbond_site_directions.py | tar -x -C "$prior"
export CARGO_TARGET_DIR="$work/mt-build" CARGO_PROFILE_DEV_DEBUG=0
export PYO3_PYTHON="$(command -v python)"
cargo build --offline -j 1 --locked --manifest-path "$prior/rust/Cargo.toml"
cp "$CARGO_TARGET_DIR/x86_64-unknown-linux-gnu/debug/lib_rust.so" "$prior/molsysmt/_rust.abi3.so"
PYTHONPATH="$prior:$work/vendor:$PWD" python -m pytest \
    devtools/tests/scientific/test_carbonyl_acceptor_receiving.py \
    devtools/tests/scientific/test_public_carbonyl_generation.py
```

Use the [quick check](../../devtools/tests/scientific/README.md#carbonyl-acceptor-source-receiving)
to diagnose provider drift before a future full optional run.
Keep the [verification record](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-core-visits--2026-12-31)
for the two independent outcomes and any outstanding conclusions.

## Reproduction

On Ixtlilton start in the source root with `MolI_dev@3.14`. Use the
[execution limits](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-core-visits--2026-12-31),
the shared root as `data`, an empty temporary directory as `work` and
this run as `run`. Use the BindingMT checkout at
`497239f803b2f3d382e2ad88f391dd1e3293090c` as `binding`.
The ElastNetMT sources come from the sampling commit and the native
extension retained with this run.

```bash
old="$data/phmt-ensemble-20261231.zA2Dpxyj"
transfer="$data/phmt-transfer-20261231.LN4lf8tt"
wheel="$data/phmt-geometry-kinetics-20261231.2RuVGseP/wheel"
python -m pip install --no-index --no-deps --target "$work/vendor" "$wheel"/*.whl
git -C ../elastnetmt archive 9fc0aa5 elastnetmt | tar -x -C "$work/vendor"
cp "$run/_rust.abi3.so" "$work/vendor/elastnetmt/"
export PYTHONPATH="$work/vendor:$PWD"
for unit in nm angstrom
do
    python -m devtools.fkbp_recurrence "$transfer" "$old/input" "$work/$unit" --unit "$unit"
done
python -m devtools.verify_fkbp_recurrence "$transfer" "$work" > "$work/summary.json"
bp="$binding/devguide/validation/data/docking_followup_2026-12-31"
PYTHONPATH="$binding" python "$bp/blind_example.py" "$PWD/devtools/blind_redocking.py" "$work/blind"
python -m devtools.blind_admission "$transfer" "$bp" "$work/blind" > "$work/blind.json"
python -m pytest devtools/tests/scientific/test_fkbp_core*.py
```

The [analytical checks](../../devtools/tests/scientific/test_fkbp_cores.py)
include exact short paths, unassigned labels, complete gaps,
unsupported rows, tie handling, prefix causality, a deterministic
chain and a false persistence control. The [receipt tests](../../devtools/tests/scientific/test_fkbp_core_receipts.py)
replay all three lessons and guard the measured negative decisions.
No comparative runtime, installed build or real screening claim.
