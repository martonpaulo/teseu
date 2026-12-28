"""The command form. This is the one file that picks the adapters (rule 4).

    python3 -m forms.command thirsty [--folder FOLDER] [--forecast ADDRESS]
    python3 -m forms.command water NAME [--folder FOLDER]
    python3 -m forms.command add NAME EVERY_DAYS [--outdoor] [--folder FOLDER]
"""

import argparse
import sys
from datetime import date
from pathlib import Path

from core.plants import DISPLAY_NAME, NewerData, Plant, UnknownPlant, water
from core.rain import to_water
from edges.forecast import ForecastFailed, HttpForecast
from edges.json_store import JsonStore

# A frozen value: the command that people type. It does not follow the display name. See RECORD.md.
COMMAND = "sprout"


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog=COMMAND)
    top.add_argument("--folder", type=Path, default=Path.cwd())
    verbs = top.add_subparsers(dest="verb", required=True)
    verbs.add_parser("thirsty").add_argument("--forecast", help="the address of a rain forecast")
    verbs.add_parser("water").add_argument("name")
    add = verbs.add_parser("add")
    add.add_argument("name")
    add.add_argument("every_days", type=int)
    add.add_argument("--outdoor", action="store_true")
    return top


def main(argv: list[str], today: date, forecast=None) -> int:
    args = parser().parse_args(argv)
    store = JsonStore(args.folder)
    try:
        plants = store.load()
        if args.verb == "thirsty":
            if forecast is None and args.forecast:
                forecast = HttpForecast(args.forecast)
            rain_soon = forecast.rain_soon() if forecast else False
            for plant in to_water(plants, today, rain_soon):
                print(f"{DISPLAY_NAME}: the {plant.name} needs water")
        elif args.verb == "water":
            store.save(water(plants, args.name, today))
        else:
            store.save(plants + [Plant(args.name, args.every_days, today, args.outdoor)])
    except (NewerData, UnknownPlant, ForecastFailed) as error:
        print(f"{DISPLAY_NAME}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], date.today()))
