import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tool.frozen_check import run as frozen_check

ROOT = Path(__file__).resolve().parent.parent


def code_files(root: Path):
    return [p for p in root.rglob("*.py") if "tests" not in p.parts]


class TheNameIsData(unittest.TestCase):
    def test_the_display_name_is_written_once(self):
        # Rule 8: a rename changes one value.
        holders = [p.relative_to(ROOT).as_posix() for p in code_files(ROOT) if '"Lend"' in p.read_text()]
        self.assertEqual(holders, ["core/product.py"])

    def test_a_rename_of_one_value_keeps_the_frozen_values(self):
        copy = Path(tempfile.mkdtemp()) / "lend"
        self.addCleanup(shutil.rmtree, copy.parent)
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__"))
        product = copy / "core" / "product.py"
        product.write_text(product.read_text().replace('"Lend"', '"Shelf"'))
        self.assertEqual(frozen_check(copy)[0], 0)
        (copy / "lend.json").write_text('{"version": 2, "loans": [{"item": "Drill", "borrower": "Sam", "due": "2026-03-09", "returned": null}]}')
        out = subprocess.run([sys.executable, "-m", "forms.command", "late", "."], cwd=copy, capture_output=True, text=True)
        self.assertEqual(out.stdout, "Shelf: the Drill is late, lent to Sam\n")
        usage = subprocess.run([sys.executable, "-m", "forms.command"], cwd=copy, capture_output=True, text=True)
        self.assertEqual(usage.stderr, "usage: lend late [FOLDER]\n")  # the command is a frozen value

    def test_the_drill_a_rename_that_follows_the_name_everywhere_is_caught(self):
        # Rule 9: replace the name in every file, as a careless rename does. The frozen check must fail.
        copy = Path(tempfile.mkdtemp()) / "lend"
        self.addCleanup(shutil.rmtree, copy.parent)
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__", "RECORD.md", "tests"))
        shutil.copy(ROOT / "RECORD.md", copy / "RECORD.md")
        for path in code_files(copy):
            text = path.read_text()
            path.write_text(re.sub("lend", "shelf", re.sub("Lend", "Shelf", text)))
        status, lines = frozen_check(copy)
        self.assertEqual(status, 1, lines)
        self.assertIn("edges/json_store.py no longer holds the frozen value lend.json", lines[0])


if __name__ == "__main__":
    unittest.main()
