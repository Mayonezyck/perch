"""Paint each watch at 96 × 60. Water birds and raptors have their own poses."""

import math
from functools import lru_cache

from PIL import Image, ImageDraw

from src.rendering import regional_art as regional
from src.rendering.art import Pen, blank, outlined, at_size, INK, tone, bird, tray
from src.simulation.birds import BIRDS, REGIONAL, SWIMMERS, DUCK_COLORS

milk = "#fffced"
light = "#ffffff"
shade = "#c1d6e0"
dark = "#8399b2"
soft = "#e4edf0"


def pond(phase):
    water = blank(96, 60)
    d = Pen(water)
    d.p(
        "266d89",
        3,
        47,
        13,
        46,
        18,
        41,
        48,
        39,
        76,
        41,
        78,
        43,
        89,
        43,
        89,
        46,
        93,
        47,
        91,
        49,
        82,
        49,
        81,
        51,
        69,
        52,
        66,
        54,
        32,
        54,
        29,
        53,
        19,
        53,
        19,
        51,
        6,
        50,
    )
    d.p(
        "51b9bb",
        5,
        47,
        15,
        45,
        21,
        42,
        67,
        41,
        85,
        44,
        88,
        46,
        87,
        47,
        81,
        48,
        81,
        50,
        66,
        50,
        60,
        52,
        24,
        51,
        14,
        49,
    )
    d.p("3994b1", 13, 49, 25, 46, 58, 42, 70, 47, 74, 50, 43, 53, 31, 52)
    d.l("92e4cf", 9, 47, 27, 46, 34, 49, 21, 49, 20, 50)
    d.b("83d8d4", 69, 44, 17, 2)
    for i, (x, y, w) in enumerate(
        [
            (10, 48, 5),
            (22, 51, 9),
            (77, 47, 7),
            (61, 52, 9),
            (41, 50, 6),
            (45, 54, 11),
            (34, 52, 4),
            (16, 50, 3),
            (74, 44, 4),
            (27, 48, 8),
        ]
    ):
        r = math.sin(i * 4 + phase * 3)
        d.b("8de4d2" if i % 3 else "e3ffe8", x + round(2 * r), y, max(1, w + round(r * 1.5)), 1)
    for x, y in [(8, 46), (82, 46), (45, 53)]:
        d.b("fff4bb", x, y, 3, 1)
    return outlined(water)


def reeds(phase):
    im = blank(96, 60)
    d = Pen(im)
    for x, y in [(9, 24), (16, 30)]:
        r = round(math.sin(phase * 2 + x / 12))
        d.l("507936", x + 1, 45, x + r, y + 4)
        d.l("99b33e", x + 2, 44, x + 1 + r, y + 3)
        d.l("613329", x + r, y - 2, x + r, y + 5)
        d.b("763a27", x - 1 + r, y, 3, 7)
        d.b("be692e", x - 1 + r, y, 2, 6)
        d.b("ffb047", x - 1 + r, y, 1, 3)
    d.p("32633b", 6, 46, 6, 41, 3, 35, 8, 39, 11, 45, 12, 42, 13, 31, 14, 42, 21, 36, 17, 46)
    d.l("bace3e", 7, 45, 5, 38, 9, 43)
    d.l("96c044", 13, 36, 11, 45)
    d.l("86b546", 14, 45, 17, 41, 19, 40)
    d.b("64b0b0", 10, 46, 7, 1)
    return outlined(im)


def pads(phase):
    im = blank(96, 60)
    d = Pen(im)
    for x, y in [(76, 50), (64, 54)]:
        if x == 64:
            d.p("2a6451", 64, 53, 66, 51, 72, 51, 74, 53, 71, 54, 66, 54)
            d.b("81ae36", 66, 52, 6, 2)
            d.b("c4d549", 66, 52, 4, 1)
        else:
            d.p("256a49", 72, 50, 77, 48, 85, 48, 90, 50, 88, 52, 79, 53, 74, 52)
            d.p("82bc3f", 73, 50, 76, 48, 86, 48, 89, 50, 85, 51, 78, 51)
            d.l("d8e664", 74, 50, 79, 51)
            d.l("42753c", 80, 50, 85, 52)
            d.p("cf5473", 75, 45, 79, 46, 81, 42, 83, 46, 87, 44, 85, 48, 81, 49, 78, 48)
            d.p("ffb3ab", 76, 45, 80, 47, 81, 42, 83, 46, 86, 45, 82, 48, 79, 48)
            d.b("ffedba", 80, 45, 2, 2)
            d.b("f6a730", 81, 47, 2, 1)
            d.l("fff3cd", 84, 46, 86, 45)
    return outlined(im)


def swan(phase, species):
    black = species == "Cygnus atratus"
    neck_black = black or species == "Cygnus melancoryphus"
    milk, light, shade, dark, soft = (
        ("#383b4a", "#5a5968", "#222431", "#191425", "#484959")
        if black
        else ("#fffced", "#ffffff", "#c1d6e0", "#8399b2", "#e4edf0")
    )
    im = blank(96, 60)
    d = Pen(im)
    # Body, fanned primaries and breast
    d.p(
        shade,
        18,
        32,
        25,
        33,
        31,
        29,
        42,
        28,
        57,
        29,
        65,
        31,
        69,
        35,
        71,
        39,
        70,
        42,
        66,
        45,
        34,
        45,
        27,
        42,
        24,
        38,
    )
    d.p(soft, 18, 31, 27, 33, 41, 29, 59, 30, 66, 33, 70, 38, 69, 41, 67, 43, 46, 43, 37, 42, 27, 38)
    d.p(milk, 19, 31, 27, 33, 41, 30, 58, 30, 67, 34, 70, 39, 67, 42, 60, 42, 45, 40)
    d.l(dark, 24, 36, 35, 39, 42, 42, 50, 43, 56, 42)
    # Irregular curved neck, widens towards the breast. Vary both control points to tilt.
    bend = max(0, math.cos(phase + 0.5)) ** 4
    s = round(4 * bend)
    hx = 64 + round(3 * bend)
    hy = 9 + round(5 * bend) + round(math.sin(phase * 2) * 0.55)
    ctrl = [(hx, hy, 4.1), (48 + s, hy - 1, 3.3), (64 + s, 32, 3.1), (65, 37, 6.2)]
    if species in ("Cygnus buccinator", "Cygnus columbianus", "Cygnus cygnus"):
        ctrl[1] = (58 + s, hy, 3.2)

    def xyz(t):
        return [
            round(
                sum(
                    w * p[k]
                    for p, w in zip(ctrl, ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t**3))
                )
            )
            for k in range(3)
        ]

    g = ImageDraw.Draw(im)
    for j in range(65):
        x, y, r = xyz(j / 64)
        g.ellipse((x - r, y - r, x + r, y + r), fill=shade)
    for j in range(65):
        x, y, r = xyz(j / 64)
        g.ellipse((x - r + 1, y - r, x + r, y + r - 1), fill=("#353949" if neck_black else milk))
    for j in range(55):
        x, y, r = xyz(j / 64)
        d.dot("#575863" if neck_black else light, x + r - 1, y)
    # Neck merges into the waterline
    d.p(milk, 58, 32, 66, 35, 68, 39, 63, 41, 55, 40)
    d.l(soft, 56, 28, 58, 32, 61, 35)
    # Head, orbital mask, knob and coral-orange bill
    h = blank(96, 60)
    p = Pen(h)
    p.p(soft, 57, 10, 61, 5, 68, 5, 71, 7, 73, 11, 69, 14, 64, 14, 61, 13, 59, 15)
    p.p(milk, 57, 10, 61, 5, 68, 5, 71, 7, 72, 10, 69, 13, 65, 13, 61, 11, 59, 13)
    p.l(light, 60, 7, 63, 5, 68, 5, 70, 7)
    p.p("272433", 67, 10, 70, 9, 71, 7, 73, 7, 74, 9, 74, 12, 71, 14, 69, 12, 67, 12)
    p.b("141321", 66, 9, 3, 3)
    p.b(light, 66, 9, 1, 1)
    p.p("ad3e19", 73, 10, 80, 15, 78, 17, 73, 15, 71, 14)
    p.p("fb7925", 73, 10, 80, 15, 78, 16, 72, 14)
    p.l("ffac4d", 73, 11, 77, 14)
    p.l("3e232a", 79, 15, 80, 15, 79, 16, 77, 16)
    p.dot(INK, 74, 13)
    if neck_black:
        p.p("363746", 57, 10, 61, 5, 68, 5, 71, 7, 72, 10, 69, 14, 64, 14, 61, 13, 59, 15)
        p.b("f14128", 66, 9, 2, 2)
        p.p("cb253c", 71, 10, 73, 10, 79, 15, 76, 16, 71, 14)
        p.l("ffeed4", 77, 14, 76, 15)
    elif species != "Cygnus olor":
        p.p("282737", 68, 10, 72, 9, 80, 15, 78, 17, 72, 14, 69, 12)
        p.b("61595d", 72, 11, 2, 1)
        p.b("ffdf80", 71, 7, 3, 2) if species == "Cygnus cygnus" else p.b("fffced", 71, 7, 3, 2)
        if species == "Cygnus columbianus":
            p.b("f6bd36", 69, 10, 2, 1)
        if species == "Cygnus cygnus":
            p.p("ffd145", 68, 10, 72, 9, 77, 13, 74, 14, 71, 13)
    if 2.84 < phase < 3.01:
        p.b(milk, 65, 8, 4, 4)
        p.l(INK, 65, 10, 66, 11, 68, 11, 69, 10)
    h = h.rotate(-int(12 * bend), resample=Image.Resampling.NEAREST, center=(64, 9))
    im.alpha_composite(h, (hx - 64, hy - 9))
    # Raised wing with warm highlights and cool edges along each feather
    d.p(
        shade,
        21,
        23,
        27,
        26,
        29,
        21,
        34,
        25,
        36,
        21,
        41,
        23,
        48,
        25,
        55,
        31,
        58,
        36,
        54,
        40,
        44,
        41,
        33,
        38,
        27,
        34,
    )
    d.p(
        milk,
        21,
        23,
        27,
        26,
        29,
        21,
        34,
        25,
        36,
        21,
        41,
        23,
        48,
        25,
        54,
        31,
        56,
        35,
        51,
        38,
        41,
        38,
        32,
        35,
        26,
        31,
    )
    d.p(light, 21, 23, 27, 26, 29, 21, 34, 25, 36, 21, 41, 23, 47, 25, 51, 29, 40, 27, 31, 29, 25, 27)
    d.l(shade, 29, 22, 32, 28, 35, 29)
    d.l(shade, 36, 22, 38, 26, 42, 27)
    d.l(shade, 23, 27, 29, 31, 35, 32, 38, 32)
    d.l(light, 26, 28, 32, 31, 38, 31)
    d.p(soft, 28, 32, 36, 34, 40, 32, 47, 30, 54, 32, 56, 35, 53, 38, 44, 39, 37, 37)
    d.l(shade, 35, 35, 41, 35, 45, 32)
    d.l(shade, 42, 37, 48, 36, 50, 34)
    d.l(shade, 49, 38, 53, 36)
    d.l(light, 39, 30, 43, 28, 47, 28, 51, 30)
    d.l(milk, 44, 34, 48, 32, 53, 32)
    d.l(dark, 35, 38, 43, 41, 51, 41, 54, 40)
    return outlined(im)


def eye(d, x, y, phase, rim="#ebc98a"):
    if 1.27 < phase < 1.52:
        d.l(INK, x - 1, y, x, y + 1, x + 2, y)
    else:
        d.b(rim, x - 1, y - 1, 4, 4)
        d.b("171524", x - 1, y - 1, 3, 3)
        d.dot("ffffff", x - 1, y - 1)


def waterfowl(key, phase):
    im = blank(96, 60)
    d = Pen(im)
    goose = BIRDS[key].look == "goose"
    # Neck, head, wing, flank, bill, breast
    palette = {
        "Branta canadensis": "KKBGKK",
        "Branta hutchinsii": "KKBEKK",
        "Anser anser": "GGBEAG",
        "Anser caerulescens": "WWWAPW",
        "Alopochen aegyptiaca": "BUUEPU",
        "Anas platyrhynchos": "HHBGYU",
        "Anas rubripes": "EBBBYB",
        "Aix sponsa": "HHXERU",
        "Aix galericulata": "UHUERU",
        "Aythya fuligula": "KKKWCK",
        "Anas superciliosa": "EEBGXB",
        "Anas poecilorhyncha": "EEBGKB",
        "Anas zonorhyncha": "EEBGKB",
        "Mareca americana": "HHGEXU",
        "Bucephala albeola": "KHKWXW",
        "Bucephala clangula": "KHKWKW",
        "Mergus merganser": "HHXWRW",
        "Lophodytes cucullatus": "KKKEKW",
        "Fulica americana": "KKXXWK",
        "Fulica atra": "KKXXWK",
    }
    neck, head, wing, flank, bill, breast = DUCK_COLORS[key] if key in DUCK_COLORS else palette[key]
    d.p(tone(flank, -0.24), 23, 33, 32, 35, 41, 32, 54, 32, 63, 36, 66, 40, 64, 44, 58, 46, 34, 46, 26, 41)
    d.p(flank, 23, 33, 34, 36, 48, 32, 61, 36, 62, 43, 53, 45, 35, 44, 28, 40)
    d.p(breast, 48, 31, 58, 30, 63, 34, 66, 39, 64, 43, 61, 44, 56, 44, 50, 39)
    d.p(tone(breast, 0.3), 59, 32, 63, 35, 65, 39, 64, 42, 62, 43, 62, 38)
    d.p(neck, 51, 33, 52, 24 if goose else 28, 59, 21 if goose else 27, 61, 34, 57, 36)
    if goose:
        d.p(neck, 51, 28, 50, 19, 53, 14, 58, 14, 59, 22, 60, 31, 56, 34)
        d.l(tone(neck, 0.27), 52, 19, 52, 26, 54, 31)
    else:
        d.l("W", 50, 32, 57, 34, 60, 33)
    d.p(tone(wing, -0.3), 24, 35, 32, 33, 43, 30, 51, 31, 56, 36, 52, 39, 44, 41, 32, 39)
    d.p(wing, 26, 34, 43, 30, 51, 31, 55, 35, 51, 38, 40, 39, 32, 37)
    d.p(tone(wing, 0.38), 28, 34, 41, 30, 50, 31, 47, 32, 40, 32, 35, 35)
    d.l(tone(wing, -0.25), 31, 36, 41, 34, 46, 34)
    d.l(tone(wing, 0.28), 34, 37, 43, 35, 47, 35)
    if key.startswith(("Anas", "Aix")):
        d.p("W", 29, 37, 41, 36, 45, 38, 33, 40)
        d.p("J", 30, 37, 41, 36, 40, 38, 34, 39)
        d.p("K", 23, 35, 26, 32, 30, 34, 32, 38, 26, 37)
        if key == "Aix galericulata":
            d.p("A", 32, 29, 40, 32, 43, 37, 38, 39)
    else:
        d.l("E" if goose else "W", 32, 36, 38, 39, 46, 38)
    h = blank(96, 60)
    f = Pen(h)
    f.p(head, 50, 28, 49, 22, 52, 18, 56, 17, 61, 18, 64, 21, 64, 27, 58, 30, 55, 30)
    f.p(tone(head, 0.27), 49, 23, 52, 18, 56, 17, 61, 18, 63, 20, 57, 19, 53, 20)
    f.l(tone(head, 0.52), 53, 18, 58, 18)
    if key == "Branta sandvicensis":
        f.p("F", 50, 23, 56, 24, 61, 29, 55, 29)
        for x in (53, 55, 57):
            d.l("B", x, 23, x + 1, 31)
    elif key == "Branta bernicla":
        d.l("W", 52, 23, 55, 24, 59, 22)
    elif key.startswith("Branta"):
        f.p("W", 51, 24, 54, 23, 59, 26, 63, 26, 60, 29, 56, 30, 52, 28)
    elif key.startswith("Aix"):
        f.p("H", 49, 20, 44, 27, 53, 25, 58, 22)
        f.l("W", 45, 27, 53, 20, 61, 19)
        f.l("W", 50, 28, 55, 29, 58, 25, 63, 27)
        f.b("U", 51, 25, 4, 3)
    elif key.startswith(("Bucephala", "Lophodytes")):
        if key.endswith("clangula"):
            f.b("W", 61, 24, 3, 3)
        else:
            f.p("W", 49, 21, 53, 18, 57, 19, 55, 25, 49, 26)
    elif key == "Mareca americana":
        f.p("W", 50, 19, 55, 17, 61, 18, 63, 20, 56, 19)
        f.b("B", 51, 24, 9, 4)
    elif head == "E":
        f.l("K", 49, 22, 63, 22)
        f.l("W", 51, 21, 61, 21)
        f.l("B", 50, 25, 61, 26)
    f.p(tone(bill, -0.36), 63, 23, 67, 24, 72, 26, 71, 28, 65, 28, 62, 26)
    f.p(bill, 63, 23, 67, 24, 72, 26, 70, 27, 64, 26)
    f.l(tone(bill, 0.45), 64, 23, 70, 25)
    f.dot(INK, 66, 25)
    if key.startswith("Fulica"):
        f.b("W", 62, 20, 2, 6)
    if key.endswith("zonorhyncha") or key.endswith("poecilorhyncha"):
        f.b("Y", 70, 26, 3, 2)
    if key == "Fulica americana":
        f.b("U", 63, 21, 2, 2)
    if key == "Anas poecilorhyncha":
        f.b("R", 64, 23, 2, 2)
    if key == "Spatula clypeata":
        f.p("K", 64, 24, 77, 25, 79, 28, 69, 30, 63, 27)
        f.l("X", 65, 24, 78, 26)
    if key in ("Histrionicus histrionicus", "Oxyura jamaicensis", "Anas bahamensis"):
        f.p("W", 51, 24, 58, 24, 63, 26, 58, 29, 53, 28)
    if key == "Anas crecca":
        f.p("H", 49, 24, 57, 20, 62, 21, 57, 24)
    if key in ("Melanitta perspicillata", "Somateria mollissima", "Spatula discors"):
        f.p("W", 61, 19, 63, 20, 61, 25, 63, 28, 59, 26)
    if key.startswith("Somateria"):
        f.b("K", 53, 20, 9, 3)
        f.b("A", 62, 19, 4, 6)
    if key.startswith("Aythya"):
        f.b("K", 70, 26, 3, 2)
        if key.endswith("collaris"):
            f.l("W", 68, 25, 67, 27)
    if key == "Cairina moschata":
        f.p("R", 54, 21, 63, 19, 66, 23, 62, 26, 56, 24)
    if key == "Gallinula galeata":
        f.b("R", 62, 20, 3, 4)
        f.b("Y", 70, 26, 3, 2)
    eye(f, 59, 22, phase)
    h = h.rotate(-round(12 * max(0, math.cos(phase * 2)) ** 5), center=(56, 24))
    im.alpha_composite(h, (0, -7 if goose else round(math.sin(phase * 2))))
    if key in DUCK_COLORS:
        im = at_size(im, round(BIRDS[key].size * 1.73))
    elif not goose:
        im = at_size(im, 81)
    if key == "Branta hutchinsii":
        im = at_size(im, 86)
    result = blank(96, 60)
    result.alpha_composite(outlined(im), ((96 - im.width) // 2, round(45 - im.height * 0.75)))
    return result


def heron(key, phase):
    im = blank(96, 60)
    d = Pen(im)
    pale = "Egret" in BIRDS[key].name
    wing, body, edge = (soft, milk, shade) if pale else ("738ca4", "afc1c8", "415469")
    bill = "X" if key.startswith("Egretta") else "A"
    look = BIRDS[key].look
    cap = milk
    leg = "534e3f"
    if key in REGIONAL:
        cap, body, wing, edge = BIRDS[key].palette
        if look in ("ibis", "spoonbill", "stilt"):
            leg = "M"
        if look == "crane" or key.startswith(("Nycticorax", "Mycteria")):
            bill = "X"
    for x in (38, 45):
        d.l(leg, x, 32, x + 1, 44, x + 5, 45)
        d.l("bd903a", x + 1, 34, x + 2, 44)
    d.p(body, 25, 34, 31, 27, 42, 24, 53, 23, 57, 28, 55, 33, 48, 36, 37, 36)
    d.p(edge, 22, 35, 29, 27, 40, 23, 47, 25, 50, 31, 45, 34, 34, 36)
    d.p(wing, 24, 33, 31, 26, 39, 23, 46, 25, 49, 30, 40, 34, 33, 34)
    d.l(body, 24, 32, 33, 26, 41, 24)
    for x in (30, 34, 39):
        d.l(edge, x, 33, x + 7, 28)
    d.p(body, 52, 35, 52, 30, 57, 26, 49, 21, 48, 16, 52, 10, 56, 9, 56, 13, 53, 18, 60, 23, 60, 28, 57, 32)
    d.l(edge, 52, 11, 49, 16, 49, 20, 57, 26, 53, 32)
    d.l(milk, 55, 15, 54, 18, 60, 24, 59, 28, 56, 32)
    h = blank(96, 60)
    a = Pen(h)
    a.p(cap, 50, 12, 54, 7, 61, 6, 66, 8, 67, 12, 61, 14, 56, 14)
    if not pale and key not in REGIONAL:
        a.p("K", 42, 12, 54, 8, 62, 8, 64, 10, 54, 10)
    a.p(bill, 65, 9, 85, 13, 65, 13)
    a.l("fbd690", 66, 10, 81, 12)
    if key == "Ardea cinerea":
        a.l("W", 44, 12, 55, 8, 62, 8)
    if key == "Ardea intermedia":
        a.l("K", 80, 12, 85, 13)
    if key == "Egretta thula":
        for xx in (39, 46):
            d.l("Y", xx, 44, xx + 5, 45)
    if look == "crane":
        a.b("R", 57, 6, 9, 3)
    if look == "spoonbill":
        a.p("G", 65, 10, 78, 12, 85, 11, 88, 15, 84, 18, 79, 15, 65, 13)
        a.l("E", 66, 10, 83, 13, 86, 13)
    if look == "ibis":
        col = "R" if key.startswith("Eudocimus") else "B"
        a.p(col, 65, 9, 75, 10, 80, 14, 82, 19, 78, 15, 72, 13, 65, 13)
        a.draw.rectangle((81, 10, 86, 13), fill=(0, 0, 0, 0))
    if look == "stilt":
        a.l("K", 65, 11, 84, 12)
    eye(a, 62, 10, phase, "ffd46f")
    im.alpha_composite(h.rotate(-int(10 * max(0, math.cos(phase)) ** 4), center=(55, 12)))
    return regional.fit(im, BIRDS[key].size / 58) if key in REGIONAL else outlined(im)


def seabird(key, phase, swimming=False):
    im = blank(96, 60)
    d = Pen(im)
    b = BIRDS[key]
    wader = b.look == "wader"
    darkback = key.endswith(("marinus", "fuscus", "dominicanus", "occidentalis", "nigripes"))
    back = "B" if wader else "X" if darkback or b.look == "ocean" else "C"
    head = (
        "B"
        if wader
        else "K"
        if key.endswith(("ridibundus", "philadelphia", "atricilla", "nigripes"))
        else milk
    )
    breast = "X" if key.endswith("nigripes") else milk
    bill = "K" if wader else "R" if key.startswith(("Sterna", "Hydroprogne", "Chroicocephalus")) else "A"
    if key in REGIONAL:
        head, breast, _, back = b.palette
        if b.look == "tern":
            bill = "A" if key.startswith(("Sternula", "Thalasseus")) else "R"
        if key.startswith(("Haematopus", "Rynchops")):
            bill = "S"
        if key.startswith(("Anous", "Gygis", "Rissa")):
            bill = "K"
    if not swimming:
        for x in (40, 47):
            d.l("c26838", x, 34, x + 1, 44, x + 5, 44)
            d.l("f2ba52", x + 1, 34, x + 2, 43)
    d.p(shade, 25, 31, 40, 26, 53, 26, 55, 19, 61, 20, 63, 31, 60, 35, 53, 38, 41, 38, 33, 35)
    d.p(breast, 26, 30, 51, 25, 55, 20, 60, 21, 63, 29, 60, 34, 54, 36, 41, 36)
    d.p("K", 19, 30, 29, 28, 42, 26, 44, 31, 34, 33, 26, 33)
    d.l("W", 21, 30, 26, 30)
    d.p(back, 26, 30, 39, 24, 47, 23, 53, 26, 53, 30, 46, 33, 35, 32)
    d.l(tone(back, 0.52), 32, 28, 40, 25, 48, 24)
    d.l(tone(back, -0.23), 31, 31, 41, 31, 46, 29)
    if wader:
        for x in (35, 39, 43, 47):
            d.b("E", x, 28, 2, 1)
        if key.endswith("vociferus"):
            d.l("K", 54, 25, 55, 29, 62, 31)
    a = blank(96, 60)
    h = Pen(a)
    h.p(head, 51, 24, 51, 19, 54, 14, 60, 13, 65, 16, 65, 21, 61, 25, 56, 27)
    if b.look == "ocean":
        h.l("K", 52, 17, 63, 19, 65, 20)
    if key.startswith(("Sterna", "Hydroprogne")):
        h.p("K", 49, 19, 55, 14, 60, 13, 65, 16, 64, 18, 55, 17)
    if wader:
        h.l("W", 51, 18, 58, 15, 63, 16)
    h.p(bill, 64, 18, 75 if wader else 73, 21, 72, 22, 65, 22)
    if key.endswith("delawarensis"):
        h.b("K", 69, 19, 2, 4)
    if b.look == "tern" and head == "K":
        h.p("W", 52, 19, 59, 18, 64, 20, 63, 24, 58, 26, 53, 24)
    if key.startswith(("Pluvialis", "Charadrius")):
        d.l("K", 54, 26, 60, 29, 62, 29)
        h.l("W", 52, 17, 58, 16, 62, 16)
    if key.startswith(("Numenius", "Limosa", "Limnodromus", "Gallinago")):
        h.p("X", 64, 19, 83, 22, 85, 26 if key.startswith("Numenius") else 22, 65, 21)
    if key.startswith("Tringa") and key.endswith(("flavipes", "melanoleuca")):
        for x in (40, 47):
            d.l("Y", x, 38, x + 1, 44, x + 4, 44)
    if key in (
        "Larus glaucescens",
        "Larus californicus",
        "Larus smithsonianus",
        "Larus hyperboreus",
        "Larus fuscus",
        "Larus dominicanus",
        "Larus marinus",
    ):
        tip = {"Larus glaucescens": "C", "Larus hyperboreus": "W", "Larus smithsonianus": "X"}.get(key, "K")
        d.p(tip, 19, 30, 29, 28, 31, 32, 25, 33)
        if key in ("Larus californicus", "Larus fuscus"):
            h.b("K", 69, 20, 2, 3)
        if key in ("Larus smithsonianus", "Larus californicus", "Larus dominicanus"):
            h.b("R", 71, 21, 2, 2)
        if key == "Larus marinus":
            h.p("A", 64, 18, 76, 21, 71, 24, 64, 22)
    if key == "Chroicocephalus philadelphia":
        h.p("K", 64, 18, 73, 21, 65, 22)
    if key == "Hydroprogne caspia":
        h.p("R", 64, 17, 77, 20, 71, 24, 65, 23)
    if key == "Sternula antillarum":
        h.b("W", 61, 15, 3, 3)
    if key == "Phaethon rubricauda":
        d.l("R", 2, 28, 26, 31)
    if key == "Sula sula":
        h.p("C", 64, 18, 73, 21, 65, 22)
    if key == "Actitis macularius":
        for xx in (53, 56, 59):
            d.b("B", xx, 31, 1, 2)
    if key == "Calidris alpina":
        d.b("X", 43, 33, 12, 3)
    if key == "Calidris alba":
        h.p("W", 53, 15, 58, 13, 64, 16, 57, 16)
    if key == "Calidris minutilla":
        for xx in (40, 47):
            d.l("Y", xx, 38, xx + 1, 44, xx + 5, 44)
    if key == "Calidris pusilla":
        h.p("K", 63, 18, 74, 20, 74, 22, 64, 22)
    if key.startswith(("Phoebastria", "Diomedea", "Thalassarche", "Morus")):
        col = {
            "Phoebastria immutabilis": "P",
            "Diomedea exulans": "F",
            "Morus bassanus": "C",
            "Morus serrator": "X",
        }.get(key, "A")
        if key.startswith("Morus"):
            h.p("F", 52, 17, 56, 14, 60, 13, 65, 16, 64, 17)
        if key == "Thalassarche melanophris":
            h.l("K", 51, 16, 59, 17, 63, 16)
        h.p(col, 64, 18, 76, 20, 72, 23, 65, 22)
    eye(h, 60, 18, phase)
    im.alpha_composite(a.rotate(-int(15 * max(0, math.sin(phase * 2)) ** 6), center=(56, 23)))
    if wader:
        width = round(b.size * 1.82) if key in REGIONAL else 70
        mini = at_size(im, width)
        im = blank(96, 60)
        im.alpha_composite(mini, ((96 - width) // 2, 45 - round(width * 45 / 96)))
    if swimming:
        shifted = blank(96, 60)
        shifted.alpha_composite(im, (0, 9))
        im = shifted
    return outlined(im)


def canopy_bird(key, phase):
    b = BIRDS[key]
    im = blank(96, 60)
    d = Pen(im)
    owl = b.look == "owl"
    feathers = "B" if owl else b.palette[3]
    for x in (42, 51):
        d.b("A", x, 37, 2, 7)
        d.b("eaa245", x - 1, 43, 5, 2)
    d.p("5f4335", 31, 48, 35, 26, 53, 27, 48, 43, 42, 49)
    d.l("bd8143", 33, 44, 43, 45)
    d.p(feathers, 31, 37, 32, 21, 38, 15, 54, 15, 61, 22, 61, 32, 55, 40, 43, 41)
    d.p("edcd92", 38, 26, 44, 19, 56, 22, 59, 30, 55, 38, 48, 40, 42, 38)
    for x in (42, 48, 53):
        for y in (29, 33, 36):
            d.l("875338", x, y, x + 1, y + 1, x + 2, y)
    d.p(tone(feathers, -0.24), 29, 43, 34, 23, 39, 21, 44, 24, 42, 34, 36, 40)
    d.l("c89564", 32, 36, 37, 25, 40, 24)
    d.l("dbab62", 32, 39, 38, 34, 39, 31)
    d.l("694333", 58, 23, 60, 30, 57, 35)
    h = blank(96, 60)
    p = Pen(h)
    if owl:
        p.p("865639", 32, 18, 34, 11, 40, 7, 52, 7, 59, 11, 62, 18, 59, 24, 52, 28, 42, 28, 35, 24)
        if key.startswith(("Bubo", "Megascops", "Asio")):
            p.p("603829", 35, 15, 32, 5, 43, 11)
            p.p("603829", 51, 10, 62, 4, 59, 15)
            p.l("d39b50", 35, 10, 41, 12)
            p.l("d39b50", 54, 12, 60, 9)
        p.p("f2d8a5", 35, 16, 39, 12, 47, 15, 55, 12, 59, 16, 58, 22, 53, 25, 47, 24, 40, 25, 36, 22)
        for x in (41, 53):
            p.b("72402c", x - 4, 15, 8, 7)
            p.b("593225" if key.startswith(("Strix", "Tyto")) else "e9a429", x - 3, 15, 6, 6)
            if not 2.9 < phase < 3.22:
                p.b("211e24", x - 2, 16, 4, 4)
                p.b("ffffff", x - 1, 16, 1, 1)
            else:
                p.b("K", x - 3, 18, 6, 1)
        p.p("c78030", 45, 21, 47, 19, 49, 21, 47, 24)
        p.l("fff3c9", 35, 13, 41, 12, 46, 16)
        p.l("fff3c9", 48, 16, 53, 12, 58, 13)
    else:
        p.p(b.palette[0], 39, 21, 42, 12, 47, 9, 56, 9, 61, 13, 62, 18, 56, 25, 47, 28)
        p.p("E", 47, 21, 54, 18, 61, 19, 56, 25, 49, 26)
        p.p("X", 60, 15, 66, 17, 67, 20, 65, 23, 64, 20, 60, 19)
        p.l("A", 60, 16, 64, 17, 65, 18)
        eye(p, 56, 16, phase)
        p.l("W", 49, 13, 55, 13, 60, 15)
    im.alpha_composite(h.rotate(round(5 * math.sin(phase)), center=(47, 23)))
    ratio = {
        "Tyto alba": 0.87,
        "Strix aluco": 0.9,
        "Megascops asio": 0.72,
        "Asio otus": 0.91,
        "Aegolius acadicus": 0.69,
        "Ninox boobook": 0.83,
        "Accipiter nisus": 0.87,
    }.get(key)
    return regional.fit(im, ratio) if ratio else outlined(im)


@lru_cache(2)
def branch(snow):
    im = blank(96, 60)
    d = Pen(im)
    d.p(
        "663c31",
        5,
        43,
        17,
        40,
        24,
        41,
        45,
        42,
        68,
        41,
        88,
        37,
        89,
        40,
        74,
        45,
        63,
        47,
        50,
        48,
        29,
        47,
        20,
        51,
        7,
        51,
    )
    d.p("ac683a", 6, 43, 17, 41, 43, 43, 58, 42, 76, 40, 83, 39, 72, 43, 52, 46, 28, 45, 13, 49, 7, 49)
    d.l("e79a50", 12, 45, 18, 43, 30, 44, 38, 44)
    d.l("663c30", 16, 47, 33, 45, 46, 47)
    d.l("edb96e", 48, 44, 64, 43, 71, 41)
    d.l("7d5029", 67, 43, 77, 32, 83, 30)
    d.l("7d5029", 75, 42, 83, 48)
    d.l("724133", 9, 43, 14, 36, 12, 29)
    d.p("3d743b", 6, 41, 18, 39, 27, 40, 32, 42, 30, 44, 16, 43, 11, 46, 7, 45)
    d.l("9cbd42", 8, 42, 13, 41, 19, 40, 30, 42)
    for x, y, s in [
        (10, 36, -1),
        (14, 40, 1),
        (14, 32, 1),
        (20, 48, -1),
        (77, 34, 1),
        (78, 39, 1),
        (81, 47, 1),
        (73, 37, -1),
    ]:
        d.p("286139", x, y, x + 2 * s, y - 4, x + 8 * s, y - 6, x + 7 * s, y - 1, x + 4 * s, y + 1)
        d.p("78aa3e", x, y, x + 2 * s, y - 4, x + 8 * s, y - 6, x + 4 * s, y - 2)
        d.l("c2d354", x + 2 * s, y - 3, x + 7 * s, y - 5)
    for x, y in [(8, 40), (13, 37), (73, 41)]:
        d.b("d44321", x, y, 4, 4)
        d.b("ff9d45", x, y, 3, 2)
        d.dot("fffbc0", x, y)
    if snow:
        for x, y, w in [(8, 39, 20), (64, 40, 13), (14, 28, 6), (74, 31, 6)]:
            d.b(shade, x, y, w, 2)
            d.b(light, x + 1, y - 1, w - 2, 2)
    return outlined(im)


def coast(phase, sea=False):
    im = blank(96, 60)
    d = Pen(im)
    d.p(
        "24567e",
        4,
        47,
        10,
        45,
        18,
        45,
        28,
        40,
        48,
        42,
        67,
        39,
        84,
        41,
        90,
        46,
        85,
        49,
        73,
        50,
        64,
        54,
        37,
        55,
        29,
        53,
        11,
        52,
    )
    d.p(
        "317d9f",
        7,
        47,
        19,
        44,
        28,
        42,
        43,
        44,
        65,
        41,
        83,
        42,
        89,
        45,
        81,
        47,
        64,
        48,
        57,
        52,
        26,
        52,
        17,
        50,
    )
    for i, (x, y) in enumerate(
        [(6, 45), (20, 43), (36, 46), (54, 44), (68, 41), (76, 47), (47, 52), (57, 49), (15, 50), (31, 51)]
    ):
        r = round(2 * math.sin(phase * 2 + i))
        d.l("6fcdd4", x, y + 2, x + 6, y, x + 11, y + 1)
        d.b("c0efea", x + 4 + r, y, 6, 1)
        d.b("f6fcf3", x + 6 + r, y - 1, 3, 1)
    if sea:
        return outlined(im)
    d.p("ac6339", 7, 47, 13, 42, 33, 41, 61, 43, 74, 47, 80, 48, 75, 51, 53, 54, 24, 54, 7, 52)
    d.p("e19d58", 7, 47, 14, 42, 37, 42, 61, 43, 78, 48, 68, 51, 50, 53, 21, 52, 9, 51)
    d.p("ffda85", 9, 46, 18, 42, 47, 43, 59, 43, 72, 47, 58, 50, 34, 48, 18, 50)
    d.l("fffae2", 52, 43, 59, 43, 68, 45, 73, 45, 79, 48)
    d.p("485065", 6, 46, 9, 38, 16, 35, 22, 39, 24, 45, 19, 48, 9, 48)
    d.p("939899", 7, 44, 10, 38, 16, 36, 20, 40, 15, 41, 12, 45)
    d.l("d6d0ab", 8, 42, 12, 38, 17, 37)
    d.p("656378", 16, 47, 20, 43, 26, 42, 31, 46, 27, 48, 21, 49)
    d.l("c0aaa1", 20, 44, 23, 43, 27, 43)
    for x, y in [(36, 50), (32, 46), (57, 45), (52, 51), (65, 49), (73, 48), (28, 51)]:
        d.b("ae6b45", x, y, 2, 1)
    d.p("ab4128", 58, 51, 59, 48, 55, 47, 60, 47, 61, 43, 62, 47, 67, 46, 64, 49, 66, 51, 61, 50)
    d.l("ff7c36", 58, 50, 61, 47, 64, 50)
    d.b("ffcb64", 61, 47, 2, 2)
    return outlined(im)


def compass():
    im = blank(96, 60)
    d = Pen(im)
    d.draw.ellipse((32, 23, 64, 55), fill="#a76c33", outline=INK, width=2)
    d.draw.ellipse((34, 25, 62, 53), fill="#ffdf99")
    d.draw.ellipse((36, 27, 60, 51), fill="#3b625c")
    d.p("f5f0da", 41, 48, 45, 37, 52, 41)
    d.p("d53f24", 45, 37, 55, 30, 52, 41)
    d.b("ffca4b", 47, 38, 3, 3)
    for x, y in [(47, 28), (37, 38), (47, 49), (57, 38)]:
        d.b("fff6d1", x, y, 2, 2)
    return im


def wildlife(key, phase, sea=False, winter=False):
    kind = BIRDS[key].look
    if kind == "swan":
        return swan(phase, key)
    if kind in ("goose", "duck"):
        return waterfowl(key, phase)
    if kind in ("grouse", "fowl", "turkey", "quail"):
        return regional.ground(key, phase, winter, eye)
    if kind in ("pelican", "loon", "grebe", "cormorant", "auk"):
        return regional.divers(key, phase, eye, sea or kind != "auk")
    if kind in ("heron", "ibis", "spoonbill", "stilt", "stork", "crane"):
        return heron(key, phase)
    if kind in ("owl", "hawk") and key in REGIONAL:
        return regional.raptor(key, phase, eye)
    if kind in ("owl", "hawk"):
        return canopy_bird(key, phase)
    if kind in ("wader", "gull", "ocean", "tern"):
        return seabird(key, phase, sea or kind == "ocean")
    return None


def portrait(key, winter=False):
    im = wildlife(key, 2.2, winter=winter)
    if im is None:
        return bird(key, winter=winter).crop(
            (1, 6, 61, 48) if BIRDS[key].look in ("hummer", "kingfisher", "honey") else (2, 6, 55, 48)
        )
    x, y, r, b = im.getbbox()
    width = max(r - x + 4, round((b - y) * 1.2))
    height = round(width * 0.84)
    out = blank(width, height)
    out.alpha_composite(im, ((width - (r - x)) // 2 - x, (height - (b - y)) // 2 - y))
    return out


@lru_cache(64)
def render(habitat, key, frame, pose, winter, snow, dx, dy, zoom, covered=False):
    phase = (frame % 64) * math.pi / 32
    if habitat is None:
        return at_size(compass(), 96 * zoom)
    if habitat in ("woods", "field"):
        im = (
            branch(snow).copy()
            if habitat == "woods"
            else regional.meadow(round(1.5 * math.sin(phase)), snow).copy()
        )
        if key:
            visitor = wildlife(key, phase, winter=winter)
            if visitor:
                if habitat == "field" and key == "Branta sandvicensis":
                    pen = Pen(im)
                    for xx in (40, 51):
                        pen.l("K", xx, 40, xx, 45, xx + 5, 45)
                    dy -= 4
                if covered:
                    visitor = at_size(visitor, 66)
                    dx, dy = dx + 14, dy + 13
                im.alpha_composite(visitor, (dx, dy))
            else:
                layer = at_size(bird(key, pose, winter), round(BIRDS[key].size * (0.87 if covered else 1.24)))
                im.alpha_composite(
                    layer, (round(45 + dx - layer.width * 30 / 62), round(43 + dy - layer.height * 44 / 55))
                )
        return at_size(im, 96 * zoom)
    sea = habitat == "sea"
    lake = habitat == "pond"
    water = pond(phase) if lake else coast(phase, sea)
    if key:
        swimmer = sea or BIRDS[key].look in SWIMMERS
        x = dx + (round(3 * math.sin(phase)) if swimmer else 0)
        y = dy + (round(0.6 * math.sin(phase * 2)) if swimmer else 0)
        if swimmer:
            d = Pen(water)
            d.b("23516c", 29 + x, 44 + y, 38, 3)
            d.b("225c77", 32 + x, 46 + y, 33, 2)
        layer = wildlife(key, phase, sea, winter)
        if layer is None or BIRDS[key].look in ("hawk", "owl"):
            # Bank visitors stand on a little driftwood snag instead of floating.
            d = Pen(water)
            d.p("573a32", 29, 44, 36, 41, 59, 41, 68, 44, 57, 47, 34, 47)
            d.l("ce8a4c", 32, 44, 42, 42, 62, 43)
            d.l("986141", 38, 45, 59, 45)
            if layer is None:
                layer = at_size(bird(key, pose, winter), round(BIRDS[key].size * 1.17))
                x += round(46 - layer.width * 30 / 62)
                y += round(43 - layer.height * 44 / 55)
        water.alpha_composite(layer, (x, y))
        if swimmer:
            d.l("ccf2e1", 26 + x, 44 + y, 33 + x, 44 + y, 35 + x, 45 + y, 47 + x, 45 + y)
            d.l("f9fcd7", 52 + x, 45 + y, 65 + x, 45 + y, 67 + x, 44 + y, 72 + x, 44 + y)
            for j, (xx, yy, w, col) in enumerate(
                [
                    (42, 47, 10, "78c9cd"),
                    (47, 48, 8, "bfedef"),
                    (57, 47, 7, "d1eee1"),
                    (38, 49, 5, "78bccc"),
                    (61, 49, 4, "86d5dd"),
                    (48, 51, 5, "8ad3eb"),
                    (66, 46, 9, "aefef5"),
                    (26, 46, 8, "62c2bc"),
                ]
            ):
                r = round(1.5 * math.sin(phase * 3 + j))
                d.b(col, xx + x + r, yy + y, w + r, 1)
    if lake:
        water.alpha_composite(reeds(phase))
        water.alpha_composite(pads(phase))
    return at_size(water, 96 * zoom)


def miniature(habitat, width=55):
    im = tray() if habitat == "yard" else render(habitat, None, 0, "still", False, False, 0, 0, 1)
    a = im.crop(im.getbbox())
    bg = blank(96, 58)
    bg.alpha_composite(a, ((96 - a.width) // 2, (58 - a.height) // 2))
    return at_size(bg, width)
