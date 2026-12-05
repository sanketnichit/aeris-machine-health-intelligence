# Project closeout — 5 December 2026

**Status: completed retrospective research prototype; maintenance-only by default.** This closes the planned research-development scope, not all open scientific questions. It is a repository reference snapshot and review handoff, not a new versioned release, paper submission, legal permission or safety certification.

## Audited source and acceptance evidence

The exact pre-closeout source revision is [7e0f20b95b49906bfd8ae394cbc1cc0f9e28d393](https://github.com/sanketnichit/aeris-machine-health-intelligence/tree/7e0f20b95b49906bfd8ae394cbc1cc0f9e28d393). The latest three workflows completed on 30 November 2026 at that revision. This review inspected their results and the current Git tree on 5 December; it did not rerun the application or every historical experiment.

| Check | Verified result |
|---|---|
| [Application CI](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46424572352) | 573 passed, 3 warnings; compilation and registered evidence verification passed |
| [Code quality](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46424572412) | 573 passed, 3 warnings; syntax and undefined-name checks passed; formatting checks for selected modules passed; 46 maintained Markdown files checked; combined statement/branch coverage 68% |
| [Manuscript artifact audit](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46424572403) | Archived-artifact retrieval, exact projection check (3,060 cases), and recording-level figures verified |
| Release evidence preservation | All 31 tracked research/evidence blobs from v0.2.0 match the current tree |
| Retained DIRG matrix | 119 distinct recording identities; reaggregation matches published original, envelope and condition counts |
| Tracked-tree inventory | 470 blobs, 220 Python files including 95 test files, 143 Markdown files; 2,640,299 tracked blob bytes, excluding Git history |
| Obvious generated clutter | No tracked paths matching the reviewed cache, virtual environment, local database, raw MAT/ZIP/RAR, pickle/joblib, temporary or backup-file patterns; no individual blob above 500,000 bytes |

The inventory is a path/size inspection, not a secret scanner, full license audit or line-by-line code review. The coverage and lint scopes are bounded. Remote links, live hosting, all dependencies, and current integration/browser behavior were not freshly verified in this closeout. Earlier integration and security verification records remain linked in [maintenance review](maintenance_review.md). No evidence or code was deleted just to reduce file count.

The closeout change updates documentation and navigation only. It preserves the audited executable source and numerical evidence. Its own verification is recorded by the subsequent GitHub checks, not inferred from prior successes.

## Research results that remain part of the record

- No universal forecasting winner or industrial diagnostic performance is established. See [scientific conclusions](../research/SCIENTIFIC_CONCLUSIONS.md).
- Shared-error reference compatibility is conditional mathematics. The matched synthetic comparison demonstrates no diagnostic superiority over marginal-total control.
- DIRG envelope localization gives zero correct damaged suggestions; the final residual comparator flags 69/102 damaged versus 71/102 for the original baseline and leaves all eight healthy false alarms unchanged. The [decision matrix](../research/dirg_closeout/README.md) is derived from three retained, checksum-pinned results.
- Paderborn and MFPT have documented limitations; do not treat reused recordings or hypothetical metadata perturbations as independent measurements.

## Presentation and reproduction

Use the [README](../README.md), [quickstart](quickstart.md), [demonstration guide](final_demonstration.md) and [academic review brief](manuscript/academic_review_brief.md). Cite published software using the [publication record](publication.md); for later research, identify the exact Git revision and experiment artifacts. The current [review manuscript](manuscript/manuscript_v0.4_review.md) is not submitted or peer reviewed. [Reference audit](manuscript/reference_audit_2026-11-30.md) and [review checklist](manuscript/v0.4_review_checklist.md) document remaining checks.

To reproduce the archived software, use the original release revision and pinned environment rather than substituting current main. For the audited main source, use the Linux x86_64 CPython 3.12 hash lock and run:

```bash
python -m research.verify_evidence
python -m pytest -q
```

DIRG result archives have separate SHA-256 pins. The offline audit command in the manuscript checklist can reaggregate all three reports without downloading raw data. Workflow artifacts can expire; the retained decision table preserves decisions but not all continuous scores.

## Maintenance boundary

Keep main as the maintained branch. Historical protocols, experiment workflows, candidate acceptance reports and manuscript versions are retained for provenance rather than deleted or merged for appearance. Do not rerun large acquisitions, add models, sweep thresholds or publish a new release merely to extend the completed scope. Allow necessary defect/security fixes and documented source-rights corrections; separately review any genuinely new research question and record the evidence required before proceeding.

Outstanding external gates: author and independent technical review, full source-text and attribution review, MFPT/Paderborn redistribution clarification, laboratory feasibility and independent calibration for any prospective study. The [laboratory handoff](laboratory_validation_handoff.md) is a proposal, not approval or access to instrumentation. No additional data, permissions, paper acceptance, or operational validation is claimed.

The existing software release tags and DOI metadata are not changed. This closure is a maintenance policy and commit reference, not a repository lock, new Git tag or archival publication.
