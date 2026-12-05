# Maintenance review — 29 November 2026

The maintenance work following revision `12642bb78902eaabf16260b77dfe46ccd66caebb` addresses the automated repository review. At revision `d2c04fcce72a92fe2d8fb97d3db030ac9463fbac`, the repository had 426 tracked blobs. Comparing Git blob identifiers against the baseline found no changes to the 74 files in research/evidence, docs/manuscript and the research protocol files. The only changed file under research/ was the package initializer. This is a content comparison, not independent scientific replication.

## Verification records

| Check | Result and run |
|---|---|
| Main CI | [Passed](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46270275890) |
| Code quality | [Passed](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46270275831) |
| Dependency hash lock | [Passed](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46268733582) |
| Dependency advisory scan after upgrades | [Passed](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46265834497) |
| Container and reliability | [Container](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46268733531), [reliability](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46268733602) passed |
| Paderborn and MFPT shared workflow changes | All 5 and 10 respective experiment workflows passed |

The code now requires a token for non-loopback API binds, avoids persistent pickle deserialization, caches evidence metadata with bounded freshness, and compares calibration methods within training folds while retaining the archived sigmoid primary. The dependency lock is specific to Linux x86_64 and CPython 3.12. The last verified offline installation passed 449 tests.

## Open work

- Formatting is enforced for the API and storage modules; remaining formatting is staged in reviewed batches. Coverage is not complete.
- Other research workflows retain their individual experiment settings. Only verified duplicate setup has been shared.
- [Evidence rights inventory](evidence_rights_inventory.md): dataset redistribution clarification is outstanding. Neither a notice nor passing CI establishes permission.
- The manuscript and experimental conclusions still need independent academic review and prospective physical validation. Automated review and successful reruns are not peer review.

The published software archives and their DOI records are separate from these maintenance changes.

## Final review boundary (5 December 2026)

The [closeout](project_closeout.md) records the latest audited source snapshot and completed retrospective research scope. Maintenance history is retained; do not use its earlier test counts as the current baseline. Future changes should be limited to justified defect/security fixes, rights corrections or separately approved research. No fresh security scan or hardware review is claimed here.
