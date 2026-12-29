import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from teseu.core.base import Broken
from teseu.edges import project, runs

PYTHON = f'"{sys.executable}"'


def git(folder, *words):
    subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=main", *words], check=True, capture_output=True)


class Folder(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.root = Path(held.name).resolve()


class Project(Folder):
    def test_changed_reads_committed_edited_and_new_files_from_a_folder_of_the_repository(self):
        inner = self.root / "app"
        inner.mkdir()
        for name in ("a.py", "b.py", "é.py"):
            (inner / name).write_text("")
        (self.root / ".gitignore").write_text("*.log\n")
        git(self.root, "init")
        git(self.root, "add", ".")
        git(self.root, "commit", "-m", "one")
        git(self.root, "checkout", "-b", "work")
        (inner / "a.py").write_text("1")
        git(self.root, "commit", "-am", "two")
        (inner / "é.py").write_text("2")
        (inner / "new.py").write_text("")
        (inner / "x.log").write_text("")
        (self.root / "other.py").write_text("")
        self.assertEqual(project.changed(inner, "main"), ["a.py", "new.py", "é.py"])
        self.assertEqual(project.files(inner), {"a.py", "b.py", "é.py", "new.py"})
        with self.assertRaises(Broken):
            project.changed(inner, "nowhere")

    def test_files_with_no_git(self):
        (self.root / ".hidden").mkdir()
        (self.root / ".hidden" / "a.py").write_text("")
        (self.root / "b.py").write_text("")
        self.assertEqual(project.files(self.root), {"b.py"})


class Runs(Folder):
    def test_memory_and_time_are_read_back(self):
        """The operating system promises both numbers, and a wrong one would fail nothing (rule 15)."""
        done = runs.run(f'{PYTHON} -c "import time; x = bytearray(80_000_000); x[::4096] = b\'1\' * len(x[::4096]); time.sleep(0.3)"', self.root, 20)
        self.assertEqual(done["exit"], 0, done)
        self.assertTrue(75 < done["memory_mb"] < 160, done)
        self.assertTrue(0.3 <= done["seconds"] < 15, done)

    def test_a_long_run_is_stopped_with_what_it_started(self):
        done = runs.run("sh -c 'sleep 30 & sleep 30'", self.root, 0.2)
        self.assertTrue(done["stopped"])
        self.assertLess(done["seconds"], 10)

    def test_a_failure_and_a_missing_command_are_told_apart(self):
        done = runs.run(f'{PYTHON} -c "print(5); raise SystemExit(3)"', self.root, 20)
        self.assertEqual((done["exit"], done["output"].strip()), (3, "5"))
        self.assertIsNone(runs.run("no-such-command-here", self.root, 5)["exit"])

    def test_history_is_kept_and_a_damaged_one_starts_again(self):
        history = runs.History(self.root)
        history.runs["a"] = [{"seconds": 1}]
        history.save()
        self.assertEqual(runs.History(self.root).runs, history.runs)
        self.assertEqual((self.root / ".teseu/.gitignore").read_text(), "*\n")
        history.path.write_text("{")
        self.assertEqual(runs.History(self.root).runs, {})
