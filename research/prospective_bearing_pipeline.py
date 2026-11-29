"""Synthetic-only pipeline joining pilot intake, frozen spectra and paired analysis."""

import argparse
import csv
import hashlib
from fractions import Fraction
import math
import io
import json
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

from research.cwru_selective import decide
from research.mfpt_order_uncertainty import TOL, envelope_bins, point_fractions
from research.mfpt_transfer import FLOOR, MARGIN, RATE, WINDOW, WINDOWS
from research.prospective_bearing_analysis import (
    analyze, bounds, feasible_reference, positive, reference_interval,
)
from research.prospective_pilot_intake import inspect, safe_file, waveform_qc
from src.common_mode import common_mode_guard
from src.order_breakpoints import verify_breakpoints

INPUT_RATE = 25600
ORDERS = ("inner", "outer", "ball")
BLIND_FIELDS = {"record_id", "acquired", "path", "sha256", "p_rpm", "s_rpm"}


def canonical_hash(value):
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def outcome(state, label=None):
    return {"state": state, "label": label}


def unavailable(methods):
    return {m: outcome("unavailable") for m in methods}


def validate_settings(policy, budget, orders):
    if policy["nominal_hz"] != INPUT_RATE:
        raise ValueError("synthetic pipeline requires declared 25600 Hz input")
    if set(orders) != set(ORDERS):
        raise ValueError("three effective defect orders required")
    for value in orders.values():
        positive(value)
    a, b, c = bounds(budget["a"], budget["b"], budget["c"])
    if max(a, b, c) > .25 or 3 * max(a + c, b + c) > 1:
        raise ValueError("bounds exceed frozen guard domain")


def spectra_from_capture(raw, digest, policy):
    qc = waveform_qc(raw, digest, policy)
    if qc["status"] != "structural_checks_passed":
        return None, qc["reasons"]
    reader = csv.reader(io.StringIO(raw.decode("utf-8")))
    next(reader)
    rows = np.asarray([[float(t), float(x)] for t, x in reader], dtype=float)
    # Do not resample a nonuniform timestamp sequence as if uniformly indexed.
    # This synthetic numerical tolerance is not a physical clock calibration.
    elapsed = rows[:, 0] - rows[0, 0]
    nominal = np.arange(len(rows)) / INPUT_RATE
    if np.max(np.abs(elapsed - nominal)) > 1e-7:
        return None, ["nonuniform_synthetic_timebase"]
    if len(rows) * RATE < WINDOW * WINDOWS * INPUT_RATE:
        return None, ["insufficient_samples_for_frozen_windows"]
    signal = resample_poly(rows[:, 1], 15, 32)
    if len(signal) < WINDOW * WINDOWS:
        return None, ["insufficient_resampled_samples"]
    try:
        spectra = [
            envelope_bins(signal[i * WINDOW:(i + 1) * WINDOW])
            for i in range(WINDOWS)
        ]
    except ValueError:
        return None, ["invalid_spectral_window"]
    f = spectra[0][0]
    powers = [p for _, p in spectra]
    if any(not np.array_equal(freq, f) for freq, _ in spectra):
        raise ValueError("inconsistent frequency bins")
    if any(not np.isfinite(p).all() or p.sum() <= 0 for p in powers):
        return None, ["invalid_spectral_power"]
    return (f, powers), []


def centers_for(speed, orders, scale=1.):
    centers = {k: float(positive(speed)) / 60 * float(v) for k, v in orders.items()}
    if any(not np.isfinite(v) or v <= TOL or 3 * v * scale + TOL >= RATE / 2
           for v in centers.values()):
        raise ValueError("centers outside supported spectral domain")
    return centers


def point(spectra, centers):
    f, powers = spectra
    scores = [point_fractions(f, p, centers) for p in powers]
    medians = {k: float(np.median([s[k] for s in scores])) for k in centers}
    result = decide(medians, FLOOR, MARGIN)
    return outcome("accepted", result["suggestion"]) if result["suggestion"] else outcome("abstain")


def guard(spectra, p, s, orders, budget, common):
    a, b = budget["a"], budget["b"]
    exact = feasible_reference(p, s, a, b, common)
    ratio = float(positive(s) / positive(p))
    if not .5 <= ratio <= 1.5:
        return outcome("invalid"), "ratio_outside_guard_domain"
    centers = centers_for(p, orders, 1 / (1 - a - common))
    result = common_mode_guard(*spectra, centers, ratio, a, b, common, TOL, FLOOR, MARGIN)
    interval = result["intersection"]
    if (exact is None) != (interval is None):
        return outcome("invalid"), "oracle_conflict_disagreement"
    if exact is None:
        return outcome("conflict"), result["reason"]
    # A nonempty floating-point interval is insufficient if it omits a
    # portion of the independently derived decimal-rational feasible set.
    # Check the actual represented endpoints, without an arbitrary tolerance.
    exact_lo, exact_hi = exact
    primary = positive(p)
    numerical_lo = Fraction.from_float(float(interval[0])) * primary
    numerical_hi = Fraction.from_float(float(interval[1])) * primary
    if numerical_lo > exact_lo or numerical_hi < exact_hi:
        # Ordinary endpoint rounding can miss by a few representable steps.
        # Recheck the enlarged interval, never reuse a decision on the
        # narrower interval. A material discrepancy fails closed.
        lo, hi = map(float, interval)
        for _ in range(4):
            lo = math.nextafter(lo, -math.inf)
            hi = math.nextafter(hi, math.inf)
        if Fraction.from_float(lo) * primary > exact_lo or Fraction.from_float(hi) * primary < exact_hi:
            return outcome("invalid"), "oracle_endpoint_undercoverage"
        anchor_scale = lo + (hi - lo) / 2
        anchor = {k: v * anchor_scale for k, v in centers.items()}
        scale_interval = (
            min(1., math.nextafter(lo / anchor_scale, -math.inf)),
            max(1., math.nextafter(hi / anchor_scale, math.inf)),
        )
        checked = verify_breakpoints(*spectra, anchor, scale_interval, TOL, FLOOR, MARGIN)
        result = {**result, **checked, "anchor_scale": anchor_scale,
                  "intersection": (lo, hi), "scale_interval": scale_interval,
                  "reason": "outward_endpoint_recheck:" + checked["reason"]}
    if result["suggestion"] is not None:
        anchor = {k: v * result["anchor_scale"] for k, v in centers.items()}
        if point(spectra, anchor)["label"] != result["suggestion"]:
            return outcome("invalid"), "anchor_decision_disagreement"
        return outcome("accepted", result["suggestion"]), result["reason"]
    return outcome("abstain"), result["reason"]


def score_blind(row, root, policy, budget, orders):
    """No labels or independent reference can enter this scoring interface."""
    if set(row) != BLIND_FIELDS:
        raise ValueError("unexpected field in blind capture view")
    validate_settings(policy, budget, orders)
    methods = ("point", "zero_common", "shared")
    if type(row["acquired"]) is not bool:
        raise ValueError("acquired must be boolean")
    if not row["acquired"]:
        return unavailable(methods), None, ["acquisition_unavailable"]
    raw = safe_file(root, row["path"])
    spectra, reasons = spectra_from_capture(raw, row["sha256"], policy)
    if spectra is None:
        return unavailable(methods), None, reasons
    # A method-specific domain failure must not erase valid paired controls.
    try:
        primary = point(spectra, centers_for(row["p_rpm"], orders))
    except ValueError:
        primary = outcome("invalid")
    decisions = {"point": primary}
    reasons = ["point_domain_invalid"] if primary["state"] == "invalid" else []
    for method, common in (("zero_common", 0), ("shared", budget["c"])):
        try:
            decisions[method], reason = guard(
                spectra, row["p_rpm"], row["s_rpm"], orders, budget, common
            )
        except ValueError:
            decisions[method], reason = outcome("invalid"), "unsupported_guard_inputs"
        reasons.append(f"{method}:{reason}")
    return decisions, spectra, reasons


def reference_control(spectra, reference, orders):
    ref = reference_interval(reference)
    if spectra is None or ref is None:
        return outcome("unavailable")
    try:
        # Midpoint point-rule control only. Reference-set comparisons in
        # the paired analyzer still use the complete supplied interval.
        return point(spectra, centers_for(float((ref[0] + ref[1]) / 2), orders))
    except ValueError:
        return outcome("invalid")


def run(manifest, root, truth, orders, draws=10000):
    if manifest.get("scope") != "synthetic_pilot":
        raise ValueError("pipeline is restricted to synthetic pilot fixtures")
    policy = manifest["waveform_policy"]
    calibration = manifest["calibration"]
    budget = calibration["budget"]
    validate_settings(policy, budget, orders)
    # Validate integrity and the full synthetic manifest. Reference-related
    # intake flags are reported but never gate candidate scoring.
    intake = inspect(manifest, root)
    if set(truth) != {"specimens", "pilot_ids", "conditions", "repeats"}:
        raise ValueError("invalid synthetic evaluation schedule")
    if truth["pilot_ids"]:
        raise ValueError("synthetic pipeline uses a stand-in evaluation cohort only")
    predictions = []
    staged = []
    for row in sorted(manifest["captures"], key=lambda x: x["record_id"]):
        blind = {k: row[k] for k in BLIND_FIELDS}
        decisions, spectra, reasons = score_blind(blind, root, policy, budget, orders)
        predictions.append({
            "record_id": row["record_id"], "capture_sha256": row["sha256"],
            "acquired": row["acquired"], "p_rpm": row["p_rpm"], "s_rpm": row["s_rpm"],
            "decisions": decisions, "reasons": reasons,
        })
        staged.append((row, decisions, spectra))
    lock = canonical_hash({
        "predictions": predictions, "policy": policy, "budget": budget,
        "orders": orders, "recipe": "frozen_mfpt_envelope_12000hz_8192x4",
    })
    records = []
    for row, decisions, spectra in staged:
        records.append({
            "specimen": row["specimen_id"], "condition": row["condition_id"],
            "repeat": row["repeat"], "calibration_id": calibration["id"],
            "acquired": row["acquired"], "p": row["p_rpm"], "s": row["s_rpm"],
            "reference": row["reference_rpm"],
            "decisions": {**decisions, "reference_control": reference_control(
                spectra, row["reference_rpm"], orders)},
        })
    report = analyze({
        "scope": "synthetic_fixture_only", "arm": "natural",
        **budget, **truth, "calibration_id": calibration["id"], "records": records,
    }, draws)
    return {
        "scope": "synthetic_pipeline_only", "physical_calibration_verified": False,
        "confirmatory_authorized": False, "intake": intake,
        "candidate_prediction_sha256": lock, "candidate_predictions": predictions,
        "paired_analysis": report,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("schedule", type=Path)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--draws", type=int, default=10000)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        schedule = json.loads(args.schedule.read_text(encoding="utf-8"))
        result = run(manifest, args.root, schedule["truth"], schedule["orders"], args.draws)
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
