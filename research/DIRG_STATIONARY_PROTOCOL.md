# DIRG stationary benchmark — exploratory protocol

Source: Garibaldi, Fasana, Marchesiello and Daga (2019), [Zenodo v1](https://doi.org/10.5281/zenodo.3559553), CC BY 4.0; Daga et al., [MSSP 120, 252–273](https://doi.org/10.1016/j.ymssp.2018.10.010). The [accepted manuscript](https://iris.polito.it/handle/11583/2716028) has separate CC BY-NC-ND terms. No source PDFs or signals are redistributed here.

## Intake before analysis

The stationary ZIP is pinned to the publisher-listed MD5 e703421e4624b205c2f03efc9dad9f06 (about 1.6 GB); compute SHA-256 on the downloaded bytes too. Section 3.1 and Appendix A.1 describe 512,000 samples by six channels per MAT matrix at 51.2 kHz, ten seconds. Table 4 describes 17 operating points, but Appendix A.1 lists 13 files per condition (91 total); the actual ZIP inventory is not yet observed. Fail rather than silently substitute or omit unexpected MAT files. Matrix key must match the filename stem. Labels and voltage come from the filename; force is approximate from the stated 0.499 mV/N load-cell sensitivity. Filename speed is the nominal inverter setting. The paper explicitly states that the rig has no shaft tachometer. The six channels are acceleration, not independent speed indications. No independently calibrated speed or shared-error budget is available.

The separate endurance archive is deferred: one already damaged bearing followed over time, not an independent run-to-failure population. The published endurance duration and filename descriptions contain discrepancies; verify before using.

## First benchmark: speed-held-out novelty detection

The paper uses five time-domain features on 0.1 s segments and healthy-reference Mahalanobis analysis. Our first comparator is inspired by that procedure, not a reproduction of its Monte Carlo threshold or in-condition experiments. Extract RMS, standardized third moment, Pearson fourth moment, absolute peak and crest factor from all six channels (100 windows, 30 features). No channel or feature selection using evaluation results.

For each of the five nominal speeds, exclude every recording at that speed from fitting and threshold choice. Use the lowest remaining speed as calibration and the other three speeds for training; both sets contain healthy acquisitions only. Standardize from training windows and fit Ledoit-Wolf shrinkage covariance. Median squared Mahalanobis distance is the acquisition-level score; threshold is the maximum healthy calibration-record median. This deliberately simple threshold is not a probability, conformal guarantee or validated operational alarm. Report healthy false alarms, damaged detections/misses, counts, and all record scores, including poor results.

The healthy measurements appear to share one bearing condition, with repeated operating conditions on the same rig. This is nominal-speed holdout, not bearing-disjoint population generalization. No independence claim for windows, conditions or repeated folds. No raw-signal tuning or results observed when specifying this development design. Do not compare the resulting record-level rates directly with the paper's window-level rates. No accuracy guarantee, independent sensor calibration or claim of superior published method.

## Reproduce

Download VariableSpeedAndLoad.zip from the linked Zenodo record into data/dirg/ (not tracked). Run:

```bash
python -m research.dirg_stationary data/dirg/VariableSpeedAndLoad.zip > data/dirg/stationary_report.json
```

The first CI research run is scoped to the pinned stationary archive; its report is not registered release evidence. If the source schema differs, inspect and record the discrepancy before changing the intake. Subsequent work: evaluate nominal-speed spectral transfer only after B1 geometry and channel order review, compare on identical records with uncertainty assumptions explicitly declared. No two-sensor validation on DIRG.
