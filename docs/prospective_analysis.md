# Prospective analysis implementation (synthetic only)

This is a development companion to the [protocol draft](confirmatory_bearing_study_protocol.md), not a registered analysis plan or physical result. The implementation lives in [research/prospective_bearing_analysis.py](../research/prospective_bearing_analysis.py). No archived evidence is read or modified.

From the repository root, with the test dependencies installed:

```bash
python -m pytest -q tests/test_prospective_bearing_analysis.py
python -c "import json, runpy; print(json.dumps(runpy.run_path('tests/test_prospective_bearing_analysis.py')['fixture']()))" > synthetic_fixture.json
python -m research.prospective_bearing_analysis synthetic_fixture.json > synthetic_report.json
```

All decisions in the generated fixture are invented. Its apparent success is only a check of reporting logic, not evidence for the proposed method. The CLI accepts only fixtures explicitly marked synthetic_fixture_only and natural (a synthetic stand-in for the natural arm). Do not relabel real data to bypass the restriction.

## Input contract

The JSON object contains scope, arm, a/b/c relative error budgets, calibration_id, a specimen-to-class mapping (healthy, inner, outer), pilot_ids, conditions, repeats, and records. Each scheduled specimen/condition/repeat combination must appear exactly once, including acquisition failures. Each record contains specimen, condition, repeat, calibration_id, acquired, p, s, reference (a positive ordered interval or null), and decisions. The four methods are point, zero_common, shared and reference_control; each decision contains state and label (inner, outer or ball only for accepted, null otherwise). A failed acquisition has null measurements and unavailable decisions. The test fixture provides a complete working schema.

The exact-rational reference calculation is an independent algebraic oracle applied to decimal representations of supplied speeds/bounds. It is not a verification of the production floating-point spectral guard. The module validates state consistency, not spectral decisions. Calibration identifiers are checked for consistency, not authenticity or traceability. The study contract does not yet store instrument certificates, raw acquisition hashes, blind label locks, method revision, latency or separate rig/lot identifiers.

## Output and limitations

JSON includes per-method counts, class, condition and specimen summaries, reference-set relations, paired specimen-stratified bootstrap summaries, missing-reference sensitivity bounds, disagreement with reference-control suggestions, and a synthetic-only pass/fail/inconclusive status. Bootstrap point estimates weight the classes equally and specimens equally within class; coverage uses damaged classes only. Pooled method summaries use recording counts and may differ under imbalance. The proposed bootstrap uses 10,000 draws by default and seed 20261129; smaller draw counts are available for fixture tests, not inference. Degenerate intervals or sparse nonzero contributions block a synthetic pass; this draft heuristic is not a validated rare-event confidence procedure. The decision gate is stricter than the draft protocol for missingness and partial-overlap sensitivity and may return inconclusive even when a different justified final analysis would not. A statistical reviewer must approve the final procedure, margins, power calculation, clustering and rare-event intervals before registration.

No automated acquisition, spectral execution, physical calibration, stress-arm evaluation, statistical power analysis, or real-study authorization is implemented. These are separate prerequisites, not completed work. The report always sets confirmatory_authorized to false.
