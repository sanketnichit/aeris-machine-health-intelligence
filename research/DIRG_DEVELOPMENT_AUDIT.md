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


## Completed matched fundamental comparison (30 November 2026)

[Workflow 46419103472](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46419103472) succeeded at revision `5e5f2fa6ca7902f5e49a3afaee33e87ca71f1ca5`. The original comparisons were re-executed, followed by both matched fundamental methods. The [retained numerical artifact](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46419103472/artifacts/15379240757) has published ZIP digest `sha256:db7bc9e9a48d00242cfc17847a0dce61fc4df30e8c55d21fb507ce162840b4a3`. Counts below are transcribed from successful job logs; this is not an independent raw-data rerun.

| Method | Correct damaged | Wrong damaged | Damaged abstained | Healthy false | Healthy abstained |
|---|---:|---:|---:|---:|---:|
| Direct fundamental | 7 | 15 | 80 | 2 | 15 |
| Envelope fundamental | 0 | 2 | 100 | 0 | 17 |

| Nominal Hz | Direct correct / wrong / abstained | Envelope correct / wrong / abstained | Direct / envelope healthy false |
|---|---|---|---|
| 100 | 1 / 0 / 23 | 0 / 0 / 24 | 0 / 0 |
| 200 | 4 / 5 / 15 | 0 / 0 / 24 | 2 / 0 |
| 300 | 1 / 4 / 19 | 0 / 0 / 24 | 0 / 0 |
| 400 | 1 / 2 / 15 | 0 / 1 / 17 | 0 / 0 |
| 500 | 0 / 4 / 8 | 0 / 1 / 11 | 0 / 0 |

The direct fundamental method correctly labels 7/102 damaged recordings, with 15 incorrect among 22 accepted damaged suggestions. Envelope processing labels two damaged recordings incorrectly and none correctly. Its lower false-suggestion counts come with much lower coverage; no diagnostic benefit is demonstrated. The result does not establish that envelope analysis generally fails or isolate the cause (nominal speed, carrier choice, load, slip, geometry and signal propagation remain unresolved). It does not justify tuning on these same 119 records for independent performance claims. Close this spectral development branch of investigation for now; reconsider only with a justified new physical protocol or measured speed evidence. The original negative result remains unchanged. Condition-aware novelty detection is a separate outstanding comparison.


## Repeat-run consistency check and condition execution

Both retained ZIP artifacts (15377181960 and 15379240757) were downloaded and hashed locally; their digests matched the GitHub artifact metadata recorded above. Both contain the same 119 unique baseline recording identities. All 119 baseline binary alarm decisions agree; the maximum relative absolute difference in squared-distance scores is 5.82e-14 (maximum absolute difference 8.08e-10). The five calibration thresholds also differ only at floating-point scale. The original order_report.json is byte-identical across the runs (SHA-256 `70455bdaa034cc8761e36dc97e31732dd9c3f99fdceeeafec1caccbc7b346717`). This is repeat-execution consistency on the same data, not independent validation. The envelope report (SHA-256 `c49f4084a994f0de25bd02d0f8eaaa4bda066ba1ed315bc6eb85bbeb51aa95dd`) covers the same record identities. Both accepted envelope suggestions were wrong outer-race suggestions on inner-race damaged recordings, C3A_400_000_1.mat and C2A_500_000_1.mat. Of the damaged recordings, both fundamental methods flagged two, the direct method alone flagged 20, and neither flagged 80. Neither accepted envelope suggestion was outside the direct method's flagged set.

The completed envelope run frees the acquisition runner. To execute the outstanding condition experiment despite the unavailable manual dispatch operation in the current connector, permit a push trigger **only on the existing DIRG workflow configuration file**; this trigger selects condition only. Ordinary source edits still do not trigger large downloads. Manual selection of all four modes and serialization remain available. This change initiates the condition comparison without an additional workflow or changes to model parameters. A real-data condition result is not yet claimed.

## Completed condition-residual comparison and DIRG closeout (30 November 2026)

[Workflow 46421583134](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46421583134), revision `9f62cd3cf6536af47c19b0438bc9b9ad62e9da54`, succeeded. The [condition artifact](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46421583134/artifacts/15378708624) ZIP SHA-256 was independently checked against the published digest `d1ccf972bf1fe258cbd9b3fdf8bb2c6162a3ea5a00788284e22d0437514a9c36`; the contained condition_report.json SHA-256 is `4c3ef83b637b314808e6f0439f4d0e6e48451c30010ae9607c51d3c7709aff0a`. Local JSON reaggregation confirmed the complete 119-record population, matching source archive hash and record metadata, and all 119 original baseline alarm decisions (maximum absolute score difference 9.97e-10). This is same-data repeat execution, not a new independent cohort.

| Method | Damaged detected | Damaged missed | Healthy false | Healthy clear |
|---|---:|---:|---:|---:|
| Original baseline | 71 | 31 | 8 | 9 |
| Condition residual | 69 | 33 | 8 | 9 |

| Nominal Hz | Baseline damage flags | Residual damage flags | Baseline / residual healthy false |
|---|---:|---:|---|
| 100 | 8/24 | 7/24 | 0/4 / 0/4 |
| 200 | 10/24 | 10/24 | 2/4 / 2/4 |
| 300 | 23/24 | 22/24 | 1/4 / 1/4 |
| 400 | 18/18 | 18/18 | 3/3 / 3/3 |
| 500 | 12/12 | 12/12 | 2/2 / 2/2 |

Paired damaged transitions: 69 both flag, two baseline only, zero residual only, 31 neither. Healthy transitions: eight both flag, zero baseline only, zero residual only, nine neither. The two lost detections were C4A_100_895_1.mat (roller) and C2A_300_901_1.mat (inner). The marginal range flags identify 70 records outside the training speed range and 12 outside the training load range, not a joint support test.

The condition-aware method reduces observed damage detection from 69.6% to 67.6% while leaving the healthy false-alarm fraction at 47.1%. Every healthy record at 400 and 500 Hz still alarms. No benefit is demonstrated for this fixed trend and calibration design. Neither the original nor the residual baseline establishes an acceptable operational alarm policy. The planned DIRG development scope is closed with negative findings. Retain the original methods and all follow-up outcomes; no further threshold or alpha selection on this observed cohort is justified as an independent evaluation. New physical work needs an explicitly justified question and calibrated instrumentation.

The [retained decision matrix](dirg_closeout/README.md) preserves all 119 record-level decisions across the original and follow-up comparisons separately from the frozen evidence registry. Its CSV bytes were verified against the local extraction before committing. Full numerical ZIPs remain necessary for scores and reasons.
