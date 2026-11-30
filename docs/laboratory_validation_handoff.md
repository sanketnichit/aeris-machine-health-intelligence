# Laboratory validation handoff — feasibility and review

Status: proposed, unfunded, not approved, not registered, no equipment access asserted. This package supplements the [prospective protocol draft](confirmatory_bearing_study_protocol.md) and [research consolidation](research_consolidation_2026-11-30.md). It is for discussion with a qualified laboratory or supervisor, not instructions to construct or operate a high-speed rig.

## Scientific question

Can justified shared and channel-specific measurement error bounds improve supported fault suggestions relative to the matched marginal-total control on independent bearings? The historical studies did not establish this. The proposed protocol currently uses zero-common as its primary comparator; a fairer marginal-total contrast is a proposed revision requiring review before registration. No endpoint is changed by this handoff.

## Minimum laboratory resources

| Resource | Required evidence before proceeding |
|---|---|
| Existing supervised test rig | Laboratory identifies approved operating envelope, guarding and procedures, emergency-stop arrangements and trained operator |
| Bearing specimens | Documented geometry and condition labels; pilot specimens never reused as evaluation specimens |
| Primary and secondary speed chains | Instrument IDs, sensing principle, clocks, mounting, shared components, firmware, calibration and uncertainty records |
| Independent reference speed | Traceable calibration, separate timebase where practical, reference uncertainty and validity, synchronized recording |
| Vibration chain | Sensor sensitivity, range, calibration, physical units, anti-alias filtering, measured sampling and timing, clipping and synchronization assessment |
| Data custody | Raw capture storage, hashed file identity, independent fault-label/reference custodian, rights and retention plan |
| Statistical review | Primary comparator, clinically/engineering meaningful margins, specimen clustering, event availability, missingness and sample-size decision |

Instrument brands and prices are deliberately unspecified: the laboratory must establish compatibility, safe operation and measurement-chain performance. The provisional acquisition path is at least 25.6 kHz followed by the frozen 12 kHz preprocessing and four 8192-sample windows; no specific hardware is assumed suitable.

## Staged feasibility gates

1. **Desk review:** agree on the narrow research question, inspect existing code, identify relevant instruments and establish whether the required independent reference is available. Decide whether the study is feasible before acquiring bearings.
2. **Measurement-only pilot:** characterize reference uncertainty, shared dependencies, synchronization and speed indication repeatability across laboratory-approved operating conditions. Use the [calibration worksheet](calibration_review_worksheet.md). Fault diagnosis performance is not a criterion for selecting measurement bounds.
3. **Pilot acquisition:** proposed nine bearings (three per class), four conditions and two recordings per condition if approved. This gives 72 scheduled pilot captures, not 72 independent bearings. Record failures and deviations; do not replace failed captures silently. Use laboratory-approved timing and waveform checks. The existing intake accepts lab-pilot manifests but cannot verify certificates or control equipment.
4. **Pilot-only software adaptation:** use the [intake contract](prospective_pilot_intake.md), review actual timebase and spectral applicability, implement independently controlled reference/label custody and approved matched comparator if feasible. The existing end-to-end [pipeline](prospective_bearing_pipeline.md) is synthetic-only; do not run it as a physical diagnostic validation.
5. **Decision and registration:** laboratory and statistical reviewers assess identifiability, reference-evaluable records, observed event rates, specimen-level dispersion, budget and uncertainty margins. Freeze analysis and primary comparator before enrolling evaluation specimens. If not feasible, retain the project as retrospective research. Do not turn the provisional 60-specimen planning number into a final sample size without justification.
6. **Independent evaluation:** only after approval, acquire separately eligible specimens, lock predictions without labels or reference, unblind once, and analyze with the frozen plan. Preserve negative and inconclusive results.

## Review deliverables to request

| Reviewer | Requested decision |
|---|---|
| Laboratory supervisor | Feasibility, safe operating conditions, eligible specimens, personnel and data ownership |
| Metrology reviewer | Justified bounds and uncertainty convention; common-error identifiability and independent reference |
| Signal-processing reviewer | Geometry, sampling and spectral support; numerical guard and matched comparator validity |
| Statistical reviewer | Primary contrast, joint endpoints, rare-event interval method and sample-size justification |
| Author | Understanding of derivation, reproducibility, contributions, conflicts, source rights and permission to disseminate |

A single qualified person may cover several roles, but roles and approvals must be explicitly recorded. No person or institution is appointed by this document.

## Decision record (blank)

- Laboratory / supervisor:
- Approved rig and instruments:
- Reference calibration available:
- Measurement dependencies identifiable:
- Specimen availability and label provenance:
- Data rights and storage approval:
- Proposed primary contrast and rationale:
- Pilot approval / conditions / date:
- Outstanding blockers:
- Decision: proceed to pilot / revise proposal / retrospective only
- Reviewer and author approval:

Do not fill these fields with invented calibration results, instrument identifiers or signatures. The research package remains review-only until actual decisions are recorded.
