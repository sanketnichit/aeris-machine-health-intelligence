# Matched reference-model comparison — development design

29 November 2026. Companion to the [prospective study protocol](confirmatory_bearing_study_protocol.md) and [literature screening](manuscript/literature_screening.md). This is a proposed additional comparison, not an amendment to a registered protocol, an independent study, or a new experimental result.

The published literature already addresses correlated bounded errors (Ragot 2022, [DOI](https://doi.org/10.20517/ces.2022.13)), uncertain speed in bearing diagnosis, interval spectral estimation, and selective diagnosis. The existing zero-common control changes both the error model and total error allowances. A fairer mechanistic comparison also holds the marginal bounds fixed.

For positive primary/secondary readings P,S and nonnegative A,B,C with A+C and B+C less than one:

- Primary-total control: I_P = [P/(1+A+C), P/(1-A-C)].
- Marginal-total control: I_M = I_P intersect [S/(1+B+C), S/(1-B-C)]. It uses the same total allowances as the shared model, but does not enforce a single latent shared error.
- Zero-common control: the existing shared model at C=0 with individual bounds A,B unchanged. This is a deliberately misspecified sensitivity control when common error is present, not the strongest fair comparator.
- Shared model: I_C = I_M intersect [abs(S-P)/(A+B), infinity) if A+B>0. When A+B=0, equality of P,S is required.

Empty intervals remain conflicts. In exact arithmetic, I_0 is a subset of I_C, I_C a subset of I_M, and I_M a subset of I_P. This follows from dropping constraints; equality is possible. The exact shared model can reject an apparently compatible marginal intersection or narrow its lower endpoint. At P=S the differential constraint is redundant. Consequently, correcting identical shared bias by adding C is not by itself evidence of an advantage over the matched marginal-total control.

Example: P=100, S=102, A=B=0.005, C=0.03. Marginal overlap is nonempty and contains 100, but the shared model is infeasible: its individual error difference would require R>=200, outside the marginal interval. This is a conflict under assumed bounds, not proof of sensor malfunction.

## Executable set-level audit

Run from the repository root:

```bash
python -m research.prospective_reference_comparison
python -m pytest -q tests/test_prospective_reference_comparison.py
```

The fixed grid comprises P,S independently taking integer values 95 through 105, A,B independently in {0,0.005,0.01}, and C in {0,0.01,0.03,0.05}: 4,356 cases. Reference R=100 is an artificial anchor. The audit counts conflict, containment and nonempty exclusion; checks the exact nesting relationships; and compares the shared-set containment of R to a direct intersection of the three admissible latent-error intervals at R. Counts are deterministic grid properties, not probabilities or independent observations. The script reuses the exact-rational oracle, not the archived numerical spectral guard.

## Set-level results and synthetic spectral comparison

A separate integer-rational reaggregation of the exact grid yielded 140 nonempty strict tightenings and 1,880 marginal-nonempty/shared-conflict cases. Shared-set counts were 496 containing the artificial reference, 376 nonempty excluding it and 3,484 conflicts. Marginal-total counts were 1,764 containing, 988 nonempty excluding and 1,604 conflicts. These counts depend on the chosen grid and are not observed frequencies. The new regression test pins the shared counts.

Run `python -m research.prospective_reference_comparison --spectral` for the small synthetic waveform audit. It generates 18 amplitude-modulated signals directly at 12 kHz (three speeds, three labels, two noise levels), uses four frozen windows per waveform and applies three indication scenarios to each spectrum (54 paired cases). It does not test the 25.6 kHz raw intake or constitute a physical bearing model. The healthy-labelled signals are arbitrary off-order modulation, not measured healthy behavior. All four set-based arms share the same verifier and scale-conversion policy, with an outward-rounded scale conversion and anchor check; this is not certified interval arithmetic. No thresholds are fitted. The point rule is recorded separately. This is an offline exploratory comparison, not a change to the prospective paired analyzer or its primary endpoint. A future physical comparison should include the independent evaluation-only reference point control. Give marginal and shared methods identical P,S,A,B,C and waveform inputs. Use a single reviewed implementation of the spectral stability test for these set-based arms. Record interval widths, conflicts, invalids, accepted and withheld suggestions, supported and unsupported acceptance, healthy false suggestions, and correct damaged-bearing coverage. Preserve all method-specific failure states. Evaluate paired outcomes per specimen; do not choose thresholds on evaluation results.

With fixed spectra and exact decisions, a stable nonabstaining winner on a larger nonempty set must remain stable on a contained nonempty set. The conservative numerical guard need not achieve that ideal due to computational limits and sufficient rather than necessary checks. Therefore separately compare set tightening and actual diagnostic coverage, and investigate numerical disagreements rather than interpreting them as clinical or industrial advantages. A narrower reference set also need not produce a correct fault label.

Any addition to the proposed prospective primary comparison requires author/laboratory/statistical review before registration. This document neither changes the existing draft success rule nor declares a superior method. No published external method has been reproduced.

## Result reporting

The CI report preserves the complete synthetic case table and prints aggregate method outcomes and paired marginal-to-shared state transitions by indication scenario. The differential scenario deliberately violates the shared model at the injected reference; rejecting such a case is not proof that the marginal model excluded the true speed or produced a wrong fault label. The transition report separates these questions and counts any marginal acceptances with the reference still contained. Aligned and equal-bias scenarios have identical marginal and shared feasible sets by construction. These finite synthetic results cannot establish a benefit for real sensors or an independent bearing population. The CI artifact is a development report, not a registered evidence artifact or a release.


## Verified synthetic result, 29 November 2026

[CI run 46280375731](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46280375731), revision `2baa9eca54fb857da80a13e7088b819c8e603c72`, completed with 535 tests passing. The following counts are transcribed from the successful job log. The [full report artifact](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46280375731/artifacts/15317393885) has published ZIP SHA-256 `8cdd7308b5468318077b99afd6aef102954e16cac214806c1b45b7d742768c9f`; artifact retention applies.

| Method | Correct damaged | Unsupported accepted | Healthy false | Abstain | Conflict |
|---|---:|---:|---:|---:|---:|
| Primary-total | 20 | 0 | 0 | 34 | 0 |
| Marginal-total | 20 | 0 | 0 | 34 | 0 |
| Shared | 12 | 0 | 0 | 24 | 18 |
| Zero-common | 24 | 12 | 0 | 12 | 18 |

All accepted suggestions matched the synthetic damage labels; unsupported acceptance refers to injected reference exclusion, not wrong labels. Each method evaluates 54 cases (36 damaged, 18 healthy) from 18 reused synthetic waveforms. There were no invalids.

| Scenario | Marginal accepted → shared accepted | Marginal accepted → shared conflict | Marginal abstain → shared abstain | Marginal abstain → shared conflict |
|---|---:|---:|---:|---:|
| Aligned | 8 | 0 | 10 | 0 |
| Equal shared bias | 4 | 0 | 14 | 0 |
| Differential, shared model violated | 0 | 8 | 0 | 10 |

The injected reference remained in the marginal interval in all eight accepted-to-conflict cases. The shared guard rejected eight correct marginal suggestions under model violation; it did not reduce unsupported acceptance relative to the matched marginal control, which already had zero. Thus a benefit over the zero-common sensitivity control does not establish superiority over a fairer control. Both-accepted label disagreements were zero, not proof of real-world stability.

## Compatible unequal indications: exact worked example

A complementary algebraic case illustrates why model violation is not the only route to tightening. Let R=100, P=99.5, S=100.5, A=B=0.005, C=0.03. The generating errors c=0, e1=-0.005, e2=0.005 satisfy all bounds. The marginal set is [20100/207,19900/193], approximately [97.10145,103.10881]. The differential constraint requires R>=100, so the shared set is [100,19900/193]. Both contain the injected reference and the shared set is strictly narrower. This is an exact scalar example, not an additional waveform experiment or evidence that a tighter set improves fault decisions. A future calibrated study needs compatible unequal indications and explicit model-violation cases.
