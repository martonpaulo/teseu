"""Each frozen value is still in each file that the record names (rule 9).

A row's State is one of: not assigned yet, live, kept until #N closes, kept, retired. Only live and kept
values are judged; a row with no State column is live.

    python3 -m tool.frozen_check [ROOT]

Exit 0: every value is in place. 1: a value is missing. 2: nothing was judged.
"""

import re
import sys
from pathlib import Path

from tool.record import code, find_root, place, read, table

HELD = re.compile(r"live|kept|kept until #\d+ closes")
NOT_HELD = {"not assigned yet", "retired"}


def run(start: Path) -> tuple[int, list[str]]:
    root = find_root(start)
    if root is None:
        return 2, [f"frozen_check: no RECORD.md in {start} or above it"]
    rows = table(read(root / "RECORD.md"), "Frozen values")
    out, judged, missing = [], 0, 0
    for row in rows:
        value, state = code(row["Value"])[0], row.get("State", "live")
        if state in NOT_HELD:
            continue
        if not HELD.fullmatch(state):
            judged += 1
            missing += 1
            out.append(f"{value} has the state «{state}», which is not one of: not assigned yet, live, kept until #N closes, kept, retired")
            continue
        if not code(row["Files"]):
            judged += 1
            missing += 1
            out.append(f"{value} is {state}, and its row names no file that holds it")
        for name in code(row["Files"]):
            judged += 1
            path = place(root, name)
            if not path.exists() or value not in path.read_text(encoding="utf-8"):
                missing += 1
                out.append(f"{name} no longer holds the frozen value {value}: {row['Reason']}")
    out.append(f"frozen_check: judged {judged} places, {missing} missing")
    return (2 if judged == 0 else 1 if missing else 0), out


if __name__ == "__main__":
    status, lines = run(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd())
    print("\n".join(lines))
    sys.exit(status)
