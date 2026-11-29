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

The workflow produces a proposed Ruff patch for the API and telemetry store. It checks AST equivalence and leaves the checkout unchanged; review the patch before applying it. No historical experiment scripts are reformatted by this process.
