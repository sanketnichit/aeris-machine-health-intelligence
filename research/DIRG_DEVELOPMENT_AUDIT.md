# DIRG post-result development: failure audit and envelope comparator

The first paired run (46415745381) is preserved. This study follows observed results; the entire 119-record DIRG population is development data. No independent validation claim.

## Reanalysis of retained artifact

Downloaded artifact 15377181960; the ZIP SHA-256 matched the published artifact digest `aba5cdcb520626e88f2381a526b4dc4e6a5c6ee4d7b42eac81201ee71b5bef55`. Read both JSON reports locally, not raw waveforms.

| Nominal Hz | Statistical damaged flags | Healthy false flags | Calibration threshold (squared distance) |
|---|---:|---:|---:|
| 100 | 8/24 | 0/4 | 526.3480 |
| 200 | 10/24 | 2/4 | 155.4312 |
| 300 | 23/24 | 1/4 | 65.2688 |
| 400 | 18/18 | 3/3 | 55.9789 |
| 500 | 12/12 | 2/2 | 65.3364 |

Every healthy record at 400–500 Hz alarms. This shows an operating-regime transfer failure, not proof that speed alone causes it (load combinations and fold thresholds vary).

| Truth | Highest nominal fraction inner | Outer | Roller |
|---|---:|---:|---:|
| Healthy (17) | 8 | 6 | 3 |
| Inner (51) | 19 | 24 | 8 |
| Roller (51) | 24 | 20 | 7 |

Of 102 damaged records, 90 were withheld for weak order evidence, two for competing orders, and ten accepted. Every wrong damaged suggestion was outer, a class absent from seeded damage in this archive. The one correct suggestion was C3A_200_906_1.mat (inner). Each of the 11 nominal suggestions, including one healthy false suggestion, failed the sufficient stability check even at 1% assumed shortfall. This is inability to establish stability, not proof of instability at a particular true speed. Median top fractions: healthy 0.0034434, inner 0.0037220, roller 0.0032928; all below either fold floor (0.0095675 or 0.0210765). This and the forced-winner counts suggest that merely relaxing the floor cannot reliably localize defects. Raw spectra are needed to investigate physical mechanisms.

## Matched fundamental comparator

Compare the same direct spectra against demodulated acceleration using a fourth-order 2–10 kHz bandpass at native 51.2 kHz, zero-phase filtering and Hilbert magnitude, then downsample to 25.6 kHz. The 8 kHz band can accommodate both sidebands of some carriers modulated at the largest nominal fundamental (~3.06 kHz); actual resonance placement is unknown. This is exploratory, not proof of sensor response or optimal carrier selection. Retain all three competing orders, including outer, to avoid removing a problematic negative class by hindsight. Both methods use only the fundamental, identical two radial channels, four effective windows, 6.25 Hz tolerance, 0.8 margin, and the existing healthy calibration-speed convention. Separate floors fitted on the same calibration records, since fractions are representation dependent. No uncertainty guard is applied: the existing verifier implements three harmonics, not one. No measured speed or calibrated fault-frequency support.

The experiment changes representation and harmonic count relative to the original, so only compare envelope vs direct fundamental to isolate representation in this design. Report all counts per speed, including abstentions and false suggestions. Do not tune based on the new report and present the same cohort as independent.

Run `python -m research.dirg_envelope_development data/dirg/VariableSpeedAndLoad.zip`. Original source hash is checked. This is a follow-up development study, not registered release evidence. The next statistical investigation should compare condition-normalized features against a matched baseline without fitting to held-speed healthy observations.


## Condition-aware statistical development (post-result)

The observed 400–500 Hz healthy false alarms motivate a simple residual control, not a new model family or an accuracy claim. Keep the exact original 30-feature extraction, full 100 windows per recording, identical training/calibration/test identities, covariance estimator, median distance score and maximum healthy calibration threshold. Only change the representation entering covariance estimation: estimate the healthy trend as a multi-output ridge regression (alpha=1 fixed, intercept enabled) from nominal log speed ln(f/100) and load-cell voltage divided by 1000 to each training acquisition's median feature vector. One median per acquisition prevents treating its 100 windows as independent trend observations. Subtract the predicted trend from all windows, standardize the training residuals, and fit Ledoit-Wolf on those residuals. Fit nothing to test-speed healthy signals; the calibration observations supply the score threshold only.

The baseline is re-executed unchanged in the same function. Report paired alarm transitions by healthy/damaged class, per-speed record scores and thresholds, plus marginal training-range extrapolation flags. The flags do not establish joint operating-condition support. A positive result would still be conditional on this one rig and observed cohort. The small healthy training set, correlated load/speed support, nominal (not measured) speed, and chosen linear trend constrain what can be inferred. Do not silently substitute true speed, optimize alpha on these results, or claim an independently validated false-alarm rate.

Run `python -m research.dirg_condition_development data/dirg/VariableSpeedAndLoad.zip`. Both hashes and the 119-record inventory are checked. Synthetic regression tests check paired counts, the unchanged control, held-speed leakage, invalid inputs and extrapolation reporting. The existing envelope workflow is not changed while it is running: no duplicate large download is triggered by this addition. After it finishes, run this comparator with the pinned source. No real-data residual performance is yet claimed.

## Controlled workflow execution

DIRG acquisition now uses the existing manually dispatched workflow, with selectable `condition`, `envelope`, `original` or `all` comparisons. Ordinary source edits do not initiate another 1.52 GiB download. New runs are serialized by a concurrency group; the older already-running envelope workflow predates that setting and must complete before dispatching the next acquisition. The condition job checks that the original baseline aggregate reproduces the recorded 71 damaged flags and eight healthy false flags before presenting its residual comparison. Aggregate equality is not proof of identical per-record results; all rows are retained for inspection. Only completed numerical reports are uploaded. The condition experiment has not been executed at this revision.
