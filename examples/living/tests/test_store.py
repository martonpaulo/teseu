import json
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from core.plants import NewerData, Plant
from edges.json_store import CURRENT, FILE_NAME, JsonStore
from edges.memory_store import MemoryStore

SAMPLES = Path(__file__).resolve().parent.parent / "samples" / "json"
FERN = Plant("Fern", 3, date(2026, 3, 1))


class Contract:
    """One contract test: the same cases run on the store and on its stand-in (rule 3)."""

    def store(self):
        raise NotImplementedError

    def test_an_empty_store_has_no_plants(self):
        self.assertEqual(self.store().load(), [])

    def test_what_is_saved_comes_back(self):
        store = self.store()
        store.save([FERN])
        self.assertEqual(store.load(), [FERN])
        store.save([])
        self.assertEqual(store.load(), [])


class OnJson(Contract, unittest.TestCase):
    def store(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        return JsonStore(folder)


class OnMemory(Contract, unittest.TestCase):
    def store(self):
        return MemoryStore()


class Samples(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)

    def test_every_sample_opens_in_this_build(self):
        # Rule 10.5: each released version of the file left a sample, and every later build opens it.
        samples = sorted(SAMPLES.glob("v*.json"))
        self.assertEqual(len(samples), CURRENT, "one sample for each released version")
        for path in samples:
            shutil.copy(path, self.folder / FILE_NAME)
            self.assertEqual([plant.name for plant in JsonStore(self.folder).load()], ["Fern", "Tomato"], path.name)

    def test_newer_data_is_refused_and_kept(self):
        text = json.dumps({"version": CURRENT + 1, "plants": []})
        (self.folder / FILE_NAME).write_text(text)
        with self.assertRaises(NewerData):
            JsonStore(self.folder).save([FERN])
        self.assertEqual((self.folder / FILE_NAME).read_text(), text)
