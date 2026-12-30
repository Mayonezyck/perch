"""Local habitat rules. A missing map is distinct from a search with no matches."""

from functools import lru_cache
import gzip
import math
from urllib.parse import urlencode

from src import BUNDLED_DATA
from src.services.places import ROCHESTER

RADIUS_KM = 30
NAMES = {
    "yard": "Backyard",
    "pond": "Pond",
    "woods": "Woodland",
    "shore": "Shoreline",
    "field": "Open country",
    "sea": "Open ocean",
}
EVIDENCE = {
    "yard": "Homes or a settlement",
    "pond": "Ponds, lakes or reservoirs",
    "woods": "Wood or forest",
    "shore": "Beaches or coastline",
    "field": "Grassland, scrub, heath or farm fields",
    "sea": "Beyond the coast",
}


# The query returns five small counts, never individual homes or geometries.
def url(place):
    r = f"(around:{RADIUS_KM * 1000},{place.lat},{place.lon})"
    groups = [
        [
            'way["landuse"="residential"]',
            'relation["landuse"="residential"]',
            'node["place"~"^(town|city|village|suburb|hamlet|neighbourhood)$"]',
        ],
        [
            'nwr["water"~"^(pond|lake|reservoir|oxbow|lagoon)$"]',
            'way["natural"="water"][!"water"][!"waterway"]',
            'way["landuse"="reservoir"]',
        ],
        ['nwr["natural"="wood"]', 'nwr["landuse"="forest"]'],
        ['nwr["natural"~"^(coastline|beach)$"]'],
        ['nwr["natural"~"^(grassland|scrub|heath|tundra|desert)$"]', 'nwr["landuse"~"^(meadow|farmland)$"]'],
    ]
    query = "[out:json][timeout:14];" + "".join(
        "(" + "".join(selector + r + ";" for selector in group) + ");out count;" for group in groups
    )
    return "https://overpass-api.de/api/interpreter?" + urlencode({"data": query})


def survey(place, fetch):
    data = fetch(url(place))
    rows = data["elements"]
    if data.get("remark") or len(rows) != 5 or any(row.get("type") != "count" for row in rows):
        raise ValueError("Incomplete map response")
    return {key: int(row["tags"]["total"]) for key, row in zip((k for k in NAMES if k != "sea"), rows)}


@lru_cache(maxsize=1)
def land():
    with gzip.open(BUNDLED_DATA / "land.bits.gz", "rb") as f:
        return f.read()


@lru_cache(maxsize=32)
def offshore(lat, lon):
    """Conservative ocean check against a 0.05° Natural Earth land grid.
    Land pixels intersecting the 30 km circle disqualify open ocean."""
    mask = land()
    x0, y0 = (lon + 180) * 20, (90 - lat) * 20
    for y in range(max(0, int(y0) - 6), min(3600, int(y0) + 7)):
        dy = max(0, abs(y + 0.5 - y0) - 0.5) * 111.195 / 20
        if dy > RADIUS_KM:
            continue
        scale = math.cos(math.radians(min(89.999, abs(lat) + 0.3))) * 111.195 / 20
        reach = min(3600, math.sqrt(RADIUS_KM**2 - dy**2) / scale)
        for x in range(math.floor(x0 - reach), math.floor(x0 + reach) + 1):
            col = x % 7200
            if mask[y * 900 + col // 8] & (128 >> (col % 8)):
                return False
    return True


def options(place, counts):
    # Mapped islands override the lower-resolution land mask.
    if counts is not None:
        usable = [key for key in NAMES if key != "sea" and counts.get(key, 0) > 0]
        if usable:
            return usable
    if offshore(place.lat, place.lon):
        return ["sea"]
    # If Overpass is down, the atlas still verifies a named city for a city watch.
    if counts is None and place.id > 0 and not place.grid:
        return ["yard"]
    return []


def local_snapshot(place):
    if place.id == ROCHESTER and not place.grid:
        from src.common import read

        return read(BUNDLED_DATA / "rochester-map.json")
    return None
