# AERIS: Machine Health Intelligence

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24533914.svg)](https://doi.org/10.5281/zenodo.24533914) [![Code license: MIT](https://img.shields.io/badge/Code%20license-MIT-blue.svg)](LICENSE)

AERIS is a predictive-maintenance research prototype that started as a B.Tech project using the AI4I 2020 dataset. It now includes remaining useful life (RUL) forecasting, bearing vibration analysis, uncertainty-aware diagnostics and a local telemetry dashboard.

The project compares methods across simulated and laboratory datasets, including cases where a method fails to transfer or where the available evidence is insufficient to make a diagnosis.

[Live demo](https://aeris-machine-health-intelligence.streamlit.app/) · [Release v0.2.0](https://github.com/sanketnichit/aeris-machine-health-intelligence/releases/tag/v0.2.0) · [Zenodo archive](https://doi.org/10.5281/zenodo.24533914) · [Quickstart](docs/quickstart.md) · [Architecture](docs/architecture.md)

**Licensing scope:** MIT covers the original project code, not third-party datasets or protected derived material. MFPT and Paderborn evidence remains subject to applicable source terms. The Paderborn dataset owner confirmed noncommercial academic use with attribution on 13 December 2026; specific derived-material redistribution clarification remains outstanding for both sources. See [dataset terms](DATA_LICENSE.md) and the [evidence rights inventory](docs/evidence_rights_inventory.md).

AI tools were used in development, testing and documentation. See the [publication record](docs/publication.md) for development provenance and research scope.

## Project status

The current retrospective research program is closed. The [final review and maintenance boundary](docs/project_closeout.md) identifies the audited source revision, verification results, preserved evidence and outstanding external validation requirements. For academic review, start with the [research brief](docs/manuscript/academic_review_brief.md). The published software version remains v0.2.0; subsequent main-branch work is not a new Zenodo release.

## Research

| Dataset or study | Main finding |
|---|---|
| [AI4I 2020](research/AI4I_FINDINGS.md) | Generator-rule baselines outperform the learned classifier at the fixed threshold. AI4I is synthetic. |
| [NASA C-MAPSS FD001](research/FD001_OFFICIAL_FINDINGS.md) | The primary RUL model has MAE 17.35 cycles; an adaptive comparator has MAE 15.33 cycles. |
| [NASA C-MAPSS multi-regime](research/CMAPSS_MULTIREGIME_FINDINGS.md) | Direct transfer of the primary model performs worse than the age reference on all three additional official subsets. |
| [XJTU-SY](research/XJTU_FINDINGS.md) | MAE is 32.7% lower under held-out conditions and 5.1% higher under held-out bearings. |
| [PRONOSTIA](research/PRONOSTIA_FINDINGS.md) | The adaptive advantage observed on XJTU-SY did not replicate on the independent bearing dataset. |
| [CWRU and MFPT](research/MFPT_COMMON_MODE_FINDINGS.md) | Shared measurement errors can undermine the interpretation of agreement between speed indications. |
| [Paderborn](research/PADERBORN_CONDITIONAL_FINDINGS.md) | Two timing interpretations produce the same decisions on 68 recordings, but only 6 of 44 damaged recordings receive a correct suggestion; 3 of 24 healthy recordings receive false suggestions. |
| [DIRG](research/DIRG_DEVELOPMENT_AUDIT.md) | On 119 recordings, envelope processing yields no correct fault suggestions. Condition normalization detects 69/102 damaged versus 71/102 for the original statistical baseline, with eight healthy false alarms in both. |
| [Virtual degradation model](research/TWIN_CALIBRATION_FINDINGS.md) | A measured vibration-state transition audit shows a small improvement over persistence; it does not establish physical twin calibration. |

The [research index](research/README.md) links to experiment protocols, results and reproducibility instructions. See also the [scientific conclusions](research/SCIENTIFIC_CONCLUSIONS.md) and the [current bearing-diagnostics review draft](docs/manuscript/manuscript_v0.4_review.md). The manuscript is not peer reviewed or submitted for publication.

## Research boundary

The post-release measurement-reliability studies are complete within their defined retrospective scope. The [mathematical comparison](docs/matched_reference_comparison.md) distinguishes compatibility of a reference from correctness of a diagnostic decision. The [DIRG benchmark](research/DIRG_STATIONARY_PROTOCOL.md) and [follow-up results](research/DIRG_DEVELOPMENT_AUDIT.md) are negative transfer findings, not a validated diagnostic method. The [retained decision matrix](research/dirg_closeout/README.md) preserves the 119 recording identities and decisions.

Further scientific claims require independent review, source-rights clarification and, where relevant, genuinely new calibrated measurements. The [prospective study protocol](docs/confirmatory_bearing_study_protocol.md), [laboratory handoff](docs/laboratory_validation_handoff.md) and [synthetic-only pipeline](docs/prospective_bearing_pipeline.md) are planning and software-development materials, not a completed physical experiment. No additional model tuning on the observed cohorts is planned.

## Application

The Streamlit dashboard includes:

- Research reports, benchmark results and retrospective signal replay.
- AI4I failure classification with model explanations.
- Fleet telemetry, monitoring events and incident review.
- A virtual degradation simulator for comparing maintenance policies.
- A vibration laboratory with synthetic signals and optional local capture inspection.

The telemetry API stores observations in SQLite. The [edge buffer](docs/edge_buffer.md) can replay observations after an API outage. It is not a validated hardware connector. Operational failure probabilities and RUL forecasts for registered assets are withheld.

## Getting started

Python 3.12 is the tested runtime.

```bash
git clone https://github.com/sanketnichit/aeris-machine-health-intelligence.git
cd aeris-machine-health-intelligence
python -m venv .venv
```

Activate the environment in Windows PowerShell with `.\.venv\Scripts\Activate.ps1`, or in macOS/Linux with `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m research.verify_evidence
python -m streamlit run app.py
```

On Linux x86_64 with CPython 3.12, install using `python -m pip install --only-binary=:all: --require-hashes -r requirements-linux-x86_64-py312.lock` to match the tested maintenance environment. See [dependency reproducibility](docs/dependency_reproducibility.md) for platform limitations.

The research dashboard uses committed evidence and does not need the raw datasets. The AI4I workspace may download its dataset and train models on first use.

For the dashboard and local API together:

Before starting Compose, generate a shared API token in your shell. In PowerShell:

```powershell
$env:AERIS_API_TOKEN = python -c "import secrets; print(secrets.token_hex(32))"
```

In Bash:

```bash
export AERIS_API_TOKEN=$(python -c 'import secrets; print(secrets.token_hex(32))')
```

Keep the token in your local environment; never commit it.

```bash
docker compose up --build --detach --wait
python scripts/demo_fleet.py
```

The dashboard is at http://127.0.0.1:8501 and the API at http://127.0.0.1:8080. The demo fleet is synthetic. Both ports bind to localhost. See the [API guide](docs/api.md) before enabling review actions or inspecting local captures; all dashboard users can read an enabled capture archive.

## Original AI4I benchmark

The [UCI AI4I 2020 dataset](https://doi.org/10.24432/C5HS5C) contains 10,000 synthetic samples, with 3.39% labelled as failures. The classification model uses machine type, air and process temperatures, rotational speed, torque and tool wear, plus temperature difference and estimated mechanical power. Failure flags and identifier columns are excluded from prediction inputs.

The calibrated model reports the following on the seed-42 stratified 80/20 split:

| Metric | Result | 95% bootstrap interval |
|---|---:|---:|
| PR-AUC | 0.899 | [0.835, 0.953] |
| Precision at 0.50 | 0.965 | [0.915, 1.000] |
| Recall at 0.50 | 0.809 | [0.721, 0.897] |
| F1 at 0.50 | 0.880 | [0.817, 0.938] |
| Brier score | 0.0075 | [0.0050, 0.0102] |

Across five stratified splits, mean PR-AUC is 0.881 ± 0.025 and mean F1 is 0.836 ± 0.057. These are snapshot classification results, not forecasts of real machine failure.

To rerun the model pipeline on the current branch:

```bash
python scripts/download_dataset.py
python src/validate_data.py
python src/eda.py
python src/train_baseline.py
python src/risk_model.py
python src/explain_model.py
python extended-validation/src/model_comparison.py
```

The current risk script writes a separate retrospective recheck rather than replacing the archived risk report. For exact historical settings, use the archived revision and environment.

See the [risk model report](reports/risk_model.md), [reproducibility audit](docs/reproducibility_audit.md) and [extended experiments](extended-validation/README.md).

## Repository layout

```text
app.py                Streamlit application
src/                  Models, signal processing, API and telemetry
scripts/              Dataset setup and local utilities
research/             Experiment protocols, results and evidence
reports/              Original benchmark reports
extended-validation/  Additional model comparisons
docs/                 Setup, architecture and research manuscript
tests/                Automated tests
```

Run the tests and generate the technical report:

```bash
python -m pytest -q
python -m research.technical_report --output AERIS_technical_report.md
```

## Limitations

AERIS is a research prototype, not a certified condition-monitoring or maintenance-control system. The available laboratory results do not establish field performance, calibrated sensor accuracy or operational safety. Further evaluation requires independent data, instrument calibration and prospective validation.

## Citation and license

Nichit, S. (2026). *AERIS: Machine Health Intelligence* (Version 0.2.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24533914

[ORCID](https://orcid.org/0009-0000-6993-7561) · [Citation metadata](CITATION.cff) · [Earlier release v0.1.0](https://doi.org/10.5281/zenodo.24522637) · [All versions](https://doi.org/10.5281/zenodo.24522636)

The DOI identifies the archived software, not a peer-reviewed paper. The main branch includes subsequent security, dependency, testing, documentation and manuscript changes (see the [maintenance review](docs/maintenance_review.md)). It is not a new archived release. The code is MIT licensed; third-party materials retain their applicable terms. See [DATA_LICENSE.md](DATA_LICENSE.md) and [publication details](docs/publication.md).
