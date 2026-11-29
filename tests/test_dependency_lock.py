import hashlib
from zipfile import ZipFile

import pytest

from scripts.build_dependency_lock import build_lock


def test_lock_records_wheel_hash_and_normalized_name(tmp_path):
    wheel = tmp_path / "sample_pkg-1.2-py3-none-any.whl"
    with ZipFile(wheel, "w") as archive:
        archive.writestr("sample_pkg-1.2.dist-info/METADATA",
                         "Name: sample_pkg\nVersion: 1.2\n")
    constraints = tmp_path / "constraints.txt"
    constraints.write_text("sample-pkg==1.2\n")
    digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
    assert f"sample-pkg==1.2 --hash=sha256:{digest}" in build_lock(tmp_path, constraints)
    constraints.write_text("sample-pkg==1.3\n")
    with pytest.raises(ValueError, match="Unconstrained dependency"):
        build_lock(tmp_path, constraints)
