# Explicit receptor contribution scientific controls

Run from the source checkout with the qualified scientific environment:

```bash
python -m pytest devtools/tests/scientific/test_receptor_contribution.py tests/test_receptor_contribution_plan.py --receptor=llm
```

This invokes the full frozen CLI study once. It is deliberately outside the
ordinary `testpaths = ['tests']` profile. Default tests verify the declaration
and compressed evidence; unchanged archived data do not qualify a new runtime.
Reexecute after the owning case/input/provider/scientific operations change.

For a read-only reanalysis, `PHMT_RECEPTOR_CONTRIBUTION_RESULT` may explicitly
identify an original result with its adjacent `.receipt.json`. The fixture
checks exact result, unchanged driver and frozen plan hashes before applying
the independent oracles. This is not molecular reexecution. The #90 receipt
retains the original source-bound use, failed attempts and exact commands.

## Native TYR dual-donor extension

```bash
python -m pytest devtools/tests/scientific/test_tyr_cardinality.py tests/test_tyr_cardinality_plan.py --receptor=llm
```

This executes the frozen #91 matrix once: 12 cells, 20 models, 100 primary
and 24 native-recovery evaluations. Two separate optional-provider simulations
each add 10 primary/two recovery calls. Default tests keep cheap plan/evidence
checks. For read-only reanalysis, `PHMT_TYR_CARDINALITY_RESULT` identifies the
original full JSON plus its adjacent `.receipt.json`; the fixture verifies
result/unchanged-driver/frozen-plan hashes before applying independent oracles.
Reanalysis does not execute molecular measurements. The
[case](../../../docs/content/validation/tyr_cardinality.md) distinguishes this
native separated-target control from overlapping-site one-to-one enforcement,
which retains its existing guard in `tests/test_pose_evaluation.py`.

## Carbonyl acceptor source receiving

Both carbonyl modules below execute a historical source experiment.
Before starting the large optional suite, check the four reviewed
MolSysMT files in the [provider declaration](../../../tests/data/carbonyl_acceptor_receiving/provider_review.json)
against the actual import.

```bash
python -c 'from phmt_test_support.carbonyl_acceptor_receiving import verify_provider; verify_provider()'
```

If a newer provider differs, retain the refusal. Use an isolated
copy of the reviewed source and its own native build to replay the
two carbonyl modules. The [local run record](../../../devguide/archive/fkbp_cores.md#historical-carbonyl-checks)
identifies the revision and commands. Other scientific studies
can still run against their declared providers. A historical replay
does not establish compatibility with the changed provider.

```bash
python -m pytest devtools/tests/scientific/test_carbonyl_acceptor_receiving.py tests/test_carbonyl_acceptor_plan.py --receptor=llm
```

The #93 selection runs the unchanged main CLI once (12 models, 72 primary and
24 recovery evaluations) plus two separate optional-attribution simulations
(each two models, 12 primary/four recovery calls). Receiving refusals operate on
the saved native payload without rerunning the molecular provider. Reexecute
when case/input/provider, receiving/projection/matching/persistence changes.
`PHMT_CARBONYL_RECEIVING_RESULT` selects read-only reanalysis of original JSON
with its adjacent `.receipt.json`; result/unchanged-driver/frozen-plan hashes
must agree. This is not molecular reexecution. Default tests retain cheap
declaration and compressed-evidence controls. See the
[case](../../../docs/content/validation/carbonyl_acceptor_receiving.md) for original
attempts, scientific limits and the separate public-profile proposal.

## Public cached-carbonyl generator replay

```bash
python -m pytest tests/test_cached_carbonyl_generation.py devtools/tests/scientific/test_public_carbonyl_generation.py tests/test_carbonyl_acceptor_plan.py --receptor=llm
```

This new explicit replay uses #93's unchanged original source/control declaration
through the public generator: 12 models,72 primary/24 recovery evaluations and
four unscored source queries. It reuses fixed original measured donor coordinates
through public MolSysMT construction and independent original-coordinate oracles;
it is regression, not an independent chemical cohort. Ordinary tests keep the
public cache/contract controls and cheap evidence guards. Reexecute on affected
source/provider/API changes; preserve the original result identity and limits.
