"""Matrix + graphics abstraction.

Loads RGBMatrixEmulator on a laptop and rpi-rgb-led-matrix on the Pi, so every
other module is identical on both. EMULATED says which one is active.
"""

try:
    from rgbmatrix import RGBMatrix, RGBMatrixOptions, graphics  # real hardware

    EMULATED = False
except ImportError:
    from RGBMatrixEmulator import RGBMatrix, RGBMatrixOptions, graphics

    EMULATED = True

PANEL_ROWS = 32
PANEL_COLS = 64
CHAIN = 2
WIDTH = PANEL_COLS * CHAIN  # 128
HEIGHT = PANEL_ROWS  # 32


def make_matrix(brightness: int = 60):
    options = RGBMatrixOptions()
    options.rows = PANEL_ROWS
    options.cols = PANEL_COLS
    options.chain_length = CHAIN
    options.parallel = 1
    options.brightness = brightness
    if not EMULATED:
        # Pi-only tuning from the scope: flicker-free Bonnet mode (needs the
        # GPIO 4->18 solder jumper), gentler GPIO timing for the Zero 2 W.
        options.hardware_mapping = "adafruit-hat-pwm"
        options.gpio_slowdown = 4
        options.drop_privileges = False
    return RGBMatrix(options=options)
