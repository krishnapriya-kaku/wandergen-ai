import json
from pathlib import Path

from src.models import Attraction


DATA_PATH = Path(__file__).parent / "data" / "attractions.json"


def load_attractions() -> list[Attraction]:
    with DATA_PATH.open("r", encoding="utf-8") as file:
        raw_data = json.load(file)

    return [Attraction(**item) for item in raw_data]


def retrieve_attractions(destination: str) -> list[Attraction]:
    attractions = load_attractions()

    normalized_destination = destination.strip().casefold()

    return [
        attraction
        for attraction in attractions
        if attraction.destination.strip().casefold()
        == normalized_destination
    ]
