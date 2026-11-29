from research.prospective_reference_comparison import (
    audit, contains, direct_compatibility, reference_sets, subset,
)


def test_equal_total_budgets_can_hide_differential_conflict():
    result = reference_sets(100, 102, .005, .005, .03)
    assert result["marginal_total"] is not None
    assert contains(result["marginal_total"], 100)
    assert result["shared"] is None
    assert not direct_compatibility(100, 102, .005, .005, .03, 100)


def test_shared_constraint_can_tighten_without_conflict():
    result = reference_sets(100, 102.1, .01, .01, .1)
    assert result["shared"] is not None
    assert subset(result["shared"], result["marginal_total"])
    assert result["shared"][0] > result["marginal_total"][0]
    assert result["shared"][1] == result["marginal_total"][1]


def test_identical_indications_can_make_shared_constraint_redundant():
    result = reference_sets(102, 102, .005, .005, .03)
    assert result["shared"] == result["marginal_total"]
    assert contains(result["shared"], 100)
    assert not contains(result["zero_common"], 100)


def test_fixed_grid_invariants():
    report = audit()
    assert report["cases"] == 4356
    assert 0 < report["compatible_decompositions"] < report["cases"]
    assert report["shared_nonempty_strictly_tighter"] > 0
    assert report["marginal_nonempty_shared_conflict"] > 0
    assert report["methods"]["shared"]["contains"] == report["compatible_decompositions"]
    for counts in report["methods"].values():
        assert sum(counts.values()) == report["cases"]
    assert not report["spectral_performance_evaluated"]
    assert not report["physical_calibration_verified"]


def test_exact_grid_counts():
    report = audit()
    assert report["shared_nonempty_strictly_tighter"] == 140
    assert report["marginal_nonempty_shared_conflict"] == 1880
    assert report["methods"]["shared"] == {"conflict": 3484, "contains": 496, "excludes": 376}


def test_matched_equal_intervals_produce_identical_decisions():
    import numpy as np
    from research.prospective_reference_comparison import spectral_comparison

    f = np.arange(4097) * 12000 / 8192
    p = np.zeros_like(f)
    p[36] = 1.
    orders = {"inner": 5.3, "outer": 3.6, "ball": 4.3}
    result = spectral_comparison((f, [p] * 4), 600, 600, .005, .005, .03, orders)
    assert result["shared"] == result["marginal_total"]
    assert result["shared"] == result["primary_total"]
    assert result["shared"]["state"] == "accepted"
    assert result["shared"]["label"] == "inner"


def test_spectral_comparison_preserves_differential_conflict():
    import numpy as np
    from research.prospective_reference_comparison import spectral_comparison

    f = np.arange(4097) * 12000 / 8192
    p = np.zeros_like(f)
    p[36] = 1.
    orders = {"inner": 5.3, "outer": 3.6, "ball": 4.3}
    result = spectral_comparison((f, [p] * 4), 600, 612, .005, .005, .03, orders)
    assert result["shared"]["state"] == "conflict"
    assert result["marginal_total"]["state"] in ("accepted", "abstain")
    assert result["zero_common"]["state"] == "conflict"


def test_synthetic_spectral_audit_reports_all_scenarios():
    from research.prospective_reference_comparison import synthetic_spectral_audit

    report = synthetic_spectral_audit()
    assert report["waveforms"] == 18
    assert report["paired_scenarios"] == 54
    assert not report["physical_calibration_verified"]
    assert not report["confirmatory_authorized"]
    for counts in report["methods"].values():
        assert sum(counts["states"].values()) == 54
    assert report["methods"]["shared"]["states"]["conflict"] == 18
    for comparison in report["marginal_to_shared"].values():
        assert sum(comparison["state_transitions"].values()) == 18
        assert comparison["label_disagreements_when_both_accept"] == 0
    for scenario in ("aligned", "shared_bias"):
        assert all(key.split("->")[0] == key.split("->")[1]
                   for key in report["marginal_to_shared"][scenario]["state_transitions"])
    for row in report["rows"]:
        if row["scenario"] in ("aligned", "shared_bias"):
            assert row["methods"]["shared"] == row["methods"]["marginal_total"]
