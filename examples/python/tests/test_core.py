import json
import unittest
from datetime import date
from pathlib import Path

from core.loans import Loan, late
from core.migrate import CURRENT, NewerData, step_1_to_2, to_current

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


class Migrations(unittest.TestCase):
    def test_every_sample_opens_in_this_build(self):
        # Rule 10.5: each released version left a sample, and every later build opens every sample.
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


class Decisions(unittest.TestCase):
    def test_late_takes_the_day_as_a_value(self):
        loans = [
            Loan("Drill", "Sam", date(2026, 3, 9)),
            Loan("Tent", "Kim", date(2026, 3, 1), returned=date(2026, 3, 2)),
        ]
        self.assertEqual([loan.item for loan in late(loans, date(2026, 3, 10))], ["Drill"])
        self.assertEqual(late(loans, date(2026, 3, 9)), [])


if __name__ == "__main__":
    unittest.main()
