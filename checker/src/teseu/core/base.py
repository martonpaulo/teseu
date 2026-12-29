"""The base file as values: the parts, who may use whom, the outside things and the exceptions."""

import re
from dataclasses import dataclass

from teseu.core.schema import problems

# Rule 1: which places each place may use. An edge that needs another edge goes through the core.
MAY_USE = {"core": {"core"}, "edge": {"core"}, "form": {"core", "edge"}, "tool": {"core", "edge", "form", "tool"}}


class Broken(Exception):
    """The base file, or a file that it names, cannot be judged."""


@dataclass(frozen=True)
class Check:
    run: str
    folder: str
    seconds: float
    memory_mb: float


@dataclass(frozen=True)
class Part:
    name: str
    place: str
    files: tuple[str, ...]
    tests: tuple[str, ...] = ()
    reads: tuple[str, ...] = ()
    uses: tuple[str, ...] = ()
    joins: tuple[str, ...] = ()
    allow: tuple[str, ...] = ()
    checks: tuple[Check, ...] = ()


@dataclass(frozen=True)
class Exempt:
    rule: int
    file: str
    reason: str


@dataclass(frozen=True)
class Base:
    parts: tuple[Part, ...]
    roots: tuple[str, ...]
    ignore: tuple[str, ...]
    outside: tuple[dict, ...]
    exceptions: tuple[Exempt, ...]

    def part(self, name: str) -> Part:
        return next(part for part in self.parts if part.name == name)


def pattern(glob: str) -> re.Pattern:
    """`*` stays inside one folder and `**` crosses folders, as in .gitignore."""
    out, at = "", 0
    while at < len(glob):
        if glob.startswith("**/", at):
            out, at = out + "(?:.*/)?", at + 3
        elif glob.startswith("**", at):
            out, at = out + ".*", at + 2
        else:
            out += {"*": "[^/]*", "?": "[^/]"}.get(glob[at], re.escape(glob[at]))
            at += 1
    return re.compile(out + r"\Z")


def matches(path: str, globs: tuple[str, ...]) -> bool:
    return any(pattern(glob).match(path) for glob in globs)


def read_base(data: dict, schema: dict) -> Base:
    wrong = problems(data, schema)
    if wrong:
        raise Broken("\n".join(wrong))
    parts = tuple(_part(item) for item in data["part"])
    places = {part.name: part.place for part in parts}
    if len(places) < len(parts):
        wrong.append("two parts have the same name")
    for part in parts:
        for used in part.uses:
            if used not in places:
                wrong.append(f"part {part.name}: uses {used!r}, which is no part")
            elif places[used] not in MAY_USE[part.place]:
                wrong.append(f"part {part.name}: a {part.place} may not use {used!r}, a {places[used]} (rule 1)")
        if part.allow and part.place != "core":
            wrong.append(f"part {part.name}: only a core has a list `allow` (rule 2)")
        if part.joins and part.place != "form":
            wrong.append(f"part {part.name}: only a form has files that join the parts (rule 4)")
    for thing in data.get("outside", []):
        if places.get(thing["part"]) != "edge":
            wrong.append(f"outside {thing['name']}: {thing['part']!r} is no edge")
    exceptions = tuple(Exempt(item["rule"], item["file"], item["reason"]) for item in data.get("exception", []))
    if len({(item.rule, item.file) for item in exceptions}) < len(exceptions):
        wrong.append("two exceptions name the same rule and file")
    if wrong:
        raise Broken("\n".join(wrong))
    return Base(parts, tuple(data.get("roots", ["."])), tuple(data.get("ignore", [])), tuple(data.get("outside", [])), exceptions)


def _part(item: dict) -> Part:
    lists = {name: tuple(item.get(name, [])) for name in ("files", "tests", "reads", "uses", "joins", "allow")}
    checks = tuple(Check(c["run"], c.get("in", "."), c["seconds"], c["memory_mb"]) for c in item.get("check", []))
    return Part(item["name"], item["place"], checks=checks, **lists)
