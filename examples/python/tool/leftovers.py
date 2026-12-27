"""A removal is done when nothing on the feature's list is left (rule 16).

    python3 -m tool.leftovers FEATURE [ROOT]

Exit 0: nothing is left. 1: something is left. 2: the record lists nothing for the feature.
"""

import sys
from pathlib import Path

from tool.record import code, find_root, place, read, table


def run(start: Path, feature: str) -> tuple[int, list[str]]:
    root = find_root(start)
    if root is None:
        return 2, [f"leftovers: no RECORD.md in {start} or above it"]
    rows = [row for row in table(read(root / "RECORD.md"), "Leaves behind") if row["Feature"] == feature]
    left = []
    for row in rows:
        names = code(row["Thing"])
        path = place(root, names[0])
        if row["Kind"] == "file" and path.exists():
            left.append(f"file {names[0]} is still there")
        if row["Kind"] == "line" and path.exists() and names[1] in path.read_text(encoding="utf-8"):
            left.append(f"{names[0]} still has a line with {names[1]}")
    summary = f"leftovers: judged {len(rows)} things for {feature}, {len(left)} left"
    return (2 if not rows else 1 if left else 0), left + [summary]


if __name__ == "__main__":
    status, lines = run(Path(sys.argv[2]) if len(sys.argv) > 2 else Path.cwd(), sys.argv[1])
    print("\n".join(lines))
    sys.exit(status)
