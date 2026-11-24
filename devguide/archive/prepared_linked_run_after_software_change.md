---
summary: Verify a guided and expert linked run after a change in the software binding.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/183
status: resolved
opened: 2026-11-23
closed: 2026-11-23
verification: measured
area: [screening, recovery, documentation, usability]
guard:
normative: docs/content/cookbook/recoverable_prepared_screening.md
blocked_by: []
supersedes: []
---

# Linked screening runs after a software change

The [cookbook](../../docs/content/cookbook/recoverable_prepared_screening.md#start-a-linked-run-after-a-software-change)
provides a worked path under [Forgejo #38](https://git.uibcdf.org/MolI/pharmacophoremt/issues/38).
Inspect the original saved run, verify the original query and manifest and
review the compatibility declarations. Rebuild the current plan and use a
fresh destination and run ID linked via `parent_run_id`. This recipe uses the
existing public writer, prepared-input and saved reader operations.

## Exercise on 2026-11-23

The original two-item store was retained from the pre-#142 baseline at source
`638472a`. It has one confirmed item and one pending item. Stored producer
digests match the archived tracked source and the original generated version
bytes. The current exercised source at `7476e1e` differs only in the companion
fingerprint. The old plan is refused by scientific admission. A current plan
with the same data is refused when it attempts to reopen the original binding.
The old exact bound store also refuses scientific resume before borrowing a
reader. A cold reader with scientific imports blocked reads the same progress
from Python and CLI.

The exact cookbook blocks create two fresh runs. Each confirms both declared
items and records the original parent ID. They produce identical full outcome
rows, with one attempt per new item. The original result, query, manifest and
database checksums remain intact. The setup also refuses a reused run ID,
changed query bytes, changed manifest bytes and changed producer declarations.
The [receipt](../evidence/prepared_linked_run_binding_20261123.json) records
selected regression checks, strict offline documentation, retained artifacts
and resource limits. This exercise uses synthetic prepared coordinates in one
editable environment. Scientific equivalence across releases and public
installation and platform qualification remain separate.
