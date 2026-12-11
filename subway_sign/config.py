"""Load and save settings.json, the single config both services share."""

import json
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "settings.json"


def load_settings(path=DEFAULT_PATH) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_settings(settings: dict, path=DEFAULT_PATH) -> None:
    """Write atomically so the display service never reads a half-written file."""
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)
    tmp.replace(path)
