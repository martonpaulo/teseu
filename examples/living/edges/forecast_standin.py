"""The stand-in of the forecast: the same contract as HttpForecast, with a fixed answer (rule 3)."""

from edges.forecast import ForecastFailed


class StandInForecast:
    def __init__(self, rain: bool | None):
        self.rain = rain  # None plays a forecast that does not answer

    def rain_soon(self) -> bool:
        if self.rain is None:
            raise ForecastFailed("the stand-in forecast did not answer")
        return self.rain
