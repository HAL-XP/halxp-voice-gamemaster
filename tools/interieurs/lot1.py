"""Lot 1 of the interiors (DND-anc, docs/plan_interieurs.html « Le lot 1 »): the three interiors of Haut-Corn, an inn for Clavière,
Port-Lumineux, Sel-Gris, Fondebrune and Hautemure, and the three Val-Royal interiors that were played on a borrowed map (the hall of the
White Stag Lodge, the Queen's study, the cellars of Hautemure castle). Made as tools/build_interior_maps.py says: the sketch and the
prompt, then the grid, zones, scenery and things written by looking at the paint."""
from build_contract_maps import thing, runs

L, THINGS, DOORS, EN = {}, {}, [], {}

PHOTO = (" The result must look like a real photograph taken by a drone straight above a real place: no drawing, no illustration, no ink "
         "outlines, no cartoon or painted look; every object is seen from straight above.")
SNOW, FIRE, STONE, BED, WOOD, DARK = (236, 240, 246), (236, 130, 40), (112, 108, 104), (212, 202, 182), (104, 68, 40), (84, 56, 34)

# ================= the sketches: the planned grids, and what is drawn on them =================
# ops: ("r", colour, x0, y0, x1, y1) a rectangle in squares (x1, y1 excluded) ; ("d", colour, cx, cy, rx[, ry]) a disc

L["auberge_du_corn"] = {
    "sketch": ["########################",
               "#..........#...........#",
               "#..........#...........#",
               "#......................#",
               "#..........#...........#",
               "#..........#####.#######",
               "#......................#",
               "#..........##.###.###.##",
               "#..........#...#...#...#",
               "#..........#...#...#...#",
               "#..........#...#...#...#",
               "#..........#...#...#...#",
               "#..........#...#...#...#",
               "####..##################",
               "........................",
               "........................"],
    "pal": {"#": (60, 56, 54), ".": (128, 92, 60)},
    "ops": [("r", SNOW, 0, 14, 24, 16), ("r", (196, 200, 206), 4, 14, 6, 16), ("r", (110, 104, 98), 4, 13, 6, 14),
            ("r", (150, 118, 92), 12, 1, 23, 5),
            ("r", STONE, 1, 4, 2.2, 8), ("r", FIRE, 1, 4.8, 1.8, 7.2),
            ("r", (72, 48, 30), 5, 2.2, 10, 3), ("d", DARK, 6, 1.5, .45), ("d", DARK, 7.2, 1.5, .45), ("d", DARK, 8.4, 1.5, .45),
            ("r", WOOD, 4, 6, 9, 6.8), ("r", DARK, 4, 5.5, 9, 5.8), ("r", DARK, 4, 7, 9, 7.3),
            ("d", WOOD, 4.5, 9.5, .8), ("d", WOOD, 8.5, 9.5, .8),
            ("r", (204, 180, 112), 7, 11.2, 10.8, 12.8), ("r", (204, 180, 112), 1.2, 11.2, 2.8, 12.8),
            ("r", STONE, 20, 1, 23, 2.2), ("r", FIRE, 20.6, 1.1, 22.6, 1.8), ("r", (120, 84, 50), 14, 2.6, 18, 3.4),
            ("r", (214, 180, 92), 12, 1, 16, 1.6), ("d", DARK, 12.7, 4.3, .45), ("d", DARK, 13.8, 4.3, .45),
            ("r", BED, 12.1, 8.1, 12.9, 9.9), ("r", (150, 52, 40), 12.1, 8.9, 12.9, 9.9), ("r", (96, 64, 40), 14.1, 11.2, 14.9, 11.9),
            ("r", BED, 18.1, 8.1, 18.9, 9.9), ("r", (60, 90, 150), 18.1, 8.9, 18.9, 9.9),
            ("r", BED, 20.1, 8.1, 20.9, 9.9), ("r", (150, 52, 40), 20.1, 8.9, 20.9, 9.9),
            ("r", BED, 22.1, 8.1, 22.9, 9.9), ("r", (60, 110, 70), 22.1, 8.9, 22.9, 9.9)],
    "prompt": "The ground floor of a small mountain inn in a snowy shepherds' village at night, with the roof removed, warm firelight and "
              "candle light. Thick walls of rough grey stone (the darkest blocks). Along the bottom edge of the picture: deep fresh snow "
              "outside, with a trodden path to the front doorway, which is near the left of the inn's bottom wall. The large room on the "
              "left: the common room, a floor of worn wide pine planks, a big stone fireplace with a log fire in the middle of its left wall "
              "(orange block in grey), a wooden bar counter near the top wall with three small kegs behind it, one long table with two benches "
              "in the middle, two round tables lower down, and along the bottom wall, on both sides of the doorway, straw pallets with wool "
              "blankets where the mule drivers sleep; pine branches and red ribbons hung for the feast. Top right room: the kitchen, a floor "
              "of stone flags, a cooking hearth with a fire in its top right corner, a work table, wheels of mountain cheese on a shelf along "
              "the top wall, two barrels; its doorway in its left wall. Below the kitchen: a narrow plank corridor running left to right, "
              "open to the common room at its left end. Under the corridor: three small bedrooms side by side, each with a doorway in its "
              "top wall: the left one with one wooden bed with a red wool blanket and a small chest, the middle one with one bed with a blue "
              "blanket, the right one with two narrow beds." + PHOTO,
}

L["chapelle_de_haut_corn"] = {
    "sketch": ["########################",
               "#####..............#####",
               "#...#..............#...#",
               "#...#..............#...#",
               "#......................#",
               "#...#..............#...#",
               "#...#..............#####",
               "#####..............#...#",
               "#####..............#...#",
               "#####..................#",
               "#####..............#...#",
               "#####..............#...#",
               "##########....##########",
               "........................",
               "........................",
               "........................"],
    "pal": {"#": (66, 64, 64), ".": (132, 128, 120)},
    "ops": [("r", SNOW, 0, 13, 24, 16), ("r", (128, 124, 118), 9, 13, 15, 14.4), ("r", (90, 62, 40), 9, 13.6, 9.6, 14.2), ("r", (90, 62, 40), 14.4, 13.6, 15, 14.2),
            ("r", (156, 152, 146), 5, 1, 19, 3.2), ("r", (224, 218, 204), 10, 1.2, 14, 2), ("d", (250, 220, 120), 10.3, 1.6, .2), ("d", (250, 220, 120), 13.7, 1.6, .2),
            *[("r", (110, 74, 44), x0, y, x0 + 5, y + .5) for y in (4.3, 6.0, 7.7, 9.4) for x0 in (6, 13)],
            ("d", (160, 156, 150), 16.6, 10.8, .55),
            ("r", (180, 168, 150), 1.1, 2.1, 1.9, 3.9), ("r", (110, 76, 50), 1.1, 3.0, 1.9, 3.9), ("r", (96, 64, 40), 3.1, 5.2, 3.9, 5.9), ("r", (96, 64, 40), 1.1, 5.3, 2.4, 5.9),
            ("r", (150, 108, 64), 21.2, 2, 21.9, 5), ("d", (170, 150, 110), 21.5, 5.0, .35),
            ("r", (120, 84, 52), 20, 7, 23, 8.4), ("d", (140, 100, 64), 21.5, 10.2, .4)],
    "prompt": "A small old stone chapel of a snowy mountain shepherds' village, at night, with the roof removed, lit by the candles of the "
              "altar. Thick walls of rough grey granite (the darkest blocks). Along the bottom of the picture: fresh deep snow with footprints, "
              "and an open porch of grey flagstones with two square wooden posts in front of the chapel's wide doorway, which is in the middle "
              "of its bottom wall. The big middle room is the nave: a floor of worn grey flagstones; at its top end a raised choir of paler "
              "stone, one step up, with a stone altar covered by a white cloth and many lit candles; four rows of plain wooden pews on each "
              "side of a central aisle; a round stone baptismal font near the doorway, on the right. Left of the nave, behind a doorway in its "
              "left wall: the priest's small sacristy, a narrow cot with a brown wool blanket, a wooden cupboard, a low chest. Top right, "
              "behind a doorway in the nave's right wall: the square base of the little bell tower, a steep wooden ladder standing against "
              "its wall going up to an empty belfry, a coil of rope on the floor, no bell. Bottom right, behind a doorway: a woodshed, firewood "
              "stacked high along its top wall, a chopping block." + PHOTO,
}

L["maisons_de_haut_corn"] = {
    "sketch": ["########################",
               "########################",
               "#......##........#######",
               "#......##........#######",
               "#......##........#######",
               "#......##........##....#",
               "#......##........##....#",
               "#......##........##....#",
               "#......##........##....#",
               "#......##........##....#",
               "#......##........##....#",
               "#......##........##....#",
               "###.########..######.###",
               "........................",
               "........................",
               "........................"],
    "pal": {"#": (62, 60, 60), ".": (128, 94, 62)},
    "ops": [("r", SNOW, 0, 13, 24, 16), ("r", (206, 210, 216), 0, 0, 24, 1.4), ("r", (206, 210, 216), 7.3, 1.4, 8.7, 12), ("r", (206, 210, 216), 17.3, 1.4, 18.7, 5),
            ("r", (206, 210, 216), 19, 1.4, 24, 4.6),
            ("r", (116, 90, 64), 1, 2, 7, 12),
            ("r", STONE, 1, 5, 2, 8), ("r", FIRE, 1, 5.8, 1.8, 7.2), ("r", DARK, 4.8, 2, 7, 4.2), ("r", (170, 60, 50), 5.1, 2.3, 6.8, 3.9),
            ("r", WOOD, 3, 6, 5, 7), ("d", (120, 84, 50), 4.5, 9.6, .55), ("d", (222, 216, 202), 1.6, 10.6, .5), ("d", (222, 216, 202), 2.7, 10.9, .45),
            ("r", STONE, 11, 2, 14, 2.8), ("r", FIRE, 11.6, 2, 13.4, 2.6),
            ("r", WOOD, 10, 5, 16, 6), ("r", DARK, 10, 4.5, 16, 4.8), ("r", DARK, 10, 6.2, 16, 6.5),
            ("r", BED, 15.1, 8, 15.9, 10), ("r", (110, 60, 130), 15.1, 8.8, 15.9, 10), ("r", (96, 64, 40), 14, 10.3, 15, 10.9),
            ("r", (120, 84, 50), 10.6, 8.8, 11.2, 9.4), ("r", (96, 64, 40), 9, 7, 9.5, 11),
            ("r", (140, 100, 60), 19.2, 5.2, 22.8, 5.8), ("d", (120, 116, 110), 20.5, 8, .5), ("d", FIRE, 20.5, 8, .28),
            ("r", BED, 22.1, 8.5, 22.9, 10.5), ("d", (170, 150, 110), 19.6, 10.6, .35)],
    "prompt": "Three small separate stone houses of a mountain shepherds' village, side by side, seen from straight above at night, the roofs "
              "removed, firelight. Thick walls of rough grey stone (the darkest blocks); between the houses and behind them, snowy rock. Along "
              "the bottom of the picture: a strip of trodden snow outside, onto which each house has one doorway in its bottom wall. Left "
              "house: an old shepherdess's home, a beaten-earth floor, a stone hearth with a fire in the middle of its left wall, an enclosed "
              "wooden box bed with a red blanket in its top right corner, a small table with two stools, a spinning wheel and baskets of raw "
              "wool near the bottom. Middle house, the largest: the village common house, a plank floor, a hearth with a fire in the middle "
              "of its top wall, a long council table with two benches in the middle, a narrow bed with a purple blanket and a small travelling "
              "chest in its bottom right corner, a wooden music stand, and a low shelf of songbooks along its left wall. Right house, the "
              "smallest: a horn-blower's hut, a plank floor, along its top wall a long empty wooden cradle where a huge horn used to rest, a "
              "small iron brazier with embers, a narrow bunk along its right wall, a coil of rope." + PHOTO,
}

L["auberge_de_claviere"] = {
    "sketch": ["########################",
               "#.....#.....#.....#....#",
               "#.....#.....#.....#....#",
               "#.....#.....#.....#....#",
               "#.....#.....#.....#....#",
               "###.#####.####.#####.###",
               "#..............#.......#",
               "#..............#.......#",
               "#......................#",
               "#..............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "###########..###########",
               "........................",
               "........................"],
    "pal": {"#": (58, 56, 58), ".": (104, 74, 50)},
    "ops": [("r", (110, 112, 116), 0, 14, 24, 16), ("d", DARK, 2, 14.6, .45), ("d", DARK, 21.5, 14.6, .45),
            ("r", (150, 70, 52), 16, 6, 23, 13),
            ("r", STONE, 1, 8, 2, 11), ("r", FIRE, 1, 8.7, 1.8, 10.3),
            ("r", (72, 48, 30), 12.4, 7.4, 13.2, 12.6), ("r", (200, 170, 90), 14.2, 7.5, 14.9, 12.5),
            ("d", WOOD, 4, 7.5, .8), ("d", WOOD, 7.5, 7.5, .8), ("d", WOOD, 4, 11, .8), ("d", WOOD, 8, 11, .8), ("r", WOOD, 6, 9.3, 11, 10),
            ("r", STONE, 21.8, 11, 23, 13), ("r", FIRE, 22, 11.6, 22.9, 12.7), ("r", (120, 84, 50), 18, 8.5, 20.5, 9.5), ("r", (190, 110, 60), 16, 6, 19, 6.5),
            ("r", BED, 1.1, 1.1, 1.9, 2.9), ("r", (120, 40, 40), 1.1, 2, 1.9, 2.9), ("r", (96, 64, 40), 4.2, 1.2, 4.9, 1.8),
            ("r", BED, 11.1, 1.1, 11.9, 2.9), ("r", (40, 70, 120), 11.1, 2, 11.9, 2.9), ("r", (96, 64, 40), 7.2, 1.2, 7.9, 1.8),
            ("r", BED, 13.1, 1.1, 13.9, 2.9), ("r", (70, 100, 60), 13.1, 2, 13.9, 2.9), ("r", BED, 17.1, 1.1, 17.9, 2.9), ("r", (70, 100, 60), 17.1, 2, 17.9, 2.9),
            ("r", (150, 110, 70), 19, 1, 21, 2.5), ("d", DARK, 22, 1.6, .45), ("d", DARK, 22, 2.8, .45)],
    "prompt": "The ground floor of a town inn in a city of locksmiths, at night, with the roof removed, warm lamplight. Walls of dark grey "
              "stone (the darkest blocks). Along the bottom edge of the picture: a wet cobbled courtyard outside with two barrels; the inn's "
              "wide double doorway is in the middle of its bottom wall. The big room on the left: the common room, a floor of dark oak planks; "
              "a stone fireplace with a fire in the middle of its left wall; four round tables with stools and one long table; along its right "
              "side a long oak bar counter, and on the wall right behind the counter a big board hung with dozens of large iron and brass keys. "
              "Along the top of the picture: four small rooms side by side, each with a doorway in its bottom wall. The first three are "
              "bedrooms opening onto the common room: the left one with a wooden bed with a red blanket and a small chest, the second with a "
              "bed with a blue blanket and a chest, the third with two beds with green blankets. The fourth, top right, is a storeroom with "
              "crates and two barrels, opening onto the kitchen. Right of the common room: the kitchen, a red brick floor, a cooking hearth "
              "with a fire in its bottom right corner, a work table, copper pans on a shelf; its doorway in its left wall." + PHOTO,
}

L["auberge_de_port_lumineux"] = {
    "sketch": ["########################",
               "#.............#........#",
               "#......................#",
               "#.............#........#",
               "#.............#.########",
               "#.............#.#......#",
               "#.............#........#",
               "#.............#.########",
               "#...............#......#",
               "#.............#........#",
               "#.............#.########",
               "#.............#.#......#",
               "#.............#........#",
               "####..##################",
               "........................",
               "........................"],
    "pal": {"#": (62, 62, 66), ".": (118, 116, 112)},
    "ops": [("r", (96, 100, 108), 0, 14, 24, 16), ("r", (80, 84, 92), 0, 15.3, 24, 16),
            ("r", (110, 84, 60), 15, 4, 16, 13), ("r", (150, 120, 90), 17, 5, 23, 7), ("r", (150, 120, 90), 17, 8, 23, 10), ("r", (150, 120, 90), 17, 11, 23, 13),
            ("r", STONE, 1, 5, 2, 9), ("r", FIRE, 1, 5.8, 1.8, 8.2),
            ("r", (50, 40, 32), 11.6, 1, 12.6, 6.5), ("r", (40, 40, 44), 3, 1, 8, 1.9), ("d", (110, 150, 140), 9.5, 1.4, .35), ("d", (110, 150, 140), 10.4, 1.5, .3),
            *[("d", WOOD, x, y, .75) for x, y in ((4, 4.5), (8, 4.5), (4, 9.5), (8, 9.5), (10.5, 11.5))],
            *[("d", (250, 200, 90), x, y, .18) for x, y in ((4, 4.5), (8, 4.5), (4, 9.5), (8, 9.5), (10.5, 11.5), (6, 7), (10, 7.5))],
            ("r", STONE, 20, 1, 23, 2.2), ("r", FIRE, 20.6, 1.1, 22.6, 1.8), ("r", (120, 84, 50), 16.5, 2, 19, 3),
            ("r", BED, 21.1, 5.1, 22.9, 5.9), ("r", (50, 80, 140), 21.1, 5.1, 21.9, 5.9), ("r", (96, 64, 40), 17.2, 5.1, 17.9, 5.9),
            ("r", BED, 21.1, 8.1, 22.9, 8.9), ("r", (50, 80, 140), 21.1, 8.1, 21.9, 8.9), ("r", (96, 64, 40), 17.2, 8.1, 17.9, 8.9),
            ("r", BED, 21.1, 11.1, 22.9, 11.9), ("r", (50, 80, 140), 21.1, 11.1, 21.9, 11.9), ("r", BED, 21.1, 12.1, 22.9, 12.9), ("r", (50, 80, 140), 21.1, 12.1, 21.9, 12.9)],
    "prompt": "The ground floor of a harbour inn of a stone port town, at night, with the roof removed, lit by many brass oil lamps. Thick "
              "walls of grey granite (the darkest blocks). Along the bottom edge of the picture: the wet flagstones of the quay outside; the "
              "inn's doorway is near the left of its bottom wall. The big room on the left: the common room, a floor of worn grey flagstones, "
              "a stone fireplace with a fire in the middle of its left wall, a bar counter of dark tarred ship timber along the right part of "
              "the room, a big old rusty iron ship's anchor lying along the top wall, fishing nets and green glass floats hung beside it, five "
              "round tables with stools, and brass oil lamps glowing on the tables. Top right room: the kitchen, a stone floor, a cooking "
              "hearth with a fire in its top right corner, a table with fish and a cauldron; a doorway in its left wall to the common room "
              "and one in its bottom left corner. Right of the common room: a narrow plank corridor running from top to bottom, reached from "
              "the common room by a doorway in the middle; on its right, three small bedrooms one above the other, each with a doorway at the "
              "left end of its bottom row: one bed with a blue blanket and a sea chest in each of the top two, two beds in the bottom one." + PHOTO,
}

L["auberge_de_sel_gris"] = {
    "sketch": ["########################",
               "#.....#..........#.....#",
               "#......................#",
               "#......................#",
               "#.....#..........#######",
               "#######..........#.....#",
               "#.....#................#",
               "#.....#................#",
               "#................#######",
               "#......................#",
               "#.....#................#",
               "#.....#..........#.....#",
               "###########..###########",
               "........................",
               "~~~~~~~~~~~..~~~~~~~~~~~",
               "~~~~~~~~~~~..~~~~~~~~~~~"],
    "pal": {"#": (70, 68, 64), ".": (134, 126, 112), "~": (34, 46, 44)},
    "ops": [("r", (150, 140, 124), 0, 13, 24, 14), ("r", (150, 140, 124), 11, 14, 13, 16),
            *[("r", (184, 168, 136), x, y, x + 1, y + 2) for x, y in ((6, 2), (17, 2), (6, 8), (17, 6), (17, 9))],
            ("r", (140, 136, 130), 10.5, 5.5, 12.5, 7.5), ("d", FIRE, 11.5, 6.5, .5),
            ("r", (180, 176, 168), 7, 1, 16, 1.7), ("r", WOOD, 8, 9, 10, 10.5), ("r", WOOD, 13, 9, 15, 10.5), ("r", WOOD, 8, 3, 9.5, 4.5),
            ("r", (160, 96, 60), 1, 1, 3, 2), ("r", FIRE, 1.4, 1.1, 2.6, 1.8), ("r", (120, 84, 50), 3, 2.6, 5, 3.4), ("r", (24, 34, 34), 3.6, 4.0, 4.6, 4.9),
            ("d", (232, 230, 224), 1.6, 7.4, .5), ("d", (232, 230, 224), 2.8, 7.4, .5), ("d", (232, 230, 224), 1.6, 8.6, .5), ("d", DARK, 4.6, 10.4, .45), ("d", DARK, 3.4, 10.4, .45),
            ("r", BED, 21.1, 1.1, 22.9, 1.9), ("r", (120, 124, 130), 21.1, 1.1, 21.9, 1.9),
            ("r", BED, 21.1, 5.1, 22.9, 5.9), ("r", (120, 124, 130), 21.1, 5.1, 21.9, 5.9),
            ("r", BED, 21.1, 9.1, 22.9, 9.9), ("r", (120, 124, 130), 21.1, 9.1, 21.9, 9.9), ("r", BED, 21.1, 11.1, 22.9, 11.9), ("r", (120, 124, 130), 21.1, 11.1, 21.9, 11.9)],
    "prompt": "An inn built of weathered grey wood on stilts over a dark salt marsh, at night, with the roof removed, lantern light. The walls "
              "are thick walls of grey timber logs (the darkest blocks). Along the bottom of the picture: a wide open plank deck in front of "
              "the inn, and below it dark still marsh water, with a narrow wooden gangway crossing the water in the middle down to the bottom "
              "edge; the inn's doorway is in the middle of its bottom wall, at the top of the gangway. Inside, the big middle room: the common "
              "room, a floor of grey planks; in its middle a square hearth of flat stones with a small fire; a counter made of old salt "
              "barrels and planks along its top wall; two tables with benches lower down and a small table up left; dried eels and bunches "
              "of herbs hanging from a beam. The common room is joined to each side room by a wide open doorway, a clear gap two squares long "
              "in the log wall (the pale plank blocks crossing the walls), with the floor planks running through it: no door leaf, no wall "
              "there. Top left room: the kitchen, a clay stove with a fire in its top left corner, a table with gutted "
              "fish, a small square trapdoor open in the floor showing the dark water below; doorway in its right wall. Bottom left room: the "
              "salt store, white sacks of salt and barrels of brine; doorway in its right wall. Right side: three small bedrooms one above "
              "the other, each with a doorway in its left wall: one bed with a grey wool blanket in each of the top two, two beds in the "
              "bottom one." + PHOTO,
}

L["auberge_de_fondebrune"] = {
    "sketch": ["########################",
               "#......#......#........#",
               "#......#......#........#",
               "#......#......#........#",
               "#......#......#........#",
               "####.######.###.########",
               "#...............#......#",
               "#...............#......#",
               "#......................#",
               "#...............#......#",
               "#...............#......#",
               "#...............#......#",
               "#...............#......#",
               "#######..###############",
               "........................",
               "........................"],
    "pal": {"#": (38, 36, 36), ".": (84, 82, 80)},
    "ops": [("r", (60, 58, 58), 0, 14, 24, 16), ("r", (230, 110, 30), 3, 14.8, 9, 14.9), ("r", (230, 110, 30), 15, 15.2, 20, 15.3),
            ("d", (170, 100, 56), 8, 9.5, 1.5), ("d", (60, 56, 54), 8, 9.5, 1.0), ("d", FIRE, 8, 9.5, .65),
            ("r", (184, 110, 60), 14.2, 6.3, 15, 12.6), ("r", (60, 44, 32), 2, 6.5, 5, 7.5), ("r", (60, 44, 32), 2, 11, 5, 12), ("r", (60, 44, 32), 11, 11, 13, 12),
            ("d", (200, 40, 40), 3.5, 7, .2), ("d", (40, 180, 80), 3.5, 11.5, .2), ("d", (230, 170, 40), 12, 11.5, .2),
            ("r", (140, 70, 50), 20, 10, 23, 13), ("r", FIRE, 20.8, 11, 22.4, 12.2), ("r", (120, 84, 50), 18, 7, 20, 8), ("r", (190, 110, 60), 17, 6, 23, 6.5),
            ("r", BED, 1.1, 1.1, 1.9, 2.9), ("r", (150, 70, 40), 1.1, 2, 1.9, 2.9), ("r", BED, 3.1, 1.1, 3.9, 2.9), ("r", (150, 70, 40), 3.1, 2, 3.9, 2.9),
            ("r", BED, 11.1, 1.1, 12.9, 2.9), ("r", (150, 70, 40), 11.1, 2, 12.9, 2.9), ("r", (96, 64, 40), 8.2, 1.2, 9, 2),
            ("r", (120, 118, 112), 15, 1, 23, 5), ("r", (60, 120, 130), 17, 1.8, 21, 3.8), ("r", (150, 146, 138), 15.2, 1.2, 15.8, 4.8)],
    "prompt": "The ground floor of an inn of a city of glass makers and metal founders, in the evening, with the roof removed, warm firelight "
              "and coloured glass lamps. Thick walls of black basalt blocks (the darkest blocks). Along the bottom edge: a street of black "
              "basalt flagstones outside, with thin glowing orange cracks between them; the inn's doorway is left of the middle of its bottom "
              "wall. The big room: the common hall, a floor of polished black basalt slabs; left of its middle a round open hearth with a fire, "
              "under a big round hanging hood of hammered copper (copper ring); a long counter topped with copper sheet along its right side; "
              "three heavy dark wooden tables with stools, each with a lamp of red, green or amber glass. Right of the hall: the kitchen, a "
              "brick floor, a domed brick bread oven with a fire in its bottom right corner, a work table, copper pots on a shelf along its top; "
              "doorway in its left wall. Along the top: two bedrooms, each with a doorway in its bottom wall: the left one with two beds with "
              "rust-red blankets, the right one with one big bed and a small table; top right: a bath room with a grey stone floor, a square "
              "sunken stone basin of steaming hot water in its middle, a stone bench along its left wall; its doorway in its bottom left "
              "corner." + PHOTO,
}

L["auberge_de_hautemure"] = {
    "sketch": ["########################",
               "#....#.................#",
               "#......................#",
               "#......................#",
               "######.................#",
               "#....#.................#",
               "#......................#",
               "#......................#",
               "######.................#",
               "#....#.........###..####",
               "#..............#.......#",
               "#..............#.......#",
               "#....#.........#.......#",
               "##########..############",
               "........................",
               "........................"],
    "pal": {"#": (66, 50, 40), ".": (150, 112, 70)},
    "ops": [("r", (120, 118, 114), 0, 14, 24, 16),
            *[("r", (190, 160, 118), x, y, x + w, y + h) for x, y, w, h in ((5, 2, 1, 2), (5, 6, 1, 2), (5, 10, 1, 2), (18, 9, 2, 1))],
            ("r", STONE, 21.8, 3, 23, 6.5), ("r", FIRE, 22, 3.6, 22.9, 5.9), ("r", (200, 180, 110), 19.5, 3.5, 21.5, 6),
            ("r", WOOD, 9, 3, 18, 3.8), ("r", DARK, 9, 2.5, 18, 2.8), ("r", DARK, 9, 4, 18, 4.3),
            ("r", WOOD, 9, 6, 18, 6.8), ("r", DARK, 9, 5.5, 18, 5.8), ("r", DARK, 9, 7, 18, 7.3),
            ("d", (50, 80, 170), 13.5, 1.3, .5), ("d", (220, 220, 230), 13.5, 1.3, .22), ("r", (72, 48, 30), 7, 10, 7.8, 12.5), ("d", WOOD, 11, 11, .75),
            ("r", (170, 150, 120), 16, 10, 23, 13), ("r", STONE, 21.8, 11.5, 23, 13), ("r", FIRE, 22, 12, 22.9, 12.9), ("r", (120, 84, 50), 17, 11, 19.5, 11.8),
            ("r", BED, 1.1, 1.1, 2.9, 1.9), ("r", (50, 80, 160), 2.1, 1.1, 2.9, 1.9), ("r", (96, 64, 40), 1.2, 3.1, 1.9, 3.8),
            ("r", BED, 1.1, 5.1, 2.9, 5.9), ("r", (50, 80, 160), 2.1, 5.1, 2.9, 5.9), ("r", (96, 64, 40), 1.2, 7.1, 1.9, 7.8),
            ("r", BED, 1.1, 9.1, 2.9, 9.9), ("r", (50, 80, 160), 2.1, 9.1, 2.9, 9.9), ("r", BED, 1.1, 12.1, 2.9, 12.9), ("r", (50, 80, 160), 2.1, 12.1, 2.9, 12.9)],
    "prompt": "The ground floor of an old half-timbered inn of a royal castle town, in the evening, with the roof removed, warm firelight. "
              "Walls of dark oak beams and white plaster (the darkest blocks). Along the bottom edge: a cobbled street outside; the inn's "
              "doorway is in the middle of its bottom wall. The big L-shaped room: the common room, a floor of wide oak planks strewn with "
              "fresh rushes; a big stone fireplace with a log fire in the middle of its right wall, a straw-coloured rug before it; two long "
              "tables with benches across the room; on the top wall a round painted wooden sign, a blue shield with a small silver stag; a "
              "short bar counter and one round table in the lower part; blue and silver garlands. Left side: three small bedrooms one above "
              "the other, each joined to the common room by a wide open doorway in its right wall, a clear gap two squares long in the timber "
              "wall (the pale plank blocks crossing the wall), the floor planks running through it, no door leaf: a wooden bed with a blue blanket and a small chest in each of the top two, "
              "two beds in the bottom one. Bottom right room: the kitchen, a tiled floor, a hearth with a fire in its bottom right corner, a "
              "work table, hanging hams; its wide open doorway in its top wall (the pale block), the floor running through it." + PHOTO,
}

L["pavillon_du_cerf_blanc"] = {
    "sketch": ["########################",
               "#...#..............#...#",
               "#...#..............#...#",
               "#......................#",
               "#...#..............#...#",
               "#...#..............#...#",
               "#####..............#####",
               "#...#..............#...#",
               "#...#..............#...#",
               "#......................#",
               "#...#..............#...#",
               "#...#..............#...#",
               "#...#..............#...#",
               "##.########..###########",
               "........................",
               "........................"],
    "pal": {"#": (64, 60, 56), ".": (124, 118, 108)},
    "ops": [("r", (90, 76, 58), 0, 14, 24, 16), ("d", (70, 80, 86), 6, 15, .8, .4), ("d", (70, 80, 86), 18, 14.7, .9, .4),
            ("r", STONE, 9.5, 1, 14.5, 2.2), ("r", FIRE, 10.5, 1, 13.5, 1.8), ("r", (110, 84, 60), 10, 3, 14, 4.6),
            ("r", WOOD, 7, 6.2, 17, 7.6), ("r", DARK, 7, 5.6, 17, 5.9), ("r", DARK, 7, 7.9, 17, 8.2), ("r", (120, 40, 40), 5.8, 6.3, 6.7, 7.5),
            ("r", (70, 96, 60), 16.6, 1.2, 18, 2), ("r", (120, 84, 50), 18.2, 8, 18.9, 11.8),
            ("r", (204, 180, 112), 1, 1, 4, 2.6), ("r", (204, 180, 112), 1, 4, 2.6, 6), ("r", (120, 116, 110), 3.1, 4.6, 3.9, 5.6),
            ("r", (204, 180, 112), 1, 7, 4, 13), ("r", (110, 76, 46), 1, 9.8, 4, 10.2), ("r", (120, 84, 50), 1, 7, 1.5, 13),
            ("r", BED, 21.1, 1.1, 22.9, 2.9), ("r", (60, 100, 60), 21.1, 1.9, 22.9, 2.9), ("r", (120, 84, 50), 20.2, 4.2, 21.8, 4.9),
            *[("r", BED, x + .1, y + .1, x + .9, y + 1.9) for x in (20, 22) for y in (7, 11)]],
    "prompt": "The great hall of a royal hunting lodge at the edge of a deep forest, on a rainy night, with the roof removed, firelight. Thick "
              "walls of grey stone (the darkest blocks). Along the bottom edge: a muddy courtyard with puddles outside; the hall's wide doorway "
              "is in the middle of its bottom wall, and a smaller doorway near the left end opens into the stable. The big middle room: the "
              "hall, a floor of large worn flagstones; in the middle of its top wall a huge stone fireplace with a roaring fire, and a big pair "
              "of white stag antlers mounted on the chimney breast above it; a brown bearskin rug before the fire; a very long oak table with "
              "benches across the middle of the hall, a high-backed armchair with red cushions at its left end; a green-painted iron-bound "
              "chest near the top right corner; a rack of long boar spears along the right wall; hunting horns of brass hanging on the walls. "
              "Top left room: the kennel, straw beds and a stone water trough, no dogs; its doorway in its right wall. Bottom left: the stable, "
              "two stalls with straw parted by a plank wall, a hay rack along the left wall, no horses; its doorways in its right wall and in "
              "its bottom wall. Top right room: the bedroom of the Master of the Hunt, a big bed with a green blanket, a small desk with a "
              "map; its doorway in its left wall. Bottom right room: the huntsmen's dormitory, four narrow bunks with grey blankets; its "
              "doorway in its left wall." + PHOTO,
}

L["cabinet_de_la_reine"] = {          # painted twice: the first painting walled the antechamber off from the study
    "sketch": ["########################",
               "#....#.................#",
               "#....#.................#",
               "#......................#",
               "#....#.................#",
               "######.................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "##########..############",
               "........................",
               "........................"],
    "pal": {"#": (88, 86, 84), ".": (132, 92, 58)},
    "ops": [("d", (150, 146, 140), 2.5, 2.5, 1.7), ("d", (80, 78, 76), 2.5, 2.5, .35), ("r", (190, 160, 120), 4, 2.6, 7, 3.6),
            ("r", STONE, 9, 1, 13, 2), ("r", FIRE, 9.8, 1, 12.2, 1.7), ("r", (120, 84, 50), 13.4, 2.4, 14, 3),
            ("r", (46, 66, 132), 8, 5, 17, 11), ("d", (200, 200, 210), 12.5, 8, 1.0),
            ("r", (96, 62, 38), 17, 3, 20, 4.2), ("r", (60, 70, 140), 18, 2.2, 19, 2.9), ("r", (220, 220, 210), 18.2, 3.2, 19, 4),
            ("r", (170, 200, 230), 23.1, 2, 23.9, 5), ("r", (170, 200, 230), 23.1, 9, 23.9, 12),
            ("r", (150, 146, 140), 21.5, 6.6, 22.5, 7.6), ("r", (214, 176, 70), 21.6, 6.7, 22.4, 7.4),
            ("r", (110, 74, 44), 2, 9, 5.5, 11.5), ("r", (96, 140, 80), 2.2, 9.2, 5.3, 11.3), ("r", (190, 200, 210), 2.3, 10.2, 5.2, 10.4),
            ("r", (120, 84, 50), 6.5, 11.6, 7.1, 12.2), ("r", (84, 56, 34), 14, 12.2, 22, 13), ("r", (176, 160, 130), 1.2, 6, 1.9, 8.5),
            ("r", (190, 160, 120), 10, 12.6, 12, 14.4),
            ("r", (150, 146, 142), 0, 14, 24, 16), ("r", (110, 74, 44), 14, 14.2, 18, 14.8),
            ("r", (128, 124, 118), 0, 14, 1, 16), ("r", (140, 136, 130), 1, 14, 2, 16), ("r", (152, 148, 142), 2, 14, 3, 16)],
    "prompt": "The private study of an old queen on the first floor of a royal castle keep, in the late afternoon, with the roof removed, soft "
              "daylight and firelight. Thick walls of pale grey stone (the darkest blocks). The big room: the study, a floor of polished oak "
              "parquet; in its top wall a stone fireplace with a small fire and a stool beside it; in the middle a large deep-blue carpet "
              "with a silver stag woven in its centre; near the top right a big writing desk with papers and a chess board, and a blue "
              "armchair behind it; in the right wall two tall windows with deep stone sills (the pale blue marks), and between them, against "
              "the wall, a small golden casket on a slender stone pedestal; at the bottom left of the room a large table holding a painted "
              "relief model of a green valley crossed by a silver river, and a wooden reading lectern beside it; a low bookcase along the "
              "bottom wall on the right; a folded canvas camp bed against the left wall. In the top left corner: a small round stone tower "
              "filled by a spiral staircase going up, and a short narrow passage (the pale block) running from the staircase through the thick "
              "wall into the study: an open doorway, clearly visible. In the middle of the study's bottom wall: a wide double doorway, open, "
              "its floor running through (the pale block). Below the bottom wall, along the whole bottom edge of the picture: a long stone "
              "landing of grey flagstones outside the study, a long wooden bench against the study's wall, and at its left end a few wide "
              "stone steps going down out of the left edge of the picture." + PHOTO,
}

L["caves_de_hautemure"] = {
    "sketch": ["#########..#############",
               "#.....#..........#.....#",
               "#.....#..........#.....#",
               "#.....#..........#.....#",
               "###.####..###..###.....#",
               ".................#.....#",
               ".................#.....#",
               "#.....#.....#..........#",
               "#................#.....#",
               "#................#.....#",
               "##..###..###..#..#.....#",
               "#....#....#......#.....#",
               "#....#....#......#.....#",
               "#....#....#......#.....#",
               "#....#....#......#.....#",
               "########################"],
    "pal": {"#": (34, 30, 30), ".": (88, 82, 74)},
    "ops": [("r", (130, 126, 118), 9, 0, 11, .7), ("r", (116, 112, 104), 9, .7, 11, 1.4), ("r", (102, 98, 92), 9, 1.4, 11, 2.1),
            ("r", (130, 126, 118), 0, 5, .7, 7), ("r", (116, 112, 104), .7, 5, 1.4, 7), ("r", (102, 98, 92), 1.4, 5, 2.1, 7),
            ("r", (110, 74, 44), 2, 2, 4, 3), ("d", DARK, 4.6, 2.5, .35), ("r", (96, 64, 40), 1.1, 3.2, 1.9, 3.9),
            *[("r", (150, 150, 156), x, 1.05, x + .25, 1.7) for x in (1.4, 2.4, 3.4, 4.4)],
            ("r", (170, 170, 176), 2, 10.3, 4, 10.6), ("r", (170, 170, 176), 7, 10.3, 9, 10.6), ("r", (170, 170, 176), 12, 10.3, 14, 10.6), ("r", (170, 170, 176), 15, 10.3, 17, 10.6),
            ("r", (90, 50, 50), 1, 11, 5, 11.6), ("r", (90, 50, 50), 1, 13.4, 5, 14), ("r", (230, 228, 220), 6.2, 11.2, 8, 12.2), ("d", (150, 80, 60), 8.8, 13.4, .35),
            *[("d", DARK, x, y, .5) for x in (11.6, 12.8, 14, 15.2, 16.4) for y in (11.7, 13.3)],
            ("r", (90, 60, 40), 18, 1, 23, 1.7), ("r", (90, 60, 40), 22.2, 3, 23, 6), ("r", (110, 80, 50), 19, 3.6, 21, 5), ("d", (220, 190, 80), 20, 4.3, .55),
            ("r", (130, 100, 70), 19.6, 8, 21.4, 9.8), ("r", (14, 14, 16), 22.1, 13.1, 22.9, 13.9), ("r", (120, 120, 126), 22.3, 13.2, 22.7, 13.8),
            ("r", (90, 60, 40), 18.2, 11, 19.5, 12.5), ("d", (250, 200, 90), 8, 6, .25), ("d", (250, 200, 90), 15.5, 8.4, .25)],
    "prompt": "Vaulted cellars under a royal castle, at night, in the dark, lit by two lanterns; dim, but every part of the map stays readable. "
              "Thick walls of old brick and stone (the darkest blocks); the vaults are removed, so the floors of flagstones are visible. Top "
              "middle: a narrow stone staircase comes down from the top edge of the picture into a small stair hall, which opens by two "
              "archways onto a long vaulted cellar hall running left to right across the middle, with two square stone pillars. At the left "
              "end of the hall: a few wide stone steps going up out of the left edge of the picture. Top left: the old cellarer's post, a "
              "table, a stool, an iron-bound chest, and four big iron levers in a row along its top wall; its doorway in its bottom wall. "
              "Along the bottom: three storage cages, each closed by iron grilles in its top wall: the left one with wine racks full of "
              "bottles, the middle one with white sacks of salt and hams hanging, the right one, the largest, full of big beer barrels, with "
              "two grilles. Right side, behind an old worm-eaten doorway in the hall's right wall: the old abandoned storeroom, a long room "
              "full of dust and cobwebs, collapsed wooden shelves along its top wall, broken crates, a big round wheel of cheese on a crate, a "
              "square of old planks covering a pit in the middle of the floor, and in its bottom right corner a black hole in the floor with "
              "the top of an iron ladder going down." + PHOTO,
}


# ================= corrected by looking at the paint =================
# each map: its grid, zones and scenery as painted, then the things that change, then its door(s) on the outdoor map

def walls(grid, name, note):
    """The walls of a map, every '#' square, under one name."""
    return (name, runs(grid, "#"), note)


# ---- L'auberge du Corn (Haut-Corn) ----
_g = ["########################",
      "###.oo......############",
      "###....o.oo.#oooooo.####",
      "###....o....#o......o###",
      "###o...ooooo#o..ooo..oo#",
      "###o........#o.......oo#",
      "###o..oooo..#ooooooooo##",
      "###o..oooo............##",
      "###o........#.........##",
      "###.oo...ooo#o..#.#..o##",
      "###ooo...ooo#oo.#o#ooo##",
      "###oooo..ooo#oo.#o#ooo##",
      "###.........#ooo#o#ooo##",
      "#######..###############",
      "........................",
      "........................"]
L["auberge_du_corn"].update(sombre=True, arrivee="porte de l'auberge", grid=_g,
    zones={"porte de l'auberge": [7, 12], "neige devant l'auberge": [7, 14], "salle commune": [6, 9], "cheminée": [4, 6], "derrière le comptoir": [8, 3],
           "longue table": [5, 7], "paillasses des muletiers": [7, 11], "cuisine": [15, 3], "âtre de la cuisine": [19, 3], "couloir": [17, 7],
           "chambre rouge": [14, 9], "chambre bleue": [17, 9], "chambre des deux lits": [20, 9]},
    description="L'auberge du Corn, à Haut-Corn, vue de haut sans son toit, la nuit, la veille de la fête, à la lueur des feux : une auberge basse "
                "de pierre grise. À l'ouest, la salle commune, un vieux plancher de pin, la grosse cheminée de pierre dans le mur de l'ouest et ses "
                "bûches, un comptoir de bois en équerre au nord devant les tonnelets, une longue table et ses bancs garnis de sapin et de rubans "
                "rouges, deux tables rondes, et le long du mur du sud, de part et d'autre de la porte, les paillasses où dorment les muletiers ; "
                "au nord-ouest, la trappe de planches de la petite cave. Au nord-est, la cuisine dallée, son âtre en biais dans l'angle, les meules "
                "de fromage des Bergeries hautes sur l'étagère, une table, une marmite ; une étagère basse la sépare du couloir. Au sud-est, trois "
                "alcôves fermées de cloisons de planches et ouvertes sur le couloir : le grand lit rouge, le lit bleu, et deux lits côte à côte. "
                "Au sud, la porte, et dehors la neige. L'aubergiste est Youenn, un grand muletier à la retraite qui parle peu et sert chaud.",
    decor=[
        ("trappe de la cave, deux battants de planches", [[4, 1, 5, 1]], "ouverte, elle donne sur l'escalier raide de la cave : les tonneaux, le râtelier à bouteilles et le cellier aux fromages"),
        ("cheminée de la salle", [[3, 5, 3, 7]], "un gros manteau de pierre, un feu de mélèze ; on s'y réchauffe en rentrant de la neige"),
        ("bûches empilées", [[3, 4, 3, 4], [3, 8, 3, 8]], ""),
        ("comptoir de bois", [[7, 2, 7, 4], [8, 4, 11, 4]], "en équerre ; on saute par-dessus, on s'abrite derrière"),
        ("tonnelets de cidre et de bière", [[9, 2, 10, 2]], ""),
        ("longue table et ses bancs", [[6, 6, 9, 7]], "garnie de branches de sapin et de rubans rouges pour la fête ; on monte dessus"),
        ("tables rondes et tabourets", [[4, 9, 5, 10], [9, 9, 10, 10]], ""),
        ("paillasses des muletiers", [[3, 10, 3, 11], [4, 11, 6, 11], [9, 11, 11, 11], [11, 9, 11, 10]], "de la paille et des couvertures de laine : les muletiers dorment ici, près du feu, pour un sou la nuit"),
        ("meules de fromage et tonneaux de la cuisine", [[13, 2, 18, 2]], "les tommes des Bergeries hautes, les tonneaux de lait caillé"),
        ("buffet de la cuisine", [[13, 3, 13, 5]], ""),
        ("âtre de la cuisine", [[19, 1, 22, 1], [20, 2, 22, 2], [20, 3, 22, 3]], "un feu sous une hotte de pierre en biais"),
        ("table de la cuisine", [[16, 4, 18, 4]], ""),
        ("marmite et râtelier aux louches", [[21, 4, 22, 5]], ""),
        ("étagère basse entre la cuisine et le couloir", [[13, 6, 21, 6]], "à hauteur de hanche : on l'enjambe (terrain difficile) ; c'est par là qu'on passe les plats"),
        ("caisse de la chambre rouge", [[13, 9, 13, 9]], ""),
        ("lits des alcôves", [[13, 10, 14, 12], [17, 10, 17, 12], [19, 10, 21, 12]], "le grand lit rouge, le lit bleu et deux lits côte à côte : on y dort pour le repos long"),
        ("coffre de la chambre rouge", [[15, 12, 15, 12]], ""),
        ("petit buffet de l'alcôve du fond", [[21, 9, 21, 9]], ""),
        ("cloisons de planches des alcôves", [[16, 9, 16, 12], [18, 9, 18, 12]], "des planches épaisses ; une poutre court au-dessus de l'entrée des alcôves, sans porte"),
        walls(_g, "murs de pierre grise", "de la pierre grise et du mortier, une cloison de planches entre la salle et la cuisine ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "porte de l'auberge", "en": "the inn door", "cases": [[7, 13], [8, 13]], "vers": "haut_corn", "dedans": [7, 12]}])
THINGS["auberge_du_corn"] = [
    thing("porte de l'auberge", "porte", (7, 13), etat="ouverte", taille=(2, 1), note="une porte de mélèze ; Youenn la ferme à la barre quand tout le monde dort"),
    thing("feu de la cheminée", "feu", (3, 6), peint=True, note="un feu de mélèze : il éclaire toute la salle"),
    thing("feu de l'âtre", "feu", (20, 3), peint=True, note="la soupe d'orge du soir y mijote"),
    thing("lit rouge", "lit", (13, 10), taille=(2, 3), peint=True, note="le meilleur lit de l'auberge : deux pièces d'argent la nuit"),
    thing("lit bleu", "lit", (17, 10), taille=(1, 3), peint=True),
    thing("lit vert", "lit", (19, 10), taille=(1, 3), peint=True),
    thing("lit du fond", "lit", (20, 10), taille=(2, 3), peint=True),
    thing("coffre de la chambre rouge", "coffre", (15, 12), peint=True, note="vide, la clé sur la serrure : pour les affaires du voyageur"),
    thing("longue table", "table", (6, 6), taille=(4, 2), peint=True),
    thing("table ronde de l'ouest", "table ronde", (4, 9), taille=(2, 2), peint=True),
    thing("table ronde de l'est", "table ronde", (9, 9), taille=(2, 2), peint=True),
    thing("paillasses des muletiers", "paillasse", (4, 11), taille=(3, 1), peint=True, note="trois muletiers y ronflent ; l'un d'eux dort sur sa bourse"),
    thing("paillasses du coin", "paillasse", (9, 11), taille=(3, 1), peint=True),
    thing("tonnelets du comptoir", "tonneau", (9, 2), taille=(2, 1), peint=True, note="cidre de pomme sauvage et bière noire du col"),
    thing("meules de fromage", "étagères", (15, 2), taille=(3, 1), peint=True, note="des tommes des Bergeries hautes : Youenn en vend une pour cinq pièces d'argent"),
    thing("table de la cuisine", "table", (16, 4), taille=(3, 1), peint=True),
    thing("caisse de la recette", "coffre", (8, 2), etat="verrouillé", note="sous le comptoir : la recette de la veille de fête, une quarantaine de pièces d'argent ; Youenn a la clé à son cou"),
]
DOORS.append({"dehors": "haut_corn", "decor": "auberge du Corn", "nom": "porte de l'auberge du Corn", "en": "the Horn Inn's door", "cases": [[17, 9]],
              "dehors_arrivee": [16, 10], "sol_cases": [[15, 10]], "sol_arrivee": [13, 11], "vers": "auberge_du_corn", "sortie": "porte de l'auberge",
              "dans": "l'auberge du Corn"})
EN["L'auberge du Corn"] = "The Horn Inn"

# ---- La chapelle de Haut-Corn ----
_g = ["########################",
      "########################",
      "#oo.##....oooo....##.o.#",
      "#ooo##............##.o.#",
      "#...................o..#",
      "#oo.##............##...#",
      "#oo.##ooooo..ooooo######",
      "##oo##ooooo..ooooo##ooo#",
      "##oo##............##ooo#",
      "##oo##ooooo..ooooo.....#",
      "##..##..........o.##.o.#",
      "##oo##..........o.##...#",
      "##########....##########",
      ".........o....o.........",
      ".........o....o.........",
      "........................"]
L["chapelle_de_haut_corn"].update(sombre=True, arrivee="allée centrale", grid=_g,
    zones={"porche de la chapelle": [12, 14], "porte de la chapelle": [11, 12], "allée centrale": [11, 10], "chœur": [8, 3], "devant l'autel": [12, 3],
           "bénitier": [17, 10], "sacristie": [3, 4], "pied du clocheton": [20, 3], "réserve à bois": [20, 9], "neige devant la chapelle": [4, 14]},
    description="La chapelle de Haut-Corn, vue de haut sans son toit, la nuit, à la lueur des cierges : la petite chapelle de granit du père "
                "Tudal. Au sud, la neige et le porche dallé entre ses deux bancs, la grande porte ouverte ; dedans, la nef dallée de gris, trois "
                "rangs de bancs de chaque côté de l'allée, le bénitier rond près de la porte ; au nord, le chœur d'une marche plus haut et l'autel "
                "sous sa nappe blanche, couvert de cierges. À l'ouest, derrière une porte, la sacristie : deux armoires, la boîte aux cierges, "
                "le lit étroit du père Tudal, le coffre aux ornements. À l'est, deux portes : au nord le pied du clocheton, une échelle qui monte "
                "au clocheton vide (il n'a jamais eu de cloche) et une corde enroulée ; au sud la réserve à bois, les bûches empilées, le billot. "
                "Ici répète le chœur de la chapelle.",
    decor=[
        ("autel de pierre, nappe blanche et cierges", [[10, 2, 13, 2]], "sur la marche du chœur ; le père Tudal y laisse un psautier ouvert"),
        ("bancs de la nef", [[6, 6, 10, 7], [13, 6, 17, 7], [6, 9, 10, 9], [13, 9, 17, 9]], "on monte dessus, on se cache derrière (abri partiel)"),
        ("bénitier de pierre", [[16, 10, 16, 11]], "une vasque ronde, l'eau gelée en surface"),
        ("armoires de la sacristie", [[1, 2, 2, 3], [1, 5, 2, 6]], "des aubes, des nappes, des cierges de rechange"),
        ("boîte aux cierges", [[3, 3, 3, 3]], ""),
        ("lit du père Tudal", [[2, 7, 3, 9]], "étroit, une couverture brune"),
        ("coffre aux ornements", [[2, 11, 3, 11]], ""),
        ("échelle du clocheton", [[21, 2, 21, 3], [20, 4, 20, 4]], "elle monte au clocheton vide ; de là-haut on voit toute la place et le chemin du col"),
        ("bois de chauffage empilé", [[20, 7, 22, 8]], "on se cache derrière"),
        ("billot et sa hache", [[21, 10, 21, 10]], ""),
        ("bancs du porche", [[9, 13, 9, 14], [14, 13, 14, 14]], ""),
        walls(_g, "murs de granit", "du granit gris, épais ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "porte de la chapelle", "en": "the chapel door", "cases": [[11, 12], [12, 12]], "vers": "haut_corn", "dedans": [12, 11]}])
THINGS["chapelle_de_haut_corn"] = [
    thing("grande porte de la chapelle", "porte", (10, 12), etat="ouverte", taille=(4, 1), note="deux battants de chêne, toujours ouverts : le père Tudal dit qu'une chapelle fermée est une chapelle morte"),
    thing("autel", "autel", (10, 2), taille=(3, 1), peint=True),
    thing("cierges de l'autel", "lanterne", (13, 2), peint=True, note="une vingtaine de cierges : ils éclairent toute la nef"),
    thing("bancs de l'ouest, devant", "banc", (6, 6), taille=(5, 1), peint=True),
    thing("bancs de l'est, devant", "banc", (13, 6), taille=(5, 1), peint=True),
    thing("bancs de l'ouest, milieu", "banc", (6, 7), taille=(5, 1), peint=True),
    thing("bancs de l'est, milieu", "banc", (13, 7), taille=(5, 1), peint=True),
    thing("bancs de l'ouest, au fond", "banc", (6, 9), taille=(5, 1), peint=True),
    thing("bancs de l'est, au fond", "banc", (13, 9), taille=(5, 1), peint=True),
    thing("bénitier", "bassin", (16, 10), taille=(1, 2), peint=True),
    thing("lit du père Tudal", "lit", (2, 7), taille=(2, 3), peint=True),
    thing("coffre aux ornements", "coffre", (2, 11), taille=(2, 1), peint=True, note="une chasuble brodée de moutons, le calice d'étain, le registre des baptêmes du village"),
    thing("porte de la sacristie", "porte", (4, 4), etat="ouverte"),
    thing("porte du clocheton", "porte", (18, 4), etat="ouverte"),
    thing("porte de la réserve à bois", "porte", (18, 9)),
    thing("échelle du clocheton", "echelle", (21, 2), taille=(1, 2), peint=True, note="elle monte au clocheton vide"),
    thing("corde enroulée", "corde", (20, 5), peint=True, note="une bonne corde de chanvre de quinze mètres"),
    thing("bois de chauffage", "tas de bois", (20, 7), taille=(3, 2), peint=True),
]
DOORS.append({"dehors": "haut_corn", "decor": "chapelle de pierre, porche ouvert, clocheton vide", "nom": "porte de la chapelle", "en": "the chapel door",
              "cases": [[11, 4], [12, 4]], "dehors_arrivee": [12, 5], "sol_cases": [[18, 1]], "sol_arrivee": [17, 2], "vers": "chapelle_de_haut_corn",
              "sortie": "porte de la chapelle", "dans": "la chapelle"})
EN["La chapelle de Haut-Corn"] = "The Chapel of High Horn"

# ---- Les maisons de Haut-Corn: Mamm Goz, la maison commune, la cabane du sonneur ----
_g = ["########################",
      "########################",
      "#.o..oo##..###...#######",
      "#....oo##...oo...#######",
      "#......##.oooooo.#######",
      "##o...o##.oooooo.##oooo#",
      "##o...o##.oooooo.##....#",
      "##o..oo##o.......##.o..#",
      "#......##o.....oo##...o#",
      "#ooo.oo##oo....oo##...o#",
      "#ooo.oo##o....o..##o..o#",
      "#ooo..o##........##....#",
      "###..#######..######..##",
      "........................",
      "........................",
      "........................"]
L["maisons_de_haut_corn"].update(sombre=True, arrivee="devant les maisons", grid=_g,
    zones={"devant les maisons": [12, 14], "seuil de Mamm Goz": [3, 13], "chez Mamm Goz": [4, 8], "âtre de Mamm Goz": [3, 6],
           "seuil de la maison commune": [12, 13], "maison commune": [12, 8], "coin du Chantre": [14, 9],
           "seuil de la cabane": [20, 13], "cabane du sonneur": [20, 9]},
    description="Les maisons de Haut-Corn, vues de haut, toits ôtés, la nuit : trois maisons de pierre côte à côte, de la neige et des rochers "
                "autour, et devant, au sud, une bande de neige battue. À l'ouest, la maison de Mamm Goz, la plus vieille bergère du pays : un "
                "sol de terre battue, l'âtre et son feu dans le mur de l'ouest, le lit clos à la couverture rouge dans l'angle du nord-est, une "
                "petite table et deux tabourets, le rouet et les paniers de laine brute. Au milieu, la maison commune, la plus grande : un "
                "plancher, l'âtre au nord, la longue table du conseil et ses deux bancs ; c'est là que loge le Chantre, Maître Hoël : son lit "
                "étroit à la couverture violette et sa malle dans l'angle du sud-est, son pupitre de musique, et l'étagère des recueils de "
                "chants des trois chœurs le long du mur de l'ouest. À l'est, la cabane du sonneur, la plus petite : le long berceau de bois "
                "vide où reposait le grand cor (on l'a monté au col pour la fête), un brasero, une couchette, une corde. Chaque maison a sa "
                "porte au sud, sur la neige.",
    decor=[
        ("âtre de Mamm Goz", [[1, 5, 2, 7]], "un feu de tourbe et de mélèze ; une marmite de lait chaud"),
        ("pot à sel", [[2, 2, 2, 2]], ""),
        ("lit clos de Mamm Goz", [[5, 2, 6, 3]], "une boîte de bois fermée de volets, une couverture rouge"),
        ("table et tabourets de Mamm Goz", [[6, 5, 6, 7], [5, 7, 5, 7]], ""),
        ("paniers de laine brute", [[1, 9, 3, 11]], "on se cache derrière ; la laine amortit une chute"),
        ("rouet et laine filée", [[5, 9, 6, 10], [6, 11, 6, 11]], "Mamm Goz y file en fredonnant l'air sans paroles"),
        ("âtre de la maison commune", [[11, 2, 13, 2], [12, 3, 13, 3]], "un bon feu ; on s'y réunit les soirs de conseil"),
        ("table du conseil et ses bancs", [[10, 4, 15, 6]], "on monte dessus"),
        ("étagère des recueils de chants", [[9, 7, 9, 10]], "les cantiques des trois chœurs, copiés de la main du Chantre, chacun sur son air"),
        ("pupitre de musique", [[10, 9, 10, 9]], ""),
        ("lit du Chantre", [[15, 8, 16, 9]], "une couverture violette, bien tirée"),
        ("malle du Chantre", [[14, 10, 14, 10]], ""),
        ("berceau du grand cor, vide", [[19, 5, 22, 5]], "un long berceau de bois : le cor des bergers n'y est plus, on l'a monté au col « pour la fête »"),
        ("brasero du sonneur", [[20, 7, 20, 7]], ""),
        ("couchette du sonneur", [[22, 8, 22, 10]], ""),
        ("rouleau de corde", [[19, 10, 19, 10]], ""),
        walls(_g, "murs de pierre, neige et rochers", "de la pierre grise sous la neige ; autour et entre les maisons, des rochers enneigés où l'on ne passe pas"),
    ],
    sorties=[{"nom": "porte de Mamm Goz", "en": "Mamm Goz's door", "cases": [[3, 12], [4, 12]], "vers": "haut_corn", "dedans": [4, 11]},
             {"nom": "porte de la maison commune", "en": "the common house door", "cases": [[12, 12], [13, 12]], "vers": "haut_corn", "dedans": [12, 11]},
             {"nom": "porte de la cabane du sonneur", "en": "the horn-blower's door", "cases": [[20, 12], [21, 12]], "vers": "haut_corn", "dedans": [20, 11]}])
THINGS["maisons_de_haut_corn"] = [
    thing("feu de Mamm Goz", "feu", (2, 6), peint=True),
    thing("lit clos de Mamm Goz", "lit", (5, 2), taille=(2, 2), peint=True, note="sous le matelas de paille, rien : la corde à nœuds, Mamm Goz la porte à sa ceinture"),
    thing("table de Mamm Goz", "table", (6, 5), taille=(1, 3), peint=True),
    thing("paniers de laine", "caisse", (1, 9), taille=(3, 3), peint=True),
    thing("feu de la maison commune", "feu", (12, 3), taille=(2, 1), peint=True),
    thing("table du conseil", "table", (10, 4), taille=(6, 3), peint=True),
    thing("recueils de chants", "étagères", (9, 7), taille=(1, 4), peint=True,
          note="chaque chœur a son cantique, sur son air ; qui pose deux recueils côte à côte voit que les vers riment d'un cantique à l'autre (Investigation difficulté 13)"),
    thing("lit du Chantre", "lit", (15, 8), taille=(2, 2), peint=True),
    thing("malle du Chantre", "coffre", (14, 10), etat="verrouillé", peint=True,
          note="des habits de voyage, un diapason d'argent, une bourse de vingt pièces d'or : le mécène paie bien ; ses papiers, Hoël les garde dans son étui"),
    thing("brasero du sonneur", "brasier", (20, 7), peint=True),
    thing("couchette du sonneur", "couchage", (22, 8)),
    thing("rouleau de corde", "corde", (19, 10), peint=True),
]
for _n, _c, _a, _s, _sa, _d, _dans in (("maison de Mamm Goz", [4, 8], [5, 9], [9, 3], [9, 4], "porte de Mamm Goz", "la maison de Mamm Goz"),
                                       ("maison commune, toit d'ardoise", [9, 4], [9, 5], [16, 0], [15, 1], "porte de la maison commune", "la maison commune"),
                                       ("cabane du sonneur de cor", [7, 4], [7, 5], [14, 0], [14, 1], "porte de la cabane du sonneur", "la cabane du sonneur")):
    DOORS.append({"dehors": "haut_corn", "decor": _n, "nom": _d, "en": next(s["en"] for s in L["maisons_de_haut_corn"]["sorties"] if s["nom"] == _d),
                  "cases": [_c], "dehors_arrivee": _a, "sol_cases": [_s], "sol_arrivee": _sa, "vers": "maisons_de_haut_corn", "sortie": _d, "dans": _dans})
EN["Les maisons de Haut-Corn"] = "The Houses of High Horn"

# ---- L'auberge du Passe-Partout (Clavière) ----
_g = ["########################",
      "#.oooo#ooo.o#oo..o#oooo#",
      "#.oo..#oo..o#o...o#oooo#",
      "#.oo..#oo..o#o...o#oooo#",
      "#.....#.....#.....#..oo#",
      "###.#####.####.#####.###",
      "#o.oo..oo......#.oo....#",
      "#..oo..oo...o.o#......o#",
      "##o.........o.o...ooo.o#",
      "##o...ooooo.o.o#..ooo..#",
      "##ooo..oo...o.o#o......#",
      "#..oo..oo...o.o#o....o##",
      "#...........o.o#o....o##",
      "###########..###########",
      "..oo............ooo..o..",
      "........................"]
L["auberge_de_claviere"].update(sombre=True, arrivee="porte de l'auberge", grid=_g,
    zones={"porte de l'auberge": [11, 12], "cour de l'auberge": [11, 14], "salle commune": [5, 8], "cheminée": [3, 9], "derrière le comptoir": [13, 9],
           "tableau des clés": [13, 11], "chambre rouge": [4, 3], "chambre bleue": [9, 3], "chambre verte": [15, 3], "réserve": [20, 4], "cuisine": [18, 10]},
    description="L'auberge du Passe-Partout, à Clavière, vue de haut sans son toit, la nuit, à la lueur des lampes : l'auberge de la cour des "
                "ruelles. Au sud, la cour pavée et mouillée, ses tonneaux et son banc, et la grande porte de chêne. Dedans, la salle commune, un "
                "plancher de chêne sombre, la cheminée de pierre dans le mur de l'ouest, quatre tables rondes et une longue table, et à l'est un "
                "long comptoir de chêne ; derrière lui, au mur, le tableau des clés, une centaine de grosses clés de fer et de laiton : une par "
                "chambre, et toutes les autres, que les clients de passage ont laissées en gage depuis cent ans. Au nord, trois chambres qui "
                "ouvrent sur la salle : la chambre rouge (un lit, un coffre), la chambre bleue (un lit bleu, un lit vert, un coffre), la chambre "
                "verte (deux lits verts, un coffre) ; au nord-est, la réserve, ses caisses et ses tonneaux, qui ouvre sur la cuisine. À l'est, la "
                "cuisine au sol de brique rouge, son âtre dans l'angle du sud-est, sa table, ses casseroles de cuivre. L'aubergiste est "
                "maîtresse Ysolde Taquet, qui ferme chaque chambre à double tour et ne rend la clé qu'au départ.",
    decor=[
        ("cheminée de la salle", [[1, 8, 2, 10]], "un feu de bois ; le manteau de pierre porte une serrure sculptée"),
        ("tables rondes et tabourets", [[3, 6, 4, 7], [7, 6, 8, 7], [3, 10, 4, 11], [7, 10, 8, 11]], "on monte dessus, on les renverse pour s'abriter"),
        ("longue table", [[6, 9, 10, 9]], ""),
        ("tonneau de la salle", [[1, 6, 1, 6]], ""),
        ("comptoir de chêne", [[12, 7, 12, 12]], "long ; on saute par-dessus, on s'abrite derrière"),
        ("tableau des clés", [[14, 7, 14, 12]], "une centaine de clés pendues au mur ; celle de chaque chambre a un ruban de sa couleur"),
        ("lits des chambres", [[2, 1, 3, 3], [7, 1, 8, 3], [11, 1, 11, 3], [13, 1, 13, 3], [17, 1, 17, 3]], "on y dort pour le repos long"),
        ("coffres des chambres", [[4, 1, 5, 1], [9, 1, 9, 1], [14, 1, 14, 1]], "chacun a sa serrure, et sa clé au tableau"),
        ("caisses et tonneaux de la réserve", [[19, 1, 22, 3], [21, 4, 22, 4]], "du vin de la Sauvelle, de l'huile, des chandelles"),
        ("étagère aux casseroles de cuivre", [[17, 6, 18, 6]], ""),
        ("table de la cuisine", [[18, 8, 20, 9]], ""),
        ("étagères de la cuisine", [[22, 7, 22, 8], [16, 10, 16, 12]], ""),
        ("âtre de la cuisine", [[21, 11, 22, 12]], "un feu bas sous une hotte de pierre"),
        ("tonneaux et banc de la cour", [[2, 14, 3, 14], [16, 14, 18, 14], [21, 14, 21, 14]], "abri bas"),
        walls(_g, "murs de pierre de Clavière", "de la pierre grise de Clavière, épaisse ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "porte de l'auberge", "en": "the inn door", "cases": [[11, 13], [12, 13]], "vers": "rues_de_claviere", "dedans": [11, 12]}])
THINGS["auberge_de_claviere"] = [
    thing("porte de l'auberge", "porte", (11, 13), etat="ouverte", taille=(2, 1), note="une double porte de chêne : Ysolde la ferme à minuit ; après, on frappe et elle vient ouvrir en grognant"),
    thing("feu de la cheminée", "feu", (2, 9), taille=(1, 2), peint=True),
    thing("feu de l'âtre", "feu", (21, 11), taille=(1, 2), peint=True),
    thing("lit de la chambre rouge", "lit", (2, 1), taille=(2, 3), peint=True, note="une pièce d'argent la nuit, la clé au ruban rouge"),
    thing("lit bleu", "lit", (7, 1), taille=(2, 3), peint=True),
    thing("lit vert de la chambre bleue", "lit", (11, 1), taille=(1, 3), peint=True),
    thing("premier lit de la chambre verte", "lit", (13, 1), taille=(1, 3), peint=True),
    thing("second lit de la chambre verte", "lit", (17, 1), taille=(1, 3), peint=True),
    thing("coffre de la chambre rouge", "coffre", (4, 1), taille=(2, 1), etat="verrouillé", peint=True, note="sa clé pend au tableau, avec un ruban rouge"),
    thing("coffre de la chambre bleue", "coffre", (9, 1), etat="verrouillé", peint=True),
    thing("coffre de la chambre verte", "coffre", (14, 1), etat="verrouillé", peint=True),
    thing("tableau des clés", "étagères", (14, 7), taille=(1, 6), peint=True,
          note="une centaine de clés : celles des chambres, et les gages des clients qui ne sont jamais revenus ; Ysolde jure qu'une d'elles ouvre une porte de la Maison des Clés"),
    thing("comptoir", "table", (12, 7), taille=(1, 6), peint=True),
    thing("longue table", "table", (6, 9), taille=(5, 1), peint=True),
    thing("table ronde du nord-ouest", "table ronde", (3, 6), taille=(2, 2), peint=True),
    thing("table ronde du nord", "table ronde", (7, 6), taille=(2, 2), peint=True),
    thing("table ronde du sud-ouest", "table ronde", (3, 10), taille=(2, 2), peint=True),
    thing("table ronde du sud", "table ronde", (7, 10), taille=(2, 2), peint=True),
    thing("tonneaux de la réserve", "tonneau", (21, 1), taille=(2, 2), peint=True),
    thing("table de la cuisine", "table", (18, 8), taille=(3, 2), peint=True),
    thing("caisse de la recette", "coffre", (13, 8), etat="verrouillé", note="sous le comptoir : une soixantaine de pièces d'argent et trois pièces d'or ; une serrure de la Maison des Clés, à aiguille (Ysolde a la clé)"),
]
DOORS.append({"dehors": "rues_de_claviere", "decor": "façade de l'auberge, sa double porte de chêne et ses deux fenêtres allumées", "nom": "porte du Passe-Partout",
              "en": "the Master Key's door", "cases": [[11, 8], [12, 8]], "dehors_arrivee": [11, 9], "vers": "auberge_de_claviere", "sortie": "porte de l'auberge",
              "dans": "l'auberge du Passe-Partout"})
EN["L'auberge du Passe-Partout"] = "The Master Key Inn"

# ---- L'Ancre et la Lampe (Port-Lumineux) ----
_g = ["########################",
      "#...oooo.oooo.#ooo.o#o##",
      "#...oooo...oo...ooo...o#",
      "#..........oo.#.......o#",
      "#..oo..oo..oo.#..#######",
      "##.oo..oo..oo.#.#ooo.oo#",
      "##o..oo....oo.#.......o#",
      "##o..oo....ooo#.########",
      "##..............#o...oo#",
      "#..oo..oo.....#.......o#",
      "#..oo..oo....o#.########",
      "#oo.......oo.o#......oo#",
      "#oo....oo.oo.o#.#.oo.oo#",
      "####..#########.########",
      "........................",
      "........................"]
L["auberge_de_port_lumineux"].update(sombre=True, arrivee="porte de l'auberge", grid=_g,
    zones={"porte de l'auberge": [4, 12], "quai": [6, 14], "salle commune": [6, 9], "cheminée": [3, 7], "derrière le comptoir": [13, 3], "ancre": [5, 3],
           "cuisine": [17, 3], "couloir des chambres": [15, 8], "première chambre": [19, 6], "deuxième chambre": [19, 9], "troisième chambre": [19, 11],
           "porte du couloir, sur le quai": [15, 12]},
    description="L'Ancre et la Lampe, l'auberge du port de Port-Lumineux, vue de haut sans son toit, la nuit, à la lueur de vingt lampes à huile "
                "de laiton : de grosses dalles grises, des murs de granit. Au sud, les dalles mouillées du quai et deux portes : celle de la salle "
                "à l'ouest, celle du couloir à l'est. Dans la grande salle, la cheminée dans le mur de l'ouest, cinq tables rondes, chacune sa "
                "lampe, un comptoir de bois de navire goudronné le long de l'est, et contre le mur du nord une vieille ancre rouillée couchée entre "
                "des filets et des flotteurs de verre vert : l'ancre du premier navire de la patronne. Au nord-est, la cuisine, son âtre, ses "
                "poissons sur la table, sa marmite. À l'est, un couloir de planches et trois chambres l'une sous l'autre, chacune son lit à "
                "couverture bleue et son coffre de marin, deux lits dans la dernière. La patronne est dame Armelle, veuve d'un capitaine, qui "
                "connaît tous les bateaux du port et tous ceux qui ne paient pas la taxe de l'huile.",
    decor=[
        ("ancre rouillée, filets et flotteurs", [[4, 1, 7, 2], [9, 1, 10, 1]], "l'ancre est trop lourde pour quatre hommes ; elle fait un abri bas"),
        ("cheminée de la salle", [[1, 5, 1, 8], [2, 6, 2, 7]], "un feu de bois flotté qui brûle bleu par moments"),
        ("comptoir de bois de navire", [[11, 1, 12, 7], [13, 7, 13, 7]], "goudronné, épais ; on saute par-dessus, on s'abrite derrière"),
        ("tables rondes et leurs lampes", [[3, 4, 4, 5], [7, 4, 8, 5], [5, 6, 6, 7], [3, 9, 4, 10], [7, 9, 8, 10], [10, 11, 11, 12]], "on monte dessus, on les renverse pour s'abriter"),
        ("bancs de la salle", [[7, 12, 8, 12], [13, 10, 13, 12]], ""),
        ("tonneau et flotteurs", [[1, 11, 2, 12]], ""),
        ("table aux poissons et étal de la cuisine", [[15, 1, 17, 1], [16, 2, 18, 2]], "les sardines, les maquereaux et un congre du jour"),
        ("marmite et âtre de la cuisine", [[19, 1, 19, 1], [20, 1, 22, 1], [22, 2, 22, 3]], "une soupe de poisson qui sent jusqu'au quai"),
        ("coffres de marin", [[17, 5, 19, 5], [17, 8, 17, 8], [18, 12, 19, 12]], ""),
        ("lits des chambres", [[21, 5, 22, 5], [21, 8, 22, 8], [21, 11, 22, 12]], "des couvertures bleues : on y dort pour le repos long"),
        ("tables de chevet", [[22, 6, 22, 6], [22, 9, 22, 9]], ""),
        walls(_g, "murs de granit", "du granit gris et des cloisons de pierre ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "porte de l'auberge", "en": "the inn door", "cases": [[4, 13], [5, 13]], "vers": "quai_des_fanaux", "dedans": [4, 12]}])
THINGS["auberge_de_port_lumineux"] = [
    thing("porte de l'auberge", "porte", (4, 13), etat="ouverte", taille=(2, 1), note="ouverte jusqu'au dernier client"),
    thing("porte du couloir", "porte", (15, 13), note="donne sur le quai ; Armelle la barre la nuit"),
    thing("feu de la cheminée", "feu", (2, 6), taille=(1, 2), peint=True),
    thing("feu de l'âtre", "feu", (21, 1), peint=True),
    thing("lampe du comptoir", "lanterne", (13, 1), peint=True, note="une lampe de laiton ; toutes les tables ont la leur"),
    thing("lit de la première chambre", "lit", (21, 5), taille=(2, 1), peint=True, note="deux pièces d'argent la nuit, la vue sur le Fanal-Roi"),
    thing("lit de la deuxième chambre", "lit", (21, 8), taille=(2, 1), peint=True),
    thing("premier lit de la troisième chambre", "lit", (21, 11), taille=(2, 1), peint=True),
    thing("second lit de la troisième chambre", "lit", (21, 12), taille=(2, 1), peint=True),
    thing("coffre de marin de la première chambre", "coffre", (18, 5), taille=(2, 1), peint=True),
    thing("coffre de marin de la deuxième chambre", "coffre", (17, 8), peint=True),
    thing("coffre de marin de la troisième chambre", "coffre", (18, 12), taille=(2, 1), peint=True),
    thing("comptoir", "table", (11, 1), taille=(2, 7), peint=True),
    thing("ancre rouillée", "rocher", (4, 1), taille=(4, 2), peint=True, note="l'ancre du « Cormoran », le navire du défunt capitaine ; Armelle y accroche ses clés"),
    thing("table ronde du nord-ouest", "table ronde", (3, 4), taille=(2, 2), peint=True),
    thing("table ronde du nord", "table ronde", (7, 4), taille=(2, 2), peint=True),
    thing("table ronde du milieu", "table ronde", (5, 6), taille=(2, 2), peint=True),
    thing("table ronde du sud-ouest", "table ronde", (3, 9), taille=(2, 2), peint=True),
    thing("table ronde du sud", "table ronde", (7, 9), taille=(2, 2), peint=True),
    thing("table ronde de la porte", "table ronde", (10, 11), taille=(2, 2), peint=True),
    thing("tonneau de la salle", "tonneau", (1, 11), taille=(1, 2), peint=True),
    thing("caisse de la recette", "coffre", (13, 2), etat="verrouillé", note="sous le comptoir : quatre-vingts pièces d'argent, et un carnet où Armelle note qui décharge de l'huile après minuit"),
]
DOORS.append({"dehors": "quai_des_fanaux", "decor": None, "nom": "porte de l'Ancre et la Lampe", "en": "the Anchor and Lamp's door", "cases": [[19, 4]],
              "dehors_arrivee": [19, 5], "vers": "auberge_de_port_lumineux", "sortie": "porte de l'auberge", "dans": "l'Ancre et la Lampe"})
EN["L'Ancre et la Lampe"] = "The Anchor and Lamp"

# ---- Le Héron Salé (Sel-Gris), painted twice: the first painting had no doorway to the side rooms ----
_g = ["########################",
      "#ooooo#ooooooooo.#..oo.#",
      "#ooo..#ooooooooo.#..oo.#",
      "#.o...#.ooooooo.......o#",
      "#.o~~.#.oo.......#######",
      "#ooooo#o...oo....#..oo.#",
      "#ooooo#o...oo.......oo.#",
      "#ooo..#..........#....o#",
      "#ooo.............#######",
      "#.o...#.oo...oo..#..oo.#",
      "#ooooo#.oo...oo.......o#",
      "#ooooo#o........o#o.oo.#",
      "###########..###########",
      "~......................~",
      "~~~~~~~~~~~..~~~~~~~~~~~",
      "~~~~~~~~~~~..~~~~~~~~~~~"]
L["auberge_de_sel_gris"].update(sombre=True, arrivee="porte de l'auberge", grid=_g,
    zones={"porte de l'auberge": [11, 11], "ponton": [12, 13], "passerelle": [11, 15], "salle commune": [10, 8], "foyer": [10, 5], "comptoir": [12, 4],
           "cuisine": [4, 3], "trappe à pêche": [5, 4], "réserve à sel": [4, 8], "première chambre": [19, 2], "deuxième chambre": [19, 6],
           "troisième chambre": [19, 10]},
    description="Le Héron Salé, l'auberge sur pilotis de Sel-Gris, vue de haut sans son toit, la nuit, à la lueur des lanternes : des murs de "
                "rondins gris, des planchers de planches grises qui craquent. Au sud, un large ponton de planches au-dessus de l'eau noire des "
                "marais, et une passerelle étroite qui descend vers la foire. Dedans, la salle commune : au milieu un foyer carré de pierres "
                "plates, le long du nord un comptoir de vieilles barriques et de planches, des tonneaux, des anguilles et des herbes séchées "
                "pendues à une poutre, deux tables à bancs, un séchoir à poissons contre le mur de l'ouest. À l'ouest, la réserve à sel, des sacs "
                "blancs et des barriques de saumure, qui ouvre sur la salle ; derrière un madrier bas, au nord-ouest, la cuisine, son four de "
                "terre, ses poissons vidés, et une trappe ouverte dans le plancher sur l'eau noire, où l'on pêche l'anguille sans sortir. À l'est, "
                "trois chambres l'une sous l'autre, chacune son lit à couverture grise, deux lits dans la dernière. La patronne est la vieille "
                "Margot Lessel, ancienne saunière, qui sale tout, même la soupe.",
    decor=[
        ("four de terre et table aux poissons", [[1, 1, 5, 1], [1, 2, 3, 2]], "un four de terre crue, son feu ; la table des poissons vidés"),
        ("planche à anguilles", [[2, 3, 2, 4]], ""),
        ("trappe à pêche, ouverte sur l'eau", [[3, 4, 4, 4]], "un trou carré dans le plancher : dessous, l'eau noire, deux mètres plus bas ; qui y tombe nage"),
        ("madrier bas entre la cuisine et la réserve", [[1, 5, 5, 5]], "un gros rondin couché, à hauteur de genou : on l'enjambe (terrain difficile)"),
        ("sacs de sel et barriques de saumure", [[1, 6, 5, 6], [1, 7, 3, 8], [2, 9, 2, 9], [1, 10, 5, 11]], "on se cache derrière ; une barrique de saumure renversée rend le plancher glissant"),
        ("barriques et étagères du nord", [[7, 1, 15, 2]], "des barriques de sel fin et de bière d'orge, des herbes, des anguilles fumées pendues"),
        ("comptoir de barriques et de planches", [[8, 3, 14, 3], [8, 4, 9, 4]], "on saute par-dessus"),
        ("séchoir à poissons", [[7, 5, 7, 6]], ""),
        ("foyer carré de pierres plates", [[11, 5, 12, 6]], "un feu de tourbe au milieu de la salle"),
        ("tables à bancs", [[8, 9, 9, 10], [13, 9, 14, 10]], "on monte dessus"),
        ("pot et tonnelet", [[7, 11, 7, 11], [16, 11, 16, 11]], ""),
        ("lits des chambres", [[20, 1, 21, 2], [20, 5, 21, 6], [20, 9, 21, 9], [20, 11, 21, 11]], "des couvertures grises de laine : on y dort pour le repos long"),
        ("tables de chevet et caisse", [[22, 3, 22, 3], [22, 7, 22, 7], [22, 10, 22, 10], [18, 11, 18, 11]], ""),
        ("eau noire des marais", [[0, 13, 0, 15], [23, 13, 23, 15], [1, 14, 10, 15], [13, 14, 22, 15]], "deux mètres de fond, de la vase : on y nage ; remonter sur le ponton demande Athlétisme difficulté 10"),
        walls(_g, "murs de rondins", "des rondins gris, épais ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "porte de l'auberge", "en": "the inn door", "cases": [[11, 12], [12, 12]], "vers": "foire_aux_sels", "dedans": [11, 11]}])
THINGS["auberge_de_sel_gris"] = [
    thing("porte de l'auberge", "porte", (11, 12), etat="ouverte", taille=(2, 1)),
    thing("feu du foyer", "feu", (11, 5), taille=(2, 2), peint=True),
    thing("feu du four de terre", "feu", (2, 1), peint=True),
    thing("trappe à pêche", "trappe", (3, 4), etat="ouverte", taille=(2, 1), note="on y pêche l'anguille ; un homme mince s'y glisse, et nage jusqu'aux pilotis"),
    thing("lanterne du comptoir", "lanterne", (16, 1), peint=True),
    thing("lit de la première chambre", "lit", (20, 1), taille=(2, 2), peint=True, note="une pièce d'argent la nuit ; les draps sentent le sel"),
    thing("lit de la deuxième chambre", "lit", (20, 5), taille=(2, 2), peint=True),
    thing("premier lit de la troisième chambre", "lit", (20, 9), taille=(2, 1), peint=True),
    thing("second lit de la troisième chambre", "lit", (20, 11), taille=(2, 1), peint=True),
    thing("comptoir de barriques", "table", (8, 3), taille=(7, 1), peint=True),
    thing("table à bancs de l'ouest", "table", (8, 9), taille=(2, 2), peint=True),
    thing("table à bancs de l'est", "table", (13, 9), taille=(2, 2), peint=True),
    thing("sacs de sel", "sac", (1, 7), taille=(3, 2), peint=True, note="du sel gris des marais, cinquante livres le sac"),
    thing("barriques de saumure", "tonneau", (1, 10), taille=(5, 2), peint=True),
    thing("caisse de la recette", "coffre", (14, 4), etat="verrouillé", note="sous le comptoir : une soixantaine de pièces d'argent, et des bons de sel des sauniers"),
]
DOORS.append({"dehors": "foire_aux_sels", "decor": "maisons de bois sur pilotis, toits d'ardoise", "nom": "porte du Héron Salé", "en": "the Salted Heron's door",
              "cases": [[1, 9]], "dehors_arrivee": [2, 9], "vers": "auberge_de_sel_gris", "sortie": "porte de l'auberge", "dans": "le Héron Salé"})
EN["Le Héron Salé"] = "The Salted Heron"

# ---- L'Écu Bleu (Hautemure), painted twice: the first painting had no doorway to the bedrooms ----
_g = ["########################",
      "#oooo###################",
      "#ooo...................#",
      "#o.......ooooooooo...###",
      "#######..ooooooooo..oo##",
      "#oooo##.............oo##",
      "#ooo.....ooooooooo..oo##",
      "#o.......ooooooooo...o.#",
      "#######................#",
      "#oooo##...ooooo#ooooooo#",
      "#......o..oo...#o.....o#",
      "#......o..oo...#oooo.o##",
      "#oooo##o......o#o....o##",
      "##########..############",
      "........................",
      "........................"]
L["auberge_de_hautemure"].update(sombre=True, arrivee="porte de l'Écu Bleu", grid=_g,
    zones={"porte de l'Écu Bleu": [10, 12], "rue": [10, 14], "salle commune": [12, 8], "cheminée": [19, 5], "devant l'enseigne": [13, 2], "table ronde": [12, 11],
           "cuisine": [18, 10], "première chambre": [3, 3], "deuxième chambre": [3, 7], "troisième chambre": [2, 11]},
    description="L'Écu Bleu, l'auberge de Hautemure, au pied du château, vue de haut sans son toit, le soir, à la lueur du feu : des murs à "
                "colombages, des poutres de chêne noir et du torchis blanc, un plancher de chêne semé de joncs frais. Au sud, la rue pavée et la "
                "porte. Dans la grande salle, deux longues tables à bancs ornées de guirlandes bleues et argent pour la Reine, au mur du nord "
                "l'enseigne ronde, un écu bleu au cerf d'argent ; dans le mur de l'est, la grande cheminée et son feu, une peau de mouton devant ; "
                "plus bas, une longue banquette, une table ronde, un banc, un tonneau. À l'ouest, trois chambres l'une sous l'autre, chacune son "
                "lit à couverture bleue et son coffre, deux lits dans la dernière, chacune ouverte sur la salle par une large porte. Au sud-est, "
                "la cuisine carrelée, derrière une poutre basse : son âtre, sa table, ses jambons pendus. L'aubergiste est maître Thibert Lerond, "
                "gros, rose et fier : il a servi la Reine une fois, et il le dit à tout le monde.",
    decor=[
        ("lits des chambres", [[1, 1, 3, 2], [1, 5, 3, 6], [1, 9, 3, 9], [1, 12, 3, 12]], "des couvertures bleues : on y dort pour le repos long"),
        ("coffres et tables de chevet", [[4, 1, 4, 1], [1, 3, 1, 3], [4, 5, 4, 5], [1, 7, 1, 7], [4, 9, 4, 9], [4, 12, 4, 12]], ""),
        ("longues tables et leurs bancs", [[9, 3, 17, 4], [9, 6, 17, 7]], "ornées de guirlandes bleues et argent ; on monte dessus"),
        ("cheminée de la salle", [[20, 4, 21, 6], [21, 3, 22, 3], [22, 4, 22, 6]], "un grand feu de chêne ; une peau de mouton devant"),
        ("pot de grès", [[21, 7, 21, 7]], ""),
        ("banquette, table ronde, banc et tonneau", [[10, 9, 14, 9], [10, 10, 11, 11], [7, 10, 7, 12], [14, 12, 14, 12]], ""),
        ("poutre basse de la cuisine", [[16, 9, 19, 9]], "une poutre couchée au ras du sol, des pots dessus : on l'enjambe (terrain difficile)"),
        ("pots, étagères et jambons de la cuisine", [[20, 9, 22, 9], [22, 10, 22, 10], [16, 10, 16, 12]], ""),
        ("table de la cuisine", [[17, 11, 19, 11]], ""),
        ("âtre de la cuisine", [[21, 11, 21, 12]], "un feu sous la hotte"),
        walls(_g, "murs à colombages", "du chêne noir et du torchis blanc ; une grosse poutre court au sol devant les chambres ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "porte de l'Écu Bleu", "en": "the Blue Shield's door", "cases": [[10, 13], [11, 13]], "vers": "basse_cour_de_hautemure", "dedans": [10, 12]}])
THINGS["auberge_de_hautemure"] = [
    thing("porte de l'Écu Bleu", "porte", (10, 13), etat="ouverte", taille=(2, 1)),
    thing("feu de la cheminée", "feu", (21, 4), taille=(1, 3), peint=True),
    thing("feu de l'âtre", "feu", (21, 11), taille=(1, 2), peint=True),
    thing("lit de la première chambre", "lit", (1, 1), taille=(3, 2), peint=True, note="deux pièces d'argent la nuit : « la Reine a dormi dans ces draps », jure Thibert (c'est faux)"),
    thing("lit de la deuxième chambre", "lit", (1, 5), taille=(3, 2), peint=True),
    thing("premier lit de la troisième chambre", "lit", (1, 9), taille=(3, 1), peint=True),
    thing("second lit de la troisième chambre", "lit", (1, 12), taille=(3, 1), peint=True),
    thing("coffre de la première chambre", "coffre", (1, 3), peint=True),
    thing("coffre de la deuxième chambre", "coffre", (1, 7), peint=True),
    thing("coffre de la troisième chambre", "coffre", (4, 12), peint=True),
    thing("longue table du nord", "table", (9, 3), taille=(9, 1), peint=True),
    thing("longue table du sud", "table", (9, 6), taille=(9, 1), peint=True),
    thing("table ronde", "table ronde", (10, 10), taille=(2, 2), peint=True),
    thing("table de la cuisine", "table", (17, 11), taille=(3, 1), peint=True),
    thing("caisse de la recette", "coffre", (14, 10), etat="verrouillé", note="sous la banquette : une centaine de pièces d'argent ; les jours de tournoi, le double"),
]
DOORS.append({"dehors": "basse_cour_de_hautemure", "decor": None, "nom": "descente vers l'Écu Bleu", "en": "the way down to the Blue Shield", "cases": [[11, 15]],
              "dehors_arrivee": [12, 15], "vers": "auberge_de_hautemure", "sortie": "porte de l'Écu Bleu", "dans": "l'Écu Bleu, en ville"})
EN["L'Écu Bleu"] = "The Blue Shield"

# ---- L'auberge du Creuset (Fondebrune) ----
_g = ["########################",
      "#oooo.o#o.oooo#o..~~...#",
      "#oooo.o#...oo.#o..~~..o#",
      "#oooo.o#o..oo.#o..~~..o#",
      "#......#o.....#.......o#",
      "####.######.###.########",
      "#.ooo.ooo.....o.#oooooo#",
      "#.ooo.ooo.....o.#.oo..o#",
      "#......ooo....o.......o#",
      "#......ooo....o.#.....o#",
      "#......ooo....o.#o..o###",
      "#.ooo......oo.o.#o..o###",
      "#.ooo......oo.o.#oooo###",
      "#######..###############",
      "........................",
      "........................"]
L["auberge_de_fondebrune"].update(sombre=True, arrivee="porte du Creuset", grid=_g,
    zones={"porte du Creuset": [7, 12], "rue des fondeurs": [8, 14], "grande salle": [11, 8], "foyer": [10, 9], "derrière le comptoir de cuivre": [15, 9],
           "cuisine": [19, 9], "étuve": [20, 4], "première chambre": [5, 3], "deuxième chambre": [10, 3]},
    description="L'auberge du Creuset, à Fondebrune, vue de haut sans son toit, le soir, à la lueur du feu et des lampes de verre : des murs "
                "de basalte noir. Au sud, la rue des fondeurs, ses dalles noires fendues de lave rouge, et la porte. Dans la grande salle, un "
                "dallage de basalte poli ; à l'ouest du milieu, le foyer rond dans son cercle de pierres, sous une grande hotte de cuivre martelé "
                "suspendue ; trois lourdes tables, chacune sa lampe de verre rouge, vert ou ambré ; à l'est, un long comptoir couvert de cuivre. "
                "À l'est, la cuisine au sol de brique, son four à pain en dôme dans l'angle, sa table, ses casseroles de cuivre. Au nord, deux "
                "chambres : trois lits dans la première, un grand lit et une petite table dans la seconde ; au nord-est, l'étuve, un bassin carré "
                "d'eau chaude qui fume, que la ville fait monter des sources de la montagne, et ses bancs de pierre. La patronne est maîtresse "
                "Berthe Cuivrière, une ancienne fondeuse aux avant-bras brûlés, qui juge les gens à leurs mains.",
    decor=[
        ("lits des chambres", [[1, 1, 4, 3], [6, 1, 6, 3], [11, 1, 12, 3]], "des couvertures rouille : on y dort pour le repos long"),
        ("coffre, tables de chevet et petite table", [[8, 1, 8, 1], [10, 1, 10, 1], [13, 1, 13, 1], [8, 3, 8, 4]], ""),
        ("banc de pierre de l'étuve", [[15, 1, 15, 3], [22, 2, 22, 4]], ""),
        ("bassin d'eau chaude", [[18, 1, 19, 3]], "un mètre de fond, l'eau chaude des sources : on s'y lave, on s'y repose, on s'y noie si on y est tenu"),
        ("tables et tabourets de la salle", [[2, 6, 4, 7], [2, 11, 4, 12], [11, 11, 12, 12]], "chacune sa lampe de verre de couleur"),
        ("grande hotte de cuivre", [[6, 6, 8, 7]], "suspendue au-dessus du foyer : elle sonne comme une cloche si on la frappe"),
        ("foyer rond", [[7, 8, 9, 10]], "un feu de charbon de bois dans un cercle de pierres"),
        ("comptoir couvert de cuivre", [[14, 6, 14, 12]], "on saute par-dessus, on s'abrite derrière"),
        ("étagères aux casseroles", [[17, 6, 22, 6], [22, 7, 22, 9], [17, 10, 17, 12], [18, 12, 19, 12]], ""),
        ("table de la cuisine", [[18, 7, 19, 7]], ""),
        ("four à pain en dôme", [[20, 10, 22, 12]], "brûlant : qui y est poussé prend un dé six de dégâts de feu"),
        walls(_g, "murs de basalte noir", "de gros blocs noirs ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "porte du Creuset", "en": "the Crucible's door", "cases": [[7, 13], [8, 13]], "vers": "marche_du_verre", "dedans": [7, 12]}])
THINGS["auberge_de_fondebrune"] = [
    thing("porte du Creuset", "porte", (7, 13), etat="ouverte", taille=(2, 1)),
    thing("feu du foyer", "feu", (8, 9), peint=True),
    thing("feu du four", "four", (20, 11), peint=True),
    thing("lampe de verre rouge", "lanterne", (3, 6), peint=True),
    thing("lampe de verre vert", "lanterne", (3, 11), peint=True),
    thing("lampe de verre ambré", "lanterne", (12, 11), peint=True),
    thing("premier lit de la première chambre", "lit", (1, 1), taille=(2, 3), peint=True),
    thing("deuxième lit de la première chambre", "lit", (3, 1), taille=(2, 3), peint=True),
    thing("troisième lit de la première chambre", "lit", (6, 1), taille=(1, 3), peint=True),
    thing("grand lit de la seconde chambre", "lit", (11, 1), taille=(2, 3), peint=True, note="trois pièces d'argent la nuit, l'étuve comprise"),
    thing("coffre de la seconde chambre", "coffre", (8, 1), peint=True),
    thing("bassin d'eau chaude", "bassin", (18, 1), taille=(2, 3), peint=True),
    thing("comptoir de cuivre", "table", (14, 6), taille=(1, 7), peint=True),
    thing("table de l'ouest", "table", (2, 6), taille=(3, 2), peint=True),
    thing("table du sud-ouest", "table", (2, 11), taille=(3, 2), peint=True),
    thing("table du sud", "table", (11, 11), taille=(2, 2), peint=True),
    thing("table de la cuisine", "table", (18, 7), taille=(2, 1), peint=True),
    thing("caisse de la recette", "coffre", (15, 10), etat="verrouillé", note="sous le comptoir : quatre-vingts pièces d'argent en jetons de cuivre de la ville, et une plaque de contrat gravée qu'un client n'a jamais rendue"),
]
DOORS.append({"dehors": "marche_du_verre", "decor": None, "nom": "porte du Creuset", "en": "the Crucible's door", "cases": [[17, 2]], "dehors_arrivee": [17, 3],
              "vers": "auberge_de_fondebrune", "sortie": "porte du Creuset", "dans": "l'auberge du Creuset"})
EN["L'auberge du Creuset"] = "The Crucible Inn"

# ---- Le Pavillon du Cerf Blanc (la Vieille-Chasse): a hall the party reaches by the world map, its door out leads back where it came in ----
_g = ["########################",
      "#.oo#.....####.....#ooo#",
      "#.oo#oo...#oo#..oo.#ooo#",
      "#...................ooo#",
      "#.o.#.............o#...#",
      "#.oo#.............o#oo.#",
      "#####.ooooooooooo.o#####",
      "##oo#.ooooooooooo.o#o.o#",
      "##oo#..............#o.o#",
      "##oo..................o#",
      "##oo#oo............#..o#",
      "##oo#oo............#o.o#",
      "##oo#oooo......oo..#o.o#",
      "###########..###########",
      "........................",
      "........................"]
L["pavillon_du_cerf_blanc"].update(sombre=True, arrivee="grande salle", grid=_g,
    zones={"grande porte": [11, 12], "cour boueuse": [12, 14], "grande salle": [12, 10], "devant la cheminée": [12, 4], "fauteuil de Dame Mahaut": [5, 7],
           "coffre de l'Ordre": [16, 3], "râtelier aux épieux": [17, 5], "chenil": [1, 3], "écurie": [3, 9], "chambre de la Grande Veneuse": [21, 4],
           "dortoir des veneurs": [21, 9]},
    description="Le Pavillon du Cerf Blanc, le rendez-vous de chasse royal à la lisière est de la Vieille-Chasse, vu de haut sans son toit, une "
                "nuit de pluie, à la lueur du feu : des murs de pierre grise, de grandes dalles usées. Au sud, la cour boueuse et ses flaques, et "
                "la grande porte à deux battants. Dans la grande salle, au milieu du mur du nord, l'énorme cheminée où ronfle le feu, et au-dessus "
                "les grands bois blancs d'un cerf ; une peau d'ours devant l'âtre ; une très longue table de chêne et ses bancs au milieu, et à son "
                "bout ouest le haut fauteuil aux coussins rouges de Dame Mahaut de Ferrière ; dans l'angle du nord-est, le coffre vert de l'Ordre "
                "du Cerf ; le long du mur de l'est, le râtelier des épieux ; des cors de laiton pendus aux murs ; au nord-ouest, un abreuvoir de "
                "pierre ; au sud-ouest, du foin et une claie. À l'ouest, derrière deux portes : le chenil (des litières de paille, un seau, pas un "
                "chien : la meute est dehors) et l'écurie (deux stalles de foin ; Pommeau y tremble encore). À l'est, derrière deux portes : la "
                "chambre de la Grande Veneuse, un grand lit à couverture verte et une table où est dépliée la carte de la forêt, et le dortoir "
                "des veneurs, quatre couchettes.",
    decor=[
        ("grande cheminée et ses bois de cerf", [[10, 1, 13, 1], [10, 2, 10, 2], [13, 2, 13, 2], [11, 2, 12, 2]], "un feu de chêne qui ronfle ; au-dessus, les bois blancs d'un cerf de quarante cors"),
        ("abreuvoir de pierre", [[5, 2, 6, 2]], "de l'eau pour les chiens, et pour les veneurs qui ont trop bu"),
        ("coffre vert de l'Ordre du Cerf", [[16, 2, 17, 2]], ""),
        ("fauteuil de Dame Mahaut", [[6, 6, 6, 7]], "haut, sculpté, des coussins rouges"),
        ("longue table de chêne et ses bancs", [[7, 6, 16, 7]], "on monte dessus ; on se glisse dessous"),
        ("râtelier aux épieux", [[18, 4, 18, 7]], "six épieux à sanglier (dégâts comme une lance)"),
        ("foin, claie et banc", [[5, 10, 6, 12], [7, 12, 8, 12], [15, 12, 16, 12]], ""),
        ("litières du chenil et seau", [[2, 1, 3, 2], [2, 4, 3, 5]], "de la paille qui sent le chien mouillé"),
        ("stalles de l'écurie", [[2, 7, 3, 12]], "du foin jusqu'aux genoux (terrain difficile) ; une cloison de planches entre les deux stalles"),
        ("lit de la Grande Veneuse", [[20, 1, 22, 3]], "une couverture verte, des poils de chien partout"),
        ("table à la carte", [[20, 5, 21, 5]], "la carte de la forêt dépliée : les sentiers des veneurs, le gué des Hêtres, le Chêne-Roi"),
        ("couchettes et table du dortoir", [[20, 7, 20, 8], [22, 7, 22, 12], [20, 11, 20, 12]], "quatre couchettes ; on y dort pour le repos long"),
        walls(_g, "murs de pierre grise", "de la pierre grise ; des cors de laiton pendus aux murs de la salle ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "grande porte du Pavillon", "en": "the lodge's great door", "cases": [[11, 13], [12, 13]], "vers": "@retour", "dedans": [11, 12]}])
THINGS["pavillon_du_cerf_blanc"] = [
    thing("grande porte", "porte", (11, 13), etat="ouverte", taille=(2, 1), note="deux battants de chêne, un cerf sculpté sur chacun"),
    thing("feu de la grande cheminée", "feu", (11, 2), taille=(2, 1), peint=True),
    thing("fauteuil de Dame Mahaut", "chaise", (6, 6), taille=(1, 2), peint=True),
    thing("longue table", "table", (7, 6), taille=(10, 2), peint=True),
    thing("coffre de l'Ordre", "coffre", (16, 2), taille=(2, 1), etat="verrouillé", peint=True,
          note="les manteaux verts de l'Ordre, six cors de rechange, le registre des chasses royales ; Dame Mahaut a la clé"),
    thing("râtelier aux épieux", "râtelier", (18, 4), taille=(1, 4), peint=True),
    thing("abreuvoir", "bassin", (5, 2), taille=(2, 1), peint=True),
    thing("porte du chenil", "porte", (4, 3), etat="ouverte"),
    thing("porte de l'écurie", "porte", (4, 9), etat="ouverte"),
    thing("porte de la chambre", "porte", (19, 3)),
    thing("porte du dortoir", "porte", (19, 9), etat="ouverte"),
    thing("lit de la Grande Veneuse", "lit", (20, 1), taille=(3, 3), peint=True),
    thing("carte de la forêt", "bureau", (20, 5), taille=(2, 1), peint=True),
    thing("couchette du nord-ouest", "lit", (20, 7), taille=(1, 2), peint=True),
    thing("couchette du nord-est", "lit", (22, 7), taille=(1, 2), peint=True),
    thing("couchette du sud-ouest", "lit", (20, 11), taille=(1, 2), peint=True),
    thing("couchette du sud-est", "lit", (22, 11), taille=(1, 2), peint=True),
]
EN["Le Pavillon du Cerf Blanc"] = "The White Stag Lodge"

# ---- Les caves du château de Hautemure ----
_g = ["#########oo#############",
      "#oooo.#..ooooooo.#ooooo#",
      "#.ooo.#....ooooo.#ooo..#",
      "#o....#....ooooo.#o...o#",
      "###.####.####..###.oo.o#",
      "oooo.............#oo..o#",
      "oooo.............#oo.oo#",
      "##...#....#..........oo#",
      "##...............#.....#",
      "##...............#.....#",
      "##...##...##...###o..o.#",
      "#oooo#o..o#oooooo#o....#",
      "#oooo#o..o#oooooo#....o#",
      "#oooo#o..o#oooooo#ooooo#",
      "#oooo#....#oooooo#ooo.o#",
      "########################"]
L["caves_de_hautemure"].update(sombre=True, arrivee="grande cave", grid=_g,
    zones={"grande cave": [8, 8], "pied de l'escalier de la trappe": [9, 2], "pied de l'escalier de l'échanson": [4, 6], "vieux poste du cellerier": [3, 3],
           "devant les leviers": [2, 2], "cage I": [3, 12], "cage II": [8, 12], "grande cage": [13, 12], "devant les cages": [8, 9],
           "porte vermoulue": [16, 7], "vieille réserve": [20, 5], "oubliette": [20, 8], "vieille bouche d'égout": [21, 13]},
    description="Les caves du château de Hautemure, sous les cuisines, vues de haut, de nuit, à la lueur de deux lanternes : des voûtes basses "
                "de brique et de pierre, un dallage usé, l'odeur du vin et du jambon. Au nord, au milieu, l'escalier étroit qui monte à la trappe "
                "des cuisines arrive dans une salle où descend un large escalier de pierre ; deux arches l'ouvrent sur la grande cave, qui court "
                "d'ouest en est entre deux piliers carrés. À l'ouest de la grande cave, quelques larges marches montent vers la passe de la grande "
                "salle (l'escalier de l'échanson). Au nord-ouest, derrière une grille, le vieux poste du cellerier : une table, un tabouret, un "
                "tonneau couché, un coffre, et les quatre gros leviers de fer au mur du nord. Au sud, les cages à provisions fermées de grilles : "
                "la cage I, des casiers pleins de bouteilles ; la cage II, des sacs de sel et des jambons pendus ; la grande cage, pleine de "
                "tonneaux de bière. À l'est, derrière la porte vermoulue, la vieille réserve abandonnée aux rats : des toiles d'araignée, des "
                "étagères effondrées, des caisses brisées, une vieille meule de fromage sur une caisse, au milieu des planches pourries sur un "
                "vieux puits à glace, et dans l'angle du sud-est, la vieille bouche d'égout et son échelle de fer, qui descend en pente jusqu'à la "
                "berge de la Sauvelle, hors les murs.",
    decor=[
        ("escalier étroit vers la trappe des cuisines", [[9, 0, 10, 1]], "il monte à la trappe de la cave, dans les cuisines du château"),
        ("large escalier de pierre", [[11, 1, 15, 3]], "terrain difficile"),
        ("marches de l'escalier de l'échanson", [[0, 5, 3, 6]], "elles montent à la passe de la grande salle : terrain difficile"),
        ("leviers des cages", [[1, 1, 4, 1]], "quatre gros leviers de fer marqués I, II, III et IIII : chacun lève ou baisse la grille de sa cage ; le III est cassé et lève toutes les grilles d'un coup"),
        ("table, tonneau et coffre du cellerier", [[2, 2, 4, 2], [1, 3, 1, 3]], ""),
        ("casiers à bouteilles de la cage I", [[1, 11, 4, 14]], "du vin de la Sauvelle et du Val ; on se cache entre les casiers (abri partiel)"),
        ("sacs de sel et jambons de la cage II", [[6, 11, 6, 13], [9, 11, 9, 13]], ""),
        ("tonneaux de bière de la grande cage", [[11, 11, 16, 14]], "on se glisse entre les tonneaux (terrain difficile, abri) ; on peut en faire rouler un"),
        ("étagères effondrées et caisses brisées", [[18, 1, 22, 1], [18, 2, 20, 2], [18, 3, 18, 3], [22, 3, 22, 5], [18, 5, 19, 6], [21, 6, 22, 7],
                                                   [18, 10, 18, 11], [21, 10, 21, 10], [22, 12, 22, 12], [18, 13, 19, 14], [20, 14, 20, 14]],
         "terrain difficile ; les rats y ont leurs nids, et on y trouve de tout"),
        ("vieille meule de fromage sur sa caisse", [[19, 4, 20, 4]], "grignotée de partout, couverte de rats"),
        ("vieille bouche d'égout et son échelle de fer", [[20, 13, 22, 13], [22, 14, 22, 14]], "un trou noir dans le sol : l'échelle descend dans un boyau en pente jusqu'à la berge de la Sauvelle, hors les murs"),
        ("piliers de la grande cave", [[5, 7, 5, 7], [10, 7, 10, 7]], "on se cache derrière"),
        walls(_g, "murs et voûtes des caves", "de la brique et de la pierre, très épais ; les voûtes ôtées sur l'image"),
    ],
    sorties=[{"nom": "escalier de la trappe", "en": "the trapdoor stairs", "cases": [[9, 0], [10, 0]], "vers": "basse_cour_de_hautemure", "sens": "haut",
              "moyen": "trappe", "dedans": [9, 2]},
             {"nom": "escalier de l'échanson", "en": "the butler's stairs", "cases": [[0, 5], [0, 6]], "vers": "grande_salle_de_hautemure", "sens": "haut",
              "moyen": "escalier", "dedans": [4, 6]}])
THINGS["caves_de_hautemure"] = [
    thing("levier I", "levier", (1, 1), peint=True, note="la grille de la cage I : baissé, elle s'ouvre",
          agit={"baissé": {"grille de la cage I": "ouverte"}, "levé": {"grille de la cage I": "fermée"}}),
    thing("levier II", "levier", (2, 1), peint=True, note="la grille de la cage II : baissé, elle s'ouvre",
          agit={"baissé": {"grille de la cage II": "ouverte"}, "levé": {"grille de la cage II": "fermée"}}),
    thing("levier III", "levier", (3, 1), peint=True, note="cassé : baissé, il ouvre toutes les grilles d'un coup, et relevé il ne referme rien",
          agit={"baissé": {"grille de la cage I": "ouverte", "grille de la cage II": "ouverte", "grille de la grande cage": "ouverte"}}),
    thing("levier IIII", "levier", (4, 1), peint=True, note="la grille de la grande cage, celle des tonneaux : baissé, elle s'ouvre",
          agit={"baissé": {"grille de la grande cage": "ouverte"}, "levé": {"grille de la grande cage": "fermée"}}),
    thing("grille de la cage I", "grille", (2, 10), taille=(3, 1)),
    thing("grille de la cage II", "grille", (7, 10), taille=(3, 1)),
    thing("grille de la grande cage", "grille", (12, 10), taille=(3, 1), note="la cage III et IIII, une seule grande cage à deux leviers ; on la laisse souvent ouverte"),
    thing("grille du poste", "grille", (3, 4), etat="ouverte"),
    thing("porte vermoulue", "porte", (17, 7), note="du bois pourri sur des gonds rouillés : elle s'ouvre d'un coup d'épaule (Force difficulté 10)"),
    thing("oubliette de Gros-Louis", "fosse cachée", (20, 8), taille=(2, 2),
          note="un vieux puits à glace couvert de planches : un carré de planches plus neuves, un courant d'air froid ; qui marche dessus tombe de trois mètres (un dé six)"),
    thing("échelle de la bouche d'égout", "echelle", (22, 13), peint=True, note="elle descend dans le boyau qui mène à la berge de la Sauvelle"),
    thing("meule de fromage", "caisse", (19, 4), taille=(2, 1), peint=True, note="une vieille meule de l'an passé sur sa caisse, grignotée par les rats"),
    thing("table du cellerier", "table", (2, 2), taille=(2, 1), peint=True),
    thing("coffre du cellerier", "coffre", (1, 3), peint=True, note="des clés rouillées, un registre des vins vieux de vingt ans, une chandelle"),
    thing("casiers à bouteilles", "étagères", (1, 11), taille=(4, 4), peint=True),
    thing("tonneaux de bière", "tonneau", (11, 11), taille=(6, 4), peint=True),
    thing("lanterne de la grande cave", "lanterne", (7, 6), peint=True),
    thing("lanterne de l'est", "lanterne", (13, 8), peint=True),
]
DOORS.append({"dehors": "basse_cour_de_hautemure", "decor": None, "nom": "trappe des caves", "en": "the cellar trapdoor", "cases": [[22, 3]], "dehors_arrivee": [21, 3],
              "vers": "caves_de_hautemure", "sortie": "escalier de la trappe", "moyen": "trappe", "sens": "bas", "dans": "les caves du château"})
DOORS.append({"dehors": "grande_salle_de_hautemure", "decor": "escalier des cuisines", "nom": "escalier des caves", "en": "the cellar stairs", "cases": [[21, 13]],
              "dehors_arrivee": [21, 11], "vers": "caves_de_hautemure", "sortie": "escalier de l'échanson", "moyen": "escalier", "sens": "bas", "dans": "les caves du château"})
EN["Les caves du château de Hautemure"] = "The Cellars of Highwall Castle"

# ---- Le cabinet de la reine (le donjon de Hautemure), painted twice: the first painting walled the antechamber off from the study ----
_g = ["########################",
      "#oooo###################",
      "#oooo##...oooo....o...##",
      "#oooo.....ooo....ooo..##",
      "#oooo##...............##",
      "#######...........o...##",
      "##oooo................##",
      "##oooo...............o##",
      "##....................##",
      "##oooo................##",
      "##oooo................##",
      "##ooooo...............##",
      "##............oooooooo##",
      "##########..############",
      "ooooooo.......oooo......",
      "ooooooo................."]
L["cabinet_de_la_reine"].update(sombre=False, arrivee="double porte", grid=_g,
    zones={"double porte": [10, 12], "palier": [9, 14], "haut de l'escalier du donjon": [7, 15], "devant la cheminée": [11, 4], "tapis au cerf": [12, 8],
           "bureau de la reine": [18, 4], "coffret du Grand Sceau": [20, 7], "fenêtres de l'est": [21, 10], "maquette du Val-Royal": [6, 10],
           "lit de camp": [6, 6], "petite porte des archives": [6, 3]},
    description="Le cabinet de la reine, au premier étage du donjon de Hautemure, vu de haut sans son toit, en fin d'après-midi, à la lumière "
                "des fenêtres et du feu : des murs épais de pierre claire, un parquet de chêne ciré en point de Hongrie. Au nord, la cheminée de "
                "pierre et son petit feu, un tabouret à côté ; au milieu, un grand tapis bleu nuit, un cerf d'argent tissé en son centre ; au "
                "nord-est, le grand bureau de la reine, ses papiers, son échiquier où une partie est commencée, le fauteuil bleu derrière, une "
                "chaise devant ; dans le mur de l'est, deux hautes fenêtres aux appuis profonds sur la Sauvelle, et entre elles, contre le mur, le "
                "coffret d'or du Grand Sceau sur son pied de pierre ; au sud-ouest, la maquette du Val-Royal sur sa grande table, la Sauvelle en "
                "fil d'argent, et un lutrin où sont ouvertes les chroniques ; au sud-est, une bibliothèque basse ; contre le mur de l'ouest, un "
                "lit de camp replié. Au nord-ouest, la petite porte des archives, au bout d'un passage étroit dans l'épaisseur du mur, donne sur "
                "l'escalier en colimaçon qui monte aux archives de maître Fauvel. Au sud, la double porte s'ouvre sur le palier : un long banc "
                "contre le mur, et à l'ouest l'escalier du donjon, qui descend à la grande salle.",
    decor=[
        ("escalier en colimaçon des archives", [[1, 1, 4, 4]], "il monte au cabinet des archives de maître Fauvel, en haut de la tour : on le joue en paroles"),
        ("cheminée de pierre", [[10, 2, 12, 3]], "le feu, les cendres ; on y trouve ce qu'on y a jeté"),
        ("tabouret de la cheminée", [[13, 2, 13, 2]], "le petit chat gris de la reine y dort"),
        ("bureau de la reine et ses sièges", [[17, 3, 19, 3], [18, 2, 18, 2], [18, 5, 18, 5]], "des papiers, une partie d'échecs commencée, une dague à manche d'ivoire"),
        ("coffret du Grand Sceau sur son pied", [[21, 7, 21, 7]], "un coffret d'or ciselé ; sa serrure est de la Maison des Clés"),
        ("lit de camp replié", [[2, 6, 5, 7]], "on le déplie près du feu quand la reine est malade"),
        ("maquette du Val-Royal", [[2, 9, 5, 11]], "les collines, les forêts, les châteaux, la Sauvelle en fil d'argent : on peut y montrer un chemin"),
        ("lutrin aux chroniques", [[6, 11, 6, 11]], ""),
        ("bibliothèque basse", [[14, 12, 21, 12]], "des chroniques, des chartes, des livres d'heures"),
        ("escalier du donjon", [[0, 14, 6, 15]], "il descend à la grande salle : terrain difficile"),
        ("banc du palier", [[14, 14, 17, 14]], "le banc devant le cabinet, où dort le page de garde"),
        walls(_g, "murs de pierre claire", "de la pierre claire, très épaisse ; deux hautes fenêtres dans le mur de l'est ; sans toit sur l'image"),
    ],
    sorties=[{"nom": "escalier du donjon", "en": "the keep stairs", "cases": [[0, 14], [0, 15]], "vers": "grande_salle_de_hautemure", "sens": "bas",
              "moyen": "escalier", "dedans": [7, 14]}])
THINGS["cabinet_de_la_reine"] = [
    thing("double porte", "porte", (10, 13), etat="ouverte", taille=(2, 1), note="épaisse : on n'entend presque rien à travers quand elle est fermée"),
    thing("petite porte des archives", "porte", (5, 3), etat="verrouillée", note="seuls la reine, le Sénéchal et maître Fauvel en ont la clé ; outils de voleur difficulté 13"),
    thing("feu de la cheminée", "feu", (10, 2), taille=(3, 1), peint=True),
    thing("tabouret de la cheminée", "chaise", (13, 2), peint=True),
    thing("bureau de la reine", "bureau", (17, 3), taille=(3, 1), peint=True, note="une partie d'échecs commencée, les chroniques du Val, une dague à manche d'ivoire"),
    thing("fauteuil de la reine", "chaise", (18, 2), peint=True),
    thing("chaise des visiteurs", "chaise", (18, 5), peint=True),
    thing("coffret du Grand Sceau", "coffre", (21, 7), etat="verrouillé", peint=True, note="la reine porte sa clé d'argent à une chaîne autour du cou"),
    thing("aiguille de la serrure", "aiguille empoisonnée", (21, 7), note="l'aiguille de la serrure du coffret : qui la force sans la clé se pique (un point de dégâts, la main gonfle une heure)"),
    thing("maquette du Val-Royal", "table", (2, 9), taille=(4, 3), peint=True),
    thing("chroniques du Val", "livre", (6, 11), etat="ouvert", peint=True),
    thing("lit de camp", "lit", (2, 6), taille=(4, 2), peint=True, note="replié contre le mur"),
    thing("bibliothèque basse", "étagères", (14, 12), taille=(8, 1), peint=True),
    thing("banc du palier", "banc", (14, 14), taille=(4, 1), peint=True),
]
DOORS.append({"dehors": "grande_salle_de_hautemure", "decor": None, "nom": "petite porte de l'estrade", "en": "the small door behind the dais", "cases": [[14, 0]],
              "dehors_arrivee": [14, 1], "vers": "cabinet_de_la_reine", "sortie": "escalier du donjon", "moyen": "escalier", "sens": "haut",
              "dans": "l'escalier du donjon, jusqu'au cabinet de la reine"})
EN["Le cabinet de la reine"] = "The Queen's Study"


# ---- the rooms upstairs (Alex, 15 Dec 2026: « pas beaucoup de lits pour une auberge non ? ») ----
# Each inn's ground floor shows four or five beds; the rest of the rooms are upstairs, on the generic floor chambres_d_auberge (five rooms,
# seven beds; its stair down is "@retour", back to the square one went up from). None of these paintings shows a stair: the way up is a
# corridor at the edge of the common room, on a free square chosen by looking at the paint (the square one comes back down onto).
def upstairs(place: str, cell: list, dans: str, where: str) -> None:
    L[place].setdefault("liens", []).append({"nom": "couloir des chambres", "en": "the passage to the rooms upstairs", "cases": [cell], "vers": "chambres_d_auberge",
                                             "arrivee": [18, 10], "sens": "haut", "moyen": "escalier", "dans": dans})
    L[place]["description"] += f" {where} : le couloir des chambres, et l'escalier qui monte à l'étage, cinq chambres et sept lits de plus."


upstairs("auberge_du_corn", [21, 7], "l'étage de l'auberge du Corn", "Au bout du couloir, à l'est, un passage sombre")
upstairs("auberge_de_claviere", [1, 7], "l'étage du Passe-Partout", "Dans le mur de l'ouest, au nord de la cheminée, un renfoncement sombre")
upstairs("auberge_de_fondebrune", [1, 6], "l'étage du Creuset", "À l'angle du nord-ouest de la grande salle, le passage sombre le long du mur de l'ouest")
upstairs("auberge_de_hautemure", [21, 8], "l'étage de l'Écu Bleu", "Au sud de la cheminée, entre elle et le mur de torchis, un recoin sombre")
upstairs("auberge_de_port_lumineux", [15, 5], "l'étage de l'Ancre et la Lampe", "Au bout nord du couloir, au pied de la porte de la cuisine")
upstairs("auberge_de_sel_gris", [16, 2], "l'étage du Héron Salé", "À l'angle du nord-est de la salle, sous la lanterne, derrière le comptoir")

# the Horn Inn's painted cellar trapdoor (DND-04q): down to the generic cellar, whose stair up is "@retour", back onto the trapdoor
L["auberge_du_corn"]["liens"].append({"nom": "trappe de la cave", "en": "the cellar trapdoor", "cases": [[4, 1], [5, 1]], "vers": "cave_et_cellier",
                                  "arrivee": [2, 6], "sens": "bas", "moyen": "trappe", "dans": "la cave de l'auberge du Corn"})
