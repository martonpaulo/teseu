"""The one adapter that reads and writes the plants (rule 10). It turns the file into the core's words."""

import json
import os
from datetime import date
from pathlib import Path

from core.plants import NewerData, Plant

# A frozen value: a person's plants are in this file. See RECORD.md.
FILE_NAME = "sprout.json"
CURRENT = 1


class NotKept(Exception):
    """The file did not keep what was written: a silent break became a loud one (rule 15)."""


class JsonStore:
    def __init__(self, folder: Path):
        self.path = Path(folder) / FILE_NAME

    def load(self) -> list[Plant]:
        if not self.path.exists():
            return []
        doc = json.loads(self.path.read_text(encoding="utf-8"))
        if doc["version"] > CURRENT:
            raise NewerData(f"the plants were saved by a newer version (file version {doc['version']}, this build reads {CURRENT})")
        return [
            Plant(name=row["name"], every_days=row["every_days"], watered=date.fromisoformat(row["watered"]), outdoor=row["outdoor"])
            for row in doc["plants"]
        ]

    def save(self, plants: list[Plant]) -> None:
        self.load()  # refuses to write over data that is newer than this build
        doc = {
            "version": CURRENT,
            "plants": [
                {"name": plant.name, "every_days": plant.every_days, "watered": plant.watered.isoformat(), "outdoor": plant.outdoor}
                for plant in plants
            ],
        }
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, self.path)
        if self.load() != plants:
            raise NotKept(f"{self.path} did not keep what was written")
