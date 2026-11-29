from dataclasses import replace

import numpy as np
import pytest

from research.prospective_bearing_power import (
    BASE, SCENARIOS, bootstrap_summary, draw_trial, plan, wilson,
)


def test_perfect_missingness_never_creates_reference_evidence():
    d = draw_trial(replace(BASE, acquisition_missing=1), 5, 8, np.random.default_rng(1))
    assert d["missing"] == 1
    assert np.isnan(d["unsupported_delta"]).all()
    assert d["candidate_correct_coverage"] == 0
    assert d["missing_bounds"] == [0, 0]
    assert d["candidate_definite_rate"] is None


def test_no_shared_effect_does_not_pass_when_paired_outputs_identical():
    s = replace(SCENARIOS["null"], damaged_accept=(.65, 0, 0),
                healthy_accept=(.05, 0, 0))
    report = plan(s, [15], trials=10, bootstrap_draws=100)
    assert report["results"][0]["status_counts"]["pass"] == 0
    assert report["final_sample_size_recommended"] is None


def test_zero_coverage_fails():
    s = replace(BASE, damaged_accept=(0, .8, 0))
    result = plan(s, [15], trials=10, bootstrap_draws=100)["results"][0]
    assert result["status_counts"]["fail"] == 10


def test_complete_specimen_dependence_does_not_create_extra_information():
    d = draw_trial(replace(BASE, specimen_icc=1), 10, 8, np.random.default_rng(3))
    for field in ("unsupported_delta", "coverage", "coverage_delta"):
        values = d[field][np.isfinite(d[field])]
        assert np.all(values == np.round(values))


def test_bootstrap_constant_and_missing_are_not_informative():
    indices = np.random.default_rng(4).integers(0, 5, size=(3, 100, 5))
    assert not bootstrap_summary(np.ones((3, 5)), indices)["informative"]
    assert bootstrap_summary(np.full((3, 5), np.nan), indices)["estimate"] is None


def test_reproducibility_and_balanced_sizes():
    a = plan(BASE, [30, 15], trials=10, bootstrap_draws=100)
    assert a == plan(BASE, [15, 30], trials=10, bootstrap_draws=100)
    assert a["scope"] == "hypothetical_planning_only"
    assert not a["confirmatory_authorized"]
    assert a["final_sample_size_recommended"] is None
    for row in a["results"]:
        assert sum(row["status_counts"].values()) == 10
        assert row["scheduled_evaluation_recordings"] == row["evaluation_specimens"] * 8
        lo, hi = row["monte_carlo_interval"]
        assert lo <= row["simulated_joint_pass_fraction"] <= hi


@pytest.mark.parametrize("scenario", [
    replace(BASE, specimen_icc=float("nan")), replace(BASE, damaged_accept=(.8, .8, 0)),
    replace(BASE, disjoint=(.01, .02)), replace(BASE, partial=(.9, .9)),
])
def test_impossible_assumptions_rejected(scenario):
    with pytest.raises(ValueError):
        scenario.validate()


@pytest.mark.parametrize("kwargs", [
    {"sizes": [16]}, {"sizes": [15, 15]}, {"trials": 0}, {"seed": -1},
    {"bootstrap_draws": 1}, {"repeats": 0},
])
def test_invalid_planning_request(kwargs):
    with pytest.raises(ValueError):
        plan(BASE, **kwargs)


def test_monte_carlo_interval_is_not_zero_width_at_extremes():
    assert wilson(0, 200)[1] > 0
    assert wilson(200, 200)[0] < 1
