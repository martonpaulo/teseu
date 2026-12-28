"""The rename drill (rule 9): rename the product the mechanical way, on a scratch copy, and see what breaks.

    python3 -m tool.drill OLD NEW [ROOT]

It copies the project to a scratch folder named for NEW, replaces OLD with NEW in every file but the record,
tests included, in the three usual cases (Lend, lend, LEND), then runs the tests and the frozen check there.
The tests change with the name, so they can stay green; the frozen check reads the record, which keeps the
old values, so it sees a frozen value that moved. The copy is deleted at the end. It runs on demand, never
in the gate: on a product whose frozen values hold its name, it fails on purpose, and its lines are what a
real rename must keep.

Exit 0: the tests and the frozen check pass after the rename. 1: one of them fails. 2: the drill did not run.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from tool.frozen_check import run as frozen_check
from tool.record import find_root

SKIP = shutil.ignore_patterns("__pycache__", ".git")


def rename(folder: Path, old: str, new: str) -> int:
    """Replace the name in every text file of the folder but the record; return the number of files changed."""
    changed = 0
    for path in folder.rglob("*"):
        if not path.is_file() or path.name == "RECORD.md":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        renamed = text
        for before, after in ((old, new), (old.lower(), new.lower()), (old.upper(), new.upper())):
            renamed = renamed.replace(before, after)
        if renamed != text:
            path.write_text(renamed, encoding="utf-8")
            changed += 1
    return changed


def run(start: Path, old: str, new: str) -> tuple[int, list[str]]:
    root = find_root(start)
    if root is None:
        return 2, [f"drill: no RECORD.md in {start} or above it"]
    scratch = Path(tempfile.mkdtemp(prefix="teseu-drill-"))
    try:
        copy = scratch / new.lower()
        shutil.copytree(root, copy, ignore=SKIP)
        changed = rename(copy, old, new)
        # The copy's own test of the drill sees TESEU_DRILL and skips, so a drill never starts another.
        tests = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=copy, capture_output=True, text=True, env={**os.environ, "TESEU_DRILL": "1"})
        status, lines = frozen_check(copy)
    finally:
        shutil.rmtree(scratch)
    out = [f"drill: renamed {old} to {new} in {changed} files of a copy moved to {new.lower()}/",
           f"drill: tests {'pass' if tests.returncode == 0 else 'fail'}: {(tests.stderr.strip().splitlines() or ['no output'])[-1]}", *lines]
    if status == 1:
        out.append("drill: a frozen value moved with the name; a real rename keeps each value above")
    return (0 if tests.returncode == 0 and status == 0 else 2 if status == 2 else 1), out


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        print(__doc__.splitlines()[2].strip(), file=sys.stderr)
        sys.exit(2)
    status, lines = run(Path(sys.argv[3]) if len(sys.argv) > 3 else Path.cwd(), sys.argv[1], sys.argv[2])
    print("\n".join(lines))
    sys.exit(status)
