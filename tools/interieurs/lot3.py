"""Lot 3 of the interiors (DND-anc, docs/plan_interieurs.html, group B): the buildings painted on an outdoor map that had no inside.
Brumesel's quay house and warehouse, Port-Lumineux's Oil Hall, Sel-Gris's weigh-house, a glassblower's workshop of Fondebrune, the keep
of Rochebise above its ground floor, the castle chapel of Griffemont above its crypt, the toll hut of the rope bridge, farmer Gervais's
house and barn, and the inside of the great barrow of the Tertres. Made by tools/build_interior_maps.py (sketch, paint, keep, build, doors)."""
from build_contract_maps import thing, runs

L, THINGS, DOORS, EN = {}, {}, [], {}

# ================= the sketches: the planned grids, and what is drawn on them =================
# ops: ("r", colour, x0, y0, x1, y1) a rectangle in squares (x1, y1 excluded) ; ("d", colour, cx, cy, rx[, ry]) a disc

WOOD, DARK, STONE, FIRE = (100, 66, 40), (70, 46, 30), (110, 104, 96), (232, 130, 40)

L["maisons_du_quai_de_brumesel"] = {
    "sketch": ["########################",
               "#..........##.....#....#",
               "#..........##.....#....#",
               "#..........##.....#....#",
               "#..........##.....#....#",
               "######.######.....##.###",
               "#..........##..........#",
               "#..........##..........#",
               "#..........##..........#",
               "#..........##..........#",
               "#..........##..........#",
               "#..........##..........#",
               "#..........##..........#",
               "####.###########..######",
               "........................",
               "........................"],
    "pal": {"#": (56, 54, 54), ".": (128, 92, 60)},
    "ops": [("r", (112, 108, 104), 0, 14, 24, 16), ("r", (140, 136, 128), 15.5, 14, 18.5, 14.9),
            ("r", (150, 120, 84), 13, 1, 18, 13), ("r", (150, 120, 84), 19, 1, 23, 5), ("r", (150, 120, 84), 13, 6, 23, 13),
            ("r", DARK, 1, 1, 3, 3.2), ("r", (150, 50, 46), 1.2, 1.3, 2.8, 2.9), ("r", (120, 84, 50), 4, 1, 5.4, 1.8), ("r", (150, 110, 70), 8.5, 1.3, 9.7, 2.5),
            ("r", (140, 60, 52), 4.2, 2.6, 7.2, 4),
            ("r", STONE, 1, 7.2, 2.2, 10.8), ("r", FIRE, 1, 8, 1.8, 10),
            ("r", (84, 56, 34), 4, 7.4, 8, 7.8), ("r", WOOD, 4, 8, 8, 9.2), ("r", (84, 56, 34), 4, 9.4, 8, 9.8),
            ("r", (90, 60, 36), 7.5, 6, 10.6, 6.7), ("r", (70, 110, 170), 7.8, 6.1, 10.3, 6.4),
            ("r", (120, 128, 110), 8.8, 10.4, 10.8, 12.6), ("d", (255, 200, 90), 5.6, 12.4, .3),
            ("d", (96, 66, 40), 14, 2, .45), ("d", (96, 66, 40), 15, 2, .45), ("d", (96, 66, 40), 16, 2, .45), ("d", (96, 66, 40), 14, 3, .45), ("d", (96, 66, 40), 15, 3, .45),
            ("r", (90, 60, 36), 19, 1, 23, 1.6), ("r", WOOD, 19.6, 2.2, 21.6, 3.1), ("d", (40, 40, 40), 22.2, 4.2, .4),
            ("r", (150, 112, 70), 13, 7.2, 15, 9), ("r", (150, 112, 70), 13, 10, 14.6, 12),
            ("r", (222, 218, 206), 16.6, 10.4, 18.6, 12.6),
            ("d", (110, 76, 46), 21, 9, 1.0, 2.6),
            ("d", (160, 128, 84), 17, 7, .4), ("d", (160, 128, 84), 18, 7, .4), ("d", (160, 128, 84), 17.5, 7.9, .4),
            ("r", (150, 110, 60), 13.1, 5.4, 13.8, 6.8)],
    "prompt": "Two small stone buildings of a fishing harbour, side by side, at night, with their roofs removed, seen from straight above, warm "
              "light. Along the bottom edge of the picture: a strip of wet grey cobbled quay. LEFT BUILDING, a fisherman's widow's house with "
              "an old plank floor: in its bottom wall, near the left, its front doorway stands open, warm golden light spilling out of it onto "
              "the wet cobbles. Its main room (the big lower part): a stone hearth with a glowing peat fire in the middle of its left wall "
              "(orange block), a long wooden table between two benches, a painted dresser with blue plates along its top wall, a heap of "
              "fishing nets and cork floats in the bottom right corner, a candle lantern on the floor by the door. A thick wall with one "
              "doorway separates it from the small bedroom at the top: a dark wooden Breton box-bed with red covers in the top left corner, a "
              "wooden chest, a little wooden cradle, a red rag rug. RIGHT BUILDING, the harbour warehouse with a floor of worn wide planks: in "
              "its bottom wall a wide double doorway, three stone steps going down from it to the quay (pale block). Inside: stacks of barrels "
              "at the top left, piles of wooden crates on the left, white sacks of salt, three wicker lobster pots, a rowing boat lying upside "
              "down on two trestles on the right, coils of rope, a short wooden ladder at the left going up to a loft. Top right corner: the "
              "warehouse keeper's tiny office behind a wall with one doorway: a desk with a ledger, shelves along its top wall, a small iron "
              "stove (dark dot).",
}

L["halle_aux_huiles"] = {
    "sketch": ["########################",
               "#................#.....#",
               "#................#.....#",
               "#................#.....#",
               "#....#......#..........#",
               "#................#.....#",
               "#................#######",
               "#................#.....#",
               "#................#.....#",
               "#....#......#..........#",
               "#................#.....#",
               "#................#.....#",
               "#................#.....#",
               "#######..###############",
               "........................",
               "........................"],
    "pal": {"#": (58, 56, 58), ".": (132, 128, 120)},
    "ops": [("r", (96, 100, 106), 0, 14, 24, 16),
            *[("d", (178, 104, 62), 1.6, y, .55) for y in (1.6, 2.9, 4.2, 5.5, 6.8, 8.1, 9.4, 10.7)],
            *[("d", (178, 104, 62), 15.4, y, .55) for y in (1.6, 2.9, 5.5, 6.8, 8.1)],
            *[("d", (96, 66, 40), x, 1.5, .45) for x in (4, 5, 6, 7, 8, 9, 10, 11, 12)],
            *[("d", (96, 66, 40), x, 2.4, .45) for x in (4, 5, 6, 7, 8)],
            ("r", (150, 112, 70), 8, 6.4, 10.4, 7.4), ("r", (196, 160, 70), 8.3, 6.6, 10.1, 7.2),
            ("r", (110, 76, 46), 9, 10.8, 15, 11.6), ("r", (196, 160, 70), 9.4, 10.9, 14.6, 11.4),
            ("r", (110, 84, 60), 2.4, 12, 6, 12.5),
            ("r", (120, 84, 50), 18, 1, 23, 1.6), ("r", WOOD, 19, 2.6, 21.6, 3.6), ("r", (60, 60, 64), 21.8, 4.6, 22.8, 5.6), ("r", (140, 46, 40), 18.4, 4.4, 20.4, 5.6),
            ("r", (110, 76, 46), 18, 7, 23, 7.6), ("r", (110, 76, 46), 18, 9.6, 21, 10.2), ("r", (110, 76, 46), 18, 12.3, 23, 12.9),
            ("r", (150, 112, 70), 21.4, 10.6, 22.8, 11.8)],
    "prompt": "The inside of a big stone oil hall of a harbour town, at night, with the roof removed, seen from straight above, lit by many "
              "little oil lamps. Along the bottom edge of the picture: a strip of wet grey flagstones (the quay), and in the hall's bottom "
              "wall a wide doorway onto it. The great hall (the big room on the left) has a floor of big pale flagstones stained with old oil, "
              "and four square stone pillars (the four dark squares inside it). Huge clay oil jars taller than a man, terracotta red, stand "
              "in a row along its left wall and along its right wall (the orange-red discs). Two rows of oil barrels along the top wall. In "
              "the middle: a low wooden stand with brass measuring jugs and funnels (yellow block). Near the doorway: a long wooden counter "
              "with brass measures and an open ledger (brown and yellow block), where the lamplighters fill their cans; a rack of long "
              "lamplighters' poles against the bottom left wall. Top right room: the hall master's office, a desk with papers, shelves, a red "
              "rug, an iron strongbox in the corner (dark block); one doorway in its left wall. Bottom right room: the store of wicks and "
              "lanterns, shelves of brass lanterns and coils of wick, crates; one doorway in its left wall.",
}

L["maison_du_poids"] = {
    "sketch": ["########################",
               "#..............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "#......................#",
               "#..............#.......#",
               "#..............#########",
               "#..............#.......#",
               "#..............#.......#",
               "#......................#",
               "#..............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "######..################",
               "........................",
               "........................"],
    "pal": {"#": (66, 50, 40), ".": (140, 104, 70)},
    "ops": [("r", (118, 92, 66), 0, 14, 24, 16), ("r", (90, 64, 44), 9, 14.2, 12.5, 14.8),
            ("r", (110, 76, 46), 3.4, 5.9, 11.6, 6.5), ("d", (190, 150, 64), 3.6, 6.2, 1.1), ("d", (190, 150, 64), 11.4, 6.2, 1.1), ("d", (80, 56, 34), 7.5, 6.2, .5),
            ("r", (180, 140, 60), 2, 1, 9, 1.6), ("r", (120, 84, 50), 10, 1, 14, 1.8),
            ("r", (226, 222, 212), 1, 10, 4, 12.6), ("d", (150, 150, 140), 5, 11.8, .6), ("d", (150, 150, 140), 6.3, 12, .6),
            ("r", (150, 112, 70), 11.6, 9.6, 14.6, 10.6),
            ("r", (120, 64, 44), 16, 1, 23, 1.5), ("r", WOOD, 17, 2.4, 20, 3.4), ("r", (60, 60, 64), 21.6, 4.4, 22.8, 5.6), ("r", (120, 50, 44), 17, 4.2, 19.6, 5.4),
            ("r", (110, 70, 40), 16.5, 7.4, 22.5, 8), ("r", (110, 70, 40), 16.5, 10.1, 22.5, 10.7), ("r", (110, 70, 40), 16.5, 12.3, 22.5, 12.9)],
    "prompt": "The inside of a wooden weigh-house of a salt-market town built on stilts over the marshes, at night, with the roof removed, "
              "seen from straight above, warm lantern light. Every floor is of old tarred planks; the walls are thick dark timber. Along the "
              "bottom edge of the picture: a covered wooden porch of planks with a long bench (dark brown block), and in the hall's bottom "
              "wall a wide doorway onto it. The big weighing hall on the left: in its middle, a huge old wooden beam balance, a long beam "
              "(brown bar) on a thick central post, with a big round brass weighing pan hanging at each end (the two yellow discs); a rack of "
              "bronze weights of every size along the top wall (yellow block), a cupboard of measures beside it; near the bottom left, a heap "
              "of white salt sacks waiting to be weighed (white block) and two baskets of grey salt; a low table with a ledger on the right. "
              "Top right room: the weigh-mistress's office, shelves of ledgers along its top wall, a writing desk, a red rug, an iron "
              "strongbox in the corner (dark block); one doorway in its left wall. Bottom right room: the archive, three long shelves packed "
              "with old ledgers and rolled papers; one doorway in its left wall.",
}

L["atelier_du_souffleur"] = {
    "sketch": ["########################",
               "#...............#......#",
               "#...............#......#",
               "#...............#......#",
               "#......................#",
               "#...............#......#",
               "#...............########",
               "#...............#......#",
               "#...............#......#",
               "#......................#",
               "#...............#......#",
               "#...............#......#",
               "#...............#......#",
               "##################..####",
               "........................",
               "........................"],
    "pal": {"#": (40, 38, 40), ".": (96, 92, 90)},
    "ops": [("r", (70, 68, 70), 0, 14, 24, 16),
            ("d", (150, 80, 52), 8, 6.5, 2.4), ("r", (255, 160, 50), 7.4, 4.0, 8.6, 4.6), ("r", (255, 160, 50), 5.6, 6.2, 6.2, 6.8), ("r", (255, 160, 50), 9.8, 6.2, 10.4, 6.8),
            ("r", (136, 74, 50), 2, 1, 9, 2.4), ("r", (255, 150, 60), 8.2, 1.5, 8.9, 2.0),
            ("d", (150, 80, 52), 1.9, 10, 1.0), ("r", (255, 160, 50), 2.4, 9.7, 2.9, 10.3),
            ("r", (150, 150, 156), 11, 7, 13, 8), ("r", WOOD, 11.2, 9.6, 13.8, 10.3), ("r", WOOD, 4.6, 10.6, 7.4, 11.3),
            ("r", (60, 90, 110), 13.6, 2, 15, 4), ("r", (120, 120, 126), 11, 1, 13, 1.4),
            ("r", (90, 150, 170), 8.5, 12.3, 14.5, 12.8),
            ("r", (222, 200, 150), 17, 1, 20, 3), ("r", (200, 196, 186), 20.5, 1, 22.8, 2.6), ("r", (150, 112, 70), 17, 4.4, 19, 5.6),
            ("r", WOOD, 17, 9.6, 21, 10.4), ("r", (110, 76, 46), 17, 7, 23, 7.5),
            ("r", (60, 130, 200), 17.3, 7.05, 18.5, 7.4), ("r", (70, 170, 90), 18.8, 7.05, 20, 7.4), ("r", (210, 150, 50), 20.3, 7.05, 21.6, 7.4),
            ("r", (110, 76, 46), 22.4, 8, 23, 12.8)],
    "prompt": "The inside of a glassblower's workshop in a forge town of black basalt, by day, with the roof removed, seen from straight "
              "above. Walls of black basalt blocks; floors of black flagstones dusted with ash and sand. Along the bottom edge of the "
              "picture: a strip of black basalt paving (the market square), and on the right of the bottom wall a doorway onto it. The big "
              "workshop on the left: in its middle, the great round brick glass furnace, a dome of fire-blackened red brick (the big brown "
              "disc) with three small glowing orange openings; along its top wall, a long brick annealing oven with one glowing mouth; in "
              "the left wall, a small round reheating furnace glowing orange; a polished steel marver table (grey block) and two heavy "
              "glassblowers' workbenches of old dark scarred planks (the two brown bars), iron jacks, shears and tongs lying on them, each with "
              "a wooden stool; a rack of long iron blowpipes on the top wall; a stone water trough (blue-grey block) in the top "
              "right; a long shelf of cooling glass along the bottom wall, pale blue bottles and carafes. Top right room: the store, heaps "
              "of pale sand in wooden bins, white sacks of ash and potash, crates; one doorway in its left wall. Bottom right room: the "
              "little shop, a wooden counter, shelves of coloured glass, blue, green and amber carafes, goblets, beads; a doorway in its "
              "left wall into the workshop and the street doorway in its bottom wall.",
}

L["donjon_de_rochebise"] = {
    "sketch": ["########################",
               "##.........#.......ooo##",
               "##.........#.......ooo##",
               "##.........#.......ooo##",
               "##.........#..........##",
               "##.........#..........##",
               "##.........#..........##",
               "##.........#..........##",
               "##....................##",
               "##.........#..........##",
               "##.........#..........##",
               "##.........#..........##",
               "##.........#..........##",
               "##.........#..........##",
               "########################",
               "########################"],
    "pal": {"#": (84, 82, 80), ".": (150, 146, 138), "o": (124, 120, 114)},
    "ops": [("r", (130, 112, 80), 2, 1, 11, 14), ("r", (130, 112, 80), 12, 1, 22, 14), ("d", (128, 124, 118), 20, 2, 1.6), ("d", (96, 94, 90), 20, 2, .4),
            ("r", (120, 40, 40), 3, 1.6, 6, 4.4), ("r", (200, 190, 170), 3.2, 1.6, 5.8, 2.2), ("r", (110, 76, 46), 3.6, 4.6, 5.4, 5.4),
            ("r", STONE, 2, 7.3, 2.8, 10.7), ("r", FIRE, 2, 8, 2.6, 10),
            ("r", (120, 40, 40), 5, 7, 9, 10), ("r", WOOD, 7, 11.6, 9.6, 12.6), ("r", (150, 112, 70), 9.6, 1.4, 10.6, 2.4),
            ("r", WOOD, 14, 7, 19, 8.6), ("r", (210, 200, 170), 15, 7.3, 17.6, 8.2),
            ("r", (90, 60, 36), 12, 13.3, 17, 14), ("r", (90, 60, 36), 21.4, 6, 22, 11),
            ("d", (96, 66, 40), 13, 4.5, .45), ("d", (96, 66, 40), 13, 5.5, .45), ("d", (60, 58, 56), 19.5, 11.2, .55), ("d", (255, 140, 40), 19.5, 11.2, .3),
            ("r", (200, 210, 220), 6, 0, 7.2, 1), ("r", (200, 210, 220), 0, 4, 2, 5), ("r", (200, 210, 220), 15.5, 0, 16.7, 1), ("r", (200, 210, 220), 22, 9, 24, 10)],
    "prompt": "The upper floor of a small square stone keep of a mountain castle, on a grey winter day, with the roof removed, seen from "
              "straight above. Very thick walls of grey stone all around, with a few narrow window slits (the pale marks) where snow has "
              "blown in. Floors of wide old oak planks. A thick inner wall with one doorway divides the floor in two. Top right corner: the "
              "round stone spiral staircase coming up from the ground floor (grey disc), its wedge-shaped steps turning around a central "
              "stone post. LEFT ROOM, the old knight's bedchamber: a big bed with red covers and a white pillow in the top left, a wooden "
              "chest at its foot, a stone fireplace with a small fire in the middle of the left wall (orange block), a red woollen rug in "
              "the middle, a writing table with a chair near the bottom, a small chest in the top right. RIGHT ROOM, the guard room and "
              "armoury: a heavy table in the middle with a map spread on it, weapon racks with spears and crossbows along the bottom wall "
              "and along the right wall, two barrels of crossbow bolts on the left, an iron brazier with glowing coals in the bottom right.",
}

L["chapelle_de_griffemont"] = {
    "sketch": ["########################",
               "###########..###########",
               "#######..........#######",
               "#######..........#######",
               "#######..........#######",
               "####...............#...#",
               "####...............#...#",
               "####...................#",
               "####...............#...#",
               "####...............#...#",
               "####...............#####",
               "####...............#####",
               "####...............#####",
               "####...............#####",
               "###########..###########",
               "########################"],
    "pal": {"#": (70, 66, 64), ".": (156, 150, 140)},
    "ops": [("r", (60, 56, 52), 11, 1, 13, 2), ("r", (100, 96, 90), 11, 1.5, 13, 1.8), ("r", (100, 96, 90), 11, 1.1, 13, 1.3),
            ("r", (226, 220, 206), 9, 3.1, 15, 4), ("r", (180, 30, 30), 9.3, 3.15, 14.7, 3.5), ("d", (255, 220, 120), 9.4, 3.3, .2), ("d", (255, 220, 120), 14.6, 3.3, .2),
            ("r", (120, 40, 40), 10, 4.6, 14, 6.2),
            *[("r", WOOD, 5, y, 10.6, y + .6) for y in (6.6, 8, 9.4, 10.8, 12.2)],
            *[("r", WOOD, 13.4, y, 18.6, y + .6) for y in (6.6, 8, 9.4, 10.8, 12.2)],
            ("r", (90, 60, 36), 5, 5.2, 9, 6), ("d", (190, 186, 176), 9.5, 13.4, .5),
            ("r", (200, 40, 40), 7, 2, 7.4, 3.4), ("r", (200, 40, 40), 16.6, 2, 17, 3.4), ("r", (200, 40, 40), 4, 8.5, 4.4, 10), ("r", (200, 40, 40), 18.6, 11, 19, 12.5),
            ("r", (80, 120, 200), 4.6, 6.2, 5.6, 6.8), ("r", (200, 160, 60), 17.8, 9.4, 18.8, 10), ("r", (170, 70, 160), 12, 2.4, 13, 2.8),
            ("r", (110, 76, 46), 20, 5, 23, 5.6), ("r", (90, 60, 36), 21.6, 8, 23, 9.6)],
    "prompt": "The inside of a stone castle chapel at night, with the roof removed, seen from straight above, lit by many candles. The nave "
              "(the big room) has a floor of pale grey flagstones; two blocks of dark wooden pews face the top, with an aisle down the middle "
              "and a red runner carpet in front of the altar; a carved high-backed family pew in the front left. The apse at the top: a "
              "white stone altar covered with a red altar cloth, two tall candlesticks, carved stone griffins on the corners. Right behind "
              "the altar, at the very top middle of the picture: a narrow stone staircase going DOWN into darkness (dark block), its first "
              "steps visible. Red and gold banners with a griffin hanging on the walls (thin red marks), pools of coloured light from "
              "stained-glass windows on the floor. In the bottom wall, in the middle: the main doorway, with a round stone holy-water stoup "
              "beside it. On the right: a small sacristy behind a wall with one doorway, a vestment chest and a tall cupboard.",
}

L["cabane_du_peage"] = {
    "sketch": ["########################",
               "########################",
               "########################",
               "########################",
               "####..........#.....####",
               "####..........#.....####",
               "####..........#.....####",
               "...#..........#.....####",
               "....................####",
               "...#..........#.....####",
               "####..........#.....####",
               "####..........#.....####",
               "########################",
               "########################",
               "########################",
               "########################"],
    "pal": {"#": (88, 86, 86), ".": (120, 100, 78)},
    "ops": [("r", (226, 230, 236), 0, 0, 24, 3.2), ("r", (226, 230, 236), 0, 12.8, 24, 16), ("r", (226, 230, 236), 20.8, 0, 24, 16), ("r", (226, 230, 236), 0, 0, 3.2, 6.8),
            ("r", (226, 230, 236), 0, 10.2, 3.2, 16), ("r", (150, 130, 104), 0, 7, 3, 10), ("r", (150, 130, 104), 2.9, 7.85, 4.6, 9.15), ("d", (110, 108, 104), 1.4, 4.4, 1.2), ("d", (110, 108, 104), 22.4, 13.4, 1.3),
            ("r", (88, 86, 86), 3, 3, 21, 4), ("r", (88, 86, 86), 3, 12, 21, 13), ("r", (88, 86, 86), 3, 3, 4, 7), ("r", (88, 86, 86), 3, 10, 4, 13), ("r", (88, 86, 86), 20, 3, 21, 13),
            ("r", (88, 86, 86), 14, 3, 15, 8), ("r", (88, 86, 86), 14, 9, 15, 13),
            ("r", STONE, 7.6, 4, 10.4, 4.9), ("r", FIRE, 8.4, 4, 9.6, 4.6),
            ("r", (200, 170, 90), 4.2, 9.2, 5.8, 11.8), ("r", (200, 170, 90), 11.2, 10.2, 13.8, 11.8),
            ("r", WOOD, 7.5, 7.4, 10, 8.6), ("r", (60, 56, 52), 12.3, 4.3, 13.7, 5.2), ("r", (110, 76, 46), 4.2, 4.2, 6, 4.6),
            ("r", (150, 110, 60), 4.4, 6, 7.5, 6.3),
            ("r", (200, 170, 90), 16, 4.2, 19.6, 6.6), ("r", (90, 60, 36), 15, 7, 20, 7.3), ("r", (130, 90, 50), 18, 8.6, 19.8, 11.8), ("r", (150, 112, 70), 15.3, 10.6, 16.6, 11.8)],
    "prompt": "A small stone toll hut on a snowy mountain ledge, by a cold day, with its slate roof removed, seen from straight above. Around "
              "it, white snow and grey rocks (the white areas), and on the left a trodden path of brown earth and slush (the light "
              "brown band). IMPORTANT: in the middle of the hut's left wall there is a clear open doorway, a real gap through the stone "
              "wall one square wide, and the path runs straight into it and into the room; that is the only way in from outside. Thick walls of rough grey stone. The main room (left): a floor of beaten earth and "
              "flagstones, a stone hearth with a small fire in the middle of the top wall (orange block), a rough wooden table with two "
              "stools in the middle, two straw pallets with grey blankets (pale yellow blocks), one bottom left and one bottom right, a "
              "small iron-bound strongbox in the top right corner (dark block), a row of pegs with cloaks and a bench along the top wall, "
              "a long striped wooden barrier pole lying along the wall. A thick inner wall with one doorway in its middle separates the lean-to "
              "on the right: a mule stall full of straw (pale yellow), a wooden partition, a big stack of split firewood (brown block), "
              "sacks of oats.",
}

L["ferme_de_gervais"] = {
    "sketch": ["########################",
               "#...........#..........#",
               "#...........#..........#",
               "#...........#..........#",
               "#...........####.#######",
               "#...........#..........#",
               "#...........#..........#",
               "#...........#..........#",
               "#...........#..........#",
               "#...........#..........#",
               "#...........#..........#",
               "#...........#..........#",
               "#...........#..........#",
               "#####..##########.######",
               "........................",
               "........................"],
    "pal": {"#": (84, 64, 44), ".": (150, 118, 80)},
    "ops": [("r", (150, 126, 90), 0, 14, 24, 16),
            ("r", (206, 176, 86), 1, 1, 4.6, 4.4), ("r", (90, 60, 36), 8.2, 1, 12, 1.6), ("d", (96, 66, 40), 10, 2.6, 1.6, 1.4), ("d", (110, 80, 48), 8.6, 3.8, .7),
            ("r", (130, 90, 50), 5.5, 5, 9.5, 7.2), ("r", (150, 110, 60), 4.5, 5.2, 5, 7), ("r", (150, 110, 60), 1.2, 6, 1.8, 8),
            ("r", (110, 80, 50), 3.8, 8, 4.2, 12.6), ("r", (110, 80, 50), 7.8, 8, 8.2, 12.6), ("r", (206, 176, 86), 1, 9.5, 3.6, 12.6), ("r", (206, 176, 86), 4.4, 10, 7.4, 12.6),
            ("r", (200, 186, 150), 9, 9, 11, 11.5),
            ("r", (110, 104, 96), 13, 1, 22.8, 1.5), ("r", (200, 190, 140), 14, 2, 15.4, 3.2), ("d", (170, 140, 90), 20.5, 2.6, .6), ("d", (220, 200, 120), 18.2, 2.4, .5),
            ("r", STONE, 18, 5, 21, 5.9), ("r", FIRE, 18.8, 5, 20.2, 5.6),
            ("r", (84, 56, 34), 14, 7.6, 17.4, 8), ("r", WOOD, 14, 8.2, 17.4, 9.2), ("r", (84, 56, 34), 14, 9.4, 17.4, 9.8),
            ("r", DARK, 20.8, 9, 23, 12), ("r", (150, 110, 60), 21.4, 6.2, 22.2, 8.4), ("r", (60, 50, 40), 13.4, 11.2, 19, 11.4)],
    "prompt": "The inside of a small farm, a wooden barn and a timber-and-cob farmhouse side by side, on an autumn morning, with their "
              "thatched roofs removed, seen from straight above. Along the bottom edge of the picture: a strip of the farmyard's beaten earth "
              "strewn with red leaves. LEFT, THE BARN, a floor of beaten earth and old straw: a tall heap of hay in the top left corner, a "
              "wooden farm cart in the middle, a ladder against the left wall up to the hayloft, two stalls of wooden boards at the bottom "
              "full of straw, a pile of grain sacks; in the top right corner thick gnarled oak roots have broken up through the floor, "
              "lifting and cracking the planks (the brown blob); a wide double doorway in its bottom wall. RIGHT, THE FARMHOUSE, which "
              "leans: a floor of old planks with a long crack across it (dark line), a stone hearth with a fire in the top wall of the main "
              "room (orange block), a long wooden table between two benches, a dark wooden box-bed in the bottom right corner, a ladder in "
              "the right wall going up to the upper floor; a doorway in its bottom wall. Behind a wall with one doorway at the top, the "
              "small dairy: shelves of cheeses and crocks along the top wall, a butter churn, a spinning wheel.",
}

L["tertre_des_rois"] = {
    "sketch": ["########################",
               "#######..........#######",
               "######............######",
               "######............######",
               "######............######",
               "######............######",
               "######............######",
               "#######..........#######",
               "##########....##########",
               "###.....###..###.....###",
               "###..................###",
               "###.....###..###.....###",
               "###.....###..###.....###",
               "###########..###########",
               "###########..###########",
               "###########..###########"],
    "pal": {"#": (48, 44, 40), ".": (110, 98, 84)},
    "ops": [("d", (110, 98, 84), 11.8, 4.5, 6.4, 3.8),
            *[("r", (80, 76, 72), x, y, x + .7, y + .7) for x, y in ((6.2, 2), (6.2, 4.2), (6.2, 6.3), (16.9, 2), (16.9, 4.2), (16.9, 6.3), (9, 1), (14.4, 1))],
            ("d", (150, 144, 128), 12, 4.6, 3.6, 2.6),
            ("r", (120, 116, 108), 10, 3.6, 14, 5.6), ("r", (200, 196, 180), 10.6, 4, 13.4, 5.2),
            ("r", (170, 120, 50), 8, 2.2, 8.9, 3.6), ("d", (160, 110, 50), 15.4, 3, .5), ("d", (160, 110, 50), 15.6, 6.2, .5), ("d", (150, 70, 40), 8.4, 6.2, .45),
            *[("d", (140, 90, 50), x, y, .4) for x, y in ((3.8, 9.5), (4.8, 9.5), (3.8, 11.8), (6.8, 12))],
            ("d", (90, 70, 50), 18.5, 11.5, 1.2), ("r", (180, 170, 150), 16.4, 9.3, 18, 9.8), ("r", (130, 100, 60), 19.5, 12, 20.8, 12.8),
            ("r", (90, 84, 76), 11, 15, 13, 16)],
    "prompt": "The inside of an ancient burial mound, a megalithic barrow, seen from straight above with the earth and the capstones removed, "
              "very dark, lit only by a pale shaft of grey daylight falling through a narrow hole in the roof onto the middle of the round "
              "chamber (the pale glow). Everything is old grey stone and packed brown earth. At the bottom middle of the picture: the "
              "entrance, a narrow passage two squares wide lined with big upright stone slabs, running up from the bottom edge. Halfway "
              "along it, two small side chambers open left and right, each lined with slabs: in the left one, four clay funeral urns and "
              "bones; in the right one, the collapsed remains of a small two-wheeled wooden chariot, a broken wheel, a bronze shield. At the "
              "top: the big round main chamber, its wall ringed with tall standing stone slabs (the grey squares), and in its middle a long "
              "stone bier with the skeleton of an ancient king lying on it, a green bronze crown on his skull, a sword on his chest. Beside "
              "the bier a tall bronze harp on its stand, green with age (the copper block), bronze cauldrons, a broken amber necklace, "
              "scattered small bones. Spiral carvings on the slabs.",
}


# ================= the English names (data/places_en.json) =================
EN.update({
    "Les maisons du quai de Brumesel": "The Mistsalt Quay Houses",
    "La Halle aux Huiles": "The Oil Hall",
    "La maison du poids de Sel-Gris": "The Greysalt Weigh-House",
    "L'atelier du souffleur de verre": "The Glassblower's Workshop",
    "Le donjon de Rochebise": "The Keep of Windrock",
    "La chapelle de Griffemont": "The Chapel of Griffemont",
    "La cabane du péage": "The Toll Hut",
    "La ferme de Gervais": "Gervais's Farm",
    "Le tertre des Rois": "The Kings' Barrow",
})


# ================= corrected by looking at the paint =================
def _walls(grid, but=()):
    """The wall squares as rows, less the squares another scenery item names (a hearth, a furnace, a statue)."""
    skip = {(x, y) for x0, y0, x1, y1 in but for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    return runs(grid, "#", but=skip)


def _put(grid, cells, ch):
    rows = [list(r) for r in grid]
    for x, y in cells:
        rows[y][x] = ch
    return ["".join(r) for r in rows]


# ---- 1. Brumesel: the house of mother Annaïg and the quay warehouse (village)
_g = ["########################",
      "#ooooo...oo##ooooo#o..o#",
      "#oo......oo##ooooo#.oo.#",
      "#..........##ooo.o#o...#",
      "#..o.....oo##oo..o#o..o#",
      "######.######o...o##.###",
      "#.......ooo##o..oo..ooo#",
      "##.........##oo.oo..ooo#",
      "#o..oooo...##oo..o..oo.#",
      "#o.........##.......oo.#",
      "##......ooo##oo.....oo.#",
      "#.......ooo##oo....ooo.#",
      "#......oooo##oo....oooo#",
      "###..###########..######",
      "................oo......",
      "........................"]
L["maisons_du_quai_de_brumesel"].update(sombre=True, arrivee="quai devant les portes", grid=_g,
    zones={"quai devant les portes": [9, 14], "seuil de la mère Annaïg": [4, 12], "salle de la mère Annaïg": [5, 11], "âtre": [2, 9], "chambre": [6, 3],
           "entrepôt du quai": [15, 9], "seuil de l'entrepôt": [16, 12], "casiers à homards": [16, 9], "barque retournée": [19, 8], "bureau du garde-magasin": [20, 3]},
    description="Les maisons du quai de Brumesel, vues de haut, la nuit, toits ôtés : à l'ouest, la maison de la mère Annaïg, veuve de pêcheur, qui "
                "laisse sa porte ouverte tant qu'une barque est en mer ; un vieux plancher, l'âtre de pierre et son feu de tourbe dans le mur de "
                "l'ouest, une longue table entre deux bancs, le vaisselier aux assiettes bleues, un tas de filets et de flotteurs de liège dans le "
                "coin, une lanterne posée près de la porte ; au nord, derrière un mur percé d'une porte, sa chambre : le lit clos de bois sombre, "
                "un coffre, un berceau vide, un tapis rouge. À l'est, l'entrepôt du quai, un plancher de larges planches : des tonneaux en pile, "
                "des caisses, des sacs de sel blanc, trois casiers à homards, une barque retournée sur deux tréteaux, des rouleaux de cordage, une "
                "échelle vers la soupente ; au nord-est, le réduit du garde-magasin, son pupitre, son registre et son petit poêle. Au sud, le quai "
                "pavé et mouillé ; la double porte de l'entrepôt descend au quai par trois marches.",
    decor=[
        ("murs de pierre des deux maisons", _walls(_g, but=[(1, 7, 1, 7), (1, 10, 1, 10)]), "de la pierre grise ; sans toit sur l'image"),
        ("âtre de la mère Annaïg", [[1, 7, 1, 10]], "un feu de tourbe : il éclaire la salle ; on y allume une torche"),
        ("lit clos", [[1, 1, 2, 2]], "un lit-armoire de bois sombre aux couvertures rouges : on s'y cache, portes tirées"),
        ("coffre, table de chevet et bancs de la chambre", [[3, 1, 5, 1], [10, 1, 10, 2], [3, 4, 3, 4], [9, 4, 10, 4]], ""),
        ("berceau", [[9, 1, 9, 2]], "vide depuis longtemps ; la mère Annaïg le cire encore"),
        ("vaisselier aux assiettes bleues", [[8, 6, 10, 6]], "il se renverse avec fracas"),
        ("table de la salle", [[4, 8, 7, 8]], "longue, entre deux bancs : on monte dessus, on la renverse pour s'abriter"),
        ("filets et flotteurs en tas", [[8, 10, 10, 12], [7, 12, 7, 12]], "terrain difficile ; un filet jeté entrave (Force difficulté 10 pour s'en dégager)"),
        ("tonneaux de l'entrepôt", [[13, 1, 16, 2], [17, 1, 17, 2], [13, 3, 15, 3], [13, 10, 14, 12]], "de la saumure et du cidre : abri ; on monte dessus"),
        ("caisses de l'entrepôt", [[17, 3, 17, 5], [13, 5, 13, 8]], "abri ; on monte dessus"),
        ("sacs de sel", [[13, 4, 14, 4], [14, 7, 14, 8]], "lourds : abri à moitié"),
        ("casiers à homards", [[16, 6, 17, 7], [17, 8, 17, 8]], "terrain difficile"),
        ("barque retournée sur ses tréteaux", [[20, 6, 21, 11]], "on se glisse dessous (abri total) ou on monte dessus"),
        ("rouleaux de cordage et échelle couchée", [[22, 6, 22, 7], [19, 11, 20, 12], [21, 12, 22, 12]], "terrain difficile"),
        ("étagères, pupitre, banc et poêle du garde-magasin", [[19, 1, 19, 1], [22, 1, 22, 1], [20, 2, 21, 2], [19, 3, 19, 4], [22, 4, 22, 4]], ""),
        ("marches de l'entrepôt", [[16, 14, 17, 14]], "trois marches de pierre jusqu'au quai"),
        ("quai pavé", [[0, 14, 23, 15]], "des pavés mouillés ; la mer est juste au sud"),
    ],
    sorties=[{"nom": "porte de la mère Annaïg", "en": "Mother Annaïg's door", "cases": [[3, 13], [4, 13]], "vers": "village", "dedans": [4, 12]},
             {"nom": "porte de l'entrepôt", "en": "the warehouse door", "cases": [[16, 13], [17, 13]], "vers": "village", "dedans": [16, 12]}])
THINGS["maisons_du_quai_de_brumesel"] = [
    thing("porte de la mère Annaïg", "porte", (3, 13), etat="ouverte", taille=(2, 1), note="elle reste ouverte tant qu'une barque est en mer"),
    thing("porte de la chambre", "porte", (6, 5), etat="ouverte"),
    thing("porte de l'entrepôt", "porte", (16, 13), etat="ouverte", taille=(2, 1), note="une double porte de chêne ; le garde-magasin la ferme au cadenas la nuit"),
    thing("porte du réduit", "porte", (20, 5), etat="ouverte"),
    thing("feu de tourbe", "feu", (1, 8), peint=True, note="le feu de la mère Annaïg ; il ne s'éteint jamais tout à fait"),
    thing("lanterne de la porte", "lanterne", (5, 12), note="elle la pose là pour les barques en retard"),
    thing("lit clos de la mère Annaïg", "lit", (1, 1), taille=(2, 2), peint=True),
    thing("coffre de la chambre", "coffre", (4, 1), peint=True, note="des habits du dimanche, le couteau à ramender de son homme, une bourse de douze pièces d'argent"),
    thing("échelle de la soupente", "echelle", (19, 6), peint=True, note="elle monte à la soupente de l'entrepôt : des voiles roulées, des avirons"),
    thing("lanterne du garde-magasin", "lanterne", (20, 3), etat="éteinte"),
    thing("registre du garde-magasin", "livre", (21, 2), peint=True, note="qui a déposé quoi, et quand ; une caisse « sans nom » arrivée il y a trois nuits"),
    thing("caisse sans nom", "caisse", (16, 4), note="clouée, une ancre peinte sur le couvercle ; dedans, de l'eau-de-vie de contrebande sous de la paille"),
]
DOORS += [
    {"dehors": "village", "decor": "maison à la porte ouverte, lumière chaude qui déborde sur les pavés", "nom": "porte de la mère Annaïg", "en": "Mother Annaïg's door",
     "cases": [[6, 4]], "dehors_arrivee": [6, 5], "sol_cases": [[6, 3]], "sol_arrivee": [5, 4], "vers": "maisons_du_quai_de_brumesel",
     "sortie": "porte de la mère Annaïg", "dans": "la maison de la mère Annaïg"},
    {"dehors": "village", "decor": "entrepôt à double porte de bois et petit perron de trois marches", "nom": "porte de l'entrepôt", "en": "the warehouse door",
     "cases": [[13, 4]], "dehors_arrivee": [13, 6], "sol_cases": [[12, 8]], "sol_arrivee": [11, 8], "vers": "maisons_du_quai_de_brumesel",
     "sortie": "porte de l'entrepôt", "dans": "l'entrepôt du quai"},
]

# ---- 2. Port-Lumineux: the Oil Hall (quai_des_fanaux)
_g = ["########################",
      "##..ooooooooo..#.#oo..o#",
      "##..ooooo......#.#.....#",
      "##.............#.#.ooo.#",
      "##...##.....#..........#",
      "##.............#.#...oo#",
      "##......ooo....#.#######",
      "##.............#.#ooooo#",
      "##.............#.#....o#",
      "##...##.....#.........o#",
      "##..............##....o#",
      "#.oooo...oooooo.##o..oo#",
      "#.oooo..........##ooooo#",
      "#######..###############",
      "........................",
      "........................"]
L["halle_aux_huiles"].update(sombre=True, arrivee="devant la porte de la Halle", grid=_g,
    zones={"devant la porte de la Halle": [8, 14], "seuil de la Halle": [7, 12], "grande halle": [10, 8], "comptoir des allumeurs": [11, 12], "table des mesures": [9, 7],
           "jarres de l'ouest": [2, 6], "jarres de l'est": [14, 6], "tonneaux du fond": [9, 3], "bureau de la maîtresse de la Halle": [20, 4], "réserve des mèches": [19, 9]},
    description="La Halle aux Huiles, à Port-Lumineux, vue de haut, la nuit, toit ôté, à la lueur de petites lampes à huile : la grande halle, de "
                "grandes dalles claires tachées d'huile, quatre piliers carrés ; le long du mur de l'ouest et du mur de l'est, des jarres d'huile "
                "de terre rouge plus hautes qu'un homme ; deux rangées de tonneaux au nord ; au milieu, la table des mesures, ses brocs et ses "
                "entonnoirs de laiton ; près de la porte, le long comptoir où les allumeurs du Prévôt remplissent leurs bidons, son registre "
                "ouvert, et le râtelier de leurs longues perches. Au nord-est, le bureau de la maîtresse de la Halle, dame Ondine Cassel : un "
                "pupitre couvert de papiers, des étagères, un tapis rouge, le coffre-fort de fer dans l'angle. Au sud-est, la réserve des mèches "
                "et des lanternes de laiton. Au sud, la grande porte, où le Prévôt fait clouer ses contrats côté quai, et les dalles mouillées du "
                "quai des Fanaux.",
    decor=[
        ("murs de la Halle", _walls(_g, but=[(1, 1, 1, 10), (15, 1, 15, 8), (5, 4, 6, 4), (12, 4, 12, 4), (5, 9, 6, 9), (12, 9, 12, 9)]), "de la pierre grise ; sans toit sur l'image"),
        ("jarres d'huile", [[1, 1, 1, 10], [15, 1, 15, 3], [15, 5, 15, 8]],
         "plus hautes qu'un homme, pleines d'huile à lanterne : une jarre brisée (classe d'armure 11, 10 points de vie) répand une flaque glissante sur "
         "trois cases autour (Dextérité difficulté 10 ou À terre) ; l'huile répandue prend feu à la première flamme (deux dés six de feu par tour)"),
        ("piliers de pierre", [[5, 4, 6, 4], [12, 4, 12, 4], [5, 9, 6, 9], [12, 9, 12, 9]], "carrés et massifs : abri total"),
        ("tonneaux d'huile", [[4, 1, 12, 1], [4, 2, 8, 2]], "abri ; on monte dessus ; un tonneau percé fait une flaque comme une jarre"),
        ("table des mesures", [[8, 6, 10, 6]], "des brocs, des entonnoirs et des pintes de laiton"),
        ("comptoir des allumeurs", [[9, 11, 14, 11]], "on saute par-dessus ; on s'abrite derrière"),
        ("râtelier des perches d'allumeur", [[2, 11, 5, 12]], "de longues perches à crochet : une perche est une arme improvisée à allonge"),
        ("étagère, panier et pupitre du bureau", [[18, 1, 19, 1], [22, 1, 22, 1], [19, 3, 21, 3]], ""),
        ("coffre-fort de la Halle", [[21, 5, 22, 5]], "du fer noir, scellé au sol"),
        ("étagères des lanternes et des mèches", [[18, 7, 21, 7], [22, 7, 22, 10], [18, 12, 22, 12]], "des lanternes de laiton, des bobines de mèche"),
        ("caisses de la réserve", [[18, 11, 18, 11], [21, 11, 22, 11]], "on monte dessus"),
        ("quai des Fanaux", [[0, 14, 23, 15]], "des dalles mouillées ; la mer au sud"),
    ],
    sorties=[{"nom": "porte de la Halle", "en": "the Hall door", "cases": [[7, 13], [8, 13]], "vers": "quai_des_fanaux", "dedans": [7, 12]}])
THINGS["halle_aux_huiles"] = [
    thing("porte de la Halle", "porte", (7, 13), etat="ouverte", taille=(2, 1), note="côté quai, les contrats du Prévôt des Lumières y sont cloués"),
    thing("porte du bureau", "porte", (17, 4), etat="ouverte"),
    thing("porte de la réserve", "porte", (17, 9)),
    thing("lampe du comptoir", "lanterne", (11, 12), note="une lampe à huile de laiton"),
    thing("lampe de la table des mesures", "lanterne", (8, 7)),
    thing("chandelle du bureau", "lanterne", (21, 2)),
    thing("coffre-fort de la Halle", "coffre", (21, 5), etat="verrouillé", peint=True, note="la caisse de la Halle : deux cents pièces d'or, et les reçus des contrats payés ; dame Ondine en a la clé"),
    thing("registre des huiles", "livre", (12, 11), peint=True, note="chaque bidon rempli, chaque allumeur, chaque rue ; trois rues des Bas-Quais n'ont plus pris d'huile depuis une semaine"),
]
DOORS += [{"dehors": "quai_des_fanaux", "decor": None, "nom": "porte de la Halle aux Huiles", "en": "the Oil Hall door", "cases": [[2, 4]], "dehors_arrivee": [3, 5],
           "vers": "halle_aux_huiles", "sortie": "porte de la Halle", "dans": "la Halle aux Huiles"}]

# ---- 3. Sel-Gris: the weigh-house of the Salt Fair (foire_aux_sels)
_g = ["########################",
      "#.........oooo.#ooooooo#",
      "#.oooooooooooo.#.ooo...#",
      "#......#...............#",
      "#......#.............oo#",
      "#.ooo.ooo.ooo..#.....oo#",
      "#.ooo.ooo.ooo..#########",
      "#.....ooo......#ooooooo#",
      "#..............#.......#",
      "#oooo..................#",
      "#oooo......oooo#ooooooo#",
      "#oooooo........#.......#",
      "#oooooo........#ooooooo#",
      "#######.################",
      ".........ooooooooooo....",
      "........................"]
L["maison_du_poids"].update(sombre=True, arrivee="porche sous l'auvent", grid=_g,
    zones={"porche sous l'auvent": [7, 14], "seuil de la maison du poids": [7, 12], "salle de la pesée": [9, 9], "sous la grande balance": [5, 8], "poids de bronze": [5, 3],
           "sacs de sel": [5, 9], "table des registres": [12, 11], "bureau de la Peseuse": [19, 4], "archives": [19, 8]},
    description="La maison du poids de Sel-Gris, vue de haut, la nuit, toit ôté, à la lueur des lanternes : tout est de vieilles planches goudronnées "
                "et de grosses poutres. La salle de la pesée : au milieu, la grande balance de la foire, un fléau de chêne sur un poteau massif, un "
                "grand plateau de bronze pendu à chaque bout par des chaînes ; au nord, l'étagère des poids de bronze, du plus gros au plus petit, et "
                "l'armoire aux mesures ; au sud-ouest, des sacs de sel blanc qui attendent la pesée et deux paniers de sel gris ; à l'est, une "
                "table et ses registres. Au nord-est, le bureau de la Peseuse, la maîtresse des poids : des étagères de registres, un pupitre, un "
                "tapis rouge, un coffre de fer dans l'angle. Au sud-est, les archives, trois longs rayonnages de vieux registres et de rouleaux. "
                "Au sud, la porte, puis le porche de planches sous l'auvent et son long banc.",
    decor=[
        ("murs de poutres de la maison du poids", _walls(_g, but=[(7, 3, 7, 4)]), "de grosses poutres goudronnées ; sans toit sur l'image"),
        ("grande balance de la foire", [[7, 3, 7, 4], [6, 5, 8, 7]],
         "le poteau et son socle : on monte sur le socle (terrain difficile) ; le fléau passe au-dessus des têtes. Au pied de la balance, les sauniers affichent leurs contrats"),
        ("plateaux de bronze de la grande balance", [[2, 5, 4, 6], [10, 5, 12, 6]],
         "pendus à hauteur de taille : abri à moitié ; un plateau porte un homme, et la balance penche de son côté"),
        ("étagère des poids de bronze", [[2, 2, 9, 2]], "de la livre au quintal ; un poids de dix livres se lance (un dé six contondant)"),
        ("armoire aux mesures", [[10, 1, 13, 2]], "des boisseaux, des pintes et des mesures étalons scellées"),
        ("sacs de sel blanc et paniers de sel gris", [[1, 9, 4, 12], [5, 11, 6, 12]], "abri ; terrain difficile"),
        ("table des registres", [[11, 10, 14, 10]], ""),
        ("étagères aux registres du bureau", [[16, 1, 22, 1]], "les comptes de la foire, année par année"),
        ("pupitre de la Peseuse", [[17, 2, 19, 2]], ""),
        ("coffre de fer du bureau", [[21, 4, 22, 5]], ""),
        ("rayonnages des archives", [[16, 7, 22, 7], [16, 10, 22, 10], [16, 12, 22, 12]], "trois générations de dettes et de pesées ; le papier brûle vite"),
        ("banc du porche", [[9, 14, 19, 14]], "le banc où l'on attend son tour"),
        ("porche sous l'auvent", [[0, 14, 23, 15]], "des planches mouillées ; la place de la foire au sud"),
    ],
    sorties=[{"nom": "porte du poids", "en": "the weigh-house door", "cases": [[7, 13]], "vers": "foire_aux_sels", "dedans": [7, 12]}])
THINGS["maison_du_poids"] = [
    thing("porte du poids", "porte", (7, 13), etat="ouverte"),
    thing("porte du bureau", "porte", (15, 3), taille=(1, 2), etat="ouverte"),
    thing("porte des archives", "porte", (15, 9)),
    thing("lanterne de la balance", "lanterne murale", (1, 4)),
    thing("lanterne de la salle", "lanterne murale", (14, 7)),
    thing("lanterne du bureau", "lanterne murale", (22, 3)),
    thing("lanterne des archives", "lanterne murale", (22, 9)),
    thing("coffre de fer du bureau", "coffre", (21, 4), etat="verrouillé", peint=True, note="la recette des pesées de la foire : cent quarante pièces d'or en sacs scellés"),
    thing("pupitre de la Peseuse", "bureau", (18, 2), peint=True, note="des reconnaissances de dettes, classées par nom ; l'encre est fraîche"),
    thing("grand livre des pesées", "livre", (12, 10), peint=True, note="chaque sac pesé, son poids, son saunier"),
]
DOORS += [{"dehors": "foire_aux_sels", "decor": "maison du poids : une halle de bois à auvent, un banc sous le porche", "nom": "porte de la maison du poids",
           "en": "the weigh-house door", "cases": [[11, 3]], "dehors_arrivee": [12, 4], "vers": "maison_du_poids", "sortie": "porte du poids", "dans": "la maison du poids"}]

# ---- 4. Fondebrune: a glassblower's workshop (marche_du_verre)
_g = ["########################",
      "#.#######..oooo.#oooooo#",
      "#.#######....oo.#oooooo#",
      "#............oo.#...ooo#",
      "#oo..................oo#",
      "#oo.............#oooooo#",
      "#oo.............########",
      "#oo........oo..o#oooooo#",
      "#o..............#.....o#",
      "###....................#",
      "###........ooo..#oooo.o#",
      "#...oooo........#.....o#",
      "#oo.....oooooooo#.....o#",
      "##################..####",
      "........................",
      "........................"]
_four = [(x, y) for y in range(16) for x in range(24) if ((x + .5 - 8.0) ** 2 + (y + .5 - 6.6) ** 2) ** .5 <= 2.3]
_g = _put(_g, _four, "#")
L["atelier_du_souffleur"].update(sombre=False, arrivee="rue du marché", grid=_g,
    zones={"rue du marché": [18, 14], "boutique": [19, 11], "comptoir": [18, 9], "atelier": [12, 5], "devant le grand four": [11, 4], "four à recuire": [5, 3],
           "petit four": [3, 9], "auge": [14, 4], "établis": [9, 11], "réserve": [18, 3]},
    description="L'atelier du souffleur de verre, à Fondebrune, vue de haut, en plein jour, toit ôté : des murs de basalte noir, des dalles noires "
                "poudrées de cendre et de sable. L'atelier de maîtresse Ermesinde : au milieu, le grand four de fusion, un dôme de brique noirci, "
                "ses trois bouches orange ; le long du mur du nord, le four à recuire, long et bas, sa bouche allumée ; dans le mur de l'ouest, le "
                "petit four à réchauffer ; le marbre d'acier, deux établis de planches couverts de pinces et de cisailles, le râtelier des cannes "
                "de souffleur, l'auge de pierre pleine d'eau, le banc où refroidissent les carafes. Au nord-est, la réserve : du sable pâle dans "
                "des bacs, des sacs de cendre et de potasse, des caisses. Au sud-est, la boutique : un comptoir, des étagères de verre bleu, "
                "vert et ambre, des perles, des coupes ; sa porte donne au sud sur le marché du verre.",
    decor=[
        ("murs de basalte", _walls(_g, but=[(2, 1, 8, 2), (1, 9, 2, 10), *[(x, y, x, y) for x, y in _four]]), "du basalte noir ; sans toit sur l'image"),
        ("grand four de fusion", [[x, y, x, y] for x, y in _four],
         "un dôme de brique brûlant : qui le touche prend deux dés six de feu ; ses bouches crachent parfois des méphites (contrat « Les méphites du four »)"),
        ("four à recuire", [[2, 1, 8, 2]], "long et bas, tiède sur le dessus, brûlant à la bouche"),
        ("petit four à réchauffer", [[1, 9, 2, 10]], "brûlant : un dé six de feu au contact"),
        ("établi de l'ouest", [[1, 4, 2, 7]], "des cannes, des pinces ; un tabouret"),
        ("seau et bois du four", [[1, 8, 1, 8], [1, 12, 2, 12]], ""),
        ("râtelier des cannes de souffleur", [[11, 1, 12, 1]], "de longues cannes de fer creuses : une canne chauffée au rouge est une arme (un dé six de feu en plus)"),
        ("auge de pierre", [[13, 1, 14, 3]], "pleine d'eau pour tremper le verre : de quoi éteindre un feu"),
        ("marbre d'acier", [[11, 7, 12, 7]], "une table d'acier poli où l'on roule le verre chaud"),
        ("établis de planches", [[11, 10, 13, 10], [4, 11, 7, 11]], "des pinces, des cisailles, des fers : on monte dessus"),
        ("planche à outils", [[15, 7, 15, 7]], ""),
        ("banc des carafes qui refroidissent", [[8, 12, 14, 12], [15, 12, 15, 12]], "du verre fragile : qui le renverse fait un tapis d'éclats (terrain difficile, un dé quatre perforant à qui tombe dedans)"),
        ("bacs de sable, sacs de cendre et caisses de la réserve", [[17, 1, 22, 2], [20, 3, 22, 3], [21, 4, 22, 4], [17, 5, 22, 5]], "on monte sur les caisses"),
        ("étagères de verre de la boutique", [[17, 7, 22, 7], [22, 8, 22, 12]], "des carafes bleues, vertes et ambre, des perles, des coupes : tout se brise"),
        ("comptoir de la boutique", [[17, 10, 20, 10]], "on saute par-dessus"),
        ("rue du marché", [[0, 14, 23, 15]], "des dalles de basalte noir"),
    ],
    sorties=[{"nom": "porte de la rue", "en": "the street door", "cases": [[18, 13], [19, 13]], "vers": "marche_du_verre", "dedans": [18, 12]}])
THINGS["atelier_du_souffleur"] = [
    thing("porte de la rue", "porte", (18, 13), etat="ouverte", taille=(2, 1)),
    thing("porte de la réserve", "porte", (16, 4), etat="ouverte"),
    thing("porte de la boutique", "porte", (16, 9), etat="ouverte"),
    thing("bouches du grand four", "brasier", (8, 9), peint=True, note="le feu du grand four, qui ne s'éteint jamais"),
    thing("caisse de perles de couleur", "caisse", (19, 4), note="des perles de verre de toutes les couleurs, triées par teinte : de quoi payer un passeur"),
    thing("coffret de la boutique", "coffre", (19, 11), etat="verrouillé", note="la recette du jour : trente pièces d'argent, et une carafe qui garde l'eau fraîche, mise de côté"),
]
DOORS += [{"dehors": "marche_du_verre", "decor": None, "nom": "porte de l'atelier du souffleur", "en": "the glassblower's door", "cases": [[6, 1]], "dehors_arrivee": [6, 2],
           "vers": "atelier_du_souffleur", "sortie": "porte de la rue", "dans": "l'atelier du souffleur de verre"}]

# ---- 5. Rochebise: the keep's upper floor (chateau_de_rochebise, up the spiral stair)
_g = ["########################",
      "########################",
      "###oooo..oo#.oo..oooo###",
      "###oooo....#.....oooo###",
      "###oooo...o#o.....ooo###",
      "###ooo....o#o........###",
      "###.......o#........o###",
      "###o...........ooo..o###",
      "###o...........ooo..o###",
      "###o.......#........o###",
      "###........#.........###",
      "###........#o........###",
      "###....ooo.#o.ooooo..###",
      "########################",
      "########################",
      "########################"]
L["donjon_de_rochebise"].update(sombre=False, arrivee="palier de l'escalier", grid=_g,
    zones={"palier de l'escalier": [18, 5], "chambre de Sire Bertrand": [6, 8], "cheminée": [4, 8], "porte de la chambre": [11, 8], "salle des gardes": [16, 10],
           "table de guerre": [16, 9], "brasero": [19, 10], "râtelier du nord": [15, 3]},
    description="Le donjon de Rochebise, vu de haut, à l'étage, par un jour gris d'hiver, toit ôté : des murs de pierre grise épais d'un mètre et "
                "demi, percés de meurtrières où la neige est entrée, un plancher de chêne. Au nord-est, l'escalier à vis qui monte du rez-de-chaussée "
                "autour de son noyau de pierre. À l'ouest, derrière un mur de refend percé d'une porte, la chambre de Sire Bertrand : le grand lit "
                "aux couvertures rouges, son coffre au pied, un coffret, un banc-coffre, la cheminée et son petit feu dans le mur de l'ouest, un "
                "tapis rouge, la table à écrire. À l'est, la salle des gardes : la table de guerre et la carte des Crêtes, des râteliers de lances "
                "et d'arbalètes au nord, à l'est et au sud, des tonneaux de carreaux, un brasero de fer plein de braises.",
    decor=[
        ("murs du donjon", _walls(_g), "de la pierre grise de Rochebise, épaisse d'un mètre et demi ; des meurtrières : on tire par là sur la cour ou sur la pente"),
        ("cheminée de la chambre", [[3, 7, 3, 9]], "un petit feu de bûches"),
        ("grand lit de Sire Bertrand", [[3, 2, 6, 4]], "on s'abrite derrière, on monte dessus"),
        ("coffre au pied du lit", [[3, 5, 5, 5]], ""),
        ("coffret et banc-coffre", [[9, 2, 10, 2], [10, 4, 10, 6]], ""),
        ("table à écrire", [[7, 12, 9, 12]], "des lettres de Fort-Gué, où sont partis ses deux fils"),
        ("escalier à vis", [[17, 2, 20, 3], [18, 4, 20, 4]], "il descend au rez-de-chaussée du donjon, et monte au toit (on le joue en paroles) : terrain difficile ; un seul de front"),
        ("râteliers d'armes", [[13, 2, 14, 2], [20, 6, 20, 9], [14, 12, 18, 12]], "des lances, des arbalètes lourdes, des carreaux : un personnage y prend une arme"),
        ("tonneaux de carreaux", [[12, 4, 12, 5], [12, 11, 12, 12]], "abri"),
        ("table de guerre", [[15, 7, 17, 8]], "la carte des Crêtes d'Hiver, des pions de bois : on monte dessus"),
    ],
    sorties=[{"nom": "escalier à vis", "en": "the spiral stair", "cases": [[19, 3]], "vers": "chateau_de_rochebise", "moyen": "escalier", "sens": "bas", "dedans": [18, 5]}])
THINGS["donjon_de_rochebise"] = [
    thing("porte de la chambre", "porte", (11, 7), etat="ouverte", taille=(1, 2)),
    thing("feu de la cheminée", "feu", (3, 8), peint=True),
    thing("brasero de la salle des gardes", "brasier", (19, 11), peint=True, note="du fer plein de braises : renversé, il met le feu au plancher"),
    thing("coffre de Sire Bertrand", "coffre", (4, 5), etat="verrouillé", peint=True, note="sa vieille cotte de mailles, cinquante pièces d'or, l'épée de son père"),
    thing("carte des Crêtes", "livre", (16, 7), etat="ouvert", peint=True, note="les cols, les bergeries et les grottes des Crêtes d'Hiver, de la main de Dame Béatrix"),
]
DOORS += [{"dehors": "chateau_de_rochebise", "decor": "escalier à vis du donjon", "nom": "escalier à vis du donjon", "en": "the keep's spiral stair", "cases": [[21, 2]],
           "dehors_arrivee": [20, 3], "vers": "donjon_de_rochebise", "sortie": "escalier à vis", "dans": "l'étage du donjon", "moyen": "escalier", "sens": "haut"}]

# ---- 6. Griffemont: the castle chapel above the crypt (crypte_de_griffemont, up the chapel stair)
_g = ["###########..###########",
      "###########..###########",
      "#########o....o#########",
      "#########oooooo#########",
      "#########.oooo.#########",
      "#####oooo..........#ooo#",
      "#####oooooo..oooooo..oo#",
      "#####................oo#",
      "#####oooooo..oooooo#.oo#",
      "#####oooooo..oooooo#ooo#",
      "#####..............#####",
      "#####oooooo..oooooo#####",
      "#####oooooo..oooooo#####",
      "#####....o.........#####",
      "###########..###########",
      "###########..###########"]
L["chapelle_de_griffemont"].update(sombre=True, arrivee="nef", grid=_g,
    zones={"nef": [11, 10], "haut de l'escalier de la crypte": [11, 2], "devant l'autel": [9, 4], "banc seigneurial": [6, 5], "sacristie": [20, 7],
           "porte de la cour": [11, 13], "bénitier": [10, 13]},
    description="La chapelle de Griffemont, chapelle du château, vue de haut, la nuit, toit ôté, à la lueur des cierges : une nef de dalles grises, "
                "deux rangées de bancs de chêne sombre, une allée au milieu et un tapis rouge jusqu'à l'autel ; devant, à gauche, le banc "
                "seigneurial sculpté des Griffemont. Au nord, l'abside : l'autel de pierre blanche sous sa nappe rouge, deux grands chandeliers, "
                "deux griffons de pierre assis aux angles ; derrière l'autel, au nord, l'escalier étroit qui descend dans la crypte. Des bannières "
                "rouge et or au griffon sur les murs, des taches de lumière colorée des vitraux sur les dalles. Au sud, la porte de la cour et le "
                "bénitier de pierre ; à l'est, la petite sacristie, son coffre aux ornements et sa grande armoire.",
    decor=[
        ("murs de la chapelle", _walls(_g), "de la pierre grise, des bannières au griffon ; sans toit sur l'image"),
        ("escalier de la crypte", [[11, 0, 12, 1]], "étroit, derrière l'autel : il descend dans la crypte des Griffemont ; un seul de front"),
        ("autel", [[10, 3, 13, 4]], "de la pierre blanche sous une nappe rouge : on monte dessus, on s'abrite derrière"),
        ("griffons de pierre", [[9, 2, 9, 3], [14, 2, 14, 3]], "assis, les ailes repliées : on monte sur leur socle"),
        ("banc seigneurial des Griffemont", [[5, 5, 8, 5]], "du chêne sculpté de griffons, à haut dossier : abri à moitié"),
        ("bancs de la nef", [[5, 6, 10, 6], [13, 6, 18, 6], [5, 8, 10, 9], [13, 8, 18, 9], [5, 11, 10, 12], [13, 11, 18, 12]],
         "terrain difficile ; à genoux derrière un banc, abri à moitié"),
        ("bénitier", [[9, 13, 9, 13]], "une vasque de pierre : de l'eau bénite (une fiole s'y remplit)"),
        ("coffre aux ornements", [[20, 5, 22, 5]], ""),
        ("armoire de la sacristie", [[21, 6, 22, 8]], "des chasubles, des cierges, le calice"),
        ("prie-Dieu et pupitre de la sacristie", [[20, 9, 22, 9]], ""),
        ("porte de la cour", [[11, 14, 12, 14]], "elle donne sur la cour du château ; on la passe en paroles"),
        ("marches du parvis", [[11, 15, 12, 15]], "deux marches qui descendent vers la cour du château"),
    ],
    sorties=[{"nom": "escalier de la crypte", "en": "the crypt stair", "cases": [[11, 0], [12, 0]], "vers": "crypte_de_griffemont", "moyen": "escalier", "sens": "bas",
              "dedans": [11, 2]}])
THINGS["chapelle_de_griffemont"] = [
    thing("porte de la cour", "porte", (11, 14), taille=(2, 1), note="la grande porte de la chapelle, sur la cour du château ; le chapelain la ferme la nuit"),
    thing("cierges de l'autel", "torche", (10, 2), peint=True, note="les deux grands chandeliers"),
    thing("cierges de la nef", "torche", (17, 7), peint=True),
    thing("cierges du banc seigneurial", "torche", (5, 7), peint=True),
    thing("coffre aux ornements", "coffre", (20, 5), peint=True, note="des nappes d'autel brodées, un ostensoir d'argent (cent pièces d'or)"),
]
DOORS += [{"dehors": "crypte_de_griffemont", "decor": "escalier de la chapelle", "nom": "escalier de la chapelle", "en": "the chapel stair", "cases": [[11, 0], [12, 0]],
           "dehors_arrivee": [11, 2], "vers": "chapelle_de_griffemont", "sortie": "escalier de la crypte", "dans": "la chapelle du château", "moyen": "escalier", "sens": "haut"}]

# ---- 7. The rope bridge: the stone toll hut (pont_de_corde)
_g = ["oooooooooooooooooooooooo",
      "oooooooooooooooooooooooo",
      "oooooooooooooooooooooooo",
      "#####################ooo",
      "####....#o#.oo#ooooo#ooo",
      "####.ooo......#ooooo#ooo",
      "ooo#.........o#ooooo#ooo",
      "...#...ooo....#ooo###ooo",
      ".......ooo........###ooo",
      "...#oo........#...###ooo",
      "ooo#oo.....ooo#oo.###ooo",
      "ooo#oo..oo.ooo#oo.###ooo",
      "ooo##################ooo",
      "ooooooooooooooooooooo###",
      "ooooooooooooooooooooo###",
      "ooooooooooooooooooooo###"]
L["cabane_du_peage"].update(sombre=False, arrivee="seuil de la cabane", grid=_g,
    zones={"seuil de la cabane": [4, 8], "sentier du pont": [1, 8], "salle du péage": [10, 9], "âtre": [9, 5], "coffre des péagers": [11, 5], "appentis": [16, 8],
           "stalle de la mule": [17, 5], "neige derrière la cabane": [10, 1], "neige au sud": [10, 14]},
    description="La cabane du péage, au bout du pont de corde, vue de haut, par un jour froid, toit d'ardoise ôté : des murs épais de pierre brute, "
                "de la neige et des rochers tout autour ; à l'ouest, le sentier boueux qui vient du pont entre par la seule porte. La salle : de la "
                "terre battue et des dalles, l'âtre de pierre et son petit feu dans le mur du nord, des capes pendues aux patères et un banc, le "
                "coffre des péagers dans l'angle, une table grossière et deux tabourets, deux paillasses de paille sous des couvertures grises, la "
                "barrière rayée du péage couchée le long du mur. À l'est, derrière un mur percé d'une porte, l'appentis : la stalle de la mule "
                "pleine de paille, une cloison de planches, un gros tas de bûches fendues, des sacs d'avoine.",
    decor=[
        ("murs de pierre de la cabane", _walls(_g, but=[(8, 4, 8, 4), (10, 4, 10, 4), (18, 7, 19, 11), (0, 3, 2, 5), (21, 13, 23, 15)]), "de la pierre brute ; sans toit sur l'image"),
        ("âtre", [[8, 4, 10, 4]], "un petit feu de bûches sous la hotte"),
        ("patères et banc", [[5, 5, 7, 5]], "des capes, des bonnets, une corne d'appel"),
        ("coffre des péagers", [[12, 4, 13, 4]], ""),
        ("tabouret", [[13, 6, 13, 6]], ""),
        ("table de la salle", [[7, 7, 9, 8]], "grossière : on monte dessus, on la renverse pour s'abriter"),
        ("paillasses", [[4, 9, 5, 11], [11, 10, 13, 11]], "de la paille sous des couvertures grises"),
        ("banc du mur du sud", [[8, 11, 9, 11]], ""),
        ("stalle de la mule et sa cloison", [[15, 4, 19, 6], [15, 7, 17, 7]], "de la paille épaisse : terrain difficile ; on enjambe la cloison"),
        ("tas de bûches", [[18, 7, 19, 11]], "haut comme un homme : abri total ; on y grimpe pour passer sur le toit (Athlétisme difficulté 10)"),
        ("sacs d'avoine", [[15, 10, 16, 11]], "abri à moitié"),
        ("neige profonde autour de la cabane", [[0, 0, 23, 2], [21, 3, 23, 12], [0, 6, 2, 6], [0, 10, 2, 12], [0, 13, 20, 15]], "terrain difficile ; au-delà, le bord de la gorge"),
        ("rochers sous la neige", [[0, 3, 2, 5], [21, 13, 23, 15]], "abri total"),
        ("sentier du pont", [[0, 7, 2, 9]], "de la boue et de la neige fondue ; il mène au pont de corde, à l'ouest"),
    ],
    sorties=[{"nom": "porte de la cabane", "en": "the hut door", "cases": [[3, 8]], "vers": "pont_de_corde", "dedans": [4, 8]}])
THINGS["cabane_du_peage"] = [
    thing("porte de la cabane", "porte", (3, 8), etat="ouverte", note="une porte de planches épaisses, une barre pour la fermer de l'intérieur"),
    thing("porte de l'appentis", "porte", (14, 8), etat="ouverte"),
    thing("feu de l'âtre", "feu", (9, 4), peint=True),
    thing("coffre des péagers", "coffre", (12, 4), peint=True, note="leurs affaires : du lard, une gourde d'eau-de-vie, une corde de quinze mètres, un grappin"),
    thing("paillasse de l'ouest", "paillasse", (4, 9), peint=True),
    thing("paillasse de l'est", "paillasse", (11, 10), peint=True),
]
DOORS += [{"dehors": "pont_de_corde", "decor": "cabane de péage en pierre, toit d'ardoise", "nom": "porte de la cabane du péage", "en": "the toll hut door", "cases": [[20, 9]],
           "dehors_arrivee": [19, 9], "vers": "cabane_du_peage", "sortie": "porte de la cabane", "dans": "la cabane du péage"}]

# ---- 8. Pré-sur-Sauvelle: farmer Gervais's barn and leaning house (ferme_avalee)
_g = ["########################",
      "##oo......###ooooooooo##",
      "##oo....oo###ooooooooo##",
      "##oo...ooooo#o.......o##",
      "##oo....oooo####.#######",
      "##...ooooooo#.....#o#.##",
      "##...ooooo..#........o##",
      "##..........#o........##",
      "##ooo..o....#ooooo....##",
      "##..o..o....#o.......o##",
      "##..o..o.ooo#o.......o##",
      "##..o..o.ooo#........o##",
      "##..o..o.ooo#.........##",
      "#####..##########..#####",
      "........................",
      "........................"]
L["ferme_de_gervais"].update(sombre=False, arrivee="cour de la ferme", grid=_g,
    zones={"cour de la ferme": [10, 14], "grange": [6, 9], "racines du chêne": [8, 3], "tas de foin": [2, 2], "stalles": [2, 10], "salle de la maison": [17, 7],
           "âtre": [19, 6], "laiterie": [18, 3], "lit clos": [20, 10], "échelle de l'étage": [21, 7]},
    description="La ferme de Gervais, vue de haut, un matin d'automne, toits de chaume ôtés : à l'ouest, la grange, de la terre battue et de la vieille "
                "paille, un grand tas de foin dans l'angle, la charrette au milieu, l'échelle du fenil contre le mur, deux stalles de planches "
                "pleines de paille, des sacs de grain ; dans l'angle nord-est, les racines du vieux chêne ont crevé le sol et soulevé les planches "
                "autour d'une souche ; sa large porte donne au sud. À l'est, la maison qui penche : un vieux plancher fendu d'une longue lézarde, "
                "l'âtre et son feu dans le mur du nord, une longue table entre deux bancs, le lit clos dans l'angle, l'échelle qui monte à l'étage "
                "où la famille s'est réfugiée ; au nord, derrière un mur percé d'une porte, la laiterie, ses fromages, ses cruches, la baratte et "
                "le rouet. Au sud, la terre de la cour, semée de feuilles rouges.",
    decor=[
        ("murs de pierre de la ferme", _walls(_g, but=[(10, 1, 11, 2), (18, 5, 20, 5)]), "de la pierre et du torchis ; sans toit sur l'image"),
        ("souche du chêne", [[10, 1, 11, 2]], "le vieux chêne a poussé en une nuit à travers le mur : on ne passe pas"),
        ("racines du chêne et planches soulevées", [[8, 2, 9, 2], [7, 3, 11, 3], [8, 4, 11, 4], [10, 5, 11, 5]],
         "terrain difficile ; une racine peut saisir une cheville (Dextérité difficulté 12 ou Entravé)"),
        ("tas de foin", [[2, 1, 3, 4]], "on s'y cache ; on y tombe sans se faire mal"),
        ("charrette", [[5, 5, 9, 6]], "abri ; on monte dessus"),
        ("stalles de planches", [[2, 8, 4, 8], [4, 9, 4, 12], [7, 8, 7, 12]], "des cloisons qu'on enjambe"),
        ("sacs de grain", [[9, 10, 11, 12]], "abri ; terrain difficile"),
        ("étagères de la laiterie", [[13, 1, 13, 3], [14, 1, 17, 2]], "des fromages, des cruches de lait, des pots de beurre"),
        ("baratte, rouet et cruche", [[18, 1, 21, 2], [21, 3, 21, 3]], ""),
        ("âtre de la maison", [[18, 5, 20, 5]], "un feu de bois"),
        ("banc du mur", [[13, 7, 13, 10]], ""),
        ("table de la maison", [[14, 8, 17, 8]], "longue, entre deux bancs : on monte dessus"),
        ("étagère et lit clos", [[21, 6, 21, 6], [21, 9, 21, 11]], "le lit clos de Gervais : on s'y cache"),
        ("lézarde du plancher", [[14, 11, 20, 11]], "la maison penche un peu plus à chaque round du combat"),
        ("cour de la ferme", [[0, 14, 23, 15]], "de la terre battue et des feuilles rouges"),
    ],
    sorties=[{"nom": "porte de la grange", "en": "the barn door", "cases": [[5, 13], [6, 13]], "vers": "ferme_avalee", "dedans": [5, 12]},
             {"nom": "porte de la maison", "en": "the farmhouse door", "cases": [[17, 13], [18, 13]], "vers": "ferme_avalee", "dedans": [17, 12]}])
THINGS["ferme_de_gervais"] = [
    thing("porte de la grange", "porte", (5, 13), etat="ouverte", taille=(2, 1)),
    thing("porte de la maison", "porte", (17, 13), etat="ouverte", taille=(2, 1)),
    thing("porte de la laiterie", "porte", (16, 4), etat="ouverte"),
    thing("feu de l'âtre", "feu", (19, 5), peint=True),
    thing("échelle du fenil", "echelle", (2, 6), peint=True, note="elle monte au fenil, sous le chaume : on y voit toute la cour par les trous du toit"),
    thing("échelle de l'étage", "echelle", (21, 7), peint=True, note="elle monte à l'étage, où la famille de Gervais s'est barricadée ; retirée, plus personne ne monte"),
    thing("lit clos de Gervais", "lit", (21, 9), peint=True),
    thing("panier à cuillères", "sac", (15, 2), etat="vidé", note="vide : les lutins ont volé toutes les cuillères ; on en retrouve une plantée dans le foin"),
]
DOORS += [
    {"dehors": "ferme_avalee", "decor": "grande grange au toit de chaume", "nom": "porte de la grange", "en": "the barn door", "cases": [[6, 6], [7, 6]], "dehors_arrivee": [6, 7],
     "vers": "ferme_de_gervais", "sortie": "porte de la grange", "dans": "la grange de Gervais"},
    {"dehors": "ferme_avalee", "decor": "maison qui penche, toit de chaume", "nom": "porte de la maison", "en": "the farmhouse door", "cases": [[15, 6]], "dehors_arrivee": [15, 7],
     "vers": "ferme_de_gervais", "sortie": "porte de la maison", "dans": "la maison de Gervais"},
]

# ---- 9. The moor of the barrows: inside the great barrow (lande_des_tertres)
_g = ["########################",
      "###########..###########",
      "###########..###########",
      "#######.#......#o#######",
      "#######...oooo..o.######",
      "######....oooo..o.######",
      "######ooo#....#ooo######",
      "#######..#....#..#######",
      "###########..###########",
      "###oo...###..###.....###",
      "###oo...###..###ooooo###",
      "###o.............oooo###",
      "###o..o.###..###.oooo###",
      "###########..###########",
      "###########..###########",
      "###########..###########"]
L["tertre_des_rois"].update(sombre=True, sans_feu=True, arrivee="entrée du tertre", grid=_g,
    zones={"entrée du tertre": [11, 14], "couloir": [11, 10], "chambre du roi": [11, 6], "devant la bière": [9, 5], "harpe de bronze": [17, 4], "chaudrons": [7, 7],
           "sous le puits de lumière": [11, 1], "caveau des urnes": [5, 10], "caveau du char": [16, 11]},
    description="Le tertre des Rois, le grand tertre de la lande, vu de haut, dans le noir, la terre et les dalles du toit ôtées : de vieilles pierres "
                "grises et de la terre tassée. Au sud, la porte de pierre ouvre sur un couloir étroit bordé de grandes dalles dressées ; à mi-chemin, "
                "par deux passages bas, deux caveaux : à l'ouest, des urnes funéraires de terre cuite fendues et des ossements ; à l'est, un petit "
                "char à deux roues effondré, une roue brisée, un bouclier de bronze. Au nord, la grande chambre ronde, cerclée de pierres dressées "
                "gravées de spirales : au milieu, sur une bière de pierre, le squelette d'un roi ancien, une couronne de bronze vert sur le crâne, une "
                "épée sur la poitrine ; à côté, une grande harpe de bronze sur son pied, verte d'âge ; des chaudrons de bronze, un collier d'ambre "
                "rompu, des os épars. Tout au fond, un boyau étroit monte vers le ciel : un rai de jour gris tombe par là, et le vent de la lande "
                "fait chanter les cordes de la harpe les nuits sans lune.",
    decor=[
        ("terre et dalles du tertre", _walls(_g, but=[(11, 0, 12, 0), (8, 2, 8, 3), (10, 1, 10, 2), (13, 1, 13, 2), (15, 2, 15, 3), (6, 3, 6, 4), (9, 6, 9, 7), (14, 6, 14, 7),
                                                       (10, 8, 10, 10), (13, 8, 13, 10)]), "de la terre tassée et de grosses pierres"),
        ("puits de lumière", [[11, 0, 12, 0]], "un boyau étroit qui monte jusqu'à l'herbe de la butte : trop étroit pour un homme, assez pour un chat ou le vent"),
        ("pierres dressées aux spirales", [[8, 2, 8, 3], [10, 1, 10, 2], [13, 1, 13, 2], [15, 2, 15, 3], [6, 3, 6, 4]],
         "hautes comme deux hommes, gravées de spirales : abri total ; Arcanes ou Histoire difficulté 13 : les marques d'un peuple d'avant le royaume"),
        ("dalles dressées du couloir", [[9, 6, 9, 7], [14, 6, 14, 7], [10, 8, 10, 10], [13, 8, 13, 10]], "on ne passe qu'à deux de front entre elles"),
        ("bière du roi", [[10, 4, 13, 5]],
         "le roi couché, sa couronne de bronze vert (cinquante pièces d'or), son épée rongée ; qui touche à la couronne réveille ce qui dort ici (au choix du MJ : un nécrophage, des ombres)"),
        ("harpe de bronze", [[16, 3, 16, 5]], "verte d'âge, haute comme un homme : ses cordes chantent quand le vent descend par le puits de lumière ; c'est le chant qu'on entend sous la terre"),
        ("chaudrons de bronze", [[6, 6, 8, 6], [15, 6, 17, 6]], "abri à moitié ; des cendres et des os de bêtes au fond"),
        ("urnes funéraires", [[3, 9, 4, 10], [3, 11, 3, 12], [6, 12, 6, 12]], "des cendres, des perles d'ambre ; abri à moitié"),
        ("char effondré, roue et bouclier", [[16, 10, 20, 10], [17, 11, 20, 12]], "terrain difficile ; le bouclier de bronze se porte encore (un bouclier ordinaire, ancien)"),
    ],
    sorties=[{"nom": "porte de pierre", "en": "the stone door", "cases": [[11, 15], [12, 15]], "vers": "lande_des_tertres", "dedans": [11, 14]}])
THINGS["tertre_des_rois"] = [
    thing("bière du roi", "tombeau", (10, 4), taille=(4, 2), peint=True, note="le roi des Tertres et sa couronne de bronze vert"),
    thing("collier d'ambre rompu", "sac", (12, 6), note="des perles d'ambre éparpillées : trente pièces d'or à Aigueport, si on les ramasse toutes"),
]
DOORS += [{"dehors": "lande_des_tertres", "decor": "porte de pierre du grand tertre", "nom": "porte de pierre du grand tertre", "en": "the great barrow's stone door",
           "cases": [[5, 5]], "dehors_arrivee": [5, 6], "vers": "tertre_des_rois", "sortie": "porte de pierre", "dans": "le grand tertre"}]

# the walls of these interiors name a building: their inside is this very map
MARKS = {"chapelle_de_griffemont": {"murs de la chapelle": "ici"}, "donjon_de_rochebise": {"murs du donjon": "ici"}, "halle_aux_huiles": {"murs de la Halle": "ici"}}
