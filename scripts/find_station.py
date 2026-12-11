#!/usr/bin/env python
"""Search the MTA static GTFS stops.txt by name to find stop IDs.

    python scripts/find_station.py "franklin av"

Prints parent-station rows (location_type 1). Append N/S to the stop_id for the
northbound/southbound platform (e.g. A45 -> A45N). Caches stops.txt in data/.
"""

import io
import sys
import urllib.request
import zipfile
from pathlib import Path

URL = "https://rrgtfsfeeds.s3.amazonaws.com/gtfs_supplemented.zip"
CACHE = Path(__file__).resolve().parent.parent / "data" / "stops.txt"


def load_stops() -> str:
    if CACHE.exists():
        return CACHE.read_text(encoding="utf-8")
    data = urllib.request.urlopen(URL, timeout=90).read()
    stops = zipfile.ZipFile(io.BytesIO(data)).read("stops.txt").decode("utf-8")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(stops, encoding="utf-8")
    return stops


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python scripts/find_station.py "station name"')
        return
    query = " ".join(sys.argv[1:]).lower()
    lines = load_stops().splitlines()
    print(lines[0])
    for line in lines[1:]:
        cols = line.split(",")
        if len(cols) >= 5 and cols[4] == "1" and query in line.lower():
            print(line)


if __name__ == "__main__":
    main()
