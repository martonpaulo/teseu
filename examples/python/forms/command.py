"""The command form. This is the one file that picks the adapters (rule 4).

    python3 -m forms.command late [FOLDER]
"""

import sys
from datetime import date
from pathlib import Path

from core.loans import late
from core.migrate import NewerData
from core.product import DISPLAY_NAME
from edges.json_store import JsonStore

# A frozen value: the command that people type. It does not follow the display name. See RECORD.md.
COMMAND = "lend"


def main(argv: list[str], today: date) -> int:
    if not argv or argv[0] != "late":
        print(f"usage: {COMMAND} late [FOLDER]", file=sys.stderr)
        return 2
    store = JsonStore(Path(argv[1]) if len(argv) > 1 else Path.cwd())
    try:
        loans = store.load()
    except NewerData as error:
        print(f"{DISPLAY_NAME}: {error}", file=sys.stderr)
        return 1
    for loan in late(loans, today):
        print(f"{DISPLAY_NAME}: the {loan.item} is late, lent to {loan.borrower}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], date.today()))
