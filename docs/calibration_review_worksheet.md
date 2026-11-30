# Measurement-chain calibration review worksheet

Blank template for the proposed [laboratory handoff](laboratory_validation_handoff.md). No calibration has been performed. All entries must originate from laboratory records or actual measurements. The worksheet is not a calibration certificate, instrument procedure or safety authorization.

## Chain register

| Field | Primary P | Secondary S | Independent reference |
|---|---|---|---|
| Instrument / serial ID | | | |
| Sensing and processing method | | | |
| Timebase / clock source | | | |
| Software / firmware revision | | | |
| Calibration certificate / date / validity | | | |
| Measurand and units | | | |
| Resolution and uncertainty convention | | | |
| Synchronization and latency evidence | | | |
| Shared dependencies | | | |
| Approved conditions | | | |

Vibration chain record: sensor ID, mounting, axis, sensitivity, sample clock, physical units, anti-alias filter, range, synchronization evidence, calibration ID and source-file identity. Keep actual certificates and raw readings in the authorized storage location, not this public repository.

## Measurement log schema (planning only)

Use one row per scheduled calibration acquisition, including failures:

```csv
record_id,session_id,rig_id,condition_id,repeat,acquired_utc,status,failure_reason,primary_hz,secondary_hz,reference_low_hz,reference_high_hz,reference_uncertainty_convention,primary_calibration_id,secondary_calibration_id,reference_calibration_id,load_value,load_unit,temperature_value,temperature_unit,raw_record_id,raw_sha256,review_notes
```

This is a blank calibration-log schema, not a replacement for the JSON capture-intake manifest. Do not populate a failed row with fabricated sensor readings. Record synchronization evidence, environmental range and any omitted observation. Use consistent units; retain original units and conversion provenance.

## Conditional mathematical checks

If an independently justified reference interval J=[L,H] has 0<L<=H, then for a positive indication P the corresponding possible relative residual is [P/H-1, P/L-1]. Similarly for S. The difference of the two relative residuals at a common reference R is (P-S)/R, not the subtraction of two independently selected residual endpoints.

For an observed pair, existence of a reference in J under the declared bounded model requires J to intersect the exact shared feasible set. Full containment of J by that set is a stronger conditional statement. Disjointness, partial overlap and model conflict must be reported separately. These checks alone do not prove that J contains the true speed or that the declared budgets hold outside the observations.

Even if R were known exactly, the data determine only c+e1 and c+e2. Adding a shift to c and subtracting it from both e1 and e2 leaves the observations unchanged if all bounds permit the shift. Thus paired readings and residual maxima alone cannot uniquely identify shared versus individual errors. Separate physical evidence for dependencies, calibration and uncertainty budgets is required. Do not fit A, B, C to maximize diagnostic acceptance or infer deterministic bounds from finite maxima.

## Budget justification (unfilled)

| Component | Candidate bound | Physical source / independent evidence | Applicability / limitations | Reviewer |
|---|---|---|---|---|
| A: primary individual | | | | |
| B: secondary individual | | | | |
| C: shared | | | | |
| J: reference uncertainty | | | | |

Require A,B,C nonnegative, A+C<1 and B+C<1 for the present model. State whether the reference interval is deterministic, expanded uncertainty or another convention; do not silently convert a standard uncertainty to a guaranteed bound.

## Pilot acceptance decision

- Calibration traceability and validity checked by qualified reviewer:
- Shared dependencies characterized:
- Bounds independently justified for the proposed envelope:
- Synchronized reference and vibration acquisition verified:
- Invalid, failed, partial-overlap and conflicting observations retained:
- Geometry and spectral support approved:
- Result: applicable / sensitivity-only / stop pending evidence
- Justification and reviewer:

No entry is signed or completed by software. If the decomposition is not defensible, keep the uncertainty analysis explicitly hypothetical or stop the confirmatory arm.
