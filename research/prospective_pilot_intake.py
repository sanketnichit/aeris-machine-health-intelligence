"""Offline pilot acquisition intake and conditional calibration checks.

This module is not a hardware driver, calibration certificate or safety system.
"""

import argparse
import csv
from datetime import datetime
import hashlib
import io
import json
import math
from pathlib import Path

from research.prospective_bearing_analysis import (
    bounds, feasible_reference, identity, positive, reference_interval, relation,
)

MAX_BYTES = 64 * 1024 * 1024


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be an ISO 8601 string")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.utcoffset() is None:
        raise ValueError("timestamp must include timezone")
    return dt


def finite(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError("invalid numeric value")
    x = float(value)
    if not math.isfinite(x):
        raise ValueError("nonfinite numeric value")
    return x


def safe_file(root, relative):
    relative = identity(relative)
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("capture path must be relative to intake root")
    root = Path(root).resolve()
    path = (root / path).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("capture outside intake root or not a file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("capture exceeds size limit")
    return raw


def waveform_qc(raw, declared_sha, policy):
    """Check stored timestamps and samples; do not infer actual ADC accuracy."""
    actual_sha = hashlib.sha256(raw).hexdigest()
    if actual_sha != declared_sha:
        raise ValueError("capture SHA-256 mismatch")
    nominal = finite(policy["nominal_hz"])
    tolerance = finite(policy["relative_rate_tolerance"])
    gap_factor = finite(policy["max_gap_factor"])
    duration_min = finite(policy["minimum_span_s"])
    clip = finite(policy["clip_abs_m_s2"])
    if (nominal <= 0 or not 0 <= tolerance < 1 or gap_factor < 1
            or duration_min <= 0 or clip <= 0):
        raise ValueError("invalid waveform QC policy")
    reader = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""))
    if next(reader, None) != ["time_s", "acceleration_m_s2"]:
        raise ValueError("unexpected capture CSV header")
    first = previous = None
    count = clipped = 0
    max_gap = 0.
    for row in reader:
        if len(row) != 2:
            raise ValueError("capture row must have two fields")
        t, value = map(finite, row)
        if t < 0 or (previous is not None and t <= previous):
            raise ValueError("stored sample times must strictly increase")
        if first is None:
            first = t
        if previous is not None:
            max_gap = max(max_gap, t - previous)
        previous = t
        count += 1
        clipped += abs(value) >= clip
    if count < 2:
        raise ValueError("capture requires at least two samples")
    span = previous - first
    rate = (count - 1) / span
    if not math.isfinite(rate) or not math.isfinite(span):
        raise ValueError("invalid stored timebase")
    reasons = []
    if span < duration_min:
        reasons.append("insufficient_span")
    if abs(rate / nominal - 1) > tolerance:
        reasons.append("stored_rate_mismatch")
    if max_gap > gap_factor / nominal:
        reasons.append("stored_timestamp_gap")
    if clipped:
        reasons.append("clipping_threshold_reached")
    return {
        "sha256": actual_sha, "samples": count, "stored_span_s": span,
        "stored_mean_rate_hz": rate, "max_stored_gap_s": max_gap,
        "clipped_samples": clipped, "reasons": reasons,
        "status": "flagged" if reasons else "structural_checks_passed",
    }


def calibration_check(row, budget):
    """Compare asserted bounds with the supplied reference interval, exactly."""
    a, b, c = budget["a"], budget["b"], budget["c"]
    bounds(a, b, c)
    p, s = positive(row["p_rpm"]), positive(row["s_rpm"])
    ref = reference_interval(row["reference_rpm"])
    if ref is None:
        raise ValueError("pilot calibration row requires a reference interval")
    lo, hi = ref
    def residual(x):
        return [float(x / hi - 1), float(x / lo - 1)]
    return {
        "primary_relative_error_interval": residual(p),
        "secondary_relative_error_interval": residual(s),
        "zero_common_relation": relation(feasible_reference(row["p_rpm"], row["s_rpm"], a, b, 0), ref),
        "shared_relation": relation(feasible_reference(row["p_rpm"], row["s_rpm"], a, b, c), ref),
        "shared_component_identified": False,
    }


def inspect(manifest, root):
    if manifest.get("scope") not in ("synthetic_pilot", "laboratory_pilot_intake"):
        raise ValueError("only pilot intake is supported")
    if manifest.get("phase") != "pilot":
        raise ValueError("confirmatory acquisition is not supported")
    calibration = manifest["calibration"]
    for field in ("id", "reference_certificate_id", "reference_uncertainty_convention",
                  "primary_chain_id", "secondary_chain_id", "reference_chain_id",
                  "shared_dependencies", "budget_justification"):
        identity(calibration[field])
    if len({calibration["primary_chain_id"], calibration["secondary_chain_id"],
            calibration["reference_chain_id"]}) != 3:
        raise ValueError("distinct chain identifiers required; not proof of independence")
    start = timestamp(calibration["valid_from"])
    end = timestamp(calibration["valid_until"])
    if start >= end:
        raise ValueError("invalid stated calibration validity period")
    budget = calibration["budget"]
    bounds(budget["a"], budget["b"], budget["c"])
    expected = manifest["scheduled_ids"]
    if not isinstance(expected, list) or not expected or len(set(map(identity, expected))) != len(expected):
        raise ValueError("unique scheduled capture IDs required")
    seen = set()
    hashes = set()
    reports = []
    for row in manifest["captures"]:
        record = identity(row["record_id"])
        if record not in expected or record in seen:
            raise ValueError("unexpected or duplicate capture")
        seen.add(record)
        for field in ("specimen_id", "condition_id", "rig_id", "lot_id", "session_id"):
            identity(row[field])
        when = timestamp(row["acquired_at"])
        if row["calibration_id"] != calibration["id"] or not start <= when <= end:
            raise ValueError("capture outside stated calibration identity or validity")
        acquired = row["acquired"]
        if type(acquired) is not bool:
            raise ValueError("acquired must be boolean")
        if not acquired:
            if any(row.get(k) is not None for k in (
                "path", "sha256", "p_rpm", "s_rpm", "reference_rpm"
            )):
                raise ValueError("failed acquisition cannot carry measurements")
            reports.append({"record_id": record, "status": "unavailable",
                            "reason": identity(row["failure_reason"])})
            continue
        raw = safe_file(root, row["path"])
        qc = waveform_qc(raw, row["sha256"], manifest["waveform_policy"])
        if qc["sha256"] in hashes:
            raise ValueError("duplicate capture content")
        hashes.add(qc["sha256"])
        check = calibration_check(row, budget)
        flags = list(qc["reasons"])
        if check["shared_relation"] != "full":
            flags.append("reference_not_fully_contained")
        reports.append({
            "record_id": record, "status": "flagged" if flags else "intake_checks_passed",
            "flags": flags, "waveform": qc, "conditional_reference_check": check,
        })
    if seen != set(expected):
        raise ValueError("missing scheduled capture; include unavailable record")
    return {
        "scope": manifest["scope"], "phase": "pilot", "records": reports,
        "scheduled": len(expected),
        "flagged": sum(x["status"] == "flagged" for x in reports),
        "unavailable": sum(x["status"] == "unavailable" for x in reports),
        "physical_calibration_verified": False, "confirmatory_authorized": False,
        "shared_error_decomposition_identified": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        result = inspect(manifest, args.root)
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
