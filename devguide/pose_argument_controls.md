# Explicit placed-pose argument controls

Owners LMMV/dprada; selected 2026-11-14 local date. PHMT#214 under partial #6.

## Angle conversion with application unit policies — 2026-11-29

[Forgejo #176](https://git.uibcdf.org/MolI/pharmacophoremt/issues/176) retains
the BindingMT report. On `0320a68`, setting Pint standard units to
`["pm", "fs"]` raised `ArgumentError` with `NoStandardsError` as the cause
for the default `30 degrees`, in both argument modes. The same hypothesis
constructed successfully when the policy included radians.

The current receiving case in [Forgejo #87](https://git.uibcdf.org/MolI/pharmacophoremt/issues/87)
uses Pint with `["nm", "ps"]` and the same saved `primary.json` (SHA-256
`16eb2005df6e4b3f1323eee21f72ddf339ca9148dcbdb3fa40b319dadd8fcbb7`).
A follow-up on `4a55184` obtained the default 30-degree tolerance in both
argument modes and preserved the application policy.

The shared direction-tolerance validator requests an explicit conversion
to radians through PyUnitWizard. It admits a finite scalar from zero to
180 degrees, using the same radians-to-degrees conversion as the standard
radian policy. `PoseEvaluator` uses this validator during native construction
as well as ordinary argument digestion. The application retains ownership of
the unit policy, and evaluated criteria still record angles in degrees.

The twelve focused checks use the retained BindingMT H0/H1 native hypothesis
and structure. Under pm/fs, the default and an explicit radian angle produce a
matched result with fit value 1 and the same recorded angular criterion as
pm/fs/radians. They check both argument modes and verify the application
policy after evaluation. Bare numeric inputs, lengths, non-finite angles
and values above 180 degrees receive their argument-specific diagnostics.
Eight of these checks failed at baseline and all twelve pass after the fix.

The wider source selection passed 1,348 cases across placed poses, aligned
matching and cliques, rigid search and refinement, and prepared runs.
Receptor run `96db2e00daad4f91afba27561c4b416a` and JUnit agree.
The MolSysViewer panel check also passed with a native placed-pose result.
An isolated provider probe on PyUnitWizard 0.28.1 source `25a4bc2`
verified the two explicit conversions under pm/fs. Ruff and the strict
Sphinx HTML build passed.

The application checks used Linux/Python 3.14.10 in `MolI_dev@3.14` and
fixed MolSysMT `be9aadc06`, PyUnitWizard `e26492d6`, ArgDigest `81f1c55`
and SMonitor `39b93d4` sources. They used one CPU, one numerical thread
and a 3 GiB per-process address-space limit. Baseline, passing events,
JUnit and provider evidence are retained in `build/phmt-angle-policy.IB6ced/`.
Complete source and installed qualification of the newer revision remain
under [Forgejo #41](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41).

## Three independent public operations

`PoseEvaluator.__init__`, `evaluate` and `run` append keyword-only
`skip_digestion=False` to their existing definition-owned ArgDigest contracts.
Default/False calls retain normal argument admission and normalization. Literal
Python True bypasses only the selected operation; NumPy booleans digest and
normalize through the shared host boolean validator. Invalid controls refuse
before query copying, molecular access or borrowed input acquisition.

The shared molecular-database digester declares a named `skip_digestion`
dependency. Public ArgDigest orders that value check before acquiring the reader;
the existing iterable-validation body changes only its value parameter's name to
the canonical `molecular_database`, as required for a multi-argument digester.
Direct positional helper calls
and public native callers without an explicit bound control retain their existing
behavior. Control ordering belongs to the host digester's declared dependency;
no provider change is required.

The constructor and evaluate signatures remain closed. Native run's domain
continues to derive scientific option names from its defining evaluate signature.
Exclude the operation-local control from that forwarded domain and from the
VirtualScreening constructor domains. Each public operation consumes its own
control, including inherited implementations; no bypass propagates to a child.
Existing application evaluate overrides without a skip parameter remain usable.
No method-option union or consumer-side argument engine is introduced.

## Scientific and batch ownership

Keep the constructor/evaluate/run bodies identical except documentation. All
constructor type/quantity/angle/fraction/site/positive-total-weight checks remain.
Native source-frame, finite-coordinate, chemistry, assignment, essential-site,
angular and steric guards retain their owning boundaries during bypass. A skipped
argument refusal can therefore become a native source-stage PoseEvaluationError
with its original cause; bypass is not a promise of identical early error timing.

Keep run's independent default child admission, source occurrence order, batch
pose-ID ownership, on_error policy and failed/unscored denominator. An explicit
run bypass consumes its control locally; empty-batch keyword admission follows
normal public ArgDigest bypass semantics, while batch policy/pose-ID invariants
remain mandatory. Do not silently bypass scientific children or rewrite shared
batch execution. Existing attribution, explicit quantity records and source/
model custody stay unchanged; no new recognition/preparation backend or floor.

## Receiving and remaining work

All 60 new source controls and a wider 355-case selection pass. The corrected
baseline has 57 failures/3 preservation passes. The first authored record check
assumed a wire key rather than using the public QuantityRecord reader; its
original failure is retained. The six reader-order prototype failures and fifteen
ambiguous-digester-name refusals remain separate from the passing final controls.
The canonical dependency uses the published provider without modification.

The [receiving receipt](evidence/pose_argument_controls_20261114.json) receives
source 00b21a8 and its exact private development wheel `0.6.0+8.g00b21a8`: the
same 355 selected source/owned cases, zero failures/errors/skips, 244 verified
payloads/189 source-equal Python bodies and 172 owned-target-only modules. Actual
immutable SDK support verifies and retires imports/resources. Strict owned docs,
163 administrative controls and relevant governance/Ruff checks pass. Public
ArgDigest 0.17.1/PUW 0.28.1/Pandas 3.1.1 and identified controlled other providers/
inherited native extension retain their actual identities. Linux/Python 3.14.10
receiving does not establish complete supported source/installed/public closure.

Receive the original red guards, corrected authored assumptions and 60 new
controls with public ArgDigest 0.17.1/PUW 0.28.1 and real native placed poses under
nm/pm policies. Wider native/facade regressions and AST body preservation precede
one committed exact owned wheel outside the checkout, actual immutable SDK
support staging/verification/retirement and strict docs. Preserve original
failures/provider/native identities in hash-bound evidence. Execute serially on
one CPU/backend thread, low CPU/I/O priority, finite DATA/CPU/wall limits and
memory/swap/pressure monitoring; capacity is not reserved.

Broader #6, RigidPoseSearch/ConformerScreening explicit controls, retired SDF,
other public APIs and full source/installed/public/platform/biological/human/scale
qualification remain separate. Immutable 0.6.0 and stopped #148/#165 are unchanged;
no tag, publisher, remote matrix or new measurement is selected.
