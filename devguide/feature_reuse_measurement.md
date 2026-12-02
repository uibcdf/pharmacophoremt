# Molecular feature-reuse measurement declaration

Owners LMMV/dprada; 2026-11-08 UTC;
[#148](https://github.com/uibcdf/pharmacophoremt/issues/148), within #108/#95.
The fixed declaration specifies the prospective 48-pair schedule. The
[full campaign](#full-campaign-result--2026-12-02) received all 48 pairs. The
[standalone result](#standalone-measurement-result--2026-12-01) records one
measured pair outside that schedule. The earlier
[native equality experiment](feature_inventory_reuse.md) retains its six
comparisons and original limits.

## Fixed workload and offline control

The [declaration](evidence/feature_reuse_profile_plan_20261108.json) fixes three
original PubChem H5MSM snapshots and their hashes, the same two reference
geometries, explicit acceptor family, selection/frame/state and original native
settings. Four workloads distinguish one caffeine query, one aspirin query,
two mixed queries and eight alternating requests. The eight requests reuse two
geometries; they are not eight independent queries or molecules.

Each source/workload has four repeats. Fresh/reused order alternates by repeat,
with each arm first twice in every stratum. The complete schedule contains
48 pairs / 96 serial fresh-process arms and144 query requests per arm across
all strata. A separate two-process CID2244/two-mixed admission pilot must exercise
positive fitting and equivalent native outputs; it is outside those samples.
There are98 prospective arm processes including that pilot, not98 measurements.

[`devtools.feature_reuse_plan`](../devtools/feature_reuse_plan.py) regenerates and
checks this **fixed declaration** using only the standard library. It rejects
omitted/reordered cases, altered scientific settings or budgets and inserted
result claims. Optional file verification streams all three original snapshots
without decoding molecular contents, fetching data or importing scientific tools.
A relocated snapshot root is explicit and still requires the exact frozen bytes.
It neither launches the prospective commands nor admits an execution route.

```bash
python -B -m devtools.feature_reuse_plan --check devguide/evidence/feature_reuse_profile_plan_20261108.json
python -B -m devtools.feature_reuse_plan --check devguide/evidence/feature_reuse_profile_plan_20261108.json --verify-inputs
```

The second command requires the original local files. Use
`--snapshot-root ROOT` only with `--verify-inputs` for
`ROOT/cid-<CID>/prepared.h5msm`. Missing or changed files fail without acquisition
or creating a replacement. Writing a new declaration uses exclusive creation;
it cannot overwrite an existing plan. A checked declaration is not measured
performance or an execution permission.

## Two-process pilot

The [pilot command](../devtools/feature_reuse_pilot.py) runs the frozen
CID 2244 workload with caffeine and aspirin reference inventories in that
order. It uses the same native query operation as the existing equality
experiment. Each arm verifies all three prepared snapshot identities before
and after the scientific operations. Both arms keep the complete detached
inventories, correspondence, placement and checked-pose evidence in the
private output directory. Record the provider source and native binary
identities when admitting a producer.

Use the original `attempt3` directory in the shared data root as
`snapshots`. Use a new output directory, the verified development
interpreter and the [declared execution limits](#execution-admission-and-current-disposition).
Run each arm as a separate process, in the order shown, with one numerical
thread. The managed scope owns process limits and its cleanup.

```bash
"$development_python" -B -m devtools.feature_reuse_pilot fresh "$snapshots" "$output"
"$development_python" -B -m devtools.feature_reuse_pilot reused "$snapshots" "$output"
"$development_python" -B -m devtools.feature_reuse_pilot compare "$snapshots" "$output"
```

The final command compares the complete reports and requires a matched
checked pose for the aspirin self-query. It preserves omitted mappings and
empty checked-pose lists. The extraction counts cover the source requests
made before native queries. References, post-fit recognition and evaluation
have their own operations. The pilot contributes zero timed samples. Keep
the full reports with the shared development data and publish their hashes
and scalar summary.

### Native pilot result — 2026-12-01

The fixed `two-mixed` pilot passed on source `d408f03`, Python 3.14.10
and MolSysMT `be9aadc06` on Ixtlilton. Both arms used the original
snapshots and returned equal detached native evidence. The fresh arm
requested two source extractions, and the reused arm requested one.

| Reference | Proposed mappings | Selected | Omitted | Checked pose |
| --- | ---: | ---: | ---: | --- |
| Caffeine | 24 | 1 | 23 | Empty |
| Aspirin | 24 | 1 | 23 | Matched with `checked_pose_coverage@1` score 1 |

The caffeine result covers one attempted placement and leaves 23 mappings untried.
Both arms verified snapshot bytes, source coordinates and inventories.
The current source selection passed 189 cases with zero failures,
errors or skips. It includes controls for comparing the full reports,
preserving unscored prefixes and rejecting pairs with mismatched scores,
missing queries, incomplete proposals or an absent positive fit.

Separate managed user services enforced 512 MiB of cgroup memory, zero
unit swap, 32 tasks and a 100% CPU quota. The probe and the two native
processes inherited affinity to CPU 7 and used one numerical thread.
The user slice did not expose the cpuset controller. Affinity was checked
in both parent and child. Per-process DATA and address-space limits
were unlimited. Peak cgroup memory was 238,243,840 bytes for the fresh
arm and 238,190,592 bytes for the reused arm. Each service reached three
tasks and recorded zero memory-limit or OOM events. Both services exited
successfully and their cgroups were removed.

All reports are in
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-feature-reuse-pilot-20261201.VLkG3F/`.
Reopening both shared arm files reproduced the comparison byte for byte.
The pilot used explicit disabled attribution and produced zero timed
samples. The [standalone measurement](#standalone-measurement-result--2026-12-01)
subsequently instrumented the same workload and received attribution separately.
[Pilot receipt](evidence/feature_reuse_pilot_20261201.json) ·
[Forgejo #44](https://git.uibcdf.org/MolI/pharmacophoremt/issues/44)

## One measured pair

Use a new output directory for the standalone measured pair. This command
uses the fixed pilot workload and keeps its observations outside the
48-pair schedule. Use the same managed limits and run the arms in order.
Record the whole-command duration and the process and cgroup memory peaks
alongside the two arm files.

```bash
"$development_python" -B -m devtools.feature_reuse_pilot fresh "$snapshots" "$output" --timed
"$development_python" -B -m devtools.feature_reuse_pilot reused "$snapshots" "$output" --timed
"$development_python" -B -m devtools.feature_reuse_pilot compare "$snapshots" "$output"
"$development_python" -B -m devtools.feature_reuse_pilot attribution "$snapshots" "$output"
```

Each arm reports wall and process CPU nanoseconds. Imports, snapshot loading
and construction of the reference inventories have separate preparation
intervals. The fresh query cost includes source extraction and the native
query. The reused workload total charges its one inventory build together
with both native queries. Totals sum the measured intervals, leaving
immutability verification, file hashing and final output outside those
intervals. The system observes the whole command separately.

The comparison admits timing only after verifying equal complete native
reports. It checks the ordered queries and extraction records of both arms.
The separate untimed attribution command opens an application-owned Ackredit
session, replays the reused arm and verifies its native reports against the
measured original before saving detached references and uses.

### Standalone measurement result — 2026-12-01

Source `b690ba4` ran the original CID 2244 workload in fresh and reused
processes, in that order, with Python 3.14.10 and MolSysMT `be9aadc06`.
The complete native reports matched. The aspirin self-query retained
its checked pose with score 1. The caffeine cross-query retained an empty
checked-pose list and 23 omitted mappings.

| Observed cost | Fresh | Reused |
| --- | ---: | ---: |
| Outer source extractions | 2 | 1 |
| First complete query wall time | 1.403989 s | 1.387735 s |
| Second complete query wall time | 0.180946 s | 0.169240 s |
| Total work wall time | 1.584935 s | 1.579311 s |
| Total work process CPU time | 1.581261 s | 1.573703 s |
| Whole command wall time | 5.44 s | 5.45 s |

The fresh query intervals include both source extractions. The reused total
adds its 22.337 ms inventory build to its two query intervals. The receipt
retains preparation intervals and exact integer nanoseconds for both arms.
The 5.624 ms difference in work wall time describes this one pair. Variation
across process orders, workloads and repeats remains to be measured.

A separate untimed run matched the measured reused reports. Ackredit
captured 16 records and 49 contextual uses under the application session.
All 195 focused tests passed with zero failures, errors or skips. Each
arm stayed within 512 MiB, a 100% CPU quota, affinity to one logical CPU
and 32 tasks. The cgroup memory peaks were 238,473,216 and 238,489,600
bytes, respectively, with zero unit swap. All owned units closed.

The retained reports and clocks are in
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-feature-reuse-measured-20261201.FbAMii/`.
The comparison reopened byte for byte from the shared arm files. The
comparator also reproduced the earlier untimed receipt. The later
[campaign verification](#campaign-verification-result--2026-12-01) exercises
ordered execution and recovery on the same workload.
[Measured pair receipt](evidence/feature_reuse_measured_pair_20261201.json) ·
[Forgejo #44](https://git.uibcdf.org/MolI/pharmacophoremt/issues/44)

## Ordered campaign and recovery

The [campaign command](../devtools/feature_reuse_campaign.py) consumes the
48 pairs from the verified declaration in their recorded order. It starts
each arm in a fresh process, within the admitted Linux user service, and
uses the existing measured molecular operation. The campaign binds the
inputs, schedule, code and runtime in `manifest.json`. Use an isolated
source checkout with its generated version and the verified development
interpreter. Admit the service under the declared memory, swap, CPU and
task limits and secure a shared workstation turn for the full campaign.

Use a new output path for the verification run. Each command below runs
inside its own admitted service with the same CPU affinity and environment.

```bash
"$development_python" -IB -m devtools.feature_reuse_campaign "$snapshots" "$output" --verify --max-arms 1
"$development_python" -IB -m devtools.feature_reuse_campaign "$snapshots" "$output" --verify --resume
```

The two verification pairs use CID 2244 and the two mixed queries in
repeat 0 and repeat 1. They exercise fresh then reused and reused then
fresh. Their measurements remain outside the 48-pair campaign. The full
campaign uses the same command with a new output path and the default
scope. Pass `--resume` with the original scope and output to continue an
existing campaign.

Each arm has a numbered directory with its start, command log, whole
command resource record, optional native report and terminal receipt.
A single writer holds the campaign lock and passes it to an active child.
Resuming verifies the committed receipt and native file hashes before
dispatch. A reserved arm without a terminal receipt contributes an
interrupted attempt. Pending schedule positions remain eligible for launch.
Exit failures, timeouts and interrupted attempts remain in the report.

`report.json` keeps the full planned denominators, arm outcomes, pair
outcomes and ordered observations. The per-source and per-workload
summaries use complete equivalent pairs and report the minimum, median
and maximum work times and paired differences. Completed arms with
different native reports or inadmissible timing evidence stay in the
denominator as ineligible pairs.

### Read-only review of a saved campaign

Use a saved campaign directory as `output` from a checkout with the
campaign's fixed plan.

```bash
"$development_python" -B -m devtools.feature_reuse_campaign --inspect "$output"
```

The review checks the archived declaration, ordered arm receipts and
native report hashes. It reconstructs the pair and arm denominators and
the per-source and per-workload statistics. The `saved_report` field
identifies a current, outdated or missing projection. The archive stays
readable after an interrupted update, and a shared lock excludes an
active writer. Reviewing uses the saved source identity and runs outside
the managed scientific service.

The review of the shared `a70d66a` verification archive reproduced its
two equivalent pairs, four completed arms and timing strata. The check
blocked scientific imports and subprocess launches and retained the
archived report. The JSON review SHA-256 was
`dccdb0d41aacc1aeb78a737160962774d8f705e96523f6874025fb9de9156ef2`.
All 46 focused tests passed, including current, outdated and missing
report states, writer exclusion and refusal after an arm hash changes.
[Verification archive](#campaign-verification-result--2026-12-01)

### Campaign verification result — 2026-12-01

Source `a70d66a`, Python 3.14.10 and MolSysMT `be9aadc06` ran both
original-input verification pairs on Ixtlilton. The controlled stop
after the first fresh arm reported one incomplete pair and one pending
pair. Resumption ran the remaining three arms in the order reused,
reused, fresh. Each pair produced equivalent native reports and retained
the aspirin checked pose with score 1. All five saved files of the first
arm kept their SHA-256 values. A second resume launched zero new arms and
reproduced the report byte for byte.

All 203 selected tests passed. The offline controls exercised the 48-pair,
96-position schedule with four pairs per stratum, receipt integrity,
writer exclusion, incomplete pair accounting and refusal of unequal
native evidence. The native control used separate managed services for
the pause and resume, each with 512 MiB, zero swap, a one-CPU quota,
affinity to CPU 7, one backend thread and 32 tasks. The larger observed
cgroup peak across those services was 276,877,312 bytes with zero swap.
All owned services closed.

The full reports, recorded limits, original pause report and hashes are in
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-feature-reuse-campaign-20261201.nEWYo5/`.
Reopening the shared reports reproduced the final verification report.
The two verification pairs remain separate from the full campaign.
[Verification receipt](evidence/feature_reuse_campaign_verification_20261201.json) ·
[Forgejo #44](https://git.uibcdf.org/MolI/pharmacophoremt/issues/44)

### Full campaign result — 2026-12-02

Source `a70d66a` completed all 96 arms of the fixed schedule using the
three original H5MSM snapshots, Python 3.14.10 and MolSysMT `be9aadc06`.
All 48 pairs had identical detached inventories, mappings, placements and
checked-pose evidence in their two arms. Every stratum contains four
equivalent pairs, two in each process order. The outer source extraction
count fell from 144 calls to 48, including one build in every reused arm.
Reference preparation and post-fit checks kept their declared boundaries.

The table reports paired fresh-minus-reused differences in milliseconds.
Each work interval sums the complete queries and, for the reused arm,
its inventory build. A positive difference favors reuse. Whole-command
wall time includes imports and reference preparation. The processes
started fresh with the host OS cache in its usual state.

| PubChem CID | Query workload | Work wall min / median / max (ms) | Work CPU min / median / max (ms) | Whole-command wall median (ms) |
| --- | --- | ---: | ---: | ---: |
| 1983 | One caffeine | −2.0 / 1.0 / 4.0 | −2.1 / 1.0 / 4.0 | 65 |
| 1983 | One aspirin | −13.0 / −0.3 / 8.1 | −13.0 / −0.3 / 8.1 | −10 |
| 1983 | Two mixed | 14.4 / 26.0 / 27.9 | 14.3 / 25.9 / 27.9 | 65 |
| 1983 | Eight alternating | 117.2 / 149.1 / 155.1 | 116.9 / 148.8 / 155.2 | 115 |
| 2244 | One caffeine | −37.2 / −4.0 / 298.7 | −36.8 / −3.9 / 198.4 | 85 |
| 2244 | One aspirin | −40.9 / −11.0 / 22.5 | −40.6 / −10.9 / 22.2 | −5 |
| 2244 | Two mixed | 55.7 / 80.5 / 106.1 | 54.4 / 79.8 / 105.0 | 165 |
| 2244 | Eight alternating | 94.7 / 153.0 / 201.3 | 95.1 / 152.4 / 201.1 | 185 |
| 2519 | One caffeine | −49.4 / −24.7 / 2.3 | −49.5 / −24.6 / 2.2 | −125 |
| 2519 | One aspirin | −129.2 / −14.8 / 16.3 | −127.7 / −14.9 / 16.8 | 5 |
| 2519 | Two mixed | −17.3 / 27.2 / 116.8 | −17.1 / 26.8 / 115.5 | 100 |
| 2519 | Eight alternating | 125.1 / 142.7 / 165.7 | 125.2 / 138.4 / 147.9 | 125 |

Reuse lowered work wall time in 12 of 12 eight-query pairs, 11 of 12
two-query pairs and 8 of 24 single-query pairs. The eight-query median
savings span 142.7 to 153.0 ms across the three sources. These observations
support keeping the in-memory reuse route for repeated queries. A decision
about persistent caching or indexing still needs a representative collection
and costs for build, storage, retrieval and invalidation. The repeated queries
use two fixed geometries, so the result describes these workloads.

Ixtlilton ran the timed campaign on CPU 7 of an Intel Xeon E5-2630 v4,
Linux x86_64 kernel `7.0.0-44-generic`. The service used one logical CPU,
one backend thread, 512 MiB of aggregate memory, zero swap and 32 tasks.
It finished in 424.477 s. The largest cgroup peak recorded at an arm close
was 307,924,992 bytes with zero swap and 20 tasks. The largest whole-command
RSS was 359,492 KiB for fresh and 359,356 KiB for reused.

A separate untimed service replayed the first equivalent reused arm from
each of the 12 strata. All replays matched their measured native output and
captured actual Ackredit references. Both services closed and the shared
turn was released. The read-only review reproduced the saved report, and
independent summation of raw intervals reproduced the work totals.

The full native outputs, first and subsequent query intervals, process
observations, ordered receipts and portable attribution are in
`/fast_data_2/MolI/pharmacophoremt/local_data/phmt-feature-reuse-full-20261202.sruU70/`.
All 515 files listed in the archive inventory matched their source hashes.
The shared outputs reproduced the review and timing summary byte for byte.
[Campaign receipt](evidence/feature_reuse_full_campaign_20261202.json) ·
[Forgejo #44](https://git.uibcdf.org/MolI/pharmacophoremt/issues/44) ·
[Ixtlilton turn](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1)

## Equivalent scientific work and timing boundary

The future native driver must reuse the existing public feature extraction,
correspondence, placement, query construction, PoseEvaluator and score operations.
Native post-fit re-extraction/geometry checks stay inside both measured arms.
First canonical mapping only, proposal-family completion, omitted mappings and
checked-pose outcomes retain the original experiment's separate meanings. The
cross-reference omitted prefixes cannot become compound negatives.

Imports, snapshot loading and reference-inventory construction precede algorithm
timing; retain their costs separately and record whole-command time. Within each
fresh arm, each query includes source extraction. Within each reused arm, time
one inventory build, then charge it to the complete build-plus-queries total.
Record wall and process CPU nanoseconds for extraction, complete queries and
the total. Report the first request separately from subsequent requests. No
molecular warmup occurs inside the measured arm; a new process does not imply
a cold OS cache. Never flush machine caches.

Both arms retain the same complete detached native evidence. Cross-arm equality,
input/reference/inventory immutability verification and output hashing/writing
are outside the measured intervals; native validation is part of the operation.
Use the same explicit disabled optional attribution capture while timing, then
receive actual reached citations in a separate untimed application-owned session.
Do not infer missing provenance from capture being disabled.

Retain every planned sample, elapsed interval, failed process and incomplete
pair. Report descriptive median/min/max and all four raw paired observations
per source/workload, including order. A timing ratio requires scientifically
equal completed work; missing arms, truncated work or changed answers remain
visible in the complete denominator. A no-benefit or noisy result is valid;
there is no required speed threshold or population-level inference.

Record whole-process RSS and managed aggregate memory peak with distinct scopes.
Neither is incremental inventory allocation. Detached inventory JSON byte count
is a logical payload size, not persistent index/storage or memory-capacity proof.
Three small fixed conformers do not qualify large-library capacity or a general
amortization threshold. A later representative collection is a separate case.

## Execution admission and current disposition

The November declaration left the measurement driver pending. The later
commands qualified the untimed pilot, a standalone measured pair and
campaign recovery. The full schedule ran in a managed Ixtlilton turn on
2026-12-02. Verify actual provider, source and native identities for each
producer.

The original equality run enforced 512 MiB aggregate cgroup memory,
zero swap, 32 tasks, one CPU/quota, one backend thread and low priorities.
At declaration time the local process lacked its own user bus and
the [scheduler observation](https://github.com/uibcdf/uibcdf-infrastructure/issues/1#issuecomment-6716427494)
found no usable allocation. The later pilot used Ixtlilton's own-user
service in the current development environment.

Source inspection shows placement's public MolSysMT least_rmsd_fit calls rotate
and translate on coordinate quantities. That reaches the same native form/import
route implicated in the retained DATA512MiB/OpenMM mapping failure under #146.
The exhausted original case stays failed. Repeating it with the same limit,
silently raising that limit, skipping positive fits or using an empty-only
workload cannot qualify this benchmark. That failure retains its original
scope and disposition.

Before the pilot, receive a usable scheduler allocation or owned managed memory
scope with the declared512MiB/zero-swap/32-task/one-CPU limits. Verify actual
enforcement, provider/native identity, remaining RAM after at least20%physical
reserve plus the complete own task budget, CPU/load, swap activity and PSI.
Monitor own work, retain partial output and stop it on significant pressure.
Reassess each process; free capacity is not a reservation. Do not configure the
host, change other sessions or implement a PHMT resource-management platform.
Mechanisms remain [infrastructure#1](https://github.com/uibcdf/uibcdf-infrastructure/issues/1)-owned;
execution architecture remains [MolI#96](https://github.com/uibcdf/moli/issues/96)-owned.

## Evidence and continuation

### Manager alternatives reviewed without installation, 2026-11-08 UTC

The [source/configuration review](evidence/environment_manager_source_review_20261108.json)
does not justify a blind Micromamba upgrade. Tagged 2.10.0 still schedules a
thread per extraction task through MainExecutor and acquires its extraction
semaphore within those tasks. This is source-level structural risk, not proof
that 2.10.0 reproduces the observed 1.5.10 failure; no new transaction is run.

Conda 26.10.0 instead has bounded transaction executors, but its extraction
worker constants are separate from configured thread fields. A local metadata-
only check finds Conda24.11.1/Python3.12.8: configured thread values are one,
while os.cpu_count remains20 and EXTRACT_THREADS3. The Python CPU-count override
is ignored by this interpreter. No environment/package operation, shared-prefix
update or configuration mutation occurs. The local manager is not admitted as
a serial replacement. Verify a distinct exact manager/interpreter and effective
extraction constants through the common owner before another acquisition;
preserve all earlier failures, input/source pins and memory/task budgets.

### Serial acquisition limit received, 2026-11-08 UTC

[b1139d0/run42494894038/attempt1](evidence/feature_reuse_native_serial_limit_20261108.json)
is **failure**. Actual bootstrap controls and exact manager size/hash/version
verify, as do its effective extract_threads=1/download_threads=1 settings.
Resolution completes with 403 packages/rounded 1GB download, but extraction
still aborts with Resource temporarily unavailable. The SDK propagates SIGABRT/
exit1 and owned cleanup passes. All 87 native cases and their 512MiB scope remain
unexecuted; there is no provider/native-context or performance result.

Sampled kernel peak is 2166816768 bytes, tasks reach the declared 64 and
memory.max events reach 13920, with no kernel OOM kill or swap. Requested cap
and transiently overshooting observed peak remain distinct. Pids.events/final
lifetime peaks are not captured, so do not assign the exact failing resource
from task occupancy alone. Configuration recognition did not establish a bounded
total manager worker count or successful transaction.

Stop both exhausted profiles with this manager under these budgets. Hand the
actual controls and failures to MolSysSuite#108/infrastructure#1 for a distinct
reviewed acquisition strategy; do not enlarge budgets, repeat the profile or
substitute scientific inputs. Retain all three producers/run identities and raw
GHRR1.4 captures. Independent product work may continue; native admission, the
measured arm and original-input pilot remain pending.

### Serial acquisition prepared, 2026-11-08 UTC

The [separate fixed plan](evidence/feature_reuse_native_serial_acquisition_plan_20261108.json)
keeps every native/bootstrap budget, SDK/environment/source pin and original
scientific selector. Only manager acquisition concurrency changes: explicit
MAMBA_EXTRACT_THREADS=1/MAMBA_DOWNLOAD_THREADS=1, verified by the actual manager
before any installer. The client also checks the reviewed binary's size/hash
and version, then emits those actual bindings early enough to retain them after
a transaction failure. No alternative environment builder or solver is added.

All 46 focused administrative cases pass, including 21 admission guards.
Missing implicit settings, changed binary and effective default/malformed
configuration refuse work. The real consumer helper verifies the same official
1.5.10 binary/configuration using only metadata commands. These controls do not
qualify serial transaction resource use or native work. Publish/review the exact
source, inventory current handles and make at most one separately declared
request; retain both original failures and never increase the fixed budgets.

### Bootstrap admission and transaction limit, 2026-11-08 UTC

[Recovery 42461400749/attempt1](evidence/feature_reuse_native_bootstrap_limit_20261108.json)
at d95617d enters the own bootstrap service with verified 2GiB memory.max,
zero swap, memory.oom.group=1, 64 tasks and one CPU/quota. Low priorities and
declared numerical thread settings verify. Cleanup passes, resolving the
[#154 caller defect](archive/native_qualification_service_oom.md). The whole run
still fails; none of the 87 native cases or the 512MiB native scope executes.

Resolution completes with 403 packages/rounded 1GB download. During extraction,
memory.max events accompany std::bad_alloc and a resource-unavailable thread
message. Sampled cgroup peak is 2148343808 bytes, with at most 60 observed tasks,
no swap/OOM kill and ample host reserve. Requested kernel cap and transiently
overshooting observed peak remain distinct; sampled tasks do not establish a
final lifetime peak or pids-limit event, whose counter was not captured.
The client propagates failure; it does not acquire providers or reach context
checks. Actual manager hash/final installed identities remain unreceived.

Stop this exhausted acquisition route. Inspect supported exact-manager package
extraction/download concurrency and use the existing SDK/owner route for any
separately declared lower-consumption recovery. Do not enlarge budgets, replace
inputs/pins, transfer benchmark snapshots or manufacture a native/performance
result. The first admission failure and both complete GHRR captures retain their
own identities. The goal remains active through independent product work.

A separate local control verifies the checksum-published official Micromamba
1.5.10 binary (no environment creation or package operation). With rc files
disabled and only an owned root, its version/config commands report default
extract_threads=0/download_threads=5, then both settings equal one when their
MAMBA_EXTRACT_THREADS/MAMBA_DOWNLOAD_THREADS variables are explicit. This
qualifies recognition of settings, not lower-memory transaction behavior.
Implement/guard that fixed consumer configuration through the same SDK before
prospectively admitting a new bounded acquisition; keep budgets/pins unchanged.

### First native route attempt and correction, 2026-11-08 UTC

The first exact-source request at cdb9d45 is received as
[42460786720/attempt1, failure](evidence/feature_reuse_native_admission_failure_20261108.json).
Service creation rejects the caller's unsupported MemoryOOMGroup assignment;
the native step is skipped. The private manager root is still absent, causing
a separate post-cleanup ENOENT. No service/client admission, environment
acquisition, native fixture, pilot or timing is received. Original GHRR1.4
metadata/full captures and native job facts remain local. The generic compact
report names cleanup; bounded native step6 evidence establishes the primary cause.

[#154](archive/native_qualification_service_oom.md) replaces the assignment
with documented OOMPolicy=kill, which sets memory.oom.group=1, and creates only
the owned temporary manager root before setup. The actual kernel check and
every phase budget/source pin/scientific selector remain unchanged. Its durable
guard checks both actual service commands and cleanup preparation. The
[separate prospective recovery](evidence/feature_reuse_native_qualification_recovery_plan_20261108.json)
preserves the first declaration and failed producer. Publish/review its exact
source before at most one new request; observe the actual handle after an
uncertain response. That declaration preceded the recovery received above.
Recovery passes 42 focused administrative cases, including 17 admission guards,
three reporting cases and full Ruff/index checks under the unchanged local
512MiB DATA limit (whole-command child peak 67534848 bytes). These are controls,
not native or molecular-performance evidence.

### Native fixture admission prepared, 2026-11-08 UTC

The fixed [manual workflow](../.github/workflows/feature_reuse_native_qualification.yaml)
and unshipped [receiving client](../devtools/feature_reuse_native_qualification.py)
now implement the next boundary: acquire the existing ci-3.14 environment with
the pinned common SDK/source inputs, then execute all87original public-fixture
guards inside a new verified512MiB/zero-swap/32-task/one-CPU service. Its
[prospective plan](evidence/feature_reuse_native_qualification_plan_20261108.json)
keeps acquisition separate at2GiB/64tasks/oneCPU, with finite30minute versus
180second lifetimes. Both use low priorities, one backend/build thread, actual
kernel checks and five-second own-work monitoring. Pressure stops only owned
descendants. This is fixed case orchestration using standard OS tools, not an
arbitrary-command executor or a PHMT infrastructure API.

The reviewed Micromamba action installs only its1.5.10-0binary. The existing
MolSysSuite environment helper owns creation; configured strict channels are
separate from unsupported exclusive-channel qualification. The same seven Git
pins and SDK1c248b6 remain. Actual prefix/context/pip checks precede the native
phase, whose worker reuses the exact original OS probe, verifies installed native
artifact/source bindings and requires87passed/zero skipped or failed cases.
No original benchmark snapshot is submitted; ordinary public checkout retains
its existing fixtures. The measured arm, private-input pilot and timing remain
unimplemented/unexecuted by this preparation.

The [local receipt](evidence/feature_reuse_native_preparation_20261108.json)
retains154passing administrative cases,16offline admission guards within that
suite, full Ruff430/index/declaration checks and original failures. It resolves
the route-inventory omission#151 and wide-CSV memory defect#152 without increasing
the local512MiB limit, reducing data or changing scientific definitions. Source
cohort/exclusion/population/ambiguity metadata remain exactly archived. SQLite
warnings remain open under#153. Actual hosted native receiving is still pending;
neither local controls nor the earlier OS smoke qualify it.

### Hosted scope probe, declared 2026-11-08 UTC

The [prospective recovery declaration](https://github.com/uibcdf/pharmacophoremt/issues/148#issuecomment-6717982897)
now has one manual-only [workflow](../.github/workflows/feature_reuse_resource_probe.yaml)
and a [fixed probe plan](evidence/feature_reuse_resource_probe_plan_20261108.json).
The declaration preceded execution; terminal receiving is recorded below.
GitHub documents a
[fresh VM per configured job](https://docs.github.com/en/actions/how-tos/manage-runners/github-hosted-runners/use-github-hosted-runners).
This case invokes standard systemd-run only on that job's VM. It requests an own
short-lived unprivileged service with the same512MiB aggregate/zero-swap/32-task/
one-CPU budget, actual affinity, nice19/idleI/O and one backend thread. It must
verify its own kernel controls and child membership before a fixed24MiB
two-process smoke. Requested properties alone do not qualify enforcement.

The standard [systemd resource controls](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)
own enforcement. This workflow is a case-specific boundary check, with no PHMT
executor/resource API or changes to the shared workstation. It imports no
molecular library and submits none of the declared benchmark's original
snapshots or molecular result bodies. Local shell/YAML/
three-Python-body syntax and inline lint checks pass. Two initial import-spacing
failures are retained; entry/child ASTs are unchanged, and the parent differs
only in nested child-source whitespace. It does not run a
native driver, pilot or timing schedule. Support-library scientific/quantity/
public-argument boundaries are absent from this OS-only check.

Receive the actual exact-head run and native control output before accepting even
this bounded route. Missing/ineffective limits fail closed. Successful controls
would qualify only that observed hosted context and small smoke; every molecular
job still needs new admission, exact provider/native/input identity and the
separate declared pilot. Before remote molecular work, establish an authorized
delivery route for the exact frozen inputs under their original restrictions.
The current local route and original DATA failure retain their own dispositions.

The [terminal receipt](evidence/feature_reuse_resource_probe_20261108.json) now
receives exact9a0ed14/run42453432613/attempt1, with the native required step and
all job steps successful. Actual Ubuntu26.04/systemd259/Python3.14.10 observes
kernel memory.max536870912, memory.swap.max0, pids.max32 and cpu.max100000/100000.
Worker and child run as the job user in the same own service with actual CPU3,
nice19/idleI/O; DATA/AS are unlimited inside the aggregate512MiB cgroup. This is
a different controlled context, not a retry or repair of the original local
DATA512/OpenMM failure. No shared-workstation service is created.

The fixed16+8MiB page-touched payloads pass. Cumulative kernel peak at both
held-payload samples is38203392bytes, with two actual tasks, no memory-limit/OOM
events, zero observed swap activity/PSI and the declared RAM reserve/margin.
This is not final unit-lifetime peak, process RSS, stress or molecular performance.
Published GH Run Receptor1.4.0 full capture and offline replay pass; original
native API/log/control facts are retained locally, with reviewed scalars/hashes
published. Every later job needs its own admission; no declared benchmark input
has been submitted.
Next prepare the exact-provider/input-delivery decision and shared scientific arm
for a qualified molecular context before considering the declared pilot.
Publication review narrows the initial unpublished transfer wording: ordinary
checkout includes the existing public ERalpha H5MSM fixture; none of the three
original benchmark snapshots is submitted. The original projection and correction
remain local, without rerunning or changing the native control observations.

The [accumulated full source checkpoint](plan_api_ci_checkpoint.md) subsequently
receives27c1178/42451906584/attempt1:2505full-suite cases pass in all eight
Linux/macOS arm64 Python3.11–3.14cells, including the22offline declaration guards
and existing native fixture controls. It verifies those functional routes with
the pinned CI providers, not a512MiB native execution or the held local-provider
context. Before a shared measured arm, qualify the unchanged87public-fixture
native controls inside a newly verified512MiB scope with pinned bootstrap/provider
provenance. These controls are not a replacement for the declared original-input
two-arm pilot or timed schedule; all original snapshot restrictions remain.

The [declaration receiving receipt](evidence/feature_reuse_profile_declaration_20261108_summary.json)
records focused offline guards, actual input
hash verification and reporting/lint checks. These establish declaration and
integrity mechanics only. No molecular calculation, provider/prefix update,
performance claim, installed/public qualification or release follows. Full
native geometry-bearing outputs and H5MSM bodies stay local under their original
publication restrictions; published records contain owned controls and scalar
projections only.

The November receiving record left the native route and pilot pending.
See the later [local pilot result](#native-pilot-result--2026-12-01)
for the admitted scope and next timing work.
