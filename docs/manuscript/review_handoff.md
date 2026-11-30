# Manuscript v0.3: corrections and review notes

The exact archived MFPT artifact was reaggregated on 2026-11-27. The v0.2 paired interpretation was wrong: 74 reference-excluding acceptances at C=0 were not all withheld at C=1%. The paired outcomes are 45 accepted with containment restored, 21 withheld with containment restored, 8 withheld without containment. The total reference-excluding accepted count still falls from 74 to zero. Aggregate outcomes and figures remain unchanged. The checker now asserts the actual three-way split. The initial workflow also exposed a variable-name error, corrected without changing evidence.

Questions for independent review include the scalar derivation, the contribution relative to prior work, the use of repeated recordings and the interpretation of the stored timestamps. No new experiment, independent field validation or peer review is claimed. The paper remains a working draft. Use manuscript_v0.3.md rather than v0.2; v0.2 is retained as historical draft. No archived software tags changed.

## v0.4 review handoff — 30 November 2026

Use [v0.4](manuscript_v0.4_review.md) as the review draft; the v0.3 correction record above is historical. No additional experiments are requested on the already observed cohorts. Please review these questions in order:

1. Does the derivation correctly reduce three latent-error intervals to the shared-reference constraint under the explicit positivity assumptions? Check the zero-denominator and empty-set cases.
2. Does the numerical stability procedure conservatively handle spectral bin boundaries, conflicting evidence and computational-budget exhaustion? Distinguish exact algebra from implementation precision.
3. Is the matched marginal-total control appropriate? In the synthetic experiment both shared and marginal controls have zero unsupported accepted suggestions, while the shared control rejects eight correct marginal suggestions. Do not interpret that rejection as prevented wrong diagnosis.
4. Are the MFPT, Paderborn and DIRG counts and reference types reported with correct denominators, without treating repeated scenarios or records as independent specimens? The DIRG residual follow-up loses two detections and removes no false alarms.
5. Is a retrospective methodological case study a defensible contribution without a calibrated physical test? If not, identify the minimum new evidence necessary rather than propose tuning the same cohort.
6. Check the [bibliography audit](reference_audit_2026-11-30.md) and rights inventory before any separate dissemination. The draft is already visible on the public repository; no external reviewer is appointed and no permission or submission is inferred.

Return comments as (section, issue, evidence, proposed revision, severity). Distinguish required correctness fixes, missing evidence, editorial improvements and future research. The [laboratory handoff](../laboratory_validation_handoff.md) defines a separate feasibility discussion, not permission to run equipment.
