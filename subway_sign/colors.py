"""MTA trunk-line colors for the route bullets, plus a few UI colors."""

from .display import graphics

# Official MTA route_color hex, grouped by trunk line.
ROUTE_HEX = {
    "A": "0039A6", "C": "0039A6", "E": "0039A6",
    "B": "FF6319", "D": "FF6319", "F": "FF6319", "M": "FF6319",
    "G": "6CBE45",
    "J": "996633", "Z": "996633",
    "L": "A7A9AC",
    "N": "FCCC0A", "Q": "FCCC0A", "R": "FCCC0A", "W": "FCCC0A",
    "1": "EE352E", "2": "EE352E", "3": "EE352E",
    "4": "00933C", "5": "00933C", "6": "00933C",
    "7": "B933AD",
    "S": "808183",
}

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
AMBER = (255, 176, 0)  # minutes column
DIM = (110, 110, 110)  # unassigned (no-crew) trips

# Yellow bullets read better with black text.
_DARK_TEXT_HEX = {"FCCC0A"}


def _base(route: str) -> str:
    return route.rstrip("X")  # "6X" express -> "6"


def _hex_to_rgb(h: str):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def route_rgb(route: str):
    return _hex_to_rgb(ROUTE_HEX.get(_base(route), "808183"))


def text_rgb_for(route: str):
    return BLACK if ROUTE_HEX.get(_base(route)) in _DARK_TEXT_HEX else WHITE


def is_express(route: str) -> bool:
    return route.endswith("X")


def to_color(rgb):
    return graphics.Color(*rgb)
