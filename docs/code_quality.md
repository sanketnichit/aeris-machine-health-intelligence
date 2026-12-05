# Code quality checks

The code-quality workflow checks Python syntax and undefined names with Ruff and runs the tests with branch coverage. It saves the coverage report and formatting inventory as workflow artifacts.

To run the checks locally after installing the application dependencies:

```bash
python -m pip install ruff==0.11.13 coverage==7.13.3
python -m ruff check --select E9,F63,F7,F82 app.py src research scripts tests extended-validation/src
python -m coverage run --branch --source=src,research -m pytest -q
python -m coverage report -m
```

The initial formatting report is informational. Format files in small reviewed changes rather than rewriting historical experiment scripts in bulk. The coverage report is a baseline, not a scientific validation result or a minimum coverage guarantee. Historical workflows and archived source revisions remain intact.

## Baseline (29 November 2026)

[Code-quality run 46266062330](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46266062330), revision a07b7a64867d2a72f4d0b37c5375b05781e97488: 441 tests passed, three warnings; combined statement/branch coverage across src and research was 65%. Ruff reported 184 files requiring formatting and 10 already formatted. API and telemetry-store coverage were 77% and 85%, respectively. These values apply only to the cited revision.

The API and telemetry-store formatting patch was generated and checked for AST equivalence in [run 46266385286](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46266385286). That run passed 448 tests; API coverage reached 79%, telemetry-store coverage was 85%, and overall coverage was 65%. The reviewed patch is applied to the two modules and their formatting is now enforced by CI. Historical experiment scripts are unchanged.

The telemetry validation, incidents, monitoring worker and monitoring rules formatting patch passed AST equivalence in [run 46271226910](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46271226910). It has been applied and is enforced alongside the API and storage formatting. CI also checks relative inline links in the top-level guides, research index and top-level docs; it does not check remote URLs or heading anchors.

## Final retrospective snapshot (30 November 2026)

[Code-quality run 46424572412](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46424572412) on `7e0f20b95b49906bfd8ae394cbc1cc0f9e28d393` passed 573 tests with three warnings, checked relative inline links in 46 maintained Markdown files, and reported combined statement/branch coverage of 68% across src and research. This is not exhaustive link, security or test coverage. See [project closeout](project_closeout.md) for the independent scopes of the checks.
