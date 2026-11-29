"""Synthetic contract tests; no physical or historical experimental data."""

from copy import deepcopy
from fractions import Fraction

import pytest

from research.prospective_bearing_analysis import (
    analyze,
    feasible_reference,
    reference_interval,
    relation,
    validate,
)


def outcome(label=None, state=None):
    return {"state": state or ("accepted" if label else "abstain"), "label": label}


def fixture(n=8):
    specimens = {
        f"{label}-{i}": label
        for label in ("healthy", "inner", "outer")
        for i in range(n)
    }
    records = []
    for specimen, label in specimens.items():
        i = int(specimen.split("-")[1])
        for repeat in (1, 2):
            biased = repeat == 1 and i % 3 != 0
            speed = 102 if biased else 100
            fault = label if label != "healthy" else None
            # Candidate coverage varies across specimens; some comparator
            # abstentions become accepted. All decisions are invented.
            shared = fault if repeat == 1 or i % 3 else None
            zero = fault if repeat == 1 else None
            records.append({
                "specimen": specimen, "condition": "synthetic-A",
                "repeat": repeat, "calibration_id": "fake-calibration",
                "acquired": True, "p": speed, "s": speed,
                "reference": [99.9, 100.1],
                "decisions": {
                    "point": outcome(fault),
                    "zero_common": outcome(zero),
                    "shared": outcome(shared),
                    "reference_control": outcome(fault),
                },
            })
    return {
        "scope": "synthetic_fixture_only", "arm": "natural",
        "a": .005, "b": .005, "c": .03,
        "calibration_id": "fake-calibration",
        "specimens": specimens, "pilot_ids": ["pilot-only"],
        "conditions": ["synthetic-A"], "repeats": 2, "records": records,
    }


def test_oracle_exact_containment_and_differential_conflict():
    assert feasible_reference(100, 100, 0, 0, 0) == (100, 100)
    assert feasible_reference(100, 101, 0, 0, .05) is None
    assert feasible_reference(100, 110, .01, .01, .20) is None
    assert feasible_reference(102, 102, .005, .005, 0) == (
        Fraction(20400, 201), Fraction(20400, 199)
    )
    ref = reference_interval([99.9, 100.1])
    assert relation(feasible_reference(102, 102, .005, .005, 0), ref) == "disjoint"
    assert relation(feasible_reference(102, 102, .005, .005, .03), ref) == "full"
    assert relation((100, 101), (99, 100)) == "partial"
    assert relation(None, ref) == "conflict"
    assert relation((100, 101), None) == "reference_unavailable"


@pytest.mark.parametrize("p,s,a,b,c", [
    (0, 100, 0, 0, 0), (100, float("nan"), 0, 0, 0),
    (True, 100, 0, 0, 0), (100, 100, -.01, 0, 0),
    (100, 100, .5, 0, .5),
])
def test_invalid_measurement_rejected(p, s, a, b, c):
    with pytest.raises(ValueError):
        feasible_reference(p, s, a, b, c)


@pytest.mark.parametrize("edit", [
    lambda f: f["records"].pop(),
    lambda f: f["records"].append(deepcopy(f["records"][0])),
    lambda f: f["pilot_ids"].append(next(iter(f["specimens"]))),
    lambda f: f["records"][0].update(calibration_id="other"),
    lambda f: f["records"][0].update(reference=[101, 99]),
    lambda f: f["records"][0]["decisions"].pop("shared"),
    lambda f: f.update(arm="stress"),
    lambda f: f.update(scope="physical"),
    lambda f: f["records"][0]["decisions"].update(shared=outcome("healthy")),
    lambda f: f["records"][0]["decisions"].update(shared=outcome("inner", "abstain")),
    lambda f: f["records"][0]["decisions"].update(shared=outcome(state="conflict")),
])
def test_invalid_contract_rejected(edit):
    f = fixture()
    edit(f)
    with pytest.raises(ValueError):
        validate(f)


def test_paired_report_reproducible_and_synthetic_only():
    f = fixture()
    result = analyze(f, draws=500)
    assert result == analyze(f, draws=500)
    assert result["confirmatory_authorized"] is False
    assert result["specimens"] == 24
    assert result["scheduled_records"] == 48
    assert result["missing_reference_fraction"] == 0
    assert result["bootstrap"]["unsupported_delta"]["estimate"] < 0
    assert result["methods"]["shared"]["reference_relations"]["full"] == 48
    assert result["methods"]["zero_common"]["reference_relations"]["disjoint"] == 15
    assert result["status"] == "pass"


def test_zero_suggestions_fail_not_perfect_precision():
    f = fixture()
    for row in f["records"]:
        row["decisions"]["shared"] = outcome()
    result = analyze(f, draws=100)
    assert result["status"] == "fail"
    assert result["methods"]["shared"]["all_suggestion_error"] is None
    assert result["methods"]["shared"]["retained_damaged_error"] is None
    assert result["methods"]["shared"]["correct_coverage"] == 0


def test_identical_methods_do_not_establish_superiority():
    f = fixture()
    f["c"] = 0
    for row in f["records"]:
        row["decisions"]["shared"] = deepcopy(row["decisions"]["zero_common"])
    assert analyze(f, draws=100)["status"] == "inconclusive"


def test_missing_acquisition_counts_in_denominator():
    f = fixture()
    row = next(r for r in f["records"] if r["specimen"] == "inner-0")
    row.update(acquired=False, p=None, s=None, reference=None)
    row["decisions"] = {method: outcome(state="unavailable") for method in row["decisions"]}
    result = analyze(f, draws=100)
    assert result["scheduled_records"] == 48
    assert result["methods"]["shared"]["damaged"] == 32
    assert result["methods"]["shared"]["states"]["unavailable"] == 1
    assert result["missing_reference_fraction"] == 1 / 48


def test_missing_reference_sensitivity_and_gate():
    f = fixture()
    for row in f["records"][:8]:
        row["reference"] = None
        row["decisions"]["reference_control"] = outcome(state="unavailable")
    result = analyze(f, draws=100)
    low, high = result["unsupported_delta_missingness_bounds"]
    assert low <= high
    assert result["status"] == "inconclusive"


def test_healthy_false_suggestion_is_in_all_suggestion_error():
    f = fixture()
    f["records"][0]["decisions"]["shared"] = outcome("inner")
    result = analyze(f, draws=100)
    stats = result["methods"]["shared"]
    assert stats["healthy_false"] == 1
    assert stats["healthy_false_fraction"] == 1 / 16
    assert stats["retained_damaged_error"] == 0
    assert stats["all_suggestion_error"] > 0


def test_cli_json_report(tmp_path):
    import json
    import subprocess
    import sys

    path = tmp_path / "synthetic.json"
    path.write_text(json.dumps(fixture()), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "research.prospective_bearing_analysis", str(path), "--draws", "100"],
        check=True, capture_output=True, text=True,
    )
    report = json.loads(result.stdout)
    assert report["scope"] == "synthetic_fixture_only"
    assert report["confirmatory_authorized"] is False
    assert len(report["per_specimen"]) == 24
