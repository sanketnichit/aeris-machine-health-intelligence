# Manuscript v0.3: internal technical review

29 November 2026. This AI-assisted internal review is not independent peer review, new experimental replication, or author approval. Reviewed the working manuscript and reaggregated the registered MFPT common-mode and Paderborn conditional JSON summaries from main. Source blobs: manuscript `78e21ed335da805ade6cf52e77a0463ed53b767b`, MFPT `244657a91f59fce5a4b334490cb1ff66c43e2cdb`, Paderborn `abd21461d1250a8846e1f262dffe86c62380dc38`.

## Algebra

For positive t=R/P and q=S/P, the common error lies in three closed intervals. Pairwise overlap with [-C,C] gives the lower and upper bounds L and U in section 2. Overlap of the two channel intervals requires |q-1|/t <= A+B. With nonnegative bounds, A+C<1 and B+C<1, these conditions are necessary and sufficient because intervals on the real line have a common intersection when pairwise intersecting. If A+B=0, q=1 is necessary and the channel-overlap constraint adds no further restriction. The example with P=S=1530 and R=1500 is consistent with a +2% shared error, but the assumed total individual-plus-shared bound 1.5% excludes this reference. This verifies the algebra, not the floating-point guard or physical error bounds.

## Summary reaggregation

| Common bound | Correct fault suggestions | Wrong fault suggestions | Fault abstentions | Healthy false suggestions | Feasible sets excluding reference | Accepted excluding reference |
|---|---:|---:|---:|---:|---:|---:|
| 0% | 348 | 0 | 212 | 0 | 170 | 74 |
| 1% | 205 | 0 | 355 | 0 | 68 | 0 |
| 5% | 0 | 0 | 560 | 0 | 0 | 0 |

Each bound includes 40 scenarios and 680 repeated recording-scenario assessments (560 damaged and 120 healthy). Valid declared decompositions number 20, 24 and 28 respectively; all 1,224 corresponding comparisons contain the metadata reference. There are 170 conflicts at each bound. These are counts over the fixed retrospective grid, not independent observations or calibrated coverage estimates. At 5% retained fault error is undefined.

Paderborn: 68 paired decisions agree, including nine suggestions and 59 abstentions. Six of 44 damaged recordings have a correct suggestion, 38 abstain, and three of 24 healthy recordings have false suggestions, all from K003. Three of eleven damaged specimens receive at least one correct suggestion. Among all nine suggestions, three are false (3/9); the manuscript's zero wrong accepted damaged suggestions is conditional on damaged recordings and should not be mistaken for zero overall false suggestions. This is a descriptive fraction, not a field error rate.

## Priorities before submission

- Explicitly define nonnegative A, B and C and distinguish actual reference from nominal metadata throughout.
- Present the all-suggestion denominator alongside damage-only retained error and healthy false-suggestion fraction. Report joint acceptance and agreement separately; agreement dominated by abstentions is not strong transfer evidence.
- Retain the frozen threshold and label the recording breakdown exploratory. Do not tune on these results and then claim independent confirmation.
- Document an independent comparator protocol (point rule, no-common-error guard and a matched uncertainty-aware comparator), and justify scenario bounds independently of the observed outcomes. No new experiment is claimed.
- Verify the citation chain, establish the precise contribution relative to existing set-membership and selective-diagnosis methods, and seek expert review.
- Before a confirmatory physical study, freeze the sensor calibration method, specimen-disjoint cohort, thresholds, primary endpoints and treatment of abstention. No calibrated physical validation exists yet.
- Resolve the derived-evidence redistribution questions before further manuscript or archive release. See [evidence rights inventory](evidence_rights_inventory.md).

## Scope limits

No raw waveform data or complete record-level artifact was retrieved for this review. The paired identity transition counts, waveform differences, mathematical checker execution and spectral-guard numerical correctness were not independently verified here. No research evidence, manuscript, frozen protocol or historical release has been modified. The review does not establish novelty, operational safety, publication readiness or legal permission.


## Follow-up editorial instructions (30 November 2026)

The original review remains a historical snapshot. The [consolidation](research_consolidation_2026-11-30.md) records newly available post-release studies and scope decisions. Before drafting a submission version, add the matched marginal-total control and its negative result, explicitly state A,B,C>=0, and distinguish model incompatibility from actual sensor malfunction. The manuscript should not imply that a guard's conflict is an avoided wrong fault label. DIRG is a separate negative transfer study with unmeasured speed, not a test of the two-indication shared-error model. Use the direct/envelope outcomes only with their record denominators, abstentions and post-result development status. Keep the original v0.3 unchanged until author review and rights clarification; no paper has been submitted.
