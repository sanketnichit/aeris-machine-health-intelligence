"""Post-result DIRG development: matched direct and envelope fundamentals.

Not independent evaluation. No calibrated speed reference; no interval guarantee.
"""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.signal import butter, hilbert, resample_poly, sosfiltfilt

from research import dirg_stationary as source
from research import dirg_order_transfer as original
from research.cwru_selective import decide, rank
from research.cwru_spectral_audit import normalize
from src.vibration_spectrum import spectral_summary

METHODS = ("direct_fundamental", "envelope_fundamental")
CARRIER = (2000, 10000)


def envelope_spectra(signal):
    x = np.asarray(signal)
    if x.ndim != 2 or x.shape[1] != 6 or len(x) < 2*original.WINDOW*original.WINDOWS:
        raise ValueError("incomplete six-channel acquisition")
    if x.dtype.kind not in "fiu" or not np.isfinite(x).all():
        raise ValueError("invalid acceleration")
    # Filter at the original sampling rate; use the same radial channels and
    # effective time segment as the direct-spectrum control.
    sos = butter(4, CARRIER, btype="bandpass", fs=source.RATE, output="sos")
    env = np.abs(hilbert(sosfiltfilt(sos, x[:, 1:3].astype(float), axis=0), axis=0))
    y = resample_poly(env, 1, 2, axis=0)
    powers = []
    for i in range(original.WINDOWS):
        channels = []
        for j in range(2):
            s = spectral_summary(normalize(y[i*original.WINDOW:(i+1)*original.WINDOW, j]),
                                 original.RATE, include_bins=True)
            f = np.asarray(s["frequency_bins_hz"])
            p = np.asarray(s["bin_mean_square_m2_s4"])
            p[(f < 1) | (f > 12000)] = 0
            if not np.isfinite(p).all() or p.sum() <= 0:
                raise ValueError("undefined envelope power")
            channels.append(p/p.sum())
        powers.append(np.mean(channels, axis=0))
    return f, powers


def fundamental(spec, speed):
    f, powers = spec
    result = {}
    for label, center in original.centers(speed).items():
        mask = np.abs(f-center) <= original.TOL
        result[label] = float(np.clip(np.median([p[mask].sum()/p.sum() for p in powers]), 0, 1))
    return result


def score_records(records):
    speeds = sorted({m["nominal_speed_hz"] for m, _ in records})
    if len(speeds) < 3 or len({m["record"] for m, _ in records}) != len(records):
        raise ValueError("invalid record population")
    folds = []
    for speed in speeds:
        cal_speed = min(s for s in speeds if s != speed)
        cal = [(m, values) for m, values in records
               if m["damage"] == "healthy" and m["nominal_speed_hz"] == cal_speed]
        test = [(m, values) for m, values in records if m["nominal_speed_hz"] == speed]
        if not cal or not test:
            raise ValueError("empty fold")
        floors = {method: max(rank(values[method])["top"] for _, values in cal)
                  for method in METHODS}
        rows = []
        for m, values in test:
            decisions = {}
            for method in METHODS:
                d = decide(values[method], floors[method], original.MARGIN)
                decisions[method] = {
                    "label": original.external_label(d["suggestion"]),
                    "reason": d["reason"],
                    "fractions": {original.external_label(k): v for k, v in values[method].items()},
                }
            rows.append({**m, "decisions": decisions})
        folds.append({"test_speed_hz": speed, "calibration_speed_hz": cal_speed,
                      "calibration_records": [m["record"] for m, _ in cal],
                      "floors": floors, "records": rows, "summary": summarize(rows)})
    return {"folds": folds, "summary": summarize([r for fold in folds for r in fold["records"]])}


def summarize(rows):
    result = {}
    for method in METHODS:
        counts = dict(correct_damaged=0, wrong_damaged=0, damaged_abstained=0,
                      healthy_false=0, healthy_abstained=0)
        for row in rows:
            label = row["decisions"][method]["label"]
            if row["damage"] == "healthy":
                key = "healthy_abstained" if label is None else "healthy_false"
            elif label is None:
                key = "damaged_abstained"
            elif label == row["damage"]:
                key = "correct_damaged"
            else:
                key = "wrong_damaged"
            counts[key] += 1
        result[method] = counts
    return result


def run(path):
    md5, sha = source.fingerprints(path)
    if md5 != source.ARCHIVE_MD5 or sha != "e7b76ad2c65228a6ae70910666bb95521d207c636c4f56edcc6be6b6dbeb4e8b":
        raise ValueError("source archive mismatch")
    with ZipFile(path) as archive:
        found, _ = source.inventory(archive)
        if set(found) != source.expected_names():
            raise ValueError("record population mismatch")
        records = []
        for name in sorted(found):
            m = source.metadata(name)
            signal = source.load_signal(archive, found[name], name)
            speed = m["nominal_speed_hz"]
            values = {METHODS[0]: fundamental(original.spectra(signal), speed),
                      METHODS[1]: fundamental(envelope_spectra(signal), speed)}
            records.append((m, values))
    return {"scope": "post_result_exploratory_dirg_development",
            "archive_sha256": sha, "source": source.SOURCE,
            "dataset_license": "CC BY 4.0", "carrier_hz": CARRIER,
            "sample_rate_hz": original.RATE, "window_samples": original.WINDOW,
            "windows_per_record": original.WINDOWS, "tolerance_hz": original.TOL,
            "margin": original.MARGIN, "actual_speed_measured": False,
            "confirmatory_authorized": False, "comparison": score_records(records)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.archive), indent=2, sort_keys=True, allow_nan=False))
