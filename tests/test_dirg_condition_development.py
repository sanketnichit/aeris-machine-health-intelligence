import numpy as np
import pytest

from research import dirg_condition_development as d


def population():
    rng = np.random.default_rng(17)
    rows = []
    for speed in (100, 200, 300, 400, 500):
        for i, truth in enumerate(("healthy", "healthy", "inner", "roller")):
            m = {"record": f"{speed}-{i}", "nominal_speed_hz": speed,
                 "load_cell_mv": 500*(i % 2), "damage": truth}
            x = rng.normal(size=(100, 30)) + 8*np.log(speed/100) + 2*(i % 2)
            if truth != "healthy":
                x[:, :5] += 10
            rows.append((m, x))
    return rows


def test_paired_denominators_and_original_control():
    rows = population()
    report = d.evaluate(rows)
    old = d.source.held_speed_baseline(rows)
    assert report["summary"]["baseline"]["damaged_detected"] == old["damaged_detected"]
    assert report["summary"]["baseline"]["healthy_false_alarms"] == old["healthy_false_alarms"]
    for group in ("healthy", "damaged"):
        assert sum(report["paired"][group].values()) == 10
    for fold in report["folds"]:
        test = {r["record"] for r in fold["records"]}
        assert not test.intersection(fold["train_records"] + fold["calibration_records"])


def test_held_speed_healthy_signal_cannot_change_fold_thresholds():
    rows = population()
    a = d.evaluate(rows)
    changed = [(m, x+1000 if m["nominal_speed_hz"] == 500 and m["damage"] == "healthy" else x)
               for m, x in rows]
    b = d.evaluate(changed)
    before, after = a["folds"][-1], b["folds"][-1]
    assert before["baseline_threshold"] == after["baseline_threshold"]
    assert before["residual_threshold"] == after["residual_threshold"]
    assert all(r["outside_train_speed_range"] for r in after["records"])
    assert [r["residual_score"] for r in before["records"] if r["damage"] != "healthy"] == [
        r["residual_score"] for r in after["records"] if r["damage"] != "healthy"]


def test_fit_rejects_damaged_training_data():
    with pytest.raises(ValueError, match="healthy training"):
        d.fit_healthy([row for row in population() if row[0]["damage"] == "inner"])


def test_duplicate_rejected():
    rows = population()
    with pytest.raises(ValueError, match="duplicate"):
        d.evaluate(rows+[rows[0]])


def test_bad_window_count_rejected():
    rows = population()
    m, x = rows[0]
    rows[0] = (m, x[:99])
    with pytest.raises(ValueError, match="100 finite"):
        d.evaluate(rows)
