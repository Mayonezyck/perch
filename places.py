"""GeoNames cities15000, packed locally. The network never sees a GPS fix."""

import gzip
import math
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
ROCHESTER = 5134086


def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if c.isalnum())


class City(NamedTuple):
    id: int
    name: str
    ascii: str
    country: str
    admin: str
    lat: float
    lon: float
    pop: int
    zone: str
    grid: tuple | None = None

    @property
    def label(self):
        if self.id < 0:
            return self.name
        return self.name + ", " + (self.admin if self.country == "US" else self.country)

    @property
    def tz(self):
        return ZoneInfo(self.zone)


@lru_cache(1)
def cities():
    db = {}
    with gzip.open(ROOT / "cities.tsv.gz", "rt", encoding="utf8") as f:
        for row in f:
            i, n, a, c, r, x, y, p, z = row.rstrip("\n").split("\t")
            db[int(i)] = City(int(i), n, a, c, r, float(x), float(y), int(p), z)
    return db


@lru_cache(1)
def index():
    return [
        (c, normalize(c.label), normalize(c.ascii + c.country), normalize(c.ascii + c.admin))
        for c in cities().values()
    ]


def search(text, limit=5):
    if text.count(",") == 1:
        try:
            lat, lon = map(float, text.split(","))
            return [from_fix(lat, lon)]
        except ValueError:
            pass
    q = normalize(text)
    if not q:
        return []
    q = {
        "nyc": "newyorkcityny",
        "newyorkny": "newyorkcityny",
        "londonuk": "londongb",
        "sanfran": "sanfrancisco",
        "rochesternyusa": "rochesterny",
    }.get(q, q)
    matches = []
    for c, *labels in index():
        if any(v.startswith(q) for v in labels):
            matches.append((q not in (normalize(c.name), normalize(c.ascii), *labels), -c.pop, c))
            if len(matches) > 100:
                break
    return [v[2] for v in sorted(matches)[:limit]]


def distance(lat, lon, c):
    a = (
        math.sin(math.radians(c.lat - lat) / 2) ** 2
        + math.cos(math.radians(lat))
        * math.cos(math.radians(c.lat))
        * math.sin(math.radians(c.lon - lon) / 2) ** 2
    )
    return 12742 * math.asin(math.sqrt(min(1, a)))


def nearby(lat, lon, previous=None):
    ranked = [
        (distance(lat, lon, c) - min(10, max(0, math.log10(max(1, c.pop)) - 4.25) * 5), c)
        for c in cities().values()
        if abs(lat - c.lat) < 0.28 and distance(lat, lon, c) <= 30
    ]
    if not ranked:
        return None
    best, city = min(ranked)
    if previous and previous.id > 0:
        old = cities()[previous.id]
        if distance(lat, lon, old) < min(best + 8, 18):
            return old
    return city


def from_fix(lat, lon, previous=None):
    """Discard the device coordinates immediately. Keep a coarse cell for habitat queries."""
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Invalid coordinate")
    x = round(lat * 20)
    y = (round(lon * 20) + 3600) % 7200 - 3600
    if previous and previous.grid and distance(lat, lon, previous) < 4:
        return previous
    return grid_place(x, y)


@lru_cache(32)
def grid_place(x, y):
    if type(x) is not int or type(y) is not int or not -1800 <= x <= 1800 or not -3600 <= y < 3600:
        raise ValueError("Invalid map cell")
    lat, lon = x / 20, y / 20
    town = nearby(lat, lon)
    if town:
        return town._replace(lat=lat, lon=lon, grid=(x, y))
    # A stable negative ID keeps an uninhabited location separate from all cities.
    identifier = -1 - ((x + 1800) * 7200 + (y + 3600))
    name = f"{abs(lat):g}°{'S' if lat < 0 else 'N'}  {abs(lon):g}°{'W' if lon < 0 else 'E'}"
    zone = f"Etc/GMT{-round(lon / 15):+d}"
    return City(identifier, name, name, "", "", lat, lon, 0, zone, (x, y))


def lookup(identifier):
    if type(identifier) is not int:
        raise ValueError("Invalid station")
    if identifier in cities():
        return cities()[identifier]
    if identifier < 0:
        i, j = divmod(-1 - identifier, 7200)
        cell = grid_place(i - 1800, j - 3600)
        if cell.id == identifier:
            return cell
    raise ValueError("Unknown location")


def station(identifier, grid=None):
    if grid is None:
        return lookup(identifier)
    if not isinstance(grid, (tuple, list)) or len(grid) != 2 or any(type(v) is not int for v in grid):
        raise ValueError()
    area = grid_place(*grid)
    if area.id != identifier:
        raise ValueError()
    return area


def cache_key(city):
    return str(city.id) if not city.grid else f"cell_{city.grid[0]}_{city.grid[1]}"
