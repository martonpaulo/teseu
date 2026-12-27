import unittest
from datetime import date

from core.loans import Loan, late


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
