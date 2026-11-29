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
