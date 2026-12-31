#!/usr/bin/env python3
"""Keep the site's version equal to the newest section of CHANGELOG.md.

    python3 scripts/site_version.py --write   put that version in the footer of site-source/site.json, before a build
    python3 scripts/site_version.py           fail when a built page has another version, or a version has no notes page
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\]", re.MULTILINE)
FOOTER = re.compile(r"Version (\d+\.\d+\.\d+)\.")


def versions(changelog: str) -> list[str]:
    """Every version of the changelog, newest first."""
    return HEADING.findall(changelog)


def problems(root: Path) -> list[str]:
    listed = versions((root / "CHANGELOG.md").read_text(encoding="utf-8"))
    if not listed:
        return ["CHANGELOG.md: no version heading, such as «## [1.2.3] - 2026-12-30»"]
    found = []
    for page in sorted((root / "site").rglob("*.html")):
        if "update" in page.parts:  # an update page is one version's notes alone, with no footer
            continue
        shown = FOOTER.findall(page.read_text(encoding="utf-8"))
        if shown != listed[:1]:
            found.append(f"{page.relative_to(root)}: the footer has {shown or 'no version'}, and CHANGELOG.md has {listed[0]}")
    for version in listed:
        if not (root / "site/release-notes" / version / "index.html").is_file():
            found.append(f"site/release-notes/{version}/: missing, build the site with --releases")
    return found


def main() -> int:
    if sys.argv[1:] == ["--write"]:
        source = ROOT / "site-source/site.json"
        newest = versions((ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))[0]
        source.write_text(FOOTER.sub(f"Version {newest}.", source.read_text(encoding="utf-8")), encoding="utf-8")
        return 0
    found = problems(ROOT)
    print("\n".join(found) if found else "site version: pass")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
