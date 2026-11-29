"""Create a platform-specific lock from downloaded wheels."""
import argparse
import hashlib
import re
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile


def normalize(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def build_lock(wheelhouse, constraints):
    allowed = {}
    for line in constraints.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, version = line.split("==", 1)
        allowed[normalize(name)] = version

    entries = {}
    for wheel in sorted(wheelhouse.glob("*.whl")):
        with ZipFile(wheel) as archive:
            metadata = [p for p in archive.namelist()
                        if p.endswith(".dist-info/METADATA")]
            if len(metadata) != 1:
                raise ValueError(f"Invalid wheel metadata: {wheel.name}")
            info = BytesParser().parsebytes(archive.read(metadata[0]))
        name = normalize(info["Name"])
        version = info["Version"]
        if allowed.get(name) != version:
            raise ValueError(f"Unconstrained dependency: {name}=={version}")
        if name in entries:
            raise ValueError(f"Duplicate wheel: {name}")
        with wheel.open("rb") as handle:
            digest = hashlib.file_digest(handle, "sha256").hexdigest()
        entries[name] = f"{name}=={version} --hash=sha256:{digest}"

    if not entries:
        raise ValueError("Empty wheelhouse")
    header = "# Linux x86_64, CPython 3.12; generated from resolved wheels.\n"
    return header + "\n".join(entries[name] for name in sorted(entries)) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheelhouse", type=Path, required=True)
    parser.add_argument("--constraints", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    lock = build_lock(args.wheelhouse, args.constraints)
    args.output.write_text(lock, encoding="utf-8")
    print(lock, end="")


if __name__ == "__main__":
    main()
