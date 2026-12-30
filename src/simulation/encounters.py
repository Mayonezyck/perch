"""Daylight, species weights and real-time station updates."""

from datetime import datetime, timedelta, timezone
import math, random, secrets

from src.services import weather as meteo
from src.simulation.birds import BIRDS


def solar(city, day, wx=None):
    # Use local weather-provider events first. Approximate solar transit offline.
    for rise, fall in (wx or {}).get("sun", []):
        if rise and fall and datetime.fromtimestamp(rise, city.tz).date() == day:
            return rise, fall
    n = day.timetuple().tm_yday
    b = math.radians(360 * (n - 81) / 364)
    eq = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
    dec = math.radians(23.44 * math.sin(2 * math.pi * (n - 81) / 365))
    lat = math.radians(city.lat)
    cosh = (math.sin(math.radians(-0.833)) - math.sin(lat) * math.sin(dec)) / (math.cos(lat) * math.cos(dec))
    midnight = datetime(day.year, day.month, day.day, tzinfo=city.tz)
    if cosh >= 1:
        return (0, 0)
    if cosh <= -1:
        return midnight.timestamp() - 3600, (midnight + timedelta(days=1)).timestamp() + 3600
    noon = midnight.replace(tzinfo=timezone.utc).timestamp() + 60 * (720 - 4 * city.lon - eq)
    while noon < midnight.timestamp():
        noon += 86400
    while noon >= midnight.timestamp() + 86400:
        noon -= 86400
    half = 240 * math.degrees(math.acos(cosh))
    return round(noon - half), round(noon + half)


def activity(now, sun, wx, covered=False):
    rise, fall = sun
    if not rise or now < rise - 900 or now >= fall + 600:
        return 0
    morning = math.exp(-(((now - rise - 2700) / 5200) ** 2))
    dusk = math.exp(-(((fall - now - 1800) / 3800) ** 2))
    fade = min(1, (now - rise + 900) / 1600, (fall + 600 - now) / 1500)
    rate = (0.69 + 0.75 * morning + 0.38 * dusk) * max(0.06, fade)
    if wx:
        if meteo.severe(wx):
            # In a storm only occasional birds already nearby move under cover.
            return rate * 0.15 if covered else 0
        exposure = max(wx["wind"], 0.6 * (wx.get("gust") or 0))
        penalty = 0.048 * max(0, exposure - 12) + 0.88 * wx["rain"]
        if covered:
            penalty = min(1.65, penalty * 0.42)
        rate *= math.exp(-penalty) * (1.12 if covered else 1)
        if wx["code"] in (45, 48):
            rate *= 0.72
        rate *= max(0.5, min(1.18, 1 + 0.009 * (10 - wx["c"])))
    return rate


def weights(pool, food, wx, late):
    result = {}
    for key, reported in pool.items():
        bird = BIRDS.get(key)
        if not bird:
            continue
        # Reports are effort-biased. Compress the highest counts and discount isolated records.
        w = (reported**0.66) * bird.rate * min(1, reported / 4)
        if food in bird.diet:
            w *= 1.22
        if wx and wx["c"] < 3 and "t" in bird.diet:
            w *= 1.09
        if wx and wx["wind"] > 20 and bird.size < 42:
            w *= 0.76
        if late:
            w *= 2.1 if bird.look in ("cardinal", "robin", "euro", "black") else 0.53
        result[key] = w
    return result


def evolve(
    state,
    now,
    pool,
    sun,
    wx,
    offer=None,
    rng=random,
    practice=False,
    habitat="yard",
    nocturnal=False,
    covered=False,
):
    """A station owns its next arrival time. Fast polling and reconnects never reroll it."""
    first = not state
    yard = habitat == "yard"
    speed = activity(now, (now - 14000, now + 12000) if nocturnal else sun, wx, covered)
    if nocturnal:
        speed *= 0.21
    if not yard and offer is not None:
        raise ValueError("No feeder outside the backyard")
    if not state or now < state.get("last", 0) - 20:
        state = dict(
            food="s" if yard else "-",
            portions=24 if yard else 0,
            filled=now,
            quiet=0,
            next=now,
            visit=None,
            last=now,
        )
    if offer is not None:
        state.update(
            food=offer,
            portions=0 if offer == "-" else 24,
            filled=now,
            quiet=now + 90,
            next=now + 90 + rng.expovariate(1 / 50),
            visit=None,
        )
    if state["food"] != "-" and (now - state["filled"] >= 86400 or state["portions"] <= 0):
        state.update(food="-", portions=0)
    state["last"] = now
    if state["visit"] and (state["visit"]["until"] <= now or not speed or state["visit"]["key"] not in pool):
        state["visit"] = None
    if state["visit"] or state["quiet"] > now or not pool or not speed:
        return state
    if now < state["next"]:
        return state
    food = state["food"]
    # Schedule checks at an exponential interval. Thin the process with current conditions.
    state["next"] = now + 15 + rng.expovariate(55**-1)
    prob = min(0.93, speed * 0.54) * (0.25 if yard and food == "-" and not covered else 1)
    if rng.random() >= prob and not (practice and first):
        return state
    chances = weights(pool, food, wx, now > sun[1] - 1800 or now < sun[0] + 900)
    if not chances:
        return state
    key = rng.choices(list(chances), list(chances.values()))[0]
    traits = BIRDS[key]
    feed = yard and food in traits.diet
    seconds = max(7, round(traits.seconds * rng.uniform(0.65, 1.48) * (1 if feed or not yard else 0.58)))
    if practice and first:
        seconds = 45
    visit = dict(
        id=secrets.token_hex(9),
        key=key,
        name=traits.name,
        started=now,
        until=now + seconds,
        feeding=feed,
        food=food,
        records=pool[key],
    )
    if feed:
        state["portions"] -= 1
    state.update(visit=visit, next=now + seconds + 25 + rng.expovariate(1 / 65))
    return state
