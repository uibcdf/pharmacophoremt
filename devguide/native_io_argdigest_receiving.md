# Native I/O receiving with published ArgDigest 0.17.1

Declared 2026-11-05 under #82/#6, owner LMMV/dprada. This is the bounded
activation contract, separate from the preserved failing 0.17.0 readiness study.

## Dispatcher argument control — 2026-11-29

`io.load(file_name, *, skip_digestion=False, **kwargs)` admits the boolean
through ArgDigest. A string path is required in both modes and nonstring paths
raise `PHMT-E109`. The delegating function contract accepts format options
because the file selects the reader at runtime. The selected reader or
MolSysMT admits the original option names and values, including an option
literally named `kwargs`. Parser, reader and provider exceptions retain their
original types and context.

The boolean belongs to the dispatcher. Previously it was passed as a reader
option, including through the molecular fallback. Calls that need MolSysMT's
own bypass can call `molsysmt.convert()` with canonical MolSysMT arguments.
The direct native JSON/YAML codecs continue to enforce their closed signatures.

On baseline `751cca7`, the new guards produced 17 failures for the missing
control, late invalid-value refusal and forwarding of both explicit booleans.
The new implementation passed all 157 dispatcher, native admission and
diagnostics cases. The broader selection passed 312 cases covering native and
molecular I/O, Pharmer interoperability, the prepared workflow and contracts.
It checked five pharmacophore routes and a real molecular conversion in both
modes. Ruff and the strict Sphinx HTML build passed.
The 157-case selection also passed with the archived public ArgDigest 0.17.1
Conda artifact verified against its published SHA-256 below. The test
interpreter imported that provider from the extracted package.

The checks used Linux/Python 3.14.10 in `MolI_dev@3.14`, with the worktree
confirmed as the source import, and the fixed ArgDigest `81f1c55`,
MolSysMT `be9aadc06` and SMonitor `39b93d4` checkouts. Tests used one
CPU, one numerical thread and a 3 GiB per-process address-space limit.
Receptor run `aa4c31997de3438ab7127470fd4648e5` and JUnit both record
312 passes. The public-provider run is `65a1c669a8e64197ab5ba403224eec14`.
Logs and import evidence are retained under
`build/phmt-io-dispatch.KR9TfM/`. Full source and installed validation
of the later candidate remain under [Forgejo #41](https://git.uibcdf.org/MolI/pharmacophoremt/issues/41).

## Provider and compatibility target

Receive the original public `argdigest-0.17.1-py_0.tar.bz2`, SHA-256
`5af09e12b0c3d344337f2a2d90ac8b5fcea5be8a8467694c41e3daac018c3899`,
source `c9c9ee623dab5331fdfa4227bd784dd38620e18b`. Verify the file before
extracting it into owned test storage. Borrowed prefixes and provider source
remain untouched. This focused public-file overlay is not a clean dependency
solve, a Conda installation or a supported installed-platform matrix.

The new model-source regression must fail on 0.17.0 and pass with the received
file. Ordinary/False calls refuse the literal unknown `kwargs` before endpoint
entry; explicit True bypass retains the original source and opaque option value.
No routing spy supplies molecular or chemical answers. Replay original generic
literal-keyword and exception-family probes before native I/O activation, then
preserve the legacy native path/parser/schema/unit/diagnostic/dispatch controls.

## Scoped public contracts

Decorate only native `io.phmt.load_json`, `load_yaml`, `to_json` and `to_yaml`
using SMonitor signals and definition-owned ArgDigest signature contracts.
Their signatures stay closed; unsupported keywords and every unsupported
`skip_digestion` value remain TypeError-compatible refusals before file/model
work. True bypass still reaches the closed Python callable, which refuses the
extra keyword. Do not add a public skip parameter or custom local binder.

Native TypeError catches remain valid. Ordinary/False unknown-keyword diagnostics
now carry ArgDigest's `ARG-ERR-CONTRACT-001`, replacing incidental Python message
text. PML/Pharmer readers retain their own Python refusal messages. This diagnostic
change must be explicit in tests and migration notes; do not translate provider
errors locally to retain their previous prose.

Disable generic argument-value digestion and normalization for these four
functions: path values remain opaque and reach Python open unchanged, retaining
str/Path/custom PathLike/bytes and direct owned descriptor behavior. Writers retain
their existing native model/export validation; readers retain schema, physical
quantity and shape validation. This is an explicit division of contract duties,
not a scientific bypass. Missing/duplicate arguments, original parsing/filesystem/
encoder/shape exceptions and application policy retain their behavior and cause.

Molecular loading remains delegated unchanged through `io.load` to MolSysMT;
no molecular format, option, inspection, preparation or parser is implemented here.
Native I/O adds no new scientific method or attribution credit.

## Adoption and qualification

After receiving, raise the runtime ArgDigest minimum to >=0.17.1 for the consumed
binding/catch-family correction; align recipe/ordinary environments and controlled
source pins with the exact published source. Keep all other provider/SDK pins,
scientific commands, supported matrix and release plan unchanged. Run declared
dependency/environment/resource/reporting checks and selected compatibility/
adversarial/native contract tests with before/after producer identities.
Preserve every initial failure, earlier scientific archive and receiving attempt.

Broader #6 migration, public closure/whole candidate #9/#10/#23 and molecular
SDF/H/pocket ownership retain their own gates. This does not freeze/tag/publish
0.5.0 or claim biological/performance validation.

## Receiving delivered — 2026-11-05

The declared correction and activation pass **500 unique selected controls**:
287 native/dispatch/schema/path/diagnostic controls and 213 geometry, nested
facade, cached-carbonyl, attribution and chemical-domain controls. The original
0.17.0 source guard has ten failures/five bypass passes; public 0.17.1 passes all
15 cases and the original 12 family/five literal-keyword probes. Twelve new
contract/code guards fail before activation. Initial activation passes 283/287;
four new guards incorrectly require an empty alias registry to be None. Repair
that guard assumption, retaining raw value/path checks; no runtime repair or
scientific setting change is needed. All completed phase identities are stable.

The verified archive has 38 Python files byte-identical to published source plus
one generated version module. The declared floor/recipe/ordinary environments
and two controlled ArgDigest source records now require 0.17.1. The common
generator initially rejects stale source-input hashes, correctly preventing a
write; review/update those two hashes and regenerate the three ordinary runtime
documents. No shared prefix, other provider pin or scientific command changes.

[Original receipt](evidence/native_io_argdigest_receiving_20261105_summary.json)
retains the actual artifact, commands, every attempt, full twelve-provider/native/
helper/test/input identities and unchanged earlier scientific archives. Existing
optional-attribution failures and missing-digester warnings remain visible with
their test scope. This is focused source qualification on Linux/Python 3.14,
not the whole library, all-platform installed matrix or complete public closure.

The published-source canonical guide is read separately (SHA-256
`ab2ecdad428f39ff2b9c00846df568f323e2eafe9e316c3f263417202a7be8ad`).
The registered local guide copy remains unedited; central distribution stays
with MolSysSuite #169/#164. Its newer nested exception-observation guarantee
depends on SMonitor >=0.22.1 and is not newly claimed by this receiving slice.
Broader #6 remains partial. Next #95 qualifies the public molecular/provider
closure before freezing 0.5.0 and obtaining exact source/installed/public gates.
