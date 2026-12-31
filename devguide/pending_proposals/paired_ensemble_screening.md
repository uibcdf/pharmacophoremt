---
summary: Qualify equal-budget selection and two independent assay cohorts for ensemble screening.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/215
status: partial
opened: 2026-12-31
closed:
verification: measured
area: [science, receptor, validation]
guard: devtools/tests/scientific/test_ensemble_study.py
normative: devguide/flexible_receptor_plan.md
blocked_by: []
supersedes: []
---

# Can an ensemble recover additional binders at equal cost?

The [historical comparison](../evidence/receptor_ensemble_l99a_paired_result_20261201.json)
is development evidence. Rebuilding its analysis from the frozen
cohort, plan and decisions preserved the complete analysis digest.
[Review the controls](../../docs/content/cookbook/ensemble_decisions.ipynb).
At 96 evaluations per arm per compound the 19 candidates yield
83 static and 79 geometric matches. At a common 10% false-positive
rate the 15 negative labels allow 1.5 expected false positives.
Four binders give expected recovery fractions of zero and 0.1875.
The series interval includes zero. Copying static decisions gives
identical rates. This is an accounting control. Reject mismatched
budgets, repeated compounds, series overlap and single-class input.
Withhold a primary paired result on unresolved outcomes.

Keep [assay admission](qualify_receptor_screening_studies.md) and
[the second site](qualify_brd4_second_receptor_study.md) open.
Reserve fresh series, measure actual cost and precision, and
compare a single structure to new elastic ensembles. Temporal
selection must separately beat geometric and frequency baselines
and a shuffle under the [study rules](../flexible_receptor_plan.md#d-decide-whether-flexibility-helps-screening).
The FKBP12 trajectory yields no validated basins. [Run record](../ensemble_validation_sequence.md#measured-decisions).

## Precision check — 2026-12-31

For **independent positive pairs at fixed thresholds**, a net ten
percentage point advantage needs varying numbers of cases. At
20% discordance the exact conditional test has 54.4% power with
100 and 87.5% with 200 positive cases. At 40% discordance, 200
give 56.9% and 400 give 87.5%. The [offline calculation](../../docs/content/cookbook/fkbp_applications.ipynb)
checks a discrete grid of sizes. It does not estimate a minimum
for a series-based screen. Use the [original rules](../flexible_receptor_plan.md#d-decide-whether-flexibility-helps-screening)
and the [input controls](../archive/fkbp_transfer.md) when planning
a real experiment. Next choose discordance ranges from development
series and estimate precision including negatives, related series,
failures, time budgets and threshold selection. Reserve the second
site before evaluating outcomes.
