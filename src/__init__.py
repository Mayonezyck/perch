"""Read-only resources shared by the source checkout and desktop builds."""

from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
ASSETS = _ROOT / "assets"
BUNDLED_DATA = _ROOT / "data"
