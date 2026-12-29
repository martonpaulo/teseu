"""Judge a check against its budget, on the median of its last five runs: one slow run on a busy computer is noise."""

from statistics import median

from teseu.core.base import Check

KEPT = 5
WARN = 0.8
STOP = 2  # a run is stopped at this many times its seconds, and fails at once


def remember(runs: list[dict], run: dict) -> list[dict]:
    return [*runs, run][-KEPT:]


def verdict(check: Check, runs: list[dict]) -> tuple[str, str]:
    """`pass`, `warn` or `fail`, and the sentence that says why. runs holds this run, last."""
    levels, said = [], []
    for name, limit, unit in (("seconds", check.seconds, "s"), ("memory_mb", check.memory_mb, "MB")):
        middle = median(run[name] for run in runs)
        part = middle / limit
        levels.append("fail" if part > 1 else "warn" if part >= WARN else "pass")
        said.append(f"{middle:.1f} {unit} of {limit:g}")
    level = max(levels, key=("pass", "warn", "fail").index)
    count = "1 run" if len(runs) == 1 else f"the median of {len(runs)} runs"
    note = {"pass": "", "warn": ", over 80 % of the budget", "fail": ", over the budget"}[level]
    return level, f"{', '.join(said)} ({count}){note}"
