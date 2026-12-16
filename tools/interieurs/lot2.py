"""Lot 2 of the interiors (DND-anc, docs/plan_interieurs.html, group A « Manquants ou joués sur une carte d'emprunt »): the nine rooms the
texts send the party to that had no map or played on a borrowed one: the Provost's ballroom, Messire Enguerrand's study, the Rats' den,
the Smith's chapel of Corbelle, the ruined Abbey of the Recumbents and its low chapel, the walled cellars under the Watch's cells, the
white dragon's nest in the Stone Organ, and the Chapel of the Drowned. Made as tools/build_interior_maps.py says."""
from build_contract_maps import thing, runs

L, THINGS, DOORS, EN = {}, {}, [], {}

# ================= the sketches: the planned grids, and what is drawn on them =================
# ops: ("r", colour, x0, y0, x1, y1) a rectangle in squares (x1, y1 excluded) ; ("d", colour, cx, cy, rx[, ry]) a disc

L["bal_de_la_prevote"] = {
    "sketch": ["########################",
               "#....ooooooo....#...ooo#",
               "#....ooooooo....#...ooo#",
               "#oo.................ooo#",
               "#oo.#.......#...#......#",
               "#oo.............#......#",
               "#oo.............########",
               "#oo.............#......#",
               "#oo.............#......#",
               "#oo....................#",
               "#oo.#.......#...#......#",
               "#...............#......#",
               "#...............#......#",
               "######.....#############",
               "######.....#############",
               "#######...##############"],
    "pal": {"#": (58, 52, 50), ".": (170, 122, 76), "o": (104, 62, 40)},
    "ops": [("d", (214, 178, 112), 8, 7.5, 3.2, 2.6), ("d", (120, 78, 48), 8, 7.5, 1.3),
            ("r", (234, 232, 224), 1, 3, 3, 11), ("d", (200, 60, 60), 2, 4.5, .3), ("d", (200, 160, 70), 2, 6.5, .35), ("d", (200, 60, 60), 2, 8.5, .3),
            ("r", (104, 62, 40), 5, 1, 12, 3), ("d", (212, 170, 70), 6.5, 1.8, .45), ("r", (60, 40, 30), 8, 1.4, 11, 1.8),
            ("r", (204, 202, 194), 17, 1, 20, 6), ("r", (150, 146, 140), 20, 1, 23, 4),
            ("r", (128, 38, 42), 17, 7, 23, 13), ("d", (46, 104, 58), 19.5, 9.8, 1.3), ("r", (232, 130, 40), 22.2, 8.8, 23, 10.8),
            ("d", (90, 30, 34), 18.0, 8.2, .45), ("d", (90, 30, 34), 21.0, 8.2, .45), ("d", (90, 30, 34), 18.0, 11.4, .45), ("d", (90, 30, 34), 21.0, 11.4, .45),
            ("r", (208, 206, 198), 6, 13, 11, 16), ("r", (148, 34, 40), 7, 11, 10, 16)],
    "prompt": "The ballroom floor of a rich harbour town's provost mansion on a winter night, with the roof removed, warm golden candle light "
              "from tall silver candelabras along the walls. The large room on the left: the ballroom, a polished honey-coloured parquet floor; in "
              "its middle a big round marquetry star of pale and dark woods (the pale disc) for the dancing; four slim marble columns (the dark "
              "squares); along its left wall a long buffet table covered with a white tablecloth, silver dishes, cakes, fruit pyramids and wine "
              "glasses (the white strip); against its top wall a raised wooden musicians' stage with a gilded harp, empty chairs and music "
              "stands (the dark brown block). In the bottom wall of the ballroom: a short entrance hall with a black and white marble chequered "
              "floor and a red carpet runner (the red strip) that comes from a wide doorway in the bottom edge of the picture up into the "
              "ballroom. Top right room, joined to the ballroom by a doorway: a stair hall with a pale marble floor and the bottom steps of a "
              "grand stone staircase going up in its top right corner (the grey block). Bottom right room, joined to the ballroom by a doorway: "
              "a small card room with a dark red carpet, a round green-felt card table with playing cards in the middle, four red velvet "
              "armchairs around it, and a small fireplace with a fire in its right wall (orange).",
}

L["cabinet_d_enguerrand"] = {
    "sketch": ["########################",
               "#..............#.......#",
               "#o.............#oooooo.#",
               "#o.....................#",
               "#o....oooo.....#......o#",
               "#o.............#oo....o#",
               "#o.............#.......#",
               "#o.............#########",
               "#o.............#.......#",
               "#o.............#.......#",
               "#o.....................#",
               "#o.............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "################...#####",
               "################...#####"],
    "pal": {"#": (60, 50, 46), ".": (118, 76, 46), "o": (78, 48, 30)},
    "ops": [("r", (92, 88, 82), 5, 0, 10, 1.2), ("r", (236, 128, 40), 6, .5, 9, 1.1),
            ("d", (140, 30, 40), 4, 2.4, .55), ("d", (140, 30, 40), 11, 2.4, .55),
            ("r", (66, 38, 24), 6, 4, 10, 5), ("d", (220, 190, 120), 8, 4.5, .25),
            ("r", (214, 138, 50), 5, 7, 11, 10.4), ("r", (40, 30, 26), 6, 7.6, 10, 7.9), ("r", (40, 30, 26), 6, 8.6, 10, 8.9), ("r", (40, 30, 26), 6, 9.6, 10, 9.9),
            ("d", (70, 120, 160), 13, 12, .55),
            ("r", (120, 80, 44), 17.5, 3.4, 20.5, 4.4), ("r", (96, 96, 104), 17, 5, 19, 6),
            ("r", (182, 178, 170), 16, 8, 23, 14), ("r", (96, 60, 36), 16.2, 8.2, 17, 13), ("r", (96, 60, 36), 22, 8.2, 22.8, 13), ("r", (120, 34, 40), 18, 8, 21, 16)],
    "prompt": "The private study of a very rich old merchant lord in a river town, at night, with the roof removed, the light of candles and a "
              "fire. The large room on the left: the study, a dark herringbone oak parquet; a big carved stone fireplace with a fire in the middle "
              "of its top wall (the orange block), two red velvet armchairs on either side of it (the red discs); along its whole left wall, tall "
              "bookshelves full of leather ledgers (the dark brown strip); in the middle a massive carved desk with an inkwell, a candlestick, "
              "quills and stacks of papers (the dark block); below the desk a large tiger-skin rug, orange with black stripes (the orange block "
              "with black stripes); a brass globe on a stand in the bottom right corner (the blue disc). Top right room, joined to the study by "
              "a doorway in its left wall: a small archive room, a stone floor, shelves of bound ledgers and rolled documents along its top and "
              "right walls, a reading table, and a squat iron-bound strongbox on the floor (the grey block). Bottom right room, joined to the "
              "study by a doorway in its left wall: an antechamber with a black and white marble floor, a dark red carpet runner coming from a "
              "doorway in the bottom edge of the picture, and two upholstered waiting benches along its left and right walls.",
}

L["repaire_des_rats"] = {
    "sketch": ["########################",
               "#ooo....#......#.......#",
               "#ooo....#......#.......#",
               "#.......+......+.......#",
               "#.......#......#.......#",
               "####.####......#########",
               "#.......#......#.......#",
               "#..............+.......#",
               "#.......#......#.......#",
               "#.......#......#.......#",
               "####.#######..##########",
               "........................",
               "~~~~~~~~~~~~~~~~~~~~~~~~",
               "~~~~~~~~~~~~~~~~~~~~~~~~",
               "........................",
               "########################"],
    "pal": {"#": (64, 46, 38), ".": (108, 96, 84), "o": (140, 108, 70), "~": (50, 64, 48)},
    "ops": [("r", (150, 110, 64), 5, 1, 8, 2.4), ("d", (110, 72, 42), 6, 3.6, .5), ("d", (110, 72, 42), 7, 3.6, .5),
            ("d", (196, 170, 90), 2.4, 7.2, 1.0), ("d", (196, 170, 90), 6, 8.4, .9), ("d", (196, 170, 90), 2.8, 9.2, .8),
            ("r", (100, 66, 40), 10, 1.4, 14, 2.6), ("d", (190, 210, 160), 11, 2, .3), ("d", (120, 200, 110), 13, 2, .3),
            ("d", (40, 40, 40), 12, 6, .75), ("d", (90, 170, 70), 12, 6, .45), ("r", (78, 52, 34), 9, 8.3, 11.5, 9),
            ("r", (60, 60, 66), 15, 3, 16, 4), ("d", (220, 180, 60), 20, 2.5, 1.0), ("r", (110, 80, 50), 17, 1, 19, 2.2), ("r", (150, 150, 158), 21, 1, 22.6, 1.8),
            ("r", (110, 70, 40), 18, 7, 21, 8.2), ("d", (110, 72, 42), 21.8, 6.5, .5), ("d", (110, 72, 42), 21.8, 9.3, .5),
            ("r", (128, 96, 60), 11, 12, 13, 14), ("r", (36, 30, 28), 0, 11, .6, 12), ("r", (36, 30, 28), 23.4, 14, 24, 15)],
    "prompt": "A smugglers' den in old brick-vaulted cellars under a riverside warehouse, at night, with the ceiling removed, lit by a few "
              "candle stubs and a green alchemical glow. Top left room: the store at the foot of the way in, a steep wooden stair coming down "
              "from a trapdoor in the top left corner (the light brown block), stacks of crates and two barrels of stolen goods. Below it, "
              "through a doorway: the sleeping room, a damp flagstone floor with three big untidy nests of straw, rags and torn cloth (the "
              "yellow discs). Middle room, the tallest: an alchemist's den, a long work table with glass alembics, flasks of green liquid, "
              "candles and open books (top), a black iron cauldron bubbling with green liquid in the middle (the black disc with green), and a "
              "low bookshelf (bottom left). Top right room, behind a doorway closed by a rusty iron grille: the strongroom, heaps of silver "
              "plate, candlesticks, rolls of fine cloth and a big pile of gold and silver coins (the gold disc). Bottom right room: a common "
              "room, a rough table, broken chairs, barrels. Across the whole bottom of the picture: an old brick sewer channel of dark murky "
              "water (the green-black band) with a narrow brick walkway along each side, a plank footbridge across it in the middle, and its "
              "dark tunnel mouths at the left and right edges.",
}

L["chapelle_de_corbelle"] = {
    "sketch": ["########################",
               "#########......#########",
               "###..................###",
               "###..................###",
               "###..................###",
               "###..oooo......oooo..###",
               "###..................###",
               "###........oo........###",
               "###........oo........###",
               "###..................###",
               "###.oooo........ooo..###",
               "###..................###",
               "###.oo...............###",
               "###..................###",
               "###########..###########",
               "###########..###########"],
    "pal": {"#": (66, 66, 70), ".": (116, 114, 108), "o": (92, 70, 50)},
    "ops": [("r", (160, 64, 120), 9, 0, 15, .7), ("r", (60, 100, 170), 10, .2, 14, .5),
            ("d", (156, 152, 144), 12, 2.2, .85), ("d", (156, 152, 144), 14.2, 2.8, .4),
            ("r", (54, 54, 58), 11, 7, 13, 9), ("d", (196, 126, 64), 12, 7.6, .22),
            ("r", (88, 92, 104), 20, 7, 21.4, 9), ("d", (90, 160, 255), 20.6, 8, .45),
            ("d", (120, 118, 112), 4.6, 12.4, .7), ("d", (70, 100, 50), 18, 12.5, .6), ("d", (70, 100, 50), 5, 3, .5), ("r", (120, 110, 90), 18.6, 6.2, 19.6, 6.8)],
    "prompt": "The chapel of a castle burned eighty years ago, at night under a pale full moon, with its roof gone: a long hall of grey stone "
              "blackened by old fire, a floor of cracked grey flagstones with nettles and moss between them, a thin low mist. In the top wall, a "
              "tall pointed window whose stained glass is broken, coloured shards of red, blue and purple glass scattered on the floor below it. "
              "In front of that window, at the top middle: a big stone statue of a bearded smith god seen from above, his head missing, both "
              "his hands held open, palms up (the grey disc); his fallen stone head lies on the floor just right of him (the small grey disc). "
              "In the middle: an altar of dark iron-grey stone carved in the shape of a blacksmith's anvil, with a small cold copper oil lamp "
              "on it. Against the right wall: a hearth carved in the stone, engraved with hammers, where a cold ghostly blue flame burns (the "
              "blue disc). Old wooden benches lie overturned and scattered (the brown blocks), a heap of fallen stones in the bottom left "
              "corner, a mouldy book on a small wall shelf near the altar. In the middle of the bottom wall: a small low arched doorway.",
}

L["abbaye_des_gisants"] = {
    "sketch": ["########################",
               "#ooo............#.....##",
               "#oo...........o.#..oo.##",
               "#o............o.#..oo.##",
               "#########..#######.#####",
               "#....#............#....#",
               "#......................#",
               "#....#.....oo.....#....#",
               "######.....oo.....######",
               "#......................#",
               "#....#............#....#",
               "#######.###..###.#######",
               "#.........#..#.........#",
               "#.........#..#.........#",
               "#.........#..#.........#",
               "###########..###########"],
    "pal": {"#": (70, 66, 62), ".": (150, 142, 128), "o": (126, 120, 112)},
    "ops": [("r", (88, 112, 62), 7, 6, 17, 10), ("d", (128, 124, 118), 11.9, 8, .95), ("d", (40, 50, 60), 11.9, 8, .45),
            ("r", (110, 128, 70), 8, 6.2, 10, 7.4), ("r", (110, 128, 70), 14, 8.6, 16, 9.8), ("r", (96, 76, 52), 8.2, 8.6, 10, 9.8),
            ("d", (128, 124, 118), 2, 2, 1.2), ("r", (110, 76, 46), 5, 1.4, 12, 1.8), ("r", (110, 76, 46), 5, 2.6, 12, 3.0), ("r", (170, 160, 140), 14, 1, 15, 4),
            ("r", (40, 40, 44), 19, 2, 21, 4), ("r", (134, 130, 124), 16.6, 5.2, 18, 7.4),
            ("r", (90, 60, 36), 1, 5.2, 1.8, 8), ("r", (90, 60, 36), 1, 5.2, 5, 5.8), ("r", (100, 66, 40), 2, 9.2, 4.6, 9.8),
            ("r", (100, 66, 40), 19.2, 5.2, 23, 5.8), ("r", (100, 66, 40), 19.2, 7.2, 23, 7.8), ("r", (160, 156, 150), 20, 9.2, 22.6, 10),
            ("r", (100, 66, 40), 2, 12.8, 9, 13.4), ("d", (110, 72, 42), 1.6, 12.6, .5),
            ("r", (150, 130, 96), 15, 12.2, 17, 12.9), ("r", (150, 130, 96), 18, 12.2, 20, 12.9), ("r", (150, 130, 96), 15, 14.1, 17, 14.8), ("r", (150, 130, 96), 18, 14.1, 20, 14.8)],
    "prompt": "A half-ruined old abbey on top of a rock, at dusk, with every roof removed, a few candles lit. In the middle: a square cloister, "
              "a covered walk of worn flagstones all around a small square garden of rough grass and two vegetable beds (the green square), "
              "with a round stone well in its centre (the grey disc). Along the whole top: the abbey church, a long nave of pale flagstones "
              "with two rows of wooden pews, its top left corner collapsed into a heap of fallen stones and broken vaulting (the grey heap), "
              "a stone altar at its right end (the pale block); a wide doorway joins it to the cloister walk. Top right: the square stone bell "
              "tower with no bell, and in its floor the top of a dark stair going down, closed by an iron grille (the black block); a doorway "
              "joins it to the cloister walk. The right part of the cloister walk is half collapsed, a heap of fallen stones (grey block). "
              "Left wing, two small rooms opening on the cloister walk: top, the library, tall bookshelves against its walls; bottom, the "
              "scriptorium, copying desks and a lectern with a huge open book. Right wing, two small rooms opening on the cloister walk: top, "
              "the chapter house, stone benches along its walls; bottom, the prior's bare cell, a stone slab for a bed. Along the bottom: on "
              "the left, the refectory, a long wooden table with benches and a barrel in its corner; on the right, the guest hall, four simple "
              "straw beds; between them, a narrow vaulted passage from the cloister walk to the abbey gate, an opening in the bottom edge of "
              "the picture. Ivy and weeds on the old walls.",
}

L["chapelle_basse_des_gisants"] = {
    "sketch": ["##########oooo##########",
               "##########oooo##########",
               "#######..........#######",
               "#####..............#####",
               "xx#..................###",
               "xx#..................###",
               "xx...................###",
               "xx.................oo###",
               "xx.................oo###",
               "xx#..................###",
               "xx#..................###",
               "xx##.................###",
               "#####...........ooo#####",
               "######..........ooo#####",
               "########........ooo#####",
               "################ooo#####"],
    "pal": {"#": (62, 60, 58), ".": (104, 100, 94), "o": (132, 128, 120), "x": (30, 48, 40)},
    "ops": [("d", (150, 146, 138), 12, 2.6, .85), ("r", (60, 58, 56), 11, 7, 13, 9), ("d", (196, 126, 64), 12, 7.6, .22),
            ("r", (150, 70, 120), 2, 6, 2.6, 9), ("r", (70, 110, 170), 2.1, 6.4, 2.5, 8.6),
            ("r", (90, 60, 36), 15, 3.6, 17.4, 4), ("d", (176, 128, 60), 16.2, 4.9, .8), ("r", (88, 92, 104), 19, 7, 20.4, 9), ("d", (90, 160, 255), 19.5, 8, .35),
            ("d", (120, 122, 128), 6, 4.2, .45), ("d", (120, 122, 128), 6, 10.6, .45), ("d", (120, 122, 128), 18, 10.6, .45),
            ("r", (58, 50, 44), 4, 4, 18, 4.2)],
    "prompt": "A low chapel carved into the side of a rock, deep under an abbey, at night, with the ceiling removed, lit by a few candles. A "
              "large hall with rough-hewn grey rock walls and a floor of old worn flagstones. At the top middle: a big stone statue of a bearded "
              "smith god seen from above, his head missing, both hands held open (the grey disc), and behind him, the top of a narrow stone "
              "stair going down into darkness (the pale steps at the top edge). In the middle: an altar of dark iron-grey stone in the shape "
              "of a blacksmith's anvil, with a small cold copper oil lamp on it. In the left wall: a tall broken stained-glass window open on "
              "the void (coloured glass shards), and beyond it, far below, the dark tops of an autumn forest at night (the dark green area on "
              "the left edge). Top right: a big old bronze bell hanging low from a heavy wooden beam (the bronze disc), its rope hanging down. "
              "Against the right wall: a hearth carved in the rock, engraved with hammers, a ghostly blue flame in it (the blue disc). Three "
              "old suits of plate armour stand against the walls (the grey discs). Bottom right: the bottom steps of a stone stair coming down "
              "from above (the pale steps).",
}

L["caves_murees_du_guet"] = {
    "sketch": ["###########oo###########",
               "###########oo###########",
               "###########oo###########",
               "##########o..o##########",
               "#......#........#......#",
               "#......#........#......#",
               "#.......................",
               "#......#..#..#..#......#",
               "########........########",
               "#......#........#......#",
               "#..........#..#........#",
               "#......#........#......#",
               "#......#........#......#",
               "########...~~...########",
               "########..~~~~..########",
               "########################"],
    "pal": {"#": (40, 36, 34), ".": (112, 104, 96), "o": (130, 98, 76), "~": (38, 48, 54)},
    "ops": [("r", (140, 70, 50), 8, 3, 11, 3.6), ("r", (140, 70, 50), 13, 3, 16, 3.6), ("d", (120, 70, 50), 10.6, 3.8, .5), ("d", (120, 70, 50), 13.4, 3.8, .5),
            ("d", (110, 70, 40), 9, 4.7, .5), ("d", (110, 70, 40), 9, 5.8, .5), ("d", (110, 70, 40), 14.9, 4.7, .5), ("d", (240, 170, 60), 14.9, 5.8, .25),
            ("r", (100, 70, 40), 18, 4, 22.6, 4.8), ("d", (200, 196, 180), 19, 6.5, .5), ("d", (200, 196, 180), 2, 6.5, .5), ("d", (200, 196, 180), 3, 11.5, .5),
            ("d", (226, 216, 196), 20, 11, 1.2), ("r", (70, 66, 60), 1, 4, 1.4, 7), ("r", (70, 66, 60), 1, 9, 1.4, 12)],
    "prompt": "Old forgotten cellars walled up two hundred years ago, under a town watch-house, at night, with the ceiling removed, lit only by "
              "one small lantern. At the top middle: a narrow stone stair coming down from above (the pale steps), and below it a brick wall "
              "freshly broken open in its middle, a heap of broken bricks on both sides of the hole (the red-brown blocks). Just inside, a few "
              "new wine barrels hidden against the walls, a small lit lantern on one of them (the yellow dot). Below: a vaulted central hall of "
              "old grey stone with four thick square pillars (the dark squares), dust, cobwebs, and at its bottom a flooded corner of black "
              "still water (the dark blue). On the left, two old cells with doorways on the hall: rusty chains hanging on their left walls, a "
              "skeleton in rags lying in each. Top right room, joined by a doorway: a forgotten locksmith's cell, a workbench along its top "
              "wall covered with rusty locks, keys and fine tools, a skeleton sitting against the wall below it (the pale dot). Bottom right "
              "room, joined by a doorway: an old ossuary, a big heap of bones and skulls in its middle (the pale disc), a niche full of "
              "skulls.",
}

L["coeur_de_l_orgue"] = {
    "sketch": ["########################",
               "######............######",
               "####................####",
               "###...........ooooo..###",
               "##............ooooo...##",
               "##............ooooo...##",
               "##............ooooo...##",
               "##..ooooo.............##",
               "##..ooooo.............##",
               "##..ooooo.............##",
               "###..................###",
               "####................####",
               "######............######",
               "##########....##########",
               "###########..###########",
               "###########..###########"],
    "pal": {"#": (42, 42, 48), ".": (204, 216, 228), "o": (150, 184, 214)},
    "ops": [("d", (176, 196, 214), 16, 5, 3, 2.3), ("d", (216, 184, 80), 16, 5, 1.5), ("d", (240, 240, 244), 16, 5, .5),
            ("r", (110, 160, 206), 4, 7, 9, 10), ("d", (226, 220, 200), 8, 11, .6), ("d", (226, 220, 200), 6.5, 3.5, .5), ("d", (226, 220, 200), 20, 8.5, .5),
            ("d", (186, 200, 214), 17.6, 10.2, 1.6), ("d", (226, 230, 236), 17.6, 10.2, .9),
            ("d", (60, 62, 70), 9.5, 4.5, .5), ("d", (60, 62, 70), 13.5, 9.5, .5), ("r", (120, 90, 60), 5.6, 11.4, 7.4, 12)],
    "prompt": "The hidden hollow heart of a giant ring of basalt columns high in snowy mountains, by cold grey daylight falling from the open "
              "sky above: a round cavern open to the sky, its walls a ring of huge black hexagonal basalt columns rimed with ice and hung with "
              "long icicles (the dark border). The floor is thick old ice and packed snow (the pale area), scored by huge claw marks. Top right: "
              "a dragon's nest, a wide shallow crater of blue ice (the pale blue disc) heaped with a frozen hoard, gold and silver coins, "
              "goblets, swords, a lute, a broken sledge, all half sunk in clear ice (the gold disc), a few big pale eggshell shards in the "
              "middle. Bottom right: a smaller hollow of trampled snow, a second nest (the white disc). Left: a frozen pond of smooth blue ice "
              "(the blue block). Scattered bones of sheep and of a horse (the pale dots), two thick ice pillars (the dark dots), the frozen "
              "remains of a wooden cart (brown). At the bottom middle: a narrow passage between the columns, going down to the bottom edge of "
              "the picture.",
}

L["chapelle_des_noyes"] = {
    "sketch": ["~~~~~~~#########~~~~~~~~",
               "~~~~~~~#.......#~~~~~~~~",
               "~~~~~~~#.......#~~~~~~~~",
               "~###########.##########~",
               "~#....#..............#~~",
               "~#....#.ooo..ooo.....#~~",
               "~#.......ooo..ooo....#~~",
               "~#....#..ooo..ooo....#~~",
               "~#....#..ooo..ooo....#~~",
               "~#....#..............#~~",
               "~#....#..............#~~",
               "~##########..#########~~",
               "~~~~~~~~~~....~~~~~~~~~~",
               "~~~~~..............~~~~~",
               "~~~~~~~~~~....~~~~~~~~~~",
               "~~~~~~~~~~....~~~~~~~~~~"],
    "pal": {"#": (76, 72, 64), ".": (118, 110, 96), "o": (96, 70, 46), "~": (70, 84, 64)},
    "ops": [("r", (126, 96, 62), 10, 12, 14, 16), ("r", (126, 96, 62), 5, 13, 19, 14),
            ("r", (150, 148, 140), 18, 6, 20, 9), ("d", (240, 190, 90), 19, 6.3, .2), ("d", (240, 190, 90), 19, 8.7, .2),
            ("d", (210, 190, 120), 3, 6, .25), ("d", (210, 190, 120), 4.5, 7.5, .25), ("d", (210, 190, 120), 3, 9, .25), ("d", (90, 84, 76), 3.6, 7.5, 1.3),
            ("d", (150, 170, 176), 12.5, 10.2, .5), ("r", (96, 66, 40), 9, 1, 11, 1.8), ("r", (96, 66, 40), 12, 1, 14, 1.8),
            ("r", (100, 72, 46), 6, 14.3, 9, 15.3), ("d", (90, 110, 60), 3, 1.5, 1.2), ("d", (90, 110, 60), 20, 13.5, 1.2), ("d", (90, 110, 60), 2, 14, 1)],
    "prompt": "A small old stone chapel standing alone in a grey salt marsh, at dusk, with its roof removed, lit by candles. All around it: "
              "shallow brown-green marsh water with tufts of reeds and rushes (the green-grey water). The chapel: walls of grey stone green with "
              "moss and salt stains, a floor of damp worn flagstones. Its nave in the middle: two rows of old wooden pews (the brown blocks), "
              "the walls hung with ex-votos of drowned sailors and salt-workers, small oars, fishing nets, little carved wooden boats, wooden "
              "plaques; a stone altar at its right end with two candles (the grey block); a round stone font of salt water near the bottom "
              "doorway (the pale disc). On the left, joined to the nave by a doorway: the square bell tower, a stone floor, three long bell ropes "
              "hanging down from three holes in the wooden ceiling above, their ends coiled on the floor (the three pale dots on a dark "
              "circle). At the top, joined to the nave by a doorway: a small shelter room for travellers with two straw pallets (brown). In "
              "the middle of the bottom wall: the chapel door, opening on a wooden boardwalk on stilts over the marsh, which crosses the "
              "picture left to right and runs down to the bottom edge; a flat-bottomed punt moored beside it (brown).",
}


# ================= corrected by looking at the paint =================
# Every map painted once (chapelle_des_noyes twice: its first call was refused by fal, HTTP 429 « concurrent requests limit », and still
# counted). The study's painting kept four flat blocks of the sketch's colours (the fire's orange bar on the chimney, the armchairs' two
# red discs on the wall, the globe's blue disc on the floor): inpainted away (OpenCV, Telea) rather than a paid retake.

L["bal_de_la_prevote"].update(sombre=False, arrivee="vestibule",
    grid=["########################",
          "#...ooooooooo...#..oooo#",
          "#...ooooooooo...#..oooo#",
          "#oo..ooooooo........ooo#",
          "#oo.#.......#...#...ooo#",
          "#oo.............#......#",
          "#oo.............###..###",
          "#oo.............#......#",
          "#oo.............#.ooo..#",
          "#oo...............ooo.o#",
          "#oo.#.......#...#.ooo.o#",
          "#...............#......#",
          "#...............#......#",
          "######.....#############",
          "######.....#############",
          "######.....#############"],
    zones={"vestibule": [8, 14], "portes du vestibule": [8, 15], "piste de danse": [8, 8], "estrade des musiciens": [8, 2], "buffet": [3, 6],
           "colonnes du nord": [8, 4], "colonnes du sud": [8, 10], "pied du grand escalier": [18, 2], "salle de l'escalier": [18, 4],
           "salon de jeu": [19, 12], "devant la cheminée du salon": [21, 10]},
    description="La salle de bal de la Prévôté, à Port-Lumineux, vue de haut sans son toit, un soir de bal d'hiver, à la lueur dorée des "
                "candélabres d'argent : un grand parquet de chêne blond à chevrons, au milieu une grande étoile de marqueterie dans un cercle, "
                "la piste de danse ; quatre colonnes de marbre ; tout le long du mur de l'ouest, le buffet sous sa nappe blanche, pièces montées, "
                "pyramides de fruits, volailles, verres et carafes ; contre le mur du nord, l'estrade de bois des musiciens, une harpe dorée, "
                "des chaises et des pupitres, deux marches de chaque côté ; au sud, un court vestibule dallé de marbre noir et blanc, un tapis "
                "rouge qui monte des portes du quai jusqu'à la piste ; au nord-est, par une porte, la salle de l'escalier, dallée de marbre "
                "pâle, et le grand escalier de pierre qui monte au cabinet du Prévôt ; au sud-est, par une porte, le petit salon de jeu, un "
                "tapis rouge sombre, une table ronde au tapis vert couverte de cartes, quatre fauteuils de velours rouge et une petite "
                "cheminée allumée dans le mur de l'est.",
    decor=[
        ("estrade des musiciens", [[4, 1, 12, 2], [5, 3, 11, 3]], "une marche de haut ; la harpe, les pupitres, les chaises : c'est là que joue l'assassin déguisé en musicien, et de là il voit toute la salle"),
        ("buffet", [[1, 3, 2, 10]], "sous la nappe blanche, une longue table : on se cache dessous, on monte dessus ; les carafes, les couteaux à découper, les plats d'argent"),
        ("colonnes de marbre", [[4, 4, 4, 4], [12, 4, 12, 4], [4, 10, 4, 10], [12, 10, 12, 10]], "minces : abri partiel"),
        ("étoile de marqueterie", [[6, 6, 10, 9]], "la piste de danse, glissante au pas de course"),
        ("grand escalier", [[19, 1, 22, 2], [20, 3, 22, 4]], "de pierre, une rampe sculptée ; il monte au cabinet du Prévôt : terrain difficile"),
        ("table de jeu", [[18, 8, 20, 10]], "ronde, au tapis vert, des cartes jetées dessus ; on la renverse pour s'abriter"),
        ("cheminée du salon", [[22, 9, 22, 10]], "un petit feu"),
        ("murs de la Prévôté", "runs:#", "de la pierre de taille, des boiseries ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "portes du vestibule", "en": "the entrance hall doors", "cases": [[6, 15], [7, 15], [8, 15], [9, 15], [10, 15]], "vers": "quai_des_fanaux", "dedans": [8, 14]},
             {"nom": "grand escalier", "en": "the grand staircase", "cases": [[21, 1], [22, 1]], "vers": "hotel_de_la_prevote", "sens": "haut", "moyen": "escalier", "dedans": [18, 2]}])
THINGS["bal_de_la_prevote"] = [
    thing("candélabre du nord-ouest", "lanterne", (1, 1), peint=True),
    thing("candélabre du nord-est", "lanterne", (15, 1), peint=True),
    thing("candélabre du sud-ouest", "lanterne", (1, 12), peint=True),
    thing("candélabre du sud-est", "lanterne", (14, 12), peint=True),
    thing("candélabre de l'escalier", "lanterne", (17, 1), peint=True),
    thing("candélabre du palier", "lanterne", (17, 5), peint=True),
    thing("feu du salon", "feu", (22, 9), peint=True),
    thing("porte de l'escalier", "porte", (16, 3), etat="ouverte"),
    thing("porte du salon de jeu", "porte", (16, 9), etat="ouverte", note="on la ferme pour parler sans être entendu"),
    thing("fauteuil du nord-ouest", "chaise", (17, 8), peint=True),
    thing("fauteuil du nord-est", "chaise", (21, 8), peint=True),
    thing("fauteuil du sud-ouest", "chaise", (17, 11), peint=True),
    thing("fauteuil du sud-est", "chaise", (21, 11), peint=True),
    thing("liste des invités", "livre", (18, 5), note="sur une console au pied de l'escalier : les noms, et qui les a invités ; deux noms n'ont pas d'invitant"),
]

L["cabinet_d_enguerrand"].update(sombre=True, arrivee="porte de l'antichambre",
    grid=["########################",
          "################oooooo.#",
          "#oo#############oooooo.#",
          "#oo...oooo........ooooo#",
          "#oo...oooo........ooooo#",
          "#oo............#oo...oo#",
          "#oo............#oo...oo#",
          "#oo..oooooo....####..###",
          "#oo..oooooo....#.......#",
          "#oo..oooooo....#o.....o#",
          "#oo.............o.....o#",
          "#oo............#o.....o#",
          "#oo..........oo#o.....o#",
          "#............oo#.......#",
          "##################...###",
          "##################...###"],
    zones={"porte de l'antichambre": [19, 14], "antichambre": [19, 11], "cabinet": [8, 11], "peau de tigre": [6, 12], "devant la cheminée": [8, 5],
           "derrière le bureau": [7, 6], "bibliothèque": [3, 8], "globe": [12, 12], "archives": [17, 3], "coffre-fort": [18, 5]},
    description="Le cabinet de Messire Enguerrand, à Aigueport, vu de haut sans son toit, la nuit, à la lueur d'un grand feu et des chandelles : "
                "à l'ouest, le cabinet, un parquet de chêne sombre à chevrons ; au nord, une grande cheminée de pierre sculptée où brûle un "
                "feu, un fauteuil de velours rouge de chaque côté ; tout le long du mur de l'ouest, de hautes bibliothèques pleines de registres "
                "de cuir ; au milieu, un bureau massif sculpté, une chandelle, un encrier, des plumes et des liasses de papiers, un fauteuil "
                "derrière ; devant le bureau, une grande peau de tigre, la tête tournée vers l'ouest ; au sud-est, un globe de laiton sur son "
                "pied ; au nord-est, par une porte, la petite salle des archives, dallée, des rayonnages de registres et de rouleaux, une table "
                "de lecture et un coffre-fort de fer trapu ; au sud-est, par une autre porte, l'antichambre, dallée de marbre noir et blanc, "
                "deux banquettes contre les murs, un tapis rouge qui mène à la porte du sud ; une porte relie aussi les archives à l'antichambre.",
    decor=[
        ("cheminée sculptée", [[6, 3, 9, 4]], "un grand feu ; au-dessus, un écusson de pierre aux armes des Brévant"),
        ("bibliothèques", [[1, 2, 2, 12]], "des registres de cuir, deux siècles de comptes de la même main"),
        ("bureau d'Enguerrand", [[5, 7, 10, 9]], "massif, du chêne sculpté de feuilles : on s'abrite derrière, on monte dessus"),
        ("peau de tigre", [[4, 10, 11, 13]], "un tigre entier, rayé d'orange et de noir, la tête tournée vers l'ouest : un cadeau, dit-il, d'un marchand des pays chauds ; un détail qui ne trompe pas qui connaît les rakshasas (Arcanes difficulté 15)"),
        ("globe de laiton", [[13, 12, 14, 13]], "lourd ; le monde comme on le dessinait il y a deux cents ans"),
        ("rayonnages des archives", [[16, 1, 21, 2], [21, 3, 22, 6]], "les reconnaissances de dette, classées par débiteur : les moulins, les seigneurs, le baron"),
        ("table de lecture", [[18, 3, 20, 4]], "un registre ouvert, une chandelle"),
        ("coffre-fort", [[16, 5, 17, 6]], "de fer, trapu, scellé au sol"),
        ("banquettes de l'antichambre", [[16, 9, 16, 12], [22, 9, 22, 12]], "où attendent les visiteurs ; les espions d'Enguerrand y lisent sans tourner les pages"),
        ("murs de l'hôtel d'Enguerrand", "runs:#", "de la pierre grise ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "porte de l'antichambre", "en": "the antechamber door", "cases": [[18, 15], [19, 15], [20, 15]], "vers": "@retour", "dedans": [19, 13]}])
THINGS["cabinet_d_enguerrand"] = [
    thing("feu de la cheminée", "feu", (7, 4), peint=True),
    thing("chandelle du bureau", "lanterne", (5, 8), peint=True),
    thing("chandelle des archives", "lanterne", (20, 3), peint=True),
    thing("fauteuil de l'ouest", "chaise", (4, 4), peint=True),
    thing("fauteuil de l'est", "chaise", (11, 4), peint=True),
    thing("fauteuil du bureau", "chaise", (7, 6), peint=True),
    thing("bureau d'Enguerrand", "bureau", (8, 8), peint=True, note="à fouiller : un carnet de comptes où les mêmes noms reviennent depuis deux cents ans, de la même écriture"),
    thing("registre des dettes", "livre", (19, 3), etat="ouvert", peint=True, note="sur la table de lecture : la dette du baron de Griffemont, rachetée le mois dernier"),
    thing("coffre-fort des reconnaissances", "coffre", (16, 5), etat="verrouillé", taille=(2, 2), peint=True,
          note="serrure difficulté 20, la clé au doigt d'Enguerrand : les reconnaissances de dette, celle du baron comprise (la récompense du Conseil des Halles)"),
    thing("porte des archives", "porte", (15, 3), etat="verrouillée", taille=(1, 2), note="serrure difficulté 16"),
    thing("porte du cabinet", "porte", (15, 10), note="l'antichambre attend derrière"),
    thing("porte des archives à l'antichambre", "porte", (19, 7), taille=(2, 1), etat="verrouillée", note="serrure difficulté 16"),
]

L["repaire_des_rats"].update(sombre=True, arrivee="pied de l'escalier",
    grid=["########################",
          "#ooooooo#.oooo.#ooo....#",
          "#ooooooo#.oooo.#oooooo.#",
          "#ooo.ooo#.oooo..oooooo.#",
          "#ooo....#o....o#oo.ooo.#",
          "####.####o.oo.o#########",
          "#.oo..oo#o.oo.o#.....oo#",
          "#.oo..oo..........ooo..#",
          "#.oooooo#ooo...#..ooo..#",
          "#.oooooo#ooo...#oo...oo#",
          "####.#######..##########",
          "#......................#",
          "~~~~~~~~~~~oo~~~~~~~~~~~",
          "~~~~~~~~~~~oo~~~~~~~~~~~",
          "#......................#",
          "#......................#"],
    zones={"pied de l'escalier": [4, 3], "réserve": [5, 4], "nids des Rats": [4, 7], "laboratoire de Sorbier": [12, 4], "derrière le chaudron": [13, 7],
           "devant la grille": [14, 3], "chambre forte": [20, 1], "salle commune": [17, 7], "quai du canal": [12, 11], "passerelle": [11, 12],
           "rive du sud": [12, 14], "boyau de l'ouest": [0, 12], "boyau de l'est": [23, 13]},
    description="Le repaire des Rats, à Aigueport, sous l'entrepôt du quai, vu de haut sans ses voûtes, la nuit, à la lueur de bouts de chandelle "
                "et d'un feu vert d'alchimiste : de vieilles caves de brique de contrebandiers ; au nord-ouest, la réserve au pied de l'escalier "
                "de bois qui monte à la trappe, des caisses empilées et deux tonneaux volés ; en dessous, la salle des nids, quatre grands nids "
                "de paille, de chiffons et de draps déchirés ; au milieu, la plus grande salle, l'officine de Maître Sorbier : une longue table "
                "d'alambics, de fioles vertes et de livres ouverts, un chaudron noir qui bouillonne d'un liquide vert, deux tables le long des "
                "murs et une bibliothèque basse ; au nord-est, derrière une grille rouillée, la chambre forte, des piles de vaisselle d'argent, "
                "des chandeliers, des rouleaux de drap fin et un tas de pièces d'or et d'argent ; au sud-est, la salle commune, une table de "
                "planches, des tabourets renversés, des tonneaux ; au sud, d'un bout à l'autre, un vieil égout voûté, une eau noire et "
                "verdâtre entre deux quais de brique, une passerelle de planches au milieu, et à chaque bout la bouche noire d'un boyau qui "
                "file sous les autres entrepôts.",
    decor=[
        ("escalier de la trappe", [[1, 1, 4, 2]], "de bois, raide ; il monte à la trappe de l'entrepôt ; terrain difficile"),
        ("caisses et tonneaux volés", [[5, 1, 7, 2], [1, 3, 3, 4], [5, 3, 7, 3]], "le butin des entrepôts, marqué au fer des guildes : abri"),
        ("nids de paille", [[2, 6, 3, 7], [6, 6, 7, 7], [2, 8, 4, 9], [5, 8, 7, 9]], "de la paille, des chiffons, des draps volés : les hommes-rats y dorment en rats ; terrain difficile"),
        ("table aux alambics", [[10, 1, 13, 3]], "des fioles vertes, des cornues, des livres ouverts : renversée, elle répand des liquides qui fument"),
        ("tables de l'officine", [[9, 4, 9, 6], [14, 4, 14, 6]], "des notes, des pots, des chandelles"),
        ("chaudron de Sorbier", [[11, 5, 12, 6]], "un liquide vert qui bouillonne : le remède promis aux Rats ; il ne guérit rien (Arcanes difficulté 14)"),
        ("bibliothèque basse", [[9, 8, 11, 9]], "des traités sur les lycanthropes, annotés de la main de Sorbier"),
        ("trésor de la chambre forte", [[16, 1, 18, 3], [19, 2, 21, 4], [16, 4, 17, 4]], "vaisselle d'argent, chandeliers, drap fin, pièces : ce que les guildes ont perdu ; terrain difficile"),
        ("table et tonneaux de la salle commune", [[18, 7, 20, 8], [21, 6, 22, 6], [16, 9, 17, 9], [21, 9, 22, 9]], "abri"),
        ("passerelle de planches", [[11, 12, 12, 13]], "une personne à la fois ; elle plie"),
        ("égout", [[0, 12, 23, 13]], "une eau noire, à hauteur de taille, froide ; on y nage, les hommes-rats y voient sans lumière ; à chaque bout, un boyau file sous les autres entrepôts"),
        ("murs de brique", "runs:#", "de la vieille brique voûtée, des niches"),
    ],
    sorties=[{"nom": "escalier de la trappe", "en": "the stair up to the trapdoor", "cases": [[1, 1], [2, 1]], "vers": "quai_aux_barges", "sens": "haut", "moyen": "trappe", "dedans": [4, 3]}])
THINGS["repaire_des_rats"] = [
    thing("grille de la chambre forte", "grille", (15, 3), etat="verrouillée", note="rouillée mais solide ; serrure difficulté 15, la clé au cou de Sorbier"),
    thing("chandelles des alambics", "lanterne", (13, 1), peint=True),
    thing("feu du chaudron", "brasier", (11, 5), peint=True, note="un feu vert sous le chaudron"),
    thing("chandelle du canal, ouest", "lanterne", (9, 11), peint=True),
    thing("chandelle du canal, est", "lanterne", (14, 11), peint=True),
    thing("grimoire de Sorbier", "livre", (12, 2), etat="ouvert", peint=True, note="ses notes : il n'a jamais su lever la malédiction, il étudie les Rats pour un client de Clavière"),
    thing("cassette de Sorbier", "coffre", (13, 8), etat="verrouillé", note="serrure difficulté 15 : sa bourse, deux potions, une lettre d'un acheteur de Clavière"),
]

L["chapelle_de_corbelle"].update(sombre=True, arrivee="porte voûtée",
    grid=["########################",
          "########################",
          "#..........##.....oooo.#",
          "#..........##oo...oooo.#",
          "#..........oo..........#",
          "#....oooo......oooo....#",
          "#......................#",
          "#.oo......oooo......ooo#",
          "#.oo......oooo......ooo#",
          "#...................ooo#",
          "#...oooo........ooo....#",
          "#.ooooo................#",
          "#.ooooooo..............#",
          "#.ooooooo..............#",
          "###########..###########",
          "########################"],
    zones={"porte voûtée": [11, 13], "nef": [12, 11], "devant l'autel": [12, 9], "pied de la statue": [10, 4], "sous le vitrail": [9, 2],
           "foyer à la flamme bleue": [19, 8], "près du registre": [4, 7], "éboulis": [3, 12]},
    description="La chapelle du Forgeron de Corbelle, vue de haut, la nuit, sous une lune pâle, sans toit depuis quatre-vingts ans : une longue "
                "salle de pierre grise noircie par le vieil incendie, des dalles fendues, des orties et de la mousse entre elles, une brume basse ; "
                "dans le mur du nord, une haute fenêtre en ogive au vitrail brisé, des éclats rouges, bleus et violets par terre ; devant, la "
                "grande statue du Forgeron, barbu, sans tête, les deux mains ouvertes, et sa tête de pierre tombée à côté d'elle ; au milieu, "
                "l'autel en forme d'enclume, une petite lampe de cuivre dessus ; contre le mur de l'est, le foyer creusé dans la pierre, gravé de "
                "marteaux, où brûle une flamme bleue qui ne chauffe pas ; des bancs de bois renversés ; au sud-ouest, un grand éboulis de "
                "pierres tombées ; contre le mur de l'ouest, un lutrin et un registre moisi ; au milieu du mur du sud, la petite porte voûtée.",
    decor=[
        ("vitrail brisé", [[10, 0, 13, 1]], "il ne reste que des éclats ; sur le plomb, un corbeau, la tête tournée vers l'est"),
        ("statue du Forgeron", [[11, 2, 12, 4]], "sans tête, les mains ouvertes vers l'autel : c'est dans ses mains que dort la clé, invisible tant que la lampe de l'autel ne brûle pas"),
        ("tête de la statue", [[13, 3, 14, 3]], "abattue d'un coup de masse par un soldat du roi la Nuit des Corbeaux"),
        ("autel en forme d'enclume", [[10, 7, 13, 8]], "de pierre gris de fer ; la petite lampe de cuivre dessus"),
        ("foyer gravé de marteaux", [[20, 7, 22, 9]], "la flamme bleue des morts : elle ne chauffe pas, elle s'éteint quand la lampe de l'autel se rallume ; y passer la main glace jusqu'à l'os"),
        ("bancs renversés", [[5, 5, 8, 5], [15, 5, 18, 5], [4, 10, 7, 10], [16, 10, 18, 10]], "de vieux bancs de chêne : abri bas ; les ombres en sortent"),
        ("lutrin et registre", [[2, 7, 3, 8]], "le registre moisi de Père Clément"),
        ("pierres tombées", [[18, 2, 21, 3]], "du haut du mur : terrain difficile"),
        ("éboulis", [[2, 11, 6, 13], [7, 12, 8, 13], [1, 11, 1, 13]], "un pan du mur tombé dedans : terrain difficile, abri"),
        ("murs de pierre noircie", "runs:#", "les murs de la chapelle, de la pierre grise noircie de suie ; plus de toit"),
    ],
    sorties=[{"nom": "petite porte voûtée", "en": "the small arched door", "cases": [[11, 14], [12, 14]], "vers": "donjon_de_corbelle", "dedans": [11, 13]}])
THINGS["chapelle_de_corbelle"] = [
    thing("lampe de l'autel", "lanterne", (12, 7), etat="éteinte", peint=True, note="éteinte depuis quatre-vingts ans ; la rallumer d'un feu donné de bon cœur (Religion difficulté 12) fait paraître la clé dans les mains de la statue"),
    thing("flamme bleue du foyer", "brasier", (21, 8), peint=True, note="le feu des morts, sans chaleur ; il s'éteint quand la lampe de l'autel se rallume"),
    thing("statue du Forgeron", "statue", (11, 4), taille=(2, 1), peint=True, note="ses mains ouvertes : la clé à tête de corbeau y paraît quand la lampe brûle"),
    thing("tête de la statue", "statue", (13, 3), etat="renversée", taille=(2, 1), peint=True),
    thing("registre de la chapelle", "livre", (2, 7), peint=True, note="la dernière page, de la main de Père Clément : « Scellé ce soir, pour le roi, la lettre de Monseigneur. Que le Forgeron la porte vite. »"),
]

L["abbaye_des_gisants"].update(sombre=True, arrivee="porterie",
    grid=["########################",
          "#oooooooooooo.oo#..ooo##",
          "#oooo.........oo#..ooo##",
          "#oooooooooooo.oo#..ooo##",
          "#########..######o######",
          "#oooo#.........ooo#oooo#",
          "#o......oo.....ooo....o#",
          "#oooo#..oo.oo..ooo#oooo#",
          "######.....oo.....######",
          "#.ooo...oo....oo....ooo#",
          "#ooo.#............#....#",
          "#######.###..####.######",
          "#o........#..#.........#",
          "#.ooooooo.#..#.........#",
          "#........o#..#.........#",
          "###########..###########"],
    zones={"porterie": [11, 14], "voûte de la porterie": [12, 12], "galerie du sud": [12, 10], "galerie de l'ouest": [6, 8], "galerie du nord": [12, 5],
           "galerie de l'est": [17, 9], "jardin du cloître": [13, 6], "puits du cloître": [13, 8], "abbatiale": [8, 2], "autel de l'abbatiale": [13, 2],
           "tour sans cloche": [18, 2], "bibliothèque": [3, 6], "scriptorium": [4, 10], "salle du chapitre": [20, 6], "cellule du prieur": [19, 10],
           "réfectoire": [5, 12], "salle des hôtes": [18, 13]},
    description="L'Abbaye des Gisants, sur son rocher au-dessus de la Vieille-Chasse, vue de haut sans ses toits, au crépuscule, quelques "
                "chandelles allumées : une abbaye à moitié en ruine ; au milieu, le cloître, une galerie de dalles usées autour d'un petit jardin "
                "d'herbe folle et de trois carrés de potager, le puits rond au centre ; au nord, l'abbatiale, une longue nef dallée, deux rangs "
                "de bancs, l'autel sur son estrade à l'est, et son angle nord-ouest effondré, un tas de pierres et de voûtes tombées ; une large "
                "porte la relie à la galerie du nord ; au nord-est, la tour carrée sans cloche, où l'on entre par une brèche du mur, et dans son "
                "sol, sous une grille de fer, le haut de l'escalier de la crypte ; l'angle nord-est de la galerie s'est effondré en éboulis ; à "
                "l'ouest, la bibliothèque, ses rayonnages et ses coffres à livres, et le scriptorium, ses pupitres et le grand livre ouvert sur "
                "son lutrin ; à l'est, la salle du chapitre et ses bancs de pierre, et la cellule nue du prieur, une dalle de pierre pour lit ; "
                "au sud, le réfectoire et sa longue table, un tonneau dans le coin, la salle des hôtes et ses six paillasses, et entre les deux, "
                "le passage voûté de la porterie, ouvert au sud ; du lierre et des herbes sur les vieux murs.",
    decor=[
        ("angle effondré de l'abbatiale", [[1, 1, 4, 3]], "des pierres et des nervures de voûte tombées : terrain difficile, abri"),
        ("bancs de l'abbatiale", [[5, 1, 12, 1], [5, 3, 12, 3]], "on les enjambe ; abri bas"),
        ("autel de l'abbatiale", [[14, 1, 15, 3]], "sur son estrade, une pierre nue, deux cierges"),
        ("escalier de la crypte", [[19, 1, 21, 3]], "il descend sous la tour, vers la chapelle basse, puis plus bas vers la Porte des Rois ; une grille de fer le ferme"),
        ("brèche de la tour", [[17, 4, 17, 4]], "un pan du mur tombé : on enjambe les pierres pour entrer dans la tour"),
        ("éboulis de la galerie", [[15, 5, 17, 7]], "la voûte de la galerie est tombée : terrain difficile, abri"),
        ("rayonnages de la bibliothèque", [[2, 5, 4, 5], [1, 5, 1, 7], [2, 7, 4, 7]], "les catalogues des archives, des pages coupées au couteau ; au pied du rayonnage, une dalle qui se soulève"),
        ("pupitres du scriptorium", [[2, 9, 4, 9], [1, 10, 3, 10]], "des pupitres de copiste, et le grand livre, la chronique de l'abbaye, sur son lutrin"),
        ("bancs de pierre du chapitre", [[19, 5, 22, 5], [19, 7, 22, 7], [22, 6, 22, 6]], "l'un est un banc-coffre ; au bout, un lutrin"),
        ("dalle du prieur", [[20, 9, 22, 9]], "une dalle de pierre pour lit, un coussin de pierre ; elle se soulève"),
        ("carrés du potager", [[8, 6, 9, 7], [8, 9, 9, 9], [14, 9, 15, 9]], "les choux et les poireaux de frère Josse : on s'y cache à plat ventre"),
        ("puits du cloître", [[11, 7, 12, 8]], "une margelle ronde ; les deux abbés-chevaliers sont enterrés dessous"),
        ("table du réfectoire", [[2, 13, 8, 13]], "longue, entre deux bancs"),
        ("tonneaux du réfectoire", [[1, 12, 1, 12], [9, 14, 9, 14]], "l'un est plein d'huile de lampe"),
        ("murs de l'abbaye", "runs:#", "de la vieille pierre grise, du lierre ; sans toit sur l'image ; au pied du mur de l'ouest, hors de la carte, le petit cimetière des moines"),
    ],
    sorties=[{"nom": "porterie", "en": "the gatehouse", "cases": [[11, 15], [12, 15]], "vers": "@retour", "dedans": [11, 14]}])
THINGS["abbaye_des_gisants"] = [
    thing("grille de la crypte", "trappe", (19, 2), etat="verrouillée", taille=(2, 2), note="une grille de fer couchée sur le haut de l'escalier ; la clé pend à la ceinture de Dom Ancelin ; serrure difficulté 15 ; ses gonds sont huilés de frais, de la cire sur les marches"),
    thing("cierge du puits, ouest", "lanterne", (10, 8)),
    thing("cierge du puits, est", "lanterne", (13, 7)),
    thing("cierges de l'autel", "lanterne", (13, 3)),
    thing("lanterne de la porterie", "lanterne", (12, 14)),
    thing("chandelles du scriptorium", "lanterne", (4, 10)),
    thing("grand livre", "livre", (3, 10), etat="ouvert", peint=True, note="la chronique de l'abbaye ; sa première règle : « le silence de la cloche d'en bas » ; le vrai testament dort dans sa reliure"),
    thing("porte du scriptorium", "porte", (5, 9), etat="verrouillée", note="serrure difficulté 13"),
    thing("porte de la cellule du prieur", "porte", (18, 9), etat="verrouillée", note="serrure difficulté 15, ou la clé à la ceinture de Dom Ancelin"),
    thing("coffret du prieur", "coffre", (21, 10), etat="verrouillé", cache=True, note="sous la dalle : les lettres au griffon de cire verte et la note sur le Sceau"),
    thing("banc-coffre du chapitre", "coffre", (20, 7), peint=True, note="loquet caché (Investigation difficulté 13) : douze masques de plomb au visage endormi, des cordons et leurs petits gisants de plomb"),
    thing("coffre du trésor", "coffre", (3, 6), cache=True, note="sous une dalle, au pied du rayonnage : le trésor des vrais frères"),
    thing("tonneau d'huile", "tonneau", (1, 12), peint=True, note="plein d'huile de lampe (Perception difficulté 12 : ça sent l'huile) ; renversé et allumé, deux cases de feu"),
    thing("armure de la galerie du nord", "statue", (13, 5), note="une vieille armure de chevalier du Rocher, debout ; la nuit, la confrérie la fait marcher : pose son pion et retire la statue"),
    thing("armure de la galerie de l'ouest", "statue", (6, 7), note="même armure, même usage"),
    thing("armure de la galerie de l'est", "statue", (17, 10), note="même armure, même usage"),
    thing("paillasse des hôtes 1", "paillasse", (16, 12), taille=(2, 1), peint=True),
    thing("paillasse des hôtes 2", "paillasse", (18, 12), taille=(2, 1), peint=True),
    thing("paillasse des hôtes 3", "paillasse", (21, 12), taille=(2, 1), peint=True),
    thing("paillasse des hôtes 4", "paillasse", (16, 14), taille=(2, 1), peint=True),
    thing("paillasse des hôtes 5", "paillasse", (18, 14), taille=(2, 1), peint=True),
    thing("paillasse des hôtes 6", "paillasse", (21, 14), taille=(2, 1), peint=True),
]

L["chapelle_basse_des_gisants"].update(sombre=True, arrivee="bas de l'escalier de l'abbaye",
    grid=["xxxx#########oo#########",
          "xx###########oo#########",
          "xx######..###oo#########",
          "xx####....###oo.########",
          "xx####....###oo.oo.#####",
          "xx###......oo...oo.#####",
          "xx###..............ooo##",
          "xxxoo......ooo.....ooo##",
          "xxxoo......ooo.....ooo##",
          "xx###..............ooo##",
          "xx###..............#####",
          "xx####............######",
          "xxxxxx#........ooo######",
          "xxxxxx#########ooo######",
          "xxxxxxx########ooo######",
          "xxxxxxx########ooo######"],
    zones={"bas de l'escalier de l'abbaye": [14, 11], "escalier de l'abbaye": [16, 13], "devant l'autel": [12, 9], "pied de la statue": [10, 5],
           "escalier de la Porte des Rois": [13, 2], "sous la cloche": [18, 5], "foyer gravé": [18, 8], "sous le vitrail brisé": [5, 7], "nef": [9, 10]},
    description="La chapelle basse des Gisants, creusée dans le flanc du rocher sous l'abbaye, vue de haut sans sa voûte, la nuit, à la lueur "
                "de quelques chandelles : une grande salle aux murs de roc brut et au sol de vieilles dalles usées ; au nord, la grande statue "
                "du Forgeron, barbu, sans tête, les deux mains ouvertes, et à sa droite, derrière elle, un escalier étroit qui descend dans le "
                "noir vers la Porte des Rois ; au milieu, l'autel en forme d'enclume, la petite lampe de cuivre dessus ; dans le mur de l'ouest, "
                "un grand vitrail brisé ouvert sur le vide, et loin en dessous, les cimes noires de la forêt d'automne ; au nord-est, la cloche "
                "d'en bas, une vieille cloche de bronze pendue bas à une lourde poutre, sa corde qui pend ; contre le mur de l'est, un foyer "
                "creusé dans le roc, gravé de marteaux, une flamme bleue dedans ; quatre vieilles armures debout contre les murs ; au sud-est, "
                "le bas de l'escalier qui descend de l'abbaye.",
    decor=[
        ("statue du Forgeron", [[10, 1, 12, 4], [11, 5, 12, 5]], "sans tête depuis des siècles, les mains ouvertes ; on se cache derrière"),
        ("escalier de la Porte des Rois", [[13, 0, 14, 4]], "étroit, derrière la statue ; il descend à la Porte des Rois et à la crypte"),
        ("autel en forme d'enclume", [[11, 7, 13, 8]], "la petite lampe de cuivre, éteinte depuis que les Gisants y prient le sommeil"),
        ("cloche d'en bas", [[16, 4, 17, 5]], "de bronze, pendue à hauteur d'homme : qui la frappe fait trembler le rocher"),
        ("foyer gravé", [[19, 6, 21, 9]], "creusé dans le roc, gravé de marteaux, une flamme bleue : un Gisant qui saisit le parchemin y court pour le brûler"),
        ("vitrail brisé", [[3, 7, 4, 8]], "des éclats de couleur ; on passe le rebord en grimpant (Athlétisme difficulté 10) ; derrière, le vide"),
        ("le vide derrière le vitrail", [[2, 7, 2, 8]], "trente mètres de roc à pic jusqu'aux arbres"),
        ("escalier de l'abbaye", [[15, 12, 17, 15]], "il remonte sous la tour de l'abbaye, jusqu'à la grille de la crypte ; terrain difficile"),
        ("roc de la chapelle", "runs:#", "le roc brut du rocher de l'abbaye"),
        ("la forêt loin en dessous", "runs:x", "le flanc du rocher et les cimes de la forêt, trente mètres plus bas"),
    ],
    sorties=[{"nom": "escalier de l'abbaye", "en": "the stair up to the abbey", "cases": [[15, 15], [16, 15], [17, 15]], "vers": "abbaye_des_gisants",
              "sens": "haut", "moyen": "escalier", "dedans": [14, 11]},
             {"nom": "escalier de la Porte des Rois", "en": "the stair down to the Kings' Door", "cases": [[13, 0], [14, 0]], "vers": "crypte_des_rois",
              "sens": "bas", "moyen": "escalier", "dedans": [13, 5]}])
THINGS["chapelle_basse_des_gisants"] = [
    thing("lampe de l'autel", "lanterne", (12, 7), etat="éteinte", peint=True, note="la lampe du Forgeron : rallumée (une action, un feu à soi, Religion difficulté 12), les armures du Rocher s'agenouillent et ne se battent plus tant qu'elle brûle"),
    thing("flamme bleue du foyer", "brasier", (20, 8), peint=True),
    thing("cierges des Gisants", "lanterne", (9, 6), note="posés par terre devant l'autel"),
    thing("cloche d'en bas", "cloche", (16, 4), taille=(2, 2), peint=True, note="un coup (une action) : chaque Gisant masqué, Sagesse difficulté 12 ou Neutralisé jusqu'à la fin de son prochain tour ; une seule fois"),
    thing("corde de la cloche", "corde de cloche", (17, 6), peint=True),
    thing("statue du Forgeron", "statue", (11, 5), taille=(2, 1), peint=True),
    thing("trappe de la crypte", "trappe", (14, 8), cache=True, note="près de l'autel, sous une dalle : elle mène aux boyaux du rocher, qui se divisent dix fois"),
    thing("armure du nord-ouest", "statue", (6, 4), peint=True, note="une armure du Rocher : si elle se détache du mur, pose son pion et retire la statue"),
    thing("armure de l'ouest", "statue", (6, 10), peint=True, note="une armure du Rocher"),
    thing("armure de l'est", "statue", (17, 10), peint=True, note="une armure du Rocher"),
    thing("armure du sud", "statue", (12, 12), peint=True, note="une armure du Rocher"),
]

L["caves_murees_du_guet"].update(sombre=True, arrivee="trou du mur",
    grid=["###########oo###########",
          "###########oo###########",
          "###########oo###########",
          "#......#ooo..ooo#.ooooo#",
          "#......#ooo..ooo#.ooooo#",
          "#......#oo...ooo#......#",
          "#......................#",
          "#......#oo#..#oo#......#",
          "########oo....oo########",
          "#......#oo....oo#.oooo.#",
          "#.........#..#....oooo.#",
          "#......#........#.oooo.#",
          "#......#........#.oooo.#",
          "########..~~~~..#.oooo.#",
          "########.~~~~~~.#......#",
          "#########~~~~~~#########"],
    zones={"trou du mur": [11, 3], "vin du geôlier": [12, 5], "salle voûtée": [11, 9], "eau noire": [11, 14], "cellule de l'ouest": [3, 5],
           "cellule du sud-ouest": [3, 11], "cellule du serrurier": [19, 6], "ossuaire": [17, 12]},
    description="Les caves murées du Guet, à Clavière, sous le cachot, vues de haut sans leur voûte, dans le noir, à la lueur d'une seule "
                "lanterne : de vieilles caves de pierre grise murées il y a deux cents ans ; au nord, le vieil escalier qui descend du cachot, "
                "et à son pied le mur de brique percé en son milieu, des briques cassées en tas de chaque côté ; juste derrière, les tonneaux "
                "de vin neufs du geôlier, une petite lanterne allumée sur l'un d'eux ; au milieu, une salle voûtée à quatre gros piliers "
                "carrés, de la poussière, des toiles d'araignée, et au sud une eau noire et immobile qui a noyé le bas de la salle ; à l'ouest, "
                "deux vieilles cellules ouvertes sur la salle, des chaînes rouillées au mur, un squelette en haillons dans chacune ; au "
                "nord-est, la cellule oubliée d'un serrurier, un établi chargé de serrures rouillées, de clés et d'outils fins, et un "
                "squelette assis contre le mur ; au sud-est, un vieil ossuaire, un grand tas d'os et de crânes, une niche pleine de crânes.",
    decor=[
        ("vieil escalier", [[11, 0, 12, 2]], "il remonte au cachot du Guet ; terrain difficile"),
        ("mur de brique percé", [[8, 3, 10, 3], [13, 3, 15, 3]], "le mur qu'on a monté il y a deux cents ans ; le geôlier l'a ouvert pour y cacher son vin : on enjambe les briques"),
        ("tonneaux du geôlier", [[8, 4, 9, 5], [10, 4, 10, 4], [13, 4, 15, 5]], "du vin de Clavière, tout neuf : abri"),
        ("tas de briques", [[8, 7, 9, 9], [14, 7, 15, 9]], "terrain difficile"),
        ("piliers de la salle voûtée", [[10, 7, 10, 7], [13, 7, 13, 7], [10, 10, 10, 10], [13, 10, 13, 10]], "abri total"),
        ("eau noire", [[9, 13, 14, 15]], "immobile, froide, un mètre de fond, puis le noir : ce qui est mort ici remonte de là"),
        ("établi du serrurier", [[18, 3, 22, 4]], "des serrures, des clés, des outils fins ; gravé dans le bois, un nom à moitié effacé (Investigation difficulté 14 pour les trois premières lettres)"),
        ("ossuaire", [[18, 9, 21, 13]], "des os et des crânes en tas : terrain difficile ; une niche pleine de crânes au-dessus"),
        ("chaînes des cellules", [[1, 3, 1, 7], [1, 9, 1, 12]], "rouillées, scellées au mur"),
        ("murs des caves", "runs:#", "de la vieille pierre grise, humide"),
    ],
    sorties=[{"nom": "vieil escalier", "en": "the old stair", "cases": [[11, 0], [12, 0]], "vers": "cachot_du_guet", "sens": "haut", "moyen": "escalier", "dedans": [11, 3]}])
THINGS["caves_murees_du_guet"] = [
    thing("lanterne du geôlier", "lanterne", (10, 4), peint=True, note="elle s'éteint d'elle-même à minuit"),
    thing("grille du serrurier", "grille", (16, 6), note="rouillée, coincée : Force difficulté 14 ; elle fermait de l'extérieur"),
    thing("trousseau du serrurier", "sac", (21, 6), note="près du squelette assis : des clés de sa façon, et une plaque de cuivre gravée « au Guet, pour la serrure des cellules »"),
]

L["coeur_de_l_orgue"].update(sombre=False, arrivee="passage",
    grid=["########################",
          "######............######",
          "####................####",
          "###...........oooo....##",
          "###......#....oooo....##",
          "###......#....oooo....##",
          "###...........oooo....##",
          "###.ooooo.............##",
          "###.ooooo.............##",
          "###.ooooo....#........##",
          "###...................##",
          "####..oo.............###",
          "#####.oo...........#####",
          "#########....###########",
          "###########..###########",
          "###########..###########"],
    zones={"passage": [11, 13], "centre du cœur": [11, 7], "nid de la dragonne": [15, 4], "bord du nid": [13, 5], "second nid": [17, 10],
           "étang gelé": [6, 8], "os des moutons": [6, 4], "charrette gelée": [8, 12]},
    description="Le cœur de l'Orgue, au col au-dessus de Haut-Corn, vu de haut, à la lumière grise du jour qui tombe du ciel ouvert : une grande "
                "salle ronde cachée au milieu des colonnes de basalte, ouverte sur le ciel, ses murs un cercle d'énormes colonnes noires à six "
                "pans, givrées, hérissées de longues stalactites de glace ; le sol, une vieille glace épaisse et de la neige tassée, labouré de "
                "griffes immenses ; au nord-est, le nid de la dragonne, un large cratère de glace bleue où dort son trésor pris dans la glace, "
                "pièces d'or et d'argent, coupes, épées, un luth, un traîneau brisé, et au milieu des éclats de coquilles d'œufs ; au sud-est, "
                "un creux de neige piétinée, le nid des petits ; à l'ouest, un étang gelé à la glace lisse ; deux piliers de glace ; des os de "
                "moutons et de cheval ; les restes d'une charrette prise dans le gel ; au sud, au milieu, un passage étroit entre les colonnes, "
                "qui descend vers la bouche du milieu.",
    decor=[
        ("nid de la dragonne", [[14, 3, 17, 6]], "un cratère de glace bleue, le trésor pris dedans : terrain difficile ; ce que les voyageurs ont perdu dans les neiges depuis cent ans"),
        ("étang gelé", [[4, 7, 8, 9]], "glace lisse : qui y court ou y tombe glisse (Acrobaties difficulté 10 ou à terre) ; un souffle de feu la brise"),
        ("piliers de glace", [[9, 4, 9, 5], [13, 9, 13, 9]], "abri total ; une colonne tombée, gainée de glace"),
        ("charrette gelée", [[6, 11, 7, 12]], "abri"),
        ("colonnes de basalte", "runs:#", "hautes de vingt mètres, givrées : on y grimpe (Athlétisme difficulté 15), les stalactites tombent quand la dragonne rugit"),
    ],
    sorties=[{"nom": "passage de la bouche du milieu", "en": "the passage to the middle mouth", "cases": [[11, 15], [12, 15]], "vers": "orgue_de_pierre", "dedans": [11, 13]}])
THINGS["coeur_de_l_orgue"] = [
    thing("trésor de glace", "sac", (15, 4), peint=True, note="à dégager de la glace (une heure, ou du feu) : trois mille pièces en vieilles monnaies, des coupes, des épées, un luth intact"),
    thing("traîneau brisé", "charrette", (17, 4), peint=True),
    thing("charrette gelée", "charrette", (6, 11), taille=(2, 2), peint=True),
]

L["chapelle_des_noyes"].update(sombre=True, arrivee="ponton",
    grid=["~~~~~~~#########~~~~~~~~",
          "~~~~~~~#.......#~~~~~~~~",
          "~~~~~~~#.......#~~~~~~~~",
          "~###########.##########~",
          "~#....#..............##~",
          "~#....#.oooo..oooooo.##~",
          "~#......oooo..ooo.oo.##~",
          "~#....#..ooo..ooo.oo.##~",
          "~#....#..oo...ooo.oo.##~",
          "~#....#.ooo...ooo.oo.##~",
          "~#....#.ooo.o.oooooo.##~",
          "~##########..##########~",
          "~~~~~~~~~~....~~~~~~~~~~",
          "~~~~~..............~~~~~",
          "~~~~~~oooo~~~~~~~~~~~~~~",
          "~~~~~~~~~~~~~~~~~~~~~~~~"],
    zones={"ponton": [11, 13], "porte de la chapelle": [12, 12], "nef": [12, 7], "devant l'autel": [17, 8], "bénitier": [13, 9],
           "tour des cloches": [3, 7], "refuge des voyageurs": [11, 2], "barque": [7, 14]},
    description="La Chapelle des Noyés, au bout des Mares-Grises, vue de haut sans son toit, au crépuscule, à la lueur des cierges : une petite "
                "chapelle de pierre grise, verte de mousse et blanche de sel, seule au milieu du marais, une eau brune et des touffes de roseaux "
                "tout autour ; au milieu, la nef, de vieilles dalles humides, deux rangs de bancs, et aux murs les ex-voto des noyés, de petites "
                "rames, des filets, des barques de bois sculpté, des planchettes gravées de noms ; à l'est, l'autel de pierre et ses deux "
                "cierges ; près de la porte, un bénitier rond d'eau salée ; à l'ouest, par une porte, la tour des cloches, trois longues cordes "
                "qui pendent de trois trous du plafond de bois, leurs bouts enroulés par terre ; au nord, par une porte, un petit refuge pour "
                "les voyageurs, deux paillasses ; au milieu du mur du sud, la porte de la chapelle, quelques marches, et un ponton de planches "
                "sur pilotis qui traverse le marais d'ouest en est ; une barque à fond plat amarrée au ponton.",
    decor=[
        ("bancs de la nef", [[9, 5, 11, 7], [14, 5, 16, 7], [9, 8, 10, 10], [14, 8, 16, 10]], "de vieux bancs de chêne : abri bas"),
        ("barques des ex-voto", [[8, 5, 8, 6], [8, 9, 8, 10], [17, 5, 19, 5], [17, 10, 19, 10]], "de petites barques de bois posées contre les murs, offertes pour les noyés : on les enjambe"),
        ("autel de pierre", [[18, 6, 19, 9]], "deux cierges ; derrière, sur le mur, la grande planche gravée des noyés de l'année"),
        ("bénitier d'eau salée", [[12, 10, 12, 10]], "de l'eau de mer qu'on y verse chaque marée"),
        ("ponton sur pilotis", [[5, 13, 18, 13], [10, 12, 13, 12]], "de vieilles planches qui craquent ; à chaque bout, il se perd dans les roseaux"),
        ("barque à fond plat", [[6, 14, 9, 14]], "amarrée au ponton, une perche dedans"),
        ("murs de la nef et de la tour", "runs:#", "de la pierre grise, de la mousse, des traînées de sel ; sans toit sur l'image ; les cloches pendent dans la tour, au-dessus du plafond de bois"),
        ("le marais", [[0, 0, 23, 2], [0, 3, 0, 11], [23, 3, 23, 11], [0, 12, 23, 15]], "une eau brune à hauteur de genou, de la vase, des roseaux : terrain difficile, on y nage par endroits"),
    ],
    sorties=[{"nom": "ponton du marais", "en": "the marsh boardwalk", "cases": [[5, 13], [18, 13]], "vers": "@retour", "dedans": [6, 13]}])
THINGS["chapelle_des_noyes"] = [
    thing("corde de la grosse cloche", "corde de cloche", (4, 6), peint=True, note="la plus grave : on l'entend jusqu'à Sel-Gris, et sous la terre plus loin encore"),
    thing("corde de la cloche moyenne", "corde de cloche", (4, 7), peint=True),
    thing("corde de la petite cloche", "corde de cloche", (4, 9), peint=True),
    thing("cierges de l'autel", "lanterne", (19, 7), peint=True),
    thing("torche de la nef, ouest", "torche", (11, 4), peint=True),
    thing("torche de la nef, est", "torche", (13, 4), peint=True),
    thing("cierges de la porte", "lanterne", (11, 10), peint=True),
    thing("paillasse du refuge, ouest", "paillasse", (9, 1), taille=(2, 1), peint=True),
    thing("paillasse du refuge, est", "paillasse", (12, 1), taille=(2, 1), peint=True),
    thing("tronc des noyés", "coffre", (17, 7), note="un tronc de bois cerclé de fer pour les messes des noyés : quelques pièces de cuivre ; le voler porte malheur, disent les sauniers"),
    thing("barque", "barque", (6, 14), taille=(4, 1), peint=True),
]

# ================= the other side of the doors =================
DOORS += [
    {"dehors": "quai_des_fanaux", "decor": "porche de la Prévôté, une arche de pierre entre deux lanternes", "nom": "porche de la Prévôté", "en": "the Provost's Hall porch",
     "cases": [[11, 3]], "dehors_arrivee": [11, 5], "vers": "bal_de_la_prevote", "sortie": "portes du vestibule", "dans": "la salle de bal de la Prévôté"},
    {"dehors": "hotel_de_la_prevote", "decor": None, "nom": "escalier de la salle de bal", "en": "the stair down to the ballroom",
     "cases": [[2, 8], [2, 9]], "dehors_arrivee": [3, 9], "vers": "bal_de_la_prevote", "sortie": "grand escalier", "moyen": "escalier", "sens": "bas"},
    {"dehors": "quai_aux_barges", "decor": None, "nom": "trappe de l'entrepôt", "en": "the warehouse trapdoor",
     "cases": [[19, 3]], "dehors_arrivee": [18, 4], "vers": "repaire_des_rats", "sortie": "escalier de la trappe", "moyen": "trappe", "sens": "bas"},
    {"dehors": "donjon_de_corbelle", "decor": None, "nom": "petite porte voûtée de la chapelle", "en": "the chapel's small arched door",
     "cases": [[11, 1]], "dehors_arrivee": [11, 2], "vers": "chapelle_de_corbelle", "sortie": "petite porte voûtée", "dans": "la chapelle du Forgeron"},
    {"dehors": "abbaye_des_gisants", "decor": None, "nom": "escalier de la crypte", "en": "the crypt stair",
     "cases": [[19, 2], [20, 2], [19, 3], [20, 3]], "dehors_arrivee": [18, 2], "vers": "chapelle_basse_des_gisants", "sortie": "escalier de l'abbaye", "moyen": "escalier", "sens": "bas"},
    {"dehors": "crypte_des_rois", "decor": "escalier de l'abbaye", "nom": "escalier de la chapelle basse", "en": "the stair up to the lower chapel",
     "cases": [[2, 1]], "dehors_arrivee": [2, 4], "vers": "chapelle_basse_des_gisants", "sortie": "escalier de la Porte des Rois", "moyen": "escalier", "sens": "haut"},
    {"dehors": "cachot_du_guet", "decor": "vieil escalier vers les caves murées", "nom": "vieil escalier des caves", "en": "the old stair to the cellars",
     "cases": [[11, 15], [12, 15]], "dehors_arrivee": [11, 13], "vers": "caves_murees_du_guet", "sortie": "vieil escalier", "moyen": "escalier", "sens": "bas"},
    {"dehors": "orgue_de_pierre", "decor": "bouche du milieu, une veilleuse sur les marches", "nom": "porte de la bouche du milieu", "en": "the door of the middle mouth",
     "cases": [[11, 5], [12, 5]], "dehors_arrivee": [12, 8], "vers": "coeur_de_l_orgue", "sortie": "passage de la bouche du milieu", "dans": "le cœur de l'Orgue"},
]

EN.update({
    "La salle de bal de la Prévôté": "The Provost's Ballroom",
    "Le cabinet de Messire Enguerrand": "Lord Enguerrand's Study",
    "Le repaire des Rats": "The Rats' Den",
    "La chapelle du Forgeron de Corbelle": "The Smith's Chapel of Corbelle",
    "L'Abbaye des Gisants": "The Abbey of the Effigies",
    "La chapelle basse des Gisants": "The Lower Chapel of the Effigies",
    "Les caves murées du Guet": "The Watch's Walled Cellars",
    "Le cœur de l'Orgue": "The Heart of the Organ",
    "La Chapelle des Noyés": "The Chapel of the Drowned",
})

for _lay in L.values():          # the scenery that names every square of a kind ("runs:#": all the walls), once the grid is written
    if "decor" in _lay:
        _lay["decor"] = [(n, runs(_lay["grid"], c[5:]) if isinstance(c, str) else c, note) for n, c, note in _lay["decor"]]
