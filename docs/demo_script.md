# AI4I classification demonstration

## Before the demo

Make sure the AI4I CSV is available at data/ai4i2020.csv and start the app with:

    streamlit run app.py

The app uses the same model code as the main scripts.

## Start

Explain the AI4I workspace: it estimates the benchmark failure label from machine readings and shows model explanations. For the wider research demonstration, see [research demonstration](final_demonstration.md).

## Example 1: failed machine

Use this test-set row:

- Product type: **L**
- Air temperature: **300.8 K**
- Process temperature: **309.9 K**
- Rotational speed: **1312 rpm**
- Torque: **65.3 Nm**
- Tool wear: **192 min**
- Temperature delta: **9.1 K**
- Mechanical power: **9.0 kW**

This row is from the test set used for the project result, so don't change the values during the demo.

The original demonstration recorded roughly **93.1%** risk. Check the displayed value in the running environment.

The score estimates the failure label for this benchmark row; it is not a physical machine-health percentage.

Explain why the alert threshold is separate from the score: the appropriate threshold depends on the costs of false alarms and missed failures.

## Explanation

Show the SHAP chart.

The SHAP values show which inputs moved the tree model toward or away from the failure class. They explain the model, not the physical machine.

## Failure modes

Show HDF, PWF and OSF.

The dataset can have more than one failure flag per row, so the interface presents separate scores rather than a mutually exclusive diagnosis.

TWF and RNF are left out of the main panel because their results were much weaker in the tests.

## If they ask what is interesting about the project

Discuss the model comparisons, feature ablation, calibration, error analysis and split sensitivity. Explain that AI4I is synthetic and that the generator-rule baseline outperforms the classifier at the fixed threshold.

## Backup example

Use this row if the first one is inconvenient:

- Product type: **L**
- Air temperature: **297.6 K**
- Process temperature: **308.6 K**
- Rotational speed: **1576 rpm**
- Torque: **32.7 Nm**
- Tool wear: **83 min**
- Temperature delta: **11.0 K**
- Mechanical power: **5.4 kW**

This row is labelled non-failure in the benchmark and gave about **0.07%** risk in the original demonstration. Check the displayed value rather than assuming the same result.
