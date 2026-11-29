# Original AI4I design decisions

This note covers the initial AI4I classification pipeline, not the full current application.

## Scope

The first version covered:

- machine-failure detection
- calibrated risk scoring
- model explanation
- one Streamlit interface
- a small secondary failure-mode study

RUL forecasting and local telemetry were outside this initial scope and were developed in later research releases.

## Dataset

AI4I 2020 provides a small, reproducible benchmark for the classification pipeline.

The downside is that it is synthetic, so the numbers describe the benchmark rather than real machines.

## Leakage

The main model does not use:

- UDI
- Product ID
- TWF
- HDF
- PWF
- OSF
- RNF

The failure-mode flags are target information and the identifiers do not represent useful prediction inputs.

## Derived features

The model includes two derived features:

- temperature difference = process temperature - air temperature
- mechanical power = torque x rotational speed / 9549.2966

Both can be calculated from information available at prediction time.

The feature-ablation and split checks are there to see whether the improvement survives beyond one particular train/test split.

## Evaluation

The main reported number comes from a stratified 80/20 split with seed 42.

Thresholds were chosen from training-fold predictions. Both calibration methods were also compared on the original test partition; that comparison is descriptive. The current recheck compares calibrators within nested training folds and retains the archived sigmoid primary.

Because failures are uncommon, PR-AUC is more useful here than using accuracy as the headline number. Precision, recall and F1 are reported as well.

## Model

The main model is HistGradientBoosting with sigmoid calibration.

Random Forest serves as an initial baseline. The gradient-boosting model is the reported primary.

The pipeline uses scikit-learn without an additional XGBoost dependency.

## Explainability

Permutation importance is useful for looking at overall feature ranking.

SHAP is used for individual predictions and a more detailed view of what changed the model output.

Neither one should be described as proof of physical root cause.

## Failure modes

AI4I can have more than one failure-mode flag on the same row, so the secondary experiments do not force a mutually exclusive diagnosis.

HDF, PWF and OSF are used as separate secondary experiments. TWF and RNF were not carried forward as main console outputs because their benchmark signal was weaker/less stable.

## Streamlit app

The app uses the same feature engineering and model builders as the offline scripts.

Sharing the model builders avoids a separate inference pipeline in the UI.

## Extra checks

The repo also contains checks for:

- bootstrap uncertainty
- split sensitivity
- calibration
- error patterns
- feature-importance stability

These are there mainly because a single test split can make a project look more certain than it really is.

## Next step

An independent industrial evaluation remains necessary to assess generalization beyond AI4I. Later laboratory and simulated benchmark results do not establish this.
