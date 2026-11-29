# Synthetic end-to-end bearing pipeline

This development path connects the [pilot intake](prospective_pilot_intake.md), existing frozen MFPT spectral rule and common-mode guard, and [paired analyzer](prospective_analysis.md). It is restricted to synthetic inputs. It neither reproduces the archived experiments nor authorizes physical acquisition, diagnosis or machine operation.

The integration uses 25.6 kHz uniformly indexed synthetic acceleration CSV, verifies bytes and timestamps, resamples with the fixed 15/32 ratio to 12 kHz, and uses the first four 8192-sample windows. It reuses the existing envelope, score floor, relative margin and breakpoint guard. The stored timebase must match the nominal grid within 0.1 microseconds; this numerical condition is not an instrument specification or calibration claim. The three effective defect orders are supplied explicitly. No new threshold is fitted. Guard decisions are checked for conflict-state agreement with the exact algebraic oracle and accepted suggestions are checked against the anchor point rule. This does not certify numerical interval containment or spectral invariance.

A method-specific invalid-input error is isolated to that method; it does not erase otherwise valid point or reference controls. Shared acquisition quality failures still withhold all spectral methods. Candidate scoring accepts only a restricted measurement view without fault labels or the independent reference. Reference containment flags from intake do not determine candidate acceptance. A hash of candidate predictions and settings is generated before evaluation control and labels are joined. This is a deterministic integrity marker, not a signed or externally timestamped prediction lock. The full manifest still contains the reference, so real independent blinding, access control and external locking remain future requirements. The reference control uses the reference midpoint as a point-rule control; the analyzer retains the full uncertainty interval for containment classification.

Run from the repository root:

```bash
python -m pytest -q tests/test_prospective_bearing_pipeline.py
python -m research.prospective_bearing_pipeline manifest.json schedule.json --root captures
```

The manifest extends the intake contract with a repeat number for each scheduled recording. The separate schedule JSON has keys truth (specimens, pilot_ids, conditions, repeats) and orders (inner, outer, ball). The [integration tests](../tests/test_prospective_bearing_pipeline.py) generate invented amplitude-modulated signals and exercise the real computation, reference/label isolation, missing acquisitions and synthetic-only gate. A small synthetic cohort cannot establish statistical superiority. No real pilot or evaluation data are included. Before physical use, obtain laboratory approval, implement independent reference and label custody, instrument-specific preprocessing and calibration, confirm numerical guard behavior, freeze settings and validate the statistical plan.
