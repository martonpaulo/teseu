"""A removal is done when nothing on the feature's list is left (rule 16).

    python3 -m tool.leftovers FEATURE [ROOT] [--name NAME]... [--issues FILE]

It checks the record's list for the feature, then searches the project for the feature's name and each
--name, so a leftover that nobody listed is found too. --issues is a file of the open issues, one per line,
exported from any tracker. It deletes nothing.

Exit 0: nothing is left. 1: something is left. 2: nothing to judge.
"""

import argparse
import re
from pathlib import Path

from tool.record import code, find_root, place, read, table

SETTINGS = {".toml", ".ini", ".cfg", ".conf", ".env", ".yml", ".yaml", ".json"}
DOCUMENTS = {".md", ".txt", ".html"}
# A thing outside the code, such as an account or a scheduled job, is a line that a person confirms.
IN_CODE = {"file", "line"}


def kind(root: Path, path: Path) -> str:
    """What a file is, by its suffix: a stored sample lives under samples/."""
    if path.suffix == ".json" and "samples" in path.relative_to(root).parts:
        return "stored key"
    if path.suffix in SETTINGS or path.name.startswith(".env"):
        return "setting"
    return "document" if path.suffix in DOCUMENTS else "code"


def files(root: Path):
    for path in sorted(root.rglob("*")):
        parts = path.relative_to(root).parts
        if any(part.startswith(".") and not part.startswith(".env") for part in parts) or "__pycache__" in parts:
            continue
        yield path


def search(root: Path, names: list[str], issues: Path | None, listed: set[str]) -> list[str]:
    """Each place that names one of the names; a file the record lists was already judged."""
    word = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(map(re.escape, names)) + r")(?![A-Za-z0-9])", re.IGNORECASE)
    left = []
    for path in files(root):
        relative = path.relative_to(root).as_posix()
        if word.search(path.name) and relative not in listed:
            left.append(f"file {relative} is named for it")
        if not path.is_file() or relative == "RECORD.md":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        what = kind(root, path)
        for number, line in enumerate(text.splitlines(), 1):
            if what == "stored key":
                if any(word.fullmatch(key) for key in re.findall(r'"([^"]+)"\s*:', line)):
                    left.append(f"stored key {relative}:{number} still names it")
            elif word.search(line):
                left.append(f"{what} {relative}:{number} still names it")
    if issues is not None:
        left += [f"issue «{line.strip()}» still names it" for line in read(issues).splitlines() if word.search(line)]
    return left


def run(start: Path, feature: str, names: tuple[str, ...] = (), issues: Path | None = None) -> tuple[int, list[str]]:
    root = find_root(start)
    if root is None:
        return 2, [f"leftovers: no RECORD.md in {start} or above it"]
    rows = [row for row in table(read(root / "RECORD.md"), "Leaves behind") if row["Feature"] == feature]
    left, confirm = [], []
    for row in rows:
        values = code(row["Thing"])
        if row["Kind"] not in IN_CODE:
            confirm.append(f"confirm by hand: {row['Kind']} {row['Thing']}")
            continue
        path = place(root, values[0])
        if row["Kind"] == "file" and path.exists():
            left.append(f"file {values[0]} is still there")
        if row["Kind"] == "line" and path.exists() and values[1] in path.read_text(encoding="utf-8"):
            left.append(f"{values[0]} still has a line with {values[1]}")
    if not rows and not names:
        return 2, [f"leftovers: the record lists nothing for {feature}, and no --name was given"]
    listed = {code(row["Thing"])[0] for row in rows if row["Kind"] == "file"}
    left += search(root, [feature, *names], issues, listed)
    summary = f"leftovers: judged {len(rows)} listed things and the names {', '.join([feature, *names])}, {len(left)} left"
    return (1 if left else 0), left + confirm + [summary]


if __name__ == "__main__":
    import sys

    parser = argparse.ArgumentParser(prog="leftovers")
    parser.add_argument("feature")
    parser.add_argument("root", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--name", action="append", default=[])
    parser.add_argument("--issues", type=Path)
    arguments = parser.parse_args()
    status, lines = run(arguments.root, arguments.feature, tuple(arguments.name), arguments.issues)
    print("\n".join(lines))
    sys.exit(status)
