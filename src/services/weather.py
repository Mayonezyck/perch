"""Weather at the current watch. No widget, storage or location permissions here."""

import math

REFRESH = 15 * 60
MAX_AGE = 2 * 60 * 60
FIELDS = (
    "temperature_2m,wind_speed_10m,wind_direction_10m,wind_gusts_10m,"
    "precipitation,rain,showers,snowfall,weather_code,cloud_cover"
)


def fetch(city, get_json, now):
    # Prefer the closest model cell, including water cells for marine watches.
    raw = get_json(
        "https://api.open-meteo.com/v1/forecast?"
        f"latitude={city.lat}&longitude={city.lon}&current={FIELDS}"
        "&daily=sunrise,sunset&timezone=auto&forecast_days=2&timeformat=unixtime&cell_selection=nearest"
    )
    v = raw["current"]

    def number(key, low=0, high=1000):
        value = float(v[key])
        if not low <= value <= high:
            raise ValueError(key)
        return value

    stamp = int(v["time"])
    interval = int(number("interval", 1, 3600))
    # Do not replace a usable local reading with a stale upstream response.
    if not -120 <= now - stamp <= max(1800, interval + 120):
        raise ValueError("Weather time out of range")
    sun = []
    daily = raw.get("daily") or {}
    for rise, fall in zip(daily.get("sunrise", []), daily.get("sunset", [])):
        if rise and fall and 0 < int(fall) - int(rise) < 86400 and abs(int(rise) - now) < 3 * 86400:
            sun.append([int(rise), int(fall)])
    return dict(
        c=round(number("temperature_2m", -110, 80), 1),
        wind=number("wind_speed_10m"),
        direction=number("wind_direction_10m", 0, 360) if v.get("wind_direction_10m") is not None else None,
        gust=number("wind_gusts_10m") if v.get("wind_gusts_10m") is not None else None,
        # Keep the original API's rain field as total liquid-equivalent mm per 15 min.
        rain=number("precipitation") * REFRESH / interval,
        liquid=(number("rain") + number("showers")) * REFRESH / interval,
        snow=number("snowfall") * REFRESH / interval,
        clouds=int(number("cloud_cover", 0, 100)),
        code=int(number("weather_code", 0, 99)),
        time=stamp,
        sun=sun,
    )


def kind(w):
    """Resolve overlapping WMO codes and precipitation fields once for UI and scene."""
    code = w["code"]
    if code >= 95:
        return "Storm"
    if code in (56, 57, 66, 67):
        return "Freezing rain"
    snow = code in (71, 73, 75, 77, 85, 86) or w.get("snow", 0) > 0
    if snow:
        return "Rain & snow" if w.get("liquid", 0) > 0 else "Snow"
    if 51 <= code <= 55:
        return "Drizzle"
    if code in (61, 63, 65, 80, 81, 82) or w["rain"] > 0 or w.get("liquid", 0) > 0:
        return "Rain"
    if code in (45, 48):
        return "Fog"
    return {0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast"}.get(code, "Cloudy")


def daylight(now, sun):
    rise, fall = sun
    if not rise or now < rise - 1500 or now >= fall + 1500:
        return "night"
    if now < rise + 2100:
        return "dawn"
    if now >= fall - 2100:
        return "dusk"
    return "day"


def sky(w, now, sun):
    light = daylight(now, sun)
    if not w:
        return dict(light=light)
    name = kind(w)
    effect = {
        "Storm": "storm",
        "Rain": "rain",
        "Freezing rain": "rain",
        "Drizzle": "rain",
        "Snow": "snow",
        "Rain & snow": "mix",
        "Fog": "fog",
    }.get(name, "dry")
    strength = max(w["rain"], w.get("snow", 0))
    level = (
        3
        if strength >= 1 or w["code"] in (65, 67, 75, 82, 86, 95, 96, 99)
        else (2 if strength >= 0.25 or w["code"] in (63, 73, 81) else 1)
    )
    # Wind direction describes where it comes from. The screen's right edge is east.
    breeze = max(w["wind"], (w.get("gust") or 0) * 0.60)
    bearing = w.get("direction")
    drift = -round(3 * math.sin(math.radians(bearing)) * min(1, breeze / 32)) if bearing is not None else 0
    return dict(
        light=light,
        effect=effect,
        level=level,
        drift=drift,
        wind=2 if breeze >= 35 else int(breeze >= 18),
        cover=round(w.get("clouds", 0) * 3 / 100),
    )


def severe(w):
    return bool(w and (w["code"] >= 95 or w["wind"] >= 60 or (w.get("gust") or 0) >= 85))


def needs_cover(w):
    return bool(
        w
        and (
            w["wind"] >= 28
            or (w.get("gust") or 0) >= 45
            or kind(w) in ("Rain", "Drizzle", "Freezing rain", "Storm", "Snow", "Rain & snow")
        )
    )
