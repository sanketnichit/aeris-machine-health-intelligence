from copy import deepcopy
import hashlib
import json
import subprocess
import sys

import pytest

from research.prospective_pilot_intake import (
    calibration_check, inspect, waveform_qc,
)


RAW = b"time_s,acceleration_m_s2\n0,0.1\n0.1,0.2\n0.2,-0.1\n"
POLICY = {
    "nominal_hz": 10, "relative_rate_tolerance": .01,
    "max_gap_factor": 1.5, "minimum_span_s": .2, "clip_abs_m_s2": 10,
}


def manifest(root):
    (root / "capture.csv").write_bytes(RAW)
    return {
        "scope": "synthetic_pilot", "phase": "pilot",
        "calibration": {
            "id": "fake-cal", "reference_certificate_id": "fake-cert",
            "reference_uncertainty_convention": "invented interval",
            "primary_chain_id": "p", "secondary_chain_id": "s",
            "reference_chain_id": "r", "shared_dependencies": "invented clock",
            "budget_justification": "synthetic example",
            "valid_from": "2026-01-01T00:00:00Z",
            "valid_until": "2027-01-01T00:00:00Z",
            "budget": {"a": .005, "b": .005, "c": .03},
        },
        "waveform_policy": deepcopy(POLICY), "scheduled_ids": ["r1"],
        "captures": [{
            "record_id": "r1", "specimen_id": "b1", "condition_id": "c1",
            "rig_id": "rig", "lot_id": "lot", "session_id": "session",
            "acquired_at": "2026-11-29T00:00:00Z", "calibration_id": "fake-cal",
            "acquired": True, "path": "capture.csv",
            "sha256": hashlib.sha256(RAW).hexdigest(),
            "p_rpm": 102, "s_rpm": 102, "reference_rpm": [99.9, 100.1],
        }],
    }


def test_exact_reference_relations_are_not_calibration():
    report = calibration_check(
        {"p_rpm": 102, "s_rpm": 102, "reference_rpm": [99.9, 100.1]},
        {"a": .005, "b": .005, "c": .03},
    )
    assert report["zero_common_relation"] == "disjoint"
    assert report["shared_relation"] == "full"
    assert not report["shared_component_identified"]


def test_intake_success_never_authorizes_physical_study(tmp_path):
    report = inspect(manifest(tmp_path), tmp_path)
    assert report["records"][0]["status"] == "intake_checks_passed"
    assert report["records"][0]["waveform"]["stored_mean_rate_hz"] == 10
    assert not report["physical_calibration_verified"]
    assert not report["confirmatory_authorized"]


@pytest.mark.parametrize("edit", [
    lambda m: m.update(phase="evaluation"),
    lambda m: m["captures"][0].update(path="../capture.csv"),
    lambda m: m["captures"][0].update(sha256="bad"),
    lambda m: m["captures"][0].update(calibration_id="wrong"),
    lambda m: m["captures"][0].update(acquired_at="2028-01-01T00:00:00Z"),
    lambda m: m["captures"][0].update(acquired_at="2026-11-29T00:00:00"),
    lambda m: m["captures"][0].update(reference_rpm=[101, 99]),
    lambda m: m["scheduled_ids"].append("missing"),
    lambda m: m["captures"].append(deepcopy(m["captures"][0])),
    lambda m: m["calibration"].update(reference_chain_id="p"),
])
def test_reject_invalid_manifest(tmp_path, edit):
    m = manifest(tmp_path)
    edit(m)
    with pytest.raises(ValueError):
        inspect(m, tmp_path)


def test_unavailable_record_retained(tmp_path):
    m = manifest(tmp_path)
    m["captures"][0].update(acquired=False, path=None, sha256=None,
                            p_rpm=None, s_rpm=None, reference_rpm=None,
                            failure_reason="synthetic dropout")
    assert inspect(m, tmp_path)["unavailable"] == 1


@pytest.mark.parametrize("raw", [
    b"time_s,acceleration_m_s2\n0,0\n0,1\n",
    b"time_s,acceleration_m_s2\n0,0\n0.1,nan\n",
    b"bad,header\n0,0\n0.1,1\n",
    b"time_s,acceleration_m_s2\n0,0\n",
])
def test_bad_waveforms_rejected(raw):
    with pytest.raises(ValueError):
        waveform_qc(raw, hashlib.sha256(raw).hexdigest(), POLICY)


def test_waveform_flags():
    raw = b"time_s,acceleration_m_s2\n0,0\n0.1,10\n0.5,0\n"
    report = waveform_qc(raw, hashlib.sha256(raw).hexdigest(), POLICY)
    assert set(report["reasons"]) == {
        "clipping_threshold_reached", "stored_rate_mismatch", "stored_timestamp_gap",
    }


def test_cli(tmp_path):
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest(tmp_path)), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "research.prospective_pilot_intake",
         str(path), "--root", str(tmp_path)],
        check=True, capture_output=True, text=True,
    )
    assert json.loads(result.stdout)["scope"] == "synthetic_pilot"
