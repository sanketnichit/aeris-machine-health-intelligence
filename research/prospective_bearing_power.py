"""Hypothetical paired-study power planning; no bearing measurements are used."""

import argparse
from dataclasses import asdict, dataclass, replace
import json
import math

import numpy as np

from research.prospective_bearing_analysis import decision_gate

FIELDS = ("unsupported_delta", "partial_delta", "coverage_delta", "coverage")
SIZES = (15, 30, 45, 60, 90, 120)


@dataclass(frozen=True)
class Scenario:
    # Probabilities of paired acceptance: both, comparator only, candidate only.
    damaged_accept: tuple = (.50, .12, .10)
    healthy_accept: tuple = (.04, .04, .01)
    correct_given_accept: tuple = (.90, .90)
    disjoint: tuple = (.20, .02)
    partial: tuple = (.10, .06)
    acquisition_missing: float = .01
    reference_missing_given_acquired: float = .01
    specimen_icc: float = .30

    def validate(self):
        for values, length in (
            (self.damaged_accept, 3), (self.healthy_accept, 3),
            (self.correct_given_accept, 2), (self.disjoint, 2), (self.partial, 2),
        ):
            if len(values) != length or any(not 0 <= x <= 1 for x in values):
                raise ValueError("invalid probability vector")
        if max(sum(self.damaged_accept), sum(self.healthy_accept)) > 1:
            raise ValueError("acceptance probabilities exceed one")
        total = [d + p for d, p in zip(self.disjoint, self.partial)]
        if max(total) > 1:
            raise ValueError("reference categories exceed one")
        if self.disjoint[1] > self.disjoint[0] or total[1] > total[0]:
            raise ValueError("shared guard reference sets must not shrink")
        if any(not 0 <= x <= 1 for x in (
            self.acquisition_missing, self.reference_missing_given_acquired,
            self.specimen_icc,
        )):
            raise ValueError("invalid missingness or dependence")


BASE = Scenario()
SCENARIOS = {
    "illustrative": BASE,
    "weak_effect": replace(BASE, disjoint=(.035, .02), partial=(.08, .06)),
    "high_dependence": replace(BASE, specimen_icc=.80),
    "missing_reference": replace(BASE, reference_missing_given_acquired=.08),
    "coverage_loss": replace(BASE, damaged_accept=(.35, .27, .02)),
    "null": replace(
        BASE, damaged_accept=(.50, .10, .10), healthy_accept=(.04, .02, .02),
        disjoint=(.10, .10), partial=(.08, .08),
    ),
}


def draw_trial(scenario, per_class, repeats, rng):
    """Return paired specimen summaries from an invented probability model.

    A record reuses its specimen's latent uniform vector with probability
    sqrt(ICC), otherwise draws its own. For any fixed binary record endpoint
    this induces the specified within-specimen correlation before conditioning.
    The same vector drives both methods, preserving paired outcomes.
    """
    scenario.validate()
    if type(per_class) is not int or per_class < 1 or type(repeats) is not int or repeats < 1:
        raise ValueError("positive integer sample dimensions required")
    shape = (3, per_class, repeats, 5)
    independent = rng.random(shape)
    latent = rng.random((3, per_class, 1, 5))
    reuse = rng.random((3, per_class, repeats, 1)) < math.sqrt(scenario.specimen_icc)
    u = np.where(reuse, latent, independent)
    acquired = u[..., 0] >= scenario.acquisition_missing
    has_ref = acquired & (u[..., 1] >= scenario.reference_missing_given_acquired)
    acceptance = np.asarray([scenario.healthy_accept] + [scenario.damaged_accept] * 2)
    both, zero_only, shared_only = [acceptance[:, i, None, None] for i in range(3)]
    x = u[..., 2]
    zero = acquired & (x < both + zero_only)
    shared = acquired & ((x < both) | (
        (x >= both + zero_only) & (x < both + zero_only + shared_only)
    ))
    correct_zero = zero & (u[..., 3] < scenario.correct_given_accept[0])
    correct_shared = shared & (u[..., 3] < scenario.correct_given_accept[1])
    correct_zero[0] = False
    correct_shared[0] = False
    dz = zero & (u[..., 4] < scenario.disjoint[0])
    ds = shared & (u[..., 4] < scenario.disjoint[1])
    pz = zero & (u[..., 4] < sum((scenario.disjoint[0], scenario.partial[0])))
    ps = shared & (u[..., 4] < sum((scenario.disjoint[1], scenario.partial[1])))
    delta = ds.astype(float) - dz
    partial_delta = ps.astype(float) - pz
    known = np.where(has_ref, delta, 0).sum(axis=2)
    counts = has_ref.sum(axis=2)

    def reference_mean(values):
        return np.divide(
            np.where(has_ref, values, 0).sum(axis=2), counts,
            out=np.full(counts.shape, np.nan), where=counts != 0,
        )

    coverage = correct_shared.mean(axis=2)
    coverage_delta = coverage - correct_zero.mean(axis=2)
    low = (known - ((~has_ref) & zero).sum(axis=2)) / repeats
    high = (known + ((~has_ref) & shared).sum(axis=2)) / repeats
    return {
        "unsupported_delta": reference_mean(delta),
        "partial_delta": reference_mean(partial_delta),
        "coverage_delta": coverage_delta[1:],
        "coverage": coverage[1:],
        "missing": float(1 - has_ref.mean()),
        "missing_bounds": [float(low.mean()), float(high.mean())],
        "comparator_correct_coverage": float(correct_zero[1:].mean()),
        "candidate_correct_coverage": float(coverage[1:].mean()),
        "comparator_definite_rate": float(dz[has_ref].mean()) if has_ref.any() else None,
        "candidate_definite_rate": float(ds[has_ref].mean()) if has_ref.any() else None,
    }


def bootstrap_summary(groups, indices):
    """Vectorized version of the draft specimen-stratified bootstrap."""
    if not np.isfinite(groups).all():
        return {"estimate": None, "interval": None, "informative": False}
    classes, n = groups.shape
    sampled = groups[np.arange(classes)[:, None, None], indices]
    distribution = sampled.mean(axis=(0, 2))
    lower, upper, l95, u95 = np.quantile(distribution, [.025, .975, .05, .95])
    return {
        "estimate": float(groups.mean()),
        "interval": [float(lower), float(upper)],
        "lower_one_sided": float(l95),
        "upper_one_sided": float(u95),
        "informative": bool(n >= 5 and np.count_nonzero(groups) >= 5
                            and distribution.min() < distribution.max()),
    }


def evaluate_trial(data, rng, bootstrap_draws):
    n = data["unsupported_delta"].shape[1]
    indices = rng.integers(0, n, size=(3, bootstrap_draws, n))
    metrics = {
        field: bootstrap_summary(
            data[field], indices if data[field].shape[0] == 3 else indices[1:]
        )
        for field in FIELDS
    }
    # Reuse the actual provisional gate, not a different significance rule.
    status, reason = decision_gate(metrics, data["missing"], data["missing_bounds"])
    return status, reason


def wilson(successes, trials):
    """95% Monte Carlo interval, not a diagnostic performance interval."""
    z = 1.959963984540054
    p = successes / trials
    den = 1 + z * z / trials
    center = (p + z * z / (2 * trials)) / den
    half = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials**2)) / den
    return [0. if successes == 0 else max(0., center - half),
            1. if successes == trials else min(1., center + half)]


def plan(scenario, sizes=SIZES, *, repeats=8, trials=200, bootstrap_draws=500, seed=20261129):
    scenario.validate()
    if not sizes or len(set(sizes)) != len(sizes) or any(
        type(n) is not int or n % 3 or not 15 <= n <= 600 for n in sizes
    ):
        raise ValueError("unique balanced sizes from 15 to 600 required")
    if type(repeats) is not int or not 1 <= repeats <= 32:
        raise ValueError("repeats must be 1 to 32")
    if type(trials) is not int or not 10 <= trials <= 5000:
        raise ValueError("trials must be 10 to 5000")
    if type(bootstrap_draws) is not int or not 100 <= bootstrap_draws <= 10000:
        raise ValueError("bootstrap draws must be 100 to 10000")
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("seed must be a nonnegative 32-bit integer")
    if sum(sizes) * trials * bootstrap_draws > 300_000_000:
        raise ValueError("requested simulation exceeds planning compute budget")
    rows = []
    for size in sorted(sizes):
        rng = np.random.default_rng(np.random.SeedSequence([seed, size, repeats]))
        counts = dict.fromkeys(("pass", "fail", "inconclusive"), 0)
        reasons = {}
        summaries = []
        for _ in range(trials):
            data = draw_trial(scenario, size // 3, repeats, rng)
            status, reason = evaluate_trial(data, rng, bootstrap_draws)
            counts[status] += 1
            reasons[reason] = reasons.get(reason, 0) + 1
            summaries.append(data)
        fields = (
            "missing", "comparator_correct_coverage", "candidate_correct_coverage",
            "comparator_definite_rate", "candidate_definite_rate",
        )
        averages = {}
        for field in fields:
            values = [d[field] for d in summaries if d[field] is not None]
            averages[field] = float(np.mean(values)) if values else None
        rows.append({
            "evaluation_specimens": size, "pilot_specimens_excluded": 9,
            "scheduled_evaluation_recordings": size * repeats,
            "status_counts": counts, "reasons": reasons,
            "simulated_joint_pass_fraction": counts["pass"] / trials,
            "monte_carlo_interval": wilson(counts["pass"], trials),
            "simulated_mean_endpoints": averages,
        })
    return {
        "scope": "hypothetical_planning_only",
        "confirmatory_authorized": False,
        "final_sample_size_recommended": None,
        "assumptions": asdict(scenario), "seed": seed,
        "trials_per_size": trials, "bootstrap_draws": bootstrap_draws,
        "repeats_per_specimen": repeats, "results": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=SCENARIOS, default="illustrative")
    parser.add_argument("--sizes", nargs="+", type=int, default=SIZES)
    parser.add_argument("--repeats", type=int, default=8)
    parser.add_argument("--trials", type=int, default=200)
    parser.add_argument("--bootstrap-draws", type=int, default=500)
    parser.add_argument("--seed", type=int, default=20261129)
    args = parser.parse_args()
    try:
        report = plan(SCENARIOS[args.scenario], args.sizes, repeats=args.repeats,
                      trials=args.trials, bootstrap_draws=args.bootstrap_draws, seed=args.seed)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
