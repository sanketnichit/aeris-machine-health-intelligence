# Quantitative manuscript cross-check — 14 December 2026

Scope: review of the current manuscript against repository evidence at `8c087ff972aa2f979343958954551ac030e0ef80`. Reaggregated the registered MFPT scenario summaries, checked Paderborn condition/specimen summary counts, and recounted the retained DIRG CSV. No raw signals or historical experiments were rerun. This is a document/evidence consistency check, not independent peer review.

## Numerical checks

| Claim | Check |
|---|---|
| MFPT 40 scenarios per common bound | 40 / 40 / 40 |
| Correct damaged suggestions at 0%, 1%, 5% | 348 / 205 / 0 of 560 each |
| Accepted excluding metadata reference | 74 / 0 / 0 |
| Nonempty reference exclusions | 170 / 68 / 0 |
| Valid decompositions | 72 scenario-bound combinations; 1,224 contained repeated assessments |
| Paderborn nominal/stored-time | Equal registered aggregate outcomes: 6 correct, 0 wrong, 38 withheld damaged; 3 healthy false among 24 |
| Paderborn paired agreement | Registered 68/68; 9 identical accepted suggestions; 3 damaged specimens with a correct suggestion |
| DIRG original/residual flags | 71/102 and 69/102 damaged; both 8/17 healthy false |
| DIRG nominal/guard/direct/envelope | CSV reaggregation matches all six diagnostic rows; all three guards withhold every record |

Sources: [MFPT scenario summaries](../../research/evidence/mfpt_common_mode_summary.json), [Paderborn summaries](../../research/evidence/paderborn_conditional_summary.json), [DIRG decisions](../../research/dirg_closeout/decision_matrix.csv), [earlier verification](verification.json). The MFPT scenario aggregation matches the earlier verification JSON field for field. Paderborn agreement is read from the registered summary, not newly calculated from raw record pairs. MFPT record-level transitions and exact algebra verification remain supported by the earlier artifact audit. The matched synthetic comparator numbers remain linked to its earlier CI record, not independently rerun in this pass.

The manuscript's checked main numerical counts are consistent with these sources. This does not establish that every source statement, citation or experimental assumption is correct. Full-text verification, exact attribution, independent review and rights clarification are still open. Keep the draft as a retrospective methods case study, not a claim of calibrated superiority.
