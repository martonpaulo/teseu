"""The project's files on this computer, and what Git says changed."""

import subprocess
import tomllib
from pathlib import Path

from teseu.core.base import Broken
from teseu.core.imports import LANGUAGES, extension

NAME = "teseu.toml"
SKIP = {"node_modules", "__pycache__"}


def find(start: Path) -> Path:
    """The base file, in the start folder or above it."""
    start = start.resolve()
    for folder in (start, *start.parents):
        if (folder / NAME).is_file():
            return folder / NAME
    raise Broken(f"no {NAME} in {start} or above it")


def load(path: Path) -> dict:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Broken(f"{path}: {error}") from error


def _git(root: Path, *words: str) -> list[str] | None:
    try:
        done = subprocess.run(["git", "-C", str(root), *words], capture_output=True, text=True)
    except FileNotFoundError:
        return None
    return [line for line in done.stdout.split("\0") if line] if done.returncode == 0 else None


def files(root: Path) -> set[str]:
    """Every file that Git tracks or would track. With no Git, every file outside hidden folders."""
    listed = _git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", ".")
    if listed is None:
        paths = (path.relative_to(root) for path in root.rglob("*"))
        listed = [path.as_posix() for path in paths if not any(name.startswith(".") or name in SKIP for name in path.parts[:-1])]
    return {name for name in listed if (root / name).is_file()}


def sources(root: Path, names: set[str]) -> dict[str, str]:
    wanted = [name for name in names if extension(name) in LANGUAGES or name.rsplit("/", 1)[-1] == "go.mod"]
    try:
        return {name: (root / name).read_text(encoding="utf-8-sig") for name in wanted}
    except UnicodeDecodeError as error:
        raise Broken(f"a source file is not UTF-8: {error}") from error


def changed(root: Path, since: str) -> list[str]:
    """The files that differ from where this work left `since`, with files that Git does not track yet."""
    start = _git(root, "merge-base", since, "HEAD")
    if start is None:
        raise Broken(f"Git finds no common commit of {since} and HEAD in {root}; in a build, fetch the whole history")
    diff = _git(root, "diff", "-z", "--name-only", "--no-renames", "--relative", start[0].strip(), "--", ".")
    new = _git(root, "ls-files", "-z", "--others", "--exclude-standard", ".")
    if diff is None or new is None:
        raise Broken(f"Git could not compare with {since}")
    return sorted({*diff, *new})
