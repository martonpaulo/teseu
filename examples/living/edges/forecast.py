"""The one adapter for the outside service, a rain forecast read over HTTP (rule 3).

The service answers a GET with JSON: {"rain_within_a_day": true}. Any other answer is a broken promise,
and it fails loudly instead of guessing (rule 15).
"""

import json
import urllib.error
import urllib.request


class ForecastFailed(Exception):
    """The forecast did not answer as it promised."""


class HttpForecast:
    def __init__(self, address: str, seconds: float = 5):
        self.address, self.seconds = address, seconds

    def rain_soon(self) -> bool:
        try:
            with urllib.request.urlopen(self.address, timeout=self.seconds) as answer:
                doc = json.loads(answer.read().decode("utf-8"))
        except (OSError, ValueError) as error:
            raise ForecastFailed(f"the forecast at {self.address} did not answer: {error}") from error
        if not isinstance(doc, dict) or not isinstance(doc.get("rain_within_a_day"), bool):
            raise ForecastFailed(f"the forecast at {self.address} answered without rain_within_a_day")
        return doc["rain_within_a_day"]
