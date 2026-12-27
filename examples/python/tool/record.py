"""Read the tables and lists of a project's record (RECORD.md). Standard library only.

The record's paths start at the root, the folder that holds RECORD.md; a path that starts with `~` starts at
the person's home folder.
"""

import re
from pathlib import Path


def section(text: str, heading: str) -> list[str]:
    lines, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip() == heading
            continue
        if inside:
            lines.append(line)
    return lines


def table(text: str, heading: str) -> list[dict[str, str]]:
    rows = [line for line in section(text, heading) if line.startswith("|")]
    if len(rows) < 2:
        return []
    cells = lambda line: [cell.strip() for cell in line.strip().strip("|").split("|")]
    names = cells(rows[0])
    return [dict(zip(names, cells(line))) for line in rows[2:]]


def items(text: str, heading: str) -> list[str]:
    return [line[2:].strip() for line in section(text, heading) if line.startswith("- ")]


def code(cell: str) -> list[str]:
    """The values written as `code` in a cell."""
    return re.findall(r"`([^`]+)`", cell)


def read(path: Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def find_root(start: Path) -> Path | None:
    """The first folder from start up that holds RECORD.md, so a tool runs from the root or the program's folder."""
    start = Path(start).resolve()
    return next((folder for folder in (start, *start.parents) if (folder / "RECORD.md").is_file()), None)


def place(root: Path, name: str) -> Path:
    return Path(name).expanduser() if name.startswith("~") else Path(root) / name
