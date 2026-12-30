"""Hand-plotted sprites. Each pose uses articulated head, tail, wing and feet."""

from PIL import Image, ImageDraw, ImageFilter
from functools import lru_cache
from random import Random

from src.rendering import plumage
from src.simulation.birds import BIRDS

INK = "#28202a"
PALETTE = dict(
    K="292832",
    W="fff7dc",
    E="e8c593",
    G="999593",
    C="839bb0",
    X="474753",
    U="ad5733",
    A="f49836",
    D="a62d35",
    R="ef3930",
    Y="ffd234",
    B="92603f",
    O="919c41",
    L="498ff0",
    J="2252a4",
    P="e36470",
    H="416462",
    I="76c649",
    V="663575",
    T="1a989a",
    M="b11f4c",
    Q="fca1c2",
    F="e4b571",
    S="ff8017",
)


def tone(col, mix=0):
    raw = bytes.fromhex(PALETTE.get(col, col.lstrip("#"))) if isinstance(col, str) else col
    return tuple(int(c * (1 - abs(mix)) + max(0, mix) * 255) for c in raw[:3])


def blank(w=62, h=55):
    return Image.new("RGBA", (w, h))


def outlined(im):
    edge = Image.new("RGBA", im.size, INK)
    edge.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3)))
    edge.alpha_composite(im)
    return edge


class Pen:
    def __init__(self, im):
        self.draw = ImageDraw.Draw(im)

    def p(self, c, *coords):
        self.draw.polygon(coords, tone(c))

    def l(self, c, *coords):
        self.draw.line(coords, tone(c))

    def b(self, c, x, y, w, h):
        self.draw.rectangle([x, y, x + w - 1, y + h - 1], tone(c))

    def dot(self, c, *coords):
        self.draw.point(coords, tone(c))


@lru_cache(256)
def bird(species, pose="still", winter=False):
    s = BIRDS[species]
    a, b, c, w = s.palette
    k = s.look
    if winter and species == "Spinus tristis":
        a, b, c = "OEO"
    if winter and species == "Passerina cyanea":
        a, b, c, w = "BEBB"
    im = blank()
    tail = blank()
    t = Pen(tail)
    low = k in ["cardinal", "jay", "scrub", "pied", "parrot", "dove", "collar", "robin", "towhee", "pigeon"]
    ty = 43 if low else 36
    if k == "wren":
        ty = 23
    if k in ["downy", "zebra", "hairy", "flicker"]:
        ty = 46
    if k in ["stripe", "nuthatch"]:
        ty = 32
    if pose == "flick":
        ty -= 4
    tip = (
        11 if k in ["nuthatch", "stripe", "dove", "tit", "finch", "gold", "gros", "sparrow", "bluetit"] else 6
    )
    t.p(tone(w, -0.38), tip, ty, 23, 31, 26, 35, tip + 3, ty + 4, tip + 2, ty + 3)
    t.l(tone(w, 0.09), tip, ty, 23, 31, 22, 32, tip + 2, ty + 1)
    t.l(tone(w, -0.18), tip + 3, ty + 3, 23, 34)
    if k in ["chick", "chest", "junco", "jay", "scrub", "mountain", "white", "gold"]:
        t.l("W", tip, ty, tip + 2, ty + 3, tip + 5, ty + 3)
    if k == "jay":
        t.l("K", tip + 4, ty - 1, tip + 6, ty + 1)
        t.l("K", tip + 8, ty - 3, tip + 10, ty - 1)
    body = blank()
    d = Pen(body)
    d.p(tone(b, -0.13), 16, 36, 23, 26, 30, 21, 42, 22, 43, 28, 41, 34, 37, 38, 33, 40, 26, 40, 21, 38)
    d.p(tone("W", -0.04), 17, 36, 25, 29, 39, 30, 38, 35, 34, 38, 29, 39, 25, 39)
    d.p(b, 28, 24, 39, 20, 42, 23, 43, 28, 41, 33, 39, 35, 36, 36, 35, 37, 31, 37, 28, 35)
    d.p(tone(b, 0.23), 37, 24, 41, 25, 42, 28, 40, 33, 37, 34, 38, 32, 34, 33)
    if k in [
        "robin",
        "euro",
        "junco",
        "finch",
        "towhee",
        "rose",
        "pied",
        "chick",
        "tit",
        "great",
        "bluetit",
        "chest",
    ]:
        base = {
            "chick": "E",
            "tit": "A",
            "chest": "U",
            "great": "Y",
            "bluetit": "Y",
            "junco": "W",
            "finch": "E",
        }.get(k, b)
        d.p(base, 21, 36, 26, 28, 33, 28, 36, 33, 34, 36, 29, 38, 25, 38)
    if k in ["streak", "siskin", "finch", "redpoll", "flicker", "rust", "zebra", "great", "starling"]:
        if k == "great":
            d.p("K", 40, 25, 42, 26, 40, 32, 36, 36, 34, 37, 37, 33)
        elif k != "zebra":
            for i, j in [(32, 33), (34, 31), (34, 35), (29, 36), (38, 29), (39, 32), (36, 34)]:
                d.l("W" if k == "starling" else tone(b, -0.4), i, j, i - 1, j + 1)
    d.p(c, 15, 35, 19, 29, 24, 25, 30, 21, 35, 22, 33, 30)
    d.l(tone(c, 0.48), 18, 31, 24, 25, 30, 22)
    head = blank()
    h = Pen(head)
    h.p(a, 27, 24, 27, 20, 29, 16, 32, 14, 37, 14, 41, 16, 43, 19, 43, 24, 41, 27, 34, 29)
    h.p(tone(a, 0.25), 28, 20, 29, 16, 32, 14, 37, 14, 40, 16, 34, 15, 31, 17)
    h.b(tone(a, 0.48), 32, 15, 3, 1)
    if k in ["cardinal", "tit", "jay"]:
        h.p(a, 28, 19, 29, 15, 26, 10, 31, 11, 39, 15, 36, 17)
        h.p(tone(a, 0.31), 26, 10, 32, 11, 37, 14, 32, 13, 29, 13)
        h.l(tone(a, -0.21), 28, 16, 29, 13, 31, 15)
    if k in [
        "chick",
        "mountain",
        "chest",
        "bluetit",
        "great",
        "nuthatch",
        "stripe",
        "scrub",
        "jay",
        "sparrow",
        "downy",
        "hairy",
        "acorn",
        "myna",
    ]:
        h.p("W", 27, 21, 32, 21, 36, 20, 42, 22, 39, 24, 36, 25, 31, 25)
        h.l(tone("W", -0.13), 28, 22, 32, 24, 35, 24)
        if k in ["great", "chick", "mountain", "chest", "sparrow", "bluetit"]:
            h.p("K", 35, 25, 41, 23, 43, 23, 43, 27, 39, 29, 37, 27)
        if k == "bluetit":
            h.l("W", 27, 18, 34, 17, 40, 17, 42, 18)
            h.l("J", 28, 20, 41, 20)
        if k == "sparrow":
            h.p("U", 27, 22, 29, 16, 36, 18, 33, 20)
            h.b("K", 36, 19, 7, 3)
        if k == "jay":
            h.l("K", 30, 21, 34, 26, 39, 28, 42, 27)
            h.l("K", 31, 21, 34, 25, 40, 27)
            h.l("K", 32, 19, 42, 21)
    if k in [
        "stripe",
        "mountain",
        "wren",
        "white",
        "rust",
        "goldcrown",
        "downy",
        "hairy",
        "flicker",
        "streak",
    ]:
        h.l("W", 27, 19, 34, 17, 41, 18)
        h.l("W", 28, 20, 34, 18, 39, 18)
        h.l("K", 28, 21, 40, 20, 42, 21)
        if k in ["white", "goldcrown"]:
            h.b("Y" if k == "goldcrown" else "W", 31, 14, 7, 2)
    if k in ["downy", "hairy", "zebra", "acorn"]:
        if k == "zebra":
            h.p("E", 28, 19, 32, 16, 39, 16, 42, 18, 43, 25, 39, 27, 32, 25)
        else:
            h.b("R", 27, 17, 4, 4)
            h.l("K", 30, 25, 36, 23, 42, 23)
            h.l("K", 31, 26, 36, 24, 41, 23)
    if k in ["cardinal", "redface", "euro"]:
        h.p(
            {"cardinal": "K", "redface": "R", "euro": "A"}[k],
            35,
            21,
            38,
            18,
            42,
            18,
            43,
            20,
            43,
            26,
            40,
            29,
            37,
            26,
        )
    if k == "gold" and a == "K":
        h.p("Y", 27, 23, 27, 17, 34, 14, 36, 17, 40, 20, 43, 23, 41, 27, 36, 28)
    if k in ["collar", "parrot", "pigeon"]:
        h.l("K", 28, 23, 32, 26, 36, 27)
    if k == "tit":
        h.b("K", 41, 18, 2, 3)
    if k == "ring":
        h.b("W", 36, 18, 6, 6)
    if k == "myna":
        h.b("Y", 35, 19, 7, 4)
    if k == "redpoll":
        h.b("B", 28, 17, 10, 7)
    if k in ["robin", "flicker", "black", "myna", "starling", "euro"]:
        bill = "A"
    elif k == "cardinal":
        bill = "A" if a == "R" else "K"
    elif k in ["finch", "junco", "gold", "gros", "dove", "rose", "parrot", "siskin", "rust"]:
        bill = "E"
    else:
        bill = "X"
    if k in [
        "cardinal",
        "rose",
        "gros",
        "gold",
        "finch",
        "sparrow",
        "redpoll",
        "rust",
        "siskin",
        "junco",
        "white",
        "parrot",
        "goldcrown",
    ]:
        h.p(tone(bill, -0.32), 43, 20, 48, 22, 44, 25, 42, 24)
        h.p(bill, 43, 19, 45, 20, 48, 22, 43, 22)
        h.l(tone(bill, 0.55), 43, 20, 45, 20, 46, 21)
        if k == "parrot":
            h.p("R", 43, 19, 46, 20, 47, 22, 46, 25, 45, 22, 43, 22)
    else:
        end = 51 if k in ["hairy", "stripe", "nuthatch", "zebra", "flicker"] else 48
        h.p(tone(bill, -0.37), 43, 20, end, 22, 43, 24)
        h.l(tone(bill, 0.46), 43, 20, end, 22)
        h.l(bill, 43, 21, end - 1, 22)
    plumage.marks(species, k, h, d, t)
    if pose != "blink":
        h.b(tone(a, 0.4), 37, 19, 4, 4)
        h.b("#171421", 37, 19, 4, 3)
        h.b("#171421", 38, 18, 2, 5)
        h.b("#ffffff", 38, 19, 1, 1)
        h.b("#84493b", 39, 21, 1, 1)
    else:
        h.l("#171421", 37, 20, 38, 21, 40, 21, 41, 20)
        h.l(tone(a, 0.5), 38, 22, 40, 22)
    if pose == "look":
        head = head.rotate(14, center=(33, 24))
    if pose == "peck":
        head = head.rotate(-42, center=(33, 24)).transform(
            head.size, Image.Transform.AFFINE, (1, 0, -3, 0, 1, -5)
        )
    body.alpha_composite(head)
    wing = blank()
    g = Pen(wing)
    g.p(tone(w, -0.42), 12, 37, 18, 32, 23, 26, 28, 24, 32, 25, 34, 28, 33, 31, 29, 34, 23, 36, 17, 37)
    g.p(w, 14, 36, 20, 30, 24, 26, 28, 24, 32, 25, 33, 28, 31, 31, 23, 34)
    g.p(tone(w, 0.27), 18, 33, 23, 27, 28, 24, 31, 25, 27, 26, 25, 29)
    for n in range(3):
        g.l(tone(w, -0.35), 16 + n * 3, 35, 22 + 3 * n, 31)
        g.l(tone(w, 0.21), 16 + n * 3, 36, 22 + 3 * n, 32)
    if k in [
        "chick",
        "chest",
        "mountain",
        "great",
        "bluetit",
        "gold",
        "redface",
        "white",
        "finch",
        "stripe",
        "bar",
        "scrub",
        "pied",
        "rose",
        "gros",
        "siskin",
        "redpoll",
        "jay",
        "acorn",
        "starling",
        "rust",
        "sparrow",
        "goldcrown",
        "towhee",
        "pigeon",
    ]:
        band = "Y" if k in ["redface", "siskin"] else ("K" if k == "pigeon" else "W")
        g.l(band, 21, 30, 26, 30, 30, 28)
        g.l(band, 18, 33, 23, 33, 27, 32)
        if k in ["jay", "pied", "rose", "gros", "redface"]:
            g.p(band, 20, 32, 23, 29, 28, 29, 30, 30, 28, 32)
            g.l("K", 22, 27, 28, 27)
            g.l(tone(w, 0.5), 25, 26, 29, 25)
    if k == "redwing":
        g.p("R", 23, 27, 28, 24, 32, 25, 32, 28, 28, 29)
        g.l("Y", 23, 27, 28, 29, 32, 28)
    if k in ["downy", "hairy", "zebra", "flicker", "wren", "starling", "dove", "streak", "towhee"]:
        for x, y in [(20, 32), (18, 34), (23, 33), (22, 30), (25, 28), (26, 31), (29, 27), (29, 30)]:
            g.b("K" if k in ["dove", "streak", "wren", "flicker"] else "W", x, y, 2, 1)
        if k in ["downy", "hairy"]:
            g.l("W", 19, 29, 24, 25, 29, 24)
        if k == "zebra":
            for x in [19, 22, 25]:
                g.l("W", x, 32, x + 6, 27)
    if k == "cardinal":
        g.l(tone("R", 0.18), 18, 33, 24, 27, 29, 26)
        g.l(tone("R", 0.16), 22, 32, 29, 29, 32, 29)
        g.l("D", 22, 33, 28, 31)
    plumage.wing_marks(species, k, g)
    if pose in ["up", "down"]:
        wing = wing.rotate(-75 if pose == "up" else 46, center=(31, 28))
    if pose in ("hover1", "hover2"):
        wing = wing.rotate(-105 if pose == "hover1" else -28, center=(31, 28))
    body.alpha_composite(wing)
    im.alpha_composite(tail)
    if pose == "peck":
        body = body.rotate(-17, center=(29, 32))
    im.alpha_composite(body)
    im = outlined(im)
    f = Pen(im)
    if pose not in ["up", "down", "hover1", "hover2"]:
        for x in (27, 34):
            f.l(INK, x, 39, x - 1, 42, x, 44, x + 4, 44)
            f.l(INK, x + 1, 39, x, 42, x + 1, 44, x - 2, 44)
            f.l("#c97c49", x, 40, x, 42, x + 1, 43, x + 3, 43)
    return im


@lru_cache(48)
def tray(food="s", full=3, season="normal"):
    rng = Random(71)
    im = blank(96, 60)
    d = Pen(im)
    d.p("#64372b", 12, 43, 84, 43, 80, 51, 17, 51)
    d.b("#99603a", 18, 50, 62, 2)
    d.b("#61332a", 20, 52, 58, 1)
    for x in [19, 73]:
        d.p("#8d4830", x, 51, x + 6, 51, x + 4, 54, x, 54)
        d.b("#d68b47", x, 52, 2, 2)
    d.p("#ffcd76", 8, 44, 13, 39, 82, 39, 88, 44)
    d.p("#61352a", 11, 44, 15, 40, 80, 40, 85, 44)
    d.b("#9d5331", 8, 44, 81, 6)
    d.b("#d1823d", 8, 45, 81, 4)
    d.b("#f0a349", 8, 45, 81, 2)
    d.b("#ffdc83", 8, 44, 81, 1)
    for n in range(17):
        x = rng.randrange(10, 83)
        d.b(rng.choice(["#b76537", "#e69344", "#f7b753"]), x, rng.randrange(46, 50), rng.randrange(2, 7), 1)
    d.l("#76432a", 31, 47, 36, 47, 37, 48, 44, 48, 47, 47, 52, 47)
    d.l("#f5b658", 36, 46, 40, 47, 44, 47)
    d.b("#ffdf8e", 28, 44, 7, 1)
    for x in [14, 79]:
        d.b("#72392e", x, 44, 5, 7)
        d.b("#e4893e", x + 1, 44, 3, 6)
        d.b("#ffc764", x + 1, 44, 3, 2)
        d.b("#3a2924", x + 1, 46, 3, 3)
        d.b("#ffcf56", x + 1, 46, 2, 2)
        d.b("#fffaaf", x + 1, 46, 1, 1)
    if food != "-" and full:
        colors = {
            "s": ["#252333", "#4b4243", "#f5cd89", "#d3914b", "#2e2229"],
            "n": ["#211f26", "#654539", "#302938", "#958070"],
            "t": ["#efc889", "#fff4bc", "#c78850", "#ffffd3"],
            "m": ["#b76936", "#f5b549", "#ddb879", "#df7a47"],
        }[food]
        for i in range(2 + full * 2):
            for j in range(7 + i * 2):
                x = 65 + rng.randint(-i - 4, i + 4)
                y = 43 - i
                d.l(rng.choice(colors), x, y, x + rng.randrange(1, 3), y - rng.randint(0, 1))
        for i in range(full * 5):
            x = rng.randint(23, 77)
            d.l(rng.choice(colors), x, 42, x + 1, 41)
    # Ivy twining around one edge, with a few berries.
    d.l("#463331", 9, 46, 15, 40, 10, 33)
    d.l("#536622", 23, 52, 20, 48, 13, 45, 10, 38)

    def leaf(x, y, sx, sy):
        def plot(c, points):
            d.p(c, *[v for i, j in points for v in (x + i * sx, y + j * sy)])

        plot("#204934", [(0, 0), (0, 4), (3, 7), (6, 7), (7, 8), (7, 4), (4, 1)])
        plot("#559045", [(0, 0), (0, 4), (3, 6), (6, 7), (4, 3)])
        plot("#a4bf43", [(0, 0), (0, 2), (2, 4), (5, 6)])
        d.b("#d3dc56", x, y, 1, 1)

    leaf(11, 31, 1, 1)
    leaf(4, 36, 1, 1)
    leaf(23, 34, -1, 1)
    leaf(6, 50, 1, -1)
    leaf(15, 55, 1, -1)
    leaf(30, 52, -1, -1)
    leaf(23, 41, -1, 1)
    for x, y in [(11, 41), (15, 39), (15, 44)]:
        d.b("#5f2e29", x - 1, y, 5, 4)
        d.b("#d63824", x, y, 3, 3)
        d.b("#ffb45a", x, y, 2, 1)
    if season == "snow":
        for x, y, z in [(10, 39, 11), (22, 43, 14), (76, 42, 9), (4, 35, 5), (15, 32, 2)]:
            d.b("#aac5da", x, y, z, 2)
            d.b("ffffff", x + 1, y - 1, z - 1, 2)
    return outlined(im)


def at_size(im, width):
    return im.resize((width, round(width * im.height / im.width)), Image.Resampling.NEAREST)


def scene(
    species=None,
    food="s",
    full=3,
    pose="still",
    winter=False,
    season="normal",
    dx=0,
    dy=0,
    zoom=2,
    covered=False,
):
    bg = at_size(tray(food, full, season), 96 * zoom).copy()
    if species:
        s = BIRDS[species]
        frame = at_size(bird(species, pose, winter), round(s.size * (0.87 if covered else 1.24) * zoom))
        x = round((42 + dx) * zoom - frame.width * 30 / 62)
        y = round((44 + dy) * zoom - frame.height * 44 / 55)
        bg.alpha_composite(frame, (x, y))
    return bg
