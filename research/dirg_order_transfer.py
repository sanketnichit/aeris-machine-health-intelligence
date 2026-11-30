"""Exploratory DIRG direct-spectrum fault-order transfer.

The nominal inverter speed is not a measured reference. The assumed shortfall
intervals are sensitivity scenarios, not calibrated uncertainty estimates.
"""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.signal import resample_poly

from research import dirg_stationary as source
from research.cwru_selective import decide, rank
from research.cwru_spectral_audit import normalize
from src.order_breakpoints import verify_breakpoints
from src.vibration_spectrum import spectral_summary

RATE = 25600
WINDOW = 8192
WINDOWS = 4
TOL = 2 * RATE / WINDOW
MARGIN = .8
SHORTFALLS = (.01, .03, .05)
# Internal "ball" key is required by the existing verifier; DIRG uses rollers.
ORDERS = {"inner": 55/9, "outer": 35/9, "ball": 77/18}


def centers(speed):
    if speed not in (100, 200, 300, 400, 500):
        raise ValueError("unsupported nominal shaft frequency")
    result = {k: order * speed for k, order in ORDERS.items()}
    if 3 * max(result.values()) + TOL > 12000:
        raise ValueError("harmonics exceed documented sensor band")
    return result


def spectra(signal):
    """Equal-weight normalized direct spectra from the two A1 radial channels."""
    x = np.asarray(signal)
    if x.ndim != 2 or x.shape[1] != 6 or len(x) < 2 * WINDOW * WINDOWS:
        raise ValueError("incomplete six-channel acquisition")
    if x.dtype.kind not in "fiu" or not np.isfinite(x).all():
        raise ValueError("invalid acceleration")
    # Resample complete signals before taking the first four windows.
    y = resample_poly(x[:, 1:3].astype(float), 1, 2, axis=0)
    powers = []
    f = None
    for i in range(WINDOWS):
        channels = []
        for j in range(2):
            s = spectral_summary(normalize(y[i*WINDOW:(i+1)*WINDOW, j]), RATE,
                                 include_bins=True)
            bins = np.asarray(s["frequency_bins_hz"])
            power = np.asarray(s["bin_mean_square_m2_s4"])
            power[(bins < 1) | (bins > 12000)] = 0
            if not np.isfinite(power).all() or power.sum() <= 0:
                raise ValueError("undefined in-band radial spectral power")
            f = bins
            channels.append(power / power.sum())
        powers.append(np.mean(channels, axis=0))
    return f, powers


def fractions(spec, speed):
    f, powers = spec
    result = {}
    for label, center in centers(speed).items():
        mask = np.zeros(len(f), dtype=bool)
        for h in (1, 2, 3):
            mask |= np.abs(f-h*center) <= TOL
        result[label] = float(np.clip(np.median([p[mask].sum()/p.sum() for p in powers]), 0, 1))
    return result


def external_label(label):
    return "roller" if label == "ball" else label


def evaluate(spec, speed, floor):
    if not np.isfinite(floor) or not 0 <= floor <= 1:
        raise ValueError("invalid calibration floor")
    nominal = fractions(spec, speed)
    point = decide(nominal, floor, MARGIN)
    decisions = {"point": {"label": external_label(point["suggestion"]), "reason": point["reason"]}}
    for shortfall in SHORTFALLS:
        key = f"shortfall_{int(shortfall*100)}pct"
        if point["suggestion"] is None:
            # Every interval includes the nominal point: a stable winner cannot
            # be established if the point already withholds a suggestion.
            decisions[key] = {"label": None, "reason": "nominal_point_abstains"}
            continue
        result = verify_breakpoints(*spec, centers(speed), (1-shortfall, 1.),
                                    TOL, floor, MARGIN)
        if result["suggestion"] not in (None, point["suggestion"]):
            decisions[key] = {"label": None, "reason": "nominal_decision_disagreement"}
        else:
            decisions[key] = {"label": external_label(result["suggestion"]),
                              "reason": result["reason"],
                              "cells_checked": result["cells_checked"]}
    return {"nominal_fractions": {external_label(k): v for k, v in nominal.items()},
            "decisions": decisions}


def summarize(rows):
    damaged = [row for row in rows if row["damage"] != "healthy"]
    healthy = [row for row in rows if row["damage"] == "healthy"]
    result = {}
    for method in ("point", *(f"shortfall_{int(s*100)}pct" for s in SHORTFALLS)):
        label = lambda row: row["decisions"][method]["label"]
        correct = sum(label(row) == row["damage"] for row in damaged)
        wrong = sum(label(row) is not None and label(row) != row["damage"] for row in damaged)
        false = sum(label(row) is not None for row in healthy)
        result[method] = {"damaged_records": len(damaged), "healthy_records": len(healthy),
                          "correct_damaged": correct, "wrong_damaged": wrong,
                          "damaged_abstained": len(damaged)-correct-wrong,
                          "healthy_false": false, "healthy_abstained": len(healthy)-false}
    return result


def held_speed(records):
    speeds = sorted({m["nominal_speed_hz"] for m, _ in records})
    if len(speeds) < 3:
        raise ValueError("at least three speed groups required")
    if len({m["record"] for m, _ in records}) != len(records):
        raise ValueError("duplicate record identity")
    folds = []
    for speed in speeds:
        cal_speed = min(s for s in speeds if s != speed)
        calibration = [(m, spec) for m, spec in records
                       if m["damage"] == "healthy" and m["nominal_speed_hz"] == cal_speed]
        test = [(m, spec) for m, spec in records if m["nominal_speed_hz"] == speed]
        if not calibration or not test:
            raise ValueError("empty fold")
        floor = max(rank(fractions(spec, cal_speed))["top"] for _, spec in calibration)
        rows = [{**m, **evaluate(spec, speed, floor)} for m, spec in test]
        folds.append({"test_speed_hz": speed, "calibration_speed_hz": cal_speed,
                      "calibration_records": [m["record"] for m, _ in calibration],
                      "floor": floor, "records": rows, "summary": summarize(rows)})
    rows = [row for fold in folds for row in fold["records"]]
    return {"folds": folds, "summary": summarize(rows)}


def run(path):
    md5, sha = source.fingerprints(path)
    if md5 != source.ARCHIVE_MD5:
        raise ValueError("stationary archive MD5 differs from Zenodo v1")
    with ZipFile(path) as archive:
        found, _ = source.inventory(archive)
        if set(found) != source.expected_names():
            raise ValueError("archive differs from verified Table 4 inventory")
        records = [(source.metadata(name), spectra(source.load_signal(archive, found[name], name)))
                   for name in sorted(found)]
    return {"scope": "dirg_nominal_speed_direct_spectrum_exploratory",
            "source": source.SOURCE, "archive_md5": md5, "archive_sha256": sha,
            "dataset_license": "CC BY 4.0", "sample_rate_hz": RATE,
            "windows_per_record": WINDOWS, "window_samples": WINDOW,
            "tolerance_hz": TOL, "margin": MARGIN, "assumed_shortfalls": SHORTFALLS,
            "actual_speed_measured": False, "specimen_independent": False,
            "confirmatory_authorized": False, "comparison": held_speed(records)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.archive), indent=2, sort_keys=True, allow_nan=False))
