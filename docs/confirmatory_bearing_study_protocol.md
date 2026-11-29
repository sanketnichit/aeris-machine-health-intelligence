# Prospective bearing diagnostic validation — protocol draft 0.1

Prepared 29 November 2026. Status: proposed, not preregistered, not approved by a laboratory, and not executed. This design follows the [working manuscript v0.3](manuscript/manuscript_v0.3.md) and [internal review](manuscript_review_2026-11-29.md). It is separate from the frozen v0.2.0 experiments. The protocol requires author and independent laboratory review before any confirmatory data acquisition. No access to equipment, specimens or funding is assumed.

## 1. Questions and claims

Primary question: does including independently justified common-mode speed error in the feasible-reference guard reduce accepted suggestions with unsupported reference assumptions compared with the same guard assuming zero shared error, without an unacceptable reduction in correct damaged-bearing suggestions?

Secondary questions: does the guard agree with an independent point-rule evaluation at the calibrated reference; how many incorrect suggestions occur on healthy and damaged bearings; how do results vary by specimen, fault class and operating condition? Reference containment, decision invariance and label correctness remain different endpoints. The study is not intended to establish operational safety or a general probabilistic guarantee.

## 2. Equipment and measurement chain

Use an existing supervised bearing test rig with rated speed/load limits, guarding and emergency stop. A qualified laboratory must approve the setup and source specimens with documented fault labels; no improvised fault creation or unattended operation is required.

- Two speed indication chains, P and S, with documented sensor type, clock, processing, placement, shared components and relative-error budget. Different devices are not automatically independent.
- An independent, traceably calibrated speed reference, with a separate measurement/timebase chain where practical, documented calibration date and uncertainty/coverage convention. Its values and uncertainty interval are reserved for evaluation, not supplied to the candidate diagnostic methods.
- A vibration acquisition chain with calibrated sensitivity, sample-clock characterization, anti-alias filtering, measured sampling rate and synchronization to all speed readings. Record latency, dropout, clipping, operating speed, load and ambient conditions.
- Document bearing geometry, contact-angle assumptions and their uncertainties using verified manufacturer information. Exclude geometry or nonstationarity outside the frozen scalar-model applicability domain by a predefined rule; report these as unavailable, not healthy.
- Match the archived spectral rule's intended frequency support. Proposed vibration sampling is at least 25.6 kHz with suitable anti-alias filtering, then the frozen 12 kHz preprocessing. Use at least four valid 8192-sample windows after resampling, at stable speed. Final acquisition settings are approved during pilot calibration.

## 3. Calibration before testing

Record repeated speed measurements against the reference across the planned speed/load envelope, including warm-up, drift and remounting conditions. Define shared and channel-specific error budgets C, A and B from documented physical dependencies, traceable uncertainty and conservative engineering limits; all bounds are nonnegative, A+C<1 and B+C<1. Residual maxima or standard deviations from a finite calibration series are not proof of deterministic bounds. Report how the shared and channel-specific components were justified and whether decomposition is identifiable. If not identifiable, do not claim calibrated shared-error coverage: report a conservative sensitivity study or stop the confirmatory arm.

Use a reference interval J=[R_low,R_high] with its calibration uncertainty explicitly stated. J is not guaranteed to contain the actual speed unless the underlying bound warrants that assertion. Compare each feasible set I (in speed units, not normalized t) with J: full containment J subset I, definite exclusion I intersect J empty, and partial overlap otherwise. Empty I is a separate conflict state. Do not silently resolve partial overlap using a midpoint. Reference-unavailable records remain unavailable. Report the size of each category and sensitivity to reference uncertainty.

## 4. Populations and sample size

Provisional pilot: nine specimens (three healthy, three inner-race damaged, three outer-race damaged). Provisional independent evaluation: 60 additional specimens, 20 per class. Use four approved operating conditions (two speeds by two loads), two recordings per condition, for eight planned records per specimen and 480 planned evaluation records. The specimen is the analysis cluster, not the recording, spectral window or perturbation. Record manufacturing lot, acquisition session and rig identity; shared batches can induce further dependence.

Pilot specimens are permanently excluded from evaluation. No specimens previously used for CWRU, MFPT, Paderborn or other development studies qualify as prospective specimens. Select eligible bearings before evaluating methods. Use randomly ordered specimen IDs and randomized feasible condition order, with documented thermal stabilization and safe operating constraints. Blind method evaluators to fault labels and reference data until all outputs are locked. Keep label provenance independent of model predictions.

The 60-specimen target is a planning number, not a power calculation. Before enrollment, use pilot estimates of specimen-level paired differences and their dispersion (or conservative sensitivity assumptions), class balance, expected missingness and jointly agreed effect margins to simulate joint decision power. Freeze the resulting sample size and a maximum recruitment limit, with no optional stopping on outcomes. If the budget cannot support the design, designate the study exploratory before seeing evaluation results. Pilot data cannot establish generalizable performance or substitute for a confirmatory cohort.

## 5. Comparators and frozen procedure

Use the same vibration samples, preprocessing, geometry, diagnostic scores and fixed spectral thresholds for all methods. Freeze the archived point-rule score floor 0.00974446327636002, relative margin 0.8, unique winner requirement, 12 kHz resampling, first four 8192-sample windows, fourth-order 2–5 kHz bandpass, three harmonic bands and 4096-cell guard limit. Confirm exact implementation revision, numerical boundary behavior and applicability in the pilot; any method changes require a new documented version before evaluation. No tuning using evaluation labels.

1. Point rule with primary speed P (no interval guard).
2. Two-channel guard with C=0 and the same channel-specific A and B as method 3 (primary comparator).
3. Two-channel guard with justified shared C and channel-specific A and B (candidate).
4. Reference point rule using the independently calibrated reference as an evaluation-only diagnostic control, never a deployable competitor.
5. Optional matched published uncertainty-aware method only if its implementation, data requirements, version and thresholds can be frozen before evaluation. If absent, restrict comparison claims to methods 1–4 and do not claim superiority to the literature.

All methods produce a fault suggestion, abstention, reference conflict, unavailable or invalid-input state as applicable. Abstention is never a healthy diagnosis. Numerical budget exhaustion produces abstention. The point rule has no reference set; do not compare its reference-containment endpoint as though it did.

## 6. Measurement-error arms

Primary arm: actual observed paired indications with independently fixed bounds. The same acquisition is evaluated by every method. If the natural arm has no measurable shared errors or definite reference exclusions in the comparator, the study may be uninformative for the primary superiority question.

Separate controlled stress arm: inject documented shared and channel-specific perturbations into copies of metadata, not into unsafe rig controls; record the perturbation and retain untouched waveforms. Use a pilot-approved, frozen balanced grid including no perturbation, shared-only positive/negative perturbations, channel-only perturbations and out-of-bound cases. Prespecify levels relative to the calibrated budgets, including 0, half-bound, full-bound and above-bound where physically meaningful. Treat these repeated copies as within-specimen sensitivity checks, not additional independent specimens. Any physically introduced clock/scale error requires a separate approved measurement-chain procedure; digitally injected error is not a physical calibration result. Do not pool the natural and artificial arms to rescue a negative primary result.

## 7. Endpoints and decision rule

Analysis population: all scheduled eligible evaluation recordings, with acquisition failures and reference-unavailable observations disclosed. Aggregate recording fractions within specimen first, then average across specimens with the planned balanced class composition; report observed counts as well. For reference comparisons report full, partial, disjoint and conflict counts. Primary comparisons are paired on records with an interpretable reference, with missing-reference rates and best/worst-case sensitivity bounds over all scheduled records; if more than 5% of scheduled records lack an interpretable reference, label the primary conclusion inconclusive unless the prespecified missingness sensitivity establishes the same conclusion.

Co-primary endpoints for method 3 versus method 2:

- Definite unsupported acceptance: accepted fault suggestions whose nonempty reference set is disjoint from J, divided by all reference-evaluable scheduled assessments. Also report the conservative endpoint counting accepted partial overlaps as potentially unsupported.
- Correct fault suggestion coverage: correct fault suggestions divided by all scheduled damaged-bearing assessments, counting unavailable and abstention as no correct suggestion.

Proposed joint success rule (margins are planning choices requiring author/laboratory approval before registration): the upper one-sided 95% confidence limit for candidate minus comparator definite unsupported acceptance must be below zero; the lower one-sided 95% limit for candidate minus comparator correct fault coverage must exceed -0.10 (10 percentage points); and the lower one-sided 95% limit for absolute candidate correct fault coverage must exceed 0.30. Require all three conditions together (intersection-union decision); disclose actual effect sizes and two-sided intervals. Do not substitute a favorable stress-arm result. If the primary event rate is zero or the uncertainty method degenerates, report inability to demonstrate superiority, not a pass based on equality. Report sensitivity to reference overlap classification; a material contradiction makes the interpretation uncertain.

Secondary endpoints: incorrect accepted suggestions on damaged specimens / accepted damaged suggestions; healthy false suggestions / scheduled healthy assessments; all incorrect suggestions / all suggestions (including healthy); correct fault coverage by class; acceptance/abstention/conflict/unavailable rates; paired disagreement with reference point rule; interval widths; measured computational latency. For zero accepted suggestions, retained error is undefined. Report per-specimen summaries and condition breakdowns; secondary comparisons are exploratory unless a multiplicity plan is frozen.

Use a paired stratified specimen-cluster bootstrap with 10,000 resamples and seed 20261129 as the proposed analysis; resample whole specimens within class, preserving all conditions, repeated records and paired method outputs. For rare or degenerate endpoints, predefine a valid conservative interval procedure with statistical review before registration; do not treat zero-width bootstrap intervals as evidence of certainty. If sampling dependence across rigs or lots is substantial, revise clustering before registration. No confidence interval over the 480 records as if independent. Balanced experimental class prevalence does not estimate field predictive value.

## 8. Negative results and stopping rules

Stop acquisition for safety violations, instrumentation faults or invalid calibration under laboratory rules, independently of diagnostic outcomes. Retain failure logs, deviations and missingness. A method with no accepted suggestions fails the absolute coverage criterion. A guard that reduces unsupported acceptance only by excessive rejection fails the joint criterion. Reference inconsistency, invalid budgets, poor transfer or wide uncertainty are meaningful outcomes. Do not retune and relabel the same cohort as independent. Any post-registration deviation is dated and distinguished from the primary analysis.

## 9. Reproducibility and release

Before evaluation, lock the protocol, consent/permissions as applicable, rig and calibration records, sample-size justification, inclusion/exclusion rules, randomization schedule hash, evaluation code revision, software environment, method parameters, analysis script and unblinding procedure. Use a dated immutable registration (for example a versioned public protocol after rights review). Store raw acquisitions, labels and references separately with controlled access. Hash source files and record specimen/condition/session/record IDs, sensor and reference values, intervals and calibration identifiers, outcomes, method revision, QC status, and timing. Keep test labels and reference results inaccessible to method selection until predictions are hashed and locked.

Preserve all historical evidence and Zenodo v0.2.0. New data and derived results are not publicly redistributed without documented ownership/licensing approval. Publish a complete positive, negative or inconclusive report with permitted artifacts and independent reviewer access arrangements. No new data, power analysis, calibration, comparator implementation or physical validation is supplied by this draft.

## 10. Gates before the study starts

1. Author and laboratory partner approve feasibility, safety, specimen provenance and data rights.
2. Calibration pilot establishes or rejects a defensible error model and reference uncertainty treatment.
3. Pilot-only development resolves software/numerical guard verification, comparator readiness and acquisition QC.
4. Statistician or qualified reviewer approves endpoints, margins, sample size, rare-event intervals and missingness rules.
5. Freeze and register the complete protocol and analysis code before confirmatory acquisition, and preserve a separate untouched evaluation cohort.
6. Acquire, lock, unblind and analyze once; document any deviations.

Until these gates are met, describe this work as a prospective protocol draft, not an ongoing or completed experiment.
