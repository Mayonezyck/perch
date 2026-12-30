"""Perched raptors, ground birds and diving birds. Field art at 96 × 60."""

from functools import lru_cache
import math

from src.rendering.art import at_size, blank, outlined, Pen, tone
from src.simulation.birds import BIRDS


@lru_cache(12)
def meadow(phase, snow):
    im = blank(96, 60)
    d = Pen(im)
    d.p("81502d", 5, 47, 19, 44, 43, 43, 63, 44, 83, 41, 92, 47, 82, 52, 57, 55, 31, 53, 15, 52)
    d.p("dc9238", 6, 47, 24, 45, 63, 45, 85, 42, 91, 47, 77, 51, 49, 52, 21, 51)
    d.p("f6c866", 9, 48, 37, 45, 62, 46, 87, 44, 78, 48, 45, 51, 24, 50)
    for x, y in ((9, 49), (71, 48), (51, 51), (30, 48), (61, 47), (36, 50)):
        d.b("a26332", x, y, 4, 1)
        d.b("ffe199", x + 3, y - 1, 3, 1)
    for x, h, delta in [
        (9, 14, -1),
        (14, 21, 1),
        (18, 14, 1),
        (25, 9, -1),
        (74, 12, -1),
        (80, 18, 1),
        (84, 11, 1),
    ]:
        y = 47 - h
        w = x + delta * 3 + phase
        d.l("59642c", x, 47, w, y)
        d.l("8ba23c", x + 1, 46, w + 1, y + 3)
        for i in range(3):
            d.l("a76323", w, y + i * 2, w + 2 * delta, y + i * 2 - 2)
            d.l("ffc84f", w, y + i * 2 - 1, w - 2 * delta, y + i * 2 - 3)
        d.p("789331", x, 47, x - 5, 40, x, 43, x + 3, 39, x + 2, 46)
        d.l("ced457", x + 1, 45, x + 3, 39)
    for x, y in [(17, 41), (23, 46), (75, 44)]:
        d.b("bb4624", x - 2, y - 1, 5, 3)
        d.b("ff8325", x - 1, y - 2, 3, 5)
        d.dot("ffe391", x, y)
    if snow:
        for x, y, w in [(11, 47, 21), (25, 45, 42), (62, 46, 22), (40, 50, 17)]:
            d.b("97bad6", x, y, w, 2)
            d.b("f4ffff", x + 1, y - 1, w - 2, 2)
    return outlined(im)


def fit(im, size, foot=44):
    width = round(96 * size)
    tile = at_size(outlined(im), width)
    out = blank(96, 60)
    out.alpha_composite(tile, ((96 - width) // 2, round(foot * (1 - size))))
    return out


def raptor(key, t, eye):
    b = BIRDS[key]
    a, chest, back, w = b.palette
    owl = b.look == "owl"
    im = blank(96, 60)
    d = Pen(im)
    for x in (42, 51):
        d.b("b76421", x, 36, 3, 8)
        d.b("ffb133", x - 1, 42, 5, 2)
        d.l("ffe76a", x, 39, x, 42, x + 4, 42)
    d.p("W" if key.startswith("Haliaeetus") else w, 28, 46, 36, 29, 47, 33, 39, 48)
    d.p(tone(back, -0.24), 31, 33, 36, 18, 45, 12, 56, 16, 61, 27, 59, 35, 55, 40, 42, 40)
    d.p(chest, 39, 33, 43, 17, 56, 17, 60, 27, 57, 36, 52, 39, 44, 37)
    if key != "Haliaeetus leucocephalus" and not key.startswith(("Cathartes", "Coragyps", "Pandion")):
        for x in (46, 51, 55):
            for y in (26, 30, 34):
                d.l(tone(chest, -0.31), x - 1, y, x + 1, y + 1, x + 2, y)
    d.p(tone(w, -0.34), 25, 43, 30, 32, 35, 21, 41, 17, 47, 20, 48, 29, 42, 37, 33, 42)
    d.p(w, 26, 42, 35, 23, 42, 18, 46, 21, 46, 27, 40, 35)
    for i in (0, 4, 8):
        d.l(tone(w, 0.34), 28 + i, 39, 34 + i, 31, 36 + i, 26)
    if key == "Buteo lineatus":
        d.p("U", 34, 24, 40, 18, 46, 20, 43, 26)
    if key.startswith("Falco"):
        d.l("K", 33, 30, 40, 31)
        d.l("K", 31, 34, 38, 35)
    f = blank(96, 60)
    p = Pen(f)
    if owl:
        p.p(a, 31, 14, 34, 9, 41, 5, 53, 5, 60, 9, 63, 16, 59, 23, 52, 27, 42, 26, 35, 22)
        rim = "W" if a in "WE" else tone(a, 0.5)
        p.p(rim, 34, 16, 38, 10, 45, 10, 47, 13, 51, 10, 57, 11, 60, 16, 57, 22, 48, 25, 39, 22)
        for x in (41, 53):
            p.b("B" if key.startswith("Tyto") else "A", x - 3, 14, 7, 6)
            eye(p, x, 16, t, "K")
        p.p("K", 45, 19, 49, 19, 47, 23)
        if key.startswith(("Megascops", "Asio")):
            p.p(a, 33, 13, 30, 3, 42, 10)
            p.p(a, 54, 9, 63, 3, 60, 14)
        if key.startswith("Tyto"):
            p.l("U", 34, 14, 38, 9, 44, 9, 47, 12, 51, 9, 56, 9, 60, 14)
            p.l("U", 34, 16, 37, 21, 47, 27, 57, 21, 60, 16)
    else:
        p.p(a, 37, 21, 39, 11, 44, 7, 55, 6, 62, 10, 64, 17, 58, 21, 56, 25, 52, 22, 48, 24, 45, 20, 41, 22)
        p.l(tone(a, 0.53), 39, 14, 45, 8, 53, 7, 60, 9)
        if key.startswith("Pandion"):
            p.p("B", 38, 15, 53, 12, 61, 13, 49, 17, 39, 18)
        if key.startswith("Falco"):
            p.l("K", 53, 13, 51, 20)
            p.l("K", 54, 13, 52, 20)
            p.b("W", 56, 15, 4, 4)
        if key.startswith("Cathartes"):
            p.b("P", 51, 9, 8, 4)
        p.p("A", 61, 12, 68, 14, 69, 18, 66, 21, 66, 17, 60, 17)
        p.l("Y", 62, 13, 67, 14, 68, 16)
        p.l("K", 62, 16, 67, 17, 67, 20)
        eye(p, 56, 13, t, "Y")
        p.l(tone(a, -0.31), 51, 10, 57, 11, 61, 11)
    im.alpha_composite(f.rotate(round(math.sin(t) * 4), center=(47, 20)))
    return fit(im, b.size / 59)


def ground(key, t, winter, eye):
    b = BIRDS[key]
    a, c, back, w = b.palette
    k = b.look
    if winter and key.startswith("Lagopus"):
        a, c, back, w = "WWWC"
    im = blank(96, 60)
    p = Pen(im)
    for x in (40, 52):
        p.l("ae562b", x, 35, x + 1, 44, x + 6, 44)
        p.l("ffcd6a", x + 1, 37, x + 2, 43, x + 5, 43)
    if k == "turkey":
        for i in range(11):
            x, y = round(34 - 25 * math.cos(i * 0.24)), round(32 - 26 * math.sin(i * 0.24))
            p.p("6c3d2e", 33, 31, x - 4, y, x + 1, y - 3, x + 4, y + 1, 37, 32)
            p.l("dc995c", x - 4, y, x, y - 3, x + 3, y)
            p.l("402831", 35, 30, x, y + 1)
    elif k == "fowl":
        p.p("H", 9, 28, 16, 16, 26, 18, 37, 33, 23, 30, 21, 22, 14, 25)
        p.l("K", 12, 27, 19, 20, 24, 21, 32, 32)
    else:
        p.p(w, 20, 25, 30, 26, 42, 34, 31, 38)
    p.p(tone(c, -0.27), 24, 30, 34, 22, 48, 19, 59, 24, 65, 32, 60, 38, 50, 41, 37, 39, 29, 36)
    p.p(c, 28, 30, 43, 20, 58, 22, 64, 31, 59, 37, 50, 39, 40, 36)
    p.p(w, 24, 30, 36, 21, 46, 21, 53, 27, 47, 34, 36, 35)
    p.l(tone(w, 0.35), 28, 28, 37, 22, 46, 23)
    for x in (33, 38, 43, 48):
        p.l(tone(w, -0.27), x - 4, 31, x, 28)
        p.l(tone(w, 0.45), x - 3, 32, x, 30)
    if key == "Bonasa umbellus":
        p.p("K", 43, 19, 49, 24, 47, 29, 39, 26)
    if k == "turkey":
        p.b("C", 52, 15, 7, 13)
        p.b("R", 58, 17, 3, 15)
    elif k == "fowl":
        p.p("U", 45, 24, 53, 13, 61, 14, 63, 29)
    else:
        p.p(a, 43, 22, 55, 16, 60, 17, 61, 25, 55, 30)
    h = blank(96, 60)
    d = Pen(h)
    d.p(a, 46, 22, 48, 13, 53, 9, 61, 10, 65, 14, 63, 22, 57, 25)
    d.l(tone(a, 0.5), 48, 15, 54, 10, 60, 11)
    d.p("K" if k != "turkey" else "A", 63, 15, 70, 18, 63, 19)
    if k == "quail":
        if key.startswith("Callipepla"):
            d.l("K", 55, 10, 57, 5, 62, 4, 64, 6)
            d.b("K", 61, 3, 5, 5)
        d.p("K", 52, 17, 63, 14, 62, 21, 59, 26, 54, 23)
        d.l("W", 49, 18, 54, 23, 58, 26, 62, 25)
        d.l("W", 50, 14, 60, 12, 63, 14)
    elif k == "fowl":
        d.b("R", 57, 11, 7, 8)
        if key == "Gallus gallus":
            d.p("R", 51, 10, 51, 5, 55, 7, 57, 3, 60, 7, 63, 4, 64, 11)
            d.b("R", 61, 19, 3, 7)
    else:
        d.l("R", 55, 13, 60, 12, 62, 13)
    eye(d, 59, 15, t)
    im.alpha_composite(
        h.rotate(-round(19 * max(0, math.cos(t)) ** 7), center=(51, 22)),
        (0, -3 if k in ("fowl", "turkey") else 0),
    )
    return fit(im, b.size / 58)


def divers(key, t, eye, swimming):
    b = BIRDS[key]
    a, c, back, w = b.palette
    k = b.look
    im = blank(96, 60)
    d = Pen(im)
    y = 9 if k in ("grebe", "loon") else 3 if k == "auk" else 0
    if k == "auk" and not swimming:
        for x in (42, 52):
            d.b("S", x, 37, 3, 8)
            d.b("A", x - 1, 43, 7, 2)
    d.p(tone(c, -0.25), 20, 34, 36, 32, 50, 27, 60, 26, 65, 38, 60, 45, 33, 45)
    d.p(c, 25, 35, 39, 32, 51, 29, 60, 26, 64, 37, 57, 43, 34, 43)
    d.p(a, 47, 35, 49, 16 + y, 56, 12 + y, 61, 22 + y, 61, 37, 53, 40)
    d.p(w, 22, 35, 38, 28, 48, 28, 54, 34, 49, 39, 32, 40)
    d.l(tone(w, 0.36), 28, 34, 39, 29, 45, 29, 52, 33)
    d.l(tone(w, -0.27), 28, 37, 41, 35, 46, 32)
    if k == "loon":
        for i in range(4):
            for j in range(2):
                d.b("W", 32 + 4 * i + 2 * j, 35 + 3 * j - i, 2, 1)
        d.l("W", 50, 31, 56, 33, 60, 31)
    if k == "pelican":
        d.p("W", 47, 34, 51, 18, 58, 23, 61, 30, 57, 37)
        d.l("E", 53, 34, 57, 29, 55, 21)
    if k == "auk":
        d.p(c, 48, 19, 59, 19, 64, 30, 62, 37, 54, 40, 51, 30)
        d.l("X", 30, 31, 39, 24, 48, 25, 51, 31)
    h = blank(96, 60)
    p = Pen(h)
    p.p(a, 46, 19, 46, 12, 51, 7, 59, 7, 64, 12, 64, 20, 58, 23, 52, 23)
    p.l(tone(a, 0.35), 47, 15, 49, 10, 54, 8, 59, 8)
    if k == "pelican":
        p.p("b86c38", 62, 14, 88, 19, 85, 24, 69, 27, 59, 21)
        p.p("ffb63b", 62, 15, 87, 20, 81, 23, 68, 25, 60, 21)
        p.l("ffe69b", 61, 14, 87, 19)
        p.l("aa613a", 61, 17, 85, 21)
        p.b("S", 86, 20, 3, 3)
    elif key.startswith("Fratercula"):
        p.p("W", 49, 15, 53, 10, 60, 11, 63, 16, 61, 22, 55, 24, 49, 21)
        p.p("R", 62, 13, 69, 15, 72, 23, 61, 21)
        p.l("Y", 65, 14, 64, 21)
        p.l("X", 62, 15, 62, 20)
        if key.endswith("cirrhata"):
            p.p("F", 58, 11, 52, 10, 44, 22, 54, 15)
    else:
        bill = "A" if k == "cormorant" or key.startswith("Aechmophorus") else "X"
        p.p(bill, 63, 14, 80 if k == "cormorant" else 76, 16, 64, 18)
        if k == "grebe":
            p.l("Y" if key.startswith("Podiceps") else "E", 46, 12, 59, 14)
    eye(p, 57, 14, t, "R" if k == "loon" else "Y")
    im.alpha_composite(h.rotate(-round(9 * math.sin(t)), center=(54, 19)), (0, y))
    if k == "auk":
        tile = blank(96, 60)
        tile.alpha_composite(im, (0, 5 if swimming else -4))
        im = tile
    return fit(im, b.size / 58)
