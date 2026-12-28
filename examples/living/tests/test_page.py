import unittest
from datetime import date

from core.plants import Plant
from forms.page import render


class Page(unittest.TestCase):
    def test_the_page_says_what_the_command_says(self):
        page = render([Plant("Fern", 3, date(2026, 3, 1)), Plant("<Ivy>", 9, date(2026, 3, 1))], date(2026, 3, 4))
        self.assertIn("<li>Fern needs water</li>", page)
        self.assertIn("<li>&lt;Ivy&gt;</li>", page)
