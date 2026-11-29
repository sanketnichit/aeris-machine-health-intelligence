"""Integration tests use invented amplitude-modulated waveforms only."""

from copy import deepcopy
import hashlib

import numpy as np
import pytest

from research.prospective_bearing_pipeline import (
    BLIND_FIELDS, INPUT_RATE, run, score_blind, spectra_from_capture,
)

ORDERS = {"inner": 5.3, "outer": 3.6, "ball": 4.3}
POLICY = {
    "nominal_hz": INPUT_RATE, "relative_rate_tolerance": .001,
    "max_gap_factor": 1.1, "minimum_span_s": 2.8, "clip_abs_m_s2": 10.,
}
BUDGET = {"a": .001, "b": .001, "c": .001}


def waveform(frequency, phase):
    t = np.arange(3 * INPUT_RATE) / INPUT_RATE
    x = (1 + .7 * np.cos(2 * np.pi * frequency * t)) * np.sin(
        2 * np.pi * 3200 * t + phase
    )
    return ("time_s,acceleration_m_s2\n" + "".join(
        f"{a:.12f},{b:.9f}\n" for a, b in zip(t, x)
    )).encode()


@pytest.fixture(scope="module")
def dataset(tmp_path_factory):
    root = tmp_path_factory.mktemp("synthetic-bearing")
    captures = []
    for index, label in enumerate(("healthy", "inner", "outer")):
        frequency = 211. if label == "healthy" else 25 * ORDERS[label]
        raw = waveform(frequency, index * .1)
        path = f"{label}.csv"
        (root / path).write_bytes(raw)
        captures.append({
            "record_id": label, "specimen_id": label, "condition_id": "c1", "repeat": 1,
            "rig_id": "invented-rig", "lot_id": "invented-lot", "session_id": "synthetic",
            "calibration_id": "fake-cal", "acquired_at": "2026-11-29T00:00:00Z",
            "acquired": True, "path": path, "sha256": hashlib.sha256(raw).hexdigest(),
            "p_rpm": 1500, "s_rpm": 1500, "reference_rpm": [1499.9, 1500.1],
        })
    manifest = {
        "scope": "synthetic_pilot", "phase": "pilot",
        "calibration": {
            "id": "fake-cal", "reference_certificate_id": "fake-cert",
            "reference_uncertainty_convention": "invented interval",
            "primary_chain_id": "p", "secondary_chain_id": "s", "reference_chain_id": "r",
            "shared_dependencies": "synthetic", "budget_justification": "synthetic",
            "valid_from": "2026-01-01T00:00:00Z", "valid_until": "2027-01-01T00:00:00Z",
            "budget": BUDGET,
        },
        "waveform_policy": POLICY, "scheduled_ids": [r["record_id"] for r in captures],
        "captures": captures,
    }
    truth = {
        "specimens": {r["specimen_id"]: r["specimen_id"] for r in captures},
        "pilot_ids": [], "conditions": ["c1"], "repeats": 1,
    }
    return root, manifest, truth


def test_complete_synthetic_pipeline(dataset):
    root, manifest, truth = dataset
    result = run(manifest, root, truth, ORDERS, draws=100)
    assert not result["confirmatory_authorized"]
    assert not result["physical_calibration_verified"]
    assert result["intake"]["scheduled"] == 3
    paired = result["paired_analysis"]
    assert paired["scheduled_records"] == 3
    assert paired["methods"]["point"]["correct"] == 2
    assert paired["methods"]["shared"]["correct"] == 2
    assert paired["methods"]["shared"]["healthy_false"] == 0
    assert paired["status"] == "inconclusive"
    assert len(result["candidate_prediction_sha256"]) == 64


def test_reference_and_label_changes_do_not_change_candidate_lock(dataset):
    root, manifest, truth = dataset
    original = run(manifest, root, truth, ORDERS, draws=100)
    altered = deepcopy(manifest)
    altered["captures"][1]["reference_rpm"] = [1400, 1401]
    swapped = deepcopy(truth)
    swapped["specimens"].update(inner="outer", outer="inner")
    result = run(altered, root, swapped, ORDERS, draws=100)
    assert result["candidate_prediction_sha256"] == original["candidate_prediction_sha256"]
    assert result["candidate_predictions"] == original["candidate_predictions"]
    assert result["intake"]["flagged"] == 1
    assert result["paired_analysis"]["methods"]["point"]["correct"] == 0


def test_scoring_interface_rejects_reference_and_labels(dataset):
    root, manifest, _ = dataset
    row = {k: manifest["captures"][0][k] for k in BLIND_FIELDS}
    for key in ("reference_rpm", "truth"):
        with pytest.raises(ValueError):
            score_blind({**row, key: "forbidden"}, root, POLICY, BUDGET, ORDERS)


def test_reject_physical_scope(dataset):
    root, manifest, truth = dataset
    with pytest.raises(ValueError):
        run({**manifest, "scope": "laboratory_pilot_intake"}, root, truth, ORDERS, draws=100)


def test_insufficient_samples_are_not_diagnostic():
    raw = b"time_s,acceleration_m_s2\n0,1\n0.0000390625,2\n"
    spectra, reasons = spectra_from_capture(
        raw, hashlib.sha256(raw).hexdigest(), {**POLICY, "minimum_span_s": .00001}
    )
    assert spectra is None
    assert reasons == ["insufficient_samples_for_frozen_windows"]


def test_unavailable_scheduled_capture_remains_in_report(dataset):
    root, manifest, truth = dataset
    missing = deepcopy(manifest)
    row = missing["captures"][2]
    row.update(acquired=False, path=None, sha256=None, p_rpm=None, s_rpm=None,
               reference_rpm=None, failure_reason="invented dropout")
    report = run(missing, root, truth, ORDERS, draws=100)
    assert report["paired_analysis"]["scheduled_records"] == 3
    assert report["paired_analysis"]["methods"]["point"]["states"]["unavailable"] == 1


def test_shared_guard_failure_does_not_erase_valid_controls(dataset, monkeypatch):
    from research import prospective_bearing_pipeline as pipeline

    root, manifest, _ = dataset
    row = {k: manifest["captures"][1][k] for k in BLIND_FIELDS}
    original_guard = pipeline.guard

    def selective_failure(spectra, p, s, orders, budget, common):
        if common:
            raise ValueError("synthetic method-specific domain failure")
        return original_guard(spectra, p, s, orders, budget, common)

    monkeypatch.setattr(pipeline, "guard", selective_failure)
    decisions, spectra, reasons = score_blind(row, root, POLICY, BUDGET, ORDERS)
    assert decisions["point"] == {"state": "accepted", "label": "inner"}
    assert decisions["zero_common"] == {"state": "accepted", "label": "inner"}
    assert decisions["shared"] == {"state": "invalid", "label": None}
    assert spectra is not None
    assert "shared:unsupported_guard_inputs" in reasons
    assert pipeline.reference_control(spectra, [1499.9, 1500.1], ORDERS)["label"] == "inner"


def test_conflicting_indications_preserve_point_comparator(dataset):
    root, manifest, _ = dataset
    row = {k: manifest["captures"][1][k] for k in BLIND_FIELDS}
    row["s_rpm"] = 1530
    decisions, spectra, _ = score_blind(row, root, POLICY, BUDGET, ORDERS)
    assert decisions["point"]["label"] == "inner"
    assert decisions["zero_common"]["state"] == "conflict"
    assert decisions["shared"]["state"] == "conflict"
    assert spectra is not None


def test_clipped_capture_withholds_all_spectral_methods(dataset):
    root, manifest, _ = dataset
    row = {k: manifest["captures"][1][k] for k in BLIND_FIELDS}
    decisions, spectra, reasons = score_blind(
        row, root, {**POLICY, "clip_abs_m_s2": .1}, BUDGET, ORDERS
    )
    assert all(d["state"] == "unavailable" for d in decisions.values())
    assert spectra is None
    assert "clipping_threshold_reached" in reasons


def test_nonuniform_stored_grid_not_silently_resampled():
    raw = b"time_s,acceleration_m_s2\n0,1\n0.0000389,2\n0.000078125,3\n"
    # The mean rate and gap pass intake; the middle sample is shifted by
    # less than a microsecond but more than the pipeline grid tolerance.
    spectra, reasons = spectra_from_capture(
        raw, hashlib.sha256(raw).hexdigest(), {**POLICY, "minimum_span_s": .00001}
    )
    assert spectra is None
    assert reasons == ["nonuniform_synthetic_timebase"]


@pytest.mark.parametrize("rpm,label", [(900, "inner"), (1200, "outer"), (1800, "inner"), (2100, "outer")])
def test_clean_and_noisy_signals_at_new_speeds(tmp_path, rpm, label):
    t = np.arange(3 * INPUT_RATE) / INPUT_RATE
    rng = np.random.default_rng(20261129)
    frequency = rpm / 60 * ORDERS[label]
    x = (1 + .7 * np.cos(2 * np.pi * frequency * t)) * np.sin(
        2 * np.pi * 3200 * t
    ) + .05 * rng.normal(size=t.size)
    raw = ("time_s,acceleration_m_s2\n" + "".join(
        f"{a:.12f},{b:.9f}\n" for a, b in zip(t, x)
    )).encode()
    (tmp_path / "signal.csv").write_bytes(raw)
    row = {"record_id": "stress", "acquired": True, "path": "signal.csv",
           "sha256": hashlib.sha256(raw).hexdigest(), "p_rpm": rpm, "s_rpm": rpm}
    decisions, spectra, _ = score_blind(row, tmp_path, POLICY, BUDGET, ORDERS)
    assert decisions["point"]["label"] == label
    assert spectra is not None
    # Conservative abstention is permitted; never require acceptance at a
    # particular speed just to satisfy an invented fixture.
    for method in ("zero_common", "shared"):
        assert decisions[method]["state"] in ("accepted", "abstain")
        if decisions[method]["state"] == "accepted":
            assert decisions[method]["label"] == label


def test_competing_orders_withhold_point_and_guards(tmp_path):
    t = np.arange(3 * INPUT_RATE) / INPUT_RATE
    envelope = 1 + .3 * np.cos(2 * np.pi * 25 * ORDERS["inner"] * t)
    envelope += .3 * np.cos(2 * np.pi * 25 * ORDERS["outer"] * t)
    x = envelope * np.sin(2 * np.pi * 3200 * t)
    raw = ("time_s,acceleration_m_s2\n" + "".join(
        f"{a:.12f},{b:.9f}\n" for a, b in zip(t, x)
    )).encode()
    (tmp_path / "competing.csv").write_bytes(raw)
    row = {"record_id": "competing", "acquired": True, "path": "competing.csv",
           "sha256": hashlib.sha256(raw).hexdigest(), "p_rpm": 1500, "s_rpm": 1500}
    decisions, spectra, _ = score_blind(row, tmp_path, POLICY, BUDGET, ORDERS)
    assert spectra is not None
    assert all(d["state"] == "abstain" for d in decisions.values())


def test_agreement_with_shared_bias_is_not_reference_validity(dataset):
    from research import prospective_bearing_pipeline as pipeline

    root, manifest, _ = dataset
    row = {k: manifest["captures"][1][k] for k in BLIND_FIELDS}
    row.update(p_rpm=1530, s_rpm=1530)
    budget = {"a": .005, "b": .005, "c": .03}
    _, spectra, _ = score_blind(row, root, POLICY, budget, ORDERS)
    assert spectra is not None
    ref = pipeline.reference_interval([1499.9, 1500.1])
    from research.prospective_bearing_analysis import relation

    assert relation(pipeline.feasible_reference(1530, 1530, .005, .005, 0), ref) == "disjoint"
    assert relation(pipeline.feasible_reference(1530, 1530, .005, .005, .03), ref) == "full"


def test_numerical_undercoverage_never_accepts(dataset, monkeypatch):
    from research import prospective_bearing_pipeline as pipeline

    root, manifest, _ = dataset
    row = {k: manifest["captures"][1][k] for k in BLIND_FIELDS}
    original_guard = pipeline.common_mode_guard

    def narrowed(*args):
        result = original_guard(*args)
        if args[6]:
            return {**result, "intersection": (1., 1.)}
        return result

    monkeypatch.setattr(pipeline, "common_mode_guard", narrowed)
    decisions, spectra, reasons = score_blind(row, root, POLICY, BUDGET, ORDERS)
    assert spectra is not None
    assert decisions["point"]["label"] == "inner"
    assert decisions["zero_common"]["label"] == "inner"
    assert decisions["shared"]["state"] == "invalid"
    assert "shared:oracle_endpoint_undercoverage" in reasons
