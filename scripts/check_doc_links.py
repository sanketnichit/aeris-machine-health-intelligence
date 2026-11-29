"""Check relative inline Markdown links in the maintained documentation."""
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

LINK = re.compile(r"\]\(([^\s()]+)\)")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


def broken_links(root, documents):
    missing = []
    for document in documents:
        fence = None
        for number, line in enumerate(document.read_text(encoding="utf-8").splitlines(), 1):
            match = FENCE.match(line)
            if match:
                marker = match.group(1)
                if fence is None:
                    fence = marker
                elif marker[0] == fence[0] and len(marker) >= len(fence):
                    fence = None
                continue
            if fence:
                continue
            for match in LINK.finditer(line):
                target = match.group(1)
                if target.startswith(("#", "//")):
                    continue
                parsed = urlsplit(target)
                if parsed.scheme or not parsed.path:
                    continue
                path = (document.parent / unquote(parsed.path)).resolve()
                if not path.is_relative_to(root.resolve()) or not path.exists():
                    missing.append(f"{document.relative_to(root)}:{number}: {target}")
    return missing


def main():
    root = Path(__file__).resolve().parents[1]
    documents = [root / name for name in ("README.md", "RUNBOOK.md", "DATA_LICENSE.md",
                                        "research/README.md")]
    documents.extend(sorted((root / "docs").glob("*.md")))
    missing = broken_links(root, documents)
    for entry in missing:
        print(entry)
    if missing:
        raise SystemExit(1)
    print(f"Relative inline links checked in {len(documents)} Markdown files.")


if __name__ == "__main__":
    main()
