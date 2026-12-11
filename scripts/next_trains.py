#!/usr/bin/env python
"""Print the next trains for the station in settings.json.

The first check: pulls live MTA data with no display hardware involved.

    python scripts/next_trains.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from subway_sign.config import load_settings
from subway_sign.stations import load_stations
from subway_sign.feed import get_arrivals

DIR_WORD = {"N": "northbound", "S": "southbound"}


def main() -> None:
    settings = load_settings()
    stations = load_stations()
    station = stations[settings["station"]]
    direction = settings["direction"]
    platform = station["platforms"][direction]
    routes = settings["lines"]
    limit = settings.get("max_trains", 3)

    heading = DIR_WORD.get(direction, direction)
    if station.get("manhattan_bound") == direction:
        heading += " (Manhattan-bound)"
    print(f"{station['name']} ({'/'.join(routes)}) -- {heading} [{platform}]")
    print("-" * 48)

    arrivals = get_arrivals(platform, routes, limit=limit)
    if not arrivals:
        print("No trains in the feed right now (normal late at night).")
        return

    for a in arrivals:
        when = "now" if a.minutes <= 0 else f"{a.minutes} min"
        flag = "" if a.assigned else "  (unassigned)"
        print(f"  {a.route:<2} {a.headsign:<28} {when:>6}{flag}")


if __name__ == "__main__":
    main()
