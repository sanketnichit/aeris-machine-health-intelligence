"""Exact set-level comparison of matched deterministic speed-error models.

The finite grid is synthetic. No spectral performance or calibration is inferred.
"""

from itertools import product
import json

from research.prospective_bearing_analysis import bounds, feasible_reference, positive


def reference_sets(p, s, a, b, c):
    """All intervals in speed units; both uncertainty-aware controls use A+C/B+C."""
    primary, secondary = positive(p), positive(s)
    aa, bb, cc = bounds(a, b, c)
    primary_total = (primary / (1 + aa + cc), primary / (1 - aa - cc))
    secondary_total = (secondary / (1 + bb + cc), secondary / (1 - bb - cc))
    lo = max(primary_total[0], secondary_total[0])
    hi = min(primary_total[1], secondary_total[1])
    return {
        "primary_total": primary_total,
        "marginal_total": (lo, hi) if lo <= hi else None,
        "zero_common": feasible_reference(p, s, a, b, 0),
        "shared": feasible_reference(p, s, a, b, c),
    }


def subset(inner, outer):
    return inner is None or (
        outer is not None and outer[0] <= inner[0] <= inner[1] <= outer[1]
    )


def contains(interval, reference):
    return interval is not None and interval[0] <= reference <= interval[1]


def direct_compatibility(p, s, a, b, c, reference):
    """Independent check at a specified R using the three latent-error intervals."""
    p, s, reference = map(positive, (p, s, reference))
    a, b, c = bounds(a, b, c)
    u, v = p / reference - 1, s / reference - 1
    return max(-c, u - a, v - b) <= min(c, u + a, v + b)


def audit():
    reference = 100
    speeds = tuple(range(95, 106))
    individual = (0, .005, .01)
    common = (0, .01, .03, .05)
    names = ("primary_total", "marginal_total", "zero_common", "shared")
    methods = {k: dict(conflict=0, contains=0, excludes=0) for k in names}
    valid = strict = rejected_marginal = total = 0
    for p, s, a, b, c in product(speeds, speeds, individual, individual, common):
        intervals = reference_sets(p, s, a, b, c)
        primary, marginal, zero, shared = (intervals[k] for k in names)
        total += 1
        if not (subset(zero, shared) and subset(shared, marginal) and subset(marginal, primary)):
            raise AssertionError("exact reference-set nesting violated")
        if c == 0 and not zero == shared == marginal:
            raise AssertionError("zero common budget must recover marginal intersection")
        compatible = direct_compatibility(p, s, a, b, c, reference)
        if contains(shared, reference) != compatible:
            raise AssertionError("projection disagrees with latent-error feasibility at R")
        valid += int(compatible)
        strict += int(shared is not None and shared != marginal)
        rejected_marginal += int(shared is None and marginal is not None)
        for name, interval in intervals.items():
            category = "conflict" if interval is None else (
                "contains" if contains(interval, reference) else "excludes"
            )
            methods[name][category] += 1
    return {
        "scope": "synthetic_reference_set_comparison_only",
        "physical_calibration_verified": False,
        "spectral_performance_evaluated": False,
        "reference": reference, "speeds": speeds,
        "individual_budgets": individual, "common_budgets": common,
        "cases": total, "compatible_decompositions": valid,
        "shared_nonempty_strictly_tighter": strict,
        "marginal_nonempty_shared_conflict": rejected_marginal,
        "methods": methods,
    }

def spectral_comparison(spectra, p, s, a, b, c, orders):
    """Use one stability verifier and one conversion policy for every set arm.

    Inputs are fixed synthetic spectra in the frozen recipe, not a new
    physical predictor. Neither a reference measurement nor truth enters.
    """
    from fractions import Fraction
    import math

    from research.mfpt_order_uncertainty import TOL
    from research.mfpt_transfer import FLOOR, MARGIN
    from research.prospective_bearing_pipeline import centers_for, point
    from src.order_breakpoints import verify_breakpoints

    intervals = reference_sets(p, s, a, b, c)
    if set(orders) != {"inner", "outer", "ball"}:
        raise ValueError("three effective orders required")
    for value in orders.values():
        positive(value)
    results = {}
    for name, interval in intervals.items():
        if interval is None:
            results[name] = {"state": "conflict", "label": None, "reason": "empty_set",
                             "interval_rpm": None, "width_rpm": None}
            continue
        lo, hi = interval
        result = {"interval_rpm": [float(lo), float(hi)], "width_rpm": float(hi - lo)}
        try:
            # Use one represented anchor for all frequency centers in this arm.
            # Convert each exact scale endpoint outward relative to that anchor.
            anchor = float((lo + hi) / 2)
            anchor_exact = Fraction.from_float(anchor)
            low_scale, high_scale = lo / anchor_exact, hi / anchor_exact
            lower, upper = float(low_scale), float(high_scale)
            if Fraction.from_float(lower) > low_scale:
                lower = math.nextafter(lower, -math.inf)
            if Fraction.from_float(upper) < high_scale:
                upper = math.nextafter(upper, math.inf)
            scale = (min(1., lower), max(1., upper))
            if not .5 <= scale[0] <= 1 <= scale[1] <= 1.5:
                raise ValueError("unsupported scale interval")
            centers = centers_for(anchor, orders, scale[1])
            checked = verify_breakpoints(*spectra, centers, scale, TOL, FLOOR, MARGIN)
            label = checked["suggestion"]
            if label is not None and point(spectra, centers)["label"] != label:
                raise ValueError("anchor disagreement")
            result.update(state="accepted" if label else "abstain", label=label,
                          reason=checked["reason"], cells_checked=checked["cells_checked"])
        except (ValueError, ArithmeticError):
            result.update(state="invalid", label=None, reason="unsupported_numerical_domain")
        results[name] = result
    return results


def synthetic_spectral_audit():
    """Small paired waveform experiment; counts are scenario outcomes only."""
    import numpy as np

    from research.mfpt_order_uncertainty import envelope_bins
    from research.mfpt_transfer import RATE, WINDOW, WINDOWS
    from research.prospective_bearing_pipeline import centers_for, point

    orders = {"inner": 5.3, "outer": 3.6, "ball": 4.3}
    t = np.arange(WINDOW * WINDOWS) / RATE
    rng = np.random.default_rng(20261129)
    rows = []
    for rpm, truth, noise in product((900, 1500, 2100), ("healthy", "inner", "outer"), (0., .05)):
        modulation_hz = 211. if truth == "healthy" else rpm * orders[truth] / 60
        signal = (1 + .7 * np.cos(2 * np.pi * modulation_hz * t)) * np.sin(
            2 * np.pi * 3200 * t
        ) + noise * rng.normal(size=t.size)
        bins = [envelope_bins(signal[i * WINDOW:(i + 1) * WINDOW]) for i in range(WINDOWS)]
        spectra = (bins[0][0], [power for _, power in bins])
        # Three deliberately different models of speed-indication error.
        # Numbers are artificial, not estimates of instrument accuracy.
        for scenario, p, s in (("aligned", rpm, rpm),
                               ("shared_bias", rpm * 102 / 100, rpm * 102 / 100),
                               ("differential", rpm, rpm * 102 / 100)):
            intervals = reference_sets(p, s, .005, .005, .03)
            decisions = spectral_comparison(spectra, p, s, .005, .005, .03, orders)
            for name, result in decisions.items():
                result["contains_injected_reference"] = contains(intervals[name], rpm)
            rows.append({"rpm": rpm, "truth": truth, "noise_sd": noise, "scenario": scenario,
                         "point": point(spectra, centers_for(p, orders)), "methods": decisions})
    counts = {}
    for name in rows[0]["methods"]:
        outcomes = [row["methods"][name] for row in rows]
        counts[name] = {
            "states": {state: sum(d["state"] == state for d in outcomes)
                       for state in ("accepted", "abstain", "conflict", "invalid")},
            "correct_damaged": sum(row["truth"] != "healthy" and
                                   row["methods"][name]["label"] == row["truth"] for row in rows),
            "healthy_false": sum(row["truth"] == "healthy" and
                                 row["methods"][name]["state"] == "accepted" for row in rows),
            "unsupported_acceptance": sum(d["state"] == "accepted" and
                                          not d["contains_injected_reference"] for d in outcomes),
        }
    transitions = {}
    for scenario in ("aligned", "shared_bias", "differential"):
        paired = [row for row in rows if row["scenario"] == scenario]
        cells = {}
        for row in paired:
            marginal, shared = (row["methods"][name] for name in ("marginal_total", "shared"))
            key = marginal["state"] + "->" + shared["state"]
            cells[key] = cells.get(key, 0) + 1
        transitions[scenario] = {
            "state_transitions": cells,
            "label_disagreements_when_both_accept": sum(
                row["methods"]["marginal_total"]["state"] == "accepted"
                and row["methods"]["shared"]["state"] == "accepted"
                and row["methods"]["marginal_total"]["label"] != row["methods"]["shared"]["label"]
                for row in paired
            ),
            "marginal_accept_shared_conflict": sum(
                row["methods"]["marginal_total"]["state"] == "accepted"
                and row["methods"]["shared"]["state"] == "conflict"
                for row in paired
            ),
            "marginal_accept_shared_conflict_with_reference_in_marginal": sum(
                row["methods"]["marginal_total"]["state"] == "accepted"
                and row["methods"]["shared"]["state"] == "conflict"
                and row["methods"]["marginal_total"]["contains_injected_reference"]
                for row in paired
            ),
        }
    return {"scope": "synthetic_matched_spectral_comparison_only",
            "physical_calibration_verified": False, "confirmatory_authorized": False,
            "waveforms": 18, "paired_scenarios": len(rows), "methods": counts,
            "marginal_to_shared": transitions, "rows": rows}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spectral", action="store_true", help="run synthetic spectral comparison")
    args = parser.parse_args()
    print(json.dumps(synthetic_spectral_audit() if args.spectral else audit(),
                     indent=2, sort_keys=True, allow_nan=False))
