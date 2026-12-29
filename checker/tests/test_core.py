import json
import unittest
from pathlib import Path

from teseu.core.base import Broken, Check, matches, read_base
from teseu.core.budget import remember, verdict
from teseu.core.fleet import Project, order, report
from teseu.core.imports import COMPUTED, go, js, python
from teseu.core.plants import plant
from teseu.core.schema import problems
from teseu.core.select import select
from teseu.core.shape import judge

SCHEMA = json.loads((Path(__file__).parent.parent / "src/teseu/teseu.schema.json").read_text())
CHECK = {"run": "true", "seconds": 1, "memory_mb": 1}


def data(**more):
    return {"version": 1, "part": [
        {"name": "core", "place": "core", "files": ["core/**"], "tests": ["tests/test_core.py"], "allow": ["math"], "check": [CHECK]},
        {"name": "store", "place": "edge", "files": ["edges/**"], "reads": ["samples/**"], "uses": ["core"], "check": [CHECK]},
        {"name": "page", "place": "form", "files": ["forms/**"], "uses": ["core"], "joins": ["forms/main.py"], "check": [CHECK]},
    ], "outside": [{"name": "disk", "part": "store", "promised": True, "breaks": "loud", "version": "1", "checked": "2026-12-29"}]} | more


GOOD = {"core/__init__.py": "", "core/loans.py": "import math\nfrom core import dates\n", "core/dates.py": "from . import loans\n",
        "tests/test_core.py": "import unittest\nfrom core import loans\n",
        "edges/disk.py": "import json\nfrom core.loans import Loan\n", "forms/view.py": "import core.loans\n", "forms/main.py": "from edges import disk\nimport forms.view\n"}


def look(sources, **more):
    return judge(read_base(data(**more), SCHEMA), sources, set(sources))


def broken(sources, **more):
    return [(found.rule, found.file) for found in look(sources, **more).findings]


class BaseFile(unittest.TestCase):
    def test_a_good_file_passes(self):
        self.assertEqual(problems(data(), SCHEMA), [])

    def test_the_schema_refuses(self):
        for change in ({"version": 2}, {"part": []}, {"parts": []}, {"exception": [{"rule": 1, "file": "a"}]}, {"exception": [{"rule": 7, "file": "a", "reason": "b"}]}):
            with self.subTest(change), self.assertRaises(Broken):
                read_base(data(**change), SCHEMA)
        for field, value in (("seconds", 0), ("seconds", True), ("run", ""), ("memory_mb", "1")):
            wrong = data()
            wrong["part"][0]["check"] = [CHECK | {field: value}]
            with self.subTest(field=field, value=value), self.assertRaises(Broken):
                read_base(wrong, SCHEMA)

    def test_a_place_may_use_only_what_rule_1_says(self):
        for index, used in ((0, "store"), (1, "page"), (1, "nobody")):
            wrong = data()
            wrong["part"][index]["uses"] = [used]
            with self.subTest(used), self.assertRaises(Broken):
                read_base(wrong, SCHEMA)

    def test_patterns(self):
        for path, glob, wanted in (("a/b.py", "a/*", True), ("a/b/c.py", "a/*", False), ("a/b/c.py", "a/**", True), ("c.py", "**/*.py", True), ("a/c.pyx", "**/*.py", False)):
            self.assertEqual(matches(path, (glob,)), wanted, (path, glob))


class Imports(unittest.TestCase):
    def test_python(self):
        text = "import os.path as p\nfrom .a import b, c\ndef f():\n    import socket\n    __import__('x')\n# import no\n's = import no'\nfrom __future__ import annotations\n"
        self.assertCountEqual(python(text), [("os.path", ()), (".a", ("b", "c")), ("socket", ()), (COMPUTED, ())])

    def test_go(self):
        text = '// import "no"\npackage a /* import "no" */\nimport "fmt"\nimport (\n  x "net/http" // "no"\n  _ `embed`\n)\nconst c = "import"\n'
        self.assertEqual(go(text), ["fmt", "net/http", "embed"])

    def test_js(self):
        text = """// import "no"
import "a"; import b, { c as d } from 'b';
import type { T } from "types"
export * from "e"; export { from } from "f"; export const from = "no";
const g = require("g"), quote = /['"`]/, h = await import("h");
const text = 'import "no"', i = `import "no"`, half = 4 / 2;
obj.import("no"); import.meta.url;
const j = import(name); const k = `${require("k")}`;
"""
        self.assertEqual(js(text), ["a", "b", "types", "e", "f", "g", "h", COMPUTED, COMPUTED])


class Shape(unittest.TestCase):
    def test_a_good_project_passes_and_says_what_it_judged(self):
        shape = look(GOOD)
        self.assertEqual(shape.findings, [])
        self.assertEqual(shape.counts["core"], (3, 3, 0))
        self.assertEqual(shape.used["page"], {"core", "store"})

    def test_planted_breaks(self):
        for path, text, rule in (
            ("core/x.py", "import socket", 2), ("core/x.py", "__import__('socket')", 2), ("core/x.py", "from edges import disk", 1),
            ("core/x.js", "import fs from 'node:fs'", 2), ("core/x.go", 'package x\nimport "net/http"', 2), ("core/x.swift", "", 2),
            ("core/x.py", "import core.gone", 2), ("core/x.py", "from .gone import y", 1), ("core/x.js", "import './gone.js'", 1),
            ("forms/view.py", "from edges import disk", 1), ("domain/loans.py", "", 1)):
            with self.subTest(text or path):
                self.assertIn((rule, path), broken(GOOD | {path: text}))

    def test_go_packages_and_typescript_files_belong_to_their_parts(self):
        sources = GOOD | {"go.mod": "module example.com/lend\n", "core/loan.go": "package core", "edges/s.go": 'package edges\nimport "example.com/lend/core"', "core/a.ts": "import './b.js'", "core/b.ts": ""}
        self.assertEqual(broken(sources), [])
        self.assertIn((1, "core/bad.go"), broken(sources | {"core/bad.go": 'package core\nimport "example.com/lend/edges"'}))

    def test_a_core_with_no_file_cannot_be_judged(self):
        with self.assertRaisesRegex(Broken, "judged 0 files"):
            look({path: text for path, text in GOOD.items() if not path.startswith("core/")})

    def test_a_file_in_two_parts_cannot_be_judged(self):
        two = data()
        two["part"][1]["files"].append("core/dates.py")
        with self.assertRaisesRegex(Broken, "two parts"):
            judge(read_base(two, SCHEMA), GOOD, set(GOOD))

    def test_an_exception_covers_one_rule_in_one_file_and_no_more(self):
        bad = GOOD | {"core/x.py": "import socket", "core/y.py": "import socket"}
        self.assertEqual(broken(bad, exception=[{"rule": 2, "file": "core/x.py", "reason": "old"}]), [(2, "core/y.py")])

    def test_an_exception_that_nothing_needs_fails(self):
        self.assertEqual(broken(GOOD, exception=[{"rule": 2, "file": "core/x.py", "reason": "old"}]), [(20, "core/x.py")])

    def test_outside_things_need_their_answers(self):
        thing = data()["outside"][0]
        self.assertEqual(broken(GOOD, outside=[]), [(15, "edges/**")])
        self.assertEqual(broken(GOOD, outside=[thing | {"promised": False}]), [(15, "edges/**")] * 2)
        self.assertEqual(broken(GOOD, outside=[thing | {"breaks": "silent", "test": "gone.py"}]), [(15, "edges/**")])
        self.assertEqual(broken(GOOD, outside=[thing | {"breaks": "silent", "test": "tests/test_core.py"}]), [])

    def test_a_part_with_no_check_fails(self):
        bare = data()
        del bare["part"][2]["check"]
        self.assertEqual([found.rule for found in judge(read_base(bare, SCHEMA), GOOD, set(GOOD)).findings], [17])


class Select(unittest.TestCase):
    def pick(self, *changed):
        base = read_base(data(), SCHEMA)
        return select(base, list(changed), judge(base, GOOD, set(GOOD)).used, "teseu.toml")

    def test_a_part_and_what_uses_it(self):
        why, _ = self.pick("core/loans.py")
        self.assertEqual(why, {"core": "core/loans.py changed", "store": "it uses core, which is touched", "page": "it uses core, which is touched"})

    def test_a_form_that_joins_an_edge_runs_with_it_and_the_core_does_not(self):
        self.assertEqual(list(self.pick("edges/disk.py")[0]), ["store", "page"])
        self.assertEqual(list(self.pick("forms/view.py")[0]), ["page"])

    def test_a_sample_belongs_to_the_part_that_reads_it(self):
        self.assertIn("reads it", self.pick("samples/v1.json")[0]["store"])

    def test_a_loose_file_runs_nothing_and_the_base_file_runs_all(self):
        self.assertEqual(self.pick("README.md"), ({}, ["README.md"]))
        self.assertEqual(len(self.pick("teseu.toml")[0]), 3)


class Budget(unittest.TestCase):
    check = Check("x", ".", 10, 100)

    def level(self, *seconds, memory=1):
        return verdict(self.check, [{"seconds": s, "memory_mb": memory} for s in seconds])[0]

    def test_levels(self):
        self.assertEqual([self.level(s) for s in (7.9, 8, 10, 10.1)], ["pass", "warn", "warn", "fail"])
        self.assertEqual(self.level(1, memory=101), "fail")

    def test_one_slow_run_is_noise_and_three_are_not(self):
        self.assertEqual(self.level(1, 1, 1, 1, 15), "pass")
        self.assertEqual(self.level(1, 1, 15, 15, 15), "fail")

    def test_only_five_runs_are_kept(self):
        self.assertEqual(remember([1, 2, 3, 4, 5], 6), [2, 3, 4, 5, 6])


class Plants(unittest.TestCase):
    def test_every_break_is_caught(self):
        caught = plant(read_base(data(), SCHEMA), GOOD, set(GOOD))
        self.assertEqual(len(caught), 5)
        self.assertTrue(all(seen for _, seen in caught), caught)


class Fleet(unittest.TestCase):
    def test_versions_are_in_order(self):
        names = ["0.1.0", "0.2.0a1", "0.2.0a2", "0.2.0b1", "0.2.0rc1", "0.2.0", "0.10.0"]
        self.assertEqual(sorted(reversed(names), key=order), names)
        with self.assertRaises(ValueError):
            order("main")

    def test_it_names_each_project_behind_and_each_file_that_differs(self):
        fleet = [Project("a", "0.2.0", {"teseuw.py": "11111111x", "x.sh": "3"}), Project("b", "0.1.0", {"teseuw.py": "11111111x", "x.sh": "3"}), Project("c", None, {"teseuw.py": "22222222x"})]
        lines, wrong = report(fleet)
        self.assertEqual(lines, ["behind: b pins 0.1.0, and the newest is 0.2.0", "no pin: c", "differs: teseuw.py has 2 versions", "  11111111: a, b", "  22222222: c"])
        self.assertEqual(wrong, 3)
        self.assertEqual(report(fleet[:1]), ([], 0))
        self.assertEqual(report(fleet[:1], "0.3.0")[1], 1)
