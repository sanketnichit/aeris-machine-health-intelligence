"""DIRG stationary archive intake and exploratory held-speed novelty baseline.

No tachometer, independent speed reference, or independent healthy specimens
are assumed. Raw signals stay local; output contains numerical summaries only.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat, whosmat
from sklearn.covariance import LedoitWolf

SOURCE = "https://doi.org/10.5281/zenodo.3559553"
ARCHIVE_MD5 = "e703421e4624b205c2f03efc9dad9f06"
RATE = 51200
SHAPE = (512000, 6)
WINDOW = 5120
MAX_MEMBER = 32 * 1024 * 1024
PATTERN = re.compile(r"C([0-6])A_(100|200|300|400|500)_(\d{3})_([12])\.mat")
# Full Table 4 operating matrix, checked against pinned archive inventory.
# Appendix A.1 omits zero-load rows at 200–500 Hz. Voltage is in mV.
VOLTAGES = ((505, 706, 899), (502, 702, 898), (506, 701, 901),
            (505, 699, 906), (496, 702, 895), (498, 700, 900), (500, 705, 909))


def expected_names():
    names = set()
    for defect, levels in enumerate(VOLTAGES):
        repeat = 2 if defect == 1 else 1
        for speed in (100, 200, 300, 400, 500):
            loads = (0, *levels[:{100: 3, 200: 3, 300: 3, 400: 2, 500: 1}[speed]])
            for voltage in loads:
                names.add(f"C{defect}A_{speed}_{voltage:03d}_{repeat}.mat")
    return names


def metadata(name):
    match = PATTERN.fullmatch(name)
    if match is None:
        raise ValueError(f"unexpected stationary filename: {name}")
    defect, speed, voltage, repeat = map(int, match.groups())
    return {
        "record": name, "condition": f"{defect}A",
        "damage": "healthy" if defect == 0 else "inner" if defect <= 3 else "roller",
        "indentation_um": (0, 450, 250, 150, 450, 250, 150)[defect],
        "nominal_speed_hz": speed, "load_cell_mv": voltage,
        "approx_load_n": voltage / .499, "repeat": repeat,
    }


def fingerprints(path):
    md5 = hashlib.md5(usedforsecurity=False)
    sha = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            md5.update(block)
            sha.update(block)
    return md5.hexdigest(), sha.hexdigest()


def inventory(archive):
    found = {}
    ignored = []
    for info in archive.infolist():
        path = PurePosixPath(info.filename)
        if path.is_absolute() or ".." in path.parts or "\\" in info.filename:
            raise ValueError("unsafe member path")
        if info.is_dir():
            continue
        # The pinned archive contains a separate filename index, not a signal.
        # Exclude only this explicitly observed MAT basename; unknown MATs fail.
        if path.name == "FileNames.mat" or path.suffix.lower() != ".mat":
            ignored.append(info.filename)
            continue
        name = path.name
        metadata(name)
        if name in found or not 0 < info.file_size <= MAX_MEMBER:
            raise ValueError("duplicate or oversized MAT member")
        found[name] = info
    return found, ignored


def load_signal(archive, info, name):
    with archive.open(info) as stream:
        raw = stream.read(MAX_MEMBER + 1)
    if len(raw) != info.file_size or len(raw) > MAX_MEMBER:
        raise ValueError("invalid member size")
    key = Path(name).stem
    data = loadmat(io.BytesIO(raw), variable_names=[key], verify_compressed_data_integrity=True)
    if key not in data:
        raise ValueError(f"missing documented matrix: {key}; MAT inventory={whosmat(io.BytesIO(raw))}")
    signal = data[key]
    if signal.shape != SHAPE or signal.dtype.kind not in "fiu" or not np.isfinite(signal).all():
        raise ValueError(f"invalid acceleration matrix: {name}; shape={signal.shape}, dtype={signal.dtype}")
    return signal


def features(signal):
    """Five time-domain moments per channel per contiguous 0.1 s window."""
    x = np.asarray(signal, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != 6 or len(x) == 0 or len(x) % WINDOW:
        raise ValueError("expected complete six-channel windows")
    if not np.isfinite(x).all():
        raise ValueError("nonfinite acceleration")
    x = x.reshape(-1, WINDOW, 6)
    rms = np.sqrt(np.mean(x*x, axis=1))
    peak = np.max(np.abs(x), axis=1)
    centered = x - x.mean(axis=1, keepdims=True)
    sd = np.sqrt(np.mean(centered*centered, axis=1))
    if np.any(rms <= 0) or np.any(sd <= 0):
        raise ValueError("constant or zero-energy window")
    z = centered / sd[:, None, :]
    skew = np.mean(z**3, axis=1)
    kurtosis = np.mean(z**4, axis=1)  # Pearson, not excess kurtosis
    result = np.stack((rms, skew, kurtosis, peak, peak/rms), axis=-1).reshape(-1, 30)
    if not np.isfinite(result).all():
        raise ValueError("nonfinite features")
    return result


def held_speed_baseline(records):
    """Fit only healthy training recordings; keep each test speed out entirely.

    The calibration speed is the lowest other speed. This is a fixed
    exploratory split, not a calibrated population-level false-alarm guarantee.
    """
    speeds = sorted({meta["nominal_speed_hz"] for meta, _ in records})
    if len(speeds) < 3:
        raise ValueError("at least three speed groups required")
    folds = []
    for test_speed in speeds:
        cal_speed = min(s for s in speeds if s != test_speed)
        train = [(m, x) for m, x in records if m["damage"] == "healthy"
                 and m["nominal_speed_hz"] not in (test_speed, cal_speed)]
        cal = [(m, x) for m, x in records if m["damage"] == "healthy"
               and m["nominal_speed_hz"] == cal_speed]
        test = [(m, x) for m, x in records if m["nominal_speed_hz"] == test_speed]
        if not train or not cal or not test:
            raise ValueError("empty fold")
        fit = np.concatenate([x for _, x in train])
        mean, sd = fit.mean(axis=0), fit.std(axis=0)
        if np.any(sd <= 0) or not np.isfinite(sd).all():
            raise ValueError("degenerate training feature")
        model = LedoitWolf().fit((fit-mean)/sd)

        def score(x):
            return model.mahalanobis((x-mean)/sd)

        # Calibrate on whole-record median scores, not individual windows.
        # With few records the maximum is only a descriptive threshold.
        threshold = max(float(np.median(score(x))) for _, x in cal)
        rows = []
        for meta, x in test:
            d2 = float(np.median(score(x)))
            rows.append({**meta, "median_squared_distance": d2, "alarm": d2 > threshold})
        folds.append({
            "test_speed_hz": test_speed, "calibration_speed_hz": cal_speed,
            "train_records": [m["record"] for m, _ in train],
            "calibration_records": [m["record"] for m, _ in cal],
            "threshold_squared_distance": threshold, "records": rows,
        })
    rows = [row for fold in folds for row in fold["records"]]
    healthy = [r for r in rows if r["damage"] == "healthy"]
    damaged = [r for r in rows if r["damage"] != "healthy"]
    return {"folds": folds, "healthy_records": len(healthy), "damaged_records": len(damaged),
            "healthy_false_alarms": sum(r["alarm"] for r in healthy),
            "damaged_detected": sum(r["alarm"] for r in damaged),
            "damaged_missed": sum(not r["alarm"] for r in damaged)}


def run(path):
    md5, sha = fingerprints(path)
    if md5 != ARCHIVE_MD5:
        raise ValueError("stationary archive MD5 differs from Zenodo v1")
    with ZipFile(path) as archive:
        found, ignored = inventory(archive)
        expected = expected_names()
        if set(found) != expected:
            raise ValueError(f"archive differs from verified Table 4 inventory; missing={sorted(expected-set(found))}; extra={sorted(set(found)-expected)}")
        records = [(metadata(name), features(load_signal(archive, found[name], name)))
                   for name in sorted(found)]
    return {"scope": "dirg_stationary_exploratory_held_nominal_speed",
            "source": SOURCE, "dataset_license": "CC BY 4.0",
            "archive_md5": md5, "archive_sha256": sha,
            "records": len(records), "windows_per_record": 100,
            "ignored_members": ignored, "actual_speed_measured": False,
            "specimen_independent": False, "confirmatory_authorized": False,
            "baseline": held_speed_baseline(records)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.archive), indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
