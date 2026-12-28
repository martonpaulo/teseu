"""When rain is near, an outdoor plant waits for it. The forecast comes in as a value, not a call."""

from datetime import date

from core.plants import Plant, thirsty


def to_water(plants: list[Plant], today: date, rain_soon: bool) -> list[Plant]:
    """The thirsty plants that nobody but a person can water today."""
    return [plant for plant in thirsty(plants, today) if not (rain_soon and plant.outdoor)]
