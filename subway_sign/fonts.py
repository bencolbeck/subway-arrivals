"""Load the vendored BDF fonts and prepare glyph pixels for route bullets.

For bullets we make even-width glyphs odd (so they center exactly on a plain
odd-diameter disc) by replacing the two center columns with a single column
equal to their union. Everything else keeps using graphics.DrawText.
"""

from collections import namedtuple
from functools import lru_cache
from pathlib import Path

from .display import graphics

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"

_REF_CHAR = "A"  # a full-height cap; its ink rows set every bullet's baseline
_Glyph = namedtuple("_Glyph", "xoff yoff bbw bbh pixels")


@lru_cache(maxsize=None)
def load(name: str):
    font = graphics.Font()
    font.LoadFont(str(FONT_DIR / f"{name}.bdf"))
    return font


@lru_cache(maxsize=None)
def _glyphs(name: str) -> dict:
    """codepoint -> _Glyph with the full ink bitmap, parsed from the BDF."""
    glyphs = {}
    codepoint = bbw = bbh = xoff = yoff = None
    rows: list[str] = []
    reading = False
    with open(FONT_DIR / f"{name}.bdf", "r", encoding="latin-1") as f:
        for raw in f:
            line = raw.strip()
            if line.startswith("ENCODING"):
                codepoint = int(line.split()[-1])
            elif line.startswith("BBX"):
                _, bbw, bbh, xoff, yoff = line.split()[:5]
                bbw, bbh, xoff, yoff = int(bbw), int(bbh), int(xoff), int(yoff)
            elif line == "BITMAP":
                reading, rows = True, []
            elif line == "ENDCHAR":
                reading = False
                nbytes = max((bbw + 7) // 8, 1)
                pixels = {
                    (c, r)
                    for r, hexrow in enumerate(rows)
                    for c in range(bbw)
                    if (int(hexrow, 16) >> (nbytes * 8 - 1 - c)) & 1
                }
                if pixels and codepoint is not None:
                    glyphs[codepoint] = _Glyph(xoff, yoff, bbw, bbh, frozenset(pixels))
                codepoint = None
            elif reading:
                rows.append(line)
    return glyphs


def _oddify(pixels: frozenset) -> set:
    """Make an even-width ink box odd: replace the two center columns with a
    single column equal to their union. Odd-width glyphs pass through."""
    cols = [c for c, _ in pixels]
    cmin, cmax = min(cols), max(cols)
    if (cmax - cmin + 1) % 2:
        return set(pixels)
    cl = cmin + (cmax - cmin) // 2  # left of the two center columns
    merged = set()
    for c, r in pixels:
        if c <= cl:
            merged.add((c, r))       # left side, incl. the surviving center col
        elif c == cl + 1:
            merged.add((cl, r))      # right-center folds onto the left-center
        else:
            merged.add((c - 1, r))   # close the gap left behind
    return merged


@lru_cache(maxsize=None)
def _cap_row(name: str) -> float:
    """Cap vertical center of the reference glyph, as rows below the baseline."""
    g = _glyphs(name)[ord(_REF_CHAR)]
    rows = [r for _, r in g.pixels]
    return (min(rows) + max(rows)) / 2 - g.yoff - g.bbh


@lru_cache(maxsize=None)
def bullet_glyph(name: str, ch: str):
    """Ink pixels of ch as (dx, dy) offsets from the bullet center.

    dx is from the horizontal ink center, dy from the font's cap center, so every
    glyph -- including the odd-width 1 -- sits symmetrically on a plain
    odd-diameter disc.
    """
    g = _glyphs(name)[ord(ch)]
    pixels = _oddify(g.pixels)
    cols = [c for c, _ in pixels]
    cxc = (min(cols) + max(cols)) // 2  # integer: width is now odd
    base = -g.yoff - g.bbh
    cap = _cap_row(name)
    return tuple((c - cxc, round(r + base - cap)) for c, r in pixels)
