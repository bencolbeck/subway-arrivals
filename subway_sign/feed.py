"""Read the next trains for a platform from the MTA GTFS-realtime feeds.

Thin wrapper over nyct-gtfs. Returns plain Arrival records so the renderer and
the CLI never touch protobuf details.
"""

from dataclasses import dataclass
from datetime import datetime

from nyct_gtfs import NYCTFeed


@dataclass
class Arrival:
    route: str
    headsign: str
    arrival: datetime
    minutes: int
    assigned: bool  # False = no crew assigned yet; these can vanish (show dimmer)


def _minutes_until(arrival: datetime, reference: datetime) -> int:
    # Guard against the library mixing tz-aware and naive datetimes.
    if (arrival.tzinfo is None) != (reference.tzinfo is None):
        reference = datetime.now(arrival.tzinfo)
    return int((arrival - reference).total_seconds() // 60)


def _reference_now(feed, sample: datetime) -> datetime:
    # Prefer the feed's own header timestamp over the Pi's clock, which has no
    # battery backup and drifts. Fall back to wall-clock on a laptop.
    ts = getattr(feed, "last_generated", None)
    return ts if ts is not None else datetime.now(sample.tzinfo)


def get_arrivals(platform_id: str, routes: list[str], feed=None, limit=None):
    """Upcoming Arrivals at `platform_id`, soonest first.

    `routes` selects both the nyct-gtfs feed group and the line filter. Pass an
    existing `feed` to reuse a download; otherwise one is fetched now.
    """
    if feed is None:
        feed = NYCTFeed(routes[0])

    trains = feed.filter_trips(line_id=routes, headed_for_stop_id=[platform_id])
    arrivals: list[Arrival] = []
    for train in trains:
        stop = next(
            (s for s in train.stop_time_updates if s.stop_id == platform_id), None
        )
        if stop is None or stop.arrival is None:
            continue
        minutes = _minutes_until(stop.arrival, _reference_now(feed, stop.arrival))
        if minutes < 0:
            continue
        arrivals.append(
            Arrival(
                route=train.route_id,
                headsign=train.headsign_text,
                arrival=stop.arrival,
                minutes=minutes,
                assigned=getattr(train, "underway", True),
            )
        )

    arrivals.sort(key=lambda a: a.minutes)
    return arrivals if limit is None else arrivals[:limit]
