import numpy as np
import pytest

from research import dirg_envelope_development as d
from research import dirg_order_transfer as original


@pytest.mark.parametrize("speed", [100, 500])
def test_envelope_recovers_synthetic_modulation(speed):
    t = np.arange(2*original.WINDOW*original.WINDOWS)/51200
    modulation = original.centers(speed)["inner"]
    x = np.zeros((len(t), 6))
    x[:, 1] = (1+.7*np.cos(2*np.pi*modulation*t))*np.cos(2*np.pi*6000*t)
    x[:, 2] = .5*x[:, 1]
    result = d.fundamental(d.envelope_spectra(x), speed)
    assert result["inner"] > .8
    assert result["inner"] > max(result["outer"], result["ball"])


def test_fundamental_excludes_higher_harmonics():
    f = np.fft.rfftfreq(original.WINDOW, 1/original.RATE)
    p = np.zeros_like(f)
    p[np.argmin(abs(f-2*original.centers(100)["inner"]))] = 1
    assert d.fundamental((f, [p]*4), 100)["inner"] == 0


def test_held_speed_calibration_and_denominators():
    records = []
    for speed in (100, 200, 300):
        for truth in ("healthy", "inner", "roller"):
            scores = {"inner": .001, "outer": .001, "ball": .001}
            if truth != "healthy":
                scores["inner" if truth == "inner" else "ball"] = .5
            records.append(({"record": f"{speed}-{truth}", "damage": truth,
                             "nominal_speed_hz": speed},
                            {method: scores.copy() for method in d.METHODS}))
    report = d.score_records(records)
    for method in d.METHODS:
        assert report["summary"][method] == dict(correct_damaged=6, wrong_damaged=0,
                                               damaged_abstained=0, healthy_false=0,
                                               healthy_abstained=3)
    for fold in report["folds"]:
        assert fold["calibration_speed_hz"] != fold["test_speed_hz"]
        assert fold["calibration_records"] == [f'{fold["calibration_speed_hz"]}-healthy']


def test_reject_incomplete_signal():
    with pytest.raises(ValueError):
        d.envelope_spectra(np.zeros((10, 6)))
