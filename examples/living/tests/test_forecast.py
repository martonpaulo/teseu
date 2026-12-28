import contextlib
import http.server
import io
import json
import shutil
import tempfile
import threading
import unittest
from datetime import date
from pathlib import Path

from core.plants import Plant
from core.rain import to_water
from edges.forecast import ForecastFailed, HttpForecast
from edges.forecast_standin import StandInForecast
from forms import command, page

FERN = Plant("Fern", 3, date(2026, 3, 1))
TOMATO = Plant("Tomato", 1, date(2026, 3, 1), outdoor=True)


class Rain(unittest.TestCase):
    def test_an_outdoor_plant_waits_for_rain(self):
        today = date(2026, 3, 4)
        self.assertEqual(to_water([FERN, TOMATO], today, rain_soon=True), [FERN])
        self.assertEqual(to_water([FERN, TOMATO], today, rain_soon=False), [FERN, TOMATO])


class Service(http.server.BaseHTTPRequestHandler):
    """A local server that plays the outside service, so the real adapter is tested with no network."""

    body = b""

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(self.server.body)

    def log_message(self, *args):
        pass


class Contract:
    """One contract test: the same cases on the forecast and on its stand-in (rule 3)."""

    def forecast(self, rain):
        raise NotImplementedError

    def test_it_says_rain_or_no_rain(self):
        self.assertIs(self.forecast(True).rain_soon(), True)
        self.assertIs(self.forecast(False).rain_soon(), False)

    def test_a_broken_answer_fails_loudly(self):
        with self.assertRaises(ForecastFailed):
            self.forecast(None).rain_soon()


class OnHttp(Contract, unittest.TestCase):
    def forecast(self, rain):
        server = http.server.HTTPServer(("127.0.0.1", 0), Service)
        server.body = b"not json" if rain is None else json.dumps({"rain_within_a_day": rain}).encode()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return HttpForecast(f"http://127.0.0.1:{server.server_port}/")


class OnStandIn(Contract, unittest.TestCase):
    def forecast(self, rain):
        return StandInForecast(rain)


class Forms(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        for argv in (["add", "Fern", "3"], ["add", "Tomato", "1", "--outdoor"]):
            command.main(["--folder", str(self.folder), *argv], date(2026, 3, 1))

    def test_both_forms_let_the_outdoor_plant_wait(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            command.main(["--folder", str(self.folder), "thirsty"], date(2026, 3, 4), StandInForecast(True))
        self.assertEqual(out.getvalue(), "Sprout: the Fern needs water\n")
        html = self.folder / "today.html"
        page.main(["--folder", str(self.folder), str(html)], date(2026, 3, 4), StandInForecast(True))
        self.assertIn("<li>Tomato</li>", html.read_text())

    def test_a_silent_forecast_stops_the_command_in_words(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            status = command.main(["--folder", str(self.folder), "thirsty"], date(2026, 3, 4), StandInForecast(None))
        self.assertEqual((status, err.getvalue()), (1, "Sprout: the stand-in forecast did not answer\n"))
