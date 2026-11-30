import io
from zipfile import ZipFile

import numpy as np
import pytest
from scipy.io import savemat

from research import dirg_stationary as d


def test_full_observed_inventory_and_labels():
    names = d.expected_names()
    assert len(names) == 119
    assert {s: sum(n.split('_')[1] == str(s) for n in names)
            for s in (100, 200, 300, 400, 500)} == {100: 28, 200: 28, 300: 28, 400: 21, 500: 14}
    assert sum('_000_' in n for n in names) == 35
    assert "C1A_100_502_2.mat" in names
    assert "C4A_100_702_1.mat" in names
    assert "C0A_500_000_1.mat" in names
    assert "C0A_500_899_1.mat" not in names
    assert d.metadata("C4A_100_702_1.mat")["damage"] == "roller"
    assert d.metadata("C4A_100_702_1.mat")["indentation_um"] == 450


@pytest.mark.parametrize("name", ["C7A_100_000_1.mat", "C0A_000_000_1.mat", "E4A_007.mat"])
def test_bad_filename(name):
    with pytest.raises(ValueError):
        d.metadata(name)


def test_inventory_duplicate_basename():
    raw = io.BytesIO()
    with ZipFile(raw, "w") as z:
        z.writestr("a/C0A_100_000_1.mat", b"one")
        z.writestr("b/C0A_100_000_1.mat", b"two")
    with ZipFile(raw) as z, pytest.raises(ValueError):
        d.inventory(z)


def test_inventory_rejects_unsafe_path():
    raw = io.BytesIO()
    with ZipFile(raw, "w") as z:
        z.writestr("../C0A_100_000_1.mat", b"one")
    with ZipFile(raw) as z, pytest.raises(ValueError):
        d.inventory(z)


def test_mat_shape_and_key(monkeypatch):
    monkeypatch.setattr(d, "SHAPE", (10, 6))
    matrix = np.arange(60.).reshape(10, 6)
    mat = io.BytesIO()
    name = "C0A_100_000_1.mat"
    savemat(mat, {"C0A_100_000_1": matrix})
    raw = io.BytesIO()
    with ZipFile(raw, "w") as z:
        z.writestr(name, mat.getvalue())
    with ZipFile(raw) as z:
        assert np.array_equal(d.load_signal(z, z.getinfo(name), name), matrix)
        with pytest.raises(ValueError):
            d.load_signal(z, z.getinfo(name), "C1A_100_000_1.mat")


def test_features_known_sinusoid_and_reject_constant():
    t = np.arange(d.WINDOW)
    x = np.tile(np.sin(2*np.pi*10*t/d.WINDOW)[:, None], (1, 6))
    f = d.features(x)
    assert f.shape == (1, 30)
    np.testing.assert_allclose(f[0, :5], [2**-.5, 0, 1.5, 1, 2**.5], atol=1e-10)
    with pytest.raises(ValueError):
        d.features(np.zeros_like(x))


def test_held_speed_partition_and_record_denominators():
    rng = np.random.default_rng(12)
    records = []
    for speed in (100, 200, 300, 400, 500):
        for defect in (0, 4):
            meta = d.metadata(f"C{defect}A_{speed}_500_1.mat")
            records.append((meta, rng.normal(size=(100, 30)) + (8 if defect else 0)))
    report = d.held_speed_baseline(records)
    assert report["healthy_records"] == report["damaged_records"] == 5
    assert report["damaged_detected"] == 5
    for fold in report["folds"]:
        ids = {r["record"] for r in fold["records"]}
        assert not ids.intersection(fold["train_records"] + fold["calibration_records"])
        assert not set(fold["train_records"]).intersection(fold["calibration_records"])
        assert all(d.metadata(n)["damage"] == "healthy" for n in fold["train_records"] + fold["calibration_records"])


def test_reject_unverified_archive(tmp_path):
    path = tmp_path / "test.zip"
    path.write_bytes(b"not the dataset")
    with pytest.raises(ValueError, match="MD5"):
        d.run(path)


def test_inventory_excludes_only_observed_mat_index():
    raw = io.BytesIO()
    with ZipFile(raw, "w") as z:
        z.writestr("source/FileNames.mat", b"index")
        z.writestr("source/C0A_100_000_1.mat", b"signal")
    with ZipFile(raw) as z:
        found, ignored = d.inventory(z)
    assert set(found) == {"C0A_100_000_1.mat"}
    assert ignored == ["source/FileNames.mat"]


def test_unknown_mat_still_rejected():
    raw = io.BytesIO()
    with ZipFile(raw, "w") as z:
        z.writestr("Unknown.mat", b"unknown")
    with ZipFile(raw) as z, pytest.raises(ValueError, match="unexpected stationary filename"):
        d.inventory(z)
