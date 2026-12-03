# Proposed plan for the internal 0.9.0 source tag

The proposed cut should let a user answer three questions reliably. Does this
pose satisfy my query? Which query produced these validation metrics? Can I
reopen an exported query with the chemical meaning I intended?
PharmacophoreMT owns all five fixes below. The milestone is an annotated source
tag on Forgejo, validated locally on Ixtlilton. The last internal tag is
`0.8.0` at `60d1e01`. [Milestone tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/42)

## Baseline and first action

The December 2 audit reproduced all five findings on source `37d50d4` and on
the installed wheel from `4154352`. The scripts, paired outputs and checksums
are in the shared project directory
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-audit-37d50d4-20261202/`.
The December 2 manual CI request belongs to `37d50d4`. Keep its receipt
attached to that revision. Work on the small regressions can start now.
[Last complete CI receipt](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#manual-source-and-wheel-validation-for-4154352--2026-12-01)

Start with the ten-site example in `probes.py`. Turn it into a regression
through the public evaluator and scoring API, demonstrate the failure on the
audited revision, then fix the weight calculation. Use the same sequence for
each finding. Reuse or open its Forgejo issue when starting the fix, link it
from #42 and record the reproduction, regression test and correcting commit.
[Reporting protocol](reporting_protocol.md)

## Candidate changes and focused evidence

The five fixes are tracked in the internal Forgejo issues below. Weighted
coverage now uses the same compensated sum for assigned and total weights.
Exclusion comparisons use a float64 bound that accounts for the coordinates
of the atom and the sphere center. The 181L BindingMT 0.1 pilot replayed
192 archived decisions with identical rows and ledger SHA-256
`34655dafb44dc9c3d16f72ed859983203dde235ce13b8e9fdb667d682f9eafc0`.
The original 16 static and 14 ensemble matches were reproduced.
[181L input identities](evidence/receptor_ensemble_bindingmt_01_receiving_20261130.json)

Retrospective validation binds metrics to the evaluated query's ordered
scientific sites and records their identity. The foreign-format writers
encode supported spheres and vectors, preserve float64 text precision,
publish completed files atomically and report unsupported query fields.
The three additional pytest modules are part of the ordinary test selection
in `pyproject.toml`. The manual run uses the same default selection and runs
only the remaining L99A controls separately.

On Linux/Python 3.14.10 in `MolI_dev@3.14`, 329 focused source cases passed,
including the 12 pilot, 12 campaign and 3 recovery cases once each in the
ordinary selection. The historical prepared run yielded its original score,
one pending item and matching JSONL values. Resume refused the old software
binding before pulling an input. Both linked-run routes confirmed two items
under new IDs and left the archived parent bytes intact. Raw JUnit, replay
and compatibility evidence is retained with SHA-256 in the shared project
data under `phmt-090-focused-20261202/`.

The December 3 Linux/Python 3.14 run passed the full candidate source suite
and the isolated wheel checks. Forgejo's annotated `0.9.0` tag resolves to
the validated commit `74d564f`. The December 2 request for `37d50d4` remains
the baseline. [Validation receipt](evidence/manual_ci_090_20261203.json) ·
[Forgejo tag](https://git.uibcdf.org/MolI/pharmacophoremt/src/tag/0.9.0)

## Implementation order and acceptance

### 1. Weighted pose coverage

Calculate total and assigned weight consistently in `PoseEvaluator`. Ten
fully matched sites must give `matched` and coverage exactly 1 at a threshold
of 1, both with uniform weights of 1 and with weights of 0.1. With fifteen
sites at 0.1 the public scorer must also return 1. Match a site of weight 3
and miss an optional site of weight 1. Coverage must be 0.75, pass at 0.75
and fail at the next representable threshold above it. Double both weights
and expect the same results. A missing essential site must still veto a hit
even when its weight is zero.
[Forgejo #195](https://git.uibcdf.org/MolI/pharmacophoremt/issues/195) · [Evaluator](../pharmacophoremt/screening/pose_evaluation.py) · [Scorer](../pharmacophoremt/screening/scoring.py)

### 2. Steric exclusion boundary

Define how the strictly-inside test handles rounding at the sphere surface
and record the numerical rule in the evaluation criteria. For radius 0.1 nm,
the atom at 0.1 with center 0 and the atom at 0.3 with center 0.2 must both
pass. With the second center, 0.299 nm must clash and 0.301 nm must pass.
Derive the rounding bound from the precision of the distance calculation.
Repeat in equivalent units and probe resolvable displacements on both sides
of the surface. Replay all 192 archived 181L decisions, 96 per arm, with 16
static and 14 ensemble matches in the original ledger. Compare
each row by arm, `pose_structure_index` and receptor `occurrence_id` recovered
from the query slot. Require every archived key exactly once. For any change,
identify the atom and exclusion site and independently calculate their distance
minus the radius from the archived coordinates.
[Forgejo #196](https://git.uibcdf.org/MolI/pharmacophoremt/issues/196) · [Constraint semantics](../docs/content/user/constraint_semantics.md) · [181L replay](receptor_ensemble_screening.md#bindingmt-01-consumer-receiving--2026-11-30)

### 3. Retrospective query identity

Bind the declared model to the scientific content of the evaluator's query
snapshot and record its identity in the report. Preserve the existing call.
For the two inputs in `retrospective.py`, A/A must give scores `[1, 0]` and
AUC 1, and B/B must give `[0, 1]` and AUC 0.
Compare ordered sites, feature alternatives, shape and geometry in canonical
units, essential flags and weights. A copy, display rename or equivalent unit
spelling must pass. Pairing A with B, or editing a scientific field of A
after constructing the validator, must raise a diagnostic before the first
cohort item is read, including with `skip_digestion=True`. Cover placed-pose,
rigid-search and conformer evaluators. Save and reopen a new report and check
its query identity. An older report without that field must still reopen with
its recorded metrics and its original provenance.
[Forgejo #197](https://git.uibcdf.org/MolI/pharmacophoremt/issues/197) · [Retrospective validator](../pharmacophoremt/validation/retrospective.py) · [Saved validation evidence](../pharmacophoremt/validation/evidence.py)

### 4. Pharmer export

Handle absent directions and encode active vectors as dimensionless numbers
with the activation flag expected by the reader. Stage the output and replace
the destination only after successful encoding and writing. Export and reopen
a spherical site and a directed donor. Check family, center, radius, vector
and activation against expected JSON fields and the reconstructed query. For
multi-family sites, optional status and non-unit weights, preserve each field
within the supported profile or identify it in a default export refusal.
[Forgejo #198](https://git.uibcdf.org/MolI/pharmacophoremt/issues/198) · [Pharmer adapter](../pharmacophoremt/io/pharmer.py) · [Field contract](pharmer_interoperability.md)

### 5. LigandScout PML fidelity

Document the representable fields. Reject by default a projection that would
substitute a chemical family, make an optional site essential, discard its
weight or collapse alternatives. Use the existing field-level loss reporting
for any explicitly selected lossy projection. Round-trip supported queries.
For the optional inclusion volume of weight 0.4 and the donor-or-acceptor
site, verify preservation of the constraints or an explicit field-specific
refusal. Native JSON/YAML provide a lossless route for those two examples.
[Forgejo #199](https://git.uibcdf.org/MolI/pharmacophoremt/issues/199) · [PML adapter](../pharmacophoremt/io/ligandscout.py) · [Projection diagnostics](../pharmacophoremt/io/_projection.py)

For both writers, check an oblique direction and a fractional length in
ångströms against independently specified JSON or XML values, then reopen
through `pharmacophoremt.io.load`. State the round-trip precision and check
that a small positive radius survives at that precision. A failed export must
preserve existing file contents and leave a new destination uncreated.

## Candidate validation and tag decision

1. Put the three pytest modules for the feature-reuse pilot, its campaign and
   L99A confirmation recovery in a versioned test selection. The audit counted
   **12 + 12 + 3 cases**. Use the same selection in the ordinary source test
   entry point and the manual route. In each route verify that every expected
   pytest ID is collected and executed exactly once.
   [Pilot](../devtools/tests/test_feature_reuse_pilot.py) · [Campaign](../devtools/tests/test_feature_reuse_campaign.py) · [L99A recovery](../devtools/tests/test_l99a_confirmation_resume.py)
2. Bring the README, developer-guide index and package description up to date.
   Distinguish the delivered internal `0.8.0`, the proposed cut and the last
   documented public distribution (`0.4.0`). Document the export policy and
   the query-mismatch diagnostic where users encounter them. Describe any
   corrected scientific decisions in the notes for the tag.
3. Reopen a copy of the two-item run in the shared project data under
   `phmt-linked-restart-aLv5WQ/receipt.tar.gz`. Verify its one confirmed
   score and one pending item. Check the export against the original saved
   values. Resuming it under the changed software must fail before reading input or
   changing any saved result. Exercise the existing `parent_run_id` route to
   compare a fresh evaluation with the original. [Original run and checksums](evidence/prepared_linked_run_binding_20261123.json) · [Linked-run recipe](../docs/content/cookbook/recoverable_prepared_screening.md#start-a-linked-run-after-a-software-change)
4. Freeze the candidate SHA. In the coordinated Linux/Python 3.14 turn,
   run the complete source suite and additional scientific controls. Build
   the wheel from that same SHA with an annotated `0.9.0` tag in a private
   clone. Install it in isolation, verify the imported package and distribution
   metadata both report `0.9.0`, and exercise the five corrected public paths.
   Record the import origin, source and provider identities, wheel SHA-256,
   results and 181L comparison. [Private tag precedent](release_0_6_0_source_cut.md#received-gates) · [CI tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41)
5. Deliver the annotated tag to Forgejo once the five regressions pass, every
   181L decision difference is accounted for, and the compatibility, source and
   installed checks pass. Verify the remote tag resolves to the tested SHA. A
   change to the target requires validation of the new SHA. Public package
   delivery has its own qualification record. [Distribution tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/172)

## Other workstreams

- **L99A selectivity.** The static and six-receptor arms each called four of
  four binders and fourteen of fifteen assay nondetections positive. Obtain
  the original Morton assay rows and conditions for the four priority
  aromatics. Once the labels are defensible, freeze an independent cohort
  and run the planned comparison. This scientific milestone can progress
  independently of the internal tag. [Experimental intake](receptor_ensemble_screening.md#morton-assay-follow-up--2026-12-01) · [Forgejo #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
- **First use and scale.** The next usability work is a working installed
  demo and an accurate capability diagnostic for ZINC. The participant
  session with the prepared PubChem3D capsule remains deferred. A persistent
  feature cache merits a decision after measuring build, read and invalidation
  costs on a representative collection. [Prepared-library workflow](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38) · [Reuse campaign](feature_reuse_measurement.md#full-campaign-result--2026-12-02)
- **Performance follow-up.** Measure how many fits the two proposed search
  capacity checks avoid on the same inputs and verify identical screening
  decisions. When the addon review resumes, time the first and deep pages of
  the same saved run before changing its reader. [Search bounds](https://git.uibcdf.org/MolI/pharmacophoremt/issues/46) · [Fit capacity](https://git.uibcdf.org/MolI/pharmacophoremt/issues/130) · [Saved-run measurements](saved_run_scaling.md#measured-result-2026-11-07)
- **Tracker maintenance.** Link the completed reuse campaign from #44 and
  reconcile the two open records for the verified angle fix. Carry forward
  public argument contracts as each adapter is touched. [Reuse tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/44) · [Angle diagnostic](https://git.uibcdf.org/MolI/pharmacophoremt/issues/87) · [Original angle report](https://git.uibcdf.org/MolI/pharmacophoremt/issues/176) · [API tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/40)
