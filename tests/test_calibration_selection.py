import numpy as np

from src import risk_model


def test_calibration_comparison_uses_only_supplied_training_data(monkeypatch):
    X = np.arange(20).reshape(-1, 1)
    y = np.array([0, 1] * 10)
    calls = []

    def build(**kwargs):
        assert kwargs["cv"] == 5
        return kwargs["calibration_method"]

    def predict(estimator, features, labels, *, cv, method, n_jobs):
        assert features is X
        assert labels is y
        assert cv.n_splits == 5
        assert method == "predict_proba"
        calls.append(estimator)
        p = np.full(len(y), 0.5)
        return np.column_stack([1 - p, p])

    monkeypatch.setattr(risk_model, "build_calibrated_hgb", build)
    monkeypatch.setattr(risk_model, "cross_val_predict", predict)
    assert risk_model.compare_calibrators(X, y) == {"sigmoid": 0.25, "isotonic": 0.25}
    assert calls == ["sigmoid", "isotonic"]
