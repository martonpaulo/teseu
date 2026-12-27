"""Growth adds files. It moves none, and it edits only the files on the record's list (rule 7).

    git diff --name-status -M BASE | python3 -m tool.growth_check RECORD.md

A removed file passes when the same change adds a file in its folder: a step that replaces an adapter removes the
old one and its tests (rule 3). Git may report such a pair as a move; then read the diff with `--no-renames`.

Exit 0: the change only adds, replaces, or edits listed files. 1: a file moved or an unlisted file changed. 2: no change to judge.
"""

import fnmatch
import sys
from pathlib import Path

from tool.record import code, items, read


def run(diff: str, allowed: list[str]) -> tuple[int, list[str]]:
    out, judged, broken = [], 0, 0
    added = {str(Path(line.split("\t")[-1]).parent) for line in diff.splitlines() if line.startswith("A")}
    for line in diff.splitlines():
        if not line.strip():
            continue
        judged += 1
        status, *paths = line.split("\t")
        if status.startswith("A") or (status.startswith("D") and str(Path(paths[0]).parent) in added):
            continue
        if status.startswith("R"):
            broken += 1
            out.append(f"moved: {paths[0]} -> {paths[1]}")
        elif not any(fnmatch.fnmatch(paths[0], pattern) for pattern in allowed):
            broken += 1
            word = "removed" if status.startswith("D") else "edited"
            out.append(f"{word} outside the list: {paths[0]}")
    out.append(f"growth_check: judged {judged} changed files, {broken} outside the rule")
    return (2 if judged == 0 else 1 if broken else 0), out


def allowed(record: str) -> list[str]:
    """The paths of the record's list «Growth may edit». Each item starts with a path in code; a reason may follow."""
    return [found[0] for found in (code(item) for item in items(record, "Growth may edit")) if found]


if __name__ == "__main__":
    status, lines = run(sys.stdin.read(), allowed(read(Path(sys.argv[1]))))
    print("\n".join(lines))
    sys.exit(status)
