"""The six battle maps of the Val-Royal (DND-nxg, phase B): the outer bailey of Hautemure, the Bramble Den, Corbelle's keep and crypt,
Fort-Gué and the Greyiron mines. Planned in data/monde/regions/val-royal-maps.json; here a colour-block sketch of each planned grid, painted
over by an image editing model in the realistic aerial style of the family's maps (Gemini 3 Pro image edit, as tools/repaint_realistic.py),
then the grid, the zones and the scenery written by looking at the paint. The things that change are laid by tools/build_map_objects.py.
Grid: "." free, "#" wall, "o" climbable / difficult, "~" water, "x" void.
Usage: python tools/build_val_royal_maps.py sketch [place ...]     -> runtime/val_royal/sketch_<place>.png
       python tools/build_val_royal_maps.py paint place ...        -> runtime/val_royal/<place>.jpg (one paid call each, ~0.15 USD)
       python tools/build_val_royal_maps.py keep place ...         -> web/art/map_<place>.jpg (+ .prompt.txt)
       python tools/build_val_royal_maps.py covers [name ...]      -> web/art/aventure_<name>.jpg (+ .prompt.txt), the four one-shots' covers (FLUX)
       python tools/build_val_royal_maps.py build place ...        -> data/maps/<place>.json     then python tools/build_map_objects.py place ...
       (build and keep want their places by name: a build rewrites the map whole, without its things)"""
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runtime" / "val_royal"
ART = ROOT / "web" / "art"
COLS, ROWS, C = 24, 16, 64
MODEL = "fal-ai/gemini-3-pro-image-preview/edit"

HEAD = ("This picture is a rough colour-block plan of a tabletop battle map seen straight from above, 24 squares wide and 16 squares high. "
        "Turn it into a realistic aerial photograph taken straight down from above (90 degrees, no perspective, no horizon), a photorealistic "
        "top-down battle map. Keep the plan exactly: every wall, room, doorway, path, water edge and object stays at the same place, with the "
        "same size and the same outline as its block in the plan. The darkest blocks are walls: thick masonry seen from its top; the roofs are "
        "removed, so the floor of every room is visible. Doorways and gateways are plain openings in the walls, with no door leaf and no gate "
        "painted in them. Real materials with their age and wear, moss, dirt, cracks, stains, natural light and soft shadows. ")
TAIL = " No people, no animals, no chests, no text, no letters, no grid lines, no frame, no border."

COVER = ("Wide cinematic illustration for a fantasy tabletop adventure cover, hand-painted digital painting, moody atmospheric, high detail, "
         "no text, no title, no letters, no border. ")
COVERS = {          # the four one-shots' card covers, as tools/gen_oneshot_art.py makes them
    "unique-sceau-de-hautemure": "The courtyard of a royal castle on a bright festival morning, blue and silver banners and garlands strung between grey stone "
                                 "walls, an old queen in a grey gown leaning on a cane at the top of the keep's steps, in the foreground a small page boy in "
                                 "blue livery holding a great golden royal seal on a velvet cushion, a fat rat sitting on a wheel of cheese beside him, a "
                                 "cheerful crowd, warm golden light, storybook fantasy painting",
    "unique-chasse-du-cerf-blanc": "A huge snow-white stag with antlers like a winter tree standing in a shaft of moonlight in an ancient autumn forest of red "
                                   "and gold oaks, a riderless saddled horse and a fallen hunting horn in the foreground, yellow wolf eyes between the dark "
                                   "trunks, far behind a wall of black thorns and a faint green witch fire, epic fantasy painting",
    "unique-veilleurs-de-corbelle": "A fire-blackened ruined castle keep on a hill at night under a pale full moon, pale ghostly soldiers in black and silver "
                                    "standing guard on its broken battlements, a great flock of ravens wheeling above, a torn banner with a raven, cold "
                                    "white mist flowing down the hill toward a small sleeping village with watermills, epic fantasy painting",
    "unique-siege-de-fort-gue": "A small grey stone castle and a stone bridge with a two-towered barbican over a wide river at grey dawn, on the muddy far "
                                "bank a horde of hobgoblin warriors with red banners, siege ladders and a battering ram under a roof of hides, a hill giant "
                                "with a club towering behind them, a wyvern circling in the sky, a handful of defenders with crossbows on the battlements, "
                                "campfire smoke, epic fantasy painting",
}

L = {}

# ================= the sketches: the planned grids, and what is drawn on them =================
# ops: ("r", colour, x0, y0, x1, y1) a rectangle in squares (x1, y1 excluded) ; ("d", colour, cx, cy, rx[, ry]) a disc

L["basse_cour_de_hautemure"] = {
    "sketch": ["###########..###########",
               "#.....#####..#####.....#",
               "#.....#..........#.....#",
               "#.....#..........#.....#",
               "#.....#..........#.....#",
               "####.##..........##.####",
               "#......................#",
               "#......................#",
               "######.........ooooooo.#",
               "#..............o.....o.#",
               "#.o.o................o.#",
               "#.o.o..........o.....o.#",
               "#..............ooooooo.#",
               "######.................#",
               "###########..###########",
               "###########..###########"],
    "pal": {"#": (62, 62, 66), ".": (150, 144, 132), "o": (110, 76, 44)},
    "ops": [("r", (205, 200, 186), 1, 1, 6, 5), ("r", (240, 225, 150), 2.2, 1.1, 3.8, 1.9), ("r", (120, 80, 45), 1.3, 2.9, 2.9, 3.3), ("r", (120, 80, 45), 3.5, 2.9, 5.1, 3.3),
            ("r", (120, 80, 45), 1.3, 3.8, 2.9, 4.2), ("r", (120, 80, 45), 3.5, 3.8, 5.1, 4.2),
            ("r", (172, 112, 82), 18, 1, 23, 5), ("r", (235, 130, 40), 21.2, 1.0, 22.9, 1.8), ("r", (110, 72, 40), 18.6, 2.7, 20.6, 3.5), ("d", (100, 66, 36), 22.4, 4.3, .35),
            ("d", (100, 66, 36), 21.6, 4.4, .35),
            ("r", (188, 186, 180), 8, 2, 16, 3), ("r", (176, 174, 168), 8, 3, 16, 4), ("r", (164, 162, 156), 8, 4, 16, 5), ("r", (60, 90, 190), 9.2, 1.1, 10.8, 1.9),
            ("r", (60, 90, 190), 13.2, 1.1, 14.8, 1.9),
            ("r", (196, 174, 96), 1, 9, 5, 13), ("r", (90, 60, 34), 1, 10.9, 4.2, 11.1), ("r", (90, 60, 34), 2.9, 9, 3.1, 13),
            ("r", (204, 184, 134), 16, 9, 21, 12), ("d", (225, 200, 110), 17.5, 9.6, .38), ("d", (225, 200, 110), 19.4, 11.3, .38), ("r", (80, 56, 36), 20.1, 9.2, 20.8, 10.2),
            ("d", (178, 176, 172), 10, 8, 1.0), ("d", (30, 48, 70), 10, 8, .55),
            ("r", (206, 176, 84), 6.1, 10.1, 7.9, 10.9), ("r", (190, 60, 50), 7.1, 12.1, 7.9, 12.9), ("r", (60, 110, 180), 16.1, 13.1, 16.9, 13.9), ("r", (100, 66, 36), 8.1, 13.6, 9.2, 13.95),
            ("r", (126, 120, 110), 11, 14, 13, 16), ("r", (126, 120, 110), 11, 0, 13, 2)],
    "prompt": "The outer bailey of a royal castle on a bright festival morning, grey stone curtain walls all round, cobblestones. Bottom middle: the "
              "gate passage through a thick gatehouse. Top middle: a wide flight of pale stone steps (the three light grey bands) up to the keep's great "
              "doorway, a blue and silver banner (blue blocks) hanging on the wall on each side of it. Top left room: a small chapel with a pale stone "
              "floor, an altar with candles against its top wall (yellow block) and four wooden benches. Top right room: the castle kitchens with a "
              "terracotta tile floor, a big hearth with a fire in the top right corner (orange block), a long wooden table and two barrels. On the "
              "left, the straw-yellow block: open-fronted wooden stables with four horse stalls divided by low plank partitions, hay on the floor. On "
              "the right, the sand-coloured block inside the brown line: a practice yard of sand enclosed by a low wooden fence, open on its left side, "
              "with two straw training dummies and a weapon rack. In the middle of the yard: a round stone well. Also in the yard: a hay cart "
              "(yellow-brown block), two small market stalls with striped awnings (red block, blue block), a wooden notice board near the gate, "
              "garlands and pennants strung across the yard.",
}

L["antre_de_la_ronce"] = {
    "sketch": ["oooooooooooooooooooooooo",
               "oooooooooooooooooooooooo",
               "oo....##......#######.oo",
               "oo###.##......#.....#.oo",
               "oo#.......##..#.....#.oo",
               "oo###.....##..#.....#.oo",
               "oo............#.....#.oo",
               "oo............###.###.oo",
               "oo###......oo.........oo",
               "oo#........oo.........oo",
               "oo###............~~~~~oo",
               "oo...............~~~~~oo",
               "oo...............~~~~~oo",
               "oo...............~~~~~oo",
               "oooooooooo....oooooooooo",
               "oooooooooo....oooooooooo"],
    "pal": {"#": (58, 44, 34), ".": (78, 72, 48), "o": (22, 34, 24), "~": (10, 14, 24)},
    "ops": [("r", (98, 84, 58), 10, 11, 14, 16), ("r", (112, 96, 70), 15, 3, 20, 7), ("r", (60, 110, 60), 15.1, 3.1, 15.9, 4.9), ("r", (70, 50, 36), 19.1, 3.1, 19.9, 4.6),
            ("d", (20, 20, 22), 12, 9, 1.0), ("d", (90, 255, 120), 12, 9, .6), ("d", (200, 196, 180), 7, 3, .8), ("d", (200, 196, 180), 11, 5, .8),
            ("r", (40, 60, 34), 2, 3, 5, 6), ("r", (96, 88, 62), 3, 4, 5, 5), ("r", (40, 60, 34), 2, 8, 5, 11), ("r", (96, 88, 62), 3, 9, 5, 10),
            ("d", (10, 14, 24), 19.5, 12, 2.6, 2.1)],
    "prompt": "A hollow deep in an old forest at night, lit by a green witch fire; dim, but every part of the map stays readable. All round the edges "
              "(the black-green band): walls of thick black brambles with long thorns, with one narrow earth path coming in at the bottom middle. "
              "Ground of dark earth, dead leaves and mushrooms. In the middle: a big black iron cauldron over a fire of bright green flames, "
              "throwing green light around. Top right, the brown walls: a crooked hut of bark and bones with its roof removed, one doorway in the "
              "middle of its bottom wall; inside, a bed of moss (green block) and a shelf of jars (dark block). On the left, the two dark green "
              "squares: two empty cages woven of living thorny brambles, each about three squares wide, each with an opening on its right side. "
              "Top left, the two pale discs: two twisted dead trees seen from above, leafless, with ribbons, antlers and bones hanging from their "
              "branches. Bottom right: a still black pool with reeds on its bank.",
}

L["donjon_de_corbelle"] = {
    "sketch": ["##########..############",
               "##########..############",
               "##.....#......#.......##",
               "##.....#......#.......##",
               "##.....#......#.......##",
               "#####.##......#.......##",
               "#oo...........#.......##",
               ".oo...........#.......##",
               ".oo....##.....#.......##",
               ".oo....##.....#.########",
               "#oo....................#",
               "#......................#",
               "#..oooo.........oooo...#",
               "#..oooo.........oooo...#",
               "#......................#",
               "###########..###########"],
    "pal": {"#": (34, 32, 32), ".": (84, 88, 82), "o": (120, 116, 108)},
    "ops": [("r", (100, 74, 52), 15, 2, 22, 9), ("r", (128, 124, 116), 20, 7, 22, 9), ("r", (86, 80, 76), 2, 2, 7, 5), ("r", (70, 56, 44), 2.1, 2.1, 3.9, 2.9),
            ("r", (70, 56, 44), 2.1, 3.4, 3.9, 4.2), ("d", (150, 148, 142), 8, 9, 1.0), ("d", (16, 20, 28), 8, 9, .55),
            ("r", (74, 52, 34), 12.6, 11.7, 14.2, 12.0), ("r", (74, 52, 34), 12.8, 11.7, 13.1, 12.9), ("r", (40, 40, 60), 9.4, 12.2, 10.0, 13.4),
            ("r", (96, 100, 92), 10, 0, 12, 2), ("r", (60, 50, 44), 11, 15, 13, 16)],
    "prompt": "The bailey of a ruined, fire-blackened castle at night under a pale moon; dim, but every part of the map stays readable. Soot-stained "
              "curtain walls all round, weeds and nettles between the flagstones, scorched rubble, a faint pale ground mist. Bottom middle: a burnt "
              "gateway with charred remains of doors. In the left wall: a wide breach, with tumbled stones spreading inside (the light grey strip "
              "along the left). Top right, the brown block: the great square keep, roofless, its floor of old blackened planks, fallen stones in its "
              "bottom right corner (light grey), one doorway in its bottom wall near its left end. Top left room: the ruined barracks, roof fallen "
              "in, two rotten bunks against its left wall, one doorway in its bottom wall. Top middle: a small arched doorway through the north "
              "wall. Left of centre: a round stone well. In the lower yard: a wooden gibbet, a torn black-and-silver banner on a pole, and two "
              "patches of scorched rubble (the light grey blocks).",
}

L["crypte_de_corbelle"] = {
    "sketch": ["###########..###########",
               "###########..###########",
               "###########..###########",
               "###########..###########",
               "####................####",
               "####................####",
               "#.....#...#..#...#..#..#",
               "#...................#..#",
               "#...................#..#",
               "#ooo................#..#",
               "#ooo..#...#..#...#..#..#",
               "#ooo................####",
               "####................####",
               "####......####......####",
               "####................####",
               "########################"],
    "pal": {"#": (24, 24, 30), ".": (72, 74, 84), "o": (112, 108, 100)},
    "ops": [("r", (104, 104, 110), 11, 0, 13, 1), ("r", (92, 92, 98), 11, 1, 13, 2), ("r", (80, 80, 86), 11, 2, 13, 3), ("r", (72, 72, 78), 11, 3, 13, 4),
            ("r", (168, 166, 160), 7.1, 7.15, 8.9, 7.85), ("r", (168, 166, 160), 14.1, 7.15, 15.9, 7.85), ("r", (168, 166, 160), 7.1, 9.15, 8.9, 9.85),
            ("r", (168, 166, 160), 14.1, 9.15, 15.9, 9.85),
            ("r", (96, 98, 108), 8, 12, 16, 15), ("r", (235, 235, 230), 10, 13, 14, 14),
            ("r", (86, 80, 72), 1, 6, 4, 9), ("r", (70, 64, 58), 21, 6, 23, 11)],
    "prompt": "A noble family's crypt under a ruined keep, in the dark, lit by a few cold blue candles; dim, but every part of the map stays readable. "
              "Top middle: a narrow stone stair coming down (the grey bands) into a long vaulted hall with a floor of big grey flagstones. In the "
              "hall: eight thick square stone columns (the dark squares, in two rows of four), and between them four stone tombs with a carved "
              "knight lying on each lid (the four light grey blocks). On the left: an ossuary alcove with skulls in wall niches, its bottom corner "
              "collapsed into fallen stones (the light grey block). Bottom middle: a raised stone dais (the lighter floor) with the long tomb of a "
              "lady carved in white stone (the white block), a small stone raven at her feet. On the right, behind a plain wall with no doorway at "
              "all: a small closed vault room with a dusty floor. Cobwebs, dust, dead leaves blown down the stairs.",
}

L["fort_gue"] = {
    "sketch": ["########################",
               "#...............#......#",
               "#......................#",
               "#...............########",
               "#ooooooooo....ooooooooo#",
               "##..######....##########",
               "~~~~~~~~~~....~~~~~~~~~~",
               "~~~~~~~~~~....~~~~~~~~~~",
               "~~~~~~~~~~....~~~~~~~~~~",
               "~~~~~~~~~~....~~~~~~~~~~",
               "~~~~~~~###....###~~~~~~~",
               ".......###....###.......",
               "........................",
               "...ooo............ooo...",
               "...ooo............ooo...",
               "........................"],
    "pal": {"#": (66, 66, 70), ".": (128, 124, 116), "o": (168, 164, 154), "~": (58, 92, 112)},
    "ops": [("r", (98, 82, 60), 0, 11, 24, 16), ("r", (112, 102, 86), 10, 12, 14, 16), ("r", (196, 190, 172), 10, 4, 14, 12),
            ("r", (40, 40, 44), 9.9, 6, 10.0, 10), ("r", (40, 40, 44), 14.0, 6, 14.1, 10),
            ("d", (66, 66, 70), 8.4, 11, 1.6), ("d", (66, 66, 70), 15.6, 11, 1.6),
            ("r", (150, 118, 84), 17, 1, 23, 3), ("r", (110, 76, 44), 3, 13, 6, 15), ("r", (110, 76, 44), 18, 13, 21, 15),
            ("r", (86, 56, 34), 11.15, 12.6, 12.85, 14.7),
            ("r", (120, 84, 50), 2.1, 6.1, 2.9, 7.6), ("r", (120, 84, 50), 3.1, 6.1, 3.9, 7.6), ("d", (40, 34, 30), 5.5, 2.5, .4), ("d", (40, 34, 30), 6.4, 2.5, .4),
            ("d", (190, 160, 60), 15.5, 1.5, .35), ("r", (90, 64, 40), 9.1, 3.1, 9.9, 3.9), ("r", (140, 134, 122), 2, 5, 4, 6)],
    "prompt": "A small grey stone castle guarding a bridge, at grey dawn, a light mist on the water. Across the middle of the picture a wide deep river "
              "flows from left to right (the blue band). The pale stone band in the middle is one straight roadway, exactly as wide as in the plan "
              "(four squares, one sixth of the picture's width) from top to bottom: it leaves the courtyard through a gateway in the curtain wall, "
              "crosses the river as a very wide flat stone bridge with NO parapet, no railing and no side walls (its paving stops flush at the water "
              "on both sides), then passes between the two round towers of a barbican (the two dark discs: two solid round stone towers with "
              "crenellated tops, standing apart, nothing built across the roadway between them, the gateway between them wide open), and goes on "
              "as a muddy road to the bottom edge. Above the river, on the north bank: the castle courtyard of cobblestones, closed along the river "
              "by a thick curtain wall with a wall-walk and crenellations just behind it (the lighter band), and a small water gate near its left "
              "end with two rowing boats moored on the river just below it (brown blocks). In the courtyard: two black barrels of pitch, a wooden "
              "winch with a chain beside the gateway, an alarm bell on a post (yellow disc), and top right a guard hall with a plank floor (the "
              "brown room), its doorway on its left wall. Below the river, the south bank: trampled muddy fields, two wooden siege mantlets (the "
              "brown blocks left and right), and on the muddy road, well below the towers, a battering ram on wheels under a roof of wet hides, "
              "pointing up at the gateway (the long dark brown block).",
}

L["mines_de_gris_fer"] = {
    "sketch": ["########################",
               "##############......####",
               "###.....######......####",
               "###.....######......####",
               "###.....###xx#......#..#",
               "####...####xx#.#..#.#..#",
               "####...####xx..........#",
               "####................#..#",
               "####...####xx.......#..#",
               "####...####xx##..#######",
               "####...####xx##........#",
               "####...########..~~~~~~#",
               "###..............~~~~~~#",
               "#................~~~~~~#",
               "#...#############~~~~~~#",
               "#...####################"],
    "pal": {"#": (44, 42, 44), ".": (96, 92, 90), "~": (12, 18, 30), "x": (4, 4, 6)},
    "ops": [("r", (200, 210, 225), 1, 14, 4, 16), ("r", (126, 122, 118), 14, 1, 20, 9), ("r", (150, 110, 60), 11, 7.2, 13, 7.8), ("d", (6, 6, 8), 6.2, 2.8, .7),
            ("r", (110, 78, 46), 4.1, 3.0, 5.0, 3.9), ("r", (70, 60, 52), 3, 12.45, 17, 12.55), ("r", (70, 60, 52), 3, 12.95, 17, 13.05),
            ("r", (120, 70, 40), 8.1, 12.1, 8.9, 12.9), ("r", (120, 70, 40), 10.1, 13.0, 10.9, 13.8),
            ("r", (170, 168, 160), 18, 2, 20, 4), ("r", (60, 56, 56), 14.1, 1.1, 15.4, 1.9), ("r", (30, 30, 34), 16.1, 2.2, 16.8, 2.8), ("r", (112, 104, 92), 21, 4, 23, 9),
            ("r", (96, 92, 90), 20, 6, 21, 7)],
    "prompt": "An abandoned dwarven iron mine, in the dark, lit by a few lanterns; dim, but every part of the map stays readable. Tunnels cut in grey "
              "rock with rusty iron veins and wooden props; the darkest blocks are solid rock. Bottom left: the mine's mouth, with daylight and snow "
              "(the pale block). From it a gallery runs to the right with old rusty rails and two overturned ore carts (brown blocks). On the left a "
              "tunnel goes up to a shaft room with a wooden winch beside a round black shaft hole. From that tunnel a passage goes right to a deep "
              "black chasm (the black strip) crossed by one narrow plank bridge (the brown plank). Beyond the bridge, the lighter block: a great hall "
              "carved by dwarves, smooth floor, two square pillars, a cold stone forge against its top wall, an anvil, and a huge stone statue of a "
              "seated dwarf warrior in its top right corner (the pale block). Right of the hall, behind a narrow doorway: a small treasure vault. "
              "From the bottom of the hall a short passage goes down to a gallery, and bottom right a flooded gallery of still black water.",
}


# ================= corrected by looking at the paint =================
L["basse_cour_de_hautemure"].update(sombre=False, arrivee="porte du château",
    grid=["###########..###########",
          "###oo######..###########",
          "#.....#.###..##..#...o##",
          "#.o.oo#..........#.oo..#",
          "#.o.oo#oo......oo#...oo#",
          "###.###oo........###.###",
          "##...............o...o##",
          "##oo.....oo...........##",
          "#o.o..o..oo....ooooooo##",
          "#o.o..o........o.o..o.##",
          "#o.o.................o##",
          "#oooo.o......ooo...o.o##",
          "#o.o..oooo...ooo.oo..o##",
          "##.o..ooo##..##o......##",
          "###########..###########",
          "###########..###########"],
    zones={"porte du château": [11, 15], "tableau des requêtes": [14, 5], "milieu de la cour": [12, 10], "puits de la cour": [11, 8], "perron du donjon": [11, 3],
           "chapelle": [3, 3], "cuisines": [19, 2], "écuries": [5, 10], "lice": [18, 10]},
    description="La basse-cour du château de Hautemure, vue de haut, un matin de fête : une courtine de pierre grise tout autour, des pavés ; au sud, au milieu, le "
                "passage de la porte sous la herse ; au nord, au milieu, un large perron de pierre claire monte à la grande porte du donjon, entre deux bannières "
                "bleu et argent ; au nord-ouest, la petite chapelle, son autel aux cierges et ses six bancs ; au nord-est, les cuisines carrelées de rouge, deux "
                "âtres allumés, une longue table, des tonneaux ; à l'ouest, les écuries de bois, quatre stalles pleines de foin ; à l'est, la lice de sable "
                "fermée d'une barrière basse, trois mannequins de paille, un râtelier d'épées ; au milieu, le puits rond ; une charrette de foin près de la "
                "chapelle, le tableau des requêtes à l'est du perron, deux étals aux toiles rayées près de la porte, des guirlandes de fanions.",
    decor=[
        ("perron du donjon, marches de pierre claire", [[9, 2, 14, 4]], "on y monte sans peine ; la grande porte est en haut, au nord"),
        ("tableau des requêtes", [[15, 4, 16, 4]], "le panneau de bois où le Sénéchal fait clouer les contrats"),
        ("chapelle : autel aux cierges, six bancs", [[1, 1, 5, 4]], ""),
        ("cuisines : deux âtres allumés, longue table, tonneaux", [[18, 1, 22, 4]], "la trappe de la cave est près de la table"),
        ("écuries : quatre stalles, cloisons de planches, foin", [[1, 8, 5, 13]], "les cloisons s'enjambent ; ouvertes à l'est"),
        ("lice de sable et sa barrière basse", [[15, 8, 21, 13]], "on enjambe la barrière ; ouverte à l'ouest ; trois mannequins de paille"),
        ("tas de foin", [[2, 7, 3, 7], [6, 8, 6, 9], [6, 11, 6, 12]], "terrain difficile ; on s'y cache"),
        ("tonneaux de la cour", [[17, 6, 17, 6], [21, 6, 21, 6], [6, 13, 6, 13]], "abri bas"),
        ("guirlandes de fanions", [[4, 5, 10, 13], [13, 5, 17, 12]], "tendues en travers de la cour, à trois mètres de haut"),
    ])

L["antre_de_la_ronce"].update(sombre=True, arrivee="sentier du sud",
    grid=["oooooooooooooooooooooooo",
          "oooooooooooooooooooooooo",
          "oo............#######.oo",
          "oo............#ooooo#.oo",
          "oo..#.....#o..#oo...#.oo",
          "oo..o.........#oo...#.oo",
          "oo............#.....#.oo",
          "oo............###.###.oo",
          "oo###oo....oo.........oo",
          "oo#........oo.........oo",
          "oo###............ooooooo",
          "oo###oo..........~~~~~oo",
          "oo#.............o~~~~~oo",
          "oo###...........o~~~~~oo",
          "ooooooooooo..ooooooooooo",
          "ooooooooooo..ooooooooooo"],
    zones={"sentier du sud": [11, 15], "chaudron": [10, 9], "hutte de Mère Épine": [17, 5], "cages de ronces": [5, 10], "cage du prince": [3, 9], "cage du limier": [3, 12],
           "arbres aux offrandes": [7, 4], "bord de la mare noire": [16, 11], "ronciers de l'est": [21, 8]},
    description="L'antre de Mère Épine, vu de haut, la nuit, à la lueur d'un feu vert : un creux au fond de la vieille forêt, fermé tout autour par des murs de ronces "
                "noires aux longues épines ; un seul sentier arrive au sud, entre deux pieux ; au milieu, sur une dalle, un gros chaudron de fer noir dans des "
                "flammes vertes ; au nord-est, une hutte tordue d'écorce et d'os, sa porte au sud, dedans un lit de mousse et une étagère de bocaux ; à l'ouest, "
                "deux cages tressées de ronces vivantes, leur grille à l'est ; au nord-ouest, deux arbres morts aux branches chargées de rubans, de bois de cerf "
                "et d'os ; au sud-est, une mare noire bordée de roseaux ; des feuilles mortes et des champignons pâles partout.",
    decor=[
        ("murs de ronces noires", [[0, 0, 23, 1], [0, 2, 1, 15], [22, 2, 23, 15], [2, 14, 10, 15], [13, 14, 21, 15]], "terrain difficile qui écorche : un dé quatre de dégâts perforants par case traversée ; on s'y cache"),
        ("arbres morts aux offrandes", [[4, 4, 4, 5], [10, 4, 11, 4]], "rubans, bois de cerf, os pendus aux branches ; ils peuvent s'éveiller"),
        ("dalle du chaudron", [[10, 8, 13, 10]], "le feu vert éclaire tout le creux"),
        ("hutte d'écorce et d'os", [[14, 2, 20, 7]], "murs d'écorce, sans toit sur l'image ; une seule porte, au sud"),
        ("cages de ronces vivantes", [[2, 8, 4, 10], [2, 11, 4, 13]], "une place dedans ; les ronces se referment sur qui force (voir l'aventure)"),
        ("roseaux de la mare", [[17, 10, 21, 10], [16, 12, 16, 13]], "terrain difficile ; abri"),
        ("pieux du sentier", [[10, 14, 10, 14], [13, 14, 13, 14]], ""),
    ])

L["donjon_de_corbelle"].update(sombre=True, arrivee="porte brûlée",
    grid=["###########.############",
          "###########.############",
          "##oo.ooo#......#########",
          "##oo.ooo#......#.....###",
          "##...ooo#......#.....###",
          "#####.###......#...oo###",
          "###oo..........#...oo###",
          "##ooo..........#..ooo###",
          "ooo....oo......##.######",
          "ooooo..oo.............##",
          "##oooo................##",
          "###......o............##",
          "###.ooo..o...o..ooo...##",
          "###..oo..........oo...##",
          "###########..###########",
          "###########..###########"],
    zones={"porte brûlée": [11, 15], "cour": [11, 10], "puits": [9, 9], "brèche de l'ouest": [1, 8], "casernes en ruine": [4, 3], "grand donjon": [16, 5],
           "trappe de la crypte": [20, 4], "porte de la chapelle": [11, 2], "gibet aux corbeaux": [12, 12]},
    description="La cour du donjon de Corbelle, vue de haut, la nuit, sous une lune pâle : un château brûlé il y a quatre-vingts ans, des courtines noires de suie "
                "tout autour, des orties entre les dalles, une brume basse ; au sud, au milieu, la porte brûlée et ses vantaux calcinés ; à l'ouest, la brèche, "
                "un éboulis de pierres qui entre dans la cour ; au nord-est, le grand donjon carré, sans toit, son plancher de planches noircies et trouées, un "
                "tas de pierres tombées dans son angle sud-est, sa porte au sud ; au nord-ouest, les casernes en ruine, le toit effondré dedans, deux châlits "
                "pourris ; au nord, au milieu, la petite porte voûtée de la chapelle ; à l'ouest du milieu, le vieux puits rond ; dans le bas de la cour, une "
                "bannière noir et argent tombée, un gibet de bois, deux taches de gravats calcinés.",
    decor=[
        ("éboulis de la brèche", [[0, 8, 4, 9], [2, 10, 5, 10], [2, 6, 4, 7]], "terrain difficile ; c'est par là que l'assaut est entré"),
        ("margelle du vieux puits", [[7, 8, 8, 9]], "on y grimpe ; elle ne cache rien"),
        ("courtines noircies", [[0, 0, 23, 1], [0, 10, 2, 15], [22, 0, 23, 15]], "on les escalade : Athlétisme difficulté 13"),
        ("grand donjon : plancher de planches noircies et trouées", [[16, 3, 20, 7]], "sans toit ; les planches craquent"),
        ("pierres tombées dans le donjon", [[19, 5, 20, 7], [18, 7, 18, 7]], "terrain difficile ; abri"),
        ("casernes : toit effondré, poutres calcinées", [[5, 2, 7, 4]], "terrain difficile"),
        ("gravats calcinés", [[4, 12, 6, 13], [16, 12, 18, 13]], "terrain difficile"),
        ("bannière de Corbelle tombée, noir et argent, un corbeau", [[9, 11, 9, 12]], ""),
        ("gibet de bois", [[13, 12, 13, 12]], "les corbeaux y guettent"),
        ("vantaux calcinés de la porte", [[11, 14, 12, 15]], ""),
    ])

L["crypte_de_corbelle"].update(sombre=True, arrivee="bas de l'escalier",
    grid=["###########..###########",
          "###########..###########",
          "###.##............######",
          "###.##............######",
          "###.##............######",
          "###.##....#..#....##...#",
          "###.###...#..#...###...#",
          "###.#..oo.....oo...#...#",
          "###....................#",
          "###.#..oo.....oo...#...#",
          "##oo###...#..#...#######",
          "##oo##............######",
          "##oo##....oooo....######",
          "##oo##....oooo....######",
          "##oo##.....oo.....######",
          "########################"],
    zones={"bas de l'escalier": [11, 4], "allée des gisants": [11, 8], "tombeau de la Dame": [11, 11], "ossuaire": [3, 7], "caveau secret": [21, 8]},
    description="La crypte des Corbelle, sous le donjon, vue de haut, dans le noir, à la lueur de quelques bougies bleues : au nord, au milieu, un escalier étroit "
                "descend dans une longue salle voûtée aux grandes dalles grises ; quatre grosses colonnes carrées, et entre elles quatre tombeaux de pierre, un "
                "chevalier couché sur chaque couvercle ; au sud, sur une estrade, le long tombeau de Dame Ysaline en pierre blanche, un corbeau de pierre à ses "
                "pieds ; à l'ouest, derrière le mur, l'ossuaire, un couloir étroit aux niches pleines de crânes, son bout sud effondré ; à l'est, un mur nu ; "
                "derrière lui, un petit caveau fermé, poussiéreux ; des toiles d'araignée, des feuilles mortes tombées de l'escalier.",
    decor=[
        ("escalier de la crypte", [[11, 0, 12, 4]], "étroit, entre deux murets ; il remonte au grand donjon"),
        ("colonnes carrées", [[10, 5, 10, 6], [13, 5, 13, 6], [10, 10, 10, 10], [13, 10, 13, 10]], ""),
        ("estrade de la Dame", [[9, 11, 14, 14]], "une marche plus haut ; le corbeau de pierre regarde vers l'est"),
        ("corbeau de pierre", [[11, 14, 12, 14]], "aux pieds de la Dame ; il regarde à droite, vers le mur de l'est"),
        ("niches à crânes de l'ossuaire", [[1, 1, 2, 9]], ""),
        ("coin effondré de l'ossuaire", [[2, 10, 3, 14]], "terrain difficile"),
        ("renfoncements des murs, bougies bleues", [[5, 7, 5, 9], [18, 7, 18, 9]], ""),
        ("caveau fermé", [[20, 5, 22, 9]], "derrière le mur de l'est ; on n'y entre que par la porte secrète"),
    ])

L["fort_gue"].update(sombre=False, arrivee="cour du fort",
    grid=["##.............o#......#",
          "##.............o#......#",
          "##...oo..o.............#",
          "#ooooooooo....ooooooooo#",
          "##..ooooo#....#oooooooo#",
          "##..~~~~~~....~~~~~~~~~#",
          "~~~~~~~~~~....~~~~~~~~~~",
          "~~~~~~~~~~....~~~~~~~~~~",
          "~~~~~~~~~~....~~~~~~~~~~",
          "~~~~~~~~o~....~o~~~~~~~~",
          "~~~~~~~ooo....ooo~~~~~~~",
          ".......ooo#..#ooo.......",
          ".......oo......oo.......",
          "...oo......oo......oo...",
          "...oo......oo......oo...",
          "........................"],
    zones={"cour du fort": [11, 1], "salle des gardes": [19, 1], "chemin de ronde ouest": [6, 3], "chemin de ronde est": [17, 3], "porte du pont": [11, 4],
           "poterne d'eau": [2, 5], "milieu du pont": [11, 7], "barbacane": [11, 10], "rive sud": [8, 13]},
    description="Fort-Gué, vu de haut, à l'aube grise : la Sauvelle, large et profonde, coule d'ouest en est au milieu de l'image ; au nord, la cour pavée du "
                "fort, fermée le long de l'eau par la courtine, son chemin de ronde et ses créneaux, et au milieu la porte du pont ; dans la cour, deux tonneaux "
                "de poix, le treuil de la herse à l'ouest de la porte, la cloche d'alarme sur son poteau, et au nord-est la salle des gardes au plancher de bois ; "
                "à l'ouest de la courtine, la poterne d'eau et deux barques amarrées ; le pont de pierre, quatre cases de large, sans parapet, traverse la "
                "rivière ; à son bout sud, la barbacane, deux grosses tours rondes aux sommets crénelés et une porte entre deux piles ; au-delà, la rive sud, des champs de boue, deux "
                "mantelets de bois, et sur le chemin, devant la barbacane, le bélier de la Horde sous son toit de peaux.",
    decor=[
        ("la Sauvelle", [[0, 5, 9, 10], [14, 5, 23, 10]], "profonde et rapide : nager, Athlétisme difficulté 13, sinon le courant emporte de trois cases vers l'est"),
        ("pont de pierre", [[10, 5, 13, 10]], "quatre cases de large, sans parapet : qui tombe au bord tombe à l'eau"),
        ("chemin de ronde et créneaux", [[1, 3, 9, 3], [14, 3, 22, 3]], "terrain surélevé derrière les créneaux : abri à moitié contre les tirs du sud ; la salle des gardes y donne"),
        ("créneaux de la courtine", [[4, 4, 8, 4], [15, 4, 22, 4]], "on voit et on tire par-dessus ; six mètres au-dessus de l'eau : qui les enjambe saute dans la rivière ; d'en bas, on ne monte qu'à l'échelle ou à la corde"),
        ("piles de la porte du pont", [[9, 4, 9, 4], [14, 4, 14, 4]], "la herse tombe entre elles"),
        ("sommets crénelés des deux tours rondes", [[7, 9, 9, 12], [14, 9, 16, 12]], "des plates-formes à six mètres : on y monte de la barbacane par l'escalier intérieur, de la rive seulement à l'échelle ; abri à moitié derrière les créneaux ; on voit et on tire par-dessus"),
        ("piles de la porte de la barbacane", [[10, 11, 10, 11], [13, 11, 13, 11]], "la porte n'a que deux cases de large"),
        ("mantelets de bois", [[3, 13, 4, 14], [19, 13, 20, 14]], "abri ; la Horde avance derrière"),
        ("champs de boue de la rive sud", [[0, 11, 23, 15]], ""),
        ("salle des gardes, plancher de bois", [[17, 0, 22, 2]], "sa porte donne sur la cour, à l'ouest"),
    ])

L["mines_de_gris_fer"].update(sombre=True, arrivee="entrée de la mine",
    grid=["########################",
          "########################",
          "###...xo########..######",
          "###.oox.###xx#..o.######",
          "###....o###xx#......#oo#",
          "####o..####xx#.#..#.#.o#",
          "####o..####xx..........#",
          "####................#..#",
          "####...####xx......o#.o#",
          "####...####xx##..#######",
          "####..o####xx##o.......#",
          "####...########..~~~~~~#",
          "........o........~~~~~~#",
          ".........oo....oo~~~~~~#",
          "....#############~~~~~~#",
          "....####################"],
    zones={"entrée de la mine": [2, 13], "galerie des rails": [7, 13], "salle du puits": [5, 4], "pont de planches": [11, 7], "grande salle des nains": [17, 6],
           "galerie noyée": [19, 10], "caveau des nains": [21, 6]},
    description="Les vieilles mines naines de Gris-Fer, vues de haut, dans le noir, à la lueur de quelques lanternes : des galeries taillées dans le roc gris veiné "
                "de rouille ; à l'ouest, l'entrée, la neige et le jour ; une galerie file vers l'est avec ses vieux rails et des wagonnets renversés ; un tunnel "
                "monte au nord jusqu'à la salle du puits, son treuil de bois et son trou rond et noir ; du tunnel, un boyau part à l'est jusqu'au gouffre, qu'on "
                "passe sur un pont de planches ; au-delà, la grande salle des nains, son sol lisse, deux piliers carrés, la forge froide, l'enclume, et dans "
                "l'angle nord-est la statue assise d'un guerrier nain ; à l'est de la salle, derrière une porte de pierre, un petit caveau ; au sud de la salle, "
                "un passage redescend vers la galerie des rails et, au sud-est, une galerie noyée d'eau noire.",
    decor=[
        ("le gouffre", [[11, 3, 12, 6], [11, 8, 12, 10]], "sans fond visible : vingt mètres de chute"),
        ("pont de planches", [[11, 7, 12, 7]], "une seule personne à la fois ; en courant : Acrobaties difficulté 10"),
        ("galerie noyée", [[17, 11, 22, 14]], "eau noire, profonde et glacée"),
        ("rails rouillés", [[4, 12, 16, 13], [5, 10, 6, 11]], ""),
        ("éboulis et étais tombés", [[4, 5, 4, 6], [7, 2, 7, 2], [7, 4, 7, 4], [15, 10, 15, 10], [15, 13, 16, 13], [9, 13, 9, 13]], "terrain difficile"),
        ("piliers carrés de la grande salle", [[15, 5, 15, 5], [18, 5, 18, 5]], ""),
        ("établi et caisse des nains", [[18, 8, 19, 8]], ""),
        ("neige de l'entrée", [[0, 12, 3, 15]], "le jour entre jusqu'aux premiers rails"),
        ("gravats du caveau", [[22, 5, 22, 5], [22, 8, 22, 8]], ""),
    ])


def sketch(place: str) -> Image.Image:
    """The colour-block plan the paint is laid over."""
    lay = L[place]
    pal = lay["pal"]
    im = Image.new("RGB", (COLS * C, ROWS * C))
    d = ImageDraw.Draw(im)
    for y, row in enumerate(lay["sketch"]):
        for x, ch in enumerate(row):
            d.rectangle([x * C, y * C, (x + 1) * C - 1, (y + 1) * C - 1], fill=pal.get(ch, pal["."]))
    for op in lay["ops"]:
        if op[0] == "d":
            _, col, cx, cy, rx, *ry = op
            ry = ry[0] if ry else rx
            d.ellipse([(cx - rx) * C, (cy - ry) * C, (cx + rx) * C, (cy + ry) * C], fill=col)
        else:
            _, col, x0, y0, x1, y1 = op
            d.rectangle([x0 * C, y0 * C, x1 * C - 1, y1 * C - 1], fill=col)
    return im.filter(ImageFilter.GaussianBlur(.8))


def paint(place: str) -> str:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import repaint_rues          # its fal call and data: URIs
    prompt = HEAD + L[place]["prompt"] + TAIL
    body = {"prompt": prompt, "image_urls": [repaint_rues.uri(sketch(place))], "num_images": 1, "aspect_ratio": "3:2", "output_format": "jpeg", "resolution": "2K"}
    try:
        got = repaint_rues.call(MODEL, body)
    except Exception as e:          # one map failing does not stop the others
        return f"{place}: FAILED {type(e).__name__} {e}"
    got.resize((COLS * C, ROWS * C), Image.LANCZOS).save(OUT / f"{place}.jpg", quality=93)
    (OUT / f"{place}.prompt.txt").write_text(f"{MODEL} over the sketch of tools/build_val_royal_maps.py\n{prompt}\n", encoding="utf-8")
    return f"{place}: painted"


def keep(place: str) -> None:
    shutil.copy2(OUT / f"{place}.jpg", ART / f"map_{place}.jpg")
    shutil.copy2(OUT / f"{place}.prompt.txt", ART / f"map_{place}.prompt.txt")
    print("kept", place)


WALK = set(".o~")


def build(place: str) -> None:
    lay = L[place]
    if "grid" not in lay:
        print(f"{place}: no grid yet (only its sketch)")
        return
    g = lay["grid"]
    assert len(g) == ROWS and all(len(r) == COLS for r in g), (place, [len(r) for r in g])
    zones = lay["zones"]
    bad = [(n, c, g[c[1]][c[0]]) for n, c in zones.items() if g[c[1]][c[0]] not in WALK]
    assert not bad, (place, bad)
    a = zones[lay["arrivee"]]
    assert g[a[1]][a[0]] == ".", (place, "arrival", a)
    data = {"cols": COLS, "rows": ROWS, "image": f"map_{place}.jpg", "sombre": lay["sombre"], "arrivee": lay["arrivee"], "description": lay["description"],
            "zones": zones, "grille": g, "decor": [{"nom": n, "cases": c, **({"note": note} if note else {})} for n, c, note in lay["decor"]]}
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import map_view          # the map's "vue" (dessus / oblique) is kept (DND-l2n0)
    data = map_view.keep(place, data, 'dessus')
    (ROOT / "data" / "maps" / f"{place}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{place}: {sum(r.count('.') for r in g)} free")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("sketch", "paint", "keep", "build", "covers") else "build"
    places = [a for a in sys.argv[1:] if a in L] or list(L)
    if cmd in ("build", "keep") and not [a for a in sys.argv[1:] if a in L]:          # a build rewrites the map whole, without its things: never every map by accident
        sys.exit(__doc__ + f"\nName the places to {cmd}: {' '.join(L)}")
    OUT.mkdir(parents=True, exist_ok=True)
    if cmd == "sketch":
        for p in places:
            sketch(p).save(OUT / f"sketch_{p}.png")
            print(OUT / f"sketch_{p}.png")
    elif cmd == "paint":
        assert [a for a in sys.argv[2:] if a in L], "name the places to paint: each call is paid"
        with ThreadPoolExecutor(6) as pool:
            for line in pool.map(paint, places):
                print(line, flush=True)
    elif cmd == "keep":
        for p in places:
            keep(p)
    elif cmd == "covers":          # what already exists is kept; delete a cover to paint it again
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import gen_art
        todo = [n for n in ([a for a in sys.argv[2:] if a in COVERS] or list(COVERS)) if not (ART / f"aventure_{n}.jpg").exists()]
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda n: gen_art.generate(f"aventure_{n}", 1344, 768, COVER + COVERS[n]), todo))
    else:
        for p in places:
            build(p)
