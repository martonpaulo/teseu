"""The rules of Lend that this example needs. No file, no screen, no clock: the time comes in as a value."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Loan:
    item: str
    borrower: str
    due: date
    returned: date | None = None


class NewerData(Exception):
    """The stored data is newer than this build. Each adapter raises it in these words; nothing is written."""


def late(loans: list[Loan], today: date) -> list[Loan]:
    """The loans that are not returned and are past their day."""
    return [loan for loan in loans if loan.returned is None and loan.due < today]
