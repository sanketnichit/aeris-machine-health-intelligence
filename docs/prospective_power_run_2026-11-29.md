# Hypothetical feasibility run — 29 November 2026

Source revision `63031daf7a75b06edb3390bffe8788dac59e3a36`. The [planning workflow](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46274147537) completed successfully; its job logs report 41 focused tests passing and 7,200 simulated trials. [Application CI](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46274147590) reports 491 tests passing. Counts below are re-expressed from job logs, not independently rerun or physical results.

| Evaluation specimens | Illustrative passes | Weak effect | High dependence | Missing reference | Coverage loss | Null |
|---:|---:|---:|---:|---:|---:|---:|
| 15 | 21 | 0 | 0 | 4 | 0 | 0 |
| 30 | 79 | 0 | 6 | 8 | 0 | 0 |
| 45 | 100 | 0 | 20 | 2 | 0 | 0 |
| 60 | 119 | 7 | 41 | 6 | 0 | 2 |
| 90 | 147 | 15 | 50 | 1 | 0 | 3 |
| 120 | 166 | 40 | 47 | 1 | 0 | 2 |

Each cell counts passes out of 200 invented trials. See [planning assumptions](prospective_power_planning.md). Under the illustrative model 60 specimens pass 59.5% of trials and 120 pass 83%; these fractions are not a final sample-size determination. The null scenario is a limited check, not validated type-I error control. The planning artifact contains fuller results; this document does not register new research evidence. The practical priority is an independently calibrated pilot, not enrollment of 120 bearings on the basis of invented probabilities.
