"""Lot 4, second half (DND-anc, docs/plan_interieurs.html group C2, the generic interiors): a village house (three dresses), a village
chapel (two), a town temple and a village forge. Each one sketch and ONE grid, painted in its "styles"; their doors out lead back where
the party came in ("@retour"). Built by tools/build_interior_maps.py, on lot 4's budget."""
from build_contract_maps import thing, runs

L, THINGS, DOORS, EN = {}, {}, [], {}
MARKS = {}


def _plan(fill: str, rects: list) -> list[str]:
    """A 24x16 sketch: a fill character, then rectangles (char, x0, y0, x1, y1), both ends included, laid in order."""
    g = [[fill] * 24 for _ in range(16)]
    for ch, x0, y0, x1, y1 in rects:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = ch
    return ["".join(r) for r in g]


# ================= the sketches =================
# ops: ("r", colour, x0, y0, x1, y1) a rectangle in squares (x1, y1 excluded) ; ("d", colour, cx, cy, rx[, ry]) a disc

L["maison_villageoise"] = {
    "sketch": _plan(".", [("w", 0, 0, 23, 0), ("w", 0, 0, 0, 14), ("w", 23, 0, 23, 14), ("w", 0, 14, 3, 14), ("w", 20, 14, 23, 14), (".", 21, 14, 21, 14),
                          ("r", 0, 15, 23, 15), ("g", 2, 1, 8, 3),
                          ("#", 4, 5, 19, 14), ("f", 5, 6, 12, 13), ("b", 14, 6, 18, 13), ("f", 13, 9, 13, 10), (".", 9, 5, 10, 5), ("f", 8, 14, 8, 14)]),
    "pal": {".": (118, 124, 78), "w": (128, 124, 114), "g": (84, 64, 42), "#": (58, 54, 50), "f": (132, 120, 104), "b": (140, 104, 70), "r": (150, 140, 120)},
    "ops": [("r", (96, 90, 84), 5, 8, 6, 11), ("r", (232, 130, 40), 5.15, 8.6, 5.85, 10.4),
            ("r", (100, 66, 40), 8, 9, 11, 11), ("r", (122, 86, 52), 8, 8.5, 11, 8.85), ("r", (122, 86, 52), 8, 11.15, 11, 11.5),
            ("r", (86, 58, 36), 6, 6, 9, 6.7), ("d", (96, 66, 40), 12.45, 12.5, .4),
            ("r", (70, 46, 28), 16, 6, 19, 8), ("r", (196, 176, 112), 17, 11, 19, 13), ("d", (130, 96, 60), 15, 12.5, .45),
            ("r", (140, 100, 60), 14, 1, 18, 2.3), ("d", (96, 66, 40), 10.5, 4.4, .42), ("d", (150, 110, 70), 19.6, 3.4, .4)],
    "prompt": "A small village house seen from straight above with its roof removed, by day, and its little walled yard. The house (dark walls) "
              "fills the lower middle of the picture: two rooms. The bigger room on the left is the living room: in its left wall a wide stone "
              "fireplace with a small fire burning (the orange block), a heavy wooden table with a bench on each side in the middle (brown "
              "block and its two thin bars), a dresser with bowls and jugs against its top wall, a water barrel by the front door; the front "
              "doorway is in the bottom wall, left of the middle, and opens onto a strip of village lane along the bottom edge of the picture. "
              "A back doorway in the top wall, exactly above the left end of the table, leads to the yard. The inner wall between the two rooms "
              "has a clear open doorway in its middle, a real gap one walks through (the floor-coloured gap in the plan), which leads to the "
              "small bedroom on the right: a "
              "traditional box bed, a big wooden cupboard bed with sliding panels, against its top wall (the dark brown block), a straw "
              "mattress on the floor in its bottom right corner (pale yellow block), a spinning wheel. Above the house: the back yard, enclosed by "
              "a low dry-stone wall along the top, left and right edges; a vegetable garden of dark soil in rows on the left (dark brown block), "
              "a stack of split firewood logs on the right (brown block), a rain barrel by the back door, a chopping block with an axe. Narrow "
              "grassy strips run down both sides of the house to the lane; a small gap in the low wall bottom right.",
    "styles": {"": "Dress it as a fishermen's house of a rocky sea coast: walls of rough grey granite blocks, a floor of grey slate flags, a "
                   "granite fireplace, the box bed of dark carved oak, fishing nets drying on the yard wall, a lobster pot by the back door, "
                   "cabbages and onions in the garden, sea pinks and wiry grass, a lane of grey cobbles.",
               "b": "Dress it as a shepherds' house of a high mountain village: walls of thick round larch logs on a fieldstone base, a floor of "
                    "wide pale pine planks, a fireplace of rough fieldstones, the box bed of pale pine, sheepskins on the bench, patches of old "
                    "snow in the yard, a dry-stone wall of grey mountain rock, the lane of packed earth and gravel.",
               "c": "Dress it as a farmhouse of a green lowland valley: half-timbered walls of dark oak beams with pale lime-washed wattle and "
                    "daub, a floor of red terracotta tiles, a brick fireplace, the box bed of honey-coloured oak, a vegetable garden with leeks "
                    "and cabbages, the yard closed by a low wattle fence, a dirt lane with cart ruts and puddles. The walls are seen exactly from their top, as thin strips, never their painted outer "
                    "faces. The inner wall between the living room and the bedroom MUST have an open doorway, a clear gap one square wide, "
                    "level with the table, in the middle of its height. The front doorway is a gap in the bottom wall directly below the "
                    "left end of the table; the back doorway a gap in the top wall directly above it."},
}

L["chapelle_de_village"] = {
    "sketch": _plan(".", [("w", 0, 0, 23, 0), ("w", 0, 0, 0, 14), ("w", 23, 0, 23, 14), ("w", 0, 14, 5, 14), ("w", 18, 14, 23, 14), ("r", 0, 15, 23, 15),
                          ("#", 6, 1, 17, 14), ("n", 7, 2, 16, 13), ("c", 7, 2, 16, 4), ("n", 11, 14, 12, 14), ("n", 6, 9, 6, 9),
                          ("#", 17, 2, 21, 6), ("s", 18, 3, 20, 5), ("s", 17, 4, 17, 4)]),
    "pal": {".": (110, 122, 74), "w": (128, 124, 114), "#": (62, 60, 58), "n": (150, 146, 138), "c": (176, 170, 160), "s": (136, 104, 72), "r": (150, 140, 120)},
    "ops": [("r", (226, 222, 212), 10, 2.2, 14, 3.1), ("d", (240, 190, 70), 9.5, 2.6, .25), ("d", (240, 190, 70), 14.5, 2.6, .25),
            ("r", (196, 190, 180), 7, 4.75, 17, 5),
            *[("r", (110, 76, 46), x, y + .2, x + 3, y + .75) for y in (6, 8, 10) for x in (8, 13)],
            ("d", (176, 174, 168), 8.5, 12.5, .5), ("r", (96, 66, 40), 14.2, 12.2, 15.8, 13),
            ("r", (90, 60, 36), 18, 3, 21, 3.6), ("r", (110, 76, 46), 19, 4.6, 20.6, 5.4),
            ("r", (158, 156, 150), 2, 2, 2.8, 3.3), ("r", (158, 156, 150), 4, 2, 4.8, 3.3), ("r", (158, 156, 150), 2, 6, 2.8, 7.3),
            ("r", (158, 156, 150), 4, 6, 4.8, 7.3), ("r", (158, 156, 150), 2, 11, 2.8, 12.3), ("r", (158, 156, 150), 19, 9, 19.8, 10.3),
            ("r", (158, 156, 150), 21, 9, 21.8, 10.3), ("r", (158, 156, 150), 19, 12, 19.8, 13.3), ("r", (158, 156, 150), 21, 12, 21.8, 13.3),
            ("r", (140, 138, 132), 20.3, 1.4, 20.7, 2), ("d", (90, 120, 60), 3.5, 9.5, .6)],
    "prompt": "A small village chapel seen from straight above with its roof removed, by day, in its little churchyard. The chapel (dark walls) "
              "stands in the middle, long from the bottom edge to near the top: a single nave with a floor of worn flagstones; at its top end, "
              "the choir, raised by one step (the paler band and its edge line), with a stone altar covered with a white cloth (the white "
              "block) and two tall candlesticks with lit candles; in the nave, three rows of wooden pews on each side of a central aisle (the "
              "brown bars); a round stone baptismal font near the bottom left; an offering box on a post at the bottom right. The main doorway "
              "is in the middle of the bottom wall, opening on a strip of village lane along the bottom edge. A small side doorway in the left "
              "wall opens onto the churchyard. On the right, against the top of the chapel, a small sacristy room with a plank floor, a "
              "vestment cupboard along its top wall and a small table, its doorway into the nave. Around the chapel, the churchyard of grass, "
              "closed by a low dry-stone wall along the top, left and right edges and along the lane: old gravestones and small crosses (the "
              "grey slabs), a bush on the left.",
    "styles": {"": "Dress it as a chapel of a rocky sea coast: walls of rough grey granite, a floor of granite flags polished by feet, pews of "
                   "dark weathered oak, an altar of granite, lichen-covered slate gravestones and granite crosses, wiry sea grass, a lane of grey "
                   "cobbles.",
               "b": "Dress it as a chapel of a green lowland valley: walls of pale cream limestone, a floor of red terracotta tiles, pews of "
                    "honey-coloured oak, an altar of white limestone, mossy limestone gravestones and iron crosses, lush green grass with "
                    "daisies, a dirt lane."},
}

L["temple_de_ville"] = {
    "sketch": _plan("#", [("n", 7, 1, 16, 12), ("i", 1, 1, 5, 12), ("s", 18, 1, 22, 5), ("o", 18, 7, 22, 12), ("d", 9, 1, 14, 3),
                          ("n", 6, 4, 6, 4), ("n", 6, 10, 6, 10), ("n", 17, 3, 17, 3), ("n", 17, 10, 17, 10), ("n", 11, 13, 12, 13),
                          ("p", 0, 14, 23, 15), ("#", 8, 5, 8, 5), ("#", 8, 8, 8, 8), ("#", 15, 5, 15, 5), ("#", 15, 8, 15, 8)]),
    "pal": {".": (196, 190, 178), "#": (66, 62, 60), "n": (196, 190, 178), "d": (214, 208, 196), "i": (150, 140, 120), "s": (136, 100, 70), "o": (150, 120, 90), "p": (176, 172, 162)},
    "ops": [("r", (232, 228, 220), 11, 1.05, 13, 1.9), ("r", (240, 236, 226), 10, 2.4, 14, 3.25),
            ("d", (240, 140, 40), 9.5, 2.5, .38), ("d", (240, 140, 40), 14.5, 2.5, .38),
            ("r", (130, 70, 60), 11, 4, 13, 12.6), ("d", (120, 160, 180), 12, 9, .8),
            *[("r", (204, 196, 170), 1.1, y + .1, 2.9, y + .9) for y in (1, 3, 5, 7, 9)],
            ("r", (110, 76, 46), 4, 4, 5, 8), ("d", (150, 150, 140), 4.5, 11, .4),
            ("r", (90, 60, 36), 18, 1, 23, 1.7), ("r", (110, 76, 46), 20, 3.5, 22, 4.3),
            ("r", (110, 76, 46), 18, 9, 21, 9.8), ("r", (90, 60, 36), 22, 7, 23, 9)],
    "prompt": "The inside of a large town temple of a kind and healing god, seen from straight above with its roof removed, by day, light "
              "falling in. The middle is the great nave (pale stone floor), with four thick round stone columns in two rows (the dark squares); "
              "at its top end, a raised stone dais (paler) with a white marble statue of a robed god with open hands on a pedestal (the white "
              "block at the top), and in front of it a long marble altar with offerings of bread, flowers and coins, between two bronze braziers "
              "with flames (the orange discs). A long red carpet runs down the middle of the nave from the altar to the main doorway, and on "
              "it, in the middle, a round basin of clear holy water with a stone rim (the blue disc). The main doorway is in the middle of the "
              "bottom wall and opens onto wide pale stone steps along the bottom edge of the picture. On the left, through two doorways, the "
              "infirmary: a long room with five narrow beds with white linen along its left wall (the pale bars), a long table with herbs, "
              "bandages, bowls and potion bottles, and a washing basin. On the right, top: the sacristy, plank floor, tall cupboards of "
              "vestments and silver along its top wall, a small table with candles; its doorway into the nave. On the right, bottom: the room "
              "of offerings, wooden floor, a long counter where a priest takes the payment for healing and blessings (the brown bar), shelves "
              "in its top right corner; its doorway into the nave.",
}

L["forge_de_village"] = {
    "sketch": _plan(".", [("#", 1, 0, 13, 8), ("f", 2, 1, 12, 8), ("#", 1, 8, 1, 8), ("#", 5, 8, 5, 8), ("#", 9, 8, 9, 8), ("#", 13, 8, 13, 8),
                          ("#", 15, 0, 22, 8), ("h", 16, 1, 21, 8), ("#", 15, 8, 15, 8), ("#", 22, 8, 22, 8), ("#", 19, 1, 19, 4),
                          ("w", 0, 9, 0, 15), ("w", 23, 0, 23, 15), ("w", 0, 15, 23, 15), ("w", 14, 0, 14, 0), ("w", 0, 0, 0, 8),
                          (".", 10, 15, 13, 15)]),
    "pal": {".": (132, 114, 88), "#": (60, 56, 52), "f": (86, 78, 70), "h": (176, 150, 96), "w": (110, 84, 56)},
    "ops": [("r", (124, 66, 50), 2, 1, 5, 3), ("r", (244, 124, 30), 2.7, 1.5, 4.3, 2.5), ("r", (96, 64, 42), 5, 1.1, 6.8, 2),
            ("d", (110, 80, 50), 7, 4.5, .5), ("r", (60, 62, 66), 6.25, 4.3, 7.75, 4.75), ("r", (62, 86, 96), 2, 5, 3, 7),
            ("r", (110, 76, 46), 9, 1, 13, 1.8), ("d", (40, 38, 36), 11.5, 6, .8),
            ("r", (150, 120, 70), 16, 1, 22, 1.8), ("r", (100, 70, 40), 16.4, 5, 18.6, 7.4),
            ("r", (116, 122, 120), 14.2, 10, 16.8, 10.8), ("d", (100, 70, 40), 4, 11.5, .6), ("d", (90, 80, 70), 8, 12.5, .45),
            ("r", (140, 100, 60), 1, 13, 4, 14.8), ("r", (70, 66, 60), 19, 12, 21, 13)],
    "prompt": "A village farrier's forge and its yard, seen from straight above with the roofs removed, by day. Top left: the smithy (dark "
              "walls on three sides, its front open on the yard between four thick wooden posts), a floor of black beaten earth and cinders: "
              "in its top left corner a big brick forge hearth with glowing coals and a flame (the orange block), a large leather bellows "
              "beside it, an iron anvil on a tree stump in the middle (dark grey block on the brown disc), a stone quenching trough of dark "
              "water against the left wall (the blue-grey block), a workbench along the top wall with hammers, tongs and horseshoes, a heap "
              "of charcoal in the bottom right corner (black disc). Top right: the shoeing stable, open on the yard too, a floor of straw, a "
              "hay rack along its top wall (the straw-coloured bar), a plank partition dividing two stalls at the top, and a heavy wooden "
              "shoeing frame of posts and beams for holding a horse (the brown block). Below: the yard of packed earth, closed by a wooden "
              "fence along the left, right and bottom edges, with a wide open gateway in the bottom fence just right of the middle; in the "
              "yard a long stone horse trough, an old cartwheel lying flat, a pile of old horseshoes, a stack of firewood bottom left, a few "
              "sacks of charcoal bottom right.",
}

EN.update({"La maison du village": "The village house", "La chapelle du village": "The village chapel", "Le temple de la ville": "The town temple",
           "La forge du village": "The village forge"})


# ================= corrected by looking at the paint =================
# a grid true for every painting of the place (each one looked at, square by square)

def _grid(fill: str, rects: list) -> list[str]:
    return _plan(fill, rects)


# --- the village chapel: base (granite, the coast) and "b" (limestone, the Val), same walls, doors, altar, pews and font
_g = _grid(".", [("o", 0, 0, 0, 14), ("o", 23, 0, 23, 14), ("o", 0, 14, 5, 14), ("o", 18, 14, 23, 14),
                 ("#", 6, 1, 17, 1), ("#", 6, 1, 6, 14), ("#", 17, 1, 17, 14), ("#", 6, 14, 17, 14), (".", 11, 14, 12, 14),
                 ("#", 17, 2, 21, 2), ("#", 21, 2, 21, 6), ("#", 17, 6, 21, 6), (".", 17, 4, 17, 4),
                 ("o", 10, 2, 13, 3), ("o", 18, 3, 20, 3), ("o", 20, 4, 20, 5),
                 ("o", 8, 6, 10, 10), ("o", 13, 6, 15, 10), ("o", 8, 12, 8, 12), ("o", 14, 12, 15, 12)])
L["chapelle_de_village"].update(sombre=False, arrivee="seuil de la chapelle",
    grid=_g,
    zones={"seuil de la chapelle": [11, 13], "nef": [11, 9], "allée": [12, 7], "devant l'autel": [12, 4], "chœur": [9, 3], "sacristie": [19, 4],
           "fonts baptismaux": [9, 12], "tronc des offrandes": [13, 12], "ruelle": [11, 15], "cimetière de l'ouest": [3, 8], "cimetière de l'est": [20, 10]},
    description="La chapelle du village, vue de haut sans son toit, de jour : une seule nef dallée, longue du sud au nord, entre deux murs de pierre "
                "épais (du granit gris sur la côte, du calcaire clair dans le Val) ; au nord, le chœur, une marche plus haut, l'autel couvert d'une nappe "
                "blanche et deux grands chandeliers aux cierges allumés ; dans la nef, de chaque côté de l'allée du milieu, les bancs de chêne en rangs ; "
                "au sud-ouest les fonts baptismaux, une cuve de pierre ronde, au sud-est le tronc des offrandes ; la porte au milieu du mur du sud donne "
                "sur la ruelle ; à l'est, contre le chœur, la petite sacristie planchéiée, son armoire aux habits et sa petite table, sa porte dans la nef ; "
                "tout autour, le cimetière, de l'herbe, des tombes et de petites croix, fermé par un muret de pierres sèches.",
    decor=[
        ("murs de pierre de la nef", runs(_g, "#", but={(x, y) for x in range(17, 22) for y in range(2, 7) if not (x == 17 and y in (2, 3, 5, 6))}),
         "de la pierre épaisse ; sans toit sur l'image"),
        ("murs de la sacristie", [[18, 2, 21, 2], [21, 3, 21, 5], [18, 6, 21, 6]], ""),
        ("autel", [[10, 2, 13, 3]], "une table de pierre sous une nappe blanche, deux chandeliers : on y monte (terrain difficile), on s'abrite derrière, accroupi"),
        ("bancs de la nef", [[8, 6, 10, 10], [13, 6, 15, 10]], "des rangs de bancs de chêne : on les enjambe (terrain difficile), on se couche derrière (abri à moitié)"),
        ("fonts baptismaux", [[8, 12, 8, 12]], "une cuve de pierre ronde pleine d'eau bénite"),
        ("tronc des offrandes", [[14, 12, 15, 12]], "un tronc de bois ferré sur son pied, quelques pièces de cuivre dedans"),
        ("armoire aux habits", [[18, 3, 20, 3]], "les habits du prêtre, des cierges neufs, le registre des baptêmes"),
        ("petite table de la sacristie", [[20, 4, 20, 5]], "un calice d'étain, une burette"),
        ("muret du cimetière", [[0, 0, 0, 14], [23, 0, 23, 14], [1, 14, 5, 14], [18, 14, 22, 14]], "des pierres sèches à hauteur de hanche : on l'enjambe (terrain difficile)"),
        ("tombes du cimetière", [[1, 0, 5, 13], [18, 7, 22, 13]], "des pierres tombales et de petites croix ; on s'accroupit derrière une tombe (abri à moitié)"),
        ("ruelle", [[0, 15, 23, 15]], ""),
    ])
THINGS["chapelle_de_village"] = [
    thing("porte de la chapelle", "porte", (11, 14), etat="ouverte", taille=(2, 1), note="deux battants de chêne ; le prêtre la ferme à la nuit"),
    thing("porte de la sacristie", "porte", (17, 4), note="une petite porte de chêne ; le prêtre en garde la clé"),
    thing("autel", "autel", (10, 2), taille=(4, 2), peint=True, note="la nappe blanche, deux chandeliers, un livre de prières"),
    thing("fonts baptismaux", "bassin", (8, 12), peint=True, note="de l'eau bénite : une fiole s'y remplit"),
    thing("chandelier du nord-ouest", "torche", (9, 2), note="un grand chandelier de fer, ses cierges allumés"),
    thing("chandelier du nord-est", "torche", (14, 2), note="un grand chandelier de fer, ses cierges allumés"),
    thing("coffre de la sacristie", "coffre", (18, 5), etat="verrouillé", note="l'argenterie de la chapelle : un calice d'argent, deux patènes (environ vingt-cinq pièces d'or en tout)"),
]
L["chapelle_de_village"]["sorties"] = [{"nom": "porte de la chapelle", "en": "the chapel door", "cases": [[11, 14], [12, 14]], "vers": "@retour", "dedans": [11, 13]}]

# --- the town temple: one painting
_g = _grid("#", [("i", 1, 1, 5, 12), ("n", 7, 1, 16, 12), ("s", 18, 1, 22, 5), ("q", 18, 7, 22, 12), (".", 0, 14, 23, 15),
                 (".", 6, 4, 6, 4), (".", 6, 10, 6, 10), (".", 17, 4, 17, 4), (".", 17, 10, 17, 10), (".", 11, 13, 12, 13),
                 ("o", 1, 1, 3, 1), ("o", 1, 3, 3, 3), ("o", 1, 5, 3, 5), ("o", 1, 7, 3, 7), ("o", 1, 9, 3, 9), ("o", 5, 1, 5, 1), ("o", 4, 4, 4, 7),
                 ("o", 1, 10, 2, 11), ("o", 3, 12, 4, 12),
                 ("#", 11, 1, 12, 2), ("o", 10, 3, 13, 3), ("#", 8, 5, 8, 5), ("#", 15, 5, 15, 5), ("#", 8, 8, 8, 8), ("#", 15, 8, 15, 8), ("#", 8, 11, 8, 11),
                 ("#", 15, 11, 15, 11), ("o", 11, 8, 12, 9),
                 ("o", 18, 1, 22, 1), ("o", 22, 2, 22, 5), ("o", 19, 7, 20, 7), ("o", 22, 7, 22, 8), ("o", 18, 9, 22, 9), ("o", 22, 10, 22, 11), ("o", 18, 12, 22, 12)])
_g = ["".join("." if c in "insq" else c for c in r) for r in _g]
L["temple_de_ville"].update(sombre=False, arrivee="entrée du temple",
    grid=_g,
    zones={"entrée du temple": [12, 12], "parvis": [12, 14], "nef": [12, 6], "devant l'autel": [12, 4], "bassin d'eau bénite": [10, 9],
           "infirmerie": [3, 6], "chevet des malades": [3, 8], "sacristie": [20, 3], "salle des offrandes": [20, 8], "derrière le comptoir": [20, 11]},
    description="Le temple de la ville, vu de haut sans son toit, de jour, la lumière tombe dans la nef : au milieu, la grande nef dallée de pierre "
                "claire, six grosses colonnes rondes en deux rangs, un long tapis rouge de la porte à l'autel et, au milieu, un bassin rond d'eau "
                "bénite ; au nord, sur une estrade, la statue de marbre blanc du dieu bon, les mains ouvertes, et devant elle l'autel de marbre, du "
                "pain, des fleurs et des pièces en offrande, entre deux braseros de bronze allumés ; la grande porte au milieu du mur du sud ouvre sur "
                "les larges marches du parvis ; à l'ouest, par deux portes, l'infirmerie : cinq lits étroits aux draps blancs le long du mur, une "
                "longue table d'herbes, de bandes et de fioles, une table de remèdes, un lavabo de pierre ; à l'est, au nord, la sacristie planchéiée, "
                "ses grandes armoires d'habits et d'argenterie ; au sud-est, la salle des offrandes, son long comptoir où un prêtre prend le prix "
                "des soins et des bénédictions, ses étagères ; leurs portes donnent dans la nef.",
    decor=[
        ("murs de pierre de taille", runs(_g, "#", but={(11, 1), (12, 1), (11, 2), (12, 2), (8, 5), (15, 5), (8, 8), (15, 8), (8, 11), (15, 11)}),
         "de la pierre de taille épaisse ; sans toit sur l'image"),
        ("statue du dieu", [[11, 1, 12, 2]], "un dieu de marbre blanc en robe, les mains ouvertes, sur son socle : on ne passe pas"),
        ("autel de marbre", [[10, 3, 13, 3]], "du pain, des fleurs, des pièces en offrande : on y monte (terrain difficile) ; le prendre fâche toute la ville"),
        ("colonnes de la nef", [[8, 5, 8, 5], [15, 5, 15, 5], [8, 8, 8, 8], [15, 8, 15, 8], [8, 11, 8, 11], [15, 11, 15, 11]], "de grosses colonnes rondes : abri complet derrière"),
        ("bassin d'eau bénite", [[11, 8, 12, 9]], "une vasque ronde à rebord de pierre, de l'eau claire : terrain difficile ; une fiole s'y remplit d'eau bénite"),
        ("lits de l'infirmerie", [[1, 1, 3, 1], [1, 3, 3, 3], [1, 5, 3, 5], [1, 7, 3, 7], [1, 9, 3, 9]], "cinq lits étroits aux draps blancs, pour les malades et les blessés"),
        ("table aux herbes", [[4, 4, 4, 7]], "des herbes, des bandes, des bols, des fioles : de quoi soigner (trousse de soins)"),
        ("lavabo de pierre", [[5, 1, 5, 1], [1, 10, 2, 11]], "un évier de pierre et une cuve où l'on lave les plaies"),
        ("table aux remèdes", [[3, 12, 4, 12]], "des pots d'onguent, des fioles vertes"),
        ("armoires de la sacristie", [[18, 1, 22, 1], [22, 2, 22, 5]], "des habits brodés, des chandeliers et des coupes d'argent"),
        ("comptoir des offrandes", [[18, 9, 22, 9]], "le prix des soins : on le paie ici ; on saute par-dessus (terrain difficile), on s'abrite derrière"),
        ("étagères des offrandes", [[19, 7, 20, 7], [22, 7, 22, 8], [22, 10, 22, 11], [18, 12, 22, 12]], "des cierges, des ex-voto, les registres des dons"),
        ("marches du parvis", [[0, 14, 23, 15]], "de larges marches de pierre claire"),
    ])
THINGS["temple_de_ville"] = [
    thing("grande porte du temple", "porte", (11, 13), etat="ouverte", taille=(2, 1), note="deux battants de bronze, ouverts du lever au coucher du soleil"),
    thing("porte nord de l'infirmerie", "porte", (6, 4), etat="ouverte"),
    thing("porte sud de l'infirmerie", "porte", (6, 10), etat="ouverte"),
    thing("porte de la sacristie", "porte", (17, 4), etat="verrouillée", note="la clé est à la ceinture du grand prêtre"),
    thing("porte de la salle des offrandes", "porte", (17, 10), etat="ouverte"),
    thing("brasero de l'ouest", "brasier", (9, 2), peint=True, note="du bronze, un feu d'encens"),
    thing("brasero de l'est", "brasier", (14, 2), peint=True, note="du bronze, un feu d'encens"),
    thing("autel", "autel", (10, 3), taille=(4, 1), peint=True, note="du pain, des fleurs, des pièces : les offrandes du jour"),
    thing("bassin d'eau bénite", "bassin", (11, 8), taille=(2, 2), peint=True, note="une fiole s'y remplit d'eau bénite, contre une offrande de vingt-cinq pièces d'or"),
    thing("lit des malades du nord", "lit", (1, 1), taille=(3, 1), peint=True, note="des draps blancs, propres"),
    thing("lit des malades du milieu", "lit", (1, 5), taille=(3, 1), peint=True, note="des draps blancs, propres"),
    thing("lit des malades du sud", "lit", (1, 9), taille=(3, 1), peint=True, note="des draps blancs, propres"),
    thing("coffre des offrandes", "coffre", (21, 11), etat="verrouillé", note="les dons et le prix des soins de la semaine : environ deux cents pièces d'or ; voler un temple, c'est la prison et la colère de toute la ville"),
]
L["temple_de_ville"]["sorties"] = [{"nom": "grande porte du temple", "en": "the temple's great door", "cases": [[11, 13], [12, 13]], "vers": "@retour", "dedans": [11, 12]}]

# --- the village forge: one painting
_g = _grid(".", [("#", 0, 0, 23, 0), ("#", 0, 0, 0, 8), ("#", 13, 0, 13, 8), ("#", 23, 0, 23, 8), ("#", 0, 8, 5, 8), ("#", 9, 8, 18, 8), ("#", 22, 8, 23, 8),
                 ("#", 1, 1, 4, 2), ("o", 5, 1, 7, 2), ("o", 9, 1, 12, 2), ("o", 6, 4, 7, 5), ("o", 2, 5, 3, 7), ("o", 10, 5, 12, 7),
                 ("o", 15, 1, 18, 1), ("#", 19, 1, 19, 4), ("#", 15, 5, 15, 7), ("o", 21, 4, 22, 6),
                 ("o", 5, 9, 5, 10), ("o", 9, 9, 9, 10), ("o", 0, 9, 0, 15), ("o", 23, 9, 23, 15), ("o", 0, 15, 9, 15), ("o", 12, 15, 23, 15),
                 ("o", 1, 12, 2, 14), ("o", 3, 13, 3, 14), ("o", 4, 14, 5, 14), ("o", 9, 13, 9, 14),
                 ("o", 12, 9, 13, 10), ("o", 14, 10, 16, 10), ("o", 7, 12, 8, 13), ("o", 20, 13, 22, 14)])
L["forge_de_village"].update(sombre=False, arrivee="portail de la cour",
    grid=_g,
    zones={"portail de la cour": [10, 14], "cour": [12, 12], "forge": [8, 6], "devant le foyer": [3, 3], "enclume": [8, 4], "atelier": [9, 3],
           "écurie de ferrage": [17, 4], "travail à ferrer": [20, 5], "stalle du fond": [21, 2], "abreuvoir": [15, 11], "tas de bois": [3, 12]},
    description="La forge du village, vue de haut sans ses toits, de jour : au nord-ouest, l'atelier du forgeron, de la terre battue noire de "
                "suie, ouvert sur la cour par une large baie entre deux poteaux ; dans l'angle, le grand foyer de briques et ses braises, un feu "
                "vif, le gros soufflet de cuir à côté ; au milieu, l'enclume sur sa souche ; contre le mur de l'ouest, l'auge de pierre où l'on "
                "trempe le fer, un seau ; le long du mur du nord, l'établi, ses marteaux, ses pinces et ses fers à cheval ; au sud-est de l'atelier, "
                "un tas de charbon ; au nord-est, l'écurie de ferrage, de la paille au sol, un râtelier à foin, une cloison de planches entre deux "
                "stalles, et le lourd travail à ferrer, des poteaux et des poutres pour tenir un cheval, ouverte sur la cour elle aussi ; au sud, "
                "la cour de terre battue, fermée d'une palissade de bois, son portail ouvert au sud : un long abreuvoir de pierre, une vieille roue "
                "de charrette, un tas de vieux fers à cheval, du bois fendu au sud-ouest, des sacs de charbon au sud-est.",
    decor=[
        ("murs de pierre noircie", runs(_g, "#", but={(1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (4, 2), (19, 1), (19, 2), (19, 3), (19, 4), (15, 5), (15, 6), (15, 7)}),
         "de la pierre noircie ; sans toit sur l'image"),
        ("foyer de la forge", [[1, 1, 4, 2]], "un massif de briques, des braises rouges et un feu vif : y entrer, c'est 2d6 dégâts de feu (1d10 pour un objet jeté dedans)"),
        ("soufflet de cuir", [[5, 1, 7, 2]], "un gros soufflet : le tirer fait jaillir les flammes du foyer"),
        ("établi du forgeron", [[9, 1, 12, 2]], "marteaux, pinces, limes, fers à cheval : on y trouve une arme improvisée à chaque main"),
        ("enclume sur sa souche", [[6, 4, 7, 5]], "lourde, fixe : on s'abrite derrière (abri à moitié)"),
        ("auge à tremper et seau", [[2, 5, 3, 7]], "de l'eau noire et froide : on y éteint un feu"),
        ("tas de charbon", [[10, 5, 12, 7]], "du charbon de bois qui roule sous les pieds : terrain difficile"),
        ("râtelier à foin", [[15, 1, 18, 1]], ""),
        ("cloisons des stalles", [[19, 1, 19, 4], [15, 5, 15, 7]], "des planches épaisses"),
        ("travail à ferrer", [[21, 4, 22, 6]], "des poteaux et des poutres où l'on attache un cheval : on y grimpe (terrain difficile)"),
        ("poteaux de la baie", [[5, 9, 5, 10], [9, 9, 9, 10]], "deux poteaux et leurs barres : on passe dessous, courbé (terrain difficile)"),
        ("palissade de la cour", [[0, 9, 0, 15], [23, 9, 23, 15], [1, 15, 9, 15], [12, 15, 22, 15]], "des planches à hauteur d'épaule : on l'escalade (terrain difficile)"),
        ("bois fendu", [[1, 12, 2, 14], [3, 13, 3, 14], [4, 14, 5, 14]], "on s'abrite derrière, accroupi"),
        ("battant du portail", [[9, 13, 9, 14]], "ouvert contre la palissade"),
        ("vieille roue de charrette", [[12, 9, 13, 10]], ""),
        ("abreuvoir de pierre", [[14, 10, 16, 10]], "de l'eau pour les chevaux : on s'abrite derrière, accroupi"),
        ("tas de vieux fers", [[7, 12, 8, 13]], "des fers rouillés qui glissent : terrain difficile"),
        ("sacs de charbon", [[20, 13, 22, 14]], "on s'abrite derrière"),
    ])
THINGS["forge_de_village"] = [
    thing("feu de la forge", "feu", (3, 1), peint=True, note="les braises du foyer : le soufflet les fait monter blanc"),
    thing("enclume", "enclume", (6, 4), taille=(2, 2), peint=True, note="une enclume de cent kilos sur une souche de chêne"),
    thing("établi", "établi", (9, 1), taille=(4, 2), peint=True, note="marteaux, pinces, fers neufs, clous à ferrer"),
    thing("auge à tremper", "bassin", (2, 5), taille=(2, 2), peint=True, note="l'eau où le fer rouge siffle"),
    thing("tas de bois fendu", "tas de bois", (1, 12), taille=(2, 3), peint=True, note="du hêtre sec pour le four à pain du voisin"),
    thing("coffre du forgeron", "coffre", (11, 3), note="ses économies dans une bourse de cuir (douze pièces d'argent), des fers de rechange, une bonne hache à réparer"),
]
L["forge_de_village"]["sorties"] = [{"nom": "portail de la forge", "en": "the forge gate", "cases": [[10, 15], [11, 15]], "vers": "@retour", "dedans": [10, 14]}]

# --- the village house: base (granite, the coast), "b" (logs, the mountains), "c" (half-timber, the Val): the same two rooms, doors,
# hearth, table, box bed, straw mattress, garden and woodpile in all three (the walls of the base painting are seen a little from the side)
_g = _grid(".", [("o", 0, 0, 23, 0), ("o", 0, 0, 0, 14), ("o", 23, 0, 23, 14), ("o", 0, 13, 2, 14), ("o", 21, 13, 23, 14),
                 ("o", 2, 1, 8, 3), ("o", 14, 1, 17, 2), ("o", 19, 3, 19, 3),
                 ("#", 4, 5, 19, 5), ("#", 4, 5, 4, 13), ("#", 19, 5, 19, 13), ("#", 13, 5, 13, 13), ("#", 4, 13, 19, 13),
                 (".", 9, 5, 9, 5), (".", 13, 9, 13, 9), (".", 9, 13, 9, 13),
                 ("o", 6, 6, 8, 6), ("o", 12, 6, 12, 6), ("o", 16, 6, 18, 7), ("o", 5, 8, 5, 10), ("o", 8, 9, 10, 10), ("o", 17, 10, 18, 12),
                 ("o", 14, 12, 15, 12), ("o", 12, 12, 12, 12)])
L["maison_villageoise"].update(sombre=False, arrivee="seuil de la maison",
    grid=_g,
    zones={"seuil de la maison": [9, 12], "salle": [7, 11], "coin de l'âtre": [6, 9], "bout de la table": [11, 9], "chambre": [16, 9], "pied du lit clos": [17, 8],
           "porte de derrière": [9, 6], "cour": [11, 3], "potager": [5, 4], "tas de bois": [16, 3], "ruelle": [9, 15], "côté de la maison": [21, 8]},
    description="La maison du village, vue de haut sans son toit, de jour : deux pièces entre des murs épais (du granit sur la côte, des rondins "
                "dans la montagne, des colombages dans le Val) ; à l'ouest, la salle, l'âtre et son petit feu dans le mur de l'ouest, la grande "
                "table entre ses deux bancs, le vaisselier contre le mur du nord, un tonneau d'eau près de la porte ; la porte de la maison au sud "
                "donne sur la ruelle, la porte de derrière au nord donne sur la cour ; par une porte dans le mur du milieu, la chambre, à l'est : le "
                "lit clos de bois sombre contre le mur du nord, une paillasse dans l'angle du sud-est, un rouet ; au nord, la cour fermée d'un muret "
                "(ou d'une palissade), le potager à l'ouest, le bois fendu empilé, le billot et sa hache ; une bande d'herbe court des deux côtés "
                "de la maison jusqu'à la ruelle.",
    decor=[
        ("murs épais", runs(_g, "#"), "de la pierre, des rondins ou des colombages selon le pays ; sans toit sur l'image"),
        ("âtre", [[5, 8, 5, 10]], "un petit feu sur les pierres du foyer : y entrer, c'est 1d10 dégâts de feu"),
        ("vaisselier", [[6, 6, 8, 6]], "des écuelles, des pichets, du pain sous un linge"),
        ("grande table et ses bancs", [[8, 9, 10, 10]], "on monte dessus (terrain difficile), on la renverse pour s'abriter"),
        ("tonneau et chaise", [[12, 6, 12, 6], [12, 12, 12, 12]], "l'eau du puits, une chaise ou des casiers"),
        ("lit clos", [[16, 6, 18, 7]], "une armoire-lit de bois à panneaux coulissants : on s'y enferme, on s'y cache"),
        ("paillasse", [[17, 10, 18, 12]], "de la paille sous une toile, pour les enfants"),
        ("rouet", [[14, 12, 15, 12]], ""),
        ("potager", [[2, 1, 8, 3]], "des choux, des poireaux, de la terre meuble : terrain difficile"),
        ("bois fendu", [[14, 1, 17, 2]], "une pile haute comme un homme : on s'abrite derrière"),
        ("billot", [[19, 3, 19, 3]], "une hache plantée dedans"),
        ("muret de la cour", [[0, 0, 23, 0], [0, 1, 0, 14], [23, 1, 23, 14], [1, 13, 2, 14], [21, 13, 22, 14]], "des pierres sèches ou une palissade à hauteur de hanche : on l'enjambe (terrain difficile)"),
        ("ruelle", [[0, 15, 23, 15]], ""),
    ])
THINGS["maison_villageoise"] = [
    thing("porte de la maison", "porte", (9, 13), etat="ouverte", note="une porte de planches, un loquet de bois ; on la barre la nuit"),
    thing("porte de derrière", "porte", (9, 5), note="elle donne sur la cour"),
    thing("porte de la chambre", "porte", (13, 9), etat="ouverte"),
    thing("feu de l'âtre", "feu", (5, 9), peint=True, note="un petit feu, une marmite de soupe"),
    thing("lit clos", "lit", (16, 6), taille=(3, 2), peint=True, note="sous la paillasse, une bourse cachée : sept pièces d'argent"),
    thing("paillasse", "paillasse", (17, 10), taille=(2, 3), peint=True, note="de la paille fraîche sous une toile"),
    thing("tonneau d'eau", "tonneau", (12, 12), peint=True, note="l'eau du puits, une louche"),
    thing("coffre de la famille", "coffre", (15, 9), note="le linge du dimanche, un couteau, une poignée de pièces de cuivre"),
]
L["maison_villageoise"]["sorties"] = [{"nom": "porte de la maison", "en": "the house door", "cases": [[8, 13], [9, 13]], "vers": "@retour", "dedans": [9, 12]}]

# ================= the outdoor side: painted house doors that lead to the generic house =================
_H = "maisons aux fenêtres éclairées, volets clos, toits d'ardoise"
_C = "maisons de trois étages, leurs toits d'ardoise au-dessus"
DOORS += [
    # Brumesel's quay (calibrated board: its floor-grid squares are computed from these)
    {"dehors": "village", "decor": _H, "nom": "porte de l'appentis", "en": "the lean-to door", "cases": [[4, 7]], "dehors_arrivee": [5, 7],
     "vers": "maison_villageoise", "sortie": "porte de la maison", "dans": "la maison du village"},
    {"dehors": "village", "decor": _H, "nom": "porte rouge", "en": "the red door", "cases": [[20, 4]], "dehors_arrivee": [20, 5],
     "vers": "maison_villageoise", "sortie": "porte de la maison", "dans": "la maison du village"},
    # Clavière's lanes: the two lit house doors in the walls of the lanes
    {"dehors": "rues_de_claviere", "decor": _C, "nom": "porte de la ruelle de l'ouest", "en": "the west lane door", "cases": [[6, 2]], "dehors_arrivee": [7, 2],
     "vers": "maison_villageoise", "sortie": "porte de la maison", "dans": "une maison de la ruelle"},
    {"dehors": "rues_de_claviere", "decor": _C, "nom": "porte de la petite ruelle", "en": "the little lane door", "cases": [[15, 13]], "dehors_arrivee": [16, 13],
     "vers": "maison_villageoise", "sortie": "porte de la maison", "dans": "une maison de la ruelle"},
]
