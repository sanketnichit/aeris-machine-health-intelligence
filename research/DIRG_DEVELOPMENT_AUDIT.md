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
