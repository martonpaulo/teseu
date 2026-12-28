import contextlib
import io
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from forms import command


class Command(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)

    def run_command(self, *argv, today=date(2026, 3, 1)):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = command.main(["--folder", str(self.folder), *argv], today)
        return status, out.getvalue(), err.getvalue()

    def test_add_then_thirsty_then_water(self):
        self.assertEqual(self.run_command("add", "Fern", "3")[0], 0)
        self.assertEqual(self.run_command("thirsty", today=date(2026, 3, 2))[1], "")
        self.assertEqual(self.run_command("thirsty", today=date(2026, 3, 4))[1], "Sprout: the Fern needs water\n")
        self.assertEqual(self.run_command("water", "Fern", today=date(2026, 3, 4))[0], 0)
        self.assertEqual(self.run_command("thirsty", today=date(2026, 3, 4))[1], "")

    def test_an_unknown_plant_fails_in_words(self):
        status, _, err = self.run_command("water", "Rose")
        self.assertEqual((status, err), (1, "Sprout: no plant is named Rose\n"))
