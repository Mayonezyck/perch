"""Only ship game modules and bundled resources, never player data or build files."""

from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "src/__init__.py",
    "src/__main__.py",
    "src/common.py",
    "src/rendering/__init__.py",
    "src/rendering/art.py",
    "src/rendering/atmosphere.py",
    "src/rendering/plumage.py",
    "src/rendering/regional_art.py",
    "src/rendering/scenes.py",
    "src/services/__init__.py",
    "src/services/client.py",
    "src/services/places.py",
    "src/services/server.py",
    "src/services/weather.py",
    "src/simulation/__init__.py",
    "src/simulation/birds.py",
    "src/simulation/encounters.py",
    "src/simulation/habitats.py",
    "src/ui/__init__.py",
    "src/ui/hitarea.py",
    "src/ui/perch.py",
    "assets/icon.png",
    "assets/style.css",
    "data/cities.tsv.gz",
    "data/land.bits.gz",
    "data/regional.txt",
    "data/rochester-map.json",
    "data/rochester.json",
)


def copy_game(target, location_module):
    for name in (*FILES, f"src/services/{location_module}.py"):
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, path)
        path.chmod(0o644)
