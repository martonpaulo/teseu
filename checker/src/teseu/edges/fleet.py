"""Read the pin and the shared files of many projects on this computer."""

import hashlib
import tomllib
from pathlib import Path

from teseu.core.base import Broken, matches
from teseu.core.fleet import Project, order
from teseu.core.shape import RUNNER
from teseu.edges import project

PIN = "teseu.pin"
MARKS = (PIN, project.NAME, ".git")


def _pin(folder: Path) -> str | None:
    path = folder / PIN
    if not path.is_file():
        return None
    try:
        version = tomllib.loads(path.read_text(encoding="utf-8"))["version"]
        order(version)
        return version
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise Broken(f"{path}: has no version that can be read: {error}") from error


def _marked(folder: Path) -> bool:
    return any((folder / mark).exists() for mark in MARKS)


def read(folders: list[Path], shared: list[str]) -> list[Project]:
    """Each folder is a project, or holds projects one level down."""
    found: dict[Path, None] = {}
    for folder in folders:
        inside = [folder] if _marked(folder) else sorted(path for path in folder.glob("*/") if _marked(path))
        if not inside:
            raise Broken(f"{folder}: is no project and holds none; a project has {', '.join(MARKS)}")
        found |= dict.fromkeys(path.resolve() for path in inside)
    names = [path.name for path in found]
    globs = (RUNNER, *shared)
    return [Project(path.name if names.count(path.name) == 1 else str(path), _pin(path),
                    {name: hashlib.sha256((path / name).read_bytes()).hexdigest() for name in project.files(path) if matches(name, globs)}) for path in found]
