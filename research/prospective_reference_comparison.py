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


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
