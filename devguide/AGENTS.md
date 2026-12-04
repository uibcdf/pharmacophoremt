# pharmacophoremt developer-guide instructions

Read `../AGENTS.md`, `reporting_protocol.md` and
[the common working-instruction policy](../MOLSYSSUITE_GUIDE.md#durable-working-instructions).
The common MolSysSuite layer required by the root `AGENTS.md` retains precedence;
this file refines only local rules within its directory.

For this repository's report lifecycle, use the actual paths and commands in
`reporting_protocol.md`. Regenerate local indexes with
`python devtools/devguide_index.py`, then verify them with `--check`.

## Scientific evidence collection

Follow [validation_collection.md](validation_collection.md) and
[templates/evidence_case.md](templates/evidence_case.md) for new case pages and
evidence publication. Link original inputs, executable code and measured outputs;
preserve old run identities when adding results or correcting claims.
For retained inputs and run evidence kept outside Git, record the path relative to
the [shared data root](validation_collection.md#shared-validation-data-on-ixtlilton)
and the input or manifest SHA-256. Preserve historical paths in old receipts.
