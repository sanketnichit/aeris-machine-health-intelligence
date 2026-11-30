# Pilot acquisition intake

Offline development tool for the [prospective protocol](confirmatory_bearing_study_protocol.md). It checks supplied files and declared calibration metadata, not instrument performance. It does not control a rig, communicate with a sensor, verify certificates, establish traceability or authorize an experiment. Only laboratory-approved pilot acquisitions may be ingested; no hardware access is assumed.

Run from the repository root:

```bash
python -m pytest -q tests/test_prospective_pilot_intake.py
python -m research.prospective_pilot_intake manifest.json --root captures
```

The [test fixture](../tests/test_prospective_pilot_intake.py) specifies the input schema and uses invented readings and a low sampling rate solely for software testing. For the actual pilot, a laboratory must specify the waveform policy and provide the recorded files. The protocol proposes at least 25.6 kHz with anti-alias filtering and four valid 8192-sample windows after 12 kHz resampling. The intake tool does not resample or establish that those windows are valid. Its CSV format is time_s,acceleration_m_s2 with strictly increasing nonnegative stored times. The policy sets nominal_hz, relative_rate_tolerance, max_gap_factor, minimum_span_s and clip_abs_m_s2. Use instrument-specific limits, not the test values. Stored timestamp checks cannot establish the physical ADC clock or synchronization.

Each scheduled capture must be present, including failed acquisitions with a reason and no measurement fields. The manifest records specimen, condition, rig, lot, session, acquisition time, relative capture path and SHA-256. The declared calibration identity, validity period, chain identifiers, certificate identifier, uncertainty convention, shared dependencies and budget justification are required; their truth is not verified. A positive ordered reference interval is mandatory for acquired calibration rows. A missing reference is a failed pilot intake rather than evidence of calibrated measurement.

The tool reports the exact conditional relationship of each proposed feasible reference interval to the supplied reference interval and the two relative-error intervals. Full containment does not prove the true speed lies inside the reference interval. Individual residual ranges do not identify the shared-error decomposition. The tool never estimates A, B or C from observed maxima. Independent physical justification remains necessary. Clipping, inadequate stored duration, gaps, stored-rate discrepancies and lack of full shared-guard containment flag records for review. Hash mismatches, duplicate capture bytes and invalid metadata reject intake. No diagnostic inference is performed and no archived evidence is modified.

Future work: laboratory-approved hardware adapter, acquisition synchronization and raw calibration certificates; independently justified bounds; pilot-only spectral integration and an approved statistical plan. Until then, every report explicitly denies confirmatory authorization and physical calibration verification.

For laboratory planning, use the [validation handoff](laboratory_validation_handoff.md) and [calibration worksheet](calibration_review_worksheet.md). These are unfilled review templates; they do not replace the executable manifest schema, calibration records or safety procedures. The synthetic integration remains restricted to synthetic inputs.
