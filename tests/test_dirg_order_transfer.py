import numpy as np
import pytest

from research import dirg_order_transfer as d


@pytest.mark.parametrize("speed", [100, 200, 300, 400, 500])
def test_all_nominal_harmonics_fit_sensor_band(speed):
    assert 3*max(d.centers(speed).values()) + d.TOL < 12000


def fixture(speed, label):
    f = np.fft.rfftfreq(d.WINDOW, 1/d.RATE)
    p = np.zeros_like(f)
    frequency = 1000 if label == "healthy" else d.centers(speed)[label]
    p[np.argmin(abs(f-frequency))] = 1.
    return f, [p]*d.WINDOWS


def test_real_sampling_path_at_highest_nominal_speed():
    t = np.arange(2*d.WINDOW*d.WINDOWS)/51200
    signal = np.zeros((len(t), 6))
    signal[:, 1] = np.sin(2*np.pi*d.centers(500)["inner"]*t)
    signal[:, 2] = .2*np.cos(2*np.pi*d.centers(500)["inner"]*t)
    spec = d.spectra(signal)
    for p in spec[1]:
        assert p.sum() == pytest.approx(1)
    result = d.evaluate(spec, 500, .01)
    assert result["decisions"]["point"]["label"] == "inner"
    assert result["decisions"]["shortfall_5pct"]["label"] is None


def test_roller_label_not_ball():
    result = d.evaluate(fixture(100, "ball"), 100, .01)
    assert result["decisions"]["point"]["label"] == "roller"
    assert "ball" not in result["nominal_fractions"]


def test_full_floor_withholds_without_invalid_guard():
    result = d.evaluate(fixture(100, "inner"), 100, 1.)
    assert all(row["label"] is None for row in result["decisions"].values())


def test_held_speed_only_uses_other_healthy_records():
    records = []
    for speed in (100, 200, 300):
        for label in ("healthy", "inner"):
            meta = {"record": f"{speed}-{label}", "damage": label, "nominal_speed_hz": speed}
            records.append((meta, fixture(speed, label)))
    result = d.held_speed(records)
    for fold in result["folds"]:
        assert fold["test_speed_hz"] != fold["calibration_speed_hz"]
        assert fold["calibration_records"] == [f'{fold["calibration_speed_hz"]}-healthy']
        assert not set(fold["calibration_records"]).intersection(r["record"] for r in fold["records"])
    for summary in result["summary"].values():
        assert summary["damaged_records"] == summary["healthy_records"] == 3
        assert sum(summary[k] for k in ("correct_damaged", "wrong_damaged", "damaged_abstained")) == 3
        assert summary["healthy_false"] + summary["healthy_abstained"] == 3


def test_invalid_signal_not_scored():
    with pytest.raises(ValueError):
        d.spectra(np.zeros((10, 6)))
