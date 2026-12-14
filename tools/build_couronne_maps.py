"""The eight battle maps of « La Couronne d'Aubry », the Val-Royal's first campaign (DND-vb7, phase B): the great hall of Hautemure, the
Bounds Pass toll, the hall and the bailey of Griffemont, the Kings' Crypt, Aubry's tomb, the swallowed village and the Gossips' Ring.
Planned in data/monde/regions/val-royal-campagne-maps.json; made as the Val-Royal's six (tools/build_val_royal_maps.py, whose sketch,
keep and build are used here): a colour-block sketch of each planned grid, painted over by Gemini 3 Pro image edit in the realistic aerial
style of the family's maps, then the grid, the zones and the scenery written by looking at the paint. The things that change are laid by
tools/build_map_objects.py. Grid: "." free, "#" wall, "o" climbable / difficult, "~" water, "x" void.
Every command wants its places by name and touches only those (a builder run without a name once rewrote 18 maps).
Usage: python tools/build_couronne_maps.py sketch place ...     -> runtime/couronne/sketch_<place>.png
       python tools/build_couronne_maps.py paint place ...      -> runtime/couronne/<place>.jpg (one paid call each, ~0.15 USD)
       python tools/build_couronne_maps.py keep place ...       -> web/art/map_<place>.jpg (+ .prompt.txt)
       python tools/build_couronne_maps.py covers name ...      -> web/art/aventure_<name>.jpg (+ .prompt.txt), the chapters' covers (FLUX, ~0.03 USD)
       python tools/build_couronne_maps.py build place ...      -> data/maps/<place>.json     then python tools/build_map_objects.py place ...
       ("all" in place of the names, except for paint: the eight maps of this file, or its eight covers; a cover that exists is kept)"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_val_royal_maps as vr  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runtime" / "couronne"
ART = ROOT / "web" / "art"
COLS, ROWS, C = vr.COLS, vr.ROWS, vr.C

COVERS = {          # the eight chapters' card covers: what the chapter is about, nothing of what it hides
    "couronne-1-les-bannieres-de-hautemure": "An autumn tournament in the courtyard of a grey stone royal castle: two armoured knights charging each other along the jousting "
                                             "lists, dozens of colourful heraldic banners of many lords snapping in the wind above the stands, a great blue and silver banner "
                                             "with a white stag over the royal stand where an old queen in grey sits beside a boy prince, a cheering crowd, red and gold "
                                             "leaves blowing, warm low sunlight, epic fantasy painting",
    "couronne-2-le-peage-du-pas-des-bornes": "A mountain pass at dusk between walls of grey rock, a square stone toll tower and a heavy red and white wooden barrier closed "
                                             "across a paved road, green banners with a griffon flapping over a soldiers' campfire, a tall carved boundary stone at the "
                                             "roadside, a line of weary travellers with goats waiting, and far down the winding road a black covered wagon with one veiled "
                                             "lantern climbing toward the pass, cold wind, first stars, epic fantasy painting",
    "couronne-3-la-foret-qui-se-ferme": "The edge of an ancient autumn forest that is closing its paths: an old forest road swallowed by giant roots and black thorny "
                                        "brambles woven shut like a gate, hunting hounds cowering and refusing to enter, a colossal old oak far inside the wood shedding its "
                                        "golden leaves, and in the foreground a very tall lady veiled in black sitting on a mossy stump, calmly knitting, grey evening "
                                        "light, falling leaves, epic fantasy painting",
    "couronne-4-les-archives-de-l-abbaye": "A silent grey stone abbey perched on a rock above a misty autumn forest at dusk, its square bell tower with no bell, and in the "
                                           "foreground a vaulted archive room seen through a tall arched window: shelves of old ledgers up to the ceiling, a young "
                                           "apprentice archivist with ink-stained fingers holding a candle over an ancient parchment with a hanging wax seal, a hooded "
                                           "monk in grey watching from the doorway, epic fantasy painting",
    "couronne-5-la-chasse-de-griffemont": "A great hunting party at twilight riding out of a baron's castle hung with green and silver griffon banners: riders in rich "
                                          "cloaks, a boy prince on a grey pony among them, huntsmen blowing horns, a pack of hounds, torches, all heading into an old oak "
                                          "forest where a pale white shape is glimpsed far away between the trunks, long shadows, red sky, epic fantasy painting",
    "couronne-6-la-crypte-des-rois": "A vast royal crypt deep under an abbey: a towering bronze double door engraved with a stag above a river standing wide open, beyond "
                                     "it a long vaulted aisle lined with stone tombs topped by carved recumbent kings and queens with crowns and swords, and at the far "
                                     "end a glow of many candles before a carved stone door, cold mist on the flagstones, a single torch, epic fantasy painting",
    "couronne-7-la-foret-se-leve": "A farming village at night being swallowed by a rising forest: a great oak grown through the roof of a cottage, brambles climbing a small "
                                   "stone church whose bell is ringing, roots lifting the cobbles of the square, villagers with lanterns fleeing along the road, a huge "
                                   "white stag leaping away between the trees, and far off on a dark hill a ring of tall standing stones under a rising green moon, "
                                   "epic fantasy painting",
    # painted twice: the first showed the oak, the stag and the town, and no crown
    "couronne-8-la-couronne-d-aubry": "In the foreground, large and in the middle of the picture: an old royal crown resting on a mossy stone, a plain thick circle of "
                                      "gold from which grows a living sprig of green oak leaves. Behind it the huge roots and trunk of a colossal ancient oak, the "
                                      "king of the forest, golden dawn light through its leaves; beside the stone a great white stag with antlers like a winter "
                                      "tree bows its head toward the crown; far behind in the valley a grey castle town half covered by brambles and young trees, "
                                      "epic fantasy painting",
}

L = {}

# ================= the sketches: the planned grids (doors moved off the picture's edge into a line of wall), and what is drawn on them =================
# ops: ("r", colour, x0, y0, x1, y1) a rectangle in squares (x1, y1 excluded) ; ("d", colour, cx, cy, rx[, ry]) a disc

L["grande_salle_de_hautemure"] = {
    "sketch": ["########################",
               "#..................#...#",
               "#..................#...#",
               "#..................#...#",
               "#......................#",
               "#...#..........#...#...#",
               "#..................#...#",
               "#..................#...#",
               "#..................#...#",
               "#..................##.##",
               "#...#..........#...#...#",
               "#..................#...#",
               "#..................#ooo#",
               "#..................#ooo#",
               "#########..#########ooo#",
               "#########..#############"],
    "pal": {"#": (58, 56, 58), ".": (142, 138, 130), "o": (108, 104, 98)},
    "ops": [("r", (122, 86, 54), 1, 1, 19, 4), ("r", (50, 80, 170), 9, 4, 11, 16), ("r", (236, 232, 220), 6.05, 2.1, 12.95, 2.9),
            ("r", (86, 48, 30), 9.1, 1.05, 9.9, 1.9), ("r", (112, 70, 42), 7.15, 1.2, 7.85, 1.85), ("r", (112, 70, 42), 11.15, 1.2, 11.85, 1.85),
            ("r", (156, 110, 64), 6.1, 5, 6.9, 12), ("r", (156, 110, 64), 12.1, 5, 12.9, 12), ("r", (90, 62, 40), 5.3, 5, 5.7, 12), ("r", (90, 62, 40), 13.3, 5, 13.7, 12),
            ("r", (236, 130, 40), 0.15, 7, 1, 9), ("r", (128, 88, 54), 17.1, 6.05, 17.9, 7.95), ("d", (205, 205, 215), 17.5, 6.5, .22),
            ("r", (124, 116, 104), 20, 1, 23, 12), ("r", (58, 56, 58), 20, 9, 21, 10), ("r", (58, 56, 58), 22, 9, 23, 10),
            ("d", (100, 66, 36), 22.5, 1.5, .4), ("d", (100, 66, 36), 22.5, 2.5, .4), ("r", (80, 56, 36), 20, 1, 21.7, 1.45),
            ("r", (132, 128, 120), 20, 12, 23, 13), ("r", (108, 104, 98), 20, 13, 23, 14), ("r", (84, 82, 78), 20, 14, 23, 15)],
    "prompt": "The great hall of a royal castle at night during a banquet, lit by a hundred candles and torches, warm golden light; every part of the "
              "map stays readable. Thick grey stone walls, a floor of big grey flagstones. A long blue carpet runner (the blue band) runs from the wide "
              "doorway at the bottom up to the dais. Along the top of the hall: a raised wooden dais across its whole width (the brown block), and on "
              "it a long high table under a white cloth (the white block) set with silver dishes and candles; behind the table, against the top wall, "
              "a tall carved oak throne in the middle with a smaller armchair on each side (the three dark blocks). On each side of the runner: one very "
              "long wooden banquet table running from top to bottom (the light brown strips), laden with roast meats, bread, fruit, wine jugs and "
              "candles, with one long bench along its outer side (the thin dark strips). Four thick square stone pillars (the four dark squares). In "
              "the middle of the left wall: a huge fireplace with a roaring fire (the orange block). Near the right wall of the hall: a wooden "
              "sideboard with goblets and a big silver cup (the brown block). On the right, behind a wall with one doorway near its top: a narrow "
              "serving room with two wine barrels and a shelf of jugs against its top wall, a partition wall with an opening in its middle, and at "
              "the bottom a stone staircase going down (the grey bands).",
}

L["peage_des_bornes"] = {
    "sketch": ["########################",
               "##oooo.......#######oo##",
               "#ooo.........#.....#ooo#",
               "#oo..........#.....#.oo#",
               "#o...........#.....#..o#",
               ".............###.###....",
               "........................",
               "........................",
               "........................",
               "........................",
               "...###.##....#..........",
               "...#....#....o........oo",
               "...#....#....o......oooo",
               "o..######....o....oo####",
               "oooooo.......ooooo######",
               "########################"],
    "pal": {"#": (92, 86, 78), ".": (140, 130, 108), "o": (122, 116, 106)},
    "ops": [("r", (172, 164, 150), 0, 6, 24, 10), ("r", (52, 52, 56), 13, 1, 20, 6), ("r", (150, 120, 88), 14, 2, 19, 5), ("r", (150, 142, 128), 16, 5, 17, 6),
            ("r", (112, 76, 44), 15.1, 2.15, 16.9, 2.85), ("r", (124, 104, 74), 18.1, 3.1, 18.9, 4.9),
            ("r", (210, 60, 50), 13.1, 5.1, 13.9, 5.9), ("r", (210, 60, 50), 13.1, 10.1, 13.9, 10.9),
            ("r", (52, 52, 56), 3, 10, 9, 14), ("r", (112, 102, 90), 4, 11, 8, 13), ("r", (140, 130, 108), 6, 10, 7, 11), ("r", (204, 184, 112), 4.1, 11.1, 4.9, 12.6),
            ("d", (206, 204, 196), 3.5, 5.5, .4), ("d", (206, 204, 196), 21.5, 5.5, .4),
            ("d", (236, 130, 40), 19.5, 11.5, .38), ("r", (90, 64, 40), 21.1, 11.25, 21.9, 11.75), ("r", (40, 124, 70), 17.2, 12.2, 17.7, 12.8), ("r", (40, 124, 70), 20.3, 12.9, 20.8, 13.5),
            ("r", (206, 196, 168), 9.1, 11.1, 10.9, 11.9), ("d", (100, 66, 36), 12.5, 3.5, .38), ("d", (100, 66, 36), 12.5, 4.5, .38)],
    "prompt": "A mountain pass in the cold light of a late autumn afternoon. A wide paved royal road (the pale band) crosses the whole picture from "
              "the left edge to the right edge. Along the top and the bottom edges: walls of grey rock (the grey-brown blocks) with scree slopes of "
              "loose stones at their feet (the lighter grey patches). Above the road, right of centre: a square stone toll tower (the dark walls), "
              "its roof removed, a plank floor, its doorway in the middle of its bottom wall, facing the road; inside it a wooden table and a camp "
              "bed. At the tower's bottom left corner, and straight below it on the other side of the road: two square stone gate posts painted "
              "with red and white stripes (the two red squares); the road between them is open, with no barrier and no gate painted. From the "
              "lower post a low rough wall of piled boulders runs straight down to the rock at the bottom. On the upper edge of the road, far left "
              "and far right: two tall carved boundary stones seen from above (the pale discs). Below the road on the left: a small stone lockup "
              "(the dark walls), its roof removed, its doorway in its top wall, a straw pallet inside. Between the lockup and the boulder wall: a "
              "covered cart with a pale canvas tilt (the pale block). Below the road on the right: a soldiers' camp with a campfire (the orange "
              "disc), a wooden rack of spears, and two green banners on poles. Two barrels stand against the tower's left wall. Dry yellow grass, "
              "heather, bare rock.",
}

L["salle_de_griffemont"] = {
    "sketch": ["########################",
               "#............#..#.....##",
               "#............#..#.....##",
               "#............#........##",
               "#............#..#.....##",
               "#............#..#.....##",
               "#............#..#.....##",
               "#...............########",
               "#............#..#......#",
               "#............#..#......#",
               "#............#..#......#",
               "#............#.........#",
               "#............#..#......#",
               "#............#..#......#",
               "######..######.#########",
               "######..######.#########"],
    "pal": {"#": (56, 52, 50), ".": (114, 82, 54), "o": (100, 96, 90)},
    "ops": [("r", (134, 130, 122), 14, 1, 16, 16), ("r", (134, 130, 122), 13, 7, 14, 8), ("r", (56, 52, 50), 15, 14, 16, 16),
            ("r", (60, 112, 72), 4.05, 2.1, 8.95, 2.9), ("r", (86, 48, 30), 6.1, 1.05, 6.9, 1.9),
            ("r", (156, 110, 64), 3.1, 4, 3.9, 12), ("r", (156, 110, 64), 9.1, 4, 9.9, 12), ("r", (84, 58, 38), 2.3, 4, 2.7, 12), ("r", (84, 58, 38), 10.3, 4, 10.7, 12),
            ("d", (192, 190, 182), 7, 8, 1.0), ("r", (72, 48, 32), 6.1, 11.1, 7.9, 12.9), ("r", (236, 130, 40), 0.15, 8, 1, 10),
            ("r", (126, 50, 46), 17.5, 3.4, 21.5, 5.7), ("r", (104, 68, 38), 19.05, 2.1, 20.95, 2.9), ("r", (232, 226, 200), 19.3, 2.25, 20.4, 2.75),
            ("r", (122, 40, 40), 19.2, 1.2, 19.8, 1.9), ("r", (78, 54, 34), 17, 1, 19, 1.45),
            ("r", (130, 124, 116), 17, 8, 23, 14), ("r", (90, 64, 40), 18, 8, 20, 8.45), ("r", (176, 166, 146), 21.1, 12.05, 21.9, 13.9)],
    "prompt": "Inside a baron's castle in the evening, lit by torches and a fire, warm light; every part of the map stays readable. Thick dark stone "
              "walls. On the left, the great hall: dark oak floorboards; along its top wall a high table under a green cloth (the green block) and, "
              "behind it against the wall, a carved high-backed chair (the dark block); two very long feast tables running from top to bottom (the "
              "light brown strips), laden with roast boar, bread, jugs and candles, each with one long bench along its outer side (the thin dark "
              "strips); in the middle of the hall, between the tables, a large grey stone statue of a griffon with spread wings on a square plinth, "
              "seen from above (the pale disc); a brown bearskin rug on the floor just inside the bottom doorway (the dark brown block); a big "
              "fireplace with a fire in the left wall (the orange block). Right of the hall: a narrow corridor paved with grey stone running from "
              "top to bottom (the grey band), with one doorway into the hall, one into each of the two rooms on its right, and one at its bottom "
              "end. Top right room: a rich study with a red carpet (the red block), a writing desk covered with letters and maps (the brown block "
              "with pale papers), an armchair behind the desk, and a tall shelf of ledgers against the top wall. Bottom right room: a small armoury "
              "and bedroom with a grey stone floor, a rack of weapons against its top wall and a plain narrow bed (the pale block).",
}

L["cour_de_griffemont"] = {
    "sketch": ["########################",
               "#......##########......#",
               "#......##########......#",
               "#......####..####......#",
               "#......####..####......#",
               "#......................#",
               "######............######",
               "#.................#....#",
               "#......................#",
               "#.................#....#",
               "######............######",
               "#o......................",
               "#oo......#....#.....oo##",
               "##########....##########",
               "xxxxxxxxxx....xxxxxxxxxx",
               "xxxxxxxxxx....xxxxxxxxxx"],
    "pal": {"#": (50, 50, 56), ".": (104, 104, 112), "o": (140, 138, 134), "x": (14, 14, 18)},
    "ops": [("r", (74, 74, 84), 7, 1, 17, 5), ("r", (120, 108, 96), 11, 3, 13, 5), ("r", (156, 154, 148), 10, 5, 14, 5.5),
            ("r", (92, 64, 40), 0, 6, 6, 7), ("r", (92, 64, 40), 0, 10, 6, 11), ("r", (92, 64, 40), 0, 7, 1, 10), ("r", (156, 134, 72), 1, 7, 6, 10),
            ("r", (92, 64, 40), 1, 7.95, 5, 8.1), ("r", (92, 64, 40), 1, 8.95, 5, 9.1), ("r", (204, 184, 112), 2.1, 7.1, 2.9, 7.85),
            ("r", (110, 102, 90), 19, 7, 23, 10),
            ("d", (156, 154, 148), 12, 9, 1.0), ("d", (16, 20, 28), 12, 9, .55),
            ("r", (196, 168, 84), 5.1, 11.1, 6.9, 11.9), ("r", (112, 78, 46), 8.1, 12.1, 8.9, 12.9), ("r", (90, 64, 40), 15.1, 12.3, 15.9, 12.8),
            ("d", (236, 130, 40), 17.5, 11.5, .38), ("r", (122, 86, 50), 20.1, 5.1, 20.9, 5.9),
            ("r", (112, 108, 102), 10, 12, 14, 14), ("r", (124, 92, 56), 10, 14, 14, 16), ("r", (104, 104, 112), 23, 11, 24, 12)],
    "prompt": "The bailey of a baron's castle at night, moonlight, a few wall torches and one campfire; dim, but every part of the map stays "
              "readable. Thick stone curtain walls all round, a yard of cobblestones. Along the top, in the middle: the stone front of the great "
              "keep (the wide grey block), its doorway in the middle of its bottom wall, a few pale stone steps before it. On the left: a long "
              "wooden stable (the brown walls), open along its right side, with three horse stalls divided by plank partitions, straw on the floor "
              "and a straw pallet in the top stall. On the right: a stone kennel with straw on its floor, one opening in the middle of its left "
              "wall. In the middle of the yard: a round stone well. Bottom middle: the gate passage through the thick curtain wall, and beyond it, "
              "across a deep dark dry moat (the black band along the bottom), the planks of a lowered wooden drawbridge (the brown block). Just "
              "left of the gate passage, inside the yard: a wooden winch with a chain (the brown square). Stone stairs going up to the wall-walk in "
              "the two bottom corners of the yard (the light grey steps). In the right wall, near the bottom: a narrow postern doorway. Also in the "
              "yard: a hay cart (the yellow block), a rack of spears beside the gate, a small campfire (the orange disc), a woodpile near the top "
              "right.",
}

L["crypte_des_rois"] = {
    "sketch": ["########################",
               "#ooo#####...#####...####",
               "#ooo#####...#####...####",
               "#...#####...#####...####",
               "#...######.#######.#####",
               "#..#######.#######.#####",
               "#.....................##",
               "#.....................##",
               "#.......................",
               "#.....................##",
               "#.....................##",
               "####.###########.#######",
               "#.......######.....#####",
               "#.......######.....#####",
               "#ooooooo######.....#####",
               "########################"],
    "pal": {"#": (26, 26, 32), ".": (80, 82, 92), "o": (112, 108, 100)},
    "ops": [("r", (122, 120, 114), 1, 1, 4, 2), ("r", (100, 98, 94), 1, 2, 4, 3),
            ("r", (172, 170, 162), 6.1, 6.1, 7.9, 6.9), ("r", (172, 170, 162), 13.1, 6.1, 14.9, 6.9), ("r", (172, 170, 162), 6.1, 10.1, 7.9, 10.9),
            ("r", (172, 170, 162), 13.1, 10.1, 14.9, 10.9), ("r", (192, 190, 182), 17.1, 10.1, 18.9, 10.9), ("r", (40, 40, 46), 17.35, 10.3, 18.65, 10.7),
            ("d", (178, 174, 166), 10.5, 1.5, .42), ("d", (178, 174, 166), 18.5, 1.5, .42),
            ("d", (205, 205, 205), 18, 8.5, 1.75), ("d", (80, 82, 92), 18, 8.5, 1.62), ("r", (14, 14, 18), 20.1, 7.1, 20.9, 8.9),
            ("r", (192, 186, 166), 1, 14, 8, 15), ("r", (124, 124, 128), 14.1, 13.1, 14.9, 13.9), ("r", (124, 124, 128), 15.1, 13.1, 15.9, 13.9)],
    "prompt": "A vast royal crypt cut in the rock under an abbey, in the dark, lit by a few candles; dim, but every part of the map stays readable. "
              "Top left: worn stone stairs coming down (the grey bands) into a small vestibule, and below it a wide doorway into the hall. A long "
              "vaulted hall with a floor of big grey flagstones runs across the whole picture from left to right. In the hall, against its top and "
              "its bottom walls: five stone tombs (the light grey blocks), four of them with the carved figure of a king or a queen lying on the "
              "lid, crown on the head, sword on the chest; the fifth, at the bottom right, is new and open: an empty stone coffin with no lid. Two "
              "small chapels open off the top of the hall through short passages, each with a stone statue of a crowned figure standing against "
              "its top wall, seen from above (the pale discs). Bottom left, through an opening: an ossuary with heaps of skulls and bones along its "
              "bottom wall (the pale band). Bottom right, through an opening: a side chapel with two grey straw pallets on the floor. At the right "
              "end of the hall: a low altar of black stone covered with melted wax (the black block) and, in front of it, a large circle drawn in "
              "white chalk on the flagstones, with small signs along it; behind the altar, a narrow doorway in the right wall. Cobwebs, dust, "
              "niches in the walls.",
}

L["tombeau_d_aubry"] = {
    "sketch": ["########################",
               "#########......#########",
               "######............######",
               "####............ooo.####",
               "###.............ooo..###",
               "##..............ooo...##",
               "##....................##",
               "#.....................##",
               "......................##",
               "#.....................##",
               "##....................##",
               "###..................###",
               "####................####",
               "######............######",
               "#########......#########",
               "########################"],
    "pal": {"#": (30, 28, 30), ".": (150, 144, 130), "o": (88, 62, 42)},
    "ops": [("d", (168, 162, 148), 12, 8.2, 3.1), ("r", (204, 200, 190), 11.05, 6.95, 12.95, 9.95), ("r", (124, 30, 42), 12.12, 6.1, 12.88, 6.85),
            ("d", (255, 172, 60), 11.5, 6.5, .28), ("d", (122, 122, 130), 12, 12, .95), ("d", (88, 62, 42), 17.6, 3.6, 1.5), ("d", (88, 62, 42), 18.6, 5.2, .9),
            ("r", (104, 98, 92), 5.1, 8.1, 5.9, 8.9), ("r", (120, 114, 104), 0, 8, 1, 9)],
    "prompt": "A round domed burial chamber deep under the earth, lit by the dim golden light of one small old lamp; dim, but every part of the map "
              "stays readable. The dark blocks all round are solid rock: the chamber is one big circle. A smooth floor of pale stone engraved with "
              "one great oak leaf and its veins. In the centre, on a low round step: a long stone tomb (the pale block) with the carved figure of a "
              "bearded king lying on its lid, a hunting horn in his hands; at his head (the top end), on the step, an empty cushion of dark red "
              "velvet and a small bronze lamp burning with a steady orange flame. Just below the tomb: a huge grey stone statue of a knight kneeling "
              "on one knee, sword point down, seen from above (the grey disc). Upper right: thick oak roots breaking through the vault and sprawling "
              "over the floor (the brown patch). Three shallow niches in the round wall: one at the top, one at the bottom, one on the right. The "
              "way in is an archway in the left wall. A few steps inside it: one floor slab engraved with an open mouth, blackened by soot in a "
              "ring (the darker square).",
}

L["village_avale"] = {
    "sketch": ["oooo....########....oooo",
               "o#o.....#......#.....#oo",
               "oo......#......#......oo",
               "........#......#........",
               ".#####..###..###..#####.",
               ".#...#..oo....oo..#.#.#.",
               ".#....oo........oo..###.",
               ".#...#............#...#.",
               ".#####............#####.",
               "oo....................oo",
               "oo..................oooo",
               ".#####.....oo.....#####.",
               ".#.........oooo...#.oo#.",
               ".#...#..............oo#.",
               ".#####............#####.",
               "oooooooooo....oooooooooo"],
    "pal": {"#": (60, 54, 48), ".": (104, 100, 88), "o": (30, 62, 34)},
    "ops": [("r", (130, 126, 120), 9, 1, 15, 4), ("r", (92, 62, 40), 9.2, 2.05, 9.8, 3.9), ("r", (92, 62, 40), 14.2, 2.05, 14.8, 3.9), ("d", (194, 162, 60), 11.5, 1.5, .38),
            ("r", (122, 98, 72), 2, 5, 5, 8), ("r", (122, 98, 72), 19, 5, 22, 8), ("r", (122, 98, 72), 2, 12, 5, 14), ("r", (122, 98, 72), 19, 12, 22, 14),
            ("d", (84, 58, 38), 20.8, 6.0, .85), ("r", (30, 62, 34), 20, 12, 22, 14), ("r", (176, 166, 146), 2.1, 12.05, 2.9, 13.9),
            ("r", (120, 106, 82), 10, 11, 14, 16), ("d", (156, 154, 148), 12, 9, 1.0), ("d", (16, 20, 28), 12, 9, .55),
            ("r", (122, 86, 50), 7.1, 10.1, 8.9, 10.9), ("r", (122, 86, 50), 16.1, 9.1, 16.9, 9.9),
            ("d", (40, 86, 44), 22.6, 9.6, .7), ("d", (40, 86, 44), 21.4, 10.5, .6), ("d", (40, 86, 44), 1.0, 1.0, .7),
            ("d", (255, 184, 84), 9.5, 7.5, .16), ("d", (255, 184, 84), 15.5, 12.5, .16)],
    "prompt": "A small farming village square at night under moonlight, swallowed overnight by a wild forest; dim, but every part of the map stays "
              "readable. Top middle: a small stone church (the dark walls) with a stone floor, a wooden pew against each side wall and a bronze bell "
              "hanging inside near the top (the yellow disc), its wide doorway in the middle of its bottom wall. Four cottages of stone and timber "
              "with plank floors, two on the left and two on the right, each with one doorway facing the square: the top right cottage has the "
              "huge trunk and roots of an oak tree grown right through its middle (the brown disc), the bottom right cottage is choked with thorny "
              "brambles (dark green), the bottom left cottage has a narrow bed (the pale block). In the middle of the square: a round stone well. "
              "The square is cobbled, with ivy, ferns and saplings pushing up through the cobbles; thick thorny bramble thickets in the four "
              "corners, along the bottom edge and in patches on the square (the dark green patches); fruit trees of an orchard pressing in on the "
              "right edge (the green discs). A dirt road comes in at the bottom middle (the brown band). Left of the well: a cart lying overturned "
              "on its side (the brown block); right of the well: a woodpile. Two small lit lanterns lying on the ground.",
}

L["cercle_des_commeres"] = {
    "sketch": ["########oo####oo########",
               "######oo..#..#..oo######",
               "####oo....#..#....oo####",
               "###o......#..#......o###",
               "##o..................o##",
               "##o..................o##",
               "#o....................o#",
               "#o....................o#",
               "oo....................oo",
               "#o...............ooo..o#",
               "#oo..............ooo.oo#",
               "##o..................o##",
               "##oo................oo##",
               "###ooo............ooo###",
               "#####ooo........ooo#####",
               "##########....##########"],
    "pal": {"#": (24, 28, 24), ".": (92, 84, 68), "o": (42, 56, 38)},
    "ops": [("r", (34, 24, 32), 10, 0, 14, 1), ("r", (34, 24, 32), 10, 1, 11, 4), ("r", (34, 24, 32), 13, 1, 14, 4), ("r", (74, 70, 58), 11, 1, 13, 4),
            ("d", (20, 20, 22), 12, 8, 1.0), ("d", (90, 255, 120), 12, 8, .6),
            ("d", (154, 160, 144), 6.5, 4.5, .42), ("d", (154, 160, 144), 17.5, 4.5, .42), ("d", (154, 160, 144), 4.5, 8.5, .42), ("d", (154, 160, 144), 19.5, 7.5, .42),
            ("d", (154, 160, 144), 7.5, 12.5, .42), ("d", (154, 160, 144), 16.5, 12.5, .42),
            ("r", (204, 198, 180), 14.15, 10.15, 14.85, 10.85), ("r", (122, 86, 50), 8.1, 6.1, 8.9, 6.9), ("d", (14, 14, 18), 18.5, 10, 1.6, 1.05),
            ("r", (106, 94, 74), 10, 13, 14, 16)],
    # painted twice: the first came out seen aslant, a moon in a sky, the stones and the cage seen from the side, a dry-stone wall round the clearing
    "prompt": "A satellite photograph taken exactly from above, at night, of a dead clearing deep in an old dark forest, lit by a green witch fire; "
              "dim, but every part of the map stays readable. No sky, no moon, no horizon, nothing seen from the side, no wall of stones. All "
              "round the edges (the black blocks): the bare crowns of gnarled dead trees seen from above and thickets of black brambles nobody can "
              "cross, with lower brush at their feet (dark green); one narrow earth path comes in at the bottom middle. Bare, trampled, grey-brown "
              "earth. A rough ring of six tall mossy standing stones: from above each one shows only its small rounded grey top and a short shadow "
              "on the ground (the six pale discs). In the middle: a huge black iron cauldron seen from above, a round black rim full of bright "
              "green fire, throwing green light on the ground around it. At the top middle: a cage as big as a hut, woven of living black thorny "
              "brambles, seen from above with its roof removed: thick walls of woven brambles (the dark purple walls) round an empty floor of "
              "earth, with one opening in the middle of its bottom side. Lower right of the cauldron: a chair made of antlers and bones, seen from "
              "above (the pale block). Upper left of the cauldron: a pile of firewood faggots (the brown block). On the right: a black peat bog "
              "with dead reeds (the black oval). Dead leaves, small bones, pale mushrooms.",
}


# ================= corrected by looking at the paint =================
L["grande_salle_de_hautemure"].update(sombre=False, arrivee="grandes portes",
    grid=["########################",
          "#####.o......o.#####ooo#",
          "###...ooooooo.....##ooo#",
          "###...............##...#",
          "#####..........#.......#",
          "###.#ooo...ooo.#..##..o#",
          "####.ooo...ooo...o##..o#",
          "####.ooo...ooo...o##..o#",
          "####.ooo...ooo...o##..o#",
          "####.ooo...ooo...o###.##",
          "##.##ooo...ooo.#..##...#",
          "##...ooo...ooo....##...#",
          "##................##ooo#",
          "##ooooo......ooooo##ooo#",
          "#########..#########ooo#",
          "#########..#############"],
    zones={"grandes portes": [9, 13], "milieu de la salle": [9, 8], "estrade": [9, 3], "devant la cheminée": [4, 8], "dressoir de l'échanson": [16, 7],
           "porte de la passe": [17, 4], "passe des cuisines": [21, 4], "escalier des cuisines": [21, 12]},
    description="La grande salle du château de Hautemure, vue de haut, un soir de banquet, à la lueur de cent chandelles : des murs épais de pierre grise, un "
                "dallage gris ; au sud, au milieu, les grandes portes ; un long tapis bleu monte des portes jusqu'à l'estrade ; au nord, l'estrade de bois, la "
                "haute table sous sa nappe blanche, et derrière elle, contre le mur, le trône de chêne sculpté entre deux fauteuils ; de chaque côté du tapis, "
                "une très longue table chargée de rôtis, de pains et de chandelles, un banc de chaque côté ; quatre gros piliers ; à l'ouest, la grande "
                "cheminée et son feu ; à l'est, contre le mur, le dressoir de l'échanson, ses coupes et son grand hanap d'argent ; au nord-est, la porte de la "
                "passe ; derrière le mur de l'est, la passe des cuisines, étroite : deux gros tonneaux de vin sur leur chantier, une étagère de cruches, une "
                "cloison, et au sud l'escalier qui descend aux cuisines et aux caves ; des bancs et deux tonnelets le long du mur du sud.",
    decor=[
        ("estrade de bois", [[5, 1, 14, 4]], "une marche plus haut que la salle ; le trône et les deux fauteuils sont contre le mur du nord"),
        ("haute table, nappe blanche et vaisselle d'argent", [[6, 2, 12, 2]], "on monte dessus ; on se glisse dessous"),
        ("longue table du banquet et ses bancs, à l'ouest", [[5, 5, 7, 11]], "chargée de plats ; on monte dessus, on se glisse dessous"),
        ("longue table du banquet et ses bancs, à l'est", [[11, 5, 13, 11]], "chargée de plats ; on monte dessus, on se glisse dessous"),
        ("tapis bleu", [[9, 4, 10, 13]], ""),
        ("piliers de pierre", [[3, 4, 4, 5], [15, 4, 15, 5], [3, 10, 4, 10], [15, 10, 15, 10]], "on se cache derrière"),
        ("grande cheminée", [[1, 5, 3, 9]], "son manteau de pierre avance dans la salle ; le feu est dedans"),
        ("dressoir de l'échanson", [[17, 6, 17, 9]], "les coupes, le hanap du Cerf"),
        ("candélabres de l'estrade", [[6, 1, 6, 1], [13, 1, 13, 1]], ""),
        ("bancs et tonnelets du mur du sud", [[2, 13, 6, 13], [13, 13, 17, 13]], ""),
        ("tonneaux de vin sur leur chantier", [[20, 1, 22, 2]], "deux gros tonneaux couchés"),
        ("étagère aux cruches et tonnelet", [[22, 5, 22, 8]], ""),
        ("escalier des cuisines", [[20, 12, 22, 14]], "il descend aux cuisines et aux caves"),
    ])

L["peage_des_bornes"].update(sombre=False, arrivee="route du Val",
    grid=["########################",
          "########################",
          "oooooo######o#.oo..#####",
          "#ooooooooo..o#.....#.ooo",
          "...ooooooo..o#.....#..oo",
          "...o.oo......###.###.o..",
          ".............#..........",
          "........................",
          "........................",
          "........................",
          "...###.##....#..........",
          "ooo#....#oo.oo..........",
          "ooo#....#oo..o........oo",
          "ooo######...ooooo.oooo##",
          "#########..ooooooo######",
          "########################"],
    zones={"route du Val": [23, 8], "route des Terres": [0, 8], "devant la barrière": [15, 8], "porte de la tour": [16, 6], "salle de la tour": [16, 3],
           "devant la remise": [6, 9], "remise": [6, 11], "feu des soldats": [18, 12], "charrette de l'herboriste": [11, 12], "éboulis du nord": [4, 2]},
    description="Le péage du Pas des Bornes, vu de haut, dans la lumière froide d'une fin d'après-midi d'automne : la route du Roi, large et pavée, traverse "
                "toute l'image d'ouest en est, entre deux parois de roche grise ; au nord de la route, à l'est du milieu, la tour carrée du péage, sans toit "
                "sur l'image, son plancher de bois, sa porte au sud, dedans la table du péager et un lit de camp ; à l'angle de la tour et en face, de l'autre "
                "côté de la route, les deux bornes de la barrière, peintes en rouge et blanc ; de la borne du sud, un muret de blocs descend jusqu'à la roche ; "
                "au bord nord de la route, loin à l'ouest et loin à l'est, les deux bornes royales sculptées ; au sud-ouest, la remise de pierre, sa porte au "
                "nord, de la paille dedans ; entre la remise et le muret, la charrette bâchée de l'herboriste ; au sud-est, le camp des soldats, son feu, un "
                "râtelier de lances, deux bannières vertes ; deux tonneaux contre la tour ; au nord-ouest, des éboulis au pied de la paroi ; de l'herbe "
                "jaune, de la bruyère.",
    decor=[
        ("route du Roi, pavée", [[0, 7, 23, 9]], "Hautemure est à l'est, les Terres et Clavière à l'ouest"),
        ("tour du péage", [[13, 1, 19, 5]], "sans toit sur l'image ; deux guetteurs en haut ; sa porte donne sur la route"),
        ("bornes de la barrière, rouge et blanc", [[13, 6, 13, 6], [13, 10, 13, 10]], "la barrière du péage tient entre elles"),
        ("muret de blocs", [[13, 11, 13, 14], [12, 11, 12, 11], [12, 13, 16, 13], [11, 14, 17, 14]], "on l'enjambe en grimpant : terrain difficile ; c'est par là qu'on contourne la barrière en douce"),
        ("éboulis du nord", [[0, 2, 5, 2], [1, 3, 9, 3], [3, 4, 9, 4]], "terrain difficile ; on s'y cache"),
        ("parois de roche", [[0, 0, 23, 1], [6, 2, 11, 2], [0, 14, 8, 15], [18, 14, 23, 15]], ""),
        ("remise de pierre", [[3, 10, 8, 13]], "sans toit sur l'image ; une seule porte, au nord"),
        ("rochers du bord de la route", [[5, 5, 6, 5], [0, 11, 2, 13]], ""),
        ("bannières au griffon", [[17, 11, 17, 12], [21, 11, 22, 11]], "vertes, sur leurs hampes"),
        ("rochers de l'est", [[21, 3, 23, 4], [22, 12, 23, 12]], "terrain difficile"),
    ])

L["salle_de_griffemont"].update(sombre=False, arrivee="grande porte",
    grid=["########################",
          "######.#######..########",
          "##..ooooo....#..#ooooo##",
          "##...........#..........",
          "##ooo...ooo..#..#.....##",
          "##ooo...ooo..#..#.....##",
          "##ooo...ooo..#..#..ooo##",
          "##ooo...ooo.....########",
          "##ooo...ooo.....#.oooo.#",
          "##ooo...ooo..#..#.oooo.#",
          "##ooo...ooo..#..#......#",
          "##ooo...ooo..#.......oo#",
          "##...........#..#....oo#",
          "##...........#..#....oo#",
          "######..######.#########",
          "######..######.#########"],
    zones={"grande porte": [6, 13], "milieu de la salle": [6, 10], "haut bout": [6, 3], "devant la cheminée": [5, 8], "couloir": [14, 6], "porte du cabinet": [15, 3],
           "cabinet du baron": [19, 4], "armurerie": [19, 11], "porte du couloir": [14, 13], "porte secrète": [21, 3]},
    description="Le château de Griffemont, vu de haut, le soir, à la lueur des torches : à l'ouest, la grande salle au plancher de chêne sombre ; au nord, la "
                "haute table du baron sous sa nappe verte, et son siège sculpté contre le mur ; deux très longues tables de festin chargées de sangliers "
                "rôtis, un banc de chaque côté ; au milieu, entre elles, le grand griffon de pierre, ailes ouvertes, sur son socle ; devant la grande porte, "
                "au sud, un tapis d'ours ; la cheminée dans le mur de l'ouest ; à l'est de la salle, le couloir dallé de gris, du nord au sud, sa petite "
                "porte vers la cour tout au sud ; au nord-est, le cabinet du baron, un tapis rouge, le bureau couvert de lettres et de cartes, un fauteuil, "
                "une étagère de registres, une table de cartes ; au sud-est, l'armurerie dallée de pierre, un râtelier d'épées et de lances, un lit étroit.",
    decor=[
        ("haute table du baron, nappe verte", [[4, 2, 8, 2]], "on monte dessus"),
        ("table du festin de l'ouest et ses bancs", [[2, 4, 4, 11]], "chargée de plats ; on monte dessus, on se glisse dessous"),
        ("table du festin de l'est et ses bancs", [[8, 4, 10, 11]], "chargée de plats ; on monte dessus, on se glisse dessous"),
        ("griffon de pierre sur son socle", [[6, 6, 7, 8]], "grand comme un cheval, ailes ouvertes ; on se cache derrière"),
        ("tapis d'ours", [[6, 11, 7, 13]], ""),
        ("cheminée de la grande salle", [[0, 7, 1, 8]], "dans le mur de l'ouest"),
        ("couloir dallé", [[14, 1, 15, 15]], "étroit : deux de front, pas plus"),
        ("tapis rouge du cabinet", [[17, 3, 21, 6]], ""),
        ("bureau du baron, lettres et cartes", [[19, 2, 21, 2]], ""),
        ("étagère des registres", [[17, 1, 18, 2]], ""),
        ("table aux cartes", [[19, 6, 21, 6]], "des plans de coupe de la forêt"),
        ("râtelier de l'armurerie", [[18, 8, 21, 9]], "des épées, des lances, un bouclier"),
        ("lit de l'armurerie", [[21, 11, 22, 13]], ""),
    ])

L["cour_de_griffemont"].update(sombre=True, arrivee="perron du donjon",
    grid=["###..##############..###",
          "###...#############..###",
          "###...#####..#####...###",
          "###....####..#####...###",
          "###...........oo.......#",
          "###o....oo..........o###",
          "######.............#####",
          "##................o#..##",
          "##.........oo.........##",
          "##.........oo......#..##",
          "##.................#####",
          "#o.o.oo...............o#",
          "#oooo...o#o..o#oo...ooo#",
          "###########..###########",
          "xxxxxxxxxxx..xxxxxxxxxxx",
          "xxxxxxxxxxx..xxxxxxxxxxx"],
    zones={"perron du donjon": [11, 5], "milieu de la cour": [8, 7], "puits": [10, 9], "écuries": [3, 8], "devant le chenil": [17, 8], "chenil": [20, 8],
           "passage de la porte": [11, 12], "pont-levis": [11, 14], "poterne": [20, 4], "chemin de ronde ouest": [1, 12], "chemin de ronde est": [22, 12]},
    description="La cour du château de Griffemont, vue de haut, la nuit, sous la lune, à la lueur de deux feux et de quelques torches : des courtines épaisses "
                "tout autour, des pavés ; au nord, au milieu, la façade de pierre du grand donjon, sa grande porte et son perron de marches claires ; à "
                "l'ouest, les écuries de bois, trois stalles pleines de paille, ouvertes à l'est ; à l'est, le chenil de pierre, de la paille dedans, sa "
                "grille à l'ouest ; au milieu de la cour, le puits rond ; au sud, au milieu, le passage de la porte sous le treuil du pont-levis, puis le "
                "pont-levis baissé au-dessus des douves sèches ; des escaliers de pierre montent au chemin de ronde dans les deux angles du sud ; au "
                "nord-est, dans le mur de l'est, la poterne, sous une torche ; une charrette de foin et un râtelier près du perron, des bottes de foin "
                "devant les écuries, du bois en tas.",
    decor=[
        ("façade du grand donjon", [[5, 0, 18, 3]], "un mur de pierre haut de vingt mètres ; on n'y entre que par la grande porte"),
        ("perron du donjon, marches de pierre claire", [[10, 4, 13, 5]], "quatre marches ; on y monte sans peine"),
        ("écuries de bois, trois stalles", [[1, 6, 5, 10]], "des cloisons de planches qu'on enjambe, de la paille ; ouvertes à l'est ; les chevaux y sont"),
        ("chenil de pierre", [[19, 6, 21, 10]], "la meute du baron est dedans ; une seule grille, à l'ouest"),
        ("auvent du chenil", [[18, 7, 18, 7]], "un abri de planches contre le mur du chenil"),
        ("margelle du puits", [[11, 8, 12, 9]], "on y grimpe ; elle ne cache rien"),
        ("treuil du pont-levis et sa charpente", [[10, 12, 13, 12]], "au-dessus du passage ; la manivelle est à l'ouest"),
        ("tours de la porte", [[9, 12, 9, 13], [14, 12, 14, 13]], ""),
        ("pont-levis", [[11, 14, 12, 15]], "deux cases de large, sans garde-fou ; relevé, il ferme la sortie"),
        ("douves sèches", [[0, 14, 10, 15], [13, 14, 23, 15]], "six mètres de chute"),
        ("escaliers du chemin de ronde", [[1, 11, 1, 12], [2, 12, 4, 12], [20, 12, 22, 12], [22, 11, 22, 11]], "terrain difficile ; d'en haut, on voit et on tire sur toute la cour"),
        ("bottes de foin", [[5, 11, 6, 11]], "on s'y cache"),
        ("tas de bûches et souche", [[8, 12, 8, 12], [15, 12, 16, 12]], ""),
        ("courtine de l'est et son chemin de ronde", [[22, 0, 23, 10]], "la poterne la traverse"),
    ])

L["crypte_des_rois"].update(sombre=True, arrivee="bas de l'escalier",
    grid=["########################",
          "#ooo#####...#####...####",
          "#ooo#####...#####...####",
          "#ooo#####...#####...####",
          "#...######.#######.#####",
          "##..######.#######.#####",
          "##....oo.....oo.....o..#",
          "##..................o.##",
          "##..................o...",
          "##..................o.##",
          "##....oo.....oo..ooo...#",
          "###..###########.#######",
          "##oo..oo######o...o#####",
          "##oo..oo######o...o#####",
          "##oooooo######o...o#####",
          "########################"],
    zones={"bas de l'escalier": [2, 4], "devant la Porte des Rois": [2, 6], "allée des rois": [9, 8], "chapelle du Chasseur": [10, 3], "chapelle de la Reine": [18, 3],
           "ossuaire": [4, 13], "chapelle des Gisants": [16, 13], "autel des Gisants": [19, 8], "devant la porte d'Aubry": [21, 8]},
    description="La Crypte des Rois, sous l'Abbaye des Gisants, vue de haut, dans le noir, à la lueur de quelques cierges : au nord-ouest, l'escalier usé qui "
                "descend de l'abbaye, et à son pied la Porte des Rois ; une longue allée voûtée aux grandes dalles grises traverse toute l'image d'ouest en "
                "est ; contre ses murs, cinq tombeaux de pierre, quatre avec un roi ou une reine couché sur le couvercle, couronne en tête, épée sur la "
                "poitrine, le cinquième, au sud-est, neuf et ouvert, sans couvercle ; au nord, deux petites chapelles, chacune avec la statue d'une figure "
                "couronnée ; au sud-ouest, l'ossuaire, des tas de crânes et d'os ; au sud-est, la chapelle des Gisants, deux paillasses grises ; tout à "
                "l'est, l'autel de pierre noire couvert de cire, et devant lui un grand cercle tracé à la craie, plein de signes ; derrière l'autel, dans "
                "le mur de l'est, la porte sculptée d'Aubry ; des toiles d'araignée, des niches, des crânes au pied des tombeaux.",
    decor=[
        ("escalier de l'abbaye", [[1, 1, 3, 3]], "usé ; il remonte sous la tour de l'abbaye"),
        ("cercle de craie", [[17, 7, 19, 9]], "grand comme six pas, plein de signes ; on le rompt d'une action depuis une case de son bord"),
        ("vasque de pierre", [[20, 6, 20, 6]], ""),
        ("niche aux os du mur de l'ouest", [[1, 7, 1, 9]], ""),
        ("tas de crânes et d'os de l'ossuaire", [[2, 12, 3, 14], [6, 12, 7, 14], [4, 14, 5, 14]], "terrain difficile"),
        ("paillasses des Gisants", [[14, 12, 14, 14], [18, 12, 18, 14]], "deux couches de fourrure grise"),
        ("passages des chapelles", [[10, 4, 10, 5], [18, 4, 18, 5]], "étroits : un seul de front"),
    ])

L["tombeau_d_aubry"].update(sombre=True, arrivee="entrée",
    grid=["########################",
          "###########..###########",
          "##########.....#########",
          "#######........oo#######",
          "######.........ooo######",
          "#####..........oooo#####",
          "#####...........ooo.####",
          "###........oo....o...###",
          "###........oo..........#",
          "###........oo.......####",
          "#####...............####",
          "######.............#####",
          "#######..........#######",
          "#########......#########",
          "###########..###########",
          "########################"],
    zones={"entrée": [3, 8], "devant le tombeau": [10, 10], "tête du tombeau": [11, 5], "racines du Chêne": [17, 4], "niche du nord": [11, 1], "niche de l'est": [20, 8],
           "niche du sud": [11, 14]},
    description="Le tombeau d'Aubry le Premier, vu de haut, sous sa coupole, à la lueur d'or d'une seule vieille lampe : une salle ronde dans le roc, dont on "
                "voit les assises de pierre tout autour ; le sol de pierre pâle est gravé d'une grande feuille de chêne et de ses nervures ; au milieu, sur "
                "une marche ronde, le long tombeau de pierre, un roi barbu couché sur le couvercle, un cor de chasse dans les mains ; à sa tête, au nord, "
                "un coussin de velours rouge sombre, vide, et une petite lampe de bronze à la flamme orange ; au pied du tombeau, au sud, un grand chevalier "
                "de pierre, un genou à terre ; au nord-est, de grosses racines de chêne crèvent la voûte et rampent sur le sol ; trois niches dans le mur "
                "rond, au nord, à l'est et au sud ; à l'ouest, l'arche de l'entrée, et juste après elle une dalle gravée d'une bouche ouverte, noircie en rond.",
    decor=[
        ("marche ronde du tombeau", [[9, 6, 14, 10]], "une marche plus haut que le sol"),
        ("racines du Chêne-Roi", [[15, 3, 18, 6], [17, 7, 17, 7]], "terrain difficile ; elles viennent de très loin sous la terre"),
        ("arche de l'entrée", [[3, 7, 4, 9]], "elle vient de la Crypte des Rois"),
        ("dalle gravée d'une bouche ouverte", [[5, 7, 6, 8]], "noircie en rond ; des mots usés autour : « Sur moi, dis vrai. »"),
        ("niche du nord", [[11, 1, 12, 1]], "la niche du courage"),
        ("niche de l'est", [[20, 7, 20, 8]], "la niche de la vérité"),
        ("niche du sud", [[11, 14, 12, 14]], "la niche de la pitié"),
        ("sol gravé d'une feuille de chêne", [[7, 3, 16, 12]], ""),
    ])

L["village_avale"].update(sombre=True, arrivee="route du village",
    grid=["oooooooo########.ooooooo",
          "ooooooo.#......#.ooooooo",
          "ooooooo.#oo..oo#.ooooooo",
          "ooooooo.#oo..oo#.ooooooo",
          "o#####..###..###..######",
          "o#...#....o..oo...#.o#o#",
          "o#o................oo#o#",
          "o#...#............#.oo.#",
          "o#####.....oo.....#####o",
          "oo....ooo..ooo..o.....oo",
          "oo....ooo........oo...oo",
          "o#####o..........o#####o",
          "o#oo.............o.ooo#o",
          "o#oo.#.oooo..ooooo#ooo#o",
          "o#####ooooo..ooooo#####o",
          "ooooooooooo..ooooooooooo"],
    zones={"route du village": [11, 15], "puits": [10, 9], "parvis de l'église": [11, 5], "nef": [11, 3], "maison de l'ouest": [3, 7], "maison de l'est": [19, 7],
           "maison du sud-ouest": [4, 12], "maison du sud-est": [19, 12], "verger de l'est": [22, 10], "lisière du nord-ouest": [1, 0]},
    description="Pré-sur-Sauvelle, vu de haut, la nuit, sous la lune, avalé en une nuit par la forêt : au nord, au milieu, la petite église de pierre, sans "
                "toit sur l'image, ses quatre bancs, sa cloche de bronze, sa porte au sud ; quatre maisons de pierre et de bois, deux à l'ouest, deux à "
                "l'est, chacune sa porte vers la place ; dans celle du nord-est, un chêne énorme a poussé au milieu, ses racines partout ; celle du sud-est "
                "est pleine de ronces ; dans celle du sud-ouest, un lit ; au milieu de la place, le puits rond, entouré de vieux pavés ; des fougères, du "
                "lierre et des ronces partout ; des fourrés de ronces au nord-ouest et le long du sud ; les arbres du verger qui se pressent à l'est ; une "
                "charrette renversée à l'ouest du puits, un tas de planches à l'est ; un chemin de terre arrive au sud, au milieu ; deux lanternes tombées "
                "brûlent encore par terre.",
    decor=[
        ("fourrés de ronces", [[0, 0, 6, 3], [0, 4, 0, 14], [0, 15, 10, 15], [13, 15, 23, 15], [6, 14, 10, 14], [13, 14, 17, 14], [7, 13, 10, 13], [13, 13, 17, 13], [0, 9, 1, 10]],
         "terrain difficile qui écorche ; on s'y cache"),
        ("arbres du verger", [[17, 0, 23, 3], [22, 9, 23, 14]], "serrés, chargés de fruits ; ils avancent"),
        ("église : quatre bancs, la cloche au-dessus du chœur", [[9, 1, 14, 3]], "la corde de la cloche pend au milieu, à moitié prise dans le lierre"),
        ("chêne poussé dans la maison", [[19, 5, 22, 7]], "son tronc au milieu, ses racines sur tout le plancher : terrain difficile"),
        ("maison aux ronces", [[19, 12, 21, 13]], "pleine de ronces jusqu'aux fenêtres : terrain difficile qui écorche"),
        ("margelle du puits", [[11, 8, 12, 9]], "on y grimpe ; elle ne cache rien"),
        ("charrette renversée", [[7, 9, 8, 10]], "abri"),
        ("tas de planches du charron", [[16, 9, 16, 9]], ""),
        ("fougères de la place", [[6, 9, 6, 11], [10, 5, 10, 5], [13, 5, 13, 5], [13, 9, 13, 9], [17, 10, 18, 10], [17, 11, 17, 12]], "on s'y cache à plat ventre"),
        ("banc du parvis", [[14, 5, 14, 5]], ""),
        ("chemin de terre", [[11, 12, 12, 15]], "il vient de la route de Hautemure"),
    ])

L["cercle_des_commeres"].update(sombre=True, arrivee="sentier du sud",
    grid=["########################",
          "###########..###########",
          "#######ooo#..#ooo#######",
          "####o.....#..#.....o####",
          "###o..o..........o..o###",
          "###o.................o##",
          "##o.....o............o##",
          "##o........oo......o.o##",
          "##o.o......oo........o##",
          "##o..............ooo.o##",
          "##oo.............ooo.o##",
          "###o................o###",
          "####o..o........o..o####",
          "#####o.............o####",
          "#####oooooo..oooooo#####",
          "###########..###########"],
    zones={"sentier du sud": [11, 15], "cage du Cerf": [11, 4], "chaudron": [11, 10], "pierre de l'ouest": [5, 8], "pierre de l'est": [20, 7], "tourbière de l'est": [18, 9],
           "ronciers du nord-ouest": [4, 3], "bord du sud": [11, 13]},
    description="Le cercle des Commères, vu de haut, la nuit, à la lueur d'un feu vert : une clairière morte au plus noir de la Vieille-Chasse, fermée tout "
                "autour par des arbres morts et des ronces noires ; un seul sentier arrive au sud ; une terre battue grise, semée de feuilles mortes, d'os et "
                "de champignons pâles ; six pierres levées couvertes de mousse, en cercle ; au milieu, un gros chaudron de fer noir plein de flammes vertes ; "
                "au nord, au milieu, une cage tressée de ronces vivantes, grande comme une hutte ; au sud-est du chaudron, un siège fait de bois de cerf et "
                "d'os ; au nord-ouest du chaudron, un tas de fagots ; à l'est, une tourbière noire aux roseaux morts.",
    decor=[
        ("arbres morts et ronces noires", [[0, 0, 23, 0], [0, 1, 9, 1], [14, 1, 23, 1], [0, 2, 6, 15], [17, 2, 23, 15]], "on ne passe pas ; les ronces écorchent"),
        ("broussailles du bord", [[7, 2, 9, 2], [14, 2, 16, 2], [5, 14, 10, 14], [13, 14, 18, 14]], "terrain difficile ; on s'y cache"),
        ("cage de ronces vivantes", [[10, 0, 13, 3]], "grande comme une hutte ; ses murs de ronces repoussent ; sa grille est au sud"),
        ("tourbière noire", [[17, 9, 19, 10]], "terrain difficile ; une eau noire, des roseaux morts"),
        ("feuilles mortes, os et champignons", [[5, 5, 18, 12]], ""),
        ("sentier du sud", [[11, 13, 12, 15]], ""),
    ])



vr.L, vr.OUT = L, OUT          # the Val-Royal builder's sketch(), keep() and build() work on this file's maps


def paint(place: str) -> str:
    import repaint_rues          # its fal call and data: URIs
    prompt = vr.HEAD + L[place]["prompt"] + vr.TAIL
    body = {"prompt": prompt, "image_urls": [repaint_rues.uri(vr.sketch(place))], "num_images": 1, "aspect_ratio": "3:2", "output_format": "jpeg", "resolution": "2K"}
    try:
        got = repaint_rues.call(vr.MODEL, body)
    except Exception as e:          # one map failing does not stop the others
        return f"{place}: FAILED {type(e).__name__} {e}"
    got.resize((COLS * C, ROWS * C), Image.LANCZOS).save(OUT / f"{place}.jpg", quality=93)
    (OUT / f"{place}.prompt.txt").write_text(f"{vr.MODEL} over the sketch of tools/build_couronne_maps.py\n{prompt}\n", encoding="utf-8")
    return f"{place}: painted"


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    known = COVERS if cmd == "covers" else L
    names = list(known) if sys.argv[2:] == ["all"] and cmd != "paint" else sys.argv[2:]          # each paint is paid: its places by name, always
    if cmd not in ("sketch", "paint", "keep", "build", "covers") or not names or [n for n in names if n not in known]:
        sys.exit(__doc__ + f"\nunknown or missing names: {[n for n in names if n not in known]}\nmaps: {' '.join(L)}\ncovers: {' '.join(COVERS)}")
    OUT.mkdir(parents=True, exist_ok=True)
    if cmd == "sketch":
        for p in names:
            vr.sketch(p).save(OUT / f"sketch_{p}.png")
            print(OUT / f"sketch_{p}.png")
    elif cmd == "paint":
        with ThreadPoolExecutor(8) as pool:
            for line in pool.map(paint, names):
                print(line, flush=True)
    elif cmd == "keep":
        for p in names:
            vr.keep(p)
    elif cmd == "covers":          # what already exists is kept; delete a cover to paint it again
        import gen_art
        todo = [n for n in names if not (ART / f"aventure_{n}.jpg").exists()]
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda n: gen_art.generate(f"aventure_{n}", 1344, 768, vr.COVER + COVERS[n]), todo))
    else:
        import json
        for p in names:          # the grid, the zones and the scenery are written anew; the things already laid there stay until build_map_objects.py lays them again
            path = ROOT / "data" / "maps" / f"{p}.json"
            things = json.loads(path.read_text(encoding="utf-8")).get("objets") if path.exists() else None
            vr.build(p)
            if things is not None and path.exists():
                m = json.loads(path.read_text(encoding="utf-8"))
                m["objets"] = things
                path.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
