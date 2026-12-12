#!/usr/bin/env python
"""Render the arrival board on RGBMatrixEmulator (browser at localhost:8888).

    python scripts/preview.py                 # live data, mode from settings.json
    python scripts/preview.py --mode large    # force a layout
    python scripts/preview.py --demo          # canned data, no network
    python scripts/preview.py --frames 5      # render N frames then exit (testing)
"""

import argparse
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from subway_sign import render
from subway_sign.config import load_settings
from subway_sign.display import make_matrix
from subway_sign.feed import Arrival, get_arrivals
from subway_sign.stations import load_stations


def demo_arrivals():
    now = datetime.now()

    def mk(route, dest, mins, assigned=True):
        return Arrival(route, dest, now + timedelta(minutes=mins), mins, assigned)

    return [
        mk("C", "168 St", 1),
        mk("A", "Inwood-207 St", 6),
        mk("C", "Euclid Av", 12, assigned=False),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", help="compact | large | clock (default: settings.json)")
    ap.add_argument("--demo", action="store_true", help="canned data, no network")
    ap.add_argument("--frames", type=int, default=0, help="render N frames then exit")
    args = ap.parse_args()

    settings = load_settings()
    mode = args.mode or settings.get("mode", "compact")
    matrix = make_matrix(settings.get("brightness", 60))
    canvas = matrix.CreateFrameCanvas()

    station = load_stations()[settings["station"]]
    platform = station["platforms"][settings["direction"]]
    routes = settings["lines"]
    refresh = settings.get("feed_refresh_seconds", 30)
    limit = settings.get("max_trains", 3)

    arrivals = demo_arrivals() if args.demo else []
    last_fetch = 0.0
    count = 0
    while True:
        if not args.demo and (time.time() - last_fetch) >= refresh:
            try:
                arrivals = get_arrivals(platform, routes, limit=limit)
            except Exception as exc:  # keep the board up on a fetch hiccup
                print("fetch error:", exc)
            last_fetch = time.time()

        render.draw(canvas, mode, arrivals)
        canvas = matrix.SwapOnVSync(canvas)

        count += 1
        if args.frames and count >= args.frames:
            break
        time.sleep(1)


if __name__ == "__main__":
    main()
