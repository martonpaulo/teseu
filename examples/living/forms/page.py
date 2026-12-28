"""The page form: one static HTML page drawn from the same core. This is the one file that joins the page's parts (rule 4).

    python3 -m forms.page [--folder FOLDER] [--forecast ADDRESS] OUT.html
"""

import argparse
import html
import sys
from datetime import date
from pathlib import Path

from core.plants import DISPLAY_NAME, NewerData, Plant
from core.rain import to_water
from edges.forecast import ForecastFailed, HttpForecast
from edges.json_store import JsonStore


def render(plants: list[Plant], today: date, rain_soon: bool = False) -> str:
    due = to_water(plants, today, rain_soon)
    rows = "".join(
        f"<li>{html.escape(plant.name)}{' needs water' if plant in due else ''}</li>" for plant in plants
    )
    return (
        "<!doctype html>\n<html lang=\"en\"><meta charset=\"utf-8\">"
        f"<title>{DISPLAY_NAME}</title><h1>{DISPLAY_NAME}, {today.isoformat()}</h1><ul>{rows}</ul></html>\n"
    )


def main(argv: list[str], today: date, forecast=None) -> int:
    top = argparse.ArgumentParser(prog="page")
    top.add_argument("--folder", type=Path, default=Path.cwd())
    top.add_argument("--forecast", help="the address of a rain forecast")
    top.add_argument("out", type=Path)
    args = top.parse_args(argv)
    try:
        plants = JsonStore(args.folder).load()
        if forecast is None and args.forecast:
            forecast = HttpForecast(args.forecast)
        rain_soon = forecast.rain_soon() if forecast else False
    except (NewerData, ForecastFailed) as error:
        print(f"{DISPLAY_NAME}: {error}", file=sys.stderr)
        return 1
    args.out.write_text(render(plants, today, rain_soon), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], date.today()))
