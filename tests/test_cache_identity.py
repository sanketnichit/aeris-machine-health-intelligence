"""The application must not load executable model caches from disk."""
import inspect

from src import console_models


def test_console_training_has_no_persistent_deserialization():
    source = inspect.getsource(console_models)
    assert "pickle" not in source
    assert "joblib" not in source
    assert ".aeris_cache" not in source
