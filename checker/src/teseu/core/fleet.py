"""Compare many projects: shared files that differ, and pins that are behind."""

import re
from dataclasses import dataclass, field

STAGES = {"a": 0, "b": 1, "rc": 2, "": 3}


@dataclass(frozen=True)
class Project:
    name: str
    pin: str | None = None
    shared: dict[str, str] = field(default_factory=dict)  # path: the SHA-256 of its content


def order(version: str) -> tuple:
    """0.2.0a1, then 0.2.0b1, then 0.2.0rc1, then 0.2.0."""
    found = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:(a|b|rc)(\d+))?", version)
    if not found:
        raise ValueError(f"{version!r} is not a version such as 0.2.0 or 0.2.0b1")
    first, second, third, stage, number = found.groups()
    return int(first), int(second), int(third), STAGES[stage or ""], int(number or 0)


def report(projects: list[Project], newest: str | None = None) -> tuple[list[str], int]:
    """The lines to print, and how many files differ and projects are behind or have no pin."""
    lines, wrong = [], 0
    pins = [project.pin for project in projects if project.pin]
    newest = newest or max(pins, key=order, default=None)
    for project in projects:
        if project.pin is None:
            wrong += 1
            lines.append(f"no pin: {project.name}")
        elif order(project.pin) < order(newest):
            wrong += 1
            lines.append(f"behind: {project.name} pins {project.pin}, and the newest is {newest}")
    for path in sorted({path for project in projects for path in project.shared}):
        versions: dict[str, list[str]] = {}
        for project in projects:
            if path in project.shared:
                versions.setdefault(project.shared[path], []).append(project.name)
        if len(versions) > 1:
            wrong += 1
            groups = sorted(versions.items(), key=lambda item: (-len(item[1]), item[1]))
            lines.append(f"differs: {path} has {len(versions)} versions")
            lines += [f"  {digest[:8]}: {', '.join(names)}" for digest, names in groups]
    return lines, wrong
