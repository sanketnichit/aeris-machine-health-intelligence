# Bearing diagnosis manuscript

Source archive: [AERIS v0.2.0](https://doi.org/10.5281/zenodo.24533914), revision 5e6aba8f01f0a35347698c4c45661b09db7a92ca. MFPT [summary](https://github.com/sanketnichit/aeris-machine-health-intelligence/blob/5e6aba8f01f0a35347698c4c45661b09db7a92ca/research/evidence/mfpt_common_mode_summary.json), [protocol](https://github.com/sanketnichit/aeris-machine-health-intelligence/blob/5e6aba8f01f0a35347698c4c45661b09db7a92ca/research/MFPT_COMMON_MODE_PROTOCOL.md), [run](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/45613822665). Paderborn [findings](https://github.com/sanketnichit/aeris-machine-health-intelligence/blob/5e6aba8f01f0a35347698c4c45661b09db7a92ca/research/PADERBORN_CONDITIONAL_FINDINGS.md), [run](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/45619064703).

Reaggregated archived MFPT summary (40 scenarios per bound, 14 fault and 3 normal recordings reused per scenario):

| Bound | Fault assessments | Correct | Wrong | Fault abstentions | Normal false suggestions | Feasible without reference | Accepted without reference |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0% | 560 | 348 | 0 | 212 | 0 | 170 | 74 |
| 1% | 560 | 205 | 0 | 355 | 0 | 68 | 0 |
| 5% | 560 | 0 | 0 | 560 | 0 | 0 | 0 |

There are 17 distinct recordings, not 2,040 independent measurements. Perturbations are synthetic metadata errors on measured waveforms. The reference is the benchmark reference used for injection, not a certified tachometer. Accepted-without-reference is a failure of declared containment, not necessarily a wrong fault label. At zero coverage retained error is undefined. No general safety bound follows.

Paderborn is a distinct conditional transfer case: 17 specimens, 68 recordings, 44 damaged and 24 healthy; 6 correct, 0 wrong damaged suggestions, 38 damaged abstentions, 3 healthy false suggestions per timing hypothesis. Agreement 68/68, including 59 paired abstentions. 56 nonpilot recordings, 3 correct of 36 damaged, 33 damaged abstentions and 3/20 healthy false suggestions. All false suggestions on K003; 3/11 damaged specimens have any correct suggestion. No geometry visual review or clock calibration. The two time interpretations are paired, not independent sensor measurements, and do not test the common-mode model directly. They illustrate a related but distinct failure of decision agreement as evidence of validity.

## Current draft

The [v0.4 review draft](manuscript_v0.4_review.md) is the current working version, adding the matched-control comparison and completed DIRG development results. The preserved [v0.3 draft](manuscript_v0.3.md) distinguishes reference feasibility, decision agreement and diagnostic correctness. It includes a scalar shared-error derivation and a negative transfer case. It does not propose a general metrology theorem or a validated universal classifier.

The [mathematical audit](mathematical_audit.md), [record-level audit](record_level_audit.md) and [review notes](review_handoff.md) document the checks and corrections. The draft needs author review, a fuller literature comparison, independent expert feedback and a rights review before submission. Any new confirmatory experiment should use a separate protocol and independent evidence rather than tuning on the observed recordings.

Use the [v0.4 checklist](v0.4_review_checklist.md), [reference audit](reference_audit_2026-11-30.md), [reviewer handoff](review_handoff.md) and [laboratory review package](../laboratory_validation_handoff.md). v0.4 is a public repository review draft, not a submitted manuscript or a cleared publication. Rights clarification and independent review remain open.

For a compact review entry point, see the [academic review brief](academic_review_brief.md) and the [DIRG decision matrix](../../research/dirg_closeout/README.md).

The manuscript review package is part of the [closed retrospective snapshot](../project_closeout.md). Independent scientific review, full source-text review, rights clarification and author approval remain outstanding. Do not use the existence of this draft as evidence of publication acceptance.

[Quantitative manuscript cross-check (14 December)](quantitative_review_2026-12-14.md) and [proposed journal preparation decision](journal_preparation_2026-12-14.md) document the next steps without changing experimental evidence or submitting a paper.
