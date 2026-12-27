"""The one adapter that reads and writes the loans (rule 10). It turns the file into the core's words."""

import json
import os
from datetime import date
from pathlib import Path

from core.loans import Loan
from edges.json_steps import CURRENT, to_current

# A frozen value: a person's loans are in this file. See RECORD.md.
FILE_NAME = "lend.json"


class NotKept(Exception):
    """The file did not keep what was written: a silent break became a loud one (rule 15)."""


class JsonStore:
    def __init__(self, folder: Path):
        self.path = Path(folder) / FILE_NAME

    def load(self) -> list[Loan]:
        if not self.path.exists():
            return []
        doc = to_current(json.loads(self.path.read_text(encoding="utf-8")))
        return [
            Loan(
                item=row["item"],
                borrower=row["borrower"],
                due=date.fromisoformat(row["due"]),
                returned=date.fromisoformat(row["returned"]) if row["returned"] else None,
            )
            for row in doc["loans"]
        ]

    def save(self, loans: list[Loan]) -> None:
        self.load()  # refuses to write over data that is newer than this build
        doc = {
            "version": CURRENT,
            "loans": [
                {
                    "item": loan.item,
                    "borrower": loan.borrower,
                    "due": loan.due.isoformat(),
                    "returned": loan.returned.isoformat() if loan.returned else None,
                }
                for loan in loans
            ],
        }
        self._write(json.dumps(doc, indent=2) + "\n")
        if self.load() != loans:
            raise NotKept(f"{self.path} did not keep what was written")

    def _write(self, text: str) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, self.path)
