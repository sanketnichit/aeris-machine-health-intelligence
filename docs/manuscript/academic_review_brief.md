# AERIS academic review brief

Review snapshot: 30 November 2026. Undergraduate research software and a retrospective methods case study. Not a submitted or peer-reviewed paper. [Published software v0.2.0](https://doi.org/10.5281/zenodo.24533914); [current manuscript review draft](manuscript_v0.4_review.md).

## Research question

When rotational-speed indications share error, what can a diagnostic system actually establish about the reference, the stability of a fault suggestion, and the correctness of that suggestion?

The work derives an exact scalar feasible-reference set for two bounded indications and compares uncertainty-aware decision rules. It distinguishes conditional mathematical compatibility from physical measurement accuracy. The contribution is a reproducible case study, not a claim of a new general metrology principle.

## Key results and limitations

| Study | Finding |
|---|---|
| MFPT | On 17 reused recordings, 74 accepted suggestions excluding the metadata reference at zero common allowance become zero at 1%, while correct damaged suggestions decline from 348 to 205 of 560 repeated assessments. |
| Matched synthetic control | Both shared and marginal-total controls have zero unsupported accepted suggestions; the shared model rejects eight correct marginal suggestions under deliberate model violation. No superiority shown. |
| Paderborn | All 68 paired decisions agree, but only 6/44 damaged recordings receive correct suggestions and 3/24 healthy recordings receive false suggestions. |
| DIRG | On 119 records, original novelty detects 71/102 damaged and flags 8/17 healthy. Residual normalization detects 69/102 with the same eight false alarms. The envelope follow-up gives no correct fault suggestions. |

The datasets, tasks and uncertainty assumptions differ. Do not pool their counts. Repeated perturbations and recordings are not independent bearings. No calibrated physical validation or field reliability claim.

## What to review

- Exact scalar derivation and the matched marginal comparator.
- Numerical stability procedure, coverage and incorrect suggestions, including negative findings.
- Whether the bounded retrospective case study is sufficient for a manuscript, or which new calibrated experiment is necessary.
- Source attribution and redistribution terms before additional dissemination.

## Evidence and next step

[Decision matrix and provenance](../../research/dirg_closeout/README.md) | [Research consolidation](../research_consolidation_2026-11-30.md) | [Reviewer questions](review_handoff.md) | [Laboratory validation plan](../laboratory_validation_handoff.md).

A proposed pilot requires a qualified laboratory, independent reference speed, documented calibration and justified shared-error budgets. It is not funded, approved or executed. No appointment, permission or acceptance is claimed.
