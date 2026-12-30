from pathlib import Path
import os, sys, json, tempfile

if sys.platform == "win32":
    _default = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / "Perch"
else:
    _default = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "perch-widget"
DATA = Path(os.environ.get("PERCH_DATA") or _default)


def read(path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf8"))
    except (ValueError, OSError):
        return default


def save(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False) as out:
        json.dump(data, out, ensure_ascii=False)
    os.replace(out.name, path)


SHELTER_GOAL = 10


def life_count(journal):
    from src.simulation.birds import BIRDS

    return len({r["key"] for r in journal if r.get("mode") in ("manual", "follow") and r.get("key") in BIRDS})
