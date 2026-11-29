"""Generate a reviewable Ruff patch without changing the checkout."""
import ast
import base64
import difflib
import subprocess
import sys
import tempfile
from pathlib import Path

TARGETS = ("src/telemetry_contract.py", "src/incidents.py", "src/monitor_worker.py", "src/monitoring.py")


def main():
    root = Path(__file__).resolve().parents[1]
    output = root / "quality-evidence" / "format-review.patch"
    output.parent.mkdir(exist_ok=True)
    patches = []
    with tempfile.TemporaryDirectory() as directory:
        for name in TARGETS:
            original = (root / name).read_text(encoding="utf-8")
            candidate = Path(directory) / Path(name).name
            candidate.write_text(original, encoding="utf-8")
            subprocess.run([sys.executable, "-m", "ruff", "format", str(candidate)],
                           check=True)
            formatted = candidate.read_text(encoding="utf-8")
            if ast.dump(ast.parse(original)) != ast.dump(ast.parse(formatted)):
                raise ValueError(f"AST changed: {name}")
            patches.extend(difflib.unified_diff(
                original.splitlines(keepends=True), formatted.splitlines(keepends=True),
                fromfile=f"a/{name}", tofile=f"b/{name}",
            ))
    output.write_text("".join(patches), encoding="utf-8")
    # Keep a text representation in CI logs for review without downloading a ZIP.
    encoded = base64.b64encode(output.read_bytes()).decode("ascii")
    for start in range(0, len(encoded), 120):
        print("FORMAT_PATCH " + encoded[start:start + 120])
    print("AST equivalence checked for every selected file.")


if __name__ == "__main__":
    main()
