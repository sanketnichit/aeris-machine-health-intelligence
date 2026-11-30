"""Read-only reaggregation of the two pinned DIRG result artifacts.

Checks repeat execution and reported counts, not raw signals or calibration.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from zipfile import ZipFile

from research.dirg_stationary import expected_names, metadata, ARCHIVE_MD5

PINS = (
    "aba5cdcb520626e88f2381a526b4dc4e6a5c6ee4d7b42eac81201ee71b5bef55",
    "db7bc9e9a48d00242cfc17847a0dce61fc4df30e8c55d21fb507ce162840b4a3",
)
CONDITION_PIN = "d1ccf972bf1fe258cbd9b3fdf8bb2c6162a3ea5a00788284e22d0437514a9c36"
SOURCE_SHA = "e7b76ad2c65228a6ae70910666bb95521d207c636c4f56edcc6be6b6dbeb4e8b"
LIMIT = 2_000_000


def read_reports(path, pin, names):
    path = Path(path)
    if path.stat().st_size > LIMIT:
        raise ValueError("oversized artifact")
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError("artifact digest mismatch")
    with ZipFile(path) as archive:
        if sorted(archive.namelist()) != sorted(names):
            raise ValueError("artifact member mismatch")
        if any(info.file_size > LIMIT for info in archive.infolist()):
            raise ValueError("oversized report")
        return {name: archive.read(name) for name in names}


def index(report, key):
    if report["archive_sha256"] != SOURCE_SHA:
        raise ValueError("source digest mismatch")
    rows = [row for fold in report[key]["folds"] for row in fold["records"]]
    result = {row["record"]: row for row in rows}
    if len(rows) != len(result) or set(result) != expected_names():
        raise ValueError("record identity mismatch")
    for name, row in result.items():
        for field in ("damage", "condition", "nominal_speed_hz", "load_cell_mv"):
            if row[field] != metadata(name)[field]:
                raise ValueError("record metadata mismatch")
    return result


def alarm_counts(rows):
    counts = dict(damaged_detected=0, damaged_missed=0, healthy_false=0, healthy_clear=0)
    for row in rows.values():
        if type(row["alarm"]) is not bool:
            raise ValueError("invalid alarm")
        if row["damage"] == "healthy":
            key = "healthy_false" if row["alarm"] else "healthy_clear"
        else:
            key = "damaged_detected" if row["alarm"] else "damaged_missed"
        counts[key] += 1
    return counts


def decision_counts(rows, method):
    counts = dict(correct=0, wrong=0, damaged_abstained=0, healthy_false=0, healthy_abstained=0)
    for row in rows.values():
        label = row["decisions"][method]["label"]
        if label not in (None, "inner", "outer", "roller"):
            raise ValueError("invalid suggestion")
        if row["damage"] == "healthy":
            key = "healthy_abstained" if label is None else "healthy_false"
        elif label is None:
            key = "damaged_abstained"
        else:
            key = "correct" if label == row["damage"] else "wrong"
        counts[key] += 1
    return counts


def condition_counts(rows, original):
    if set(rows) != set(original):
        raise ValueError("condition record identity mismatch")
    pairs = {g: dict(both=0, baseline_only=0, residual_only=0, neither=0)
             for g in ("healthy", "damaged")}
    changes = []
    for name, row in rows.items():
        old, new = row["baseline_alarm"], row["residual_alarm"]
        if type(old) is not bool or type(new) is not bool or type(original[name]["alarm"]) is not bool:
            raise ValueError("invalid condition alarm")
        if old != original[name]["alarm"]:
            raise ValueError("condition baseline alarm did not reproduce")
        if row["damage"] != original[name]["damage"]:
            raise ValueError("condition damage mismatch")
        group = "healthy" if row["damage"] == "healthy" else "damaged"
        key = "both" if old and new else "baseline_only" if old else "residual_only" if new else "neither"
        pairs[group][key] += 1
        if old != new:
            changes.append(name)
    return {"paired": pairs, "changed_records": sorted(changes),
            "matching_original_baseline_alarms": len(rows)}


def run(first, second, condition=None):
    a = read_reports(first, PINS[0], ("stationary_report.json", "order_report.json"))
    b = read_reports(second, PINS[1], ("stationary_report.json", "order_report.json", "envelope_report.json"))
    x, y = (json.loads(d["stationary_report.json"]) for d in (a, b))
    if any(d["archive_md5"] != ARCHIVE_MD5 for d in (x, y)):
        raise ValueError("source MD5 mismatch")
    old, new = index(x, "baseline"), index(y, "baseline")
    order = index(json.loads(a["order_report.json"]), "comparison")
    index(json.loads(b["order_report.json"]), "comparison")
    envelope = index(json.loads(b["envelope_report.json"]), "comparison")
    differences = []
    for name in sorted(old):
        u, v = (d[name]["median_squared_distance"] for d in (old, new))
        if not all(math.isfinite(s) and s >= 0 for s in (u, v)):
            raise ValueError("invalid distance")
        differences.append(abs(u-v))
    agreement = sum(old[n]["alarm"] == new[n]["alarm"] for n in old)
    identical = a["order_report.json"] == b["order_report.json"]
    result = {"scope": "retained_artifact_reaggregation_not_independent_validation",
            "archive_sha256": SOURCE_SHA, "records": len(old),
            "baseline_original": alarm_counts(old), "baseline_repeat": alarm_counts(new),
            "matching_alarm_decisions": agreement,
            "max_absolute_distance_difference": max(differences),
            "order_report_byte_identical": identical,
            "order": {m: decision_counts(order, m) for m in
                      ("point", "shortfall_1pct", "shortfall_3pct", "shortfall_5pct")},
            "fundamental": {m: decision_counts(envelope, m) for m in
                            ("direct_fundamental", "envelope_fundamental")},
            "raw_data_reexecuted": False, "independent_validation": False}
    if condition is not None:
        payload = read_reports(condition, CONDITION_PIN, ("condition_report.json",))
        rows = index(json.loads(payload["condition_report.json"]), "comparison")
        result["condition"] = condition_counts(rows, old)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--condition", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.first, args.second, args.condition), indent=2, allow_nan=False))
