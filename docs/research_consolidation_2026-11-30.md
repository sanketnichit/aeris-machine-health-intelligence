# AERIS research consolidation — 30 November 2026

Working decision record for author and independent reviewer. This is not a publication, a registered protocol, a new release, or a field validation report. It consolidates existing research, including unsuccessful experiments, and defines the evidence needed for any stronger claim.

## 1. Claim-to-evidence map

| Question | Current evidence | Permissible conclusion | Missing evidence |
|---|---|---|---|
| Can two bounded indications constrain a shared-error reference? | [Exact scalar model and grid](matched_reference_comparison.md), 4,356 artificial cases | Under the declared assumptions, the shared feasible set is contained in the matched marginal set; strict tightening and conflict are possible | Independent mathematical review; physically justified bounds |
| Does this improve fault diagnosis? | [Matched synthetic comparison](matched_reference_comparison.md), 18 waveforms and 54 repeated cases | No demonstrated benefit over marginal-total control; eight correct marginal suggestions rejected under shared-model violation | Compatible unequal indications, real speed calibration, paired prospective outcomes |
| Does an uncertainty guard improve support under metadata perturbation? | [MFPT common-mode review](manuscript_review_2026-11-29.md), 17 observed recordings and 2,040 repeated assessments | At shared bound 1%, accepted suggestions excluding the metadata reference decline from 74 to zero compared with 0%; correct damaged suggestions decline from 348 to 205 of 560 per bound | True independent reference, justified bounds, matched control; not calibrated coverage |
| Does identical timing interpretation imply correct diagnosis? | [Paderborn conditional transfer](../research/PADERBORN_CONDITIONAL_FINDINGS.md), 68 paired records | Both interpretations agree, but six correct damaged suggestions of 44 and three healthy false suggestions of 24 show agreement is insufficient | Verified timing, geometry, independent physical population |
| Does nominal-speed fault-order analysis transfer to DIRG? | [Initial benchmark](../research/DIRG_STATIONARY_PROTOCOL.md), [development audit](../research/DIRG_DEVELOPMENT_AUDIT.md), 119 records | Poor localization and high baseline healthy false-alarm fraction; envelope follow-up did not improve correct suggestions | Actual shaft speed, justified carrier representation, independent population |
| Is prospective evaluation feasible? | [Pilot protocol](confirmatory_bearing_study_protocol.md), [hypothetical power run](prospective_power_run_2026-11-29.md), synthetic intake and analysis | A reviewable design and software scaffold exist; no laboratory pilot has occurred | Access, safety approval, independent calibration, recruitment, agreed endpoints and sample-size calculation |

## 2. Research narrative and stop rule

Focus on the measurable distinction between reference feasibility, decision stability and label correctness. The exact set model is conditional mathematics, not a novel metrological principle or a guarantee of true speed. A mathematical conflict means the assumed model and bounds cannot jointly explain readings; it does not establish which sensor is faulty. Zero accepted errors with zero acceptance is not successful diagnosis. Historical benchmarks and repeated perturbations are not independent specimens.

The planned condition-residual comparison is the last DIRG retrospective development experiment in the present scope. It completed: 69/102 damaged flags versus 71/102 for the unchanged baseline; eight healthy false flags among 17 for both. Two damaged flags were lost and no healthy alarms removed. The fixed residual model offers no observed benefit. The planned DIRG scope is closed. Do not select another alpha, threshold, channel or frequency band based on the 119 records and then call it an independent test. Further DIRG work requires a distinct physical question or a separately justified design.

## 3. Prospective laboratory review agenda

These are proposed review decisions, not changes to the existing draft protocol or a claim of equipment access.

| Gate | Reviewable deliverable | Stop or downgrade condition |
|---|---|---|
| Scientific review | Check scalar derivation, relation of shared and marginal controls, literature contribution, numerical guard boundaries | Incorrect derivation, unresolved numerical disagreement, or unsupported novelty |
| Rig and safety | Laboratory-approved existing rig, guarding, eligible specimens, source labels and rated operation | No qualified supervision, equipment approval or documented specimens |
| Measurement chain | Two indication chains, independent traceable speed reference, vibration and timing characterization; map shared clock/processing dependencies | Reference unavailable or shared/channel-specific error decomposition unjustified |
| Pilot | Nine proposed specimens, three per class; predetermined conditions, logs, raw-file hashes, repeat records, failure states | Missing calibration, unreliable input capture or insufficient evidence of applicability |
| Comparator review | Point, zero-common, shared, **matched marginal-total**, and reference-point evaluation-only control; same waveform and frozen decision rule | Unmatched allowances, hidden method-specific exclusions, or post-hoc changes |
| Endpoints and sample size | Jointly review unsupported-acceptance reduction, correct damaged coverage, healthy false suggestions, conflicts, missing reference and specimen clustering | Uninformative event rate, unjustified margins, inadequate budget or unvalidated inference |
| Locked evaluation | Separate pilot and evaluation specimens; blind reference/labels; record locked code and hashes before unblinding | Leakage, optional stopping, post-test threshold selection |
| Dissemination | Independent review, verified citations, source rights and accurate scope | Unresolved redistribution permissions or claims beyond evidence |

The current draft's proposed primary comparator is zero-common. The matched marginal-total control is scientifically important because it holds total allowances fixed. Whether to promote it to the primary comparator, add co-primary contrasts, or retain it as secondary must be decided by author, metrology and statistical reviewers **before** registration. The existing protocol and analyzer are not silently amended here.

The hypothetical power run gives 119/200 joint passes at 60 specimens and 166/200 at 120 only under its illustrative invented scenario; weak effects and high dependence yield far fewer. Neither is a sample-size recommendation. Use pilot-derived or defensibly conservative parameters and a prespecified analysis; distinguish repeat records from independent units. Do not recruit a large cohort solely because the simulated illustrative fraction increases.

## 4. Publication boundaries

- Preserve the published v0.1.0 and v0.2.0 software tags, registered evidence, and working v0.3 manuscript.
- The [rights inventory](evidence_rights_inventory.md) is unresolved for MFPT/Paderborn derived evidence. An offer to make data available is not publication/redistribution authorization. Keep source attribution and restrictions; seek explicit clarification before expanded release.
- DIRG source is CC BY 4.0; retain attribution and distinguish source data, article terms and numerical analysis. Do not redistribute raw vibration files in the repository.
- The existing software DOI is not evidence of peer review. Post-release results require separately identified revisions and evidence artifacts; do not present them as included in the archived release.
- Independent review, permission, measured speed and a physical pilot are genuine external dependencies. More synthetic tests, dashboards or a larger repository do not satisfy them.

## 5. Next decisions

The condition-residual run and paired outcomes are preserved in the [DIRG audit](../research/DIRG_DEVELOPMENT_AUDIT.md). Finalize a compact retrospective manuscript revision only after reviewing the matched control result and evidence rights. Seek review of the laboratory measurement plan rather than another benchmark or dataset scrape. If instrumentation access is not available, the legitimate endpoint is a bounded retrospective methods case study with openly stated negative results, not a claimed confirmatory diagnostic method.

The [v0.4 reference audit](manuscript/reference_audit_2026-11-30.md) and [laboratory validation handoff](laboratory_validation_handoff.md) now provide the next review deliverables. They do not close the independent scientific review, source-rights or calibration gates.
