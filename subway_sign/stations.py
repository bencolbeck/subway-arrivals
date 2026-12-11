"""The curated station list and helpers to resolve the active platform."""

import json
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "stations.json"


def load_stations(path=DEFAULT_PATH) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.pop("_comment", None)
    return data


def active_station(settings: dict, stations: dict | None = None) -> dict:
    stations = stations or load_stations()
    return stations[settings["station"]]


def platform_id(station: dict, direction: str) -> str:
    """Return the N/S platform stop ID (e.g. 'A45N') for a station + direction."""
    return station["platforms"][direction]
