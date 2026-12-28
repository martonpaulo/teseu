import unittest
from datetime import date

from core.plants import Plant, UnknownPlant, thirsty, water

FERN = Plant("Fern", 3, date(2026, 3, 1))
TOMATO = Plant("Tomato", 1, date(2026, 3, 2), outdoor=True)


class Core(unittest.TestCase):
    def test_a_plant_is_thirsty_on_its_day_and_after(self):
        self.assertEqual(thirsty([FERN, TOMATO], date(2026, 3, 3)), [TOMATO])
        self.assertEqual(thirsty([FERN, TOMATO], date(2026, 3, 4)), [FERN, TOMATO])

    def test_water_moves_only_that_plant(self):
        after = water([FERN, TOMATO], "Fern", date(2026, 3, 4))
        self.assertEqual(after, [Plant("Fern", 3, date(2026, 3, 4)), TOMATO])

    def test_an_unknown_plant_is_refused(self):
        with self.assertRaises(UnknownPlant):
            water([FERN], "Rose", date(2026, 3, 4))
