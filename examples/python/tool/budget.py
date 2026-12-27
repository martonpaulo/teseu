"""Run each part's check inside its budget of seconds and memory (rule 17).

    python3 -m tool.budget [PART ...]

Each check runs at the root, the folder that holds RECORD.md, found from the folder this runs in or above it.
A check over its time is stopped. Memory is the largest resident size of the check, read after it ends.
Exit 0: every check passed inside its budget. 1: a check failed or went over. 2: no check was found.
"""

import resource
import shlex
import subprocess
import sys
import time
from pathlib import Path

from tool.record import code, find_root, read, table

PROGRAM = Path(__file__).resolve().parent.parent  # the folder that holds tool/


def peak_mb() -> float:
    peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return peak / (1024 * 1024) if sys.platform == "darwin" else peak / 1024  # bytes on macOS, KiB on Linux


def run_one(command: str, seconds: float, memory_mb: float, cwd: Path) -> tuple[bool, str]:
    start = time.monotonic()
    try:
        done = subprocess.run(shlex.split(command), cwd=cwd, timeout=seconds, capture_output=True, text=True)
    except subprocess.TimeoutExpired:
        return False, f"stopped after {seconds:g} s, over its budget"
    took, peak = time.monotonic() - start, peak_mb()
    if done.returncode != 0:
        return False, f"failed with exit {done.returncode} in {took:.1f} s\n{done.stderr.strip()[-400:]}"
    if peak > memory_mb:
        return False, f"used {peak:.0f} MB, over its budget of {memory_mb:g} MB"
    return True, f"passed in {took:.1f} s of {seconds:g}, {peak:.0f} MB of {memory_mb:g}"


def run(start: Path, parts: list[str]) -> tuple[int, list[str]]:
    root = find_root(start)
    if root is None:
        return 2, [f"budget: no RECORD.md in {start} or above it"]
    rows = [row for row in table(read(root / "RECORD.md"), "Checks") if not parts or row["Part"] in parts]
    out, failed = [], 0
    for row in rows:
        # Each check runs in its own process, so the peak of one is not the peak of the next.
        # It starts in the tools' own folder, which may not be the root, and runs the check at the root.
        probe = [sys.executable, "-m", "tool.budget", "--one", str(root), code(row["Command"])[0], row["Seconds"], row["Memory MB"]]
        done = subprocess.run(probe, cwd=PROGRAM, capture_output=True, text=True)
        failed += done.returncode != 0
        out.append(f"{row['Part']}: {done.stdout.strip()}")
    out.append(f"budget: ran {len(rows)} checks, {failed} failed")
    return (2 if not rows else 1 if failed else 0), out


if __name__ == "__main__":
    if sys.argv[1:2] == ["--one"]:
        ok, line = run_one(sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), Path(sys.argv[2]))
        print(line)
        sys.exit(0 if ok else 1)
    status, lines = run(Path.cwd(), sys.argv[1:])
    print("\n".join(lines))
    sys.exit(status)
