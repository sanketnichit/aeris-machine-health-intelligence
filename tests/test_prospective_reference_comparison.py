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
