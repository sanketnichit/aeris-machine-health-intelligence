# Prospective study feasibility simulation

This is hypothetical design exploration following the [prospective protocol](confirmatory_bearing_study_protocol.md) and [synthetic analysis implementation](prospective_analysis.md). No sensor data, pilot estimates or historical evidence are used. All probability assumptions are invented to exercise the planning machinery; the results are not measured diagnostic performance or a justified final sample size.

## Run

```bash
python -m pytest -q tests/test_prospective_bearing_power.py
python -m research.prospective_bearing_power --scenario illustrative
python -m research.prospective_bearing_power --scenario weak_effect --sizes 30 60 120
```

Default: 15, 30, 45, 60, 90 and 120 balanced evaluation bearings, eight records per specimen, 200 simulated trials per size and 500 bootstrap draws per trial. Nine pilot bearings are additional and excluded. The report gives joint pass, fail and inconclusive fractions, reasons and Wilson Monte Carlo uncertainty intervals for the simulated pass proportion. It always refuses to recommend a final sample size or authorize confirmation.

## Model

The model generates paired acceptance outcomes using three categorical probabilities (both methods, comparator only, candidate only). Healthy and damaged classes have distinct acceptance probabilities. Conditional correctness on damaged records and reference relations are coupled through common random numbers; the candidate reference set cannot shrink in this stylized ordering. Missing acquisition and missing reference are separate. Every specimen has a latent vector, reused for each repeat with probability equal to the square root of the assumed intraclass correlation; otherwise a fresh vector is drawn. This gives the specified correlation for unconditional binary endpoints under the model. It does not imply the same correlation for conditional fractions, physical clocks or actual bearing data. Classes are balanced, independent specimens are assumed, and conditions are exchangeable. Rig/lot clustering, condition effects, waveform spectra and calibration uncertainty generation are not represented.

The four endpoints use the same provisional decision gate as the existing synthetic analyzer. The bootstrap uses NumPy random draws of whole specimens within class, with paired indices shared across endpoint calculations; this is distributionally aligned with the original bootstrap but not bitwise identical. The default 500 resamples are for computational exploration, not the final proposed 10,000-resample analysis. The same conservative missingness, partial-overlap and sparse/degenerate gates remain. The rare-event interval method has not been validated. The null scenario is a diagnostic check, not a comprehensive type-I error study.

## Assumptions to vary

| Scenario | Change from illustrative |
|---|---|
| illustrative | Invented joint acceptance and reference-error rates; ICC 0.30 |
| weak_effect | Smaller difference in definite exclusion rates |
| high_dependence | ICC 0.80 |
| missing_reference | 8% missing reference conditional on acquisition |
| coverage_loss | Large loss of damaged-record acceptance |
| null | Equal marginal acceptance and reference-relation probabilities |

The complete assumptions appear in each JSON report. Disjoint and partial probabilities are model inputs for reference relationships conditional on acceptance, not physically justified sensor error bounds. The simulation cannot translate a percentage speed-error bound into diagnostic effect without a calibrated pilot and actual spectral evaluation. It does not estimate laboratory costs: use the scheduled specimen and record counts with actual quotes.

Before registration, replace invented probabilities with defensible pilot estimates or sensitivity ranges; include class, condition, missingness and higher-level dependence; validate type-I error and rare-event inference; justify effect margins and power targets; and increase simulation draws. No historical evidence or manuscript claims are changed.
