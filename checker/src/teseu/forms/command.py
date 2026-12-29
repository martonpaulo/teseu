"""The command `teseu`. Exit 0: nothing broke. 1: a rule or a check broke. 2: it could not judge."""

import argparse
import json
import pkgutil
import sys
from pathlib import Path

from teseu import __version__
from teseu.core.base import Base, Broken, read_base
from teseu.core.budget import STOP, remember, verdict
from teseu.core.fleet import order, report
from teseu.core.plants import plant
from teseu.core.select import select
from teseu.core.shape import Shape, judge
from teseu.edges import fleet, project
from teseu.edges.runs import History, run

REVIEW = "teseu: not judged here, so review them: rules 3 to 14, 16 and 19"


def schema() -> str:
    return pkgutil.get_data("teseu", "teseu.schema.json").decode("utf-8")


def main(words: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="teseu", description="Hold the rules of Teseu that a program can judge.")
    parser.add_argument("--version", action="version", version=f"teseu {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    about = {"shape": "judge the parts, their imports and the record; run no check",
             "check": "judge the shape, then run the checks of the touched parts",
             "prove": "plant breaks and prove that each one is caught; write nothing in the project"}
    for name, text in about.items():
        one = commands.add_parser(name, help=text, description=text)
        one.add_argument("--file", type=Path, help="the base file (default: teseu.toml, here or above)")
        if name == "check":
            one.add_argument("--since", metavar="REF", help="run only the parts that changed since this Git commit or branch")
            one.add_argument("part", nargs="*", help="run only these parts")
    many = commands.add_parser("report", help="compare the pins and the shared files of many projects")
    many.add_argument("folder", nargs="+", type=Path, help="a project, or a folder that holds projects")
    many.add_argument("--shared", action="append", default=[], metavar="PATTERN", help="a shared file to compare beside teseuw.py; repeat it")
    many.add_argument("--newest", metavar="VERSION", help="the version that each pin should have (default: the newest pin found)")
    commands.add_parser("schema", help="print the JSON Schema of teseu.toml")
    asked = parser.parse_args(words)
    if asked.command == "schema":
        print(schema(), end="")
        return 0
    try:
        if asked.command == "report":
            return compare(asked.folder, asked.shared, asked.newest)
        path = (asked.file or project.find(Path.cwd())).resolve()
        base = read_base(project.load(path), json.loads(schema()))
        names = project.files(path.parent)
        sources = project.sources(path.parent, names)
        if asked.command == "prove":
            return prove(base, sources, names, path.parent)
        shape = judge(base, sources, names)
        status = tell(shape)
        if asked.command == "check":
            status = max(status, check(base, shape, path, asked.since, asked.part))
        print(REVIEW)
        return status
    except Broken as error:
        print(f"teseu: cannot judge\n{error}", file=sys.stderr)
        return 2


def compare(folders: list[Path], shared: list[str], newest: str | None) -> int:
    try:
        newest and order(newest)
    except ValueError as error:
        raise Broken(str(error)) from error
    projects = fleet.read(folders, shared)
    lines, wrong = report(projects, newest)
    print("\n".join([*lines, f"report: judged {len(projects)} projects and {sum(len(one.shared) for one in projects)} shared files, {wrong} findings"]))
    return 1 if wrong else 0


def tell(shape: Shape) -> int:
    for name, (judged, read, unread) in shape.counts.items():
        print(f"shape {name}: judged {judged} files and {read} imports" + (f"; {unread} files in a language that it does not read" if unread else ""))
    for found, reason in shape.excepted:
        print(f"  exception to rule {found.rule}: {found.file} {found.text} ({reason})")
    for found in shape.findings:
        print(f"  rule {found.rule}: {found.file} {found.text}")
    print(f"shape: {len(shape.findings)} broken, {len(shape.excepted)} exceptions")
    return 1 if shape.findings else 0


def check(base: Base, shape: Shape, path: Path, since: str | None, only: list[str]) -> int:
    if unknown := set(only) - {part.name for part in base.parts}:
        raise Broken(f"no part is named {', '.join(sorted(unknown))}")
    why = {part.name: "all parts were asked for" for part in base.parts}
    if since:
        why, loose = select(base, project.changed(path.parent, since), shape.used, path.name)
        if loose:
            print(f"{len(loose)} changed files belong to no part: {', '.join(loose[:3])}{' and more' if len(loose) > 3 else ''}")
    if only:
        why = {name: reason if since else "it was asked for" for name, reason in why.items() if name in only}
    history, failed, warned, ran = History(path.parent), 0, 0, 0
    for part in base.parts:
        if part.name not in why:
            print(f"skip {part.name}: " + ("not asked for" if only and part.name not in only else "nothing that it holds, reads or uses changed"))
            continue
        print(f"run {part.name}: {why[part.name]}")
        for item in part.checks:
            ran += 1
            level, text = one(item, path.parent, history, part.name)
            failed += level == "fail"
            warned += level == "warn"
            print(f"  {level}: {item.run}: {text}")
    history.save()
    print(f"check: ran {ran} checks, {failed} failed, {warned} warned")
    return 1 if failed else 0


def one(item, root: Path, history: History, part: str) -> tuple[str, str]:
    done = run(item.run, root / item.folder, item.seconds * STOP)
    if done["stopped"]:
        return "fail", f"stopped after {done['seconds']:.1f} s, {STOP} times its budget"
    if done["exit"] != 0:
        tail = "\n    ".join(done["output"].strip().splitlines()[-15:])
        return "fail", f"exit {done['exit']}\n    {tail}"
    key = f"{part}: {item.run}"
    history.runs[key] = remember(history.runs.get(key, []), {name: round(done[name], 3) for name in ("seconds", "memory_mb")})
    return verdict(item, history.runs[key])


def prove(base: Base, sources: dict[str, str], names: set[str], root: Path) -> int:
    planted = plant(base, sources, names)
    slow = run(f'"{sys.executable}" -c "import time; time.sleep(30)"', root, 0.3)
    planted.append(("a check that runs past its limit", slow["stopped"]))
    planted.append(("a check that fails", run(f'"{sys.executable}" -c "raise SystemExit(3)"', root, 30)["exit"] == 3))
    for text, caught in planted:
        print(f"{'caught' if caught else 'MISSED'}: {text}")
    missed = sum(not caught for _, caught in planted)
    print(f"prove: planted {len(planted)} breaks, missed {missed}")
    return 1 if missed else 0
