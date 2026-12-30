#!/usr/bin/python3
"""Perch's encounter service. No desktop dependencies. One POST samples a real-time station."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse, json, math, random, re, secrets, threading
from urllib.request import Request, urlopen
from birds import ALIASES, BIRDS, FOODS, NOCTURNAL, HABITAT_BIRDS
import habitats, weather as meteo
from common import DATA, read, save, life_count, SHELTER_GOAL
from places import station, cache_key, ROCHESTER, ROOT

EXAMPLE = read(ROOT / "rochester.json")
LOCKS = [threading.Lock() for i in range(43)]
NETWORK = ThreadPoolExecutor(4)
RETRY = {}
PORT = 48731


def get_json(url):
    req = Request(
        url, headers={"User-Agent": "Perch/1.0 (desktop feeder simulation)", "Accept": "application/json"}
    )
    with urlopen(req, timeout=9) as res:
        return json.load(res)


def observations(city, month):
    url = (
        "https://api.inaturalist.org/v1/observations/species_counts?taxon_id=3"
        f"&lat={city.lat}&lng={city.lon}&radius={habitats.RADIUS_KM}&month={month}&quality_grade=research&per_page=200"
    )
    rows = get_json(url)["results"]
    found = {}
    for row in rows:
        taxon = row["taxon"]
        key = ALIASES.get(taxon["name"], taxon["name"])
        if key in BIRDS and taxon["rank"] == "species" and row["count"] > 0:
            found[key] = found.get(key, 0) + int(row["count"])
    return found


def cached(path, ttl, now, loader, fallback, max_age=None):
    with LOCKS[hash(path) % 20]:
        entry = read(path)
        if entry and 0 <= now - entry["stamp"] < ttl:
            return entry["data"], "current"
        if now >= RETRY.get(path, 0):
            try:
                value = loader()
                save(path, dict(stamp=now, data=value))
                return value, "current"
            except Exception:
                RETRY[path] = now + 300
        if entry and 0 <= now - entry["stamp"] < (max_age or ttl * 6):
            return entry["data"], "cached"
        return fallback, ("snapshot" if fallback is not None else "unavailable")


def local_weather(city, now):
    path = DATA / "cache" / f"weather2-{cache_key(city)}.json"
    wx, age = cached(path, meteo.REFRESH, now, lambda: meteo.fetch(city, get_json, now), None, meteo.MAX_AGE)
    if not wx or not -120 <= now - wx["time"] < meteo.MAX_AGE:
        return None, "unavailable"
    return wx, age


def conditions(city, local, offline):
    sample = EXAMPLE[str(local.month)] if city.id == ROCHESTER and not city.grid else None
    fixed_map = habitats.local_snapshot(city)
    if offline:
        return sample or {}, "snapshot", None, "offline", fixed_map, "snapshot"
    now = local.timestamp()
    path = DATA / "cache"
    key = cache_key(city)
    # Older map caches do not include open country. Keep their evidence as
    # a fallback until a new survey succeeds, without extending its lifetime.
    prior = read(path / f"habitats-{key}.json")
    if not fixed_map and prior and 0 <= now - prior["stamp"] < 604800 * 6:
        fixed_map = prior["data"]
    coverage = NETWORK.submit(
        cached,
        path / f"habitats2-{key}.json",
        604800,
        now,
        lambda: habitats.survey(city, get_json),
        fixed_map,
    )
    wx = NETWORK.submit(local_weather, city, now)
    old_records = read(path / f"species2-{key}-{local.month}.json")
    if not sample and old_records and 0 <= now - old_records["stamp"] < 86400 * 6:
        sample = old_records["data"]
    birds = NETWORK.submit(
        cached,
        path / f"species3-{key}-{local.month}.json",
        86400,
        now,
        lambda: observations(city, local.month),
        sample,
    )
    pool, source = birds.result()
    current, age = wx.result()
    survey, quality = coverage.result()
    if city.id != ROCHESTER or city.grid:
        if quality == "snapshot":
            quality = "cached"
        if source == "snapshot":
            source = "cached"
    return pool or {}, source, current, age, survey, quality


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


def shelter(session, site, wx, offline):
    # The life list is local. A request cannot award a shelter or inject a species count.
    profile = read(DATA / "perch.json", {}) if not offline else {}
    count = life_count(profile.get("journal", [])) if profile.get("session") == session else 0
    unlocked = count >= SHELTER_GOAL
    active = unlocked and site in ("yard", "woods") and meteo.needs_cover(wx)
    return dict(goal=SHELTER_GOAL, species=count, unlocked=unlocked, active=active)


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


def watch(payload, session):
    if type(payload) is not dict or not re.fullmatch("[a-f0-9]{32}", session):
        raise ValueError()
    if set(payload) - {"city", "grid", "offline", "offer", "habitat"}:
        raise ValueError()
    city = station(payload.get("city"), payload.get("grid"))
    requested = payload.get("habitat")
    if requested is not None and (type(requested) is not str or requested not in habitats.NAMES):
        raise ValueError()
    offline = payload.get("offline", False)
    if type(offline) is not bool or offline and (city.id != ROCHESTER or city.grid):
        raise ValueError()
    offer = payload.get("offer")
    if offer is not None and (type(offer) is not str or offer not in FOODS):
        raise ValueError()
    local = datetime.now(city.tz)
    records, source, wx, age, coverage, quality = conditions(city, local, offline)
    local = datetime.now(city.tz)
    now = int(local.timestamp())
    sun = solar(city, local.date(), wx)
    if offline:
        sun = now - 2700, now + 36000
    available = habitats.options(city, coverage)
    # Ignore an unavailable preference after travel. Never allow it to create a visit.
    active = requested if requested in available else next(iter(available), None)
    if offer is not None and (active != "yard" or requested not in (None, "yard")):
        raise ValueError()
    roof = shelter(session, active, wx, offline)
    counts = {site: len(HABITAT_BIRDS[site].intersection(records)) for site in available}
    eligible = {k: n for k, n in records.items() if k in HABITAT_BIRDS.get(active, ())}
    tomorrow = solar(city, local.date() + timedelta(days=1), wx)
    rise, fall = sun
    night = not rise or now < rise - 900 or now >= fall + 600
    pool = {k: n for k, n in eligible.items() if (k in NOCTURNAL) == night}
    nocturnal = night and bool(pool)
    state = dict(food="-", portions=0, quiet=0, filled=0, next=0, visit=None)
    if active:
        # Preserve existing feeder files and keep timers per habitat independent.
        suffix = ("-practice" if offline else "") + ("" if active == "yard" else "-" + active)
        path = DATA / "stations" / session / f"{cache_key(city)}{suffix}.json"
        with LOCKS[20 + hash(path) % 23]:
            before = read(path, {})
            if before.get("period", night) != night:
                before.update(next=now, visit=None)
            state = evolve(
                before.copy(),
                now,
                pool,
                sun,
                wx,
                offer,
                practice=offline,
                habitat=active,
                nocturnal=nocturnal,
                covered=roof["active"],
            )
            state["period"] = night
            if (
                any(state[k] != before.get(k) for k in state if k != "last")
                or now - before.get("last", 0) > 300
            ):
                save(path, state)
    if not active:
        status = "map_offline" if coverage is None else "no_habitat"
    elif not eligible:
        status = "no_records" if source != "unavailable" else "unavailable"
    elif night and not pool:
        status = "night"
    elif not pool:
        status = "no_records"
    elif state["quiet"] > now:
        status = "quiet"
    elif not activity(now, (now - 14000, now + 12000) if nocturnal else sun, wx, roof["active"]):
        status = "storm"
    elif state["visit"]:
        status = "visiting"
    elif active == "yard" and state["food"] == "-" and not roof["active"]:
        status = "empty"
    else:
        status = "watching"
    poll = max(1, min(45, round(state["next"] - now))) if status in ("watching", "empty") else 90
    if status == "quiet":
        poll = max(1, state["quiet"] - now)
    if state["visit"]:
        poll = max(1, state["visit"]["until"] - now)
    if not offline and night and rise and now < rise - 900:
        poll = min(poll, rise - 900 - now)
    if not offline and not night:
        poll = min(poll, fall + 600 - now)
    return dict(
        city=city.id,
        label=city.label,
        now=now,
        month=local.month,
        rise=rise if now < fall + 600 else tomorrow[0],
        sunset=fall,
        weather=wx,
        weather_status=age,
        sky=meteo.sky(wx, now, sun),
        shelter=roof,
        sunrise=rise,
        records=source,
        eligible=len(eligible),
        local=eligible,
        catalog=len(BIRDS),
        habitat=active,
        habitats=counts,
        map_status=quality,
        night=night,
        food=state["food"],
        servings=state["portions"],
        expires=state["filled"] + 86400 if active == "yard" else None,
        quiet=state["quiet"],
        visit=state["visit"],
        status=status,
        poll=poll,
    )


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, obj):
        body = json.dumps(obj, separators=(",", ":")).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.reply(200, {"name": "perch", "version": 1})
        else:
            self.reply(404, {"error": "unknown path"})

    def do_POST(self):
        if self.path != "/v1/watch":
            return self.reply(404, {"error": "unknown path"})
        if self.headers.get("Origin") or self.headers.get_content_type() != "application/json":
            return self.reply(403, {"error": "desktop client required"})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size < 512:
                raise ValueError()
            payload = json.loads(self.rfile.read(size))
            result = watch(payload, self.headers.get("X-Perch-Session", ""))
        except (ValueError, TypeError):
            return self.reply(400, {"error": "invalid watch request"})
        except Exception:
            return self.reply(503, {"error": "station unavailable"})
        self.reply(200, result)


def start(port=0):
    daemon = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=daemon.serve_forever, daemon=True).start()
    return daemon


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--port", default=PORT, type=int)
    opts = p.parse_args()
    httpd = ThreadingHTTPServer(("127.0.0.1", opts.port), Handler)
    print("Perch listening on http://127.0.0.1:" + str(httpd.server_port), flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
