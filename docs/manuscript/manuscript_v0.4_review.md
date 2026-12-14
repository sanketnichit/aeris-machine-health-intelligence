# When sensor agreement is not enough: reference feasibility, decision stability and bearing fault diagnosis

**Working draft v0.4 — author and technical review draft. Public repository draft, not cleared for separate submission or further dissemination.** Author candidate: Sanket Nichit (ORCID 0009-0000-6993-7561). This draft supersedes no archived release or prior manuscript.

## Abstract

Agreement between rotational-speed indications does not establish their accuracy if they share systematic errors. We distinguish reference compatibility, stability of a fixed spectral rule, and correctness against recorded fault labels. An exact scalar projection gives the feasible reference under bounded shared and channel-specific relative errors. On 17 previously observed MFPT recordings, increasing an assumed common-error allowance from zero to 1% reduces accepted suggestions excluding the metadata reference from 74 to zero, but reduces correct damaged suggestions from 348 to 205 of 560 repeated assessments. A matched synthetic control with the same total error allowances reveals no diagnostic advantage for enforcing a shared latent error: the shared guard rejects eight correct marginal-control suggestions under deliberate model violation. Two timing interpretations of 68 Paderborn recordings agree on every decision, yet yield only six correct damaged suggestions and three healthy false suggestions. A separate exploratory transfer to 119 DIRG recordings with nominal rather than measured speed yields one correct and nine wrong nominal fault suggestions; the interval guards withhold all suggestions. A subsequent matched envelope comparison does not improve correct localization, and condition normalization leaves healthy false alarms unchanged while missing two additional damaged recordings. The results establish conditional mathematical properties and limitations of the evaluated rules, not calibrated uncertainty, generalizable diagnostic accuracy or industrial readiness.

## 1. Scope and related work

Rotational-speed error can displace characteristic fault-frequency windows relative to observed vibration peaks. Established bearing diagnosis uses envelope demodulation [9]. The Guide to the Expression of Uncertainty in Measurement [10] and VIM clause 2.47 [11] provide metrology context; their standard-uncertainty treatment is not the deterministic bounded model used here. Selective classification is an established approach to trading coverage against error [12]. Ragot [1] studies correlated additive and multiplicative uncertainties in model compatibility. Siddique et al. [2] explicitly address bearing-unit variability and rotational-speed uncertainty. Zhao et al. [3] distinguish support eligibility from selective acceptance under speed and source shift. Wheat et al. [4] and Vieira et al. [5] motivate explicit recording and specimen separation in vibration-data evaluation. We do not reproduce these external methods or claim a first bounded-error theory.

The contribution under review is an evidence-linked case study: show why a compatible reference, an invariant rule and a correct fault label are separate questions. Negative examples are part of that argument. This draft retains the original MFPT and Paderborn studies, adds a matched synthetic comparator, and places the DIRG follow-up in a separate development scope. It does not pool these heterogeneous populations.

## 2. Conditional reference feasibility

Let P,S,R>0 denote two indications and a reference, respectively. Let c be shared error, e1 and e2 individual errors:

P = R(1+c+e1), S = R(1+c+e2).

Assume A,B,C>=0, |e1|<=A, |e2|<=B, |c|<=C, A+C<1 and B+C<1. All bounds are assumed deterministic relative errors, not estimated probabilities. At a proposed R the common error must belong to all three intervals [-C,C], [P/R-1-A,P/R-1+A], and [S/R-1-B,S/R-1+B]. For three closed intervals on the real line pairwise intersection is necessary and sufficient for joint intersection. Their pairwise constraints give:

- Primary-total interval I_P = [P/(1+A+C), P/(1-A-C)].
- Marginal-total interval I_M = I_P intersect [S/(1+B+C), S/(1-B-C)].
- Shared interval I_C = I_M intersect [|S-P|/(A+B), infinity) for A+B>0. If A+B=0, require P=S and use I_M; otherwise the set is empty.
- Zero-common interval I_0 is obtained from the shared construction with C=0 and the same A,B.

The exact nesting is I_0 subset I_C subset I_M subset I_P. A nonempty set is a compatibility statement, not proof that the unknown true reference lies in it unless the actual errors satisfy the model. Empty sets are conflicts, not proof of a particular malfunction. An exact-rational polygon projection in the earlier manuscript checks 3,060 combinations (1,658 feasible and 1,402 infeasible); a separate 4,356-case set-level audit found 140 nonempty strict tightenings and 1,880 marginal-nonempty/shared-conflict cases. The grids are artificial, not probability distributions.

For a compatible unequal case, choose R=100, P=99.5, S=100.5, A=B=0.005, C=0.03. The marginal set is [20100/207,19900/193]; the shared set is [100,19900/193]. Both contain 100. Conversely, P=100,S=102 at the same bounds produces a nonempty marginal set but an empty shared set. A narrower interval need not yield a correct suggestion. At P=S the differential constraint is redundant, so admitting equal common bias is not evidence of advantage over matched marginal bounds.

## 3. Diagnostic rule and evidence design

The archived MFPT procedure uses four 8192-sample windows at 12 kHz, a fourth-order 2–5 kHz bandpass and Hilbert envelope, and median fractions of spectral power in bands at the first three harmonics of the inner, outer and twice-ball-spin orders. The half-width is two bins (approximately 2.93 Hz); a unique winner must exceed the frozen floor 0.00974446327636002 with relative margin at least 0.8. Otherwise withhold. The interval verifier uses guaranteed and possible bin masks, closed cells at bin-membership crossings, numerical slack and a 4096-cell budget. This is a sufficient numerical stability test, not certified interval arithmetic. Withholding is not a healthy diagnosis.

The pinned MFPT redistribution [13] supplies 17 previously observed recordings (14 damaged, three healthy) with artificial metadata-error scenarios, not physically measured paired indications. There are 40 scenarios per common bound, 560 damaged and 120 healthy assessments per bound. The Paderborn KAt-DataCenter benchmark [14] is evaluated at four conditions on 17 specimens, comparing nominal uniform timing with interpolation under a stored-timestamp interpretation; actual sample clock and geometry are unverified. Neither case is prospective.

The separate synthetic matched comparison applies identical spectra and thresholds to four reference-set arms over 18 generated waveforms and three indication scenarios. Aligned and equal-bias indications have identical shared and marginal feasible sets. The differential scenario deliberately violates the shared model at the injected reference. The DIRG archive [6,7] supplies 119 recordings of seven bearing conditions, five nominal shaft speeds and multiple loads. A full inventory correction preceded scoring. The archive lacks a measured shaft-speed reference. For its statistical baseline, exclude the test speed, calibrate on the lowest other speed and train on healthy recordings from the remaining three speeds; use 30 time-domain features and shrinkage Mahalanobis distance. The spectral study uses 25.6 kHz effective sampling, two radial channels, four windows, three geometry-derived order harmonics, 6.25 Hz tolerance and the inherited 0.8 margin. Its score floor is learned only from healthy calibration records. Compare nominal decisions and hypothetical 1%, 3% and 5% one-sided shortfalls. A subsequent post-result direct-versus-envelope comparison uses only fundamentals, retaining matched channels, windows, tolerance, calibration identities and separate representation-specific floors. The envelope carrier is 2–10 kHz. These are exploratory comparisons, not a reproduction of the source paper's statistical procedure.

## 4. Findings

### 4.1 MFPT reference support and coverage

| Assumed C | Correct damaged | Wrong damaged | Damaged abstentions | Healthy false | Feasible reference excluded | Accepted reference excluded |
|---|---:|---:|---:|---:|---:|---:|
| 0% | 348 | 0 | 212 | 0 | 170 | 74 |
| 1% | 205 | 0 | 355 | 0 | 68 | 0 |
| 5% | 0 | 0 | 560 | 0 | 0 | 0 |

The denominator is 560 damaged and 120 healthy assessments per row. At 1%, 45 of the initial 74 unsupported acceptances remain accepted with containment restored; 29 are withheld (21 with containment restored, eight without). The pooled correct coverage falls from 62.1% to 36.6%; at 5%, retained error is undefined. At 1%, inner and outer correct counts are 23/280 and 182/280 respectively. Across 72 scenario-bound combinations with valid declared decompositions, all 1,224 repeated comparisons contain the metadata reference. This is conditional containment under an artificial stress grid, not measured reference accuracy. See [archived v0.3](manuscript_v0.3.md) for full scenario definitions, figures and reaggregation provenance.

### 4.2 Matched synthetic comparison

| Method | Correct damaged | Unsupported acceptance | Healthy false | Abstain | Conflict |
|---|---:|---:|---:|---:|---:|
| Primary-total | 20 | 0 | 0 | 34 | 0 |
| Marginal-total | 20 | 0 | 0 | 34 | 0 |
| Shared | 12 | 0 | 0 | 24 | 18 |
| Zero-common | 24 | 12 | 0 | 12 | 18 |

Each arm covers 54 reused assessments, including 36 damaged and 18 healthy. All accepted labels matched the synthetic truth. Unsupported acceptance instead means the reference set excluded the injected reference. In the differential scenario, eight marginal acceptances (all containing the injected reference) become conflicts under the shared model. The other ten become conflicts from marginal abstention. No accepted-label disagreements occur in aligned or equal-bias scenarios. Enforcing a shared error therefore offers no observed reduction of unsupported acceptance versus marginal-total in this experiment. The zero-common comparator changes total allowances as well as shared structure; its disadvantage alone does not show an advantage over a fair matched control. See [matched comparison](../matched_reference_comparison.md).

### 4.3 Conditional Paderborn transfer

All 68 paired decisions agree: nine suggestions and 59 abstentions. Of 44 damaged recordings, six receive correct suggestions and 38 are withheld; of 24 healthy recordings, three receive false suggestions. Thus three of nine total suggestions are false, despite zero wrong accepted damaged labels. Three of eleven damaged specimens receive at least one correct suggestion. Timing agreement does not verify waveform equivalence, geometry, actual clock or validity. See [conditional findings](../../research/PADERBORN_CONDITIONAL_FINDINGS.md).

### 4.4 DIRG: negative nominal-speed transfer

| Diagnostic method | Correct damaged | Wrong damaged | Damaged abstentions | Healthy false |
|---|---:|---:|---:|---:|
| Original nominal spectrum | 1 | 9 | 92 | 1 |
| Original 1%, 3% or 5% shortfall guard (each) | 0 | 0 | 102 | 0 |
| Direct fundamental (follow-up) | 7 | 15 | 80 | 2 |
| Envelope fundamental (follow-up) | 0 | 2 | 100 | 0 |

Denominators: 102 damaged and 17 healthy recordings for each method. The original statistical novelty baseline detects 71 damaged recordings and flags eight healthy recordings; it does not localize faults. Every healthy recording at 400 and 500 Hz alarms. The nominal spectral method yields nine incorrect damaged suggestions, all outer-race labels despite no seeded outer-race class. The guard withholds every suggestion, including the one correct nominal suggestion. The matched fundamental follow-up likewise does not demonstrate useful localization. The completed repeated runs agree on all 119 statistical alarms and have byte-identical original spectral reports. Repeatability is not independent validation. The [DIRG protocol and results](../../research/DIRG_STATIONARY_PROTOCOL.md) and [development audit](../../research/DIRG_DEVELOPMENT_AUDIT.md) document the settings and artifacts. The condition-aware follow-up regresses healthy feature medians on fixed log nominal speed and load-cell voltage coordinates using ridge regression (alpha=1), then fits the same shrinkage covariance to training residuals and uses identical calibration and test identities. It detects 69/102 damaged recordings versus 71/102 for the unchanged baseline, with identical eight false alarms among 17 healthy recordings. Both methods alarm on all healthy recordings at the two highest nominal speeds. Paired records show two lost damage detections and no new detections or removed healthy alarms. The completed study provides no benefit for this particular condition-normalization design. The DIRG retrospective scope is closed.

## 5. Interpretation and limitations

Reference support, stability and label correctness must be reported separately. The scalar mathematics does not calibrate speed, identify faulty sensors, or bound geometry and slip. A sufficient numerical guard may abstain on decisions that are stable in exact arithmetic. Conversely a model-compatible interval can exclude the true reference if assumptions are wrong. Lower retained error with reduced coverage is not necessarily operational benefit; zero coverage makes retained error undefined. The matched control demonstrates why comparisons must hold total allowances constant when testing the shared structure itself.

The MFPT scenarios are repeated metadata perturbations; the synthetic waveforms are invented; Paderborn timing hypotheses share recordings; DIRG is a single rig with repeated conditions, unmeasured speed and a post-result representation change. None provides independent population error rates. Do not pool these counts, use independent-record confidence intervals, or attribute all errors to shared bias. The DIRG results do not establish that envelope diagnosis generally fails. Possible confounders include speed, load, slip, geometry and resonance. More tuning of observed cohorts would not provide an independent test.

The next scientific test requires independently traceable reference speed, justified measurement dependencies and bounds, qualified laboratory supervision, pilot and evaluation specimens separated before testing, matched marginal and shared controls, frozen scoring, and specimen-level paired outcomes. The [prospective draft](../confirmatory_bearing_study_protocol.md) and [review gates](../research_consolidation_2026-11-30.md) are not registered or executed. The primary contrast and sample size require independent review before enrollment.

## 6. Conclusion

The exact shared-error model identifies reference feasibility conditional on assumed bounds. The case studies show that improved compatibility, stable decisions and correct diagnoses are not interchangeable achievements. Existing matched synthetic and physical benchmark results do not demonstrate calibrated diagnostic superiority. A defensible contribution is the explicit, reproducible separation of these evidence questions and the documented limits of the fixed rules.

## Data, code and review status

The archived AERIS software release [8] contains historical evidence and protocols. The matched synthetic and DIRG experiments are subsequent development revisions, linked in their respective findings, not part of the released v0.2.0 archive. No raw source signals are redistributed here. Paderborn [14] is used under CC BY-NC 4.0; the dataset owner confirmed noncommercial academic use with required attribution on 13 December 2026. Specific MFPT and Paderborn derived-material distribution questions remain under review; see [rights inventory](../evidence_rights_inventory.md). This draft reports documented aggregate outcomes, including the completed condition-residual study; further dissemination requires author approval, source-rights clarification, complete citation review and independent technical review. AI tools assisted drafting, coding and analysis; author must verify every statement and complete accurate contribution, funding, affiliation and conflict declarations. No submission is made.

## References

1. Ragot, J. (2022). Guaranteed consistency between measurements and parameter systems with correlated additive and multiplicative uncertainties. Complex Engineering Systems 2, 10. https://doi.org/10.20517/ces.2022.13
2. Siddique, M. F., Wisal, M., Umar, M., Ali, S., Janjua, M. M., Khalid, H. M., Haneef, Z., and Akhtar, N. (2026). A Physics-Guided Statistical Framework for Bearing Fault Diagnosis Under Unit Variability and Rotational Speed Uncertainty. Machines 14, 1140. https://doi.org/10.3390/machines14101140
3. Zhao, B., Shan, D., Lou, C., Hu, Z., Zhu, T., and Zhang, F. (2026). Support-Bounded Confidence-First Selective Diagnosis of Bearing Faults Under Speed and Source Shifts. Processes 14, 3325. https://doi.org/10.3390/pr14203325
4. Wheat, L., von Mohrenschildt, M., Habibi, S., and Al-Ani, D. (2024). Impact of Data Leakage in Vibration Signals Used for Bearing Fault Diagnosis. IEEE Access 12, 169879–169895. https://doi.org/10.1109/ACCESS.2024.3497716
5. Vieira, J. P., Bauler, V. A., Rosa, R. K., and Silva, D. (2026). Towards a more realistic evaluation of machine learning models for bearing fault diagnosis. Mechanical Systems and Signal Processing. https://doi.org/10.1016/j.ymssp.2026.114640
6. Daga, A. P., Fasana, A., Marchesiello, S., Garibaldi, L. (2019). The Politecnico di Torino rolling bearing test rig: Description and analysis of open access data. Mechanical Systems and Signal Processing 120, 252–273. https://doi.org/10.1016/j.ymssp.2018.10.010
7. Garibaldi, L., Fasana, A., Marchesiello, S., Daga, A. P. (2019). The Politecnico di Torino rolling bearing test rig: description of the open-access data for vibration monitoring and diagnostics. Zenodo. https://doi.org/10.5281/zenodo.3559553
8. Nichit, S. (2026). AERIS: Machine Health Intelligence (Version 0.2.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24533914

9. Randall, R. B., and Antoni, J. (2011). Rolling element bearing diagnostics—A tutorial. Mechanical Systems and Signal Processing 25, 485–520. https://doi.org/10.1016/j.ymssp.2010.07.017
10. JCGM (2008). Evaluation of measurement data—Guide to the expression of uncertainty in measurement. JCGM 100:2008. https://doi.org/10.59161/jcgm100-2008e
11. JCGM. International vocabulary of metrology (VIM3), clause 2.47: Metrological compatibility of measurement results. https://jcgm.bipm.org/vim/en/2.47.html
12. El-Yaniv, R., and Wiener, Y. (2010). On the Foundations of Noise-free Selective Classification. Journal of Machine Learning Research 11, 1605–1641. https://jmlr.org/papers/v11/el-yaniv10a.html
13. Bechhoefer, E. (2013). MFPT bearing fault data, as distributed in the MathWorks RollingElementBearingFaultDiagnosis-Data repository, pinned revision d3efefb6ce84fa1ee6c0311f80f7c89cf903ad1d. https://github.com/mathworks/RollingElementBearingFaultDiagnosis-Data/tree/d3efefb6ce84fa1ee6c0311f80f7c89cf903ad1d . Dataset attribution and original date follow the existing release provenance; review original source attribution before submission.
14. Lessmeier, C., Kimotho, J. K., Zimmer, D., and Sextro, W. (2016). Condition Monitoring of Bearing Damage in Electromechanical Drive Systems by Using Motor Current Signals of Electric Motors: A Benchmark Data Set for Data-Driven Classification. PHM Society European Conference 3(1). https://doi.org/10.36001/phme.2016.v3i1.1577 . Dataset: Christian Lessmeier et al., KAt-DataCenter, Chair of Design and Drive Technology, Paderborn University, https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter .

See [reference audit](reference_audit_2026-11-30.md) for verification scope and outstanding items. No claim of exhaustive literature coverage or reproduction of external results.
