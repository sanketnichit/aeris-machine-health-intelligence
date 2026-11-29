# AERIS Runbook

Local commands for running the benchmark and dashboard. For Compose, API authentication and backup instructions, see the [quickstart](docs/quickstart.md).

## 1. Python environment

The validation environment uses Python 3.12.

On Windows PowerShell:

    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

On Linux x86_64 with CPython 3.12, the verified alternative is:

    python -m pip install --only-binary=:all: --require-hashes -r requirements-linux-x86_64-py312.lock

## 2. Dataset

The AI4I 2020 CSV should be here:

    data/ai4i2020.csv

The dataset is not committed to the repo. The easiest setup is:

    python scripts/download_dataset.py

The script checks the CSV header before saving it.

## 3. Main pipeline

Run these from the repository root:

    python src/validate_data.py
    python src/eda.py
    python src/train_baseline.py
    python src/risk_model.py
    python src/explain_model.py

The main model code lives in src/. The Streamlit app uses the same feature and model definitions rather than a separate version of the pipeline.

## 4. Extra experiments

The extended-validation/ folder contains supporting experiments for the original benchmark:

    python extended-validation/src/model_comparison.py
    python extended-validation/src/feature_ablation.py
    python extended-validation/src/evaluate_thresholds.py
    python extended-validation/src/uncertainty_audit.py
    python extended-validation/src/split_sensitivity.py
    python extended-validation/src/error_analysis.py
    python extended-validation/src/feature_stability.py
    python extended-validation/src/calibration_audit.py
    python extended-validation/src/failure_mode_attribution.py

These are separate from the main inference path so that the core project stays easier to follow.

## 5. Tests

    pytest -q

GitHub Actions also verifies the registered evidence, compiles Python sources, checks lint and records branch coverage. The container, browser and reliability workloads have separate workflows.

## 6. Streamlit app

    streamlit run app.py

The AI4I workspace trains its model bundle on first use and retains it in memory for the running Streamlit process. The research workspace uses registered evidence without training.

## Reporting

Record the dataset, split, threshold and main limitation with each model result. The current risk script writes `reports/risk_model_recheck.md` separately from the original report. The AI4I dataset is synthetic, so benchmark results should not be presented as real factory performance.
