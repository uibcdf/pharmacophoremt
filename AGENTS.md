# Repository agent guide

## Mandatory MolSysSuite instructions

Read and follow `MOLSYSSUITE_GUIDE.md` before working in this repository.

Within their stated scope, its common rules take precedence over this file
and any nested `AGENTS.md`. Local instructions may refine them; deviations
require the documented policy exception process.

The synchronized guide is owned by `uibcdf/molsyssuite`. It includes the
[reusable-tool ownership rules](MOLSYSSUITE_GUIDE.md#modular-reusable-tools)
and [working-instruction rules](MOLSYSSUITE_GUIDE.md#durable-working-instructions).
For work under `devguide/`, also read `devguide/AGENTS.md` and its local
reporting protocol. Keep repository-specific instructions below.

## External Tooling Guides (Required for Development)

These guides are required reading for anyone developing this library. They describe how
external tools must be used here.

- `GH_RUN_RECEPTOR_GUIDE.md` — Required guide for compact, truth-preserving inspection of
  GitHub Actions runs and the native-command fallback.
- `ACKREDIT_GUIDE.md` — Required guide for optional scientific attribution and citation
  reporting.
- `MOLSYSSUITE_GUIDE.md` — Required suite-governance guide; this synchronized copy must
  not be edited locally.

## Local reporting and policy caller

Use `devguide/reporting_protocol.md` for this repository's actual queue/archive
paths and `python devtools/devguide_index.py --check` for index checks. The local
reporting test command is `python -m unittest discover -s tests -p test_reporting_protocol.py`.
The frozen Python-policy caller remains `.github/workflows/molsyssuite-policy.yml`;
retain its reviewed pin and the separate current-guide/instruction audit.

## Shared workstation resources

This is a shared workstation. Keep heavy checks, builds and measurements serial;
leave processors and RAM available for other work. Default to one allowed logical
CPU, one numerical/backend thread and low CPU/I/O priority for heavy local tasks.
Check available memory and memory/swap pressure before starting; defer benchmarks
under pressure. Use standard OS resource limits where available and record the
actual limits and any inability to enforce them. Never stop or change unrelated
processes. These local execution defaults do not weaken required test/release
gates; keep unexecuted work and its recovery route explicit.

## Component qualification

Track this member's source qualification and public-delivery evidence in
`uibcdf/pharmacophoremt#23`. The common Python/support
requirements and actual component metadata retain their separate authority.

## Principal-maintainer delivery instructions

For this work directly supervised by Liliana, she explicitly authorizes commit
and push to this repository without opening a PR (2026-11-06). Preserve existing
work and use focused commits; do not introduce a PR approval round for that
authorized internal route.

Use the recognized `[skip ci]` marker on routine/small commits and batch pushes.
Run the local checks appropriate to the changed scope. Remote CI is reserved for
deliberate validation checkpoints and the existing recovery schedules; record
pending exact-head coverage under #9. This instruction does not turn local
checks into full source/installed/release evidence or waive their separate gates.

## Forgejo continuity and GitHub suspension

At Liliana's direction (2026-11-19), use Forgejo for this migrated repository's
internal development and delivery. Follow the canonical
[MolI-git operations guide](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/MOLI_GIT_GUIDE.md)
(local workspace copy `../MolI-git/MOLI_GIT_GUIDE.md`) and
`devguide/ISSUE_TRACKING.md`. Check the push URL before delivery; use
`fj -H git.uibcdf.org` for ordinary tracker work. New report identities use full
Forgejo URLs. Preserve original GitHub references and import mappings.
The GitHub account remains suspended: do not contact GitHub, including read-only
probes, remote CI, recovery posts or publishing, until explicit resumption.
Local checks do not discharge deferred GitHub or release gates.

Liliana's standing instruction (2026-12-27) covers
[cross-component feedback](MOLSYSSUITE_GUIDE.md#human-facing-issue-feedback)
from PharmacophoreMT work. Open or update issues in the owning internal
Forgejo repository for improvements to BindingMT, MolSysMT or other
components. Link the issue from the relevant local follow-up.

## Active development environment

Liliana selected the existing Conda environment `MolI_dev@3.14` on 2026-11-19.
Use its Python for development and checks; verify the actual interpreter and
editable import origin because execution shells may inherit the legacy prefix.
Do not reinstall or modify the paused legacy shared environment to follow this
selection. The environment name alone does not qualify dependency closure or
scientific/public delivery.

Liliana retired `molsyssuite@uibcdf_3.14` as a development environment on
2026-11-20 and accepted removal of its old PHMT editable target. The prefix
itself was left unchanged; the old project directory is now an empty terminal
placeholder. Use `MolI_dev@3.14`. Restore an owned historical source checkout
from recorded revisions only when needed; do not recreate the old workspace
or use its stale editable registration as the normal development route.

## Shared development artifacts

Keep files intended for Git in the checkout, including in-progress changes
destined for Forgejo `main` or a temporary branch. Version source, tests,
documentation, and fixtures that belong to the source tree in Git.

On Ixtlilton, use `/fast_data_2/MolI/pharmacophoremt/local_data/` as the
canonical location for retained development files outside Git, including
benchmark and test data, exact package artifacts, and run evidence. Use the
shared location directly and put new retained outputs in a distinct
group-readable run directory there. Record paths relative to the shared root
and their checksums in the owning development record. Follow the
[shared validation data workflow](devguide/validation_collection.md#shared-validation-data-on-ixtlilton).

Regenerable caches and disposable files may stay in the checkout while they
serve that clone. Prefer task-owned scratch for isolated environments, browser
profiles, and one-off build or test runs. At task closeout, verify the required
evidence and remove temporary resources after their last use. Record the path,
owner, and next review trigger for task resources kept between sessions.
Follow the [cleanup workflow](devguide/validation_collection.md#run-scratch-and-cleanup).

## Implementation increments and continuity

At Liliana's instruction (2026-11-07), update `devguide/` with every implementation
increment so it remains a reliable checkpoint. Keep `devguide/checkpoint.md`
current with what actually changed, its verification/evidence and limitations,
remaining work and the next concrete action. Link detailed owning contracts and
receipts instead of accumulating execution history in the checkpoint. Keep the
roadmap and owning workstream/report consistent with the implemented state and
the accepted mature-0.x plan; preserve earlier evidence and run identities.

When adding or extending a benchmark or scientific control, prefer preserving
the useful example in a runnable tutorial or cookbook recipe. Link the
evidence and tests through the [worked-example workflow](devguide/validation_collection.md#keep-worked-examples-with-the-evidence).

## MolSysViewer addon boundary

In MolSysViewer's Studio/Add-ons card, PharmacophoreMT owns its registered
panel body under Add-ons. Studio is the native MolSysViewer area. Name the
PharmacophoreMT panel explicitly in navigation, documentation and evidence.
Integrate through the public addon and Viewer APIs. Route changes to native
Studio or the shared card to MolSysViewer. See the [addon redesign plan](devguide/viewer_addon_redesign_plan.md#ownership-and-shared-operations).

## Molecular structure terminology

Use **structure** for a molecular system's general coordinate axis in UI
text, API descriptions, diagnostics and documentation. This includes
independent conformations, ensembles and the displayed structure in a viewer.
Use `structure_index` and `structure_indices` for positions and distinguish
them from structure IDs. Reserve **frame** for snapshots in molecular dynamics
trajectories and exact identifiers from external contracts. Use **coordinate
system** or **aligned coordinates** when discussing spatial alignment.
Preserve existing callable names, event names and serialized keys.
Follow the [MolSysMT data conventions](https://git.uibcdf.org/MolI/molsysmt/src/branch/main/AGENTS.md#data-conventions),
available locally in `../molsysmt/AGENTS.md`.

## Public and internal argument contracts

At Liliana's direction (2026-11-12), public callable APIs use ArgDigest and expose
an explicit `skip_digestion=False` parameter, normally keyword-only. Default calls
validate/digest arguments. Internal helpers may remain undecorated when their
inputs are already checked; internal calls to decorated operations may select
`skip_digestion=True` only when the caller has established that operation's
canonical input contract. Do not propagate bypass blindly between public tools.
Scientific invariants remain enforced at their owning boundary. Keep remaining
public-API adoption visible under #6; do not describe partial migration as complete.

## Registered integration guides

Read the registered consumer guides when working on their respective boundaries:

- `SMONITOR_GUIDE.md`
- `DEPDIGEST_GUIDE.md`
- `ARGDIGEST_GUIDE.md`
- `PYUNITWIZARD_GUIDE.md`
