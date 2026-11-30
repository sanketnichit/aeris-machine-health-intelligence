import hashlib
import json
from zipfile import ZipFile

import pytest

from research import dirg_artifact_audit as audit


def test_pinned_report_reader_rejects_wrong_digest(tmp_path):
    p = tmp_path / "report.zip"
    with ZipFile(p, "w") as z:
        z.writestr("report.json", "{}")
    with pytest.raises(ValueError, match="digest"):
        audit.read_reports(p, "0"*64, ["report.json"])


def test_pinned_report_reader_rejects_extra_member(tmp_path):
    p = tmp_path / "report.zip"
    with ZipFile(p, "w") as z:
        z.writestr("report.json", "{}")
        z.writestr("unexpected.json", "{}")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="member"):
        audit.read_reports(p, digest, ["report.json"])


def test_pinned_report_reader_accepts_exact_members(tmp_path):
    p = tmp_path / "report.zip"
    with ZipFile(p, "w") as z:
        z.writestr("report.json", json.dumps({"value": 1}))
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    assert json.loads(audit.read_reports(p, digest, ["report.json"])["report.json"]) == {"value": 1}


def test_alarm_counts_separate_healthy_and_damaged():
    rows = {str(i): {"damage": label, "alarm": alarm} for i, (label, alarm) in
            enumerate([("healthy", True), ("healthy", False), ("inner", True), ("roller", False)])}
    assert audit.alarm_counts(rows) == dict(damaged_detected=1, damaged_missed=1,
                                            healthy_false=1, healthy_clear=1)


def test_suggestion_counts_keep_false_healthy_separate():
    rows = {str(i): {"damage": label, "decisions": {"point": {"label": suggestion}}}
            for i, (label, suggestion) in enumerate([("healthy", "outer"), ("healthy", None),
                                                      ("inner", "inner"), ("roller", "outer"),
                                                      ("roller", None)])}
    assert audit.decision_counts(rows, "point") == dict(correct=1, wrong=1, damaged_abstained=1,
                                                        healthy_false=1, healthy_abstained=1)


def test_condition_pairing_preserves_baseline_and_records_losses():
    original = {"a": {"alarm": True, "damage": "inner"},
                "b": {"alarm": True, "damage": "healthy"}}
    rows = {"a": {"baseline_alarm": True, "residual_alarm": False, "damage": "inner"},
            "b": {"baseline_alarm": True, "residual_alarm": True, "damage": "healthy"}}
    result = audit.condition_counts(rows, original)
    assert result["paired"]["damaged"]["baseline_only"] == 1
    assert result["paired"]["healthy"]["both"] == 1
    assert result["changed_records"] == ["a"]
    rows["a"]["baseline_alarm"] = False
    with pytest.raises(ValueError, match="did not reproduce"):
        audit.condition_counts(rows, original)
