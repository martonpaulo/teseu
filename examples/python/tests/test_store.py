import json
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from core.loans import Loan
from core.migrate import CURRENT, NewerData
from edges.json_store import FILE_NAME, JsonStore, NotKept

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


class Store(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)

    def test_an_old_file_is_read_and_written_again_as_current(self):
        shutil.copy(SAMPLES / "v1.json", self.folder / FILE_NAME)
        store = JsonStore(self.folder)
        loans = store.load()
        self.assertEqual(loans, [Loan("Drill", "Sam", date(2026, 3, 9))])
        store.save(loans + [Loan("Tent", "Kim", date(2026, 4, 1))])
        self.assertEqual(json.loads((self.folder / FILE_NAME).read_text())["version"], 2)

    def test_newer_data_is_not_written(self):
        newer = json.dumps({"version": CURRENT + 1, "loans": []})  # a new version must not break this test
        (self.folder / FILE_NAME).write_text(newer)
        with self.assertRaises(NewerData):
            JsonStore(self.folder).save([])
        self.assertEqual((self.folder / FILE_NAME).read_text(), newer)

    def test_a_write_that_is_not_kept_fails_loudly(self):
        # Rule 15: a silent break gets a test that acts, reads back and compares.
        class LosesTheLastLoan(JsonStore):
            def _write(self, text):
                doc = json.loads(text)
                doc["loans"] = doc["loans"][:-1]
                super()._write(json.dumps(doc))

        with self.assertRaises(NotKept):
            LosesTheLastLoan(self.folder).save([Loan("Drill", "Sam", date(2026, 3, 9))])


if __name__ == "__main__":
    unittest.main()
