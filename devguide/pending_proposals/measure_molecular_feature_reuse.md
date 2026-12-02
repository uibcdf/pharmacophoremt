---
summary: Measure equivalent native fresh/reused feature workloads before selecting a persistent cache or index.
issue: uibcdf/pharmacophoremt#148
status: partial
opened: 2026-11-08
closed:
verification: measured
area: [screening, performance]
guard: tests/test_feature_reuse_profile_plan.py
normative: devguide/feature_reuse_measurement.md
blocked_by: []
supersedes: []
---

# Measure native molecular feature reuse

## What and why

The accepted mature0.x plan needs equivalent-work molecular measurements before
choosing a persistent feature cache/index. Existing [equality](../feature_inventory_reuse.md)
demonstrates exact native outputs, not speed. Saved-reader performance is a
different domain and cannot supply this evidence.

## Implemented declaration

The [owning contract](../feature_reuse_measurement.md) and
[prospective plan](../evidence/feature_reuse_profile_plan_20261108.json) fix three
immutable snapshots, four query workloads, four balanced process-order repeats
and48pairs/96timed arms. The standard-library-only declaration tool rejects
schedule/settings/budget drift, invented results and changed snapshot bytes.

## Local two-process pilot — 2026-12-01

Source `d408f03` passed the fixed original-input pilot on Ixtlilton with
two managed processes at 512 MiB and zero swap. Complete native reports
matched. Both arms accepted the aspirin self-fit with score 1, and the
caffeine cross-query retained an empty checked-pose list and 23 omitted
mappings. The fresh and reused arms requested two and one outer source
extractions. The current source selection passed 189 cases. The
comparison reopened from the shared arm files and contains zero timed
samples.
[Pilot result](../feature_reuse_measurement.md#native-pilot-result--2026-12-01)

The historical local DATA/OpenMM failure and the hosted environment
acquisition limits retain their dispositions. The current pilot uses
the existing Conda environment and an aggregate cgroup memory limit.
Resource mechanisms stay with infrastructure#1/MolI#96.

## Standalone measured pair — 2026-12-01

Source `b690ba4` retained equal native reports with the measured work
intervals. The observed wall totals were 1.584935 s for fresh extraction
and 1.579311 s for reuse including its 22.337 ms inventory build. The
whole commands took 5.44 and 5.45 s respectively. The separate untimed
reused replay captured 16 Ackredit records and 49 contextual uses.
The selected suite passed 195 cases. The standalone pair stays outside the
48-pair campaign statistics.
[Standalone measurement](../feature_reuse_measurement.md#standalone-measurement-result--2026-12-01)

## Campaign verification — 2026-12-01

The local driver on `a70d66a` ran two opposite-order original-input
pairs and resumed after one arm. The committed first arm retained all
five file hashes. The three pending arms completed and both pair
comparisons found equal native reports. The second resume launched zero
arms. The current suite passed all 203 selected cases, including a
full-schedule offline control and incomplete-pair accounting.
[Campaign verification](../feature_reuse_measurement.md#campaign-verification-result--2026-12-01)

The read-only command reproduced the shared verification archive's
denominators and timing strata from its committed arm receipts.
[Read-only review](../feature_reuse_measurement.md#read-only-review-of-a-saved-campaign)

## Full campaign — 2026-12-02

The fixed measurement completed in a reserved Ixtlilton turn with 48
equivalent pairs and 96 completed arms. The measured work includes the
reused inventory build. All eight-query pairs and 11 of 12 two-query
pairs saved work wall time. Shared readback recovered the complete
denominators, and one untimed attribution replay per stratum matched.
[Full campaign receipt and paired statistics](../feature_reuse_measurement.md#full-campaign-result--2026-12-02)

## Acceptance and continuation

An additional [hosted scope probe](../feature_reuse_measurement.md#hosted-scope-probe-declared-2026-11-08-utc)
is implemented as a manual-only workflow, with static shell/YAML/Python/lint
checks passing. Exact9a0ed14/run42453432613/attempt1 now passes and its native
controls are [received](../evidence/feature_reuse_resource_probe_20261108.json):
aggregate512MiB/zero-swap/32tasks/oneCPU, actual affinity and unprivileged parent/
child membership verify. The fixed24MiB smoke observes38203392bytes cumulative
cgroup peak while both payloads are held; it is not native compatibility,
stress, timing or final lifetime/RSS evidence. Local infrastructure and original
payload restrictions remain explicit. Before remote molecular work, qualify its
provider/input context and authorized exact-input delivery, then the shared arm
and separate native pilot. No molecular library or input is used by this probe.

The declared 48-pair schedule is complete. The paired results support
in-memory reuse for repeated requests on these sources. A persistent
cache or index decision needs a representative collection case with
build, storage, retrieval and invalidation costs.

Independent #108 public-workflow and source coverage continues under its
own acceptance scope.

The [subsequent full source checkpoint](../plan_api_ci_checkpoint.md) receives
27c1178/42451906584/attempt1:2505full-suite cases pass in every Linux/macOS arm64
Python3.11–3.14cell, including the22offline plan guards and existing native tests.
This is functional receiving with the pinned CI providers, separate from512MiB
native admission or the private-input pilot. The later local pilot has
its own current provider and source receipts. Preserve all three original
snapshots and their publication restrictions.
