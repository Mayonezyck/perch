"""Field marks applied before head, wing and tail poses are articulated."""


def marks(key, k, h, d, t):
    if key in ("Cistothorus palustris", "Parkesia motacilla"):
        h.l("W", 27, 17, 37, 16, 42, 17)
        h.l("K", 28, 20, 36, 18)
    elif key == "Cistothorus stellaris":
        h.l("E", 31, 14, 36, 15, 42, 18)
    elif key == "Vireo olivaceus":
        h.l("K", 29, 17, 36, 15, 42, 17)
        h.b("C", 32, 14, 5, 2)
    elif key == "Setophaga fusca":
        h.l("A", 27, 18, 35, 16, 41, 17)
        h.p("S", 33, 25, 38, 23, 43, 24, 40, 29, 37, 29)
    elif key == "Pooecetes gramineus":
        h.b("W", 36, 18, 6, 6)
        t.l("W", 4, 37, 17, 34)
    elif key == "Myiarchus cinerascens":
        h.p("G", 27, 20, 33, 17, 41, 17, 41, 23, 32, 25)
        h.l("E", 29, 25, 39, 27)
    elif key == "Corvus corone":
        h.b("K", 42, 20, 7, 3)
    elif key == "Aphelocoma woodhouseii":
        d.b("G", 34, 29, 5, 3)
    elif key == "Spilopelia chinensis":
        h.b("K", 27, 19, 7, 5)
        for x in (28, 30, 32):
            h.dot("W", x, 20)
            h.dot("W", x + 1, 22)
    elif key == "Pheucticus melanocephalus":
        h.p("F", 43, 19, 49, 22, 43, 25)
    if k in ("wax", "kingfisher", "road"):
        c = {"wax": "B" if key.endswith("cedrorum") else "G", "kingfisher": "C", "road": "B"}[k]
        h.p(c, 28, 21, 22, 12, 33, 15, 38, 15, 37, 18)
        h.l("E", 23, 13, 33, 15)
    if k in ("mask", "wax", "bib", "meadow", "lark", "cactus", "road", "kingbird", "kingfisher", "rump"):
        h.l("W", 28, 18, 35, 16, 41, 17)
        h.p("K", 27, 20, 37, 18, 43, 20, 43, 22, 36, 22, 30, 23)
        h.l("W", 28, 22, 33, 23, 39, 23)
    if k in ("bib", "wax", "phoebe", "rump"):
        h.p("K", 34, 25, 43, 23, 42, 27, 39, 30)
    if k == "mask" and key == "Estrilda astrild":
        h.b("R", 30, 19, 13, 3)
        h.p("R", 43, 20, 49, 22, 43, 24)
    if k in ("meadow", "lark"):
        h.p("Y", 32, 23, 41, 24, 42, 26, 38, 29, 33, 27)
        d.p("K", 30, 26, 38, 30, 42, 26, 39, 34, 35, 32)
        h.l("Y", 32, 17, 40, 17)
        d.l("B", 30, 35, 28, 37)
        if k == "lark":
            h.p("K", 28, 17, 27, 12, 33, 16)
    if k in ("cactus", "thrush", "road", "curve", "necklace"):
        for x, y in ((34, 30), (39, 29), (38, 33), (32, 34), (34, 36), (29, 36), (41, 31)):
            d.b("B" if k == "thrush" else "K", x, y, 1, 2)
        if k == "cactus":
            h.l("W", 28, 18, 39, 16, 43, 18)
            h.p("K", 34, 25, 40, 26, 42, 24, 40, 29, 35, 30)
    if k in ("honey", "curve", "cactus"):
        color = "P" if key == "Drepanis coccinea" else "K"
        h.p(color, 43, 20, 49, 21, 53, 24, 54, 28, 51, 25, 48, 23, 43, 23)
        if k == "honey":
            h.l(color, 53, 26, 54, 30, 53, 32)
    if k == "hummer":
        gorget = {
            "Archilochus colubris": "d51e48",
            "Archilochus alexandri": "542579",
            "Calypte anna": "eb397b",
            "Calypte costae": "813abb",
            "Selasphorus platycercus": "ee417a",
            "Cynanthus latirostris": "1451a1",
            "Selasphorus calliope": "cc3061",
            "Eugenes fulgens": "16aa86",
        }.get(key, "ef6727")
        h.p(gorget, 30, 23, 38, 24, 42, 23, 42, 28, 37, 31, 33, 27)
        h.l("ffc8b0", 33, 25, 36, 27, 39, 26)
        h.l("W", 31, 21, 34, 20)
        h.l("K", 43, 21, 59, 21)
        h.l("X", 43, 22, 55, 22)
        d.p("I", 26, 38, 34, 31, 32, 36)
    if k == "kingfisher":
        h.p("K", 43, 20, 60, 22, 43, 24)
        h.l("G", 43, 20, 58, 22)
        h.l("W", 28, 23, 35, 27, 42, 26)
        d.l("C", 32, 28, 39, 31, 42, 29)
    if k == "kinglet":
        h.b(
            "R" if key.startswith("Corthylio") else "A" if key.startswith("Leiothlypis") else "Y",
            32,
            14,
            6,
            2,
        )
        h.b("W", 36, 18, 6, 6)
        if key.startswith("Regulus"):
            h.l("K", 30, 16, 40, 16)
            h.l("W", 29, 18, 38, 17)
    if k == "bobolink":
        h.p("F", 27, 19, 31, 15, 35, 15, 32, 20, 28, 21)
    if k == "rump":
        h.l("Y", 32, 15, 37, 15)
        d.b("Y", 36, 29, 4, 4)
        t.b("Y", 14, 32, 6, 4)
    if k == "parula":
        d.l("U", 32, 29, 39, 30, 42, 28)
    if k in ("shama", "magpie", "scissor", "swallow", "grackle", "road"):
        t.p("K", 20, 34, 2, 44, 10, 34, 19, 30)
        if k in ("swallow", "scissor"):
            t.p("K", 18, 33, 1, 24, 15, 30)
        if k in ("magpie", "shama"):
            t.l("T" if k == "magpie" else "W", 4, 41, 18, 32)
        if k == "road":
            t.l("E", 2, 30, 15, 34)
            h.b("S", 29, 21, 3, 2)
            h.p("B", 43, 20, 53, 23, 43, 23)
    if k == "hood":
        h.p("Y", 30, 20, 36, 16, 42, 18, 42, 23, 32, 24)
    if k == "cap":
        h.p("K", 29, 17, 33, 14, 40, 15, 41, 18)
    if k == "jaygray":
        h.p("X", 26, 21, 30, 15, 35, 14, 33, 20, 29, 24)
    if k == "rosy":
        h.b("K", 36, 15, 6, 4)
    if k == "zebradove":
        for y in range(22, 28, 2):
            h.l("B", 28, y, 36, y + 1)
    if key == "Hirundo rustica":
        h.b("U", 39, 16, 3, 3)
        h.p("U", 34, 23, 42, 22, 42, 25, 39, 28)
    if key == "Ixoreus naevius":
        h.l("A", 28, 19, 36, 17, 41, 18)
        d.l("K", 30, 28, 39, 31, 42, 29)
    if key == "Paroaria coronata":
        h.p("R", 28, 20, 27, 10, 38, 16, 42, 20, 43, 26, 37, 30, 29, 24)
    if key == "Pycnonotus jocosus":
        h.b("R", 33, 21, 3, 3)
        h.b("W", 36, 23, 5, 2)
    if key == "Padda oryzivora":
        h.b("W", 29, 21, 7, 4)
        h.p("P", 43, 19, 49, 21, 43, 25)
    if key in ("Pica nuttalli", "Paroaria capitata", "Cardinalis sinuatus", "Leiothrix lutea"):
        h.p("R" if key.startswith("Leiothrix") else "Y", 43, 20, 49, 22, 43, 24)
    if key.startswith(("Picoides", "Sphyrapicus")):
        h.b("Y" if key.startswith("Picoides") else "R", 31, 14, 8, 3)
        h.l("W", 28, 18, 41, 17)
    if key == "Setophaga aestiva":
        for x, y in ((35, 30), (37, 32), (33, 34)):
            d.l("U", x, y, x - 1, y + 2)
    if key == "Setophaga pensylvanica":
        d.l("U", 34, 30, 29, 36)
    if key == "Setophaga ruticilla":
        d.b("S", 34, 29, 5, 4)
        t.l("S", 4, 38, 15, 35)
    if key in ("Agapornis roseicollis", "Amazona viridigenalis", "Psittacara erythrogenys"):
        h.p("E", 43, 19, 46, 20, 47, 22, 46, 25, 45, 22, 43, 22)
    if key == "Auriparus flaviceps":
        d.l("Y", 34, 27, 39, 30, 42, 27)


def wing_marks(key, k, g):
    if key == "Zenaida asiatica":
        g.l("W", 16, 34, 22, 34, 32, 29)
    if key == "Pipilo erythrophthalmus":
        g.p("K", 17, 33, 25, 26, 32, 26, 31, 31, 23, 35)
        g.l("W", 18, 33, 22, 33, 27, 32)
    if key == "Tangara sayaca":
        g.l("C", 16, 35, 23, 31, 30, 30)
    if key == "Cistothorus palustris":
        g.l("W", 20, 29, 26, 26, 31, 26)
    if k in ("meadow", "lark", "cactus", "thrush", "road", "curve", "zebradove"):
        for x, y in ((20, 32), (24, 30), (27, 28), (24, 34), (28, 32), (31, 30)):
            g.b("E", x, y, 2, 1)
    if k in ("rump", "kinglet", "parula", "kingfisher", "mask", "meadow", "bobolink"):
        g.l("W", 21, 30, 26, 30, 30, 28)
        g.l("W", 18, 33, 23, 33, 27, 32)
    if k == "magpie":
        g.p("W", 22, 29, 27, 25, 32, 25, 33, 29, 29, 30, 23, 30)
        g.l("T", 16, 35, 23, 32, 29, 32)
    if k == "wax":
        g.b("R", 26, 30, 2, 2)
        g.l("W", 22, 31, 25, 31)
    if k == "redstart":
        g.p("S", 20, 31, 26, 28, 30, 28, 28, 30, 22, 33)
    if k == "verdin":
        g.b("U", 28, 25, 4, 3)
    if k == "hummer":
        g.p("H", 12, 37, 24, 26, 30, 25, 32, 28)
        g.l("I", 16, 34, 25, 27, 31, 26)
    if key == "Passerina caerulea":
        g.l("U", 19, 32, 24, 32, 30, 29)
