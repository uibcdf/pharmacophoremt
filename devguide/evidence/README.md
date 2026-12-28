# Local scientific evidence

## BindingMT 181L pose annotations — 2026-12-27

The [table](181l_annotations_20261227.csv) projects all 70 poses from
the [checked ledgers](../receptor_ensemble_screening.md#fixed-181l-pose-results--2026-12-27).
Use `job_id` and `pose_id` together. Each original job counts once even
when `arms` lists two memberships. Empty geometry and coverage fields
mean unassessed. A recorded 0.0 is a measured zero. The last columns
refer to the aromatic query. The native rank and docking score belong
to BindingMT. The [exporter](../../devtools/export_181l_annotations.py)
gave the same CSV under both unit runs.

## CDK2 combined motions — 2026-12-27

Join the [48 summaries](cdk2_combined_20261227.csv) to the
[turns](cdk2_turns_20261227.csv) and [translations](cdk2_tilt_centers_20261226.csv)
by compound and placement. Each file contains 96 starting indices.
Count each index once per file. Repeated parallel orientations
remain separate, so these counts do not measure distinct planes
or independent observations.

- `initial_hits` counts original positions within 2 Å.
  `independent_hits` counts indices reaching 2 Å with at least
  one motion alone. `additional_hits` counts those requiring both.
- `reachable`, `excluded` and `unresolved` partition the file using
  geometry alone. The first group has an actual position within
  2 Å. Exclusion requires a lower bound above 2 Å.
- Primary (1HCK), secondary (1HCL) and joint hits must pass
  clearance at the retained position. The two additional counts
  restrict those tests to indices requiring both motions.
- File bounds take the minimum of each bound separately across
  the file. The index giving the smallest upper bound need not
  give the smallest lower bound.

The [best positions](cdk2_combined_best_20261227.csv) give both
bounds at the index minimizing the upper bound. The [2A6 and
N20 positions](cdk2_combined_tilt_20261227.csv) include every
reachable index for these compounds. All indices count from zero.
The conformer index is the structure index modulo four. The
rotation ring, the matched ring and the mapping refer to the
prepared ring list and archived permutation order. Angles are in
radians about the signed MolSysMT normal. For `steps` equal to
`m`, indices 0 through `m - 1` give angles `2 π k / m`. Index
`m` denotes the extra fixed-center optimum. The offset is the
final ring center distance from the ATP center. All lengths are
in Å. A clearance flag of 1 means at least 1.2 Å. Decisions
use full precision.

The [clearance comparison](cdk2_combined_clearance_20261227.csv)
retains the fixed-center witnesses, including the earlier alternate
angles. `combined_joint` requires both proteins to pass at the
best sampled position after allowing both motions. `known_joint`
counts the union. A dash denotes an empty index list.

The [alternative angles](cdk2_combined_alternates_20261227.csv)
cover exactly the 258 reachable indices outside `joint_indices`.
Join by compound, placement and structure index. `extra_turn` is a
signed **increment** from the combined position in radians about
the same scheduled ring normal, holding the fitted center fixed.
`tested` counts midpoints. A witness passes both proteins at one
angle and stays within 2 Å. Exclusion holds only for this center.
A dash in the measurement fields means there is no witness.

To count all demonstrated positions, take the union of
`known_indices` with the alternative witnesses in each file.
The earlier fixed-center checks add no further indices after
this last step. The [run archive](../receptor_ensemble_screening.md#cdk2-combined-motions--2026-12-27)
retains all coordinates and both independent verification scripts.

## CDK2 turns at frozen centers — 2026-12-27

Join the [turn comparison](cdk2_turns_20261227.csv) to the
[original errors](cdk2_tilt_20261226.csv) and [translation
bounds](cdk2_tilt_centers_20261226.csv) by compound and placement.
Each row covers 96 starting positions. The four disjoint counts
give the positions within 2 Å by a turn alone, by a translation
alone, by either separately or by neither. The first two counts
exclude indices in `both`. No protein filter enters this partition.
The best index minimizes the error after a turn. Disk, primary
(1HCK), secondary (1HCL) and joint indices refer to that minimum
at each position. A dash denotes an empty list.

Add the zero-based `structure_index` to join the [273 close
minima](cdk2_turn_minima_20261227.csv). The conformer, rotation
ring and mapping indices refer to the four original conformers,
the prepared ring list and the archived graph permutations.
The matched ring can differ. Turns use radians about the signed
MolSysMT plane normal. All RMSDs and minimum distances use Å.
A clearance flag of 1 means a minimum separation of at least
1.2 Å. Classification uses unrounded measurements.

The [65 alternate checks](cdk2_turn_clearance_20261227.csv)
cover each minimum failing one or both clearances exactly once.
`tested` counts evaluated arc midpoints. A witness gives a
single turn relative to the original position that passes all
checks. An exclusion covers the whole circle. A dash denotes
an unavailable witness measurement. The [replay](../receptor_ensemble_screening.md#cdk2-turns-at-frozen-centers--2026-12-27)
retains coordinates, nearest pairs, all turn minima and detached
attribution. These diagnostic positions never enter inspection.

## CDK2 tilt at 96 placements — 2026-12-26

Join the [choices fixed before readback](cdk2_tilt_choices_20261226.csv),
[recoveries](cdk2_tilt_20261226.csv) and [translation limits](cdk2_tilt_centers_20261226.csv)
by compound and placement. The original and tilted searches use
the 1.5 Å center limit. The wide and wide tilted searches use
4 Å. Each has the same 96 starting indices. `exact_sha256` covers
the full ordered coordinates in Å as little-endian float64.
Indices count from zero. Ranks start at one and `-` denotes an
empty index list or missing rank.

`generated`, `eligible` and `contact_first` describe the original
96 positions, the primary pool and the five inspection choices
within each search. `first_eligible_rank` gives the first recovery
in the complete inspection order. The [paired changes](cdk2_tilt_changes_20261226.csv)
record gains, losses and retained starting indices at each stage.
`coverage_delta` is the change in whether a compound had any
recovery. Coordinates can differ at the same index.

`possible_indices` records where a translation could reach 2 Å
with the same ring, orientation and radius. These bounds use the
crystal and omit clearance. The [replay](../receptor_ensemble_screening.md#cdk2-tilt-at-96-placements--2026-12-26)
includes the measured positions and unrounded bounds.

## CDK2 parallel ring limits — 2026-12-26

The [96 rows](cdk2_parallel_20261226.csv) pair each compound and
starting conformer with the 1.5 and 4 Å center limits. The first
three measurements give its free fit, closest position and total
hits in the original searches. `lower_rmsd` bounds the error from
below for all intermediate angles. `witness_rmsd` gives the error
of an actual grid placement. The status describes the 2 Å test
before clearance. `excluded` applies only to the parallel family.

The generating indices are the ring in the original preparation,
the direction (`flipped` indicates the initial half turn), mapping
and step of 0.1°. All indices start at zero. `offset` measures the
selected ring's displacement from the disk center. `assigned_ring`
is the native evaluator's match at that position. For each receptor
the minimum and atom names identify the nearest heavy pair.
`accepted` requires a close pose, disk match and clearance at that
position. The [replay](../receptor_ensemble_screening.md#cdk2-parallel-ring-limits--2026-12-26)
retains unrounded errors, all grid minima and the full positions.

## CDK2 disk and protein at the free fits — 2026-12-26

Join the [224 fitted positions](cdk2_fit_constraints_20261226.csv)
and [524 ring measurements](cdk2_fit_rings_20261226.csv) by compound
and `fit_index`. This index counts mappings within each conformer
in the saved order. All indices start at zero. `mapping` identifies
the correspondence that produced the fit. `best_mapping` minimizes
RMSD at the same coordinates over all graph symmetries. `close`
uses that error at the 2 Å cutoff. A missing assigned ring is
`-`. The ring table gives ordered atom indices, center distance,
unoriented plane angle and the joint disk decision for every ring.

For each protein, `clear` tests the nearest heavy pair against 1.2 Å.
`accepted` requires clearance, a disk match and a close fit at once.
The [replay](../receptor_ensemble_screening.md#cdk2-disk-and-protein-at-the-free-fits--2026-12-26)
retains full positions, pair indices and unrounded errors.

## CDK2 conformer geometry — 2026-12-26

The [48 conformer rows](cdk2_conformers_20261226.csv) use the
compound and the zero-based index of its starting conformer.
Each search contributes 24 placements of that conformer.
`free_rmsd` is the lowest heavy-atom RMSD under proper rotation,
translation and graph symmetry. `compatible` indicates a free
fit within 2 Å. For each search the best zero-based structure
index, best RMSD and hit count describe the original poses
before exclusions. `total_hits` sums the four counts. The
[replay](../receptor_ensemble_screening.md#cdk2-conformer-results-and-replay--2026-12-26)
retains unrounded measurements for every mapping.

## Second CDK2 panel — 2026-12-26

Join the [choices before readback](cdk2_transfer_choices_20261226.csv)
to the [paired outcomes](cdk2_transfer_20261226.csv) on compound and
placement. Row order differs. Each compound has four searches.
Structure indices start at zero within each file of 96 poses.
Spaces separate indices and a dash denotes an empty list.
The [intake table](../../tests/data/cdk2_transfer/intake.tsv) maps
the compound to its crystal reference.

`eligible` counts primary matches. `contacts` counts eligible poses
with at least one qualifying contact and `common` counts the subset
with a shared donor. `shortfall` counts unfilled places out of five.
`outgoing` leaves the contact-first list and `incoming` enters the
reserved list. Each stage gives the number and indices of poses
within 2 Å and the best structure index and RMSD. Classification
precedes rounding. `coverage_delta` compares presence of any recovery
with and without the reservation. `gained` and `lost` list individual
recoveries. The [replay](../receptor_ensemble_screening.md#second-cdk2-panel-results-and-replay--2026-12-26)
retains full orders and unrounded measurements.

## Sharing five CDK2 inspection places — 2026-12-26

The [384 lists](cdk2_contact_splits_20261226.csv) have one row per
placement, compound, order, priority and requested number of contacts.
Available counts refer to all eligible poses. Actual counts show how
the five places were filled after any transfers. The first
`actual_contacts` indices have contacts. The remainder have none.
Structure indices start at zero. A dash means an empty set.

Read each change against five requested contacts in the same file,
order and priority. Incoming and outgoing list all substitutions.
Gained and lost list just the poses within 2 Å. Coverage changes by
one when the file gains its first hit or loses its last. The best
RMSD and index refer to the five inspected poses. Group summaries by
requested allocation even when several requests yield the same list.
The [replay](../receptor_ensemble_screening.md#contact-split-results-and-replay--2026-12-26)
recreates all 24 comparisons across 16 files.

## Removing CDK2 contact priority — 2026-12-26

The [128 paired rows](cdk2_contact_priority_20261226.csv) compare
each priority with the ungrouped order for the same placement,
compound, ordering criterion and inspection budget. The ungrouped
values repeat for both priorities. Count them once per file,
ordering criterion and budget. First recovery ranks start at one
in the complete order. `none` means no eligible pose is within 2 Å.
Indices start at zero. Best RMSDs and hit counts use the prefix only.

Read changes from grouped to ungrouped. Coverage increases by one
when a file gains its first hit and decreases by one when it loses
its last. Incoming and outgoing entries include every substitution.
Gains and losses include only recovered poses. A dash means an empty
set. The suffix after each index identifies a donor shared by both
proteins (`common`), any other qualifying contact (`other`) or no
contact (`fallback`). The [replay](../receptor_ensemble_screening.md#contact-priority-results-and-replay--2026-12-26)
reconstructs each row.

## CDK2 tie breaks within contact groups — 2026-12-26

The [paired results](cdk2_contact_ties_20261226.csv) have one row
per placement, compound, contact priority and inspection budget.
Group names, sizes and occupied slots use the same order. Indices
start at zero. The first recovery ranks count from one in the full
order. Hit counts, best RMSDs and changes use only the inspected
prefix. Gains and losses list recovered indices entering and leaving
that prefix under the distance tie break.

A dash means an empty set. A rank of `none` means no eligible
recovery. The count and rank bounds allow arbitrary permutations
within each fixed contact group. The [verification and replay](../receptor_ensemble_screening.md#contact-tie-results-and-replay--2026-12-26)
recreate the table from both inspection orders.

## CDK2 placement at a fixed budget — 2026-12-26

The [64 comparisons](cdk2_placement_20261226.csv) use compound,
placement and inspection order together. Each file has 96 poses.
Generated and eligible counts repeat across the four orders. Count
each file once when summarizing those stages. Contacts count eligible
poses with at least one qualifying donor. The four sets of hit columns
cover generation, primary acceptance and inspection at one and five.

Structure indices start at zero. Gains and losses compare the indices
within 2 Å against the original file under the same order and budget.
A dash means an empty set. Ranks start at one and `none` means no
eligible recovery. The [replay](../receptor_ensemble_screening.md#fixed-budget-results-and-replay--2026-12-26)
rebuilds this table from the shared archive.

## Contacts made by different donors — 2026-12-26

The [95 occurrences](disjoint_donors_20261226.csv) include every pose
with nonempty, disjoint donor sets, even when its rank stays fixed.
Use compound, receptor pair, angle and structure index together.
Donor and structure indices start at zero. Ranks start at one.
`each_five` and `same_five` give structure indices in inspection order.
`unavailable` means no crystal reference for this compound in the study.
The [rotation record](../receptor_ensemble_screening.md#donor-identity-results-and-replay--2026-12-26)
defines both orders and regenerates this table from the shared inputs.

## Secondary receptor acceptance — 2026-12-26

The [changed positions](secondary_acceptance_moves_20261226.csv) list
only poses whose rank changes in at least one of the three orders.
Use panel, compound and zero-based structure index together. Ranks
start at one. The [comparison record](../receptor_ensemble_screening.md#secondary-acceptance-results-and-replay--2026-12-26)
defines contact classes and reproduces this projection from the
shared archive.

## Carbonyl acceptor source receiving — 2026-11-05

[Receipt](carbonyl_acceptor_receiving_20261105_summary.json) links untouched main
scientific results and original source/log/supplemental archives. 12 models,
72 primary/24 recovery calls complete; 37 selected controls pass. Initial unit-map
API adapter failures stop before directions/models/poses and remain recorded.
The plan/protocol/scientific settings and prior #89–#92 evidence stay unchanged.
Source/native/helper/test/input/metadata identities, custody, physical-policy/
repeated-frame agreement, native recovery and actual provider/model credit pass.
The [case](../../docs/content/validation/carbonyl_acceptor_receiving.md) distinguishes
separate lobe hypotheses, unsupported/undefined/no-score outcomes and one-aldehyde
analytical limits. Public profile work is #94; no production/provider/release,
biological/energetic/electronic/installed/public qualification follows.

## Carbonyl acceptor receiving declaration — 2026-11-05

[Receipt](carbonyl_acceptor_plan_20261105_summary.json) retains exact provider
source/doc/API/model/test identities, the issue-handoff observation, frozen inputs/
protocol/matrix, eight passing offline guards and stable before/after identities.
**Zero new molecular direction/model/pose evaluations**; no provider-test rerun
or new scientific credit. The planned 12 models/72 primary/24 recovery calls
remain prospective until #93 executes. Experimental source admission does not
qualify a public/default profile, package, energetic or biological model.

## Native TYR dual-donor study — 2026-11-05

[Receipt](tyr_cardinality_20261105_summary.json) links untouched scientific output
and source/log/guard archives: 12 cells, 20 models, 100 primary/24 recovery calls,
original all-TYR eligibility, frozen protocol/matrix, source/native/metadata
identities, custody and actual input/method credit. Initial oracle type/orientation
failures remain; unchanged-output reanalysis passes ten controls, and two unchanged
optional simulations already pass initially. The existing overlapping-site guard
passes separately. All four identity phases are stable. The
[case](../../docs/content/validation/tyr_cardinality.md) explains separated native
N/O targets and one-protein analytical limits; no biological/affinity/performance
or installed/public/platform claim follows. No production/provider change.

## Measured receptor contribution — 2026-11-05

[Receipt](receptor_contribution_20261105_summary.json) links the original complete
scientific result gzip separately from the original source/log/guard archive.
342 models, 1,710 primary/108 recovery evaluations and 30 unscored slots match the
frozen plan. Independent geometry/clash/fit/unit/custody/native/actual-credit
checks pass; exact original failures and corrected physical-distance guard remain.
Saved-output reanalysis is bound to unchanged driver/plan/results; it is not a
second molecular measurement. Two optional-provider simulations retain their own
outputs. [The case](../../docs/content/validation/receptor_contribution.md)
delimits one prepared protein/PHE analytical controls; no biological, affinity,
physical-radius, performance or platform/public qualification follows.

## Receptor contribution prespecification — 2026-11-05

[Receipt/full eligibility evidence](receptor_contribution_plan_20261105_summary.json)
retains the frozen source-order rule, actual public MolSysMT audit of seven PHE
regions, deterministic 337/367/404 selection, full source custody, reached input/
operation credit and stable producer identities. All initial collector/setup
attempts remain; no hypothesis or pose is evaluated. Eight offline plan guards
protect [the protocol](../receptor_contribution_protocol.md) and prospective
60-cell matrix. **342 models/1,710 evaluations are planned, not measured.**
Actual execution is #90; #89 closes only prespecification. One prepared protein/
PHE chemistry provides no independent biological cohort or efficacy claim.

## Generated receptor exclusions — 2026-11-05

[Receipt/full evidence](receptor_generation_exclusions_20261105_summary.json):
217 selected controls pass, including 61 new guards, two unit policies, strict
inside/equality/outside and original-coordinate prepared 0/42 clash-pair oracles.
Five recipe blocks and a separate captured two-model replay preserve source
coordinates/history/observations, native recovery and actual input/operation
credit. The quota-aborted broader attempt remains explicit and unqualified.
[Contract](../receptor_generation_exclusions.md) and
[case](../../docs/content/validation/prepared_receptor_workflow.md#generated-receptor-exclusions)
retain context-authentication, explicit-radius and biological/delivery limits.
No provider source, dependency floor/pin, published artifact or molecular routine
changes. Borrowed environments remain unchanged; owned task storage is relocated
to ignored build/ after complete hash verification to recover shared /tmp quota.

The [collection policy](../validation_collection.md) selected the existing
library documentation as the first publication view under #20 on 2026-10-07.
The [Validation and benchmarks section](../../docs/content/validation/index.md)
links original records here; the dated observations below retain their original
publication-status statements. No original evidence is moved or rewritten.
The prepared CCD EST/DES case is the first documented collection demonstrator.

## Nested facade constructor receiving — 2026-11-04

[Receipt](nested_facade_contracts_20261104_summary.json): 167 focused controls pass,
including 39 new admission/forwarding/subclass/bypass/cache cases. Exact overlays,
original skip probe and all attempts/three stable identities remain retained.
[Contract](../nested_facade_contracts.md) keeps #6 partial and scopes #78's fix.
Three intentional batch warnings remain; no provider/floor/scientific-method change.

## Pharmacophore.merge receiving — 2026-11-04

[Receipt](pharmacophore_merge_20261104_summary.json) retains original guards,
exact code/test overlays and qualified composition/curation/persistence scope.
[Compatibility contract](../pharmacophore_merge.md) records structured metadata,
independent site occurrences and frame/score behavior. Runtime molecular/provider
code is unchanged; installed/platform/predictive gates remain separate.

## Live-reference/native-copy receiving — 2026-11-04

[Receipt](live_reference_ownership_20261104_summary.json): 199 source controls pass,
including ten new integration cases; exact sources, both attempts, NaN-comparison
probe/correction and legacy merge reproducer remain retained. [Contract](../live_reference_ownership.md)
records #60's bounded qualification and #77's separate finding. No production or
provider implementation changes; installed/public/platform/predictive gates remain.

## Native schema and writer receiving — 2026-11-04

[Receipt](native_schema_writing_20261104_summary.json) retains 265 passing focused
cases, all attempts, exact code/test bytes and stable runtime identities. The
[native contract](../native_schema.md) separates schema/version, tagged versus
legacy admission and writer preparation versus OS failure guarantees. SDF payload/
container unchanged; provider migration #74 / MolSysMT #215 remains pending.

## Native persistence reader validation — 2026-11-04

[Receipt](native_persistence_validation_20261104_summary.json): 207 focused checks
pass; all attempts, source/test bytes and final stable runtime identities remain.
[Ownership/field matrix](../persistence_fidelity.md) distinguishes #75's repair
from #74's pending SDF container migration to MolSysMT #215. No provider code,
molecular codec or clean installed/all-platform/predictive qualification is added.

## Scoped model dispatch receiving — 2026-11-04

[Receipt](../evidence/model_dispatch_contract_20261104_summary.json): 290 focused controls pass with public ArgDigest
0.17.0; all six before/after source/native/metadata comparisons remain stable.
The method domain derives PHMT keyword names from endpoint signatures. Scoped
aliases refuse ambiguous source names; explicit skip controls and narrower native
checks remain. Eight legacy warning guards now enforce early refusal. Source-only
receiving; no dependency/public/installed or scientific-definition promotion.
#6 remains partial. See the [capability map](../capability_inventory.md) and
checkpoint for nested-facade/persistence follow-up. All attempts are retained.

## Loader boundary follow-up — 2026-11-04

#73 is fixed; [77 focused checks](../evidence/native_loader_dispatch_20261104_summary.json) pass. Reader-owned closed
signatures refuse extra pharmacophore options. Molecular options and original
exceptions remain MolSysMT-owned. No additional domain/alias registry or dependency
change is needed for this facade. #6 remains partial; next review an actual
method-dependent dispatcher and publish the current capability inventory.
Earlier next-step statements below describe their original checkpoints.

## Native geometry contract receiving — 2026-11-04

The [summary](native_geometry_contract_receiving_20261104_summary.json) and original
archive retain #6's scoped Point/Sphere/SphereAndVector/Disk FunctionContracts,
public ArgDigest 0.17.0 file and exact source/test/metadata overlay on b0a8f7e.
Four owner guards fail original code while 40 behavior controls pass; the initial
incorrect wrapper-attribute guard and correction remain visible. Public and
normal development 85-control scopes pass. Final full-source run passes 1093
actual XML test items in 1401.42 s, zero failures/errors/skips. Raw receptor
warnings/XML and all five before/after source/native/metadata identities are kept.
No test aggregate discrepancy is silently repaired or substituted for actual items.

The raw JUnit aggregate says 1110 tests while its actual testcase elements and
receptor say 1093; the existing #71 counter discrepancy is preserved. Twenty-one
warnings in seven original groups remain visible. After that measured full run,
the new #73 queue entry required a one-line reporting-test issue inventory update;
its initial failure and three passing final reporting controls are separate
closeout evidence, not another full-suite run.

Metadata/recipe/generated ordinary environments and both CI source routes now
require/support ArgDigest >=0.17.0. Closed shape signatures require no invented
keyword domain or aliases; other callable configurations are unchanged. The exact
public Conda bytes are received by extraction under inherited controlled scientific
dependencies, not by a fresh clean installation. No all-minor/platform/hosted claim.
ArgDigest #46 retains optional-Beartype diagnostic ownership. Original probes also
confirm #73's silently ignored native JSON/YAML loader options; this is the next
separate correction. Molecular loading/operations remain delegated to MolSysMT.

Read `original_files[name].text` with each raw SHA-256 for runners, logs, XML,
snapshots, input files and the complete accepted overlay. `public_provider.base64`
retains the exact public artifact; verify its SHA-256 before extraction. The archive
is data and does not execute stored commands. Owners LMMV/dprada; temporary capsule
/tmp/phmt6-geometry-20261104-2f7oq6kg, review 2026-11-18. #6 remains partial and other gates retain their scopes.

## Support-library boundary review and diagnostic fix — 2026-11-04

The [summary](support_boundary_review_20261104_summary.json) and full original
archive preserve #6 review and #72 correction. Exact runtime/test overlays on
cbdee9a, five expected failing original guards and 44 passing final controls
(26 attribution, 18 contract; 17.87 s, zero failures/errors/skips) remain retained.
Ten warnings are intentional existing optional-tracking failures. Original/fixed
payloads prove that unexpected host diagnostic failure now remains visible while
science/session identity survives. Broken fallback output retains error evidence
without replacing a scientific exception. Full qualified/verification source/
native/input/metadata identities pass; old workspace discrepancies remain #82.

Three real conditional length/persistence form probes preserve application units.
Optional Beartype absence succeeds but retains misleading required-library errors,
handed to ArgDigest #46. Declarations/generated environments, eight environment and
22 distribution controls pass with the existing immutable SDK; missing-default-
SDK launches remain unqualified. Local GHR is 1.0.0 with a valid four-rule config,
not an inferred upgrade to guide-recommended 1.4.0. Strict isolated updated
cookbook rendering passes; both original Python blocks are unchanged and no new
recipe execution/full-site claim follows.

Parse original_files[name].text for complete patches, controls, payloads, logs,
events and optional-form probes, retained with raw SHA-256. #6 remains partial
for explicit ArgDigest function/domain/alias adoption and broader qualification.
No molecular/provider/prefix/dependency-floor/public-release or new full-suite
change; installed/public/platform/hosted and central states retain their own
owners. Molecular operations stay in MolSysMT. Earlier evidence keeps its scope.

## Bounded prepared ERalpha source/scientific review — 2026-11-04

The [summary](eralpha_acceptance_20261104_summary.json) and checksum-qualified
original archive accept #22's declared fragment at clean b2b9528. Seventeen fresh
controls pass (three input/audit, eight interface, six diagnostic), zero failures/
errors/skips, with four expected B-factor drops. The unchanged original CLI
independently prepares both profiles, preserving 1,995 observed heavy atoms plus
2,052 local H, twelve hydrophobic observations, evaluated-empty H-bond/pi-pi families
and original history/maps. Six observed and five ligand-reference sites retain
their distinct roles. Reference/displacement, independent direction/normal,
weight/exclusion and persistence/unit controls pass; actual credit is 5 items/25 uses host-off and 16/64 host-on.
Both profiles have the same current scientific hash, distinct from historical
measurements. Exact original H5MSM bytes remain in native_plain/native_tracked
sibling gzip identities; raw readers verify them without treating binary as JSON.

All three unchanged recipe blocks pass. Supplementary off/on diagnosis reuses the
same prepared recipe case and retains eight candidate triples, fixed H-bond
counts 0/6/2/0/1 and aromatic counts 0/0/1 (credit 5 items/11 uses host-off and 8/14 host-on). Original
source/cached observations and actual loaded source/native/helper/test/input/
runtime versions stay stable. Focused/driver full identity passes; example full
identity fails on four stale canonical distribution records, with its original
wrapper exit 1/snapshots/diagnostic preserved under workspace #82. No science
rerun or prefix repair is performed. Strict isolated original-page rendering
passes with two neighbor stubs. Initial temporary external-link staging and
missing-config renderer failures are retained; no scientific correction or
runtime/test/provider change/new full suite is claimed.

Parse original_files[name].text for complete driver_output.json and examples_result.json;
native binary outputs have separate raw-byte identities. Original October archives
are verified without overwriting/relabeling their measurements. #22 remains partial
for full-receptor/environment/biological gates, with MolSysMT #323/#350 open. General
molecular operations remain provider-owned; the rejected intersection arithmetic
stays only in an independent fixed-case test. Public/installed/platform/hosted,
workspace, biological endpoint and performance gates retain separate scopes.

## Optional attribution source/API review — 2026-11-04

The [new summary](attribution_acceptance_20261104_summary.json) and checksum-
qualified archive accept #19's source/API slice at clean 213df11. Thirty-nine
fresh controls pass (21 attribution, 18 contracts), zero failures/errors/skips;
ten warnings in five groups intentionally exercise optional tracking failures.
Off/on analytical workflows preserve science, sessions and molecular domains
(actual workflow credit 3 items/6 uses off, 12/39 on). Independent results retain
11 items/15 uses each with detached ownership. JSON/YAML, five saved-report
formats and a fresh no-engine/no-credit reader preserve original references.

Reached-branch controls distinguish mixed/single-class BEDROC, nonempty/empty
clique enumeration and ranked/empty neighborhood assignment. G3PS context names
its adapted stage and excluded stages; unimplemented design papers remain absent.
Real global registration failure under warnings-as-errors preserves the scientific
result, original exception and application session; catalog diagnostics remain
observed and capture honestly fails without a complete bibliography. Both original
examples pass; strict isolated reviewed-page rendering uses four neighbor stubs.
Full identities stay stable in four phases; all initial execution attempts pass.
Only explanatory cookbook prose changes; no runtime/test/provider change or new
full suite. Bounded primary/provider citation review links are retained.

Parse original_files[name].text for complete workflow_result.json, examples_result.json
and reader_child_result.json, retained once with raw SHA-256. The verified October
public-provider receipt remains historical. #19 stays partial/open for delivered
PHMT/all-minor public receiving; no public release, provider floor/extra or new
platform/hosted/clean closure is established. Ackredit owns reporting and MolSysMT
owns molecular operations. Prior evidence keeps its original scope.

## Observed interaction / placed-pose source/API acceptance — 2026-11-03

The [new summary](placed_pose_acceptance_20261103_summary.json) and checksum-
qualified archive accept #13 at clean 1eea04d. Ninety-nine fresh controls pass
(14 pose, eight retrospective, 44 metric, 18 contract, 15 observed donor geometry),
zero failures/errors/skips/warnings. Off/on real public MolSysMT observations,
participant grouping, source/frame mappings, direction, one-to-one/essential/
weight/exclusion constraints and explicit native facade pass. Full coverage does
not override an essential-site miss or steric veto; failed sources remain unscored.
Original retrospective classes 3/2, failures [0,4], evaluated [1,2,3], scores [1,1,0]
and analytical perfect ranking are retained. Six round trips per profile preserve
constraints/provenance/physical geometry and matched outcomes.

Actual capsule credit is 3 items/12 uses off and 12/43 on. A separate real-provider
explicit C-H role versus SMARTS mismatch returns a valid zero-coverage negative
(credit 4/5 off, 12/22 on); this is declared geometry, not conventional H-bond
evidence. Off/on science, original observations and molecular domains remain
unchanged. The unchanged example passes (11/23); strict isolated original-page
rendering uses six neighbor stubs. Full identities stay stable in four phases.
The supplementary oracle's initial recognition-key typo/log and corrected attempt
are retained; no runtime/test/provider change or new full suite is claimed.

Parse original_files[name].text for complete workflow_result.json, profile_result.json
and examples_result.json, retained once with raw SHA-256. Molecular work remains
MolSysMT-owned. #41's historical absence migration and installed/public/platform/
hosted/workspace gates remain separate. These are analytical/API controls, not
biological or performance qualification; historical evidence keeps its own scope.

## Reference-ligand source/API acceptance — 2026-11-03

The [new summary](reference_ligand_acceptance_20261103_summary.json) and checksum-
qualified archive accept #14 at clean a3cd1f5. Fifty-three fresh controls pass
(seven reference, 14 provider-route, 14 pose, 18 contract), without failures/errors/
skips/warnings. Off/on fixed analytical capsules extract 15 sites spanning all six
families; cached/direct/dispatcher construction agrees. Independent donor/ring/
charge geometry, essential unit-weight constraints, 1/0/0 reference/displaced/absent
scores, reversed-H 14/15 nonmatch, charge-sign rejection and visible partial-group/
unsupported/empty failures pass. Two round trips and six saved-query pose checks
per profile preserve provenance/constraints/physical units and source domains.

Off/on science agrees; actual credit is 3 items/6 uses host-off and 11/25 host-on.
The unchanged example passes (12 items/36 uses); strict isolated original-page
rendering uses four neighbor stubs. Full identities stay stable in all three
phases. Initial cross-unit dictionary equality and temporary-stub toctree failures
are retained; only the one-off physical oracle and temporary navigation change.
Parse original_files[name].text for complete workflow_result.json and examples_result.json,
retained once with raw SHA-256; phases and this summary are projections.

No library/test/input/provider/prefix/sibling change or new full suite is claimed.
All molecular work remains MolSysMT-owned; the historical #41 absence branch remains
bounded and partial for public/legacy receiving. These controls establish neither
biology nor performance nor clean installed/public/platform/hosted qualification.
Historical outputs and metadata findings keep their original scopes.

## Prepared rigid pose-search acceptance — 2026-11-03

The [new summary](rigid_search_acceptance_20261103_summary.json) and checksum-
qualified archive record #15 at clean 1e00aca. Sixty-eight fresh controls pass
(13 rigid, 26 seeded scoring, eight retrospective, 21 attribution); ten warnings
are deliberate optional/cross-provider attribution failures. Off/on capsules verify
proper recovery, independent proposals/MolSysMT alignment, admissible identity and
fitted unit-coverage maxima with retained incomplete enumeration, exclusion-vetoed
coverage one and unproven PHMT-E105-caused failures. Complete seed-only no-pose
negatives retain binary zero and fit None without fabricated assignments.

Analytical retrospective ranking keeps six original inputs, repeated/generator
identity and perfect known ranking. Limited work retains classes 3/3, failures
[1,3], evaluated indices [0,2,4,5] and scores [1,1,0,0]. JSON/YAML and like-unit-
policy source fingerprints remain unchanged; off/on science agrees with actual
credit 3 items/6 uses host-off and 13/50 host-on. Both documented examples pass (13 items/50 uses); strict isolated
original-page rendering uses three neighbor stubs. Full identities stay stable
in all three phases. An initial launcher exited for a wrong temporary basename
before imports/tests; it is retained separately, not qualified as a scientific run.
No library/test/input/provider/prefix/sibling change or new full suite is claimed.

Parse `original_files[name].text` for complete `workflow_result.json` and
`examples_result.json`, retained once with raw SHA-256; `phases` and the summary
are projections. Molecular operations remain MolSysMT-owned. These are declared
finite prepared-source/score/accounting controls, not continuous/global completeness,
minimum-RMSD optimization, biology, performance or clean installed/public/platform/
hosted qualification. All earlier evidence and metadata findings keep their scopes.

## Ranked-seed source/API acceptance — 2026-11-03

The [new summary](ranked_seed_acceptance_20261103_summary.json) and checksum-
qualified original archive record #28 at clean receiving 9731e05. Eighty-two fresh
controls pass (22 ranked, 60 geometry). Off/on capsules preserve the same 16-seed
family/eight accepted mappings and geometries for plain/ranked-all; selecting one
omits 15 and returns a completed empty result, missing the known four-feature
solution. Twelve pose checks/two round trips each pass with unchanged source
domains and matching science. Actual capture is 0 items/0 uses host-off and 14/77 host-on. Four original cookbook
blocks pass (14 items/70 uses); summary rereading adds no credit. The published prose-only
refinement correction matches strict isolated staged rendering with two neighbor
stubs and exactly unchanged Python blocks. The primary-source audit is retained.

The unchanged seven-case/two-strategy comparison runs after owned tests/docs:
14 sequential isolated workers, one warmup/three timed calls/separate attribution
each; all expectations/stability checks pass. Eight completed/five empty/one failed
PHMT-E107 record remain distinct. The timed ranked strategy explicitly selects one
seed; all-ranked coverage is checked separately. All 42 samples, whole-worker RSS,
provider/source/native/environment identities and actual reached-stage references
are preserved. Sources/native bytes agree across workers and all four phases.
Different output families and the actual miss prevent an equivalent-recall speed
claim or new default seed limit. No runtime/test/input/provider/prefix/sibling
change, new full suite, clean installed/public/platform or biological claim follows.

Parse the archive's `original_files[name].text` for complete `selection_result.json`,
`cookbook_result.json` and `benchmark.json`, each retained once with raw SHA-256.
The selection capsule retains representative first models, full reports and all
accepted seed geometries. `phases` and the summary are projections; all October and
earlier source/metadata evidence retains its original identity and scope.

## Modular rigid comparison acceptance — 2026-11-03

The [new summary](rigid_comparison_acceptance_20261103_summary.json) and checksum-
qualified original archive record #27 at clean receiving 50776a1. Twenty-three fresh
controls pass (13 objective/frozen-case, 10 modular). Off/on objective capsules use
MolSysMT RMSD over the same four pairs (.11 nm/zero matches versus .21865 nm/three),
retain the partial query rejection, nine pose checks and two round trips each.
Source domains stay unchanged and science agrees off/on, with credit 3 items/3 uses host-off and 12/47 host-on.
Three cookbook blocks pass (13 items/58 uses); summary rereading adds no credit; strict
isolated rendering uses two neighbor stubs. The initial script-only bibliography
comparison failure/diagnosis and complete unfiltered outputs remain preserved.

The unchanged original driver runs only after owned tests/builds finish: six
frozen cases/two families, 12 sequential isolated workers, one warmup/three measured
calls/separate attribution each. All expectations/stability checks pass, with five
completed/five completed-empty/two failed PHMT-E107 records. All 36 timing samples,
whole-worker high-water RSS, sources/inputs/environment and actual references are
retained. Worker source/native hashes agree with each other and the controller;
full identities stay stable in all four phases. Times/RSS are descriptive, not an
equivalent-workload speed ranking, incremental allocation or biological validation.
No library/test/input/provider/prefix/sibling change or new full suite is claimed.

Full original JSON outputs occur once in the archive's `original_files` as exact
UTF-8 `text` with raw SHA-256. Parse `benchmark.json`, `objective_result.json` and
`cookbook_result.json` for every sample, model, report, evaluation and citation.
`phases` and the summary are compact projections; original October evidence remains
unchanged with its original overlapping-load caveat. Public/installed/hosted and
workspace gates remain separate.

## Rigid-unaligned source/API acceptance — 2026-11-03

The [new summary](rigid_consensus_acceptance_20261103_summary.json) and checksum-
qualified original archive record #26 at clean receiving head 0bab03a. Ninety-five
fresh controls pass (25 rigid, 10 modular, 60 correspondence geometry). Five frozen
analytical cases under both methods and host-tracking modes retain proper recovery,
nonempty-unplaced support 2/3, six symmetric alternatives, reflection/empty completion
and failed fit budgets. Each profile has four completed, four completed-empty and
two failed records, 20 models, 112 passing pose checks and eight JSON/YAML round
trips. Molecular domains remain unchanged under like-unit-policy comparisons;
public MolSysMT placement replay passes while original displaced frames fail.
Actual capture is 3 items/6 uses host-off and 16/75 host-on. Both cookbook blocks pass
(16 items/68 uses); strict isolated rendering passes with four neighbor stubs.
Full loaded source/native/helper/test/input/metadata identity stays stable in all
three phases. The dated primary-source survey remains distinct from fresh limited
access checks, runtime credit and unimplemented external methods. No runtime/test/
input/provider change, new full suite, clean installed/public/platform, biology
or performance qualification is claimed. All historical evidence remains unchanged.

The complete workflow/cookbook outputs are retained once as exact UTF-8 text with
raw SHA-256 in the archive's `original_files`. Parse the `text` field of
`workflow_result.json` or `cookbook_result.json` for every original model, report,
evaluation and reference; `phases` and the summary are compact projections.

## Aligned-clique source/API acceptance — 2026-11-03

The [new summary](aligned_clique_acceptance_20261103_summary.json) and checksum-
qualified original archive record #24 at clean receiving head 17fb209. Sixty fresh
controls pass (25 clique, 17 aligned-consensus, 18 contracts/serialization), including
independent subset oracles, whole-package support, occurrence conflicts, typed
orientations, bounds and actual optional attribution/readers. Fresh off/on capsules
pass absent-first-ligand discovery, two overlapping alternatives, three jointly
supported two-site packages, complete-empty discovery and all three failed budgets.
Three models pass six JSON/YAML round trips and 29 pose evaluations per profile;
source domains and full identities remain unchanged. Science agrees off/on with
actual credit 3 items/6 uses off and 15/37 on. Three original cookbook blocks pass
(12/30 actual credit), as does strict isolated rendering with one link-target stub.
Initial script-only cross-policy byte-hash failures and the independent rounding
diagnostic remain preserved; final same-policy and default before/after comparisons
pass without library/test/input/tolerance/provider changes. All molecular operations
use MolSysMT. No new full-suite, clean installed/public/platform, biological or
performance qualification is claimed; original October and #32/#82 records retain
their identities and scopes.

## Aligned-reference source/API acceptance — 2026-11-03

The [new summary](aligned_reference_acceptance_20261103_summary.json) and
checksum-qualified archive record #21 at clean receiving head daae2d2. All 17
aligned-consensus controls are verified reuse of code 6a7537b's original 418-item
execution, with matching tracked trees/loaded sources/native/helpers/tests/inputs/
metadata and retained original receipt hash/XML. No new pytest is claimed.
Fresh prepared-input off/on capsules pass independent center/support/dispersion,
11 pose evaluations each, radius-independent support, complete rejected groups,
null-score construction/budget failures and JSON/YAML under changed unit policy.
Molecular domains remain unchanged. Two cookbook blocks and strict isolated
rendering pass (two neighbor stubs), with stable full identities and actual
credit. A missing NumPy import in the initial one-off capsule is preserved as
an incomplete attempt, corrected only in that script. No library/test/provider
change or clean installed/public/platform, biological/performance claim follows.

## Aromatic source/API acceptance — 2026-11-03

The [new summary](aromatic_acceptance_20261103_summary.json) and checksum-qualified
archive record #34 at clean receiving head ee257a1. Original code 6a7537b's
418-item source execution (46 aromatic cases) is verified for identical tracked
trees/loaded sources/native/helpers/tests/inputs/metadata, with original receipt
hash/XML retained. No fresh pytest is claimed. Fresh driver profiles each pass
14 case/profile combinations, 28 queries/84 evaluations across seven profiles;
strict compound-cation failure retains a null score and the explicit alternative
preserves its three observations/charges. Three cookbook blocks and strict isolated
rendering pass (one neighboring exclusion link-target stub). Source domains,
persistence, actual credit and all fresh phase identities remain unchanged.
Original October/#35 archives remain intact. This is source/API analytical
acceptance, not fresh full-suite, installed/public/platform, biological/energy or
performance qualification. No runtime/test/input/provider changes are needed.

## Observed donor-vector receiving — 2026-11-03

The [new summary](observed_donor_receiving_20261103_summary.json) and full archive
record code 6a7537b under #41: shared provider-vector validation, preserved observed
profile/pairs/frame, cached repeated pairs and detached donor geometry/route.
418 modern and 14 original-0.23.0-payload controls pass, with all physical and
metadata identities stable. Both composition and full CCD driver profiles retain
original scientific outcomes/input preservation and actual credit. Original raw
driver JSON is embedded as UTF-8 text with its byte identity; parse the relevant
`driver_original_outputs` text field to inspect it. Verified scratch gzip keeps
exact original bytes while avoiding redundant uncompressed files during quota
recovery. The payload's artifact SHA and 3,213 files match before/after tests.

The archive preserves original before-contract failures, fixture/parser mistakes,
incomplete quota attempts, normal editable refresh manifests and a precise own-
derivative retirement receipt. It does not reclassify those attempts as successes.
No source/log/config/scientific originals, frozen wheel, provider/native or shared
environment is removed. Modern source/payload receiving does not qualify clean
ordinary installed/public closure, platforms, biology or performance. #41's final
historical fallback retirement still needs supported public delivery/receiving.

## Ionic query source/API acceptance — 2026-11-03

The [new summary](ionic_acceptance_20261103_summary.json) and checksum-qualified
archive record #33 at clean source 16614ae7: 45 controls (24 ionic plus pose/
reference regressions), six queries/18 evaluations in each original tracking
profile, three cookbook blocks and strict isolated recipe rendering without
neighbor stubs. All physical/metadata identities are stable; prior #32 lookup
mismatches retain their original scope. Original expectations, source coordinates,
provider charge geometry, source/state/unit maps and actual attribution remain
intact. The receipt also freezes a separate #41 ownership finding: direct donor/H
coordinate subtraction in from_interactions' H-bond branch, to migrate next using
existing provider vectors. Original archives remain unchanged. Clean installed/
public/platform, biological and performance qualification remain separate.

## Exclusion construction source/API acceptance — 2026-11-03

The [new summary](exclusion_acceptance_20261103_summary.json) and checksum-qualified
archive record #32 at clean source 25d4107: 26 owning controls, both original
observed-driver profiles, three executed cookbook blocks and strict isolated
recipe rendering with two neighboring link-target stubs. Original source/ligand/
heavy pose, indices, 153 exclusions and all seven outcomes remain intact. Physical
identities and actual module versions are stable; distribution lookups switch to
older canonical records, so strict full/metadata equality stays false in every
phase. Exact differences and the transient pre-science sandbox startup failure
are retained. Original archives remain unchanged. Clean installed/public/platform,
biological, performance and full-site qualification remain separate.

## Prepared CCD source/API acceptance — 2026-11-03

The [new summary](prepared_ccd_acceptance_20261103_summary.json) and its
checksum-qualified full archive record #30's acceptance on clean source 54df39c:
23 owning tests, 12 driver comparisons replayed with host tracking off/on, four
cookbook blocks, strict isolated recipe rendering, original preparation/input
preservation and actual 21-item/99-use credit. All physical and metadata identities
are stable. Its notebook link target is a stub, not an actual notebook render.
Original October archives remain unchanged. This is source/API analytical evidence;
clean installed/public/platform, biological and performance gates remain separate.

## Documentation foundation — 2026-10-23

The [local source/render receipt](documentation_foundations_20261023.json) and
[native publication receipt](documentation_publication_20261023.json) record #4/#61:
correct identity and reader routes, strict complete Sphinx build, six checked
rendered/published pages and unchanged notebook code/outputs/metadata. The native
source and immutable gh-pages identities remain explicit. These are editorial,
navigation and deployment controls; no notebook, molecular calculation, new public
package or browser/biological acceptance is established by them.

## Conda 0.4.0 delivery — 2026-10-23

The [source/staging summary](conda_040_staging_20261023_summary.json) and
[installed/public summary](conda_040_delivery_20261023_summary.json) have separate
checksum-qualified gzip envelopes. They retain original source and workflow
identities, eleven source/control jobs, the one archive and digest, eight native
installed cells and support cleanup, same-byte promotion, public index and normal
receiving, tag/Release identity and MolSysSuite #131. Each cell passes 921 test
items; SDK call reports include unittest subtests. Warnings, the unrelated
Release-event staged-route failure, and corrected preparatory audit failures are
explicitly preserved. These are distribution controls, not new biological or
browser acceptance.

`validation_collection_review_py314.json` records the 2026-10-07 publication
review: 16 archive/CI controls, 23 integrated distribution/environment controls,
executed demonstration blocks, detached citation reading and original gzip
identities. The case pages rendered in strict isolated Sphinx. This is collection
and historical-result inspection evidence; its scientific driver was not rerun.

## Local rigid-consensus comparison evidence

Owned by [PharmacophoreMT #27](https://github.com/uibcdf/pharmacophoremt/issues/27).
The [measurement contract](../rigid_strategy_comparison.md) defines the six
analytical fragment controls and their finite-family guarantees. These files
retain one local measurement; they do not decide publication design under #20.

- `rigid_consensus_py314_summary.json` is the reviewable count/timing/environment
  projection, with full-evidence checksums and per-result scientific hashes.
- `rigid_consensus_py314.json.gz` is the full driver JSON, including hypothesis
  geometry, memory evidence, software/source/extension hashes and separately
  captured Ackredit references and usage. Gzip uses a fixed timestamp; its
  decompressed bytes are the original driver output.

The recorded run used Python 3.14.7 in `molsyssuite@uibcdf_3.14`, with the editable
PharmacophoreMT checkout and environment providers, without `PYTHONPATH` overrides.
All 12 case/strategy controls passed. Each used one warmup, three measured calls
and a separate attribution call. Both intentional fit-budget failures remain
failed calculations with PHMT-E107, despite passing their expected-failure guards.
All completed calls captured attribution. Source and extension hashes were
checked to be identical across workers. The local documentation build overlapped
the beginning of execution; small timing differences should not be ranked.

To reproduce from the source checkout and compatible providers:

```bash
python -m devtools.benchmark_rigid_consensus --repetitions 3 --warmups 1 --output /tmp/rigid-comparison.json
```

To verify and inspect the retained full evidence using the standard library:

```python
import gzip
import hashlib
import json
from pathlib import Path

directory = Path('devguide/evidence')
summary = json.loads((directory / 'rigid_consensus_py314_summary.json').read_text())
identity = summary['full_evidence']
compressed = (directory / identity['path']).read_bytes()
assert hashlib.sha256(compressed).hexdigest() == identity['compressed_sha256']
raw = gzip.decompress(compressed)
assert hashlib.sha256(raw).hexdigest() == identity['uncompressed_sha256']
report = json.loads(raw)
assert all(record['expectation_passed'] and record['scientific_outputs_stable']
           for record in report['records'])
```

Times cover `from_rigid_ligands()` only; imports, fixtures, warmups, summaries,
between-repeat garbage collection and citation capture are excluded. Memory is
whole-worker high-water RSS, including setup and warmups. No per-call allocation,
biological activity, distinct binding-mode count or universal winner is inferred.
Original producer versions are retained even when a working-tree revision differs
from a package's version string. Source hashes identify observed contents; these
files do not qualify public packages or complete native dependency closure.

## Ranked-seed comparison

Owned by [PharmacophoreMT #28](https://github.com/uibcdf/pharmacophoremt/issues/28).
The [ranked-seed contract and measured table](../ranked_seed_workflow.md) define
the independently versioned G3PS seed-stage adaptation and its selection limit.

- `ranked_seeds_py314_summary.json` retains counts, scientific status, samples,
  parameters, environment and full-evidence checksums for the new comparison.
- `ranked_seeds_py314.json.gz` retains the original complete driver output,
  including hypothesis geometry and actual Ackredit references and usage trees.
  Its decompressed SHA-256 is
  `904d6ae6464e4bb4bf2c0088330b083099f4174849e88f351060462c8aab5d46`.

All 14 controls passed with stable scientific outputs and identical worker
source/extension hashes, one warmup, three timed calls and separate citation
capture. Test and documentation runs finished before measurement. The ranked
strategy used n_seeds=1; it reduces fits and alternatives and misses the known
four-feature tetrahedron alignment. The baseline max_fits=1 case remains a
failed calculation; the ranked case completes its explicit one-seed selection.
Completed calls capture citations, crediting the adapted G3PS stage only where
reached. This neither implements nor measures full G3PS.

Reproduce using the command in the ranked-seed contract. The verification snippet
above also applies when its summary filename is replaced by
`ranked_seeds_py314_summary.json`. Original #27 files remain unchanged. Their
provider identities differ from this new run; historical timings do not isolate
a strategy or code performance change. The same timing, memory and scientific
scope caveats apply to both artifacts.

## Greedy refinement and angular policies

Owned by [PharmacophoreMT #29](https://github.com/uibcdf/pharmacophoremt/issues/29).
The [refinement contract](../rigid_refinement_workflow.md) defines public tools,
final/each_step policies, best accepted-state selection and measured controls.

- `rigid_refinement_py314_summary.json` contains the six case/policy outcomes,
  expectations, fit counts, seed termination/selection, scientific hashes, actual
  environment identity and full-evidence checksums.
- `rigid_refinement_py314.json.gz` retains the original complete comparison
  output, including every trial's geometry/matching evidence and actual Ackredit
  references and usage. Decompressed SHA-256:
  `bc27bbdaa4a080c6d134ff937bbbf8f433df115bbc629b9ea4484198fc01965a`.

All six controls passed with identical scientific traces between one uncredited
and one attributed call per case/policy. Source hashes were unchanged during
execution. This is a scientific count comparison, **not a runtime or memory
benchmark**; no timing measurements were taken. The geometric recovery case
favors final, the blocked-alternative case favors each_step, and both retain a
valid earlier checkpoint in the third case. Both policies remain available.

Python 3.14.7 used the editable checkout and installed providers without PYTHONPATH
overrides. Single-thread environment/provider options and observed Python-source
and loaded-extension hashes are recorded. Every completed comparison captured
the reached refinement DOI with paper section and actual policy, separately from
provider/assignment credit. These analytical fragments do not establish biological
performance or full G3PS. Earlier evidence files remain unchanged.

Reproduce the scientific comparison:

```bash
python -m devtools.compare_rigid_refinement --output /tmp/refinement-comparison.json
```

The verification snippet above applies using `rigid_refinement_py314_summary.json`
as the summary filename. Publication format remains independently tracked in #20.

## Expanded refinement runtime/memory benchmark

Also owned by [PharmacophoreMT #29](https://github.com/uibcdf/pharmacophoremt/issues/29).
The [measurement contract and results](../rigid_refinement_workflow.md#expanded-validation-and-measurement-contract)
define eleven workloads, both policies, supplied seeds and tolerance/size controls.

- `rigid_refinement_benchmark_py314_summary.json` retains scientific counts,
  all timing samples, scoped memory, seed outcomes, environment and checksums.
- `rigid_refinement_benchmark_py314.json.gz` retains the original complete driver
  output, expanded fixtures, every trial and separately captured actual citations.
  Its decompressed SHA-256 is
  `612a68e20bc353f0ab23496af85fed7651d93bb485b683f2071d0ce9ba4e900b`.

All 22 comparisons passed on Python 3.14.7 in the editable 3.14 environment without
PYTHONPATH overrides. Each fresh sequential worker performed one warmup, three
measured calls and one separate attributed call: 110 calls with stable complete
scientific report hashes within each comparison. Provider Python-source hashes
were unchanged within workers, Python-source/loaded MolSysMT-extension identities
agreed across workers, and fixture/driver/helper input hashes were unchanged
across execution. Every attributed call captured the actual policy's G3PS usage.
Tests and documentation builds finished before measurement.

Times cover only public refinement on prepared inventories. Memory is worker
lifetime peak RSS including imports, preparation and warmup; the citation call
is excluded. Peak RSS spans 523.1–527.1 MiB and does not identify incremental
allocation or a more memory-efficient policy. Seeds, tolerance choices, returned
alternatives and missed solutions accompany timings. These analytical fragments
do not establish biological performance, statistical superiority, complete native
dependency qualification or a universal policy ranking. The original three
archives remain unchanged; historical timings do not isolate code improvements.

Reproduce from the checkout and compatible providers:

```bash
python -m devtools.benchmark_rigid_refinement --repetitions 3 --warmups 1 --output /tmp/refinement-benchmark.json
```

The verification snippet above applies using
`rigid_refinement_benchmark_py314_summary.json`. The summary also records exact
compressed/uncompressed sizes and checksums. Publication design remains under #20.

## Prepared real chemical components

Owned by [PharmacophoreMT #30](https://github.com/uibcdf/pharmacophoremt/issues/30).
The [preparation and workflow contract](../prepared_ccd_validation.md) defines
untouched EST/DES source SDFs, public MolSysMT preparation, selected feature
families, self-motion/frame controls and three cross-ligand hypothesis definitions.
CCD ideal coordinates are reference data rather than experimental binding poses.

- `prepared_ccd_py314_summary.json` contains source/procedure identity,
  preparation observations, all 12 outcomes, scientific hashes, actual versions,
  source/loaded-extension identities, citation counts and full-evidence checksums.
- `prepared_ccd_py314.json.gz` retains the original driver output: complete raw
  and prepared chemical states, molecular/frame/search geometry, refinement and
  consensus reports, per-frame poses and whole-workflow Ackredit attribution.
  Its decompressed SHA-256 is
  `fa50f2f1591083b299f89343ac79c7de76be5f7341833428bf13b7eb036dbb52`.

All 12 controls passed with host tracking disabled/enabled on Python 3.14.7,
without PYTHONPATH overrides. Each was called once in each profile. Scientific
hashes exclude only attribution nodes: independently called public steps can
attach citation payloads to inventories. Full credited payloads remain in the
archive. Actual application-owned sessions capture both input datasets with
checksums, the CCD paper and executed preparation/software/seed/refinement/fitting
references. Source files, molecular input states and coordinates remain unchanged;
producer sources and fixture/driver/helper hashes were unchanged across execution.

This is a scientific count comparison, **not a runtime/memory benchmark**.
No timing or allocation measurements were taken. Prepared frames are two rigid
placements of one conformation, not a generated ensemble. Family/tolerance
choices change cross-ligand hypotheses and the observed alternatives; counts do
not establish activity, distinct binding modes or global optimality. The result
does not repair the experimental 1QKU preparation gate or qualify public packages.

Reproduce from the checkout and compatible providers:

```bash
python -m devtools.validate_prepared_ccd_ligands --output /tmp/prepared-ccd-validation.json
```

The verification snippet above applies using `prepared_ccd_py314_summary.json`.
All four earlier archives remain unchanged; publication design remains under #20.

## Observed EST template controls, Python 3.14.7

The [ERalpha integration contract](../eralpha_validation.md#observed-pose-template-integration--2026-10-03)
records the independently acquired observed ligand and frozen provider-curated
chemical template. The template has no coordinates; public MolSysMT application
preserves the 20-heavy-atom deposited pose. The explicit three-site hypothesis
uses acceptors and an aromatic ring. Stored H counts do not provide directional
donors; receptor and biological acceptance remain pending.

- `eralpha_template_py314_summary.json` records input/provider identities,
  observed chemistry, both tracking profiles, all geometric/persistence outcomes,
  actual citation counts and the full-evidence checksums.
- `eralpha_template_py314.json.gz` retains the original 2,867,344-byte output,
  including detached provider assessment/application reports, source and prepared
  chemical states, explicit-unit coordinates, all placed evaluations and actual
  whole-workflow attribution. Its decompressed SHA-256 is
  `da21115b170d05fbac23f5956c0b47f8829bfcd54b341c3e0708d02b052c1cbd`.

One workflow with host tracking disabled and one enabled passed. Scientific
payloads are identical after excluding attribution nodes; full original citation
payloads remain in the archive. The enabled application observed 14 bibliographic
items and 29 contextual uses, including the entry, CCD definition and curated
template as separate input datasets. No G3PS stage ran. Producer Python sources
and input hashes remained unchanged; actual package versions and loaded MolSysMT
extension hashes are recorded. Curation-software provenance is separate from
software executed by the native template-loading workflow.

H5MSM normalizes two component-text dtype declarations from object to string;
the exact fixture comparison permits those changes and retains both actual state
payloads. All chemical values, remaining schema fields, coordinates and query
metadata are preserved. This is geometric/preparation evidence, **not a timing
or memory benchmark**, donor-inclusive validation or a published-provider claim.
All five earlier compressed evidence archives were verified unchanged.

Reproduce from the checkout and compatible providers:

```bash
python -m devtools.validate_eralpha_template --output /tmp/observed-est-validation.json
```

Verify this archive's original bytes and completed controls:

```python
import gzip
import hashlib
import json
from pathlib import Path

directory = Path('devguide/evidence')
summary = json.loads((directory / 'eralpha_template_py314_summary.json').read_text())
identity = summary['evidence']
compressed = (directory / identity['file']).read_bytes()
assert hashlib.sha256(compressed).hexdigest() == identity['compressed_sha256']
raw = gzip.decompress(compressed)
assert hashlib.sha256(raw).hexdigest() == identity['uncompressed_sha256']
assert json.loads(raw)['valid']
```

Publication design remains under #20.

## Observed EST fixed-state hydrogens, Python 3.14.7

Owned by [PharmacophoreMT #22](https://github.com/uibcdf/pharmacophoremt/issues/22).
The [donor-inclusive contract](../eralpha_validation.md) specifies the independent
template stage, public MolSysMT fixed-state RDKit H placement and selected
donor/acceptor/aromatic hypothesis. H positions are generated local geometry on
the unchanged deposited heavy pose, without environment or energy refinement.

- `eralpha_hydrogens_py314_summary.json` records actual environment/source/input
  identities, counts, both tracking profiles, all placed/donor/rigid controls,
  citation counts and checksums for the full evidence.
- `eralpha_hydrogens_py314.json.gz` retains the original **7,215,117-byte** driver
  output: complete template/H reports, original/expanded/persisted chemical states,
  explicit-unit coordinates/bond lengths, donor/pose negatives, ranked proposals,
  both refinement traces and actual enclosing Ackredit captures. Its decompressed
  SHA-256 is `8c3c176c85f5f578ba6f7ccd850cf67c1ee3256417e898663e741c680c3e97e8`.

The two complete workflows, one per host-tracking profile, passed and have equal
scientific hashes excluding attribution nodes. The enabled capture contains
17 bibliographic items and 79 uses, including three input datasets, the provider's
actual RDKit/CIP references and G3PS stages executed by the rigid branch. Original
producer versions and full provider reports remain intact. The builder's legacy
session use entries omit roles/context; its native H report retains criterion/
software roles and the enclosing capture retains the workflow context. This is
reported in the provider's existing Ackredit integration theme rather than repaired
through a downstream credit adapter.

The expanded molecule has 44 atoms/47 bonds, 24 generated H and two actual indexed
donor pairs. Both angular policies recover all five selected features in three
fits. Spatial/angular/withheld-geometry negatives and native molecule/query
persistence pass. The B-factor domain is explicitly dropped on the expanded copy
with a provider diagnostic; original source annotations remain unchanged. No
experimental H annotation, optimized OH orientation, receptor interaction or
biological activity is inferred.

The shared seed-eligibility correction under #31 runs before either policy. An
earlier invalid co-located donor/acceptor seed produced different policy outcomes;
those are not evidence for a strategy ranking. The retained final run uses the
nondegenerate ranked seed. Six public numerical controls independently verify the
rejection of exactly co-located centers at shifted origins. The fixture motion
helper also preserves an existing box and absent source frame-ID domain.

Producer Python and input hashes stayed unchanged during execution. Actual
dependency versions and loaded MolSysMT extension hashes are retained. All six
earlier original archives were verified unchanged. This is preparation/geometric
evidence, **not a runtime or memory benchmark** or published-provider qualification.

Reproduce and verify the original bytes:

```bash
python -m devtools.validate_eralpha_hydrogens --output /tmp/observed-est-h.json
```

```python
import gzip
import hashlib
import json
from pathlib import Path

directory = Path('devguide/evidence')
summary = json.loads((directory / 'eralpha_hydrogens_py314_summary.json').read_text())
identity = summary['full_evidence']
compressed = (directory / identity['path']).read_bytes()
assert hashlib.sha256(compressed).hexdigest() == identity['compressed_sha256']
raw = gzip.decompress(compressed)
assert hashlib.sha256(raw).hexdigest() == identity['uncompressed_sha256']
assert json.loads(raw)['valid']
```

The [cookbook continuation](../../docs/content/cookbook/observed_est_hydrogens.md)
exposes the independently reusable stages and citation scopes. Publication design
remains under #20; receptor/biological acceptance remains open under #22.

## Observed receptor coverage on Python 3.14

Owned by [#22](https://github.com/uibcdf/pharmacophoremt/issues/22), this audit
consumes the public MolSysMT chemical/residue diagnostics. It prepares nothing
and measures no timing or memory. The retained source is the deposited 1QKU
asymmetric unit; receptor label chain A and ligand label chain D both have author
chain A. Other protein copies and water are outside the chosen receptor scope.

`eralpha_receptor_py314.json.gz` retains the original **15,967,787-byte** driver
JSON, including all 250-group receptor and three shell reports, chemical fields,
bond evidence/boundaries, reference limitations, real blocked detector attempts,
index/chain correspondence, source-preservation fingerprints and enclosing
Ackredit captures. Its uncompressed SHA-256 is
`dfc329348c4c67329984ea5360d58c3512fe45cdc8f86a757c73d301a4fcda07`.
`eralpha_receptor_py314_summary.json` retains file identities, actual producer/
dependency/extension identities and the compact outcome for both tracking profiles.

The receptor has 247 assessed and three heavy-incomplete groups, while 0.4/0.5/
0.6 nm shells have 12/19/23 groups without a reported heavy gap. Those spatial
scopes do not resolve charges, aromaticity, protonation, indexed H or declared
connectivity. Three actual detector/recognition calls remain blocked. This is
successful diagnostic consumption, not evaluated-empty interaction evidence,
receptor preparation, conformer qualification or biological validation.

The two reports have equal scientific payloads and preserve original source/input
identities. The enabled application capture contains one dataset item, the
observed entry; no successful template/H-generation/interaction method ran.
All seven earlier archives remain independent original evidence.

```bash
python -m devtools.audit_eralpha_receptor --output /tmp/receptor-audit.json
```

Verify the retained original bytes without rerunning molecular calculations:

```python
import gzip
import hashlib
import json
from pathlib import Path

directory = Path('devguide/evidence')
summary = json.loads((directory / 'eralpha_receptor_py314_summary.json').read_text())
identity = summary['full_evidence']
compressed = (directory / identity['path']).read_bytes()
assert hashlib.sha256(compressed).hexdigest() == identity['compressed_sha256']
raw = gzip.decompress(compressed)
assert hashlib.sha256(raw).hexdigest() == identity['uncompressed_sha256']
report = json.loads(raw)
assert report['tracking_independent_science']
assert report['producer_sources_unchanged'] and report['input_files_unchanged']
```

The [cookbook](../../docs/content/cookbook/observed_receptor_coverage.md) exposes
public stages. Receptor preparation feedback belongs in the existing MolSysMT
#298 theme; diagnostic delivery under #217/#218 remains resolved.

## Observed receptor exclusion geometry on Python 3.14

Owned by [#32](https://github.com/uibcdf/pharmacophoremt/issues/32), with observed
case acceptance still under [#22](https://github.com/uibcdf/pharmacophoremt/issues/22).
The [contract](../excluded_volume_workflow.md) keeps provider molecular geometry
separate from pharmacophoric exclusion construction and explicit radius choices.

`eralpha_exclusions_py314.json.gz` retains the original **11,837,557-byte**
driver JSON. It includes complete template/H reports, original prepared state/
coordinates, raw receptor readiness and cached geometry, construction reports,
composed query metadata, original/evaluated/persisted controls, coordinate/source
preservation and actual enclosing Ackredit captures. Its uncompressed SHA-256 is
`b927e5ef0f4c667602fc9cb941a76cfdc86fc786a81757313db2e981873b5902`.
`eralpha_exclusions_py314_summary.json` records file identities, actual producer/
dependency/loaded-extension identities, source/input hashes and compact outcomes.

Both host-tracking profiles pass with identical scientific payloads and unchanged
producers/inputs. The enabled capture has 15 items/39 uses, including the three
datasets and actually executed ligand preparation, recognition and assignment
references. Constructor-only capture credits construction software; original
cached inventory attribution remains retained without another molecular read.
No G3PS or successful receptor-interaction calculation is claimed or credited.

The raw 19-residue shell supplies 153 spheres. At radius 0.1 nm the reference
passes. A declared public translation superposes candidate O3 index 3 and receptor
OE2 source index 394, giving one exclusion veto with all five positive matches.
At 0.35 nm exclusion radius, the original reference gives 12 clashes. A broad
0.4 nm positive radius isolates exclusion effects. These are analytical controls
over a deposited heavy frame, not physical cutoff validation or biological
evidence. Native query persistence preserves the two outcomes and metadata;
original receptor/ligand data stay unchanged. The eight earlier archives remain
independent original evidence.

Reproduce and verify the retained bytes:

```bash
python -m devtools.validate_eralpha_exclusions --output /tmp/est-exclusions.json
```

```python
import gzip
import hashlib
import json
from pathlib import Path

directory = Path('devguide/evidence')
summary = json.loads((directory / 'eralpha_exclusions_py314_summary.json').read_text())
identity = summary['full_evidence']
compressed = (directory / identity['path']).read_bytes()
assert hashlib.sha256(compressed).hexdigest() == identity['compressed_sha256']
raw = gzip.decompress(compressed)
assert hashlib.sha256(raw).hexdigest() == identity['uncompressed_sha256']
assert json.loads(raw)['valid']
```

No timing/memory is measured. Receptor chemical preparation stays with MolSysMT
#298; publication design remains under #20. The
[cookbook](../../docs/content/cookbook/excluded_volumes.md) shows the public steps.

## Prepared analytical ionic workflows on Python 3.14

Owned by [#33](https://github.com/uibcdf/pharmacophoremt/issues/33), the
[contract](../ionic_interaction_workflow.md) extends native observed-complex
construction through shared public charge-feature tools. Fixtures declare
SMILES chemistry and analytical coordinates for Na/Cl, acetate with two sodium
ions and guanidinium/Cl. They are not observed complexes or biological benchmarks.

`ionic_interactions_py314.json.gz` retains the original **2,097,443-byte** JSON
from `devtools.validate_ionic_interactions`: input geometry, complete native
observations, queries, reference/displacement/round-trip pose controls and actual
application captures. It also retains original Python/software versions, producer
Python-source hashes, relevant source file hashes and loaded molecular extensions.
Its uncompressed SHA-256 is
`e5d39bfd99cbb34cf52accd25ed22211e28d7491abde52958775e5262a913118`.
`ionic_interactions_py314_summary.json` supplies file identities and compact
site/geometry/observation counts and outcomes without modifying original bytes.

Each host-tracking profile builds six selected queries and evaluates 18 poses:
all six references and six round trips match at fit one; all six displacements
are valid negatives at fit zero. Acetate's two contacts aggregate into one
negative site at the oxygen centroid; selecting the partner produces two
positive sites. Guanidinium uses its nitrogen centroid. Original source
coordinates and persisted query metadata remain unchanged. The driver checks
coordinate preservation; it does not certify every molecular source attribute.

Both profiles have identical scientific payloads and unchanged producer source
identities. The enabled capture has **9 items/18 uses**, including actual host/
provider software, NumPy/SciPy descriptions and the reached assignment method.
The provider contributes one item/one use when host tracking is off; turning
off PharmacophoreMT tracking does not disable MolSysMT's integration globally.
No ProLIF, G3PS or named ionic-criterion article is credited. Detector-origin
bibliography remains in observation parameters, separate from new construction
attribution. Existing provider session-role/context limitations remain provider
work under MolSysMT #27; the original result declarations retain their roles.

```bash
python -m devtools.validate_ionic_interactions --output /tmp/ionic-validation.json
```

Verify the saved bytes without scientific computation:

```python
import gzip
import hashlib
import json
from pathlib import Path

directory = Path('devguide/evidence')
summary = json.loads((directory / 'ionic_interactions_py314_summary.json').read_text())
identity = summary['full_evidence']
compressed = (directory / identity['path']).read_bytes()
assert hashlib.sha256(compressed).hexdigest() == identity['compressed_sha256']
raw = gzip.decompress(compressed)
assert hashlib.sha256(raw).hexdigest() == identity['uncompressed_sha256']
report = json.loads(raw)
assert report['tracking_independent_science'] and report['producer_sources_unchanged']
assert all(run['valid'] for run in report['runs'])
```

No timing/memory is measured. All nine earlier original archives remain intact.
The [cookbook](../../docs/content/cookbook/ionic_interactions.md) adds construction,
actual capture/persistence and independent public exclusion composition. Molecular
preparation, aromatic interaction construction, biological acceptance and public
dependency qualification remain separate gates for that ionic slice.

## Prepared analytical aromatic workflows on Python 3.14

Owned by [#34](https://github.com/uibcdf/pharmacophoremt/issues/34), with the
undefined-quantity provenance correction under
[#35](https://github.com/uibcdf/pharmacophoremt/issues/35). The
[contract](../aromatic_interaction_workflow.md) retains upstream criteria and
shared query geometry as separate declarations. No profile preference is inferred.

`aromatic_interactions_py314.json.gz` retains the original **12,159,012-byte**
JSON from `devtools.validate_aromatic_interactions`, compressed to **806,295 bytes**.
`aromatic_interactions_py314_summary.json` records both identities and compact
results. The raw SHA-256 is
`2e4c4742e18660bc82fbbfef9ac01a7f3b733cbb7b66134d6a64167e4cae6a4b`;
the compressed SHA-256 is
`93f793af10829052a662e1b0d72da9b939a2e922d31b50097ab6534a9cdad2c0`.
This eleventh archive preserves all ten earlier original artifacts.

The report contains seven actual native profiles across parallel/edge ring pairs
and atomic/compound cations: **14 case/profile combinations, 28 queries and
84 pose evaluations per tracking profile**. Both ligand roles are included.
All reference/round-trip positives have fit one; displacement negatives have
fit zero. Each tracking profile additionally retains the strict ProLIF compound
cation conversion failure with no fit value, followed by the explicit
containing-center policy. That alternative preserves three original singleton
observations and charges while constructing one shared positive center.

The full report preserves provider versions/source hashes, loaded molecular
extension hashes, source-file hashes, original criteria/references, observation
measurements with units, hypotheses and complete evaluation results. Source
fingerprints qualify only the declared atom identity, chemical state and
coordinates of these isolated prepared inputs, not absent receptor chains.
All fingerprints and producer sources remain unchanged. Native quantity columns
are detached with an explicitly labeled host evidence codec, not a native
`Interactions.from_dict()` interchange dictionary. Undefined intersection
distances retain NaN in supported sealed base64 quantity records, with units.

Host tracking off/on retains identical scientific projections. Actual capture
contains **6 items/11 uses** with host tracking off and **14 items/30 uses** with
tracking on; the provider itself may credit work independently of the host flag.
The native reference declarations include ProLIF, Mol* and MDTraj articles where
used. Reference implementation credit does not claim those packages executed;
the custom MolSysMT profiles do not borrow their articles. Loading persisted
models performs no new scientific work.

The [cookbook](../../docs/content/cookbook/aromatic_interactions.md) demonstrates
construction, independent orientation/displacement checks, actual attribution,
sealed readback and explicit guanidinium mapping. All three blocks execute on
Python 3.14.7; the isolated cookbook builds with nitpicky warnings-as-errors
using existing Python 3.13 documentation tooling. Reproduce the scientific
driver from a checkout with compatible editable providers:

```bash
python -m devtools.validate_aromatic_interactions --output aromatic_validation.json
```

These are analytical prepared controls. They establish no biological accuracy,
binding energy, universal fused-ring equivalence, runtime/memory ranking or
full-site/published-distribution qualification. Receptor preparation for the
deposited ERalpha complex remains with MolSysMT.

The complete local suite passes 444 tests in 436.36 s on Python 3.14.7 with
eight known warnings; the focused 97-test set passes in 59.37 s. Ruff, reporting
indexes, three offline reporting tests and whitespace checks also pass.

## Joint five-family composition on Python 3.14

Owned by [#36](https://github.com/uibcdf/pharmacophoremt/issues/36), the
[contract](../interaction_composition_workflow.md) and
[cookbook](../../docs/content/cookbook/interaction_composition.md) expose independent
named hypothesis composition and native analysis-collection conversion.

`interaction_composition_py314.json.gz` retains the original **4,681,077-byte**
JSON from `devtools.validate_interaction_composition`, compressed to **288,388 bytes**.
`interaction_composition_py314_summary.json` retains compact results and identities.
Raw SHA-256:
`1fd82b74fee093137ff3998e2f636043b4a3c695009ea25c3d33d49f8aac026b`;
compressed SHA-256:
`7df42c37649f21d2bb25e209a3ecd8f3e791094874e7dcdc56b3e4cb1957da5a`.
This twelfth original artifact preserves the eleven earlier archives.

The prepared fixture is a declared selection of disconnected controls, not a
chemical ligand or biological binding complex. Public MolSysMT independently
detects hydrophobic, H-bond, ionic, pi-pi and cation-pi families, an alternative
pi-pi profile and a covered-empty ionic result. Seven analyses retain 23
observations. Compatible charge/ring reuse emits nine unit-weight constraints
from eleven component constraints, preserving all labeled original observations.
Native relation/occurrence indices remain scoped to their original analysis.

Both tracking profiles retain **nine pose evaluations**: reference, modular reuse
and JSON round trip fit one; displacement fits zero; donor-H reversal fits 8/9
with an essential failure. Explicit `keep` retains eleven constraints and fits
9/11 with two missing essentials under one-to-one matching. Broad positives still
fit one at a controlled cation collision; the independently composed exclusion
adds a steric veto with positive fit unchanged. Those keep/reuse results describe
different hypothesis semantics, not a runtime or accuracy ranking.

The raw report retains full detector evidence with explicit measurement units,
component snapshots, constraint correspondence, site metadata, complete evaluation
results, exclusion provenance, versions, producer source hashes, loaded molecular
extension hashes and driver/helper hashes. Fingerprints qualify only the declared
atom identity, chemical state and coordinates; no receptor chain domain is present.
All producer/input fingerprints and round-trip metadata remain unchanged.
Detached quantity-column native evidence is labeled host evidence, not a native
`Interactions.from_dict()` dictionary. Undefined original measures retain sealed
quantity encoding without bare nonstandard JSON NaN.

Host tracking off/on preserves science. Captures contain **5 items/21 uses** off
and **13 items/50 uses** on; provider tracking may act independently of the host
flag. Actual detector references, including declared ProLIF and Mol* criteria,
are credited when reached. Cached composition preserves original bibliography
without repeating detector work or inventing a paper for composition. Reading
saved results preserves provenance without crediting another calculation.

Three cookbook blocks execute on Python 3.14.7; strict isolated cookbook Sphinx
rendering passes with existing Python 3.13 documentation tooling. Reproduce from
a compatible editable source checkout:

```bash
python -m devtools.validate_interaction_composition --output composition_validation.json
```

No biological acceptance, affinity, molecular preparation, common-frame alignment,
generic spatial clustering, runtime/memory measurement or published-dependency
qualification follows. Provider-owned receptor preparation remains a separate gate.

The corrected complete local suite passes 476 tests in 452.91 s on Python 3.14.7,
including all 32 composition controls, with eight known warnings. Ruff, generated
indexes, three offline reporting tests, whitespace checks and all twelve original
archive hashes pass. The editable `molsyssuite@uibcdf_3.14` installation is confirmed.

## Complete CCD components in designed interaction placements

Owned by [#37](https://github.com/uibcdf/pharmacophoremt/issues/37), the
[contract](../ccd_interaction_workflow.md) and
[cookbook](../../docs/content/cookbook/ccd_interactions.md) compose the existing
public molecular and pharmacophoric tools without a new product API.

`ccd_interactions_py314.json.gz` retains the original **37,398,455-byte** JSON
from `devtools.validate_ccd_interactions`, compressed to **2,340,246 bytes**.
`ccd_interactions_py314_summary.json` retains compact results and identities.
Raw SHA-256:
`7d6311c6c6ed1f6534267b8aeb7effec4ea89eb1c2b410a45100c93b45b64989`;
compressed SHA-256:
`ddcc0d9c1aff4d963ad083aa0a1a88550a3c000d168ad0d71c7a1c1588ee6def`.
This thirteenth original artifact preserves all twelve earlier archives.

Two frozen CCD sources, EST and DES, use two declared rigid-copy placements.
Public MolSysMT owns preparation, shared feature geometry, translation, merge,
component projection and actual detection. Both roles retain complete state,
hydrogens, atom identity, bonds, coordinates and local/global atom correspondence.
Six named analyses per case retain 230 observations across the four original
placements. Neutral ionic/cation-pi analyses are evaluated empty, not omitted.
Independent ProLIF/Mol* ring observations remain evidence for compatible shared
constraints; original relation/occurrence indices remain analysis-local.

There are eight primary role hypotheses per tracking profile: EST ring/donor
placements yield 10/11 sites and DES 16/18, in either role. Each profile retains
**48 pose evaluations** including reference, displacement, keep, JSON under
pm/fs/degrees, independent exclusions, fresh detection under known common-frame
rigid motion and donor-H negative/unchanged-acceptor controls. Positive references
fit one; displacement fits zero. Explicit keep fails additional essential ring
assignments under one-to-one semantics. DES ring-offset retains one exclusion
clash and a veto in both roles while positive fit remains one. Uniform .05 nm
exclusion spheres are a declared geometric policy, not physical atom radii.

The full report preserves preparation/source identities, complete states,
placement choices, component/site evidence, explicit-unit native measurements,
complete evaluation results, source fingerprints, producer/binary hashes and
driver/helper/input hashes. Detached observation dictionaries are labeled host
quantity-column evidence; undefined measures use sealed quantity encoding, not
bare JSON NaN or finite replacements. Fingerprints cover declared atom identity,
state and coordinates, not an absent receptor chain domain.

The live MolSysMT checkout changed during the initial runs, so those reports fail
the source-stability gate and are not the definitive archive. The retained run
uses a temporary package snapshot verified against the complete origin file
inventory before/after copying. Its manifest is retained in full evidence.
Origin HEAD is `7894435e748bc55254b6c3d2b63ae82c101e5774`, with dirty source;
snapshot Python SHA-256 is
`1e5254ebc5d35a93f25d1039a4f5b30adbd5c7a5c2882875dbab708cec107b4f`
(2,821 Python files, 3,184 non-cache files). Installed version metadata alone does
not identify the dirty source. The runtime path and loaded extension hashes
identify the snapshot; PharmacophoreMT remains the installed editable package in
`molsyssuite@uibcdf_3.14`. Sources are unchanged across the definitive driver.

Host tracking off/on preserves science and captures **9 items/28 uses** and
**17 items/57 uses** respectively. Actual consumed CCD data and reached detector
references are credited, with provider tracking independent of the host switch.
No citation is invented for fixture placement/composition. Saved readers and
cached composition preserve bibliography without repeating detection.

The 30 controls pass on the live checkout in 129.47 s and on the verified snapshot
in 137.39 s, using Python 3.14.7. Three cookbook blocks execute on 3.14 and strict
isolated Sphinx rendering passes with existing Python 3.13 tooling. Reproduce with
stable compatible providers:

```bash
python -m devtools.validate_ccd_interactions --output ccd_interactions.json
```

The optional `--provider-snapshot-record` validates imported path/source identity
and preserves a caller-supplied verified snapshot manifest. Its use in this archive
qualifies the recorded local snapshot, not a continuously changing live checkout.
No biological accuracy, affinity, pH selection, conformer energy, runtime/memory
ranking or published-distribution qualification follows. Actual ERalpha receptor
preparation remains with MolSysMT #298.

The full live-checkout run passes **506 tests in 634.91 s**, with the same eight
known warnings. The accompanying `ccd_interactions_py314_integration_audit.json`
explicitly reports a **failed source-stability gate**: MolSysMT changes from
2,820 Python files/source SHA `722c17be6e51624588141fd94ca0ff7977c42df0b9a57a8902cbed8cd323f3f2`
to 2,821/source SHA `83d64abce3f4fe09d816627a9d1df860fb0b606db8c7021602b44b178ed6954d`
during the run. It is not fixed-provider qualification. The actual 730-byte
receptor log is retained as `ccd_interactions_py314_integration.log`, SHA-256
`4af5ebf33aab11bbc6926042e777a5453e52d3d07f9e0a37237b970a2a2f8895`.
Audit JSON SHA-256:
`e41cb0de6aa16c6ca835e7a715c82a5a758b6d0b2c901ae186c585a962a0834c`.
The definitive frozen-provider driver and focused controls remain separately
qualified. Ruff, generated indexes, three offline reporting tests, whitespace
checks and all thirteen original compressed/raw evidence hashes pass.

## Cached pharmacophore curation verification (2026-10-04)

The fourteenth original artifact records execution of the three blocks in
`docs/content/cookbook/pharmacophore_curation.md`, under #38. It is a curation
verification artifact, not a new biological dataset or a timing benchmark.
`curation_py314_summary.json` links the complete
`curation_py314_cookbook_audit.json.gz`: 151,061 compressed bytes and 3,142,311
original bytes, compressed SHA-256
`4e751027aa43fce3dac4e18a39562ee16bbf0577be6a07684972c17704c88a7a`,
original SHA-256
`fb604890784bbd37581f43c30bf27968d7e5a80fd6de81e1cfab2cfaadcad18a`.

The original and edited nine-site native models retain complete source
observations, bibliography, original score, edit parameters and before/after
values. Seven complete evaluation results preserve distinct radius, weight,
essential and steric meanings: narrow/wide donor fit 0/1, required/optional fit
.9 with different status, weighted optional fit .75, zero-weight essential
rejection at fit one and an exclusion veto at fit one. Actual editing captures
two items/two uses; pure cached steps capture no uses. Saved JSON/YAML assertions
run under pm/fs/degrees standard units.

The recipe audit retains its exact executed runner and hash, recipe hash, producer
paths and Python-source hashes before/after, which remain equal. Verification
client hashes are explicitly labeled as recorded at retention. MolSysMT uses the
same independently verified package snapshot described in the CCD continuation;
the installed PharmacophoreMT remains editable in `molsyssuite@uibcdf_3.14`.
Current host source is 136 Python files, SHA-256
`d721018bd16f7b3ebe32200f07584d797496dc8b65438ee2271ff39748af506c`.
Ackredit's current source hash is recorded independently of the earlier CCD run.

The focused log retains 54 passing controls in 42.68 s, including 36 curation
guards and existing class/contracts on Python 3.14.7. The cookbook log retains
all three successful blocks and source stability. The strict isolated Sphinx log
uses existing Python 3.13 documentation tooling; its filename's py314 prefix
identifies the verification group, not the Sphinx interpreter. These original
logs remain alongside the compressed audit. Existing historical archives are
unchanged.

The full run passes **542 tests in 730.39 s**, with the same eight existing
warnings. `curation_py314_integration_audit.json` preserves its **failed source
stability gate**: Ackredit changes from Python source SHA
`2edfd47edf88bebff9296f6249797b56c91c84051cc0793edfd5949eada794cc`
to `8209da967e583501d23919bc76863dcbc2646d14f4f7fc690a08cf24f61c68bc`.
The host, MolSysMT snapshot and PyUnitWizard hashes remain equal. The accompanying
`curation_py314_integration.log` retains the passing test result and eight warnings.
This is not a qualification against four fixed sources. The cookbook's stable
recorded producer hashes remain independently valid. All fourteen original
compressed/raw archive hashes verify.

The 4,928-byte integration audit has SHA-256
`92f841819ece2f6bc462da84f86ba192d60a5a4c6e7b6418ffab1e87c9c7e4ed`;
the 750-byte original integration log has SHA-256
`6659903d63f254365b200551e47a6bc44ab17661bc7b87a8b529117b0b194ba5`.
Ruff, generated indexes, three offline reporting tests and whitespace checks pass.

## Source publication checkpoint (2026-10-06)

`publication_20261006.json` records current provider Git heads, selected file
hashes, source-test scope and three original targeted logs. The initial selection
passes 59 tests (including all 27 ERalpha controls) with ten curation setup errors
from the retired between query. After migrating to between_selections, the
affected interaction/composition/CCD/curation selection passes 164 tests in
231.78 s. The strengthened repeat-H guard and CI routes pass seven tests in
7.26 s. These selections overlap and are not a new full-suite or matrix claim.
The current logs supplement the fourteen unchanged original compressed archives.
Whole-workspace pip-check conflicts are separately handed to MolSysSuite #52.
Hosted exact-head evidence remains pending publication under #9/#23.

## Declared prepared ERα interface — 2026-10-07

Owned by [PharmacophoreMT #22](https://github.com/uibcdf/pharmacophoremt/issues/22).
The [maintained recipe](../../docs/content/cookbook/prepared_eralpha_interface.md)
and `tests/test_eralpha_interface.py` control a declared 304–550 receptor fragment
plus EST, three cached native analyses, an 11-site composed/curated hypothesis,
independent orientation/displacement/exclusion controls and saved readers.

- `eralpha_interface_py314_summary.json` records the two full runs, their common
  scientific hash, producer/native-extension/input hashes and archive identities.
- `eralpha_interface_py314.json.gz` decompresses to the original complete driver
  JSON, including observed/source maps, detector parameters, query lineage,
  evaluated-empty families, outcomes and separately captured references/uses.
- `eralpha_interface_prepared_py314.h5msm.gz` decompresses to the original tracked
  native artifact. Its full preparation history retains original operation domains,
  typed arrays and unknown numerical entries. It is compressed archival evidence;
  decompress to `.h5msm` before using the public MolSysMT reader.

Gzip timestamps are fixed at zero. Verify compressed and decompressed SHA-256
against the summary for both `full_evidence` and `native_evidence`. JSON reports
summarize aromatic normalization; its original integer/fractional orders are
preserved in the native history, with unknowns remaining unknown.

Seven focused tests, both executed cookbook blocks and isolated strict Sphinx
rendering pass with Python 3.14.7. The normal editable development environment has
the separately tracked pip-check conflicts under MolSysSuite #52. These artifacts
qualify the bounded analytical source workflow, not clean public installation,
complete receptor chemistry, environmental/biological acceptance or performance.

## Prepared ERα empty-family diagnosis — 2026-10-07

The [diagnostic contract](../eralpha_interaction_diagnostics.md) and
`tests/test_eralpha_interaction_diagnostics.py` distinguish recognized near
candidates from original geometric rejection. Six D–A-close H-bond triples
fail the angular gate. Independently checked PHE404/EST reference geometry
passes edge distance/angles but fails the 0.15 nm intersection criterion
(0.264394 nm). Fixed alternative cutoffs/profiles are separately labeled;
original cached observations and the 11-site query are not changed.

`eralpha_interaction_diagnostics_py314_summary.json` retains producer/input/native
extension hashes, six-guard verification, candidate maps, all fixed comparison
counts, application-capture counts and the archive-time Git-head snapshot.
`eralpha_interaction_diagnostics_py314.json.gz` decompresses to the original
24,197,411-byte driver JSON. Its compressed SHA-256 is
`66edbe76c43e89fe12296fe991377d9416fe4ea437c77ea510b4d81ba064c2b2`;
the original JSON SHA-256 is
`b5c5f7120fd442a493be92e58a1f7f55dd5913db00035a47add3123b42a17579`.
Gzip timestamp is zero. Both independent preparations and host attribution
settings pass with common scientific hash
`74bfb5d171409bb1eb2ec3b500664ad68a604bd0418b8387861810c63310bb33`.
Provider credits remain observable even with host attribution off; captures
contain 7 items/27 uses and 15 items/35 uses respectively.

Six focused guards pass in 106.07 s on editable Python 3.14.7, with two expected
B-factor-drop warnings. The guards include independent distance/angle/intersection
oracles and pm/fs/coulomb/radians quantity controls. The added cookbook Python
block executes on the recovered original native interface. Strict isolated
rendering, Ruff, report-index validation and three reporting tests pass. All
sixteen previously tracked compressed archives retain their exact Git identities.
Full hosted-matrix,
installed-distribution, environment-refinement, biological and performance
acceptance are separate. No earlier archive is replaced. Reproduce with:

```bash
python -m devtools.diagnose_eralpha_interface --output /tmp/eralpha-diagnosis.json
```

Exact rejected reference-pair geometry is independently checked in the fixed-case
guard, pending public MolSysMT diagnostics under #350. Environmental H refinement
is separately requested in provider #323; this driver implements neither tool.

## Ranking and retrospective review — 2026-10-07

`ranking_retrospective_review_py314.json` records the reviewed closure of
[PharmacophoreMT #12](https://github.com/uibcdf/pharmacophoremt/issues/12), with
source/guard/reference implementation checksums, actual original counterexample
results and verification scope. The original implementation was already published;
the closure strengthens its guards and archives the reviewed report.

The metric, retrospective and placed-pose selection passes 62 tests in 13.65 s
without warnings on normal editable Python 3.14.7. Independent RDKit references
cover AUC, BEDROC and EF for all small unbalanced rankings; analytical three-way
ties cover unbiased permutation-invariant treatment. Real native/legacy routes
protect failed-input exclusion, repeated positions, evaluated denominators and
accepted-hit status distinct from positive coverage. Empty/all-failed datasets
raise. The cookbook block executes; strict isolated rendering, Ruff and offline
reporting/index guards pass.

This is bounded source review, not a complete hosted matrix, clean public
installation or biological enrichment result. No molecular provider code is
changed; ERα environmental H refinement remains MolSysMT #323. Previously
retained evidence is preserved.


## Undefined observation quantity review — 2026-10-09

The bounded persistence correction in
[PharmacophoreMT #35](https://github.com/uibcdf/pharmacophoremt/issues/35) is
reviewed and resolved. The implementation was already published; this closure
strengthens actual saved-model guards and changes no runtime or provider code.
Four parallel native profiles persist through JSON and YAML under changed units;
sealed measures retain NaN, signed infinity and negative zero while finite
metadata retains its existing JSON representation. Molecular geometry remains
finite. The [maintained contract](../aromatic_interaction_workflow.md) and
[resolved report](../archive/nonfinite_observation_provenance.md) own these claims.

`nonfinite_provenance_review_py314_summary.json` links the original full driver
output `nonfinite_provenance_review_py314.json.gz`: 808,040 compressed bytes,
12,179,408 uncompressed bytes, fixed zero gzip timestamp. Compressed SHA-256 is
`18aa0032790013b62e098e4dcedd08833181a538a80cc1d53c9a9d70a005267e`;
uncompressed SHA-256 is
`c814413a2d9be90d7acf56773b3d0daafcae4ee29ab935129fe0263151fbda3c`.
The receipt records producer source hashes, Git heads, loaded molecular extension
identity, focused-test overlay and seven unchanged Python-source snapshots.
All seventeen earlier gzip archives retain their exact original bytes.

The fresh focused run passes 73 tests in 35.25 s on editable Python 3.14.7.
The existing driver passes both tracking settings, fourteen combinations and
both ligand roles per setting with unchanged scientific results; all three
cookbook blocks execute and strict isolated rendering passes. Full workflow
review, hosted/public installation, environmental H refinement, biological
validation and performance remain separate. Read the original bytes with:

```bash
python -m devtools.evidence_archive devguide/evidence/nonfinite_provenance_review_py314_summary.json
```


## Repeated fixed-state H review — 2026-10-09

The bounded consumer regression in
[PharmacophoreMT #39](https://github.com/uibcdf/pharmacophoremt/issues/39) is
reviewed and resolved. The [maintained contract](../eralpha_validation.md) and
[resolved report](../archive/repeated_hydrogen_history_is_not_chemical_mutation.md)
distinguish preserved chemical assignments from appended operation history.
The reinforced guard snapshots original coordinates before calling and checks
the original explicitly under both nm/ps and pm/fs.

`repeat_hydrogen_review_py314_summary.json` links the distinct actual audit output
`repeat_hydrogen_review_py314.json.gz`: 153,368 compressed bytes and 6,640,278
uncompressed bytes, with a zero gzip timestamp. Compressed SHA-256 is
`9b28c8b8e82ed74c1f80e52c12da172df4208ee4cafdd09408411821c30618c7`;
uncompressed SHA-256 is
`dbb7e149b85a2cb3801680260a342369af8ed03487b2d392bde15cbef76957f1`.
The original execution source/checksum, chemical payloads, coordinate snapshots,
histories, reports and actual application captures are retained. In both unit
policies the result retains 44 atoms, adds zero H, returns an independent object
and expands history from three to five records; the original is unchanged.
The capture for each repeated call contains three items and three uses.

The selected hydrogen/template/input-audit run passes 23 tests in 151.89 s;
the exclusion consumer passes four tests in 50.91 s on editable Python 3.14.7.
The six warnings are expected B-factor drops. All five original recipe blocks
execute and strict isolated rendering passes. Seven Python producer snapshots
and recorded inputs remain unchanged during the audit, and all eighteen earlier
gzip archives retain their exact Git bytes. This review changes no runtime or
provider code and makes no environmental, biological, energy, performance,
multi-state or public-package qualification claim. Verify original bytes with:

```bash
python -m devtools.evidence_archive devguide/evidence/repeat_hydrogen_review_py314_summary.json
```

## Explicit prepared-native screening facade — 2026-10-10

The [#45 review summary](native_virtual_screening_review_py314_summary.json)
links original compressed output, JUnit, driver, source/fixture hashes, provider
heads/versions, dirty overlays and installed binary inventory. It records 185
focused analytical/regression tests, executed prepared-conformer/facade and
retrospective recipes, strict scoped rendering of those two recipes/navigation
and independent administrative controls. One warning is a deliberately failed
optional Ackredit provider. All 23 previous gzip archives remain byte-identical.
Original incomplete diagnostics are retained and excluded from acceptance.
This qualifies the explicit prepared-native consumer and cache/accounting/export
contracts, not full-suite/hosted matrices, released artifacts, legacy numerical
equivalence, biological screening, provider-main capability or performance.
Molecular conformer generation/library export remain provider-owned needs.

## Molecular utility retirement — 2026-10-10

The [#46 review summary](molecular_utility_retirement_review_py314_summary.json)
links 249 focused native/import/codec regression tests, five executed native
recipe block sets, administrative/distribution controls and original retired
source/fixture/provider/binary identities. All 66 retained data/notebook files
and 24 prior gzip archives remain byte-identical. The
[completion receipt](molecular_utility_retirement_completion.json) retains full
wrapper output, including two unchanged-source ligand SDF 2D/3D warnings, and
post-archive reporting/cleanup. The independent directional SDF probe reproduces
open #47, not a passing SDF-fidelity test; its producer provenance was recorded
after execution. This is focused source/retirement evidence, not full-suite,
complete hosted/installed/public matrices, biology, performance or whole-component
resource review. Donor geometry delegation remains MolSysMT #375.


## Public cached-carbonyl generation — 2026-11-05

The [#94 summary](public_cached_carbonyl_20261105_summary.json) links original
full results, source overlays, commands, all failed/repaired phases and stable
before/after twelve-provider/native/helper/test/input identities. 295 unique
selected nodes have passing evidence across preserved scopes; final focused
114 includes a fresh unchanged 12-model/72-primary/24-recovery public replay.
Four unsupported/undefined queries remain unscored. Three cookbook blocks execute
with two models and one JSON recovery. Earlier scientific inputs/results retain
their exact bytes. This qualifies the explicit experimental cached source API,
with molecular operations remaining in MolSysMT, not broad chemistry, biology,
performance or supported installed/public delivery. No new tag/package is published.


## Proposed 0.5.0 source review and installed support — 2026-11-05

The [#95/#96 receipt](release_050_review_20261105_summary.json) binds the complete
0.4.0-to-3d26b28 source inventory (100 commits, 43 runtime Python files, nine
public signature changes), draft migration notes, unchanged runtime/version/
dependency inputs, before/after shared-staging guard and actual private helper
imports/126-node collection. Three missing helper specs initially fail; exactly
three helper/plan pairs fix the declaration while retaining original bytes.
All 57 staged inputs remain stable and temporary namespace/resources retire.
No scientific test bodies or molecular calculations run in this review.

The original archive retains commands, SDK identity, source/declaration/plan
hashes, probe/guard output, provider-source comments and administrative checks:
23 distribution, three reporting, 18 archive-reader controls, declared routes,
index, Ruff/format and whitespace. Strict isolated docs cover 61 linked source
pages and two assets, with execution off. Baseline hosted policy/Conda governance
pass, reporting passes and all eight science cells remain queued. A revised source
needs its own exact-head checks. No candidate freeze, version-plan change, build,
tag, upload, Release or public-delivery claim occurs; #82 and #9/#10/#23 retain
published-provider receiving and candidate gates. Further 0.x minors may include
0.10.0, 0.11.0 and beyond; 1.0 depends on readiness.

The final availability refresh observes ArgDigest 0.17.1's actual Release and
matching main-label/solver-index file/digest. The earlier review based on source-
delivery comments is preserved separately. No provider file is installed here;
PHMT #82 now receives the available corrected artifact rather than awaiting it.


## Native I/O ArgDigest receiving — 2026-11-05

The [#82 summary](native_io_argdigest_receiving_20261105_summary.json) links the
original public 0.17.1 artifact identity, 38 matching tracked Python files/one
generated version module, source/metadata overlays and every before/after
phase. 500 unique selected nodes pass: native/dispatch 287 and geometry/facade/
cache/attribution/chemical-domain 213. Original 0.17.0 reproduces ten model-source
guard failures; all 15 cases pass after receiving, as do the original 12 family/
five literal probes. Twelve declaration guards fail before activation; the four
initial alias-registry storage assumptions and refused stale manifest hashes
are preserved and corrected without scientific changes. Minimum/pins now select
0.17.1; original scientific inputs/archives and other providers remain intact.
This is source qualification with a verified public-file overlay, not a clean
solve, supported installed PHMT matrix, public closure or new scientific result.
