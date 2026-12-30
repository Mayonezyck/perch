"""Small pixel layers for the native widget. All effects live in 96 × 60 coordinates."""

import math
from functools import lru_cache
from random import Random
from PIL import Image, ImageDraw

from src.rendering.art import at_size, blank, outlined, Pen

TAU = math.tau
LAND = ("yard", "woods")


@lru_cache(6)
def shelter(snow, zoom):
    im = blank(96, 60)
    p = Pen(im)
    for x, step in ((19, 1), (71, -1)):
        p.b("673929", x, 11, 5, 32)
        p.b("ae6237", x + 1, 11, 3, 30)
        p.b("f7b962", x + 1, 18, 1, 18)
        p.b("773824", x + 3, 23, 1, 6)
        a = x + 2
        p.p("743b27", a, 24, a, 18, a + 7 * step, 12, a + 11 * step, 12)
        p.l("cf8641", a, 21, a + 8 * step, 13)
        p.b("442f2d", x, 13, 5, 3)
        p.dot("ffd088", a, 18)
    # Cedar fascia and overlapping green shingles, with a bright copper ridge.
    p.b("64362a", 12, 10, 71, 4)
    p.b("b66439", 13, 11, 69, 2)
    p.b("ffbc6a", 16, 12, 64, 1)
    p.p("224842", 10, 10, 17, 3, 76, 3, 84, 10)
    for i in range(2):
        y = 4 + i * 3
        for x in range(16 - i * 3, 77, 8):
            end = min(x + 6, 75 + i * 3)
            p.p("427762" if (x + i) % 3 else "376655", x, y, end, y, end + 1, y + 2, x - 2, y + 2)
            p.l("79ae7c", x, y, end - 1, y)
    p.b("ae5534", 17, 2, 60, 2)
    p.b("ffc064", 19, 2, 56, 1)
    for x in (14, 21, 73, 80):
        p.dot("713626", x, 12)
    if snow:
        p.b("aac7dd", 15, 3, 64, 2)
        p.b("f6ffff", 17, 1, 60, 3)
        for x, y, w in ((12, 8, 14), (25, 9, 5), (68, 8, 14)):
            p.b("d3edff", x, y, w, 2)
            p.b("ffffff", x + 1, y - 1, w - 2, 2)
    return at_size(outlined(im), 96 * zoom)


def structure(base, covered, snow):
    if not covered:
        return base
    return Image.alpha_composite(shelter(snow, base.width // 96), base)


@lru_cache(32)
def palette(light, cover, storm):
    # Independent RGB curves retain field marks, outlines and exact alpha.
    scale, ambient = {
        "day": ((1, 1, 1), (0, 0, 0)),
        "dawn": ((1, 0.88, 0.81), (12, 6, 14)),
        "dusk": ((1, 0.81, 0.78), (13, 3, 13)),
        "night": ((0.71, 0.80, 0.89), (1, 5, 22)),
    }[light]
    shade = (0.06 if storm else 0) + 0.025 * cover
    values = []
    for i in range(3):
        values.extend(
            min(255, round(c * (scale[i] - shade) + ambient[i] + shade * (12 + 26 * i))) for c in range(256)
        )
    return values + list(range(256))


def step(sky, seconds):
    if sky.get("effect", "dry") not in ("dry", "fog") or sky.get("wind"):
        return int(seconds * 8) % 64
    if sky.get("effect") == "fog":
        return int(seconds * 4) % 64
    if sky.get("cover", 0) >= 2 or (sky.get("light") == "night" and "effect" in sky):
        return int(seconds * 2) % 64
    return 0


def heavens(d, t, sky):
    night = sky["light"] == "night"
    cover = sky.get("cover", 0)
    if night and cover <= 2 and sky["effect"] == "dry":
        # A crescent is a day/night marker. The widget doesn't predict lunar phases.
        x, y = 72, 5
        for j, (a, b) in enumerate(
            ((3, 6), (2, 4), (1, 3), (0, 3), (0, 3), (0, 4), (1, 5), (1, 9), (2, 8), (4, 7))
        ):
            d.line((x + a - 1, y + j, x + b + 1, y + j), "#857269")
            d.line((x + a, y + j, x + b, y + j), "#ffda87" if j >= 7 else "#fff2bf")
        for i, (x, y) in enumerate([(13, 17), (23, 5), (56, 9), (86, 24), (5, 8)]):
            f = (t + 13 * i) % 32
            d.point((x, y), "#fff8c3")
            if f < 7:
                d.line((x - 1, y, x + 1, y), "#ffdc7e")
                d.line((x, y - 1, x, y + 1), "#ffefbd")
    if cover >= 2 and sky["effect"] in ("dry", "storm"):
        x = 64 + round(4 * math.sin(t * TAU / 64))
        y = 7 if cover == 3 else 12
        dark, mid, lit = (
            ("#434b6a", "#697894", "#99a7bf")
            if night or sky["effect"] == "storm"
            else ("#8193a8", "#b3c6cf", "#e5ecea")
        )
        for j, (a, b) in enumerate(((10, 15), (8, 17), (7, 18), (3, 21), (2, 23), (1, 24), (0, 25), (2, 22))):
            d.line((x + a, y + j, x + b, y + j), dark)
            if j < 6:
                d.line((x + a + 1, y + j, x + b - 1, y + j), mid if j >= 2 else lit)
        d.line((x + 4, y + 3, x + 8, y + 3), lit)
        d.line((x - 4, y + 9, x + 9, y + 9), mid)
        d.line((x + 14, y + 9, x + 18, y + 9), dark)


def mist(d, t, night):
    for i, (x, y, w) in enumerate([(6, 29, 31), (49, 34, 41), (13, 39, 27), (54, 20, 21), (8, 22, 16)]):
        x += round(6 * math.sin(t * TAU / 64 + i * 3))
        hue = (175, 200, 222) if night else (166, 193, 205)
        for j, (dx, dy, n, alpha) in enumerate(
            ((0, 0, w, 190), (3, -1, w - 8, 135), (7, -2, w - 14, 96), (-3, 3, w // 2, 176))
        ):
            d.line((x + dx, y + dy, x + dx + n, y + dy), hue + (alpha,))
        d.line((x + 6, y - 1, x + w - 8, y - 1), (244, 254, 255, 195))
        d.line((x + w - 9, y + 2, x + w, y + 2), (127, 157, 175, 140))


def gust(d, fg, t, site, sky):
    direction = 1 if sky["drift"] >= 0 else -1
    for i in range(2 + sky["wind"]):
        phase = (t * (1 if sky["wind"] == 1 else 2) + 19 * i) % 64
        x = round(phase * 2) - 16
        if direction < 0:
            x = 95 - x
        y = 14 + i * 8 + round(3 * math.cos((phase + i) * TAU / 32))
        d.line((x - 12 * direction, y, x - 4 * direction, y), (136, 182, 199, 168))
        d.line((x - 6 * direction, y - 1, x - 2 * direction, y - 1), (203, 235, 244, 216))
        if site in LAND and sky["effect"] == "dry":
            r = round(1.65 * math.sin(phase * TAU / 16))
            d.polygon([(x - 2, y - r), (x, y - 2), (x + 3, y + r), (x, y + 1)], "#866131")
            d.line((x - 1, y - r, x + 2, y + r), "#f1af3e" if i % 2 else "#8ac047")
    if site in ("pond", "shore", "sea"):
        for i, (x, y) in enumerate(
            [(24, 49), (66, 47), (45, 52)] if site != "shore" else [(69, 42), (78, 45)]
        ):
            x += direction * ((t + i * 7) % 16 - 8)
            s = round(2 * math.sin((t + 7 * i) * TAU / 16))
            fg.line((x - 5, y, x, y - s, x + 6, y), "#98dfed")
            fg.line((x - 1, y - s, x + 2, y - s), "#f6ffff")


def particles():
    rng = Random(54)
    return [(rng.randrange(96), rng.randrange(64), rng.randrange(4)) for _ in range(40)]


DROPS = particles()


def precipitation(d, fg, t, site, sky, covered):
    drift = sky["drift"]
    amount = sky["level"]
    snow = sky["effect"] in ("snow", "mix")
    count = (13 + amount * 9) if snow else (6 + amount * 9)
    for i, (x0, offset, depth) in enumerate(DROPS[:count]):
        if snow and (sky["effect"] == "snow" or i % 2):
            f = (t + offset) % 64
            y = (f * (1 + depth % 2)) % 64 - 6
            x = round(x0 + 4 * math.sin(f * TAU / 32 + i) + drift * f * 0.46) % 96
            if y < 1 or y > 43 or covered and 11 <= x <= 83 and y > 6:
                continue
            if depth <= 1:
                d.line((x - 1, y, x + 1, y), "#8fb5d4")
                d.line((x, y - 1, x, y + 1), "#cae7fe")
            else:
                d.point((x + 1, y + 1), "#83a7cd")
            d.point((x, y), "#ffffff")
            if depth == 1:
                d.point((x, y + 1), "#709eca")
        else:
            f = (t + offset) % 8
            x = (x0 + drift * f + 11 * ((t + offset) // 8)) % 96
            y = round(6.6 * f) - depth
            if y < 3 or y > 43 or covered and 11 <= x <= 83 and y > 6:
                continue
            h = 4 + depth // 2 + int(amount == 3)
            line = fg if not covered and i % 4 == 0 and (x < 29 or x > 69 or y > 30) else d
            line.line((x - round(drift * h / 6), y - h, x, y), "#4684bd" if depth % 2 else "#77addc")
            line.point((x, y), "#c8efff")
    if covered:
        # Short additional paths outside both eaves keep the storm legible at 1×.
        for i in range(amount * 2):
            side = 1 if i % 2 == 0 else -1
            phase = (t + i * 3) % 8
            x = (5 if side == 1 else 90) + side * (i - 2) + round(drift * (phase - 4) / 3)
            y = 4 + phase * (4 if snow else 5)
            if snow:
                d.line((x - 1, y, x + 1, y), "#97b4d5")
                d.line((x, y - 1, x, y + 1), "#e6f6ff")
            else:
                d.line((x - round(drift / 2), y - 4, x, y), "#629ad3")
                d.point((x, y), "#cceeff")
    if sky["effect"] == "snow":
        return
    # Contact points sit on water or at the outside edges of the perch.
    if site in ("pond", "sea"):
        points = [(25, 49), (55, 52), (70, 47), (39, 51), (18, 47), (79, 46)]
    elif site == "shore":
        points = [(70, 42), (80, 45), (61, 42), (77, 43)]
    elif covered:
        points = [(11, 10), (83, 10), (14, 9), (79, 10)]
    else:
        points = [(25, 41), (70, 39), (79, 40), (16, 39)]
    for i, (x, y) in enumerate(points[: amount * 2]):
        f = (t + 5 * i) % 8
        if f == 0:
            fg.point((x, y - 1), "#c6edff")
            fg.point((x + 2, y - 2), "#8ab5db")
        elif f < 4 and site not in LAND:
            fg.ellipse((x - f - 1, y - 1, x + f + 1, y + 1), outline="#ccf5ff" if f < 3 else "#72c8de")
        elif covered and f in (3, 4, 5) and i < 2:
            fg.line((x, y + 3 + (f - 3) * 6, x, y + 5 + (f - 3) * 6), "#82b9e3")


def render(base, site, sky, t, covered=False):
    if not site or not sky:
        return base
    light = sky["light"]
    cover = sky.get("cover", 0)
    mode = sky.get("effect")
    if light != "day" or cover:
        base = base.point(palette(light, cover, mode == "storm"))
    if not mode or mode == "dry" and not sky["wind"] and cover < 2 and light != "night":
        return base
    back, front = blank(96, 60), blank(96, 60)
    d, fg = ImageDraw.Draw(back), ImageDraw.Draw(front)
    if not covered:
        heavens(d, t, sky)
    if mode == "fog":
        mist(d, t, light == "night")
        x = round(7 * math.sin(t * TAU / 64))
        for a, b, y in ((7, 32, 40), (52, 82, 37), (29, 64, 46)):
            fg.line((x + a, y, x + b, y), (189, 212, 226, 165))
            fg.line((x + a + 5, y - 1, x + b - 4, y - 1), (232, 244, 251, 141))
    if sky["wind"]:
        gust(d, fg, t, site, sky)
    if covered:
        d.rectangle((16, 12, 78, 40), fill=(0, 0, 0, 0))
    if mode not in ("fog", "dry"):
        precipitation(d, fg, t, site, sky, covered)
    if mode in ("snow", "mix") and site in ("pond", "shore"):
        caps = (
            [(7, 23, 5), (14, 29, 4), (75, 48, 11), (66, 52, 6)]
            if site == "pond"
            else [(10, 37, 10), (19, 43, 9), (30, 50, 10), (65, 50, 7)]
        )
        for x, y, n in caps:
            fg.line((x, y, x + n, y), "#a1c4de")
            fg.line((x + 1, y - 1, x + n - 1, y - 1), "#f1fbff")
    layer = at_size(back, base.width)
    layer.alpha_composite(base)
    layer.alpha_composite(at_size(front, base.width))
    return layer
