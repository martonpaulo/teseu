import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tool.build_pyz import SOURCE, build

HERE = Path(__file__).resolve().parent.parent
BASE = """version = 1
[[part]]
name = "core"
place = "core"
files = ["core/**"]
[[part.check]]
run = "true"
seconds = 20
memory_mb = 200
"""


class Runner(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.top = Path(held.name).resolve()
        self.root = self.top / "app"
        (self.root / "core").mkdir(parents=True)
        (self.root / "core/a.py").write_text("x = 1\n")
        (self.root / "teseu.toml").write_text(BASE)
        shutil.copy(HERE / "runner/teseuw.py", self.root)
        self.digest = self.release("0.1.0")
        self.pin(self.digest)

    def release(self, version, data=None):
        """A made-up host: a folder for each version, reached by a file address."""
        source = self.top / "source" / version
        shutil.copytree(SOURCE, source)
        start = source / "teseu/__init__.py"
        start.write_text(re.sub(r'__version__ = ".*"', f'__version__ = "{version}"', start.read_text()))
        place = self.top / "host" / version / "teseu.pyz"
        place.parent.mkdir(parents=True)
        place.write_bytes(data or build(source))
        return hashlib.sha256(place.read_bytes()).hexdigest()

    def pin(self, digest, version="0.1.0"):
        (self.root / "teseu.pin").write_text(f'version = "{version}"\nurl = "file://{self.top}/host/{version}/teseu.pyz"\nsha256 = "{digest}"\n')

    def run_it(self, *words):
        done = subprocess.run([sys.executable, str(self.root / "teseuw.py"), *words], cwd=self.top, capture_output=True, text=True, env={**os.environ, "TESEU_CACHE": str(self.top / "cache")})
        return done.returncode, done.stdout + done.stderr

    def test_it_runs_the_pinned_version_and_then_needs_no_host(self):
        self.assertEqual(self.run_it("--version"), (0, "teseu 0.1.0\n"))
        shutil.rmtree(self.top / "host")
        self.assertEqual(self.run_it("--version"), (0, "teseu 0.1.0\n"))

    def test_another_content_than_the_pin_is_refused_and_not_kept(self):
        self.pin("0" * 64)
        status, text = self.run_it("--version")
        self.assertEqual(status, 2, text)
        self.assertEqual(list((self.top / "cache").iterdir()), [])

    def test_a_damaged_cache_is_read_again_from_the_host(self):
        self.run_it("--version")
        (self.top / "cache" / f"{self.digest}.pyz").write_bytes(b"x")
        self.assertEqual(self.run_it("--version")[0], 0)

    def test_an_update_that_passes_changes_only_the_pin(self):
        digest = self.release("0.2.0")
        status, text = self.run_it("--update", "0.2.0")
        self.assertEqual(status, 0, text)
        self.assertIn(digest, (self.root / "teseu.pin").read_text())
        self.assertEqual(self.run_it("--version"), (0, "teseu 0.2.0\n"))

    def test_an_update_that_fails_the_checks_keeps_the_pin(self):
        self.release("0.2.0")
        (self.root / "core/a.py").write_text("import socket\n")
        before = (self.root / "teseu.pin").read_text()
        self.assertEqual(self.run_it("--update", "0.2.0")[0], 1)
        self.assertEqual((self.root / "teseu.pin").read_text(), before)

    def test_an_address_that_holds_another_version_is_refused(self):
        self.release("0.3.0", (self.top / "host/0.1.0/teseu.pyz").read_bytes())
        self.assertEqual(self.run_it("--update", "0.3.0")[0], 2)

    def test_the_build_gives_the_same_bytes_each_time(self):
        self.assertEqual(build(), build())

