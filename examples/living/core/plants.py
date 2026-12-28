"""The rules of Sprout. No file, no screen, no clock: the date comes in as a value."""

from dataclasses import dataclass, replace
from datetime import date, timedelta

# The name that people read. Every form takes it from here (rule 8).
DISPLAY_NAME = "Sprout"


@dataclass(frozen=True)
class Plant:
    name: str
    every_days: int
    watered: date
    outdoor: bool = False


class NewerData(Exception):
    """The stored data is newer than this build. Each store raises it in these words; nothing is written."""


class UnknownPlant(Exception):
    """No plant has this name."""


def thirsty(plants: list[Plant], today: date) -> list[Plant]:
    """The plants whose day to be watered has come."""
    return [plant for plant in plants if plant.watered + timedelta(days=plant.every_days) <= today]


def water(plants: list[Plant], name: str, today: date) -> list[Plant]:
    """The same plants, with this one watered today."""
    if not any(plant.name == name for plant in plants):
        raise UnknownPlant(f"no plant is named {name}")
    return [replace(plant, watered=today) if plant.name == name else plant for plant in plants]
