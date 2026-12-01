"""Check Markdown links in this repository.

Fails on absolute/file links and on relative links whose target is missing.
Run from anywhere: python scripts/verify_links.py
"""

from __future__ import annotations

import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "#", "data:")


def markdown_files() -> list[Path]:
    return [
        path
        for path in sorted(ROOT.rglob("*.md"))
        if ".git" not in path.parts and "__pycache__" not in path.parts
    ]


def check_file(path: Path) -> list[str]:
    problems: list[str] = []
    in_fence = False

    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        for raw_target in LINK_RE.findall(line):
            target = raw_target.strip()
            if not target or target.startswith(SKIP_PREFIXES):
                continue

            parsed = urllib.parse.urlparse(target)
            if parsed.scheme or parsed.netloc or Path(parsed.path).is_absolute():
                problems.append(
                    f"{path.relative_to(ROOT)}:{line_number}: tautan absolut: {target}"
                )
                continue

            relative_path = urllib.parse.unquote(parsed.path)
            if not relative_path:
                continue

            if not (path.parent / relative_path).resolve().exists():
                problems.append(
                    f"{path.relative_to(ROOT)}:{line_number}: target tidak ada: {target}"
                )

    return problems


def main() -> int:
    files = markdown_files()
    problems: list[str] = []
    for path in files:
        problems.extend(check_file(path))

    if problems:
        print("Pemeriksaan tautan gagal:")
        print("\n".join(problems))
        return 1

    print(f"OK: {len(files)} file Markdown diperiksa, semua tautan valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
