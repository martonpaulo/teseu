"""The stand-in of the store: the same contract as JsonStore, in memory, for tests (rule 3)."""

from core.plants import Plant


class MemoryStore:
    def __init__(self, plants: list[Plant] | None = None):
        self.plants = list(plants or [])

    def load(self) -> list[Plant]:
        return list(self.plants)

    def save(self, plants: list[Plant]) -> None:
        self.plants = list(plants)
