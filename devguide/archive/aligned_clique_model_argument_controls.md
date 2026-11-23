---
summary: Add explicit ArgDigest controls to aligned clique model construction.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/36
status: resolved
opened: 2026-11-23
closed: 2026-11-23
verification: measured
area: [modeling, consensus, api, arguments]
guard: tests/test_aligned_clique_model_argument_controls.py
normative: devguide/aligned_clique_consensus_workflow.md
blocked_by: []
supersedes: []
---

# Aligned clique model argument controls

This increment continues the [bounded modeling inventory](../consensus_argument_controls.md)
under historical `uibcdf/pharmacophoremt#6`. The public constructor declares
keyword-only `skip_digestion=False` and uses the closed, definition-owned
native-consensus ArgDigest contract. Only literal Python `True` bypasses ordinary
digestion. NumPy booleans go through digestion.

Both modes validate the collection of prepared records and unique ligand IDs,
feature family names, support, minimum sites, physical tolerances, emitted radius
and all three search limits before extraction. Attainable support and classical
families keep their existing constructor checks. A single valid ligand remains
supported with `min_support=1`. The shared validator defaults to two records
for its other consumers. Feature extraction and hypothesis discovery retain
independent admission. The model constructor preserves the existing scientific
body and delegates molecular selection, frame and chemical state to extraction.

## Verification on 2026-11-23

The [source receipt](../evidence/aligned_clique_model_argument_controls_20261123.json)
records **581 passing cases** in `MolI_dev@3.14`, including **40 new cases**. These
cover closed admission, both digestion modes, early refusal, one-ligand support,
independent child admission, explicit frame and physical outputs under a different
unit policy, and graph exhaustion. Existing clique, hypothesis, reference model,
facade and dispatcher cases also pass. AST comparison verifies that the scientific
body after admission and every other function in the aligned clique module match
the pre-change source.

The initial guard confirmed the missing explicit control. Two assertions in the
first implementation run treated detached radius metadata as a live quantity. The
reviewed guard decodes it through `QuantityRecord` and checks the same physical
radius. A later compatibility pass exposed the ArgDigest naming requirement for
a digester with context parameters. The final version names the value parameter
`ligands` and supplies the minimum explicitly only for this constructor. The local
receipt archive preserves the separate attempts and XML outputs.

These are scoped editable-source checks. The full source matrix, installed and
public artifacts, and later-head qualification remain open. `from_rigid_ligands`
is the next increment. Broader historical #6 adoption remains partial.
