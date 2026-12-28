import os
import shutil
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

from tool import budget, drill, exceptions_check, growth_check, leftovers
from tool.frozen_check import run as frozen_check

ROOT = Path(__file__).resolve().parent.parent


class Tools(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)

    def record(self, text: str) -> Path:
        (self.dir / "RECORD.md").write_text(textwrap.dedent(text))
        return self.dir

    def test_frozen_check_passes_on_this_example(self):
        status, lines = frozen_check(ROOT)
        self.assertEqual(status, 0, lines)

    def test_frozen_check_judging_nothing_is_an_error(self):
        self.assertEqual(frozen_check(self.record("# Empty\n"))[0], 2)

    def test_frozen_check_reads_the_state_of_each_row(self):
        # Only live and kept values are judged; an unknown state and a held value with no file fail (#11).
        root = self.record("""\
            ## Frozen values

            | What | Value | Files | State | Reason |
            | :--- | :--- | :--- | :--- | :--- |
            | The stored file | `lend.json` | `store.py` | live | Loans are there. |
            | An old field | `"person"` | `steps.py` | kept until #4 closes | Old files have it. |
            | An old address | `/v0/loans` | `api.py` | retired | Nobody calls it. |
            | The package | `lend` | | not assigned yet | Frozen at the first publication. |
            """)
        (root / "store.py").write_text('NAME = "lend.json"\n')
        (root / "steps.py").write_text('FIELD = "person"\n')
        self.assertEqual(frozen_check(root), (0, ["frozen_check: judged 2 places, 0 missing"]))
        (root / "steps.py").write_text('FIELD = "borrower"\n')
        self.assertEqual(frozen_check(root)[0], 1)
        (root / "steps.py").write_text('FIELD = "person"\n')
        record = (root / "RECORD.md").read_text()
        (root / "RECORD.md").write_text(record.replace("| retired |", "| gone |"))
        status, lines = frozen_check(root)
        self.assertEqual(status, 1)
        self.assertIn("state «gone»", lines[0])
        (root / "RECORD.md").write_text(record.replace("| not assigned yet |", "| live |"))
        status, lines = frozen_check(root)
        self.assertEqual(status, 1)
        self.assertIn("names no file", lines[0])

    def planted(self, store: str, test: str) -> Path:
        root = self.record("""\
            ## Frozen values

            | What | Value | Files | State | Reason |
            | :--- | :--- | :--- | :--- | :--- |
            | The stored file | `acme.db` | `store.py` | live | A person's data is there. |
            """)
        (root / "product.py").write_text('NAME = "Acme"\n')
        (root / "store.py").write_text(f'FILE = "{store}"\n')
        (root / "tests").mkdir()
        (root / "tests" / "__init__.py").write_text("")
        (root / "tests" / "test_product.py").write_text(f"import unittest\nimport product\n\nclass T(unittest.TestCase):\n    def test(self):\n        {test}\n")
        return root

    def test_the_drill_fails_when_a_frozen_value_moves_even_with_green_tests(self):
        root = self.planted("acme.db", 'self.assertEqual(product.NAME, "Acme")')
        status, lines = drill.run(root, "Acme", "Bolt")
        self.assertEqual(status, 1, lines)
        self.assertTrue(lines[1].startswith("drill: tests pass"), lines)
        self.assertIn("store.py no longer holds the frozen value acme.db", lines[2])
        self.assertTrue((root / "store.py").read_text().endswith('"acme.db"\n'), "the drill changed the project, not a copy")

    def test_the_drill_passes_when_the_frozen_values_stay(self):
        root = self.planted("data.db", 'self.assertEqual(product.NAME, "Acme")')
        (root / "RECORD.md").write_text((root / "RECORD.md").read_text().replace("acme.db", "data.db"))
        self.assertEqual(drill.run(root, "Acme", "Bolt")[0], 0)
        (root / "tests" / "test_product.py").write_text("import unittest\n\nclass T(unittest.TestCase):\n    def test(self):\n        self.fail()\n")
        status, lines = drill.run(root, "Acme", "Bolt")
        self.assertEqual(status, 1)
        self.assertTrue(lines[1].startswith("drill: tests fail"), lines)

    @unittest.skipIf(os.environ.get("TESEU_DRILL"), "a drill never starts another")
    def test_the_drill_on_this_example_finds_the_frozen_values(self):
        status, lines = drill.run(ROOT, "Lend", "Shelf")
        self.assertEqual(status, 1, lines)
        self.assertTrue(any("frozen value lend.json" in line for line in lines), lines)

    def test_leftovers_fail_while_something_is_left(self):
        root = self.record("""\
            ## Leaves behind

            | Feature | Kind | Thing |
            | :--- | :--- | :--- |
            | reminders | file | `reminders.log` |
            | reminders | line | `crontab.txt`: `lend-remind` |
            """)
        (root / "reminders.log").write_text("sent\n")
        (root / "crontab.txt").write_text("0 7 * * * lend-remind\n")
        status, lines = leftovers.run(root, "reminders")
        self.assertEqual(status, 1)
        self.assertEqual(len(lines), 3)
        (root / "reminders.log").unlink()
        (root / "crontab.txt").write_text("")
        self.assertEqual(leftovers.run(root, "reminders")[0], 0)
        self.assertEqual(leftovers.run(root, "export")[0], 2)

    def test_leftovers_find_each_kind_by_name(self):
        # One leftover of each kind that the record does not list, found by the name alone (#13).
        root = self.record("""\
            ## Leaves behind

            | Feature | Kind | Thing |
            | :--- | :--- | :--- |
            | reminders | job | `lend-remind` at 07:00 |
            """)
        planted = {
            "forms/reminders_form.py": "pass\n",
            "settings.toml": "[mail]\nreminders = true\n",
            "samples/json/v3.json": '{"loans": [], "Reminders": []}\n',
            "docs/guide.md": "Turn the reminders on in the settings.\n",
            "core/due.py": "SEND = 'reminders'\n",
        }
        for name, text in planted.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text)
        (root / "samples/json/v2.json").write_text('{"note": "reminders were never stored"}\n')
        tracker = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tracker)
        issues = tracker / "issues.txt"
        issues.write_text("#4 Send reminders by mail\n#5 Export the loans\n")
        status, lines = leftovers.run(root, "reminders", issues=issues)
        self.assertEqual(status, 1, lines)
        for found in ["file forms/reminders_form.py is named for it", "setting settings.toml:2", "stored key samples/json/v3.json:1",
                      "document docs/guide.md:1", "code core/due.py:1", "issue «#4 Send reminders by mail»", "confirm by hand: job"]:
            self.assertTrue(any(line.startswith(found) for line in lines), (found, lines))
        self.assertFalse(any("v2.json" in line or "#5" in line or "RECORD.md" in line for line in lines), lines)
        for name in planted:
            (root / name).unlink()
        issues.write_text("#5 Export the loans\n")
        status, lines = leftovers.run(root, "reminders", issues=issues)
        self.assertEqual(status, 0, lines)
        self.assertEqual(leftovers.run(root, "export", ("totals",))[0], 0)
        (root / "core/totals.py").write_text("TOTALS = 1\n")
        self.assertEqual(leftovers.run(root, "export", ("totals",))[0], 1)

    def test_tools_find_the_record_above_the_program(self):
        # The record is at the root and the program in its own folder; its paths start at the root (#23).
        root = self.record("""\
            ## Frozen values

            | Value | Files | Reason |
            | :--- | :--- | :--- |
            | `lend.json` | `app/store.py` | A person's loans are in this file. |

            ## Leaves behind

            | Feature | Kind | Thing |
            | :--- | :--- | :--- |
            | reminders | file | `app/reminders.log` |
            """)
        (root / "app").mkdir()
        (root / "app" / "store.py").write_text('NAME = "lend.json"\n')
        (root / "app" / "reminders.log").write_text("sent\n")
        self.assertEqual(frozen_check(root / "app"), (0, ["frozen_check: judged 1 places, 0 missing"]))
        self.assertEqual(leftovers.run(root / "app", "reminders")[0], 1)
        (root / "app" / "reminders.log").unlink()
        self.assertEqual(leftovers.run(root / "app", "reminders")[0], 0)
        alone = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, alone)
        status, lines = leftovers.run(alone, "reminders")
        self.assertEqual(status, 2)
        self.assertIn("no RECORD.md", lines[0])

    def test_leftovers_check_a_file_in_the_home_folder(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home)
        root = self.record("""\
            ## Leaves behind

            | Feature | Kind | Thing |
            | :--- | :--- | :--- |
            | totals | file | `~/.lend-totals.json` |
            """)
        with mock.patch.dict(os.environ, {"HOME": str(home)}):
            self.assertEqual(leftovers.run(root, "totals")[0], 0)
            (home / ".lend-totals.json").write_text("{}\n")
            status, lines = leftovers.run(root, "totals")
            self.assertEqual((status, lines[0]), (1, "file ~/.lend-totals.json is still there"))
        self.assertFalse((root / "~").exists())

    def test_exceptions_only_get_shorter(self):
        head = "## Exceptions\n\n| Rule | File | Reason |\n| :--- | :--- | :--- |\n"
        before = self.dir / "before.md"
        before.write_text(head + "| 7 | `a.py` | one reason |\n")
        after = self.dir / "after.md"
        after.write_text(head + "| 7 | `a.py` | one reason |\n| 2 | `b.py` | |\n")
        status, lines = exceptions_check.run(before, after)
        self.assertEqual(status, 1)
        self.assertTrue(any("no Reason" in line for line in lines))
        self.assertTrue(any("grew from 1 to 2" in line for line in lines))
        after.write_text(head)
        self.assertEqual(exceptions_check.run(before, after), (0, ["exceptions_check: the list is empty, 1 before"]))
        # Rule 18: a record that lost its table judges nothing, and that is an error, not a pass.
        after.write_text("## Frozen values\n")
        self.assertEqual(exceptions_check.run(before, after)[0], 2)

    def test_growth_refuses_a_move_and_an_unlisted_edit(self):
        allowed = ["forms/command.py", "RECORD.md"]
        ok = "A\tedges/sqlite_store.py\nM\tforms/command.py\nM\tRECORD.md\n"
        self.assertEqual(growth_check.run(ok, allowed)[0], 0)
        bad = "R100\tcore/loans.py\tcore/loan.py\nM\tcore/product.py\n"
        status, lines = growth_check.run(bad, allowed)
        self.assertEqual(status, 1)
        self.assertEqual(lines[:2], ["moved: core/loans.py -> core/loan.py", "edited outside the list: core/product.py"])
        self.assertEqual(growth_check.run("", allowed)[0], 2)

    def test_growth_reads_the_records_list_with_reasons(self):
        # Rule 7: the record names the files of each kind by path, and may add one with its reason.
        record = "## Growth may edit\n\n- `api/*.md`: the documents of the API\n- `RECORD.md`\n- a line with no path\n\n## Exceptions\n\n- `core/rules.py`\n"
        paths = growth_check.allowed(record)
        self.assertEqual(paths, ["api/*.md", "RECORD.md"])
        self.assertEqual(growth_check.run("M\tapi/v1.md\n", paths)[0], 0)
        self.assertEqual(growth_check.run("M\tcore/rules.py\n", paths)[0], 1)
        self.assertEqual(growth_check.allowed("## Choices\n"), [])
        self.assertEqual(growth_check.run("M\tREADME.md\n", growth_check.allowed("## Choices\n"))[0], 1)

    def test_growth_passes_a_replaced_adapter_and_its_test_but_not_a_lone_removal(self):
        # A step that replaces an adapter removes the old one and its test (rule 3); a move still fails.
        replaced = "A\tedges/sqlite_store.py\nD\tedges/json_store.py\nA\ttests/test_sqlite.py\nD\ttests/test_store.py\n"
        self.assertEqual(growth_check.run(replaced, [])[0], 0)
        status, lines = growth_check.run("D\tcore/loans.py\nA\tedges/sqlite_store.py\n", [])
        self.assertEqual((status, lines[0]), (1, "removed outside the list: core/loans.py"))
        self.assertEqual(growth_check.run("R100\tedges/json_store.py\tedges/store.py\n", [])[0], 1)

    def test_budget_stops_a_slow_check_and_fails_a_large_one(self):
        py = Path(sys.executable).as_posix()
        root = self.record(f"""\
            ## Checks

            | Part | Command | Seconds | Memory MB |
            | :--- | :--- | ---: | ---: |
            | fast | `{py} -c "pass"` | 10 | 100 |
            | slow | `{py} -c "import time; time.sleep(5)"` | 1 | 100 |
            | large | `{py} -c "b = bytearray(300 * 1024 * 1024); b[::4096] = bytes(len(b[::4096]))"` | 10 | 100 |
            """)
        # The record is in another folder than tool/, as when the program has its own folder (#23).
        status, lines = budget.run(root, [])
        self.assertEqual(status, 1, lines)
        self.assertIn("fast: passed", lines[0])
        self.assertIn("slow: stopped after 1 s", lines[1])
        self.assertIn("large: used", lines[2])
        self.assertEqual(lines[3], "budget: ran 3 checks, 2 failed")


if __name__ == "__main__":
    unittest.main()
