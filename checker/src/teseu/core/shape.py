"""Judge the shape: every source file is in one part, and every import is one that its part may make (rules 1, 2, 15, 17, 20)."""

import posixpath
import re
from dataclasses import dataclass, field

from teseu.core.base import Base, Broken, Part, matches
from teseu.core.imports import COMPUTED, LANGUAGES, UNREAD, extension, go, js, python

RUNNER = "teseuw.py"  # the checker's own runner at the root, which is no code of the project
JS_ENDINGS = ("", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx", ".json", "/index.js", "/index.mjs", "/index.ts", "/index.tsx")


@dataclass(frozen=True)
class Finding:
    rule: int
    file: str
    text: str


@dataclass
class Shape:
    findings: list[Finding] = field(default_factory=list)
    excepted: list[tuple[Finding, str]] = field(default_factory=list)
    counts: dict[str, tuple[int, int, int]] = field(default_factory=dict)  # part: files judged, imports read, files not readable
    used: dict[str, set[str]] = field(default_factory=dict)  # part: the parts that its files really import, tests included
    owner: dict[str, str] = field(default_factory=dict)  # source file: part


def is_source(path: str) -> bool:
    return extension(path) in LANGUAGES or extension(path) in UNREAD


class Names:
    """Which project files an import means. None is an outside name; an empty list is a project name with no file."""

    def __init__(self, base: Base, files: set[str], go_modules: dict[str, str]):
        self.files, self.roots, self.modules = files, base.roots, go_modules
        self.folders = {folder for path in files for folder in _parents(path)}

    def targets(self, path: str, item) -> tuple[str, list[str] | None]:
        language = LANGUAGES[extension(path)]
        if language == "python":
            return self._python(path, *item)
        return (item, None) if item == COMPUTED else getattr(self, "_" + language)(path, item)

    def _module(self, start: str, dotted: str) -> list[str] | None:
        place = posixpath.normpath(posixpath.join(start, dotted.replace(".", "/")))
        found = [name for name in (place + ".py", place + "/__init__.py") if name in self.files]
        return found or ([] if place in self.folders else None)

    def _python(self, path: str, module: str, names: tuple[str, ...]):
        if module == COMPUTED:
            return module, None
        dots = len(module) - len(module.lstrip("."))
        name, here = module[dots:], posixpath.dirname(path)
        starts = [posixpath.normpath(posixpath.join(here, *[".."] * (dots - 1)))] if dots else [here, *self.roots]
        for start in starts:
            own = self._module(start, name) if name else []
            if own is None:
                continue
            # `from core import loans` can name a file of the package, a value of it, or both.
            inner = [target for part in names for target in self._module(start, f"{name}.{part}".strip(".")) or []]
            package = [target for target in own if not (inner and target.endswith("/__init__.py"))]
            return module, package + inner or own
        return module, [] if dots else None

    def _go(self, path: str, name: str):
        for folder, module in self.modules.items():
            if name == module or name.startswith(module + "/"):
                place = posixpath.normpath(posixpath.join(folder, name[len(module):].lstrip("/")))
                return name, sorted(f for f in self.files if posixpath.dirname(f) == ("" if place == "." else place) and f.endswith(".go") and not f.endswith("_test.go"))
        return name, None

    def _js(self, path: str, name: str):
        if not name.startswith("."):
            return name, None
        place = posixpath.normpath(posixpath.join(posixpath.dirname(path), name))
        if place.startswith("../"):
            return name, None
        typed = re.sub(r"\.([mc]?)js$", r".\1ts", place)
        return name, next(([place + end] for end in JS_ENDINGS if place + end in self.files), [typed] if typed in self.files else [])


def _parents(path: str) -> list[str]:
    out = []
    while path := posixpath.dirname(path):
        out.append(path)
    return out


def read_imports(path: str, text: str) -> list:
    try:
        return {"python": python, "go": go, "js": js}[LANGUAGES[extension(path)]](text)
    except (SyntaxError, ValueError) as error:
        raise Broken(f"{path}: cannot be read: {error}") from error


def owners(base: Base, files: set[str]) -> tuple[dict[str, str], list[Finding]]:
    owner, findings = {}, []
    for path in sorted(files):
        holders = [part.name for part in base.parts if matches(path, part.files + part.tests)]
        if len(holders) > 1:
            raise Broken(f"{path}: is in two parts, {' and '.join(holders)}")
        if holders:
            owner[path] = holders[0]
        elif is_source(path) and path != RUNNER and not matches(path, base.ignore):
            findings.append(Finding(1, path, "is source code in no part"))
    return owner, findings


def judge(base: Base, sources: dict[str, str], files: set[str]) -> Shape:
    """sources: the text of each source file and go.mod. files: every file of the project."""
    shape = Shape()
    shape.owner, found = owners(base, files)
    modules = {posixpath.dirname(path) or ".": match.group(1) for path, text in sources.items()
               if posixpath.basename(path) == "go.mod" and (match := re.search(r"^module\s+(\S+)", text, re.M))}
    names = Names(base, files, modules)
    for part in base.parts:
        mine = [path for path, name in shape.owner.items() if name == part.name and is_source(path)]
        if not any(matches(path, part.files) for path in shape.owner if shape.owner[path] == part.name):
            raise Broken(f"part {part.name}: judged 0 files; no file matches {', '.join(part.files)}")
        judged = read = unread = 0
        used = shape.used.setdefault(part.name, set())
        for path in mine:
            test = matches(path, part.tests)
            if extension(path) in UNREAD:
                unread += 1
                if part.place == "core" and not test:
                    found.append(Finding(2, path, f"is in a core, and this version does not read the imports of {extension(path)} files"))
                continue
            judged += not test
            for item in read_imports(path, sources[path]):
                read += not test
                name, targets = names.targets(path, item)
                goals = {shape.owner[target] for target in targets or [] if target in shape.owner} - {part.name}
                used |= goals
                if not test:
                    found += _import(base, part, path, name, targets, shape.owner, goals)
        if part.place == "core" and not judged and not unread:
            raise Broken(f"part {part.name}: judged 0 files; a core with no source file proves nothing")
        shape.counts[part.name] = (judged, read, unread)
        if not part.checks:
            found.append(Finding(17, _anchor(part), f"part {part.name} has no check"))
        for join in part.joins:
            if shape.owner.get(join) != part.name:
                raise Broken(f"part {part.name}: the joining file {join} is not one of its files")
    found += _outside(base, files)
    _except(base, shape, list(dict.fromkeys(found)))
    return shape


def _anchor(part: Part) -> str:
    return part.files[0]


def _import(base: Base, part: Part, path: str, name: str, targets, owner: dict[str, str], goals: set[str]) -> list[Finding]:
    if targets is None:
        if part.place == "core" and name not in part.allow:
            return [Finding(2, path, f"imports {name}" + (", which no list can allow" if name == COMPUTED else ", which is not on the list of the core"))]
        return []
    if not targets:
        return [Finding(1, path, f"imports {name}, a name of the project with no file")]
    if lost := [target for target in targets if target not in owner]:
        return [Finding(1, path, f"imports {lost[0]}, which is in no part")]
    out = []
    for goal in sorted(goals):
        joined = path in part.joins and base.part(goal).place != "tool"
        if goal not in part.uses and not joined:
            out.append(Finding(1, path, f"imports {name}, of the part {goal}, which {part.name} does not use"))
    return out


def _outside(base: Base, files: set[str]) -> list[Finding]:
    out = []
    for thing in base.outside:
        need = [] if thing["promised"] else ["reason", "probe"]
        need += ["test"] if thing["breaks"] == "silent" else []
        where = _anchor(base.part(thing["part"]))
        out += [Finding(15, where, f"{thing['name']} has no {name!r}") for name in need if name not in thing]
        out += [Finding(15, where, f"{thing['name']}: the {name} {thing[name]} is not a file") for name in ("probe", "test") if name in thing and thing[name] not in files]
    recorded = {thing["part"] for thing in base.outside}
    return out + [Finding(15, _anchor(part), f"the edge {part.name} records no outside thing") for part in base.parts if part.place == "edge" and part.name not in recorded]


def _except(base: Base, shape: Shape, found: list[Finding]) -> None:
    reasons = {(item.rule, item.file): item.reason for item in base.exceptions}
    hit = set()
    for finding in found:
        key = (finding.rule, finding.file)
        if key in reasons:
            hit.add(key)
            shape.excepted.append((finding, reasons[key]))
        else:
            shape.findings.append(finding)
    shape.findings += [Finding(20, file, f"has an exception to rule {rule} and does not break it; remove the exception") for rule, file in reasons if (rule, file) not in hit]
