# DIRG stationary benchmark — exploratory protocol

Source: Garibaldi, Fasana, Marchesiello and Daga (2019), [Zenodo v1](https://doi.org/10.5281/zenodo.3559553), CC BY 4.0; Daga et al., [MSSP 120, 252–273](https://doi.org/10.1016/j.ymssp.2018.10.010). The [accepted manuscript](https://iris.polito.it/handle/11583/2716028) has separate CC BY-NC-ND terms. No source PDFs or signals are redistributed here.

## Intake before analysis

The stationary ZIP is pinned to the publisher-listed MD5 e703421e4624b205c2f03efc9dad9f06 (about 1.6 GB); compute SHA-256 on the downloaded bytes too. Section 3.1 and Appendix A.1 describe 512,000 samples by six channels per MAT matrix at 51.2 kHz, ten seconds. Table 4 describes 17 operating points, but Appendix A.1 lists 13 files per condition (91 total); the second intake confirmed that the ZIP contains all 119 Table 4 recordings, including 28 additional zero-load rows (see revision history below). Fail rather than silently substitute or omit unexpected MAT files. Matrix key must match the filename stem. Labels and voltage come from the filename; force is approximate from the stated 0.499 mV/N load-cell sensitivity. Filename speed is the nominal inverter setting. The paper explicitly states that the rig has no shaft tachometer. The six channels are acceleration, not independent speed indications. No independently calibrated speed or shared-error budget is available.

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


## Geometry and transfer feasibility (source review, before raw results)

Daga et al., Table 1, describes B1 and B3 with pitch diameter D=40.5 mm, roller diameter d=9 mm, contact angle zero and Z=10 rolling elements. B2 has different geometry. Table 2 and Fig. 1 place the first three channels at A1 (B1 support) and the last three at A2 (B2 support), in axial x, radial y and radial z order. Both accelerometers have a stated 1–12 kHz frequency range. These are manufacturer/source descriptions, not independent calibration.

Under ideal rolling kinematics at shaft frequency f, with r=d/D=2/9, the characteristic frequencies divided by f are BPFI=Z(1+r)/2=55/9, BPFO=Z(1-r)/2=35/9, BSF=(1-r²)/(2r)=77/36 and 2BSF=77/18. The last is a candidate roller-defect order (two raceway contacts), not a guaranteed peak or a literal ball defect. B3 has the same geometry as B1, so frequency alone does not establish physical source location. B2 and spindle signals, resonance, slip and load can complicate interpretation.

AERIS's existing MFPT recipe uses 12 kHz sampling, a 2–5 kHz envelope carrier band, four 8192-sample windows and harmonics 1–3. Its largest B1 order is 55/9, so the largest nominal harmonic is 55f/3.

| Nominal shaft Hz | Largest third harmonic (Hz, rounded) | Fits 6 kHz Nyquist including original 2.93 Hz tolerance? |
|---:|---:|---|
| 100 | 1833.3 | Yes |
| 200 | 3666.7 | Yes |
| 300 | 5500.0 | Yes |
| 400 | 7333.3 | No |
| 500 | 9166.7 | No |

Passing the Nyquist check alone is insufficient: the 3 kHz-wide carrier band cannot reliably transmit arbitrary high-rate amplitude modulation and both sidebands. Therefore do not blindly resample DIRG into the frozen MFPT envelope recipe or silently omit high harmonics. A redesigned higher-rate or reduced-harmonic method would be a distinct development comparator with separately justified thresholds. Keep the stationary statistical baseline unchanged and assess signal bandwidth and operating-point support before designing that comparator. A1 radial channels are the physically motivated starting point; any choice between channels must be predeclared or developed on separate data.

No measured shaft-speed interval is supplied. The paper reports nominal inverter speed exceeds actual speed under load but provides no calibrated record-specific error bound. An assumed fractional shortfall grid may support a sensitivity analysis, not a true-speed coverage estimate. No second speed reading or reference is constructed from acceleration peaks and called independent. This benchmark can evaluate nominal-speed transfer and conditional fault-order stability, not validate the common-mode model.


## Second comparator: direct-spectrum order transfer (pre-result development)

The new `research.dirg_order_transfer` module (command below) is a distinct direct-spectrum experiment, not an envelope-method replication. Resample from 51.2 to 25.6 kHz with polyphase antialiasing, then analyze the first four nonoverlapping 8192-sample windows of both A1 radial channels. Normalize each channel window, use the existing Hann mean-square spectrum, zero bins outside the stated 1–12 kHz sensor range and normalize each retained spectrum to unit power. Average the two normalized radial spectra with equal weight. This avoids choosing the best channel after inspecting the outcomes, but also discards absolute amplitude information.

All five nominal speeds fit the sensor band for the first three harmonics of the three declared orders. Use a two-bin tolerance (6.25 Hz), median window fractions and fixed relative margin 0.8, borrowed as a development rule from the previous work, not established for DIRG. Internal ball key maps to roller externally. For each held speed, set the score floor to the maximum healthy-record top fraction at the lowest other nominal speed, matching the statistical baseline's calibration-speed convention. No fitted classifier or evaluation-speed labels enter the rule. Do not tune it after looking at these outcomes and call the tuned results independent.

Compare the nominal point decision with the existing closed-cell sufficient verifier over [0.99,1], [0.97,1] and [0.95,1] times nominal shaft speed. Every interval includes the nominal point. If it abstains, withhold all interval suggestions. The shortfalls are hypothetical one-sided sensitivity scenarios, not empirically measured errors, and cannot show that a suggestion is supported by the true speed. The guard addresses the same scalar frequency shift for all orders; slip, geometry uncertainty and different component speeds are not covered. The reported labels are conditional suggestions, not proof of fault location.

Run locally after the first archive intake succeeds:

```bash
python -m research.dirg_order_transfer data/dirg/VariableSpeedAndLoad.zip > data/dirg/order_report.json
```

Report correct and wrong damaged suggestions, healthy false suggestions, abstentions, and per-speed counts. Compare detection coverage with the statistical baseline on the same record IDs, distinguishing anomaly detection from localization. No claims of specimen-independent performance or independent speed validation. Synthetic regression tests exercise the 500 Hz nominal operating point before source-data results are available. The existing download workflow is left untouched to avoid starting a second 1.6 GB acquisition while it is running.


## First archive intake and retry (30 November 2026)

[Run 46412425365](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46412425365) downloaded the complete 1.52 GiB ZIP and passed the publisher MD5 check. The intake stopped on the auxiliary basename `FileNames.mat` before evaluating any vibration signal. The revised inventory excludes this specific metadata file, records it in the ignored-member list and continues rejecting other unexpected MAT filenames. Its contents are not used as labels or features. Exact expected vibration-record names, shapes and matrix keys remain mandatory; further discrepancies will be investigated explicitly.

The revised workflow prints the archive inventory and runs both exploratory comparators using one download. It checks archive fingerprints and paired record identities before reporting joint flag counts, stratified by healthy/damaged condition. A statistical alarm and a nonempty order suggestion are treated as binary flags for this comparison only; they are not equivalent localization decisions. The order-specific correctness and abstention metrics remain separate. No thresholds, features, speed intervals or selection rules were changed in response to the intake error. Real-data results are still pending.


## Full stationary inventory correction (30 November 2026)

[Run 46413815441](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46413815441) downloaded the pinned archive successfully and passed the MD5 check. Its full member listing confirmed 119 unique vibration MAT basenames: all 91 previously expected names and exactly 28 additional zero-load recordings (one for each of seven conditions at each of 200, 300, 400 and 500 Hz). No expected filename was missing. FileNames.mat is auxiliary. The full matrix agrees with Table 4; Appendix A.1 is incomplete as an inventory.

The revised strict population is 17 healthy, 51 inner-race and 51 roller recordings. Per nominal speed: 28 at each of 100, 200 and 300 Hz, 21 at 400 Hz, and 14 at 500 Hz. All 119 names from the run log were independently matched to the generated full matrix before updating code. Retain all zero-load records; do not select them by measured outcomes. No signal scoring had occurred at the time of this correction. No method thresholds, feature settings, calibration-speed selection or uncertainty intervals changed. The new workflow logs MAT variable names and dimensions on schema failures, and uploads only completed numerical reports; original raw signals remain local to the runner.


## First completed paired evaluation (30 November 2026)

The [successful workflow 46415745381](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46415745381) executed revision `7c3c71073499a40e84a96a902f4ac4f5af2be5c1`. The publisher MD5 matched and the downloaded archive SHA-256 was `e7b76ad2c65228a6ae70910666bb95521d207c636c4f56edcc6be6b6dbeb4e8b`. Both methods evaluated the same 119 recording identities and metadata; their paired identity and archive-fingerprint checks passed. This summary transcribes the workflow log, not an independent rerun. Full per-record reports are in [the CI artifact](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46415745381/artifacts/15377181960) (archive SHA-256 `aba5cdcb520626e88f2381a526b4dc4e6a5c6ee4d7b42eac81201ee71b5bef55`; subject to artifact retention). No raw data is committed.

The Mahalanobis baseline flagged 71/102 damaged records (69.6%) and 8/17 healthy records (47.1%), missing 31 damaged records. It does not localize faults. The direct-spectrum results are:

| Method | Correct damaged | Wrong damaged | Damaged abstained | Healthy false | Healthy abstained |
|---|---:|---:|---:|---:|---:|
| Nominal point | 1 | 9 | 92 | 1 | 16 |
| 1% shortfall | 0 | 0 | 102 | 0 | 17 |
| 3% shortfall | 0 | 0 | 102 | 0 | 17 |
| 5% shortfall | 0 | 0 | 102 | 0 | 17 |

Nominal-point breakdown:

| Nominal Hz | Damaged records | Correct | Wrong | Abstained | Healthy false / healthy |
|---|---:|---:|---:|---:|---:|
| 100 | 24 | 0 | 3 | 21 | 1/4 |
| 200 | 24 | 1 | 0 | 23 | 0/4 |
| 300 | 24 | 0 | 2 | 22 | 0/4 |
| 400 | 18 | 0 | 1 | 17 | 0/3 |
| 500 | 12 | 0 | 3 | 9 | 0/2 |

For binary flag agreement, the point method and baseline both flagged 6 damaged records, the statistical method alone flagged 65, the order method alone flagged 4, and neither flagged 27. Among healthy records these counts were 0, 8, 1 and 8 respectively. With any guard, the order method never flags, leaving the statistical method's counts unchanged. Binary flag agreement does not establish correct localization.

**Negative transfer finding:** Only 1/102 damaged records received a correct nominal suggestion; 9/10 accepted damaged suggestions were wrong. All three guards abstained on every recording, not just erroneous decisions. Zero errors with zero coverage is not an improvement in diagnostic usefulness. The baseline has a high observed healthy false-alarm rate. Neither method establishes an operational diagnostic. Counts describe repeated records on a single laboratory rig, not independent bearings or population accuracy; the assumed shortfalls are not measured speed errors.

All DIRG records are now observed. Preserve this result and its configuration. A subsequent investigation should inspect per-record nominal fractions, competing orders, shaft-frequency harmonics and relative threshold behavior before proposing a revised signal representation. An envelope or condition-aware comparator needs a new explicit development protocol, matched controls and independent validation before any superiority claim. No post-hoc tuning can turn these same records into a new independent test set. This post-release study is not registered v0.2.0 evidence and is not peer-reviewed.
