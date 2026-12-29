import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).parent.parent / "src"
BASE = """version = 1
[[part]]
name = "core"
place = "core"
files = ["core/**"]
[[part.check]]
run = '"PYTHON" -c "print(1)"'
seconds = 20
memory_mb = 200
"""


def teseu(folder, *words):
    done = subprocess.run([sys.executable, "-m", "teseu", *words], cwd=folder, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(SOURCE)})
    return done.returncode, done.stdout + done.stderr


class Command(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.root = Path(held.name)
        (self.root / "core").mkdir()
        (self.root / "core/a.py").write_text("x = 1\n")
        (self.root / "teseu.toml").write_text(BASE.replace("PYTHON", sys.executable))

    def test_exit_0_and_it_says_what_it_does_not_judge(self):
        status, text = teseu(self.root / "core", "check")
        self.assertEqual(status, 0, text)
        self.assertIn("ran 1 checks, 0 failed", text)
        self.assertIn("not judged here", text)
        self.assertTrue((self.root / ".teseu/runs.json").is_file())

    def test_exit_1_for_an_import_and_for_a_check(self):
        (self.root / "core/b.py").write_text("import socket\n")
        self.assertEqual(teseu(self.root, "shape")[0], 1)
        (self.root / "core/b.py").unlink()
        (self.root / "teseu.toml").write_text(BASE.replace("PYTHON", sys.executable).replace("print(1)", "raise SystemExit(4)"))
        status, text = teseu(self.root, "check")
        self.assertEqual(status, 1)
        self.assertIn("exit 4", text)

    def test_exit_2_when_it_cannot_judge(self):
        (self.root / "core/a.py").rename(self.root / "a.txt")
        self.assertEqual(teseu(self.root, "shape")[0], 2)
        (self.root / "teseu.toml").write_text("version = 1\n")
        self.assertIn("has no 'part'", teseu(self.root, "shape")[1])
        (self.root / "teseu.toml").unlink()
        self.assertEqual(teseu(self.root, "shape")[0], 2)

    def test_an_unknown_part_is_an_error(self):
        self.assertEqual(teseu(self.root, "check", "nobody")[0], 2)

    def test_prove_plants_every_kind_and_writes_nothing(self):
        before = sorted(self.root.rglob("*"))
        status, text = teseu(self.root, "prove")
        self.assertEqual(status, 0, text)
        self.assertIn("planted 7 breaks, missed 0", text)
        self.assertEqual(sorted(self.root.rglob("*")), before)

    def test_report_reads_a_folder_of_projects(self):
        for name, pin, runner in (("one", "0.1.0", "a"), ("two", "0.2.0", "b")):
            (self.root / "all" / name).mkdir(parents=True)
            (self.root / "all" / name / "teseu.pin").write_text(f'version = "{pin}"\n')
            (self.root / "all" / name / "teseuw.py").write_text(runner)
        status, text = teseu(self.root, "report", "all")
        self.assertEqual(status, 1, text)
        self.assertIn("behind: one pins 0.1.0", text)
        self.assertIn("teseuw.py has 2 versions", text)
        self.assertEqual(teseu(self.root, "report", "all/two")[0], 0)
        self.assertEqual(teseu(self.root, "report", "core")[0], 2)
