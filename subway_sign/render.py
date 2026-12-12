"""Draw arrival-board frames onto a 128x32 matrix canvas.

Modes: compact (3 rows), large (2 rows), clock. The canvas type and graphics
calls are whatever display.py loaded, so this runs unchanged on the Pi.
"""

from datetime import datetime

from . import colors
from .display import HEIGHT, WIDTH, graphics
from .fonts import bullet_glyph
from .fonts import load as load_font

TRUNC = ".."  # ellipsis glyph isn't in these BDF fonts

# Disc radius is r + EDGE_EPS (threshold (r + EDGE_EPS)**2). 0.5 == diameter/2,
# which matches the smooth pixel-circle generators (fuller ~5px caps on the 15px
# disc); 0.0 gives a pointed 1px cap. Bump it up for a boxier edge.
EDGE_EPS = 0.5


def _text_width(font, text: str) -> int:
    return sum(font.CharacterWidth(ord(ch)) for ch in text)


def _baseline(font, y_center: int) -> int:
    # DrawText's y is the baseline; nudge so the glyph sits centered on y_center.
    return y_center + font.baseline // 2


def _fill_disc(canvas, cx, cy, r, rgb):
    """Filled disc, diameter 2r+1, centered on pixel (cx, cy). A pixel is in if
    its center is within radius r + EDGE_EPS of the center (see the constant)."""
    red, green, blue = rgb
    rr = (r + EDGE_EPS) ** 2
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= rr:
                canvas.SetPixel(cx + dx, cy + dy, red, green, blue)


def _fill_diamond(canvas, cx, cy, r, rgb):
    red, green, blue = rgb
    for dy in range(-r, r + 1):
        span = r - abs(dy)
        for dx in range(-span, span + 1):
            canvas.SetPixel(cx + dx, cy + dy, red, green, blue)


def _truncate(font, text: str, max_px: int) -> str:
    if _text_width(font, text) <= max_px:
        return text
    while text and _text_width(font, text + TRUNC) > max_px:
        text = text[:-1]
    return (text + TRUNC) if text else ""


def _draw_centered(canvas, font, text, y_center, rgb=colors.WHITE):
    x = (WIDTH - _text_width(font, text)) // 2
    graphics.DrawText(canvas, font, x, _baseline(font, y_center),
                      colors.to_color(rgb), text)


def draw_bullet(canvas, cx, cy, radius, route, glyph_name):
    """Filled circle (diamond for express) in the route color with the label.

    The disc is a plain symmetric disc at integer (cx, cy). The label is drawn
    pixel-by-pixel from its (even->odd merged) ink, centered on the same point,
    so every bullet is the identical circle with the glyph dead center.
    """
    rgb = colors.route_rgb(route)
    if colors.is_express(route):
        _fill_diamond(canvas, cx, cy, radius, rgb)
    else:
        _fill_disc(canvas, cx, cy, radius, rgb)

    red, green, blue = colors.text_rgb_for(route)
    for dx, dy in bullet_glyph(glyph_name, route.rstrip("X")[0]):
        canvas.SetPixel(cx + dx, cy + dy, red, green, blue)


def _draw_row(canvas, arrival, y_center, bullet_r, text_font, glyph_name, mins_font):
    bx = bullet_r + 1
    draw_bullet(canvas, bx, y_center, bullet_r, arrival.route, glyph_name)

    label = "now" if arrival.minutes <= 0 else str(arrival.minutes)
    min_x = WIDTH - _text_width(mins_font, label)
    graphics.DrawText(canvas, mins_font, min_x, _baseline(mins_font, y_center),
                      colors.to_color(colors.AMBER), label)

    dest_x = bx + bullet_r + 2
    avail = min_x - 2 - dest_x
    dest = _truncate(text_font, arrival.headsign, avail)
    dest_rgb = colors.WHITE if arrival.assigned else colors.DIM
    graphics.DrawText(canvas, text_font, dest_x, _baseline(text_font, y_center),
                      colors.to_color(dest_rgb), dest)


def draw_compact(canvas, arrivals):
    canvas.Clear()
    if not arrivals:
        _draw_centered(canvas, load_font("5x7"), "No trains", HEIGHT // 2, colors.DIM)
        return
    text_font = load_font("5x7")
    for arrival, y in zip(arrivals[:3], (5, 16, 27)):
        _draw_row(canvas, arrival, y, 4, text_font, "4x6", text_font)


def draw_large(canvas, arrivals):
    canvas.Clear()
    if not arrivals:
        _draw_centered(canvas, load_font("7x13"), "No trains", HEIGHT // 2, colors.DIM)
        return
    font = load_font("7x13")
    for arrival, y in zip(arrivals[:2], (8, 24)):
        _draw_row(canvas, arrival, y, 7, font, "7x13", font)


def draw_clock(canvas, now=None):
    canvas.Clear()
    now = now or datetime.now()
    hhmm = now.strftime("%I:%M").lstrip("0")
    _draw_centered(canvas, load_font("10x20"), hhmm, HEIGHT // 2 - 1)
    _draw_centered(canvas, load_font("4x6"), now.strftime("%p"), HEIGHT - 4, colors.AMBER)


def draw(canvas, mode, arrivals, now=None):
    if mode == "large":
        draw_large(canvas, arrivals)
    elif mode == "clock":
        draw_clock(canvas, now)
    else:
        draw_compact(canvas, arrivals)
