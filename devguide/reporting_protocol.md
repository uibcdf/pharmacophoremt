# PharmacophoreMT reporting protocol

PharmacophoreMT implements the issue-backed lifecycle in
`uibcdf/molsyssuite`'s `devguide/reporting_protocol.md`. The suite protocol
defines identity, statuses, closure evidence and bounded exceptions.

Open an issue in the [internal Forgejo tracker](https://git.uibcdf.org/MolI/pharmacophoremt/issues)
before adding a queued report. Use its full canonical identity,
`https://git.uibcdf.org/MolI/pharmacophoremt/issues/<positive integer>`. Copy
`devguide/templates/report.md`, remove `severity` for a proposal, and put
the analysis and evidence in the report. The issue holds state and settled
facts. Suite-wide policy belongs in MolSysSuite.

Historical `uibcdf/pharmacophoremt#N` metadata and GitHub links remain valid
with their original meaning; never reinterpret a number against another host.
`blocked_by` and `supersedes` accept historical `owner/repository#N` or full
canonical `https://git.uibcdf.org/<owner>/<repository>/issues/N` identities.
See [issue mappings](ISSUE_TRACKING.md) and the canonical MolI-git guide for
routing. GitHub interaction remains paused. The local validator/index implements
this routing without modifying the synchronized common guide.

- `devguide/pending_bugs/` contains open defects;
- `devguide/pending_proposals/` contains open proposals;
- `devguide/archive/` permanently retains resolved, withdrawn and superseded
  reports.

The scientific plans and design notes elsewhere in `devguide/` remain outside
the queues until they describe independently closable, issue-backed themes.

To close a report, set its closed status and date, cite a relevant durable
`guard` or `normative` document, move it to the archive and regenerate the
indexes. Close the issue with the result, evidence and archive path. Preserve
the original text of archived claims; append a dated correction if needed.

The default guard is a pytest selector under `tests/` or `devtools/tests/`.
The offline validator verifies that the selected function, class method or
module contains a statically declared test. A reviewer must also confirm that
the selected assertion protects the reported mechanism. No arbitrary command
text is accepted in `guard`.

Run these offline checks after changing a report:

```bash
python devtools/devguide_index.py
python devtools/devguide_index.py --check
python -m unittest discover -s tests -p test_reporting_protocol.py
```

The independent governance CI job runs the index check and reporting tests
without installing scientific dependencies.
