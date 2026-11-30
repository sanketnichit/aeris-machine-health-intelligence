"""DIRG post-result development: operating-condition residual novelty detection.

Fit a healthy feature trend on training acquisitions only. No held-speed
healthy observations are used for fitting or threshold selection.
"""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from sklearn.covariance import LedoitWolf
from sklearn.linear_model import Ridge

from research import dirg_stationary as source

ALPHA = 1.
ARCHIVE_SHA256 = "e7b76ad2c65228a6ae70910666bb95521d207c636c4f56edcc6be6b6dbeb4e8b"


def coordinates(meta):
    speed = meta["nominal_speed_hz"]
    load = meta["load_cell_mv"]
    if speed not in (100, 200, 300, 400, 500) or not np.isfinite(load) or not 0 <= load <= 1000:
        raise ValueError("invalid nominal operating condition")
    # Fixed scales, not fitted on the test population.
    return np.array([np.log(speed/100.), load/1000.])


def fit_healthy(train):
    if not train or any(m["damage"] != "healthy" for m, _ in train):
        raise ValueError("healthy training acquisitions required")
    conditions = np.stack([coordinates(m) for m, _ in train])
    # Each acquisition contributes one median response to trend estimation.
    targets = np.stack([np.median(x, axis=0) for _, x in train])
    trend = Ridge(alpha=ALPHA).fit(conditions, targets)

    def residual(m, x):
        return x - trend.predict(coordinates(m)[None, :])[0]

    fit = np.concatenate([residual(m, x) for m, x in train])
    mean, sd = fit.mean(axis=0), fit.std(axis=0)
    if np.any(sd <= 0) or not np.isfinite(sd).all():
        raise ValueError("degenerate training residual")
    covariance = LedoitWolf().fit((fit-mean)/sd)

    def score(m, x):
        value = float(np.median(covariance.mahalanobis((residual(m, x)-mean)/sd)))
        if not np.isfinite(value) or value < 0:
            raise ValueError("invalid residual distance")
        return value

    return score


def validate(records):
    if not records or len({m["record"] for m, _ in records}) != len(records):
        raise ValueError("empty or duplicate record population")
    for m, x in records:
        coordinates(m)
        if m["damage"] not in ("healthy", "inner", "roller"):
            raise ValueError("unknown truth")
        if x.shape != (100, 30) or not np.isfinite(x).all():
            raise ValueError("expected 100 finite 30-feature windows per acquisition")


def evaluate(records):
    validate(records)
    baseline = source.held_speed_baseline(records)
    by_id = {m["record"]: (m, x) for m, x in records}
    folds = []
    paired = {g: dict(both=0, baseline_only=0, residual_only=0, neither=0)
              for g in ("healthy", "damaged")}
    for fold in baseline["folds"]:
        train = [by_id[n] for n in fold["train_records"]]
        cal = [by_id[n] for n in fold["calibration_records"]]
        ids = [r["record"] for r in fold["records"]]
        test = [by_id[n] for n in ids]
        if set(ids) & set(fold["train_records"] + fold["calibration_records"]):
            raise ValueError("partition leakage")
        if set(fold["train_records"]) & set(fold["calibration_records"]):
            raise ValueError("training/calibration overlap")
        score = fit_healthy(train)
        threshold = max(score(m, x) for m, x in cal)
        train_speed = [m["nominal_speed_hz"] for m, _ in train]
        train_load = [m["load_cell_mv"] for m, _ in train]
        rows = []
        for (m, x), old in zip(test, fold["records"], strict=True):
            value = score(m, x)
            alarm = value > threshold
            group = "healthy" if m["damage"] == "healthy" else "damaged"
            key = ("both" if alarm and old["alarm"] else "baseline_only" if old["alarm"]
                   else "residual_only" if alarm else "neither")
            paired[group][key] += 1
            rows.append({**m, "baseline_score": old["median_squared_distance"],
                         "baseline_alarm": old["alarm"], "residual_score": value,
                         "residual_alarm": alarm,
                         "outside_train_speed_range": not min(train_speed) <= m["nominal_speed_hz"] <= max(train_speed),
                         "outside_train_load_range": not min(train_load) <= m["load_cell_mv"] <= max(train_load)})
        folds.append({"test_speed_hz": fold["test_speed_hz"],
                      "calibration_speed_hz": fold["calibration_speed_hz"],
                      "train_records": fold["train_records"],
                      "calibration_records": fold["calibration_records"],
                      "baseline_threshold": fold["threshold_squared_distance"],
                      "residual_threshold": threshold, "records": rows})
    rows = [r for fold in folds for r in fold["records"]]
    summary = {}
    for method in ("baseline", "residual"):
        healthy = [r for r in rows if r["damage"] == "healthy"]
        damaged = [r for r in rows if r["damage"] != "healthy"]
        key = method + "_alarm"
        summary[method] = {"healthy_records": len(healthy), "damaged_records": len(damaged),
                           "healthy_false_alarms": sum(r[key] for r in healthy),
                           "damaged_detected": sum(r[key] for r in damaged),
                           "damaged_missed": sum(not r[key] for r in damaged)}
    return {"summary": summary, "paired": paired, "folds": folds}


def run(path):
    md5, sha = source.fingerprints(path)
    if md5 != source.ARCHIVE_MD5 or sha != ARCHIVE_SHA256:
        raise ValueError("source archive mismatch")
    with ZipFile(path) as archive:
        found, _ = source.inventory(archive)
        if set(found) != source.expected_names():
            raise ValueError("record population mismatch")
        records = [(source.metadata(name), source.features(source.load_signal(archive, found[name], name)))
                   for name in sorted(found)]
    return {"scope": "post_result_exploratory_condition_residual",
            "source": source.SOURCE, "archive_sha256": sha, "dataset_license": "CC BY 4.0",
            "ridge_alpha": ALPHA, "condition_coordinates": ["ln(nominal_hz/100)", "load_cell_mv/1000"],
            "actual_speed_measured": False, "specimen_independent": False,
            "confirmatory_authorized": False, "comparison": evaluate(records)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.archive), indent=2, sort_keys=True, allow_nan=False))
