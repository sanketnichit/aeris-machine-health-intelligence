"""Draft analysis of locked synthetic prospective-study fixtures, not a predictor."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import math
import random
from statistics import mean

CLASSES = ("healthy", "inner", "outer")
FAULTS = ("inner", "outer", "ball")
METHODS = ("point", "zero_common", "shared", "reference_control")
STATES = ("accepted", "abstain", "conflict", "unavailable", "invalid")
GUARDS = ("zero_common", "shared")


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("expected a finite number")
    if not math.isfinite(value):
        raise ValueError("expected a finite number")
    return Fraction(str(value))


def positive(value):
    x = number(value)
    if x <= 0:
        raise ValueError("speed must be positive")
    return x


def bounds(a, b, c):
    a, b, c = map(number, (a, b, c))
    if min(a, b, c) < 0 or max(a + c, b + c) >= 1:
        raise ValueError("invalid relative error budget")
    return a, b, c


def feasible_reference(p, s, a, b, c):
    """Independent exact-rational oracle, in speed units."""
    p, s = positive(p), positive(s)
    a, b, c = bounds(a, b, c)
    lo = max(p / (1 + a + c), s / (1 + b + c))
    hi = min(p / (1 - a - c), s / (1 - b - c))
    if a + b:
        lo = max(lo, abs(s - p) / (a + b))
    elif p != s:
        return None
    return (lo, hi) if lo <= hi else None


def reference_interval(value):
    if value is None:
        return None
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("reference must be [low, high] or null")
    lo, hi = map(positive, value)
    if lo > hi:
        raise ValueError("reversed reference interval")
    return lo, hi


def relation(interval, reference):
    if interval is None:
        return "conflict"
    if reference is None:
        return "reference_unavailable"
    lo, hi = interval
    rlo, rhi = reference
    if lo <= rlo and rhi <= hi:
        return "full"
    if hi < rlo or rhi < lo:
        return "disjoint"
    return "partial"


def identity(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("identifier must be nonempty")
    return value


def decision(value, method, interval, acquired, reference):
    if not isinstance(value, dict) or set(value) != {"state", "label"}:
        raise ValueError("decision must have state and label")
    state, label = value["state"], value["label"]
    if state not in STATES or (state == "accepted" and label not in FAULTS):
        raise ValueError("invalid decision")
    if state != "accepted" and label is not None:
        raise ValueError("nonaccepted decisions cannot have labels")
    if not acquired and state != "unavailable":
        raise ValueError("failed acquisition must be unavailable")
    if method == "reference_control" and reference is None and state != "unavailable":
        raise ValueError("reference control requires reference")
    if method not in GUARDS and state == "conflict":
        raise ValueError("point rule has no reference set")
    if acquired and method in GUARDS:
        if state in ("accepted", "abstain") and interval is None:
            raise ValueError("nonempty reference set required")
        if state == "conflict" and interval is not None:
            raise ValueError("conflict requires empty reference set")
    return state, label


def validate(fixture):
    """Require all scheduled records, including explicit acquisition failures."""
    if fixture.get("scope") != "synthetic_fixture_only" or fixture.get("arm") != "natural":
        raise ValueError("only synthetic natural-arm fixtures are supported")
    a, b, c = fixture["a"], fixture["b"], fixture["c"]
    bounds(a, b, c)
    calibration = identity(fixture["calibration_id"])
    specimens = fixture["specimens"]
    if not isinstance(specimens, dict) or set(specimens.values()) != set(CLASSES):
        raise ValueError("all three specimen classes required")
    for specimen in specimens:
        identity(specimen)
    pilot = fixture["pilot_ids"]
    if not isinstance(pilot, list) or any(identity(x) in specimens for x in pilot):
        raise ValueError("pilot/evaluation overlap")
    conditions = fixture["conditions"]
    if not isinstance(conditions, list) or not conditions:
        raise ValueError("conditions required")
    if len(set(map(identity, conditions))) != len(conditions):
        raise ValueError("duplicate conditions")
    repeats = fixture["repeats"]
    if type(repeats) is not int or not 1 <= repeats <= 100:
        raise ValueError("invalid repeat count")
    expected = set(product(specimens, conditions, range(1, repeats + 1)))
    seen = set()
    records = []
    for row in fixture["records"]:
        key = (row["specimen"], row["condition"], row["repeat"])
        if type(row["repeat"]) is not int or key not in expected or key in seen:
            raise ValueError("unexpected or duplicate scheduled record")
        seen.add(key)
        if row["calibration_id"] != calibration:
            raise ValueError("calibration identity mismatch")
        acquired = row["acquired"]
        if type(acquired) is not bool:
            raise ValueError("acquired must be boolean")
        ref = reference_interval(row["reference"])
        if acquired:
            p, s = row["p"], row["s"]
            intervals = {
                "zero_common": feasible_reference(p, s, a, b, 0),
                "shared": feasible_reference(p, s, a, b, c),
            }
        else:
            if any(row[k] is not None for k in ("p", "s", "reference")):
                raise ValueError("failed acquisition cannot carry measurements")
            intervals = dict.fromkeys(GUARDS)
        if set(row["decisions"]) != set(METHODS):
            raise ValueError("all four paired decisions required")
        methods = {}
        for method in METHODS:
            interval = intervals.get(method)
            state, label = decision(row["decisions"][method], method, interval, acquired, ref)
            rel = (
                relation(interval, ref) if acquired and method in GUARDS
                else "not_applicable"
            )
            methods[method] = {
                "state": state, "label": label, "relation": rel,
                "width": float(interval[1] - interval[0]) if interval else None,
            }
        records.append((key, specimens[key[0]], ref is not None, methods))
    if seen != expected:
        raise ValueError("missing scheduled record; include unavailable rows")
    return records


def ratio(n, d):
    return n / d if d else None


def summarize(rows, method):
    outcomes = [(label, methods[method]) for _, label, _, methods in rows]
    accepted = [(label, d) for label, d in outcomes if d["state"] == "accepted"]
    faults = [(label, d) for label, d in outcomes if label != "healthy"]
    accepted_faults = [(label, d) for label, d in accepted if label != "healthy"]
    healthy = len(outcomes) - len(faults)
    correct = sum(label == d["label"] for label, d in accepted_faults)
    wrong = len(accepted_faults) - correct
    false = len(accepted) - len(accepted_faults)
    widths = [d["width"] for _, d in outcomes if d["width"] is not None]
    return {
        "scheduled": len(rows), "damaged": len(faults), "healthy": healthy,
        "correct": correct, "wrong_damaged": wrong, "healthy_false": false,
        "correct_coverage": ratio(correct, len(faults)),
        "retained_damaged_error": ratio(wrong, len(accepted_faults)),
        "healthy_false_fraction": ratio(false, healthy),
        "all_suggestion_error": ratio(wrong + false, len(accepted)),
        "states": dict(Counter(d["state"] for _, d in outcomes)),
        "reference_relations": dict(Counter(d["relation"] for _, d in outcomes)),
        "mean_interval_width": mean(widths) if widths else None,
    }


def unsupported(d, partial=False):
    return int(d["state"] == "accepted" and (
        d["relation"] == "disjoint" or (partial and d["relation"] == "partial")
    ))


def specimen_metrics(rows):
    by_specimen = defaultdict(list)
    for row in rows:
        by_specimen[row[0][0]].append(row)
    strata = defaultdict(list)
    for group in by_specimen.values():
        label = group[0][1]
        n = len(group)
        valid = [m for _, _, has_ref, m in group if has_ref]
        def diff(m, partial=False):
            return unsupported(m["shared"], partial) - unsupported(m["zero_common"], partial)
        paired = [diff(m) for m in valid]
        partial = [diff(m, True) for m in valid]
        known = sum(paired)
        # Missing references can contribute only if that method accepted.
        missing = [m for _, _, has_ref, m in group if not has_ref]
        low = (known - sum(m["zero_common"]["state"] == "accepted" for m in missing)) / n
        high = (known + sum(m["shared"]["state"] == "accepted" for m in missing)) / n
        correct = {
            method: sum(m[method]["label"] == label for _, _, _, m in group) / n
            for method in GUARDS
        } if label != "healthy" else {}
        strata[label].append({
            "unsupported_delta": mean(paired) if paired else None,
            "partial_delta": mean(partial) if partial else None,
            "missing_low": low, "missing_high": high,
            "coverage_delta": correct["shared"] - correct["zero_common"] if correct else None,
            "coverage": correct.get("shared"),
        })
    return strata


def quantile(sorted_values, q):
    i = (len(sorted_values) - 1) * q
    low = int(i)
    return sorted_values[low] + (i - low) * (
        sorted_values[min(low + 1, len(sorted_values) - 1)] - sorted_values[low]
    )


def bootstrap(strata, field, draws=10_000, seed=20261129):
    classes = CLASSES if field not in ("coverage_delta", "coverage") else CLASSES[1:]
    groups = [[r[field] for r in strata[c]] for c in classes]
    if any(not g or any(v is None for v in g) for g in groups):
        return {"estimate": None, "interval": None, "informative": False}
    estimate = mean(mean(g) for g in groups)
    rng = random.Random(seed)
    samples = sorted(
        mean(mean(rng.choices(g, k=len(g))) for g in groups)
        for _ in range(draws)
    )
    # Conservative draft gate: no inference from degenerate bootstrap or
    # fewer than five nonzero specimen contributions. Not a rare-event CI.
    varying = sum(sum(v != 0 for v in g) for g in groups)
    informative = (
        all(len(g) >= 5 for g in groups) and varying >= 5
        and samples[0] < samples[-1]
    )
    return {
        "estimate": estimate,
        "interval": [quantile(samples, .025), quantile(samples, .975)],
        "lower_one_sided": quantile(samples, .05),
        "upper_one_sided": quantile(samples, .95),
        "informative": informative,
    }


def decision_gate(metrics, missing, sensitivity):
    """Provisional synthetic decision logic shared with the planning simulator."""
    u, p, d, c = (metrics[k] for k in (
        "unsupported_delta", "partial_delta", "coverage_delta", "coverage"
    ))
    if c["estimate"] == 0:
        status = "fail"
        reason = "zero correct fault coverage"
    elif missing > .05 or sensitivity[1] >= 0 or not all(
        x["informative"] for x in (u, p, d, c)
    ):
        status = "inconclusive"
        reason = "missingness, sensitivity or sparse/degenerate inference"
    elif p["upper_one_sided"] >= 0:
        status = "inconclusive"
        reason = "partial-overlap sensitivity does not establish superiority"
    elif u["upper_one_sided"] < 0 and d["lower_one_sided"] > -.10 and c["lower_one_sided"] > .30:
        status = "pass"
        reason = "all provisional synthetic gates met"
    else:
        status = "fail"
        reason = "joint provisional success criteria not met"
    return status, reason


def analyze(fixture, draws=10_000):
    """Descriptive synthetic report; never a confirmatory pass or authorization."""
    if type(draws) is not int or not 100 <= draws <= 100_000:
        raise ValueError("invalid bootstrap draw count")
    rows = validate(fixture)
    strata = specimen_metrics(rows)
    metrics = {f: bootstrap(strata, f, draws) for f in (
        "unsupported_delta", "partial_delta", "coverage_delta", "coverage"
    )}
    missing = sum(not has_ref for _, _, has_ref, _ in rows) / len(rows)
    sensitivity = [
        mean(mean(r[f] for r in strata[c]) for c in CLASSES)
        for f in ("missing_low", "missing_high")
    ]
    status, reason = decision_gate(metrics, missing, sensitivity)
    return {
        "scope": "synthetic_fixture_only", "confirmatory_authorized": False,
        "status": status, "reason": reason, "specimens": len(fixture["specimens"]),
        "scheduled_records": len(rows), "missing_reference_fraction": missing,
        "unsupported_delta_missingness_bounds": sensitivity, "bootstrap": metrics,
        "methods": {m: summarize(rows, m) for m in METHODS},
        "by_class": {
            label: {m: summarize([r for r in rows if r[1] == label], m) for m in METHODS}
            for label in CLASSES
        },
        "by_condition": {
            condition: {m: summarize([r for r in rows if r[0][1] == condition], m) for m in METHODS}
            for condition in fixture["conditions"]
        },
        "per_specimen": {
            specimen: {m: summarize([r for r in rows if r[0][0] == specimen], m)
                       for m in METHODS}
            for specimen in fixture["specimens"]
        },
        "reference_control_disagreement": {
            m: sum(methods[m]["label"] != methods["reference_control"]["label"]
                   for _, _, has_ref, methods in rows if has_ref)
            for m in METHODS if m != "reference_control"
        },
    }


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path, help="synthetic fixture JSON")
    parser.add_argument("--draws", type=int, default=10_000)
    args = parser.parse_args()
    try:
        fixture = json.loads(args.fixture.read_text(encoding="utf-8"))
        result = analyze(fixture, args.draws)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
