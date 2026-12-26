"""Growth adds files. It moves none, and it edits only the files on the record's list (rule 7).

    git diff --name-status -M BASE | python3 -m tool.growth_check RECORD.md

Exit 0: the change only adds, or edits listed files. 1: a file moved or an unlisted file changed. 2: no change to judge.
"""

import fnmatch
import sys
from pathlib import Path

from tool.record import code, items, read


def run(diff: str, allowed: list[str]) -> tuple[int, list[str]]:
    out, judged, broken = [], 0, 0
    for line in diff.splitlines():
        if not line.strip():
            continue
        judged += 1
        status, *paths = line.split("\t")
        if status.startswith("A"):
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


if __name__ == "__main__":
    allowed = [code(item)[0] for item in items(read(Path(sys.argv[1])), "Growth may edit")]
    status, lines = run(sys.stdin.read(), allowed)
    print("\n".join(lines))
    sys.exit(status)
