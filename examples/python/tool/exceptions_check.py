"""The list of broken rules names the rule, the file and the reason, and it only gets shorter (rule 20).

    git show main:RECORD.md > /tmp/before.md
    python3 -m tool.exceptions_check /tmp/before.md RECORD.md

Exit 0: the list is whole and not longer. 1: a row is incomplete or the list grew. 2: a file cannot be read,
or the record after has no table of exceptions. The list is meant to become empty, so an empty table is a
pass that says so (rule 18), and a missing table is an error.
"""

import sys
from pathlib import Path

from tool.record import read, section, table


def run(before: Path, after: Path) -> tuple[int, list[str]]:
    try:
        text = read(after)
        old, new = table(read(before), "Exceptions"), table(text, "Exceptions")
    except OSError as error:
        return 2, [f"exceptions_check: {error}"]
    if not new and "| Rule | File | Reason |" not in "\n".join(section(text, "Exceptions")):
        return 2, [f"exceptions_check: {after} has no table of exceptions, so it judged nothing"]
    out = []
    for row in new:
        empty = [name for name in ("Rule", "File", "Reason") if not row.get(name)]
        if empty:
            out.append(f"an exception has no {', '.join(empty)}: {row}")
    if len(new) > len(old):
        out.append(f"the list grew from {len(old)} to {len(new)}: an exception needs the reviewer's yes")
    if new:
        out.append(f"exceptions_check: judged {len(new)} exceptions, {len(old)} before")
    else:
        out.append(f"exceptions_check: the list is empty, {len(old)} before")
    return (1 if len(out) > 1 else 0), out


if __name__ == "__main__":
    status, lines = run(Path(sys.argv[1]), Path(sys.argv[2]))
    print("\n".join(lines))
    sys.exit(status)
