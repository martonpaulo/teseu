import json
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from core.loans import Loan, NewerData
from edges.json_steps import CURRENT, step_1_to_2, to_current
from edges.json_store import FILE_NAME, JsonStore, NotKept

# Each engine has its own samples (rule 10.2).
SAMPLES = Path(__file__).resolve().parent.parent / "samples" / "json"


class Steps(unittest.TestCase):
    def test_every_sample_opens_in_this_build(self):
        # Rule 10.5: each released version of the file left a sample, and every later build opens every sample.
        samples = sorted(SAMPLES.glob("v*.json"))
        self.assertEqual(len(samples), CURRENT, "one sample for each released version")
        for path in samples:
            doc = to_current(json.loads(path.read_text()))
            self.assertEqual(doc["version"], CURRENT, path.name)
            self.assertTrue(all("borrower" in row for row in doc["loans"]), path.name)

    def test_a_step_is_pure(self):
        before = {"version": 1, "loans": [{"item": "Drill", "person": "Sam", "due": "2026-03-09"}]}
        copy = json.loads(json.dumps(before))
        after = step_1_to_2(before)
        self.assertEqual(before, copy, "the step must not change its input")
        self.assertEqual(after["loans"][0], {"item": "Drill", "borrower": "Sam", "due": "2026-03-09", "returned": None})

    def test_newer_data_is_refused(self):
        with self.assertRaises(NewerData):
            to_current({"version": CURRENT + 1, "loans": []})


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
