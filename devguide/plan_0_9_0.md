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
The requested manual CI turn belongs to `37d50d4`. Keep its receipt attached
to that revision. The small regressions below can be developed while it waits.
[Last complete CI receipt](pending_bugs/full_ci_routes_and_skipped_push_recovery.md#manual-source-and-wheel-validation-for-4154352--2026-12-01)

Start with the ten-site example in `probes.py`. Turn it into a regression
through the public evaluator and scoring API, demonstrate the failure on the
audited revision, then fix the weight calculation. Use the same sequence for
each finding and link its reproduction and closing test to the owning Forgejo
issue. [Reporting protocol](reporting_protocol.md)

## Implementation order and acceptance

### 1. Weighted pose coverage

Calculate total and assigned weight consistently in `PoseEvaluator`. Ten
fully matched sites must give `matched` and coverage exactly 1 at a threshold
of 1, both with uniform weights of 1 and with weights of 0.1. With fifteen
sites at 0.1 the public scorer must also return 1. Include a genuinely
partial match and a missing essential site to protect both decisions.
[Evaluator](../pharmacophoremt/screening/pose_evaluation.py) · [Scorer](../pharmacophoremt/screening/scoring.py)

### 2. Steric exclusion boundary

Define how the strictly-inside test handles rounding at the sphere surface
and record the numerical rule in the evaluation criteria. For radius 0.1 nm,
the atom at 0.1 with center 0 and the atom at 0.3 with center 0.2 must both
pass. With the second center, 0.299 nm must clash and 0.301 nm must pass.
Repeat in equivalent units. Replay all 192 archived 181L decisions by
occurrence ID. Record each difference and explain it from the geometry.
[Constraint semantics](../docs/content/user/constraint_semantics.md) · [181L replay](receptor_ensemble_screening.md#bindingmt-01-consumer-receiving--2026-11-30)

### 3. Retrospective query identity

Bind the declared model to the scientific content of the evaluator's query
snapshot and record its identity in the report. Preserve the existing call.
The audit's A/A and B/B controls must recover their respective scores and AUC.
An equivalent copied query must pass. Pairing A with B, or with an evaluator
from before a change in geometry, weight or essential status, must raise a
diagnostic before consuming the cohort. Cover the placed-pose, rigid-search
and conformer evaluator routes.
[Retrospective validator](../pharmacophoremt/validation/retrospective.py)

### 4. Pharmer export

Handle absent directions and encode active vectors as dimensionless numbers
with the activation flag expected by the reader. Stage the output and replace
the destination only after successful encoding and writing. Export and reopen
a spherical site and a directed donor. Check family, center, radius, vector
and activation in the JSON and the reconstructed query. Verify byte-for-byte
preservation of an existing file when an export fails.
[Pharmer adapter](../pharmacophoremt/io/pharmer.py) · [Field contract](pharmer_interoperability.md)

### 5. LigandScout PML fidelity

Document the representable fields. Reject by default a projection that would
substitute a chemical family, make an optional site essential, discard its
weight or collapse alternatives. Use the existing field-level loss reporting
for any explicitly selected lossy projection. Round-trip supported queries.
For the optional inclusion volume of weight 0.4 and the donor-or-acceptor
site, verify preservation of the constraints or an explicit field-specific
refusal. Native JSON/YAML provide a lossless route for those two examples.
[PML adapter](../pharmacophoremt/io/ligandscout.py) · [Projection diagnostics](../pharmacophoremt/io/_projection.py)

## Candidate validation and tag decision

1. Put the three pytest modules for the feature-reuse pilot, its campaign and
   L99A confirmation recovery in a versioned test selection. The audit counted
   **12 + 12 + 3 cases**. Verify collection and execution by module. Use the
   same selection in the manual route and the ordinary source test entry
   point. Both can be checked locally. [Pilot](../devtools/tests/test_feature_reuse_pilot.py) · [Campaign](../devtools/tests/test_feature_reuse_campaign.py) · [L99A recovery](../devtools/tests/test_l99a_confirmation_resume.py)
2. Bring the README, developer-guide index and package description up to date.
   Distinguish the delivered internal `0.8.0`, the proposed cut and the last
   documented public distribution (`0.4.0`). Document the export policy and
   the query-mismatch diagnostic where users encounter them. Describe any
   corrected scientific decisions in the notes for the tag.
3. Freeze the candidate SHA. In the coordinated Linux/Python 3.14 turn, run
   the complete source suite, the additional scientific controls and the local
   wheel build. Install that wheel in isolation and exercise the five corrected
   public paths. Record source and provider identities, wheel SHA-256, results
   and the 181L comparison. [CI tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41)
4. Tag the tested SHA once the five regressions pass, every 181L decision
   difference is accounted for, and the source and installed checks pass.
   Verify the annotated tag's target in Forgejo. Public package delivery has
   its own qualification record. [Distribution tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/172)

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
- **Tracker maintenance.** Link the completed reuse campaign from #44 and
  reconcile the two open records for the verified angle fix. Carry forward
  public argument contracts as each adapter is touched. [Reuse tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/44) · [Angle diagnostic](https://git.uibcdf.org/MolI/pharmacophoremt/issues/87) · [Original angle report](https://git.uibcdf.org/MolI/pharmacophoremt/issues/176) · [API tracking](https://git.uibcdf.org/MolI/pharmacophoremt/issues/40)
