"""Sixteen battle maps for the open world's contracts (Alex, 14 Dec 2026: « Ne pas hésiter à créer des cartes pour les contrats, etc,
sinon on ne verra que les mêmes maps tout le temps »): contracts of data/adventures/monde-ouvert.md that played on a borrowed map which
only looked like their place now have their own (the moor of the barrows, the wheat fields of Pré-sur-Sauvelle, Aigueport's barge quay,
its poultry market and the Eel inn, Rochebise's square, castle and quarry, the unicorn's spring, Grand-Essart, the Golden Griffon, the
crypt and the sewers of Griffemont, the hag's feast, the baron's mage's study, a warehouse of Port-Lumineux).
Made as the Val-Royal's maps (tools/build_val_royal_maps.py, whose sketch and keep are used here): a colour-block sketch of each planned
grid, painted over by Gemini 3 Pro image edit in the realistic aerial style of the family's maps, then the grid, the zones, the scenery
and the things written by looking at the paint. Grid: "." free, "#" wall, "o" climbable / difficult, "~" water, "x" void.
Every command wants its places by name and touches only those. A map is written once, whole, with its things (THINGS below), after
the board has taken every one of them and put a party of five down on free ground: a test reading data/maps while this runs never
finds half a map.
Usage: python tools/build_contract_maps.py sketch place ...     -> runtime/contrats/sketch_<place>.png
       python tools/build_contract_maps.py paint place ...      -> runtime/contrats/<place>.jpg (one paid call each, ~0.15 USD)
       python tools/build_contract_maps.py keep place ...       -> web/art/map_<place>.jpg (+ .prompt.txt)
       python tools/build_contract_maps.py build place ...      -> data/maps/<place>.json, grid, zones, scenery and things
       ("all" in place of the names, except for paint: the sixteen maps of this file)"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_val_royal_maps as vr  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runtime" / "contrats"
COLS, ROWS, C = vr.COLS, vr.ROWS, vr.C

L = {}

# ================= the sketches: the planned grids, and what is drawn on them =================
# ops: ("r", colour, x0, y0, x1, y1) a rectangle in squares (x1, y1 excluded) ; ("d", colour, cx, cy, rx[, ry]) a disc

L["lande_des_tertres"] = {
    "sketch": ["........................"] * 16,
    "pal": {".": (112, 100, 96)},
    "ops": [("r", (158, 140, 112), 0, 8, 9, 10), ("r", (158, 140, 112), 8, 7, 17, 9), ("r", (158, 140, 112), 16, 6, 24, 8),
            ("d", (74, 96, 58), 5.5, 3.5, 3.0, 2.3), ("r", (40, 38, 38), 5, 5.3, 6, 6.1),
            ("d", (74, 96, 58), 18.5, 2.6, 2.3, 1.8), ("r", (40, 38, 38), 18, 4.0, 19, 4.7),
            ("d", (74, 96, 58), 13, 12.7, 2.6, 2.0), ("r", (40, 38, 38), 12.5, 10.4, 13.5, 11.1),
            ("d", (170, 168, 160), 20, 10.3, .3), ("d", (170, 168, 160), 21.5, 11.1, .3), ("d", (170, 168, 160), 21.6, 12.8, .3),
            ("d", (170, 168, 160), 20, 13.6, .3), ("d", (170, 168, 160), 18.5, 12.8, .3), ("d", (170, 168, 160), 18.5, 11.1, .3),
            ("r", (104, 70, 40), 9.6, 9.3, 11.6, 10.5), ("r", (150, 110, 60), 11.9, 9.8, 12.6, 10.5), ("r", (150, 110, 60), 9.0, 10.7, 9.7, 11.4),
            ("d", (150, 160, 60), 2, 12.5, .8), ("d", (150, 160, 60), 22, 4.2, .8), ("d", (150, 160, 60), 8.5, 13.8, .7), ("d", (150, 160, 60), 14.5, 4.5, .8),
            ("d", (140, 138, 134), 1.5, 6, .7), ("d", (140, 138, 134), 16.2, 10.4, .6)],
    "prompt": "A windswept heather moor on a grey afternoon: purple-brown heather, rough yellow grass, patches of bare earth. A rutted dirt road "
              "(the pale band) crosses the picture from the left edge to the right edge, with two gentle bends. Three ancient burial mounds (the "
              "dark green ovals): low round grassy barrows, each with a small doorway of three big dark stones, two uprights and a lintel, closed "
              "by a stone slab (the dark block on the edge of each oval): a large one top left, a smaller one top right, one at the bottom middle. "
              "Withered flower wreaths lie before the mound doorways. Bottom right: a ring of six small weathered standing stones (the grey dots), "
              "long grass between them. Just below the road, left of the middle: a wooden farm cart overturned on its side with a broken wheel "
              "(brown block), two crates and straw spilled beside it. A few yellow-flowered gorse bushes (the yellow-green dots) and two grey "
              "boulders.",
}

L["bles_de_la_sauvelle"] = {
    "sketch": ["........................",
               ".................######.",
               ".................#....#.",
               ".................#....#.",
               ".................#....#.",
               ".................##.###.",
               "........................",
               "........................",
               ".................o......",
               ".................o......",
               ".................o......",
               "oooo.oooo........o......",
               "........................",
               ".................o......",
               ".................o......",
               ".................o......"],
    "pal": {"#": (70, 66, 62), ".": (198, 164, 70), "o": (128, 118, 104)},
    "ops": [("r", (104, 140, 62), 18, 6, 24, 16), ("r", (176, 158, 104), 0, 12, 17, 16),
            ("r", (172, 150, 110), 11, 10, 13, 16), ("d", (186, 184, 176), 12, 7.5, 2.6),
            ("r", (150, 122, 80), 18, 2, 22, 5),
            ("d", (150, 118, 52), 4, .8, .7), ("d", (150, 118, 52), 5.6, 1.9, .7), ("d", (150, 118, 52), 7.2, 3.0, .7), ("d", (150, 118, 52), 8.8, 4.1, .7),
            ("d", (150, 118, 52), 15.4, 8.6, .7), ("d", (150, 118, 52), 17.0, 9.7, .7), ("d", (150, 118, 52), 18.6, 10.6, .7),
            ("d", (98, 70, 44), 20.3, 11.6, 1.4),
            ("d", (214, 190, 96), 3, 13.6, .9), ("d", (214, 190, 96), 5.6, 14.2, .9),
            ("d", (40, 84, 44), 2.8, 4.6, 1.6), ("r", (90, 60, 36), 7.9, 6.2, 8.1, 7.4), ("r", (90, 60, 36), 7.4, 6.5, 8.6, 6.7),
            ("d", (134, 132, 128), 22, 14, 1.0), ("d", (134, 132, 128), 21, 14.8, .6)],
    "prompt": "Ripe golden wheat fields on a hot late-summer afternoon. A cart track of pale earth comes up from the bottom middle to a large "
              "round threshing floor paved with big flat grey stones, in the middle of the picture (the pale disc), with a few sheaves and a "
              "wooden flail on it. Top right: a small stone barn with its roof removed (dark walls), straw on its earth floor, one doorway in its "
              "bottom wall. A long straight furrow of flattened, broken wheat and churned earth (the line of darker dots) runs diagonally from the "
              "top left across the fields, disappears under the threshing floor and ends on the right in a round crater of freshly churned brown "
              "earth (the brown disc), as if something huge had swum under the ground. Low dry-stone walls (the grey-brown lines): one across the "
              "left side with a gap, one down the right side with a gap. Right of that wall: a green pasture, with a rocky outcrop of grey "
              "boulders in the bottom right corner. Bottom left, below the wall: pale mown stubble with two round haystacks (yellow discs). On the "
              "left: one big oak tree seen from above (dark green disc). Left of the threshing floor: a scarecrow on a pole.",
}

L["quai_aux_barges"] = {
    "sketch": ["###########..###########",
               "#........##..##........#",
               "#........##..##........#",
               "#........##..##........#",
               "#........##..##........#",
               "#........##..##........#",
               "####..#####..####..#####",
               "........................",
               "........................",
               "........................",
               "........................",
               "~~~~~~~~~~~~~~~~~~~~~~~~",
               "~~~~~~~~~~~~~~~~~~~~~~~~",
               "~~~~~~~~~~~~~~~~~~~~~~~~",
               "~~~~~~~~~~~~~~~~~~~~~~~~",
               "~~~~~~~~~~~~~~~~~~~~~~~~"],
    "pal": {"#": (62, 60, 62), ".": (140, 136, 128), "~": (58, 84, 96)},
    "ops": [("r", (150, 112, 74), 1, 1, 9, 6), ("r", (170, 60, 60), 2, 2, 5, 2.8), ("r", (60, 90, 170), 2, 3.8, 5, 4.6), ("r", (200, 170, 70), 6, 2.6, 8.4, 3.4),
            ("r", (120, 116, 110), 15, 1, 23, 6), ("d", (96, 66, 40), 16, 2, .45), ("d", (96, 66, 40), 17, 2, .45), ("d", (96, 66, 40), 18, 2, .45),
            ("d", (96, 66, 40), 16, 3.1, .45), ("d", (96, 66, 40), 21, 4.5, .45), ("d", (96, 66, 40), 22, 4.5, .45), ("r", (176, 160, 120), 20, 1.3, 22.6, 2.4),
            ("r", (128, 126, 120), 11, 0, 13, 7),
            ("r", (110, 76, 46), 2, 11.5, 10, 13.7), ("r", (110, 76, 46), 14, 12.1, 22, 14.3),
            ("d", (84, 56, 34), 4, 12.6, .4), ("d", (84, 56, 34), 5, 12.6, .4), ("d", (84, 56, 34), 7, 12.6, .4), ("d", (84, 56, 34), 8, 12.6, .4),
            ("d", (84, 56, 34), 16, 13.2, .4), ("d", (84, 56, 34), 17, 13.2, .4), ("d", (84, 56, 34), 20, 13.2, .4),
            ("r", (150, 112, 70), 5.6, 10.6, 6.4, 11.7), ("r", (150, 112, 70), 18.6, 10.6, 19.4, 12.3),
            ("d", (104, 72, 44), 12, 9.3, .8), ("r", (104, 72, 44), 11.85, 9.3, 12.15, 11.4),
            ("d", (96, 66, 40), 1.5, 9.6, .45), ("d", (96, 66, 40), 2.5, 9.7, .45), ("d", (96, 66, 40), 2, 8.8, .45),
            ("r", (136, 100, 62), 8, 8.8, 9.6, 10.1), ("r", (120, 84, 50), 14.3, 7.5, 16, 8.5),
            ("r", (170, 50, 44), 20.2, 8.4, 22, 9.8), ("r", (112, 78, 46), 6.4, 6.75, 7.6, 7.05)],
    "prompt": "The river quay of a market town at grey dawn, a light mist on the water, a few lanterns still lit. Along the bottom: a wide calm "
              "river (the blue band), and moored along the quay two long flat wooden river barges (the long brown blocks) loaded with wine "
              "barrels, each joined to the quay by a narrow plank gangway. Above the river: the stone quay, wide, paved with big worn flagstones, "
              "its edge straight, with iron mooring rings; on it a wooden treadwheel crane in the middle (brown disc and arm), a stack of barrels "
              "on the left, a pile of crates, a two-wheeled handcart, and on the right a small wooden toll booth with a red and white barrier "
              "pole (the red block). Along the top: two large stone buildings with their roofs removed (dark walls), separated by a cobbled street "
              "that comes down the top middle to the quay. Left building: a cloth hall with a plank floor, long tables covered with bolts of "
              "coloured cloth, one wide doorway in its bottom wall and a wooden notice board fixed on the wall just right of that doorway. Right "
              "building: a warehouse with a flagstone floor, rows of barrels and a heap of sacks, one wide doorway in its bottom wall.",
}

L["marche_aux_volailles"] = {
    "sketch": ["########..##############",
               "########..##########~~~~",
               "##................##~~~~",
               "##..................~~~~",
               "##..................~~~~",
               "....................~~~~",
               "....................~~~~",
               "##..................~~~~",
               "##..................~~~~",
               "##..................~~~~",
               "##..................~~~~",
               "##..................~~~~",
               "##..................~~~~",
               "##................##~~~~",
               "########..##########~~~~",
               "########..##############"],
    "pal": {"#": (64, 60, 60), ".": (142, 136, 126), "~": (60, 92, 104)},
    "ops": [("d", (176, 174, 168), 9.5, 7.5, 1.4), ("d", (70, 120, 150), 9.5, 7.5, .9),
            ("r", (190, 60, 50), 3, 3, 6, 4.2), ("r", (60, 100, 180), 7.5, 3, 10.5, 4.2), ("r", (214, 180, 70), 12, 3, 15, 4.2),
            ("r", (70, 140, 80), 3, 11, 6, 12.2), ("r", (190, 60, 50), 12, 11, 15, 12.2),
            ("r", (190, 160, 90), 4, 6, 5.5, 7), ("r", (190, 160, 90), 4, 8.6, 5.5, 9.6), ("r", (190, 160, 90), 13, 6.4, 15, 7.4), ("r", (190, 160, 90), 14, 9, 15.5, 10),
            ("d", (96, 66, 40), 17.5, 4, .45), ("d", (96, 66, 40), 18.4, 4.6, .45), ("d", (96, 66, 40), 18, 11, .45),
            ("r", (110, 76, 46), 20.4, 5, 22.6, 12), ("r", (150, 112, 70), 19.4, 8, 20.6, 8.8),
            ("d", (176, 176, 176), 8, 10.2, .4), ("d", (176, 176, 176), 16.5, 7.6, .4)],
    "prompt": "A small poultry market square beside a river in a market town, on a bright morning. On the right: the river (the blue band) and "
              "the straight stone edge of the quay, one flat wooden barge moored along it (the brown block), joined to the quay by a plank "
              "gangway. The square is paved with cobblestones scattered with straw and feathers; it is closed on the left, at the top and at the "
              "bottom by stone house walls (the dark blocks) with three street openings: one in the left side, one at the top, one at the bottom. "
              "In the middle: a round stone fountain with clear water. Five market stalls with striped cloth awnings (the coloured blocks): three "
              "in a row near the top, two near the bottom. Stacks of wicker poultry cages (the yellow-brown blocks), several fallen over and "
              "broken open, empty; baskets of eggs; a few barrels near the quay. Two life-size grey stone statues stand among the stalls (the two "
              "grey dots), very detailed, seen from above.",
}

L["auberge_de_l_anguille"] = {
    "sketch": ["########################",
               "#..............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "#......................#",
               "#..............#.......#",
               "#..............#########",
               "#..............#.....###",
               "#..............#.....###",
               "#....................###",
               "#..............#........",
               "#..............#.....#..",
               "#..............#.....###",
               "#..............#########",
               "#####..#################",
               "........................"],
    "pal": {"#": (58, 52, 48), ".": (136, 96, 62)},
    "ops": [("r", (232, 130, 40), 1, 5.6, 1.8, 8), ("r", (70, 46, 30), 9, 1.6, 14, 2.4),
            ("d", (100, 66, 40), 4, 3.6, .8), ("d", (100, 66, 40), 4.2, 11, .8), ("d", (100, 66, 40), 8, 7.6, .8), ("d", (100, 66, 40), 12, 11.5, .8),
            ("r", (100, 66, 40), 8.5, 4.3, 12.5, 5.1),
            ("r", (170, 110, 84), 16, 1, 23, 6), ("r", (232, 130, 40), 20.4, 1, 22.9, 1.8), ("r", (214, 130, 70), 16.1, 1.05, 19, 1.5), ("r", (110, 76, 46), 17.6, 3.1, 20.6, 4),
            ("r", (88, 84, 78), 16, 7, 21, 13), ("d", (84, 56, 34), 16.7, 7.7, .55), ("d", (84, 56, 34), 18, 7.7, .55), ("d", (84, 56, 34), 19.3, 7.7, .55),
            ("r", (120, 84, 50), 16.2, 11.6, 17.8, 12.8),
            ("r", (52, 40, 30), 21, 10, 24, 11), ("r", (52, 40, 30), 22, 11, 24, 12),
            ("r", (128, 124, 118), 0, 15, 24, 16)],
    "prompt": "The ground floor of a riverside town inn at night, with the roof removed, warm candle light. The large room on the left: the "
              "common room, a floor of old dark planks, a big stone fireplace with a fire in the middle of its left wall (orange block), a long "
              "wooden bar counter near the top wall with kegs behind it (dark block), four round tables with stools and one long table with "
              "benches. In its bottom wall, near the left: the front doorway, opening onto a strip of cobbled street along the bottom edge of "
              "the picture. Top right room: the kitchen, a terracotta tile floor, a cooking hearth with a fire in its top right corner, a work "
              "table in the middle, and a rack of shining copper pots and pans along its top wall (the copper block); one doorway in its left "
              "wall. Bottom right room: the store cellar, a floor of beaten earth and flagstones, three big wine barrels along its top wall, "
              "crates, hanging hams and sausages; one doorway in its left wall. In the cellar's right wall, a rough hole broken through the "
              "masonry, rubble on the floor, opens into a narrow low tunnel dug in dark earth, held by wooden props, which runs to the right edge "
              "of the picture (the dark brown band).",
}

L["place_de_rochebise"] = {
    "sketch": ["######..########........",
               "#....#..#......#........",
               "#....#..#......#........",
               "#....#..#......#........",
               "###.##..#......#........",
               "........###..###........",
               "..................######",
               "..................#....#",
               ".......................#",
               "..................#....#",
               "######............######",
               "#....#..................",
               "#.......................",
               "#....#...........oooooo.",
               "######...........o....o.",
               ".................o....o."],
    "pal": {"#": (72, 72, 76), ".": (230, 234, 240), "o": (112, 80, 50)},
    "ops": [("r", (196, 196, 192), 10, 9, 14, 16), ("r", (196, 196, 192), 17, 0, 20, 6), ("r", (196, 196, 192), 12, 6, 19, 9),
            ("r", (124, 120, 114), 9, 1, 15, 5), ("r", (236, 220, 150), 11, 1, 13, 1.7), ("r", (104, 72, 44), 9.4, 2.6, 11.2, 2.9), ("r", (104, 72, 44), 12.8, 2.6, 14.6, 2.9),
            ("r", (104, 72, 44), 9.4, 3.6, 11.2, 3.9), ("r", (104, 72, 44), 12.8, 3.6, 14.6, 3.9),
            ("r", (146, 104, 70), 1, 1, 5, 4), ("r", (232, 130, 40), 1, 1, 1.7, 2), ("r", (146, 104, 70), 19, 7, 23, 10), ("r", (232, 130, 40), 22.2, 7, 23, 8),
            ("r", (146, 104, 70), 1, 11, 5, 14), ("r", (232, 130, 40), 1, 13, 1.7, 14),
            ("d", (150, 148, 144), 11.5, 8, 1.0), ("d", (100, 98, 96), 11.5, 8, .35),
            ("r", (150, 150, 152), 6.2, 6.6, 7.4, 7.7), ("r", (150, 150, 152), 7.6, 6.6, 8.8, 7.7), ("r", (150, 150, 152), 6.8, 7.9, 8, 8.9),
            ("r", (112, 80, 50), 14.2, 6.7, 16.2, 7.6),
            ("d", (30, 66, 44), 21.8, 2.4, 1.5), ("d", (250, 252, 255), 20, 4.3, 1.6, .9),
            ("r", (206, 184, 120), 18, 14, 22, 16), ("d", (150, 148, 144), 7.2, 12, .8), ("d", (40, 50, 60), 7.2, 12, .4)],
    "prompt": "The square of a quarrymen's mountain village under snow, on an overcast winter day. Deep snow everywhere, with paths of dirty "
              "trampled snow: one comes in from the bottom middle, crosses the square and leaves at the top right, toward the castle. Top middle: "
              "a small grey stone church with its roof removed (dark walls), a flagstone floor, an altar with candles against its top wall (the "
              "yellow block), four wooden benches, its doorway in the middle of its bottom wall. Three small houses of grey stone with their roofs "
              "removed, each with a plank floor, a hearth with a fire, a bed and a table: one top left (its doorway in its bottom wall), one on "
              "the right (its doorway in its left wall), one bottom left (its doorway in its right wall). In the middle of the square: a tall "
              "stone cross standing on three round stone steps (the grey disc). Left of it: three big square blocks of freshly cut grey stone "
              "(the grey squares) and, right of the cross, a heavy wooden sledge for hauling stone (brown block). Bottom right: a sheep pen "
              "enclosed by a low wooden fence (the brown line), straw on the ground inside, open at the bottom. Top right corner: one tall dark "
              "fir tree seen from above, with a big smooth snowdrift at its foot. Near the bottom left house: a round stone well.",
}

L["chateau_de_rochebise"] = {
    "sketch": ["########################",
               "#......#.......#.......#",
               "#......#.......#.......#",
               "#......#...............#",
               "#......#.......#.......#",
               "###.####.......#########",
               "#......................#",
               "#......................#",
               "#......................#",
               "#oo..................oo#",
               "###########..###########",
               "###########..###########",
               "........................",
               "........................",
               "........................",
               "........................"],
    "pal": {"#": (64, 64, 70), ".": (188, 190, 194), "o": (150, 148, 144)},
    "ops": [("r", (236, 240, 246), 0, 12, 24, 16), ("r", (200, 200, 198), 10, 12, 14, 16),
            ("r", (120, 120, 126), 0, 10, 11, 11), ("r", (120, 120, 126), 13, 10, 24, 11), ("r", (170, 170, 172), 11, 10, 13, 12),
            ("r", (146, 104, 70), 1, 1, 7, 5), ("r", (232, 130, 40), 1, 1.6, 1.7, 3.4), ("r", (100, 66, 40), 3, 2.4, 6, 3.2),
            ("r", (126, 122, 116), 16, 1, 23, 5), ("d", (170, 168, 162), 21.6, 2.2, 1.1), ("d", (90, 88, 86), 21.6, 2.2, .35),
            ("d", (150, 148, 144), 10.5, 2.6, 1.0), ("d", (30, 40, 52), 10.5, 2.6, .5), ("r", (120, 84, 50), 12.6, 1.2, 14.6, 2),
            ("r", (110, 76, 46), 3, 6.6, 5.2, 7.7), ("r", (110, 76, 46), 17, 7, 19.2, 8.1), ("d", (236, 130, 40), 8.6, 7.6, .4),
            ("r", (150, 120, 90), 13.5, 6.4, 14.4, 7.2), ("r", (150, 120, 90), 6, 8.6, 6.9, 9.4),
            ("d", (140, 140, 144), 4, 13.6, .9), ("d", (140, 140, 144), 19, 14.2, 1.0), ("d", (140, 140, 144), 7.2, 14.8, .6), ("d", (140, 140, 144), 16.4, 12.9, .6)],
    "prompt": "A small mountain castle under snow on a grey winter day. The bottom quarter of the picture is outside the walls: a slope of deep "
              "snow, with a trampled road coming up the bottom middle to the gate and four big grey boulders half buried in the snow. Across the "
              "whole picture: the thick south curtain wall, seen from its top, with a wall-walk and crenellations (the grey band above the dark "
              "band), and in its middle the gate passage, a plain opening two squares wide. Inside, above the wall: the castle yard, cobblestones "
              "under dirty trampled snow, crowded with refugees' belongings: two loaded farm carts (brown blocks), bundles, blankets, baskets, a "
              "small campfire (orange dot), and stone stairs going up to the wall-walk in the two bottom corners of the yard (the light grey "
              "steps). Top left room: the lord's hall, roof removed, a plank floor, a long table with benches, a fireplace with a fire on its left "
              "wall; its doorway in its bottom wall. Top right room: the ground floor of the square keep, flagstones, a spiral stair in its top "
              "right corner (grey disc), weapon racks; its doorway in its left wall. Top middle, between the two buildings: a nook of the yard "
              "with a round stone well and a woodpile.",
}

L["carriere_de_rochebise"] = {
    "sketch": ["##########..############",
               "##########..############",
               "#######..........#######",
               "####oo............oo####",
               "###ooo............ooo###",
               "##ooo..............ooo##",
               "##oo................oo##",
               "#ooo................ooo#",
               "#oo..................oo#",
               "#oo..................oo#",
               "#o....................o#",
               "#o....................o#",
               "#......................#",
               "##....................##",
               "####................####",
               "########........########"],
    "pal": {"#": (70, 70, 74), ".": (156, 152, 144), "o": (184, 180, 172)},
    "ops": [("r", (18, 16, 16), 10, 0, 12, 2), ("r", (96, 60, 40), 10.3, 2, 10.5, 8.4), ("r", (96, 60, 40), 11.5, 2, 11.7, 8.4), ("r", (128, 70, 44), 10.2, 4, 11.8, 5.2),
            ("r", (128, 92, 56), 9, 8.3, 13.6, 10), ("d", (110, 76, 46), 14.8, 8.4, .8), ("r", (110, 76, 46), 12.4, 8.25, 14.8, 8.55),
            ("r", (132, 132, 136), 4, 11, 5.2, 12.1), ("r", (132, 132, 136), 5.5, 11.3, 6.7, 12.4), ("r", (132, 132, 136), 4.6, 12.4, 5.8, 13.3), ("r", (132, 132, 136), 17, 11, 18.4, 12.2),
            ("r", (132, 132, 136), 6.5, 5.5, 7.6, 6.5),
            ("r", (112, 80, 50), 8, 12.6, 10.6, 13.6), ("r", (132, 132, 136), 8.5, 12.75, 9.7, 13.45),
            ("r", (118, 86, 54), 16.6, 4.6, 19.6, 6.2),
            ("d", (240, 242, 246), 1.5, 14.6, 1.2), ("d", (240, 242, 246), 22.5, 14.6, 1.2), ("d", (240, 242, 246), 4, .8, 1.6, .7), ("d", (240, 242, 246), 19.5, .8, 1.8, .7)],
    "prompt": "An open-air stone quarry cut into a grey mountainside, on a cold clear day. All round (the darkest blocks): sheer faces of grey "
              "rock seen from above, patches of snow on their tops. Inside them, on the left and on the right: stepped terraces of cut rock, "
              "like giant stairs (the lighter grey bands), with drill holes and chisel marks. The quarry floor is flat, pale rock dust and stone "
              "chips. Top middle: the black mouth of an old mine tunnel in the rock face, framed with heavy timber props; two rusty iron rails "
              "come out of it and run straight down to the middle of the quarry, a rusty ore cart standing on them. In the middle, at the end of "
              "the rails: a loading platform of thick wooden planks (brown block) and, at its right end, a wooden crane with a rope and an iron "
              "hook (brown disc and arm). Scattered on the floor: big square blocks of cut grey stone (the grey squares), a heavy wooden sledge "
              "loaded with one block near the bottom, wedges and hammers. On the right, against the terraces: an open-fronted wooden tool "
              "shelter (brown block). The quarry opens at the bottom middle onto a rutted road. Thin snow in the corners.",
}

L["source_de_la_licorne"] = {
    "sketch": ["oooooooooooooooooooooooo",
               "oooo................oooo",
               "ooo..................ooo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "oo......................",
               "......................oo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "ooo..................ooo",
               "ooooooooo...oooooooooooo",
               "ooooooooo...oooooooooooo"],
    "pal": {".": (52, 78, 70), "o": (14, 26, 30)},
    "ops": [("r", (84, 84, 70), 9, 12, 12, 16), ("r", (84, 84, 70), 0, 8, 3, 9), ("r", (84, 84, 70), 21, 7, 24, 8),
            ("r", (60, 110, 150), 12.4, 6.4, 13.2, 8.6), ("r", (60, 110, 150), 12.8, 8.2, 14, 9.0), ("r", (60, 110, 150), 13.6, 8.6, 14.4, 11.4),
            ("r", (60, 110, 150), 14, 11, 15.6, 11.8), ("r", (60, 110, 150), 15, 11.4, 15.8, 14), ("r", (60, 110, 150), 15.4, 13.6, 17, 14.4), ("r", (60, 110, 150), 16.4, 14, 17.2, 16),
            ("d", (22, 40, 30), 11.5, 2.4, 2.1), ("d", (60, 44, 32), 11.5, 2.4, .7),
            ("d", (170, 220, 236), 11.5, 5.7, 2.2, 1.5),
            ("d", (128, 130, 126), 5, 6, .9), ("d", (128, 130, 126), 4.2, 7.4, .7), ("d", (128, 130, 126), 6, 7.6, .6),
            ("r", (86, 62, 40), 17, 5, 20.6, 5.8),
            ("d", (60, 120, 70), 19, 10, 1.2), ("d", (60, 120, 70), 6.5, 11.4, 1.1),
            ("d", (22, 40, 30), 3.6, 12, 1.3), ("d", (22, 40, 30), 20.4, 12.6, 1.3), ("d", (22, 40, 30), 3.4, 3.4, 1.3), ("d", (22, 40, 30), 20.6, 3.2, 1.3)],
    "prompt": "A hidden glade deep in an ancient oak forest on a moonless night, lit by starlight and by a softly glowing spring; dim and blue, "
              "but every part of the map stays readable. All round the edges (the black-green band): dense forest, the crowns of huge old oaks "
              "seen from above, thick undergrowth. The ground of the glade is short grass, moss and small white flowers. Top middle: one "
              "colossal ancient oak (the big dark disc), its thick roots reaching down to a spring pool just below it (the pale blue oval): "
              "clear water glowing with a soft silver-blue light, ringed with mossy stones. From the pool a narrow brook (the blue line) winds "
              "down to the bottom right and leaves the glade. On the left: three mossy grey boulders. On the right: a long fallen tree trunk "
              "covered in moss (brown block) and a patch of tall ferns (green disc); another patch of ferns bottom left. Four big oaks stand "
              "inside the glade near its corners, their dark crowns seen from above (dark discs). Three narrow earth paths enter the glade: at "
              "the bottom middle, in the middle of the left side and in the middle of the right side. Fireflies, a thin drifting mist.",
}

# painted twice: the first came out as a drawing with ink outlines, its griffons seen from the side
L["griffon_d_or"] = {
    "sketch": ["########################",
               "#.....#..........#.....#",
               "#.....#..........#.....#",
               "#.....#..........#.....#",
               "#.....#................#",
               "#.....#..........#.....#",
               "###.###..........#######",
               "#................#.....#",
               "#................#.....#",
               "#......................#",
               "#................#.....#",
               "#................#.....#",
               "#########..#############",
               "........................",
               "........................",
               "........................"],
    "pal": {"#": (60, 54, 50), ".": (156, 108, 66)},
    "ops": [("r", (132, 130, 126), 0, 13, 24, 16), ("d", (176, 174, 170), 4, 14.4, .9),
            ("d", (120, 116, 110), 11.5, 4.6, 1.2), ("d", (236, 130, 40), 11.5, 4.6, .75),
            ("r", (104, 68, 40), 8, 7.4, 12.4, 8.2), ("r", (104, 68, 40), 8, 9.8, 12.4, 10.6),
            ("d", (104, 68, 40), 2.6, 8.6, .8), ("d", (104, 68, 40), 4.6, 10.4, .8),
            ("r", (70, 46, 30), 15.2, 1.6, 16, 5.6),
            ("r", (40, 120, 60), 8.4, 1, 9.6, 1.5), ("r", (40, 120, 60), 13.4, 1, 14.6, 1.5), ("d", (226, 190, 60), 11.5, 1.5, .4),
            ("r", (112, 78, 46), 11.3, 11.6, 12.6, 11.95),
            ("r", (150, 40, 40), 1.4, 1.4, 5.6, 5.6), ("r", (104, 68, 40), 2.2, 2.2, 4.4, 3.1),
            ("r", (170, 110, 84), 18, 1, 23, 6), ("r", (232, 130, 40), 20.6, 1, 22.9, 1.8), ("r", (110, 76, 46), 19, 3.2, 21.4, 4),
            ("r", (176, 140, 100), 19.4, 7, 23, 7.7), ("r", (164, 128, 90), 19.4, 7.7, 23, 8.4), ("r", (150, 116, 80), 19.4, 8.4, 23, 9),
            ("d", (84, 56, 34), 19, 11, .45), ("d", (84, 56, 34), 20, 11, .45)],
    "prompt": "The ground floor of a rich inn on the square of a castle town, in the evening, with the roof removed, warm firelight. Along the "
              "bottom edge of the picture: the cobbled town square outside, with a stone statue of a griffon on a pedestal on the left (grey "
              "disc); the inn's front doorway is in the middle of its bottom wall. Inside, the big L-shaped common room: a polished plank "
              "floor; in its upper middle a round open fire pit ringed with stones (orange disc in a grey ring); below it two long tables "
              "with benches; two round tables in the left part; a long bar counter with kegs along the room's right wall (dark block); green "
              "and gold banners hanging on the top wall and, between them, a small golden griffon statuette on a shelf; a wooden notice board "
              "with pinned papers on the wall just right of the front doorway. Top left room: a private study with a red carpet, a writing desk "
              "with ledgers and two chairs; its doorway in its bottom wall. Top right room: the kitchen, a tile floor, a big cooking hearth with "
              "a fire in its top right corner, a work table; its doorway in its left wall. Bottom right room: the stair hall, a wooden staircase "
              "going up along its top wall (the light bands), two barrels; its doorway in its left wall. "
              "The result must look like a real photograph taken by a drone straight above a real place: no drawing, no illustration, no ink "
              "outlines, no cartoon or painted look; every object, the statues too, is seen from straight above.",
}

L["crypte_de_griffemont"] = {
    "sketch": ["###########..###########",
               "###########..###########",
               "###########..###########",
               "########........########",
               "########........########",
               "#......#........#......#",
               "#......#........#......#",
               "#......................#",
               "#......................#",
               "#......#........#......#",
               "#......#........#......#",
               "###########..###########",
               "######............######",
               "######............######",
               "######............######",
               "########################"],
    "pal": {"#": (26, 26, 32), ".": (74, 76, 86)},
    "ops": [("r", (110, 110, 116), 11, 0, 13, 1), ("r", (96, 96, 102), 11, 1, 13, 2), ("r", (84, 84, 90), 11, 2, 13, 3),
            ("d", (130, 128, 122), 11.2, 7, 1.6), ("d", (4, 4, 6), 11.2, 7, 1.15),
            ("r", (92, 64, 40), 13.6, 5.9, 14.5, 8.1), ("d", (150, 120, 60), 14.05, 7, .32),
            ("r", (168, 166, 160), 1.4, 5.3, 3.1, 6.1), ("r", (168, 166, 160), 4.1, 5.3, 5.8, 6.1), ("r", (168, 166, 160), 1.4, 9.9, 3.1, 10.7), ("r", (168, 166, 160), 4.1, 9.9, 5.8, 10.7),
            ("r", (168, 166, 160), 17.2, 5.3, 18.9, 6.1), ("r", (168, 166, 160), 19.9, 5.3, 21.6, 6.1), ("r", (168, 166, 160), 17.2, 9.9, 18.9, 10.7), ("r", (168, 166, 160), 19.9, 9.9, 21.6, 10.7),
            ("r", (236, 236, 232), 10, 13, 14, 14.2), ("d", (150, 150, 150), 7.6, 13.5, .6), ("d", (150, 150, 150), 16.4, 13.5, .6)],
    "prompt": "A baron's family crypt under a castle chapel, in the dark, lit by a few candles; dim, but every part of the map stays readable. "
              "Vaulted rooms of grey stone, big worn flagstones, dust, cobwebs, griffons carved on the walls. Top middle: a narrow stone stair "
              "coming down from the chapel (the grey bands) into the central hall. In the middle of the hall: a round bone pit, a black shaft "
              "ringed by a low wall of carved stone (the black disc in a grey ring), and just right of it a heavy wooden frame from which hangs "
              "an old bronze funeral bell (brown block, bronze dot). Left of the hall, through a wide opening: a burial vault with four stone "
              "tombs, a knight carved lying on each lid (the pale blocks); two of these lids are pushed aside and broken, the tombs open and "
              "empty. Right of the hall, through a wide opening: a second burial vault with four stone tombs of ladies; one is open, its lid "
              "cracked in two on the floor. Below the hall, behind a wall with one opening in its middle: the founder's chamber, with one great "
              "tomb of white marble in its middle (the white block) and a stone griffon statue on each side of it (the grey discs).",
}

L["egouts_de_griffemont"] = {
    "sketch": ["########################",
               "#...####..#..#..#..#####",
               "#...####..#..#..#..#####",
               "#...####..#..#..#..#####",
               "#...####..#..#..#..#####",
               "##.#####.##.##.##.######",
               "#......................#",
               "#~~~~~~~~~~~~~~~~~~~~~~~",
               "#~~~~~~~~~~~~~~~~~~~~~~~",
               "#........~~............#",
               "###.####.~~.######..####",
               "#....###.~~.###........#",
               "#....###.~~.###........#",
               "#....###.~~.###........#",
               "#....###.~~.###........#",
               "########.~~.############"],
    "pal": {"#": (30, 28, 28), ".": (92, 86, 76), "~": (52, 74, 48)},
    "ops": [("r", (150, 146, 138), 1, 1, 4, 1.8), ("r", (132, 128, 120), 1, 1.8, 4, 2.6), ("r", (112, 108, 100), 1, 2.6, 4, 3.4),
            ("r", (112, 80, 50), 5, 6.9, 6, 9.1), ("r", (112, 80, 50), 15, 6.9, 16, 9.1),
            ("d", (84, 74, 40), 19.5, 12.6, 1.9, 1.5), ("r", (150, 130, 70), 1.2, 12.6, 2.2, 14.6),
            ("d", (214, 218, 226), 13.4, 6.5, .22),
            ("r", (16, 16, 16), 22.8, 7, 23.2, 9), ("r", (16, 16, 16), 9, 14.8, 11, 15.2)],
    "prompt": "Old castle dungeons used as sewers, deep underground, in the dark, lit by two guttering wall torches; dim, but every part of the "
              "map stays readable. Vaulted tunnels of old wet brick and stone, slime, moss, the darkest blocks are solid masonry. Across the "
              "middle of the picture: a long sewer tunnel with a channel of murky green water two squares wide running along its middle (the "
              "green band) and a brick walkway on each side of it; two plank footbridges cross the channel. From the middle of that channel a "
              "second channel of the same water runs straight down to the bottom edge, with a walkway on each side, and leaves through a rusty "
              "iron grate. At the right edge the water comes in through another rusty iron grate. Above the tunnel: a row of four small prison "
              "cells side by side, each with one narrow doorway in its bottom wall, rotten straw and rusty chains inside. Top left: a small "
              "landing with a stone stair coming down (the light bands), one opening in its bottom wall. Bottom left: a small dry cell with a "
              "straw pallet (yellow block) and a bucket, one doorway in its top wall. Bottom right: a large cell with a wide opening in its top "
              "wall, most of its floor covered by a great heap of rotting refuse, bones and filth (the brown-green heap). One polished steel "
              "helmet lies on the upper walkway, strangely clean.",
}

L["festin_d_aglae"] = {
    "sketch": ["oooooooooooooooooooooooo",
               "ooooooo..........ooooooo",
               "oooo................oooo",
               "ooo..................ooo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "oo....................oo",
               "ooo..................ooo",
               "oooooooooo....oooooooooo",
               "oooooooooo....oooooooooo"],
    "pal": {".": (96, 58, 40), "o": (16, 16, 18)},
    "ops": [("r", (86, 70, 54), 10, 13, 14, 16),
            ("d", (176, 30, 26), 12, 2.6, 2.4), ("r", (40, 30, 26), 11.4, 4.8, 12.6, 5.8),
            ("r", (214, 204, 186), 9, 6.4, 15, 7.3), ("r", (214, 204, 186), 8, 6.4, 9, 12.4), ("r", (214, 204, 186), 15, 6.4, 16, 12.4),
            ("d", (236, 130, 40), 12, 10, 1.1), ("d", (14, 14, 14), 12, 10, .75),
            ("d", (150, 60, 36), 4.4, 6, 1.1, .5), ("d", (150, 60, 36), 3.8, 9.4, 1.1, .5), ("d", (150, 60, 36), 5.2, 12, 1.1, .5),
            ("d", (150, 60, 36), 19.6, 6, 1.1, .5), ("d", (150, 60, 36), 20.2, 9.2, 1.1, .5),
            ("r", (18, 14, 14), 4.6, 2.8, 7.4, 4.4), ("d", (90, 90, 96), 5.4, 3.6, .2), ("d", (90, 90, 96), 6.6, 3.6, .2),
            ("r", (60, 44, 34), 17.6, 11, 20.8, 13.2), ("d", (232, 130, 30), 18.2, 11.6, .3), ("d", (232, 130, 30), 19.4, 11.8, .3), ("d", (232, 130, 30), 18.6, 12.6, .3),
            ("d", (232, 130, 30), 20.2, 12.6, .3)],
    "prompt": "A clearing deep in an autumn forest at night, set for a sinister feast, lit by dozens of candles and by a fire; dim, but every "
              "part of the map stays readable. All round the edges (the black band): black forest, bare twisted trees and brambles seen from "
              "above; one earth path comes in at the bottom middle. The ground is covered with dead red and brown leaves. Top middle: one great "
              "maple tree with blood-red leaves seen from above (the red disc) and, just below it, a tall throne woven of branches, antlers and "
              "bones (the dark block). Below the throne: three long banquet tables set in a U open toward the bottom (the pale blocks), covered "
              "with stained white cloths and crowded with lit candles, roast meats, pies, fruit and goblets, wooden benches along them. Inside "
              "the U: a big black iron cauldron hanging over a fire (black disc on orange). Left and right of the tables: five long heaps of red "
              "leaves, each the size of a person lying down (the red-brown ovals), like graves of leaves. Top left: a patch of scorched black "
              "ground with two iron stakes and chains and hoof-shaped burn marks. Bottom right: a small vegetable garden of dark earth with "
              "orange pumpkins and a crooked scarecrow. Paper lanterns hang from the branches.",
}


def _tower() -> list:
    """The round study and its stair landing: a ring of wall around a disc of floor, the air around it."""
    rows = []
    for y in range(ROWS):
        row = ""
        for x in range(COLS):
            d = ((x + .5 - 14) ** 2 + (y + .5 - 8) ** 2) ** .5
            row += "." if d <= 6.1 else "#" if d <= 7.2 else "x"
        rows.append(row)
    for y in range(5, 11):          # the stair landing, on the left
        rows[y] = "".join(("#" if x == 0 or y in (5, 10) else ".") if x <= 5 else ch for x, ch in enumerate(rows[y]))
    rows[8] = rows[8][:6] + ".." + rows[8][8:]          # its doorway into the study
    for y in (5, 6, 7, 9, 10):
        rows[y] = rows[y][:6] + ("#" if rows[y][6] == "x" else rows[y][6]) + rows[y][7:]
    return rows


L["cabinet_d_orbrun"] = {
    "sketch": _tower(),
    "pal": {"#": (66, 62, 60), ".": (160, 118, 76), "x": (20, 24, 34)},
    "ops": [("d", (60, 110, 200), 14, 8, 2.0), ("d", (160, 118, 76), 14, 8, 1.6),
            ("r", (86, 52, 34), 10.4, 2.5, 17.6, 3.2),
            ("r", (110, 72, 44), 16.6, 4.4, 19, 5.5), ("r", (110, 72, 44), 9, 4.6, 11.4, 5.5), ("r", (110, 72, 44), 9, 10.6, 11.4, 11.5),
            ("d", (200, 164, 70), 14, 12.2, 1.0), ("d", (186, 120, 60), 19.4, 8, .65), ("d", (200, 164, 70), 14, 4.2, .4),
            ("r", (128, 124, 118), 1, 6, 6, 10), ("d", (176, 174, 168), 2.4, 8, 1.3), ("d", (96, 94, 90), 2.4, 8, .4), ("d", (150, 150, 152), 4.7, 6.7, .55)],
    "prompt": "The top floor of an old round wizard's tower, with the roof removed, daylight from narrow windows and the glow of lamps. Around "
              "the tower (the black area): empty air, and far below, blurred slate roofs. The big round room inside the ring of thick stone wall "
              "(the dark ring): a herringbone parquet floor; in its middle a magic circle of blue chalk runes drawn on the floor (the blue "
              "ring); tall bookshelves crammed with books along the curved wall at the top (dark brown block); a large writing desk covered "
              "with open notebooks on the upper right (brown block); two long workbenches on the left covered with brass clocks, gears, springs "
              "and half-built clockwork automata (brown blocks); a big brass orrery of planets on a stand near the bottom (the large brass "
              "disc); a brass telescope on a tripod near the top (small brass disc); and on the right, against the wall, a man-sized bronze "
              "automaton statue standing still (the bronze disc). On the left, joined to the round room by one doorway: a small square stair "
              "landing with stone walls and a flagstone floor, the top of a spiral staircase (the pale disc) and one grey stone statue of an "
              "armoured guardian (the grey disc).",
}

# painted twice: the first came out as a drawing with ink outlines
L["grand_essart"] = {
    "sketch": ["oooooooooooooooooooooooo",
               "oooo.....######.....oooo",
               "ooo......#....#......ooo",
               "oo.......#....#.......oo",
               "oo.......##.###.......oo",
               "oo......................",
               "oo#####.................",
               "oo#...................oo",
               "oo#...#...............oo",
               "oo#####...........#####o",
               "......................#o",
               "..................#...#o",
               "oo................#####o",
               "oo....................oo",
               "ooo..................ooo",
               "oooooooooooooooooooooooo"],
    "pal": {"#": (66, 48, 34), ".": (140, 118, 88), "o": (30, 60, 34)},
    "ops": [("r", (156, 134, 100), 0, 10, 9, 12), ("r", (156, 134, 100), 20, 5, 24, 7),
            ("r", (150, 106, 70), 10, 2, 14, 4), ("r", (232, 130, 40), 13.2, 2, 14, 2.8), ("r", (150, 106, 70), 3, 7, 6, 9), ("r", (232, 130, 40), 3, 7, 3.7, 7.8),
            ("r", (150, 106, 70), 19, 10, 22, 12), ("r", (232, 130, 40), 21.2, 11.2, 22, 12),
            ("r", (176, 140, 90), 9.6, 5.2, 12, 6), ("r", (240, 236, 220), 10.2, 5.4, 10.6, 5.8), ("r", (240, 236, 220), 11, 5.4, 11.4, 5.8),
            ("d", (52, 46, 40), 5, 13, 1.2), ("d", (52, 46, 40), 8, 13.6, 1.1), ("d", (170, 170, 170), 5, 13, .3), ("d", (170, 170, 170), 8, 13.6, .3),
            ("r", (40, 30, 24), 12, 8.6, 16, 9.8), ("r", (150, 110, 70), 11.6, 9, 16.4, 9.4),
            ("r", (116, 80, 48), 16, 2, 19.4, 3.2), ("r", (116, 80, 48), 14.6, 12.4, 17.6, 13.6), ("r", (116, 80, 48), 16.4, 5.6, 19, 6.6),
            ("r", (110, 76, 46), 8, 9.6, 10.2, 10.8),
            ("d", (120, 90, 60), 6.5, 4, .35), ("d", (120, 90, 60), 15, 11, .35), ("d", (120, 90, 60), 11, 12, .35), ("d", (120, 90, 60), 19.5, 8, .35),
            ("d", (120, 90, 60), 4, 10.2, .35), ("d", (200, 60, 50), 21.6, 4.6, .3)],
    "prompt": "A woodcutters' village in a big forest clearing on a bright autumn day. All round the edges (the dark green band): the forest, "
              "crowns of big oaks and beeches in autumn colours seen from above. The ground of the clearing is trampled earth, wood chips and "
              "sawdust, with tree stumps here and there (the small brown dots). Three log cabins with their roofs removed (dark walls), each "
              "with a plank floor, a bed, a table and a stone hearth with a fire: one top middle (its doorway in its bottom wall), one on the "
              "left (its doorway in its right wall), one on the right (its doorway in its left wall). Just below the top cabin: a neat pile of "
              "split firewood with sheets of paper nailed on it (brown block with white dots). Bottom left: two big charcoal kilns, round domes "
              "of earth and turf with thin smoke rising from their vents (the dark discs), sacks of charcoal beside them. In the middle: a "
              "sawpit, a long rectangular pit with a great log lying along it on trestles and a two-man saw (the dark block). Three stacks of "
              "long tree trunks (the brown blocks): top right, right of the middle, and at the bottom. A two-wheeled ox cart loaded with logs "
              "left of the sawpit. A rutted dirt road enters at the left edge; on the right edge a narrow path leaves into the forest beside a "
              "tall carved wooden post tied with red ribbons (red dot). "
              "The result must look like a real photograph taken by a drone straight above a real place: no drawing, no illustration, no ink "
              "outlines, no cartoon or painted look; every object, the statues too, is seen from straight above.",
}

L["entrepot_des_quais"] = {
    "sketch": ["########################",
               "#................#.....#",
               "#................#.....#",
               "#................#.....#",
               "#......................#",
               "#................#######",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "########....############",
               "........................",
               "~~~~~~~~~~~~~~~~~~~~~~~~",
               "~~~~~~~~~~~~~~~~~~~~~~~~"],
    "pal": {"#": (58, 54, 52), ".": (128, 104, 78), "~": (30, 46, 60)},
    "ops": [("r", (124, 122, 116), 0, 13, 24, 14), ("d", (40, 40, 44), 5, 13.5, .3), ("d", (40, 40, 44), 18, 13.5, .3),
            ("r", (150, 110, 64), 2, 2, 5, 4), ("r", (140, 100, 58), 7, 2, 10, 4), ("r", (156, 116, 70), 12, 2, 15, 4),
            ("r", (144, 104, 60), 2, 6.5, 5, 8.5), ("r", (156, 116, 70), 7, 6.5, 10, 8.5), ("r", (140, 100, 58), 12, 6.5, 15, 8.5), ("r", (150, 110, 64), 18, 6.5, 21, 8.5),
            ("r", (150, 110, 64), 2, 10, 4, 11.6), ("r", (144, 104, 60), 18, 10, 21, 11.6),
            ("d", (84, 56, 34), 6, 10.6, .5), ("d", (84, 56, 34), 7.1, 10.7, .5), ("d", (84, 56, 34), 15.5, 10.6, .5),
            ("r", (196, 186, 160), 16.2, 6.6, 17.4, 8), ("r", (100, 70, 44), 11.8, 9.6, 12.2, 11), ("d", (100, 70, 44), 12, 10, .5),
            ("r", (112, 96, 80), 18, 1, 23, 5), ("r", (104, 68, 40), 20, 1.4, 22.4, 2.3), ("d", (40, 40, 44), 22.3, 4.2, .4)],
    "prompt": "A harbour warehouse at night, with the roof removed, lit by a few hanging oil lanterns. Along the bottom edge of the picture: "
              "dark harbour water, and above it a strip of stone quay with two iron bollards. The warehouse's wide loading doorway is in the "
              "middle of its bottom wall. Inside, one big hall with a floor of worn planks: tall stacks of wooden crates of different sizes "
              "arranged in two rows (the brown blocks), with aisles between them, bales of cloth wrapped in canvas (pale block), coils of rope, "
              "sacks; three big barrels near the bottom wall; in the middle, near the doorway, a wooden hoist with a pulley and a hanging hook; "
              "straw on the floor, rat holes at the foot of the walls. Top right room: the foreman's office, with a desk (brown block), a stool, "
              "a shelf of ledgers and a small iron stove (dark dot); its doorway in its left wall.",
}


THINGS = {}
vr.L, vr.OUT = L, OUT          # the Val-Royal builder's sketch() and keep() work on this file's maps


def thing(nom, genre, case, etat=None, taille=None, note="", peint=False, **more):
    """A thing that changes, as tools/build_map_objects.py writes them."""
    out = {"nom": nom, "genre": genre, "case": list(case)}
    for k, v in (("etat", etat), ("taille", taille and list(taille)), ("note", note), ("peint", peint)):
        if v:
            out[k] = v
    for k, v in more.items():
        assert k in ("cache", "angle", "dx", "dy", "echelle", "variante", "source", "vers", "manuel", "trouver", "agit", "condition"), (nom, k)
        out[k] = list(v) if isinstance(v, tuple) else v
    return out


def runs(grid, chars, but=()):
    """The squares of these kinds as rectangles one row high, for a scenery item that names them all (the walls of a round tower)."""
    out = []
    for y, line in enumerate(grid):
        x = 0
        while x < len(line):
            if line[x] in chars and (x, y) not in but:
                x0 = x
                while x + 1 < len(line) and line[x + 1] in chars and (x + 1, y) not in but:
                    x += 1
                out.append([x0, y, x, y])
            x += 1
    return out


# ================= corrected by looking at the paint =================
# each map: its grid, zones and scenery as painted, then the things that change

L["lande_des_tertres"].update(sombre=False, arrivee="route de l'ouest",
    grid=["........................",
          "....ooo.........ooooo...",
          "...ooooo........oooooo..",
          "..ooooooo.......ooooooo.",
          "..ooooooo.....oooo#oooo.",
          ".o.oo#oo......o.........",
          ".o......................",
          "........................",
          "........................",
          "..........oo............",
          "oo....o...ooo...o...o...",
          "oooo.....o..oo....o..o..",
          ".ooo.......ooooo..o..o..",
          ".oo.....oo.ooooo....o...",
          "........oo..ooo.........",
          "........................"],
    zones={"route de l'ouest": [1, 8], "route de l'est": [22, 7], "grand tertre": [5, 6], "tertre du nord-est": [18, 5], "tertre effondré": [13, 10],
           "charrette renversée": [10, 11], "cercle de pierres": [19, 12], "rocher de l'ouest": [2, 6]},
    description="La lande des Tertres, vue de haut, par un après-midi gris et venteux : de la bruyère brune et mauve, de l'herbe jaune ; la route des "
                "Tertres, de la boue, des ornières et des flaques, traverse toute l'image d'ouest en est ; au nord-ouest, le grand tertre, une butte "
                "d'herbe et sa porte de trois pierres fermée d'une dalle, des couronnes de fleurs fanées devant ; au nord-est, un tertre plus petit, "
                "sa porte de pierre au sud ; au sud, au milieu, un troisième tertre, effondré, ses dalles tombées dans l'herbe ; au sud-est, un cercle "
                "de six petites pierres levées ; au bord sud de la route, une charrette renversée, une roue en l'air, des caisses et de la paille "
                "répandues ; des ajoncs en fleur et deux gros rochers gris.",
    decor=[
        ("porte de pierre du grand tertre", [[5, 5, 5, 5]], "deux montants et un linteau, fermés par une dalle : Athlétisme difficulté 17 pour la faire bouger ; des couronnes fanées devant"),
        ("porte de pierre du tertre du nord-est", [[18, 4, 18, 4]], "fermée d'une dalle moussue : Athlétisme difficulté 17"),
        ("ajoncs en fleur", [[14, 4, 15, 4], [14, 5, 14, 5], [21, 3, 22, 4], [0, 10, 1, 10], [0, 11, 3, 11], [1, 12, 3, 12], [1, 13, 2, 13], [8, 13, 9, 14]],
         "épineux, hauts comme un homme : terrain difficile, on s'y cache"),
        ("grand tertre", [[4, 1, 6, 1], [3, 2, 7, 2], [2, 3, 8, 4], [3, 5, 4, 5], [6, 5, 7, 5]], "une butte d'herbe haute de trois mètres : on y grimpe (terrain difficile) ; d'en haut, on voit toute la lande"),
        ("tertre du nord-est", [[16, 1, 20, 1], [16, 2, 21, 2], [16, 3, 20, 3], [16, 4, 17, 4], [19, 4, 20, 4]], "une butte plus basse : on y grimpe (terrain difficile)"),
        ("dalles tombées du tertre effondré", [[12, 11, 13, 11]], "on s'abrite derrière, accroupi"),
        ("tertre effondré", [[11, 12, 15, 13], [12, 14, 14, 14]], "une butte basse, crevée, de la bruyère et des trous : terrain difficile"),
        ("charrette renversée", [[10, 9, 11, 10]], "sur le flanc, une roue en l'air, de la paille partout : on s'abrite derrière"),
        ("caisses tombées de la charrette", [[6, 10, 6, 10], [12, 10, 12, 10], [9, 11, 9, 11]], ""),
        ("rochers gris", [[1, 5, 1, 6], [16, 10, 16, 10]], "on y grimpe ; on s'abrite derrière"),
        ("pierres levées du cercle", [[20, 10, 20, 10], [18, 11, 18, 12], [21, 11, 21, 12], [20, 13, 20, 13]], "six pierres usées, hautes comme un enfant : abri à moitié"),
        ("route des Tertres", [[0, 8, 9, 9], [8, 7, 17, 8], [14, 6, 23, 7]], "de la boue, des ornières, des flaques"),
    ])
THINGS["lande_des_tertres"] = [
    thing("charrette renversée", "charrette", (10, 9), taille=(2, 2), peint=True, note="sur le flanc, une roue brisée ; ce qu'elle portait est tombé dans la paille"),
    thing("caisse clouée", "caisse", (12, 10), peint=True,
          note="tombée de la charrette, encore clouée ; selon le contrat : les trois œufs de griffon des braconniers dans la paille, ou les cierges et les offrandes pris aux pèlerins"),
    thing("caisse éventrée", "caisse", (9, 11), etat="ouverte", peint=True, note="de la paille, rien d'autre"),
    thing("sac caché du cercle", "sac", (19, 12), cache=True, trouver={"comp": "Perception", "dd": 13},
          note="glissé au pied d'une pierre levée : ce que les pèlerins dépouillés ont perdu, une quarantaine de pièces d'argent et un chapelet de buis"),
]

L["bles_de_la_sauvelle"].update(sombre=False, arrivee="chemin des champs",
    grid=["...oo...................",
          "....ooo..........#######",
          "......oo.........#.....#",
          ".......oo........#.....#",
          "...#....oo.......#o...o#",
          ".........oo......##.####",
          "........o....o...o......",
          ".................o......",
          "..........o....o.o......",
          "...............ooo......",
          "................oooooo..",
          "oooo.ooooo.......ooooo..",
          "..........o......o.oooo.",
          "..oo.o....o......o...ooo",
          ".....oo...o......o...ooo",
          "..........o......o...ooo"],
    zones={"chemin des champs": [11, 14], "aire de battage": [12, 7], "grange": [20, 3], "porte de la grange": [19, 6], "sillon de la bête": [8, 3],
           "trou de la vache": [20, 11], "pré": [20, 8], "chêne": [3, 6], "épouvantail": [8, 7], "meules de foin": [4, 13], "rochers du pré": [20, 13]},
    description="Les blés de Pré-sur-Sauvelle, vus de haut, par un après-midi chaud de fin d'été : des champs de chaume doré, à peine moissonnés ; un "
                "chemin de terre monte du sud jusqu'à l'aire de battage, un grand rond de dalles grises au milieu de l'image, des gerbes et un fléau "
                "dessus ; un sillon de terre retournée et d'épis couchés traverse tout en ligne droite, du nord-ouest jusqu'au trou de la vache, un "
                "cratère de terre meuble à l'est ; au nord-est, une petite grange de pierre sans toit, du foin dedans, sa porte au sud ; des murets "
                "de pierre sèche, un au sud-ouest avec un passage, un à l'est qui ferme le pré ; au sud-est du pré, un chaos de rochers gris ; au "
                "sud-ouest, deux meules de foin ; à l'ouest, un grand chêne et un épouvantail.",
    decor=[
        ("grange de pierre", [[17, 1, 23, 1], [17, 2, 17, 5], [23, 2, 23, 5], [18, 5, 22, 5]], "des murs hauts de trois mètres, sans toit sur l'image ; une seule porte, au sud"),
        ("foin de la grange", [[18, 4, 18, 4], [22, 4, 22, 4]], "on s'y cache"),
        ("chêne", [[3, 4, 3, 4]], "un gros tronc ; ses branches couvrent trois cases autour : qui se tient dessous est à l'ombre"),
        ("sillon de la bête", [[3, 0, 4, 0], [4, 1, 6, 1], [6, 2, 7, 2], [7, 3, 8, 3], [8, 4, 9, 4], [9, 5, 10, 5], [15, 8, 15, 8], [15, 9, 17, 9], [16, 10, 18, 10]],
         "de la terre retournée et des épis couchés, en ligne droite : terrain difficile ; elle est passée dessous"),
        ("trou de la vache", [[19, 10, 21, 12], [18, 11, 18, 11]], "un cratère de terre meuble, profond d'un mètre : terrain difficile ; la bête y replonge en un instant"),
        ("murets de pierre sèche", [[0, 11, 3, 11], [5, 11, 9, 11], [10, 12, 10, 15], [17, 6, 17, 8], [17, 11, 17, 15]], "hauts d'un mètre : on les enjambe ; abri à moitié"),
        ("gerbes de l'aire", [[13, 6, 13, 6], [10, 8, 10, 8]], ""),
        ("épouvantail", [[8, 6, 8, 6]], "sur sa perche, un vieux chapeau : de loin, on dirait un homme"),
        ("meules de foin", [[2, 13, 3, 13], [5, 13, 5, 14], [6, 14, 6, 14]], "on y grimpe, on s'y cache ; ça brûle"),
        ("rochers du pré", [[22, 12, 22, 12], [21, 13, 23, 15]], "un chaos de gros blocs gris : on y grimpe ; sur la roche, la bête ne creuse pas"),
        ("aire de battage", [[10, 5, 14, 9]], "de grosses dalles plates : la bête ne peut pas creuser dessous ; qui s'y tient ne craint que son bond"),
        ("chemin des champs", [[11, 10, 12, 15]], ""),
        ("pré", [[18, 6, 23, 15]], "de l'herbe verte, plus tendre que le chaume"),
    ])
THINGS["bles_de_la_sauvelle"] = [
    thing("porte de la grange", "porte", (19, 5), note="de vieilles planches ; dedans, on est à l'abri des regards, pas de ce qui vient d'en dessous : le sol est de terre"),
    thing("coffre à grain", "coffre", (21, 2), variante="b", note="dans la grange : du grain, des sacs vides, et le gros tambour de fête du meunier, qu'on entend de loin"),
]

L["quai_aux_barges"].update(sombre=False, arrivee="rue de la Halle",
    grid=["##########....##########",
          "#......oo#....#ooooo.oo#",
          "#oooo....#....#oooooooo#",
          "#o....ooo#....#......oo#",
          "#oooo....#....#oo....oo#",
          "####..####....####..####",
          "####..####....####..####",
          "..............ooo...oo..",
          ".oooo......oo.......o#..",
          ".oooo...oo.oo..oo...o#..",
          "........o..oo...........",
          "~~~~~~.~~~~~~~~~~~~.~~~~",
          "~~.oo..oo.~~~~.oo.....~~",
          "~~.oo.....~~~~.ooo..o.~~",
          "~~~~~~~~~~~~~~~ooo..o~~~",
          "~~~~~~~~~~~~~~~~~~~~~~~~"],
    zones={"rue de la Halle": [11, 2], "porte de la Halle aux Draps": [5, 7], "Halle aux Draps": [5, 3], "tableau des contrats": [7, 7], "quai": [9, 8],
           "grue": [13, 9], "entrepôt": [18, 3], "guérite du péage": [22, 9], "barge de l'ouest": [6, 12], "barge de l'est": [19, 13], "bout est du quai": [22, 10]},
    description="Le quai aux barges d'Aigueport, vu de haut, à l'aube grise, une brume légère sur l'eau : au sud, la Sauvelle, large et lente, et deux "
                "longues barges plates chargées de tonneaux de vin, amarrées au quai, une planche jetée vers chacune ; le quai de grosses dalles usées, "
                "ses anneaux de fer, la grande grue à roue au milieu, un tas de tonneaux à l'ouest, des caisses et des sacs sous une lanterne, une "
                "charrette à bras, et à l'est la guérite de planches du péage de la Reine et sa barrière rouge et blanche ; au nord, deux grands "
                "bâtiments de pierre sans toit sur l'image, séparés par la rue pavée de la Halle : à l'ouest la Halle aux Draps, son plancher, ses tables "
                "couvertes de coupons de drap, sa large porte au sud et, à côté, le tableau de bois où sont affichés les contrats ; à l'est un entrepôt "
                "dallé, plein de tonneaux et de sacs, sa porte au sud.",
    decor=[
        ("tableau des contrats", [[7, 6, 8, 6]], "un panneau de bois sur le mur de la Halle, à droite de la porte : Dame Olinde y fait afficher les contrats de la ville"),
        ("murs de la Halle aux Draps", [[0, 0, 9, 0], [0, 1, 0, 6], [9, 1, 9, 6], [1, 5, 3, 6], [6, 5, 8, 6]], "de la pierre de taille ; sans toit sur l'image"),
        ("murs de l'entrepôt", [[14, 0, 23, 0], [14, 1, 14, 6], [23, 1, 23, 6], [15, 5, 17, 6], [20, 5, 22, 6]], "de la pierre de taille ; sans toit sur l'image"),
        ("tables aux draps", [[7, 1, 8, 1], [1, 2, 4, 2], [1, 3, 1, 4], [6, 3, 8, 3], [2, 4, 4, 4]], "des coupons de drap rouge, bleu, jaune : on monte dessus, on se cache derrière"),
        ("tonneaux de l'entrepôt", [[15, 1, 17, 2], [15, 4, 16, 4], [21, 4, 22, 4]], "du vin des coteaux ; on s'abrite derrière"),
        ("sacs de l'entrepôt", [[18, 1, 19, 2], [20, 2, 22, 2], [21, 1, 22, 1], [21, 3, 22, 3]], "du grain, en tas : on monte dessus"),
        ("tas de tonneaux du quai", [[1, 8, 4, 9], [8, 9, 9, 9], [8, 10, 8, 10]], "empilés sur deux rangs : abri ; un tonneau qu'on fait rouler renverse ce qu'il touche"),
        ("grue à roue", [[11, 8, 12, 10]], "une grande roue de bois où marche un homme, un bras, une corde et un crochet au-dessus de l'eau : on y grimpe"),
        ("caisses et sacs du quai", [[14, 7, 16, 7]], "abri"),
        ("charrette à bras", [[15, 9, 16, 9]], ""),
        ("barrière du péage", [[20, 7, 20, 9]], "une perche rouge et blanche, baissée : on passe dessous ou par-dessus"),
        ("tonnelet de la guérite", [[21, 7, 21, 7]], ""),
        ("guérite du péage", [[21, 8, 21, 9]], "une cabane de planches, sa porte à l'ouest ; le receveur de la Reine y tient son registre"),
        ("tonneaux des barges", [[3, 12, 4, 13], [7, 12, 8, 12], [15, 12, 16, 12], [15, 13, 17, 14], [20, 13, 20, 14]], "du vin des coteaux ; abri"),
        ("barge de l'ouest", [[2, 12, 9, 13]], "plate, longue de huit cases ; on y monte par la planche"),
        ("barge de l'est", [[14, 12, 21, 13], [18, 14, 19, 14]], "amarrée un pas plus loin du quai, sa planche est plus longue"),
        ("planches des barges", [[6, 11, 6, 11], [19, 11, 19, 11]], "une personne à la fois ; la planche retirée, il faut sauter ou nager"),
        ("la Sauvelle", [[0, 11, 23, 15]], "large, lente et froide : on y nage sans peine, trois mètres de fond au pied du quai"),
        ("rue de la Halle", [[10, 0, 13, 6]], "pavée ; elle monte vers la ville"),
    ])
THINGS["quai_aux_barges"] = [
    thing("porte de la Halle aux Draps", "porte", (4, 6), etat="ouverte", taille=(2, 1), note="grande ouverte le jour ; la nuit, fermée à clé"),
    thing("porte de l'entrepôt", "porte", (18, 6), taille=(2, 1)),
    thing("lanterne du coin de la rue", "lanterne", (13, 6), peint=True, note="accrochée au coin de l'entrepôt"),
    thing("lanterne du péage", "lanterne", (19, 10), peint=True, note="posée au bord du quai, devant la guérite"),
    thing("registre du péage", "livre", (22, 8), note="le registre du receveur de la Reine : chaque barge, son vin, sa taxe ; celles qui passent la nuit n'y sont pas"),
    thing("cassette de la barge", "coffre", (18, 13), etat="verrouillé", variante="c",
          note="sous un banc de la barge de l'est ; au contrat des barges sans péage, le livre de comptes de la capitaine, au sceau d'un seigneur marchand ; sinon, les papiers du batelier"),
]

L["marche_aux_volailles"].update(sombre=False, arrivee="rue de la ville",
    grid=["########..##########~~~~",
          "########..##########~~~~",
          "##................##~~~~",
          "##.ooo..ooo.oooo.oo.~~~~",
          "##....o..o....oo..o.~~~~",
          "....................~..~",
          "....o....o....oo....~..~",
          "##ooo...ooo...oo....~..~",
          "##o.oo..ooo...oo.......~",
          "##o.oo........oo....~..~",
          "##................o.~..~",
          "##.oooo.....ooooooo.~..~",
          "##....o........oo.o.~~~~",
          "##...ooo....oo.o..##~~~~",
          "########..##########~~~~",
          "########..##########~~~~"],
    zones={"rue de la ville": [1, 5], "fontaine": [11, 7], "étals du nord": [7, 4], "étals du sud": [9, 12], "cages de l'ouest": [3, 8], "bord du quai": [19, 7],
           "barge": [21, 8], "rue du nord": [8, 1], "rue du sud": [9, 14], "statue du débardeur": [9, 10], "statue de la marchande": [17, 7]},
    description="Le marché aux volailles d'Aigueport, vu de haut, par un matin clair : une petite place pavée, de la paille et des plumes partout, fermée "
                "à l'ouest, au nord et au sud par les murs des maisons, avec trois rues, une à l'ouest, une au nord, une au sud ; à l'est, le bord du "
                "quai, la Sauvelle, et une barge plate amarrée, une planche jetée dessus ; au milieu, une fontaine ronde ; sept étals aux toiles rayées, "
                "rouges, bleues et jaunes, des paniers d'œufs, des piles de cages d'osier, beaucoup éventrées et vides, des tonneaux près du quai ; et "
                "deux statues de pierre grise, grandeur nature, très détaillées : un débardeur à genoux près de la fontaine, une femme assise à l'est.",
    decor=[
        ("murs des maisons", [[0, 0, 7, 1], [10, 0, 19, 1], [0, 2, 1, 4], [18, 2, 19, 2], [0, 7, 1, 13], [18, 13, 19, 13], [0, 14, 7, 15], [10, 14, 19, 15]],
         "de la pierre grise ; portes et volets fermés depuis ce matin"),
        ("étals aux toiles rayées", [[3, 3, 5, 3], [8, 3, 10, 3], [12, 3, 14, 3], [4, 6, 4, 9], [14, 6, 15, 9], [3, 11, 5, 11], [12, 11, 14, 11]],
         "une table sous une toile : on monte dessus, on se cache derrière ; la toile brûle"),
        ("paniers d'œufs", [[6, 4, 6, 4], [9, 4, 9, 4], [14, 4, 14, 4], [5, 8, 5, 9], [6, 11, 6, 12]], "des œufs par douzaines ; certains ne sont pas de poule"),
        ("cages d'osier", [[15, 3, 15, 4], [2, 7, 3, 7], [2, 8, 2, 9], [5, 13, 7, 13], [12, 13, 13, 13], [15, 11, 15, 13], [16, 11, 17, 11], [16, 12, 16, 12]],
         "vides, plusieurs éventrées de l'intérieur : terrain difficile ; on en renverse une sur une bête pour la coincer"),
        ("tonneaux du quai", [[17, 3, 18, 3], [18, 4, 18, 4], [18, 10, 18, 12]], "abri"),
        ("fontaine", [[9, 6, 9, 6], [8, 7, 10, 8]], "un bassin rond d'eau claire, un rebord large : on y monte ; l'eau arrive aux genoux"),
        ("planche de la barge", [[20, 8, 20, 8]], "une personne à la fois"),
        ("barge aux volailles", [[21, 5, 22, 11]], "plate, vide ; on y passe par la planche"),
        ("la Sauvelle", [[20, 0, 23, 15]], "trois mètres de fond au pied du quai"),
        ("pavés du marché", [[2, 2, 19, 13]], "de la paille et des plumes partout"),
    ])
THINGS["marche_aux_volailles"] = [
    thing("statue du débardeur", "statue", (8, 10), peint=True, note="un débardeur changé en pierre, à genoux, les mains levées : la pierre le quitte au bout d'un jour entier ; brisé, il meurt"),
    thing("statue de la marchande d'oies", "statue", (16, 7), peint=True, note="une marchande changée en pierre, assise par terre, son panier contre elle : la pierre la quitte au bout d'un jour entier"),
    thing("caisse des œufs du sud", "caisse", (11, 12), etat="ouverte", variante="",
          note="marquée « faisans du sud » : de la paille, des coquilles vertes brisées, et trois œufs entiers, dont un qui bouge"),
]

L["auberge_de_l_anguille"].update(sombre=True, arrivee="porte de la rue",
    grid=["########################",
          "########################",
          "##......ooooooo#ooooooo#",
          "##.oo...o.....o#..oo.oo#",
          "##......ooooo.........o#",
          "##o............#......o#",
          "####...........#########",
          "###o...oo...o..#oooo####",
          "####........o..#...o####",
          "##o.........o.......#...",
          "##.oo..........#....o...",
          "##.oo......oo..#oooo#...",
          "##.............#oooo#...",
          "#####..#################",
          "........................",
          "........................"],
    zones={"porte de la rue": [6, 15], "salle commune": [7, 10], "comptoir": [10, 5], "derrière le comptoir": [11, 3], "cheminée": [4, 7], "cuisine": [18, 5],
           "cellier": [17, 9], "trou du mur": [20, 10], "boyau des contrebandiers": [22, 10]},
    description="L'auberge de l'Anguille, à Aigueport, vue de haut sans son toit, la nuit, à la lueur du feu et des chandelles : à l'ouest, la grande "
                "salle commune, un vieux plancher sombre, la grosse cheminée de pierre dans le mur de l'ouest, un comptoir de chêne en équerre au nord "
                "devant l'étagère aux tonnelets, quatre tables rondes et une grande table entre deux bancs ; au sud, la porte de la rue, pavée ; au "
                "nord-est, la cuisine carrelée de rouge, son âtre dans l'angle, sa table, et tout le long du mur du nord les casseroles de cuivre qui "
                "brillent ; au sud-est, le cellier de terre battue, quatre grands tonneaux, des jambons et des cruches pendus, des caisses ; dans le mur "
                "est du cellier, un trou percé dans la maçonnerie, des gravats, et derrière, un boyau de terre étayé de bois qui file vers l'est.",
    decor=[
        ("cheminée de la salle", [[2, 6, 3, 6], [2, 7, 2, 7], [2, 8, 3, 8]], "un gros manteau de pierre"),
        ("feu de la cheminée", [[3, 7, 3, 7]], "il éclaire la salle ; éteint, il ne reste que les chandelles des tables"),
        ("murs de l'auberge", [[0, 0, 23, 1], [0, 2, 1, 13], [2, 13, 4, 13], [7, 13, 23, 13], [15, 2, 15, 3], [15, 5, 15, 8], [15, 10, 15, 12], [16, 6, 23, 6], [23, 2, 23, 5],
                               [20, 7, 23, 8], [20, 9, 20, 9], [20, 11, 20, 12]], "de la pierre et du torchis ; sans toit sur l'image"),
        ("comptoir", [[8, 2, 8, 4], [9, 4, 12, 4]], "en équerre, du chêne épais : on saute par-dessus, on s'abrite derrière"),
        ("étagère aux tonnelets", [[9, 2, 13, 2], [14, 2, 14, 3]], "des tonnelets de bière et de cidre, des chopes"),
        ("tables rondes", [[3, 3, 4, 3], [7, 7, 8, 7], [3, 10, 4, 11], [11, 11, 12, 11]], "une chandelle sur chacune ; on monte dessus, on les renverse pour s'abriter"),
        ("grande table", [[12, 7, 12, 9]], "entre deux bancs"),
        ("tonnelet et bûches", [[2, 5, 2, 5], [2, 9, 2, 9]], ""),
        ("casseroles de cuivre", [[16, 2, 19, 2]], "pendues au mur et rangées sur l'étagère, astiquées, brillantes : pour un kobold, le trésor d'un dragon"),
        ("âtre de la cuisine", [[20, 2, 22, 2], [21, 3, 22, 3]], "un feu sous une hotte de pierre"),
        ("table de la cuisine", [[18, 3, 19, 3]], ""),
        ("buffet de la cuisine", [[22, 4, 22, 5]], "des pots, des louches"),
        ("grands tonneaux du cellier", [[16, 7, 19, 7], [19, 8, 19, 8]], "du vin de la Sauvelle ; on se cache entre deux"),
        ("caisses du cellier", [[16, 11, 17, 12]], "on monte dessus"),
        ("gravats du mur percé", [[18, 11, 19, 12], [20, 10, 20, 10]], "terrain difficile ; par le trou du mur, un homme passe courbé"),
        ("boyau des contrebandiers", [[21, 9, 23, 12]], "un tunnel de terre étayé de bois, bas de plafond ; il file vers l'est, jusqu'à la berge de la Sauvelle"),
        ("rue", [[0, 14, 23, 15]], "pavée, déserte la nuit"),
    ])
THINGS["auberge_de_l_anguille"] = [
    thing("porte de la rue", "porte", (5, 13), taille=(2, 1), note="l'aubergiste la ferme à la barre quand tout le monde est couché"),
    thing("porte de la cuisine", "porte", (15, 4), etat="ouverte"),
    thing("porte du cellier", "porte", (15, 9), note="une vieille porte de planches ; on entend gratter derrière"),
    thing("feu de la cheminée", "feu", (3, 7), peint=True, note="le feu de la grande salle"),
    thing("feu de l'âtre", "feu", (21, 2), peint=True, note="des braises sous la marmite"),
    thing("coffre du comptoir", "coffre", (13, 3), etat="verrouillé", variante="b", note="la recette de la semaine : une trentaine de pièces d'argent, quelques pièces d'or"),
]

L["place_de_rochebise"].update(sombre=False, arrivee="route de la vallée",
    grid=["######..########.....ooo",
          "#o.oo#..#..oo..#.....o#o",
          "#o...#..#oo..oo#.....ooo",
          "#oo..#..#oo..oo#...oo.oo",
          "###.##..#oo..oo#..oooo..",
          "........###..###........",
          "..................######",
          "......ooo..o..oo..#..oo#",
          ".......o...o..........o#",
          "..................#oo.o#",
          "######............######",
          "#o.oo#.o................",
          "#o.....o................",
          "#oo..#...........ooooooo",
          "######...........o.....o",
          ".................o.....o"],
    zones={"route de la vallée": [12, 14], "croix de la place": [12, 9], "parvis de l'église": [11, 6], "église": [11, 3], "blocs de pierre": [6, 8], "puits": [8, 12],
           "bergerie": [20, 14], "sapin et congère": [18, 2], "chemin du château": [17, 1], "maison du nord-ouest": [3, 2], "maison de l'est": [20, 8],
           "maison du sud-ouest": [3, 12]},
    description="La place de Rochebise, vue de haut, sous la neige, par un jour gris d'hiver : de la neige profonde partout, des chemins de neige sale et "
                "tassée, l'un monte du sud, traverse la place et repart au nord-est vers le château ; au nord, au milieu, la petite église de pierre "
                "grise, sans toit sur l'image, son autel aux cierges, ses six bancs, sa porte au sud ; trois maisons de carriers, de pierre grise, un "
                "plancher, un âtre allumé, un lit et une table dans chacune : une au nord-ouest, une à l'est, une au sud-ouest ; au milieu de la place, "
                "la croix de pierre sur ses trois marches rondes ; à l'ouest de la croix, trois gros blocs de pierre fraîchement taillés, et à l'est un "
                "lourd traîneau de bois ; au sud-ouest, le puits ; au sud-est, la bergerie, un enclos de perches, de la paille dedans ; au nord-est, le "
                "dernier sapin et, à son pied, une grosse congère.",
    decor=[
        ("murs de l'église", [[8, 0, 15, 0], [8, 1, 8, 5], [15, 1, 15, 5], [9, 5, 10, 5], [13, 5, 14, 5]], "de la pierre grise, épaisse ; sans toit sur l'image"),
        ("murs des maisons", [[0, 0, 5, 0], [0, 1, 0, 4], [5, 1, 5, 4], [1, 4, 2, 4], [4, 4, 4, 4], [18, 6, 23, 6], [18, 7, 18, 7], [18, 9, 18, 9], [23, 7, 23, 9], [18, 10, 23, 10],
                              [0, 10, 5, 10], [0, 11, 0, 14], [5, 11, 5, 11], [5, 13, 5, 13], [1, 14, 5, 14]], "de la pierre grise ; sans toit sur l'image"),
        ("autel de l'église", [[11, 1, 12, 1]], "une table de pierre, des cierges allumés"),
        ("bancs de l'église", [[9, 2, 10, 4], [13, 2, 14, 4]], "on les enjambe ; on se couche derrière"),
        ("meubles des maisons", [[1, 1, 1, 2], [3, 1, 4, 1], [1, 3, 2, 3], [21, 7, 22, 7], [22, 8, 22, 9], [19, 9, 20, 9], [1, 11, 1, 12], [3, 11, 4, 11], [1, 13, 2, 13]],
         "un âtre allumé, un lit, une table, un coffre"),
        ("croix de la place", [[11, 7, 11, 8]], "une haute croix de pierre sur trois marches rondes : c'est de là que Dame Béatrix crie les contrats ; on monte sur les marches"),
        ("blocs de pierre taillée", [[6, 7, 8, 7], [7, 8, 7, 8]], "des cubes de pierre grise hauts d'un mètre : on y grimpe ; abri"),
        ("traîneau des carriers", [[14, 7, 15, 7]], "lourd, en bois ferré ; on s'abrite derrière"),
        ("puits", [[7, 11, 7, 12]], "sa margelle ronde, de la glace au fond"),
        ("tronc du sapin", [[22, 1, 22, 1]], ""),
        ("branches basses du sapin", [[21, 0, 23, 0], [21, 1, 21, 1], [23, 1, 23, 1], [21, 2, 23, 2], [22, 3, 23, 3]], "elles tombent jusqu'à la neige : terrain difficile ; on s'y cache"),
        ("congère du sapin", [[19, 3, 20, 3], [18, 4, 21, 4]], "de la neige jusqu'à la taille : terrain difficile ; quelque chose peut y être pris"),
        ("barrière de la bergerie", [[17, 13, 23, 13], [17, 14, 17, 15], [23, 14, 23, 15]], "des perches à hauteur de hanche : on l'enjambe ; ouverte au sud"),
        ("paille de la bergerie", [[18, 14, 22, 15]], "les agneaux y dorment"),
        ("chemin de la vallée", [[10, 9, 13, 15]], "de la neige tassée"),
        ("chemin du château", [[16, 0, 18, 6]], "il monte vers le petit château de Sire Bertrand"),
    ])
THINGS["place_de_rochebise"] = [
    thing("porte de l'église", "porte", (11, 5), etat="ouverte", taille=(2, 1), note="grande ouverte après la messe ; fermée, sa barre tient contre un loup"),
    thing("porte de la maison du nord-ouest", "porte", (3, 4)),
    thing("porte de la maison de l'est", "porte", (18, 8)),
    thing("porte de la maison du sud-ouest", "porte", (5, 12)),
    thing("autel", "autel", (11, 1), taille=(2, 1), peint=True, note="des cierges, un vieux missel"),
    thing("puits de la place", "puits", (7, 11), taille=(1, 2), peint=True, note="dix mètres, de la glace au fond ; un seau et sa corde"),
]

L["chateau_de_rochebise"].update(sombre=False, arrivee="cour du château",
    grid=["########################",
          "#......#....ooo#.o...oo#",
          "#o.ooo.#..o...o#....ooo#",
          "#o.ooo.#.......#.....o.#",
          "#o.....#.......#......o#",
          "###.####ooo...o#####.###",
          "#o#...oo..o..o.oo....#o#",
          "#o#oo...o........oo..#o#",
          "#o#.................o#o#",
          "#oooo.o.oo....oooo.oooo#",
          "#ooooooooo#..#ooooooooo#",
          "#ooooooooo#..#ooooooooo#",
          "................o.......",
          "...oo.............oo....",
          ".......o..........oo....",
          "........................"],
    zones={"cour du château": [12, 8], "passage de la porte": [11, 10], "devant la porte": [12, 13], "chemin de ronde ouest": [5, 10], "chemin de ronde est": [18, 10],
           "escalier de l'ouest": [3, 9], "escalier de l'est": [20, 9], "grande salle": [2, 3], "donjon": [18, 3], "puits": [9, 3], "pente enneigée": [6, 13]},
    description="Le château de Rochebise, vu de haut, sous la neige, par un jour gris d'hiver : un petit château de montagne ; au sud, hors les murs, la "
                "pente enneigée, la route tassée qui monte à la porte, de gros rochers à demi enfouis ; en travers de l'image, la courtine du sud, son "
                "chemin de ronde et ses créneaux, et au milieu le passage de la grande porte ; derrière, la cour pavée sous la neige sale, pleine des "
                "affaires du village réfugié : trois charrettes chargées, des ballots, des couvertures, un feu de camp, et dans les deux angles du sud "
                "les escaliers de pierre du chemin de ronde ; au nord-ouest, la grande salle de Sire Bertrand, son plancher, sa longue table, son âtre "
                "allumé ; au nord-est, le rez-de-chaussée du donjon carré, ses dalles, son escalier à vis, ses râteliers d'armes ; entre les deux, un "
                "recoin de la cour, le puits et le tas de bûches.",
    decor=[
        ("piles de la grande porte", [[10, 10, 10, 11], [13, 10, 13, 11]], "la porte des nains tient entre elles"),
        ("courtines et murs du château", [[0, 0, 23, 0], [0, 1, 0, 11], [23, 1, 23, 11], [7, 1, 7, 4], [15, 1, 15, 4], [0, 5, 2, 5], [4, 5, 7, 5], [15, 5, 19, 5], [21, 5, 22, 5],
                                          [2, 6, 2, 8], [21, 6, 21, 8]], "de la pierre grise de Rochebise, épaisse d'un mètre et demi"),
        ("escaliers du chemin de ronde", [[2, 9, 4, 9], [19, 9, 21, 9]], "terrain difficile ; on monte par là sur la courtine"),
        ("chemin de ronde", [[1, 6, 1, 9], [22, 6, 22, 9], [1, 10, 9, 10], [14, 10, 22, 10]],
         "à trois mètres au-dessus de la cour, on y monte par les escaliers des angles : terrain surélevé, abri à moitié derrière les créneaux"),
        ("créneaux de la courtine", [[1, 11, 9, 11], [14, 11, 22, 11]], "on voit et on tire par-dessus ; six mètres de chute côté pente ; un géant les atteint en levant le bras"),
        ("âtre et bûches de la grande salle", [[1, 2, 1, 4]], "un grand feu"),
        ("table de la grande salle", [[3, 2, 5, 3]], "longue, entre deux bancs : on monte dessus"),
        ("puits de la cour", [[10, 2, 10, 2]], "sa margelle ronde"),
        ("tonneau et tas de bûches", [[12, 1, 14, 1], [14, 2, 14, 2]], "abri"),
        ("escalier à vis du donjon", [[21, 1, 22, 1], [20, 2, 22, 2], [21, 3, 21, 3]], "il monte aux étages : terrain difficile"),
        ("râteliers d'armes", [[17, 1, 17, 1], [22, 4, 22, 4]], "des lances, des arbalètes, des carreaux"),
        ("charrettes des réfugiés", [[9, 5, 10, 5], [10, 6, 10, 6], [3, 7, 4, 7], [17, 7, 18, 7]], "chargées de sacs et de couvertures : abri ; à plusieurs, on en pousse une en travers de la porte"),
        ("ballots et couvertures des réfugiés", [[8, 5, 8, 5], [14, 5, 14, 5], [6, 6, 7, 6], [13, 6, 13, 6], [15, 6, 16, 6], [6, 9, 6, 9], [8, 9, 9, 9], [14, 9, 17, 9], [20, 8, 20, 8]],
         "terrain difficile ; les gens du village s'y serrent"),
        ("feu de camp de la cour", [[8, 7, 8, 7]], ""),
        ("rochers de la pente", [[16, 12, 16, 12], [3, 13, 4, 13], [18, 13, 19, 14], [7, 14, 7, 14]], "à demi enfouis dans la neige : abri ; un géant en arrache un pour le lancer"),
        ("route du château", [[10, 12, 13, 15]], "de la neige tassée"),
        ("pente enneigée", [[0, 12, 23, 15]], "de la neige profonde"),
    ])
THINGS["chateau_de_rochebise"] = [
    thing("grande porte des nains", "grille", (11, 11), taille=(2, 1),
          note="forgée par les nains de Gris-Fer, du fer noir aux runes d'argent : les géants la veulent entière, ils ne la briseront pas ; fermée, elle tient"),
    thing("porte de la grande salle", "porte", (3, 5)),
    thing("porte du donjon", "porte", (20, 5), note="bardée de fer ; derrière, les femmes et les enfants du village"),
    thing("puits de la cour", "puits", (10, 2), peint=True, note="quinze mètres ; l'eau n'y gèle pas"),
    thing("feu de camp de la cour", "feu", (8, 7), peint=True, note="le feu des réfugiés, une marmite dessus"),
    thing("râtelier du donjon", "râtelier", (17, 1), peint=True, note="six arbalètes lourdes et leurs carreaux, quatre lances"),
]

L["carriere_de_rochebise"].update(sombre=False, arrivee="route du village",
    grid=["########################",
          "##########..############",
          "##########..############",
          "###ooooooo.....ooooooo##",
          "###oooo....o...oooooo###",
          "###ooo.o...o.....ooooo##",
          "###oo..o............oo##",
          "###oo...............oo##",
          "##ooo.........oo....oo##",
          "##ooo...............oo##",
          "##o..................o##",
          "##o.ooo..........o...o##",
          "##o..o..............oo##",
          "###o....oo..........oo##",
          "##########.....#########",
          "##########.....#########"],
    zones={"route du village": [12, 14], "quai de chargement": [11, 9], "grue": [16, 9], "entrée de Gris-Fer": [10, 2], "rails": [10, 6], "gradins de l'ouest": [3, 6],
           "gradins de l'est": [20, 7], "abri des outils": [17, 6], "blocs taillés": [4, 12]},
    description="La carrière de Rochebise, vue de haut, par un jour froid et clair : une carrière à ciel ouvert taillée dans la montagne grise, des faces de "
                "roche tout autour, de la neige sur leurs sommets ; à l'ouest et à l'est, des gradins de roc taillé, comme un escalier de géant, percés "
                "de trous de barre à mine ; le sol plat, de la poussière de pierre et des éclats ; au nord, au milieu, la bouche noire des mines de "
                "Gris-Fer, étayée de grosses poutres, d'où sortent deux rails rouillés et un wagonnet ; au bout des rails, au milieu, le quai de "
                "chargement, un plancher épais, et la grue de bois des carriers, sa corde et son crochet ; au nord-est, un abri de planches pour les "
                "outils ; des blocs de pierre taillée, un traîneau chargé, des coins et des masses ; la carrière s'ouvre au sud sur la route du village.",
    decor=[
        ("parois de la carrière", [[0, 0, 23, 0], [0, 1, 9, 2], [12, 1, 23, 2], [0, 3, 2, 7], [0, 8, 1, 13], [2, 13, 2, 13], [21, 4, 23, 4], [22, 3, 23, 13], [0, 14, 9, 15], [15, 14, 23, 15]],
         "des faces de roche grise hautes de six mètres : Athlétisme difficulté 15 pour les escalader"),
        ("escalier taillé dans le roc", [[4, 8, 4, 9]], "des marches étroites : par là, on monte aux gradins de l'ouest sans peine"),
        ("gradins de l'ouest", [[3, 3, 9, 3], [3, 4, 6, 4], [3, 5, 5, 5], [3, 6, 4, 7], [2, 8, 3, 9], [2, 10, 2, 12], [3, 13, 3, 13]],
         "des marches de géant taillées dans le roc, un mètre cinquante chacune : on y grimpe (terrain difficile) ; d'en haut, on domine la carrière"),
        ("gradins de l'est", [[15, 3, 21, 3], [15, 4, 20, 4], [20, 5, 21, 9], [21, 10, 21, 11], [20, 12, 21, 13]],
         "des marches de géant taillées dans le roc : on y grimpe (terrain difficile) ; d'en haut, on domine la carrière"),
        ("abri des outils", [[17, 5, 19, 5]], "un toit de planches sur ses poteaux, ouvert au sud : des coins, des masses, des cordes dessous"),
        ("wagonnet", [[11, 4, 11, 5]], "rouillé, sur les rails : poussé, il roule tout seul jusqu'au quai de chargement"),
        ("blocs de pierre taillée", [[7, 5, 7, 6], [4, 11, 6, 11], [5, 12, 5, 12], [17, 11, 17, 11]], "des cubes d'un mètre : on y grimpe ; abri"),
        ("traîneau chargé", [[8, 13, 9, 13]], "un bloc dessus ; il faut six hommes pour le tirer, ou un géant"),
        ("grue des carriers", [[14, 8, 15, 8]], "un bras de bois, une corde, un crochet de fer : elle lève un bloc d'une tonne"),
        ("quai de chargement", [[9, 8, 13, 9]], "un plancher épais, une marche au-dessus du sol"),
        ("rails de Gris-Fer", [[10, 3, 11, 7]], "rouillés, de la mine au quai"),
        ("entrée de Gris-Fer", [[10, 1, 11, 2]], "la bouche noire des vieilles mines naines, étayée de grosses poutres"),
        ("route du village", [[10, 14, 14, 15]], "des ornières de traîneaux"),
    ])
THINGS["carriere_de_rochebise"] = [
    thing("grue des carriers", "treuil", (14, 8), taille=(2, 1), peint=True, note="un bloc pend à son crochet quand on la charge ; le frein lâché, il tombe sur ce qui est dessous"),
    thing("frein de la grue", "levier", (14, 9), note="baissé, la grue lâche sa charge d'un coup"),
    thing("coffre à outils", "coffre", (16, 6), variante="", note="sous l'abri : des coins de fer, deux masses, quinze mètres de chaîne, de la corde"),
]

L["source_de_la_licorne"].update(sombre=True, arrivee="sentier du sud",
    grid=["oooooooooo####oooooooooo",
          "oooooooooo####oooooooooo",
          "ooooooo.oo####o..ooooooo",
          "ooooo...oooooooo...ooooo",
          "ooo....ooooooooo....oooo",
          "oooooo...o~~~~...ooooooo",
          "ooo.oo...o~~~o.......ooo",
          "ooo.ooo...oo~~...o......",
          ".............~...o...ooo",
          "ooo..........~~oo.ooo.oo",
          "ooooooo.......~oo.oo.ooo",
          "oooooooo......~....ooooo",
          "ooooooo........~...ooooo",
          "ooooooo........~..oooooo",
          "ooooooooo.......~.oooooo",
          "ooooooooo.......~~oooooo"],
    zones={"sentier du sud": [10, 14], "sentier de l'ouest": [1, 8], "sentier de l'est": [22, 7], "bord de la source": [11, 8], "racines du vieux chêne": [8, 4],
           "rochers de l'ouest": [3, 6], "tronc couché": [19, 6], "fougères de l'est": [19, 9], "ruisseau": [14, 12], "milieu de la clairière": [9, 10]},
    description="La source du Pacte, vue de haut, par une nuit sans lune, à la lueur des étoiles et de l'eau : une clairière cachée au cœur de la "
                "Vieille-Chasse, fermée tout autour par le sous-bois noir et les cimes des grands chênes ; au nord, au milieu, le vieux chêne, un tronc "
                "large comme une maison, dont les racines descendent jusqu'à la source : un bassin d'eau claire qui luit d'un gris d'argent, bordé de "
                "pierres moussues ; un ruisseau en sort et serpente vers le sud-est ; à l'ouest, trois gros rochers couverts de mousse ; à l'est, deux "
                "troncs couchés et un massif de hautes fougères ; d'autres fougères au sud-ouest ; de l'herbe rase, de la mousse, de petites fleurs "
                "blanches, des lucioles, une brume légère ; trois sentiers entrent dans la clairière, au sud, à l'ouest et à l'est.",
    decor=[
        ("vieux chêne", [[10, 0, 13, 2]], "un tronc large comme une maison : le plus vieil arbre de la Vieille-Chasse après le Chêne-Roi"),
        ("pierres moussues de la source", [[9, 5, 9, 6], [13, 6, 13, 6], [10, 7, 11, 7]], "glissantes : on s'y agenouille pour boire"),
        ("racines du vieux chêne", [[8, 1, 9, 2], [14, 1, 14, 2], [8, 3, 15, 3], [7, 4, 15, 4]], "grosses comme des troncs, moussues : terrain difficile ; on s'abrite entre deux"),
        ("source du Pacte", [[10, 5, 13, 5], [10, 6, 12, 6]], "une eau claire qui luit d'un gris d'argent, jusqu'à la taille ; la licorne y boit les nuits sans lune"),
        ("ruisseau", [[12, 7, 13, 7], [13, 8, 13, 9], [14, 9, 14, 11], [15, 12, 15, 13], [16, 14, 16, 15], [17, 15, 17, 15]], "large d'un pas, peu profond : on le saute"),
        ("rochers moussus", [[4, 5, 5, 6], [4, 7, 6, 7], [15, 9, 15, 10]], "on y grimpe ; abri"),
        ("troncs couchés", [[17, 5, 21, 5], [17, 7, 17, 8], [16, 9, 16, 10]], "couverts de mousse : on les enjambe ; abri pour qui se couche derrière"),
        ("fougères", [[18, 9, 20, 9], [18, 10, 19, 10], [5, 10, 6, 11], [7, 11, 7, 11], [6, 12, 6, 12]], "hautes comme un homme : on s'y cache ; terrain difficile"),
        ("sous-bois de la Vieille-Chasse", [[0, 0, 23, 1], [0, 2, 6, 2], [17, 2, 23, 2], [0, 3, 4, 3], [19, 3, 23, 3], [0, 4, 2, 4], [20, 4, 23, 4], [0, 5, 3, 5], [22, 5, 23, 5],
                                           [0, 6, 2, 7], [21, 6, 23, 6], [21, 8, 23, 8], [0, 9, 2, 9], [22, 9, 23, 9], [0, 10, 4, 10], [21, 10, 23, 10], [0, 11, 4, 11],
                                           [19, 11, 23, 12], [0, 12, 5, 12], [0, 13, 6, 13], [18, 13, 23, 15], [0, 14, 8, 15]],
         "de grands chênes, des ronces, le noir : terrain difficile ; on s'y cache, et on y est guetté"),
        ("sentiers", [[9, 12, 11, 15], [0, 8, 3, 8], [18, 7, 23, 7]], "de la terre et des racines"),
    ])
THINGS["source_de_la_licorne"] = [
    thing("filet des chasseurs", "filet piégé", (12, 9), note="tendu sous les feuilles au bord du ruisseau, pour la licorne : il prend ce qui marche dessus"),
    thing("lanterne sourde des chasseurs", "lanterne", (18, 6), etat="éteinte", variante="", note="posée derrière le tronc couché, volet fermé : c'est de là que les chasseurs guettent la source"),
    thing("sac du mage", "sac", (19, 6), cache=True, trouver={"comp": "Perception", "dd": 13},
          note="caché sous le tronc couché : une scie d'argent, un étui doublé de velours long comme une corne, et la lettre d'un acheteur de Clavière"),
]

L["crypte_de_griffemont"].update(sombre=True, arrivee="bas de l'escalier", vide_m=10,
    grid=["###########..###########",
          "###########..###########",
          "###########..###########",
          "########........########",
          "########........########",
          "#oooooo#........#ooooo.#",
          "#.oo...#..xxo.o.#oo.oo.#",
          "#.........xxo.o........#",
          "#.........oo...........#",
          "#.oooo.#........#...oo.#",
          "#oooooo#........#ooooo.#",
          "###########..###########",
          "######............######",
          "######....oooo....######",
          "######....oooo....######",
          "########################"],
    zones={"bas de l'escalier": [11, 3], "escalier de la chapelle": [11, 0], "puits aux os": [9, 7], "cloche des morts": [13, 7], "caveau des barons": [4, 7],
           "caveau des dames": [19, 8], "chambre du fondateur": [11, 12], "tombeau au gisant de plomb": [6, 9]},
    description="La crypte des Griffemont, sous la chapelle du château, vue de haut, dans le noir, à la lueur de quelques cierges : au nord, au milieu, "
                "l'escalier étroit qui descend de la chapelle dans la salle du milieu, de grandes dalles fendues, des toiles d'araignée ; au milieu de "
                "la salle, le puits aux os, un trou rond et noir dans sa margelle sculptée, et à l'est du puits le portique de chêne où pend la vieille "
                "cloche des morts, verte de bronze ; à l'ouest, derrière une grille, le caveau des barons, quatre tombeaux aux gisants de chevaliers, "
                "des couvercles brisés par terre, des tombeaux ouverts et vides ; à l'est, derrière une grille, le caveau des dames, quatre tombeaux, "
                "des couvercles fendus ; au sud, derrière le mur, la chambre du fondateur, son grand tombeau de marbre blanc entre deux griffons de "
                "pierre aux ailes ouvertes.",
    decor=[
        ("puits aux os", [[10, 6, 11, 7]], "un trou rond et noir : dix mètres, des siècles d'ossements au fond"),
        ("margelle du puits aux os", [[12, 6, 12, 7], [10, 8, 11, 8]], "un muret sculpté de griffons, à hauteur de genou : on l'enjambe"),
        ("portique de la cloche des morts", [[14, 6, 14, 7]], "deux poteaux de chêne, une vieille cloche de bronze vert : elle sonne seule quand un mort de la famille se lève"),
        ("couvercles brisés", [[2, 6, 3, 6], [2, 9, 5, 9], [17, 6, 18, 6], [20, 6, 21, 6], [20, 9, 21, 9]], "certains poussés de l'intérieur, d'autres soulevés au levier : terrain difficile"),
        ("tombeaux des barons", [[1, 5, 6, 5], [1, 10, 6, 10]], "un chevalier couché sur chaque couvercle ; deux sont ouverts et vides ; on monte dessus"),
        ("tombeaux des dames", [[17, 5, 21, 5], [17, 10, 21, 10]], "une dame couchée sur chaque couvercle ; on monte dessus"),
        ("tombeau du fondateur", [[10, 13, 13, 14]], "du marbre blanc, intact : Guilhem le Griffon, premier baron"),
        ("escalier de la chapelle", [[11, 0, 12, 2]], "étroit ; il remonte derrière l'autel de la chapelle du château"),
        ("roc et murs de la crypte", [[0, 0, 10, 2], [13, 0, 23, 2], [0, 3, 7, 4], [16, 3, 23, 4], [0, 5, 0, 10], [7, 5, 7, 6], [7, 9, 7, 10], [16, 5, 16, 6], [16, 9, 16, 10],
                                      [23, 5, 23, 10], [0, 11, 10, 11], [13, 11, 23, 11], [0, 12, 5, 14], [18, 12, 23, 14], [0, 15, 23, 15]], "de la pierre grise, des griffons sculptés partout"),
        ("caveau des barons", [[1, 5, 6, 10]], ""),
        ("caveau des dames", [[17, 5, 22, 10]], ""),
        ("chambre du fondateur", [[6, 12, 17, 14]], ""),
    ])
THINGS["crypte_de_griffemont"] = [
    thing("grille du caveau des barons", "grille", (7, 7), taille=(1, 2), peint=True, note="des barreaux de fer rouillés ; tordue de l'intérieur"),
    thing("grille du caveau des dames", "grille", (16, 7), taille=(1, 2), peint=True, note="des barreaux de fer rouillés"),
    thing("grille du fondateur", "grille", (11, 11), etat="verrouillée", taille=(2, 1), note="la seule que personne n'a forcée ; Maître Foulques en a la clé"),
    thing("cloche des morts", "cloche", (14, 7), peint=True, note="une vieille cloche de bronze vert sous son portique ; elle sonne seule la nuit : la faire taire (un chiffon sur le battant) calme les morts un tour"),
    thing("griffon de pierre de l'ouest", "statue", (7, 13), taille=(1, 2), peint=True, note="les ailes ouvertes, il garde le fondateur"),
    thing("griffon de pierre de l'est", "statue", (16, 13), taille=(1, 2), peint=True, note="les ailes ouvertes, il garde le fondateur"),
    thing("tombeau ouvert du baron Aymar", "tombeau", (4, 10), taille=(3, 1), peint=True,
          note="ouvert de l'extérieur, au levier ; au fond, à la place de ce qu'on y a pris, un petit gisant de plomb long comme la main : le signe de la confrérie des Gisants"),
    thing("cierges de l'escalier", "torche", (13, 3), peint=True, note="un cierge dans une niche"),
    thing("cierges de la salle", "torche", (9, 10), peint=True, note="deux cierges posés par terre"),
    thing("cierge du caveau des barons", "torche", (4, 6), peint=True),
    thing("cierge du caveau des dames", "torche", (22, 7), peint=True),
    thing("cierge du fondateur", "torche", (14, 12), peint=True),
]

L["egouts_de_griffemont"].update(sombre=True, arrivee="bas de l'escalier",
    grid=["########################",
          "#...####..#..#..#..#####",
          "#...####..#..#..#..#####",
          "#...####..#..#..#..#####",
          "#...####..#..#..#..#####",
          "##.#####.##.##.##.######",
          "#......................#",
          "#.~~~.~~~~~~~~~.~~~~~~~#",
          "#.~~~.~~~~~~~~~.~~~~~~~#",
          "#........~~............#",
          "###.####....######..####",
          "#....###.~~.###ooo..ooo#",
          "#....###.~~.###oooooooo#",
          "#....###.~~.###oooooooo#",
          "#....###.~~.###oooooooo#",
          "########################"],
    zones={"bas de l'escalier": [2, 3], "grand égout": [7, 6], "passerelle de l'ouest": [5, 7], "passerelle de l'est": [15, 8], "cellules": [12, 6], "égout du sud": [8, 12],
           "grille de sortie": [11, 14], "cellule de l'otyugh": [18, 11], "cachot du messager": [3, 12], "arrivée d'eau": [22, 6]},
    description="Les égouts de Griffemont, sous la tour du baron, vus de haut, dans le noir, à la lueur de quelques torches : de vieux cachots de brique "
                "humide qui servent d'égout au château ; en travers de l'image, le grand égout, un canal d'eau verte et trouble large de deux cases, un "
                "trottoir de brique de chaque côté, deux passerelles de planches ; l'eau entre à l'est par une grille rouillée ; au milieu, un second "
                "canal part vers le sud, une passerelle dessus, et sort par une autre grille ; au nord, quatre petites cellules côte à côte, de la "
                "paille pourrie et des chaînes, une grille chacune ; au nord-ouest, le palier et l'escalier qui remonte à la tour ; au sud-ouest, un "
                "cachot sec, une paillasse et un seau, derrière une porte ; au sud-est, une grande cellule noyée sous un tas d'ordures, d'os et de "
                "déchets ; sur le trottoir du nord, un casque d'acier poli, étrangement propre.",
    decor=[
        ("grille d'arrivée d'eau", [[23, 7, 23, 8]], "des barreaux rouillés : l'eau du château entre par là"),
        ("grille de sortie", [[9, 15, 10, 15]], "des barreaux rouillés ; au-delà, l'égout se jette dans les douves"),
        ("murs de brique", [[0, 0, 23, 0], [0, 1, 0, 15], [4, 1, 7, 4], [10, 1, 10, 4], [13, 1, 13, 4], [16, 1, 16, 4], [19, 1, 23, 5], [1, 5, 1, 5], [3, 5, 7, 5], [9, 5, 10, 5],
                            [12, 5, 13, 5], [15, 5, 16, 5], [18, 5, 18, 5], [23, 6, 23, 6], [23, 9, 23, 9], [1, 10, 2, 10], [4, 10, 7, 10], [12, 10, 17, 10], [20, 10, 23, 10],
                            [5, 11, 7, 14], [12, 11, 14, 14], [23, 11, 23, 14], [1, 15, 23, 15]], "de la vieille brique humide, de la vase, de la mousse"),
        ("casque poli", [[13, 6, 13, 6]], "un casque de garde, propre comme un sou neuf : tout ce que le cube n'a pas digéré"),
        ("tas d'ordures", [[15, 11, 17, 14], [18, 12, 19, 14], [20, 11, 22, 14]], "des os, des épluchures, cent ans de déchets : terrain difficile ; ce qui vit là y est chez lui"),
        ("grand égout", [[2, 7, 4, 8], [6, 7, 14, 8], [16, 7, 22, 8]], "une eau verte et trouble, un mètre de fond, deux cases de large"),
        ("égout du sud", [[9, 9, 10, 9], [9, 11, 10, 14]], "la même eau, qui file vers les douves"),
        ("passerelles de planches", [[5, 7, 5, 8], [15, 7, 15, 8], [9, 10, 10, 10]], "glissantes"),
        ("trottoirs de brique", [[1, 6, 22, 6], [1, 9, 8, 9], [11, 9, 22, 9], [8, 10, 8, 14], [11, 10, 11, 14]], "étroits, gluants : une personne de front"),
        ("escalier de la tour", [[1, 1, 3, 2]], "il remonte sous la tour du baron"),
        ("cellules", [[8, 1, 9, 4], [11, 1, 12, 4], [14, 1, 15, 4], [17, 1, 18, 4]], "de la paille pourrie, des chaînes rouillées"),
        ("cachot du messager", [[1, 11, 4, 14]], "sec ; une paillasse, un seau"),
    ])
THINGS["egouts_de_griffemont"] = [
    thing("grille de la première cellule", "grille", (8, 5), etat="ouverte"),
    thing("grille de la deuxième cellule", "grille", (11, 5), note="quelque chose de gris et de mou colle aux barreaux"),
    thing("grille de la troisième cellule", "grille", (14, 5)),
    thing("grille de la quatrième cellule", "grille", (17, 5), note="quelque chose de gris et de mou colle aux barreaux"),
    thing("grille de la grande cellule", "grille", (18, 10), etat="ouverte", taille=(2, 1), note="arrachée de ses gonds depuis longtemps"),
    thing("porte du cachot", "porte", (3, 10), etat="verrouillée", note="neuve, bardée de fer, dans ces vieux murs : la clé de la tour l'ouvre ; quelqu'un frappe derrière"),
    thing("paillasse du cachot", "paillasse", (2, 13), taille=(1, 2), peint=True, note="celle du prisonnier"),
    thing("torche du palier", "torche", (1, 3), peint=True),
    thing("torche du trottoir de l'ouest", "torche", (6, 6), peint=True),
    thing("torche du trottoir du milieu", "torche", (12, 6), peint=True),
    thing("torche du trottoir de l'est", "torche", (20, 6), peint=True),
    thing("torche du trottoir du sud", "torche", (14, 9), peint=True),
]

L["festin_d_aglae"].update(sombre=True, arrivee="sentier du sud",
    grid=["oooooooooooooooooooooooo",
          "oooooooooooooooooooooooo",
          "oooooooo...##...oooooooo",
          "oooo................oooo",
          "oooo.......oo.......oooo",
          "oooooo.....oo........ooo",
          "ooo.....oooooooo..oooooo",
          "oooo....o......o.....ooo",
          "ooo.....o......o.....ooo",
          "oooooo..o..oo..o..oooooo",
          "ooo.....o..oo..o....oooo",
          "ooo.ooo.o......o..oooooo",
          "ooo.....o......o..oooooo",
          "ooooooooooo...oooooooooo",
          "ooooooooooo...oooooooooo",
          "ooooooooooo...oooooooooo"],
    zones={"sentier du sud": [12, 14], "devant le trône": [13, 5], "table du haut": [11, 7], "chaudron": [13, 10], "table de l'ouest": [7, 9], "table de l'est": [16, 9],
           "tas de feuilles de l'ouest": [6, 8], "tas de feuilles de l'est": [17, 8], "terre brûlée": [5, 4], "potager": [17, 12], "érable rouge": [10, 3]},
    description="Le festin d'Aglaé, vu de haut, la nuit, à la lueur des chandelles et d'un feu : au fond des bois, l'enclos en ruine d'un vieux jardin, "
                "des murets de pierre moussue tout autour, le bois noir et ses lanternes de papier derrière ; un seul sentier arrive au sud ; le sol "
                "couvert de feuilles mortes rouges et brunes ; au nord, au milieu, un grand érable aux feuilles rouge sang et, à son pied, un trône "
                "tressé de branches, de bois de cerf et d'os ; devant le trône, trois longues tables en U ouvert vers le sud, des nappes tachées, des "
                "chandelles, des rôtis, des tourtes, des fruits, des bancs ; au milieu du U, un gros chaudron de fer noir sur son feu ; à l'ouest et à "
                "l'est des tables, cinq tas de feuilles longs comme un dormeur ; au nord-ouest, de la terre brûlée, deux pieux de fer et leurs chaînes, "
                "des traces de sabots ; au sud-est, un potager de terre noire, des citrouilles et un épouvantail tordu.",
    decor=[
        ("tronc de l'érable rouge", [[11, 2, 12, 2]], "son feuillage rouge sang couvre tout le nord de l'enclos : dessous, on est dans l'ombre"),
        ("trône d'Aglaé", [[11, 4, 12, 5]], "des branches, des bois de cerf et des os tressés"),
        ("tables du festin", [[8, 6, 15, 6], [8, 7, 8, 12], [15, 7, 15, 12]], "trois longues tables en U, des nappes tachées, des chandelles, des rôtis, des tourtes : qui mange s'endort ; on monte dessus, on les renverse"),
        ("chaudron d'Aglaé", [[11, 9, 12, 10]], "un gros chaudron de fer noir sur un feu"),
        ("tas de feuilles", [[3, 5, 5, 5], [3, 9, 5, 9], [4, 11, 6, 11], [18, 6, 20, 6], [18, 9, 20, 9]], "longs comme un dormeur : sous chacun, un invité qui dort en souriant ; terrain difficile"),
        ("tonneau de vin", [[3, 7, 3, 7]], ""),
        ("épouvantail du potager", [[20, 10, 20, 11]], "tordu, une tête de citrouille sous un chapeau ; il a l'air de regarder"),
        ("potager aux citrouilles", [[18, 11, 19, 12], [20, 12, 20, 12]], "de la terre noire, des citrouilles : terrain difficile"),
        ("murets en ruine de l'enclos", [[7, 1, 16, 1], [4, 2, 7, 2], [16, 2, 19, 2], [3, 3, 3, 4], [20, 3, 20, 4], [2, 4, 2, 13], [21, 4, 21, 13], [3, 13, 10, 13], [14, 13, 20, 13]],
         "de vieilles pierres moussues, à hauteur de hanche : on les enjambe ; abri"),
        ("bois noir", [[0, 0, 23, 0], [0, 1, 6, 1], [17, 1, 23, 1], [0, 2, 3, 2], [20, 2, 23, 2], [0, 3, 2, 3], [21, 3, 23, 3], [0, 4, 1, 13], [22, 4, 23, 13], [0, 14, 10, 15], [14, 14, 23, 15]],
         "des arbres nus et tordus, des ronces, des lanternes de papier aux branches : terrain difficile"),
        ("terre brûlée aux pieux", [[4, 3, 7, 4]], "de la terre noire, deux pieux de fer et leurs chaînes, des traces de sabots brûlées : là attendent les montures d'Aglaé"),
        ("sentier du sud", [[11, 13, 13, 15]], ""),
    ])
THINGS["festin_d_aglae"] = [
    thing("trône d'Aglaé", "trône", (11, 4), taille=(2, 2), peint=True, note="qui s'y assoit sans y être invité fait une sauvegarde de Sagesse difficulté 14, ou s'endort"),
    thing("feu du chaudron", "feu", (11, 9), taille=(2, 2), peint=True, note="sous le chaudron d'Aglaé ; éteint, la moitié de l'enclos est dans le noir"),
    thing("chandelles de la table du haut", "torche", (10, 6), peint=True),
    thing("chandelles du milieu", "torche", (13, 6), peint=True),
    thing("chandelles de la table de l'ouest", "torche", (8, 9), peint=True),
    thing("chandelles de la table de l'est", "torche", (15, 9), peint=True),
    thing("lanterne de papier de l'ouest", "lanterne", (1, 7), peint=True),
    thing("lanterne de papier de l'est", "lanterne", (22, 7), peint=True),
]

L["cabinet_d_orbrun"].update(sombre=False, arrivee="palier de l'escalier", vide_m=25,
    grid=["xxxxxxxxxxxx#####xxxxxxx",
          "xxxxxxxxxx#########xxxxx",
          "xxxxxxxxx###########xxxx",
          "xxxxxxxx##o..oo...###xxx",
          "xxxxxxx##oo.....oo.###xx",
          "#########oo......oo.##xx",
          "##oo..###o..........###x",
          "#ooo................###x",
          "#ooo................###x",
          "#ooo...##o..........###x",
          "#########oo.......oo###x",
          "xxxxxxx###o..oo..oo###xx",
          "xxxxxxx###oo.oo..o####xx",
          "xxxxxxxx####o....####xxx",
          "xxxxxxxxx###########xxxx",
          "xxxxxxxxxx#########xxxxx"],
    zones={"palier de l'escalier": [5, 8], "escalier à vis": [2, 8], "porte du cabinet": [8, 8], "cercle de runes": [14, 8], "bureau d'Orbrun": [16, 6],
           "bibliothèque": [12, 3], "établi aux horloges": [11, 6], "planétaire": [15, 11], "niche de l'automate": [18, 8], "établi aux automates": [16, 10]},
    description="Le cabinet d'Orbrun, en haut de la vieille tour de Griffemont, vu de haut sans son toit : une grande salle ronde dans un mur de pierre "
                "épais, les toits d'ardoise du château loin en dessous ; un parquet à chevrons, et au milieu un cercle de runes tracé à la craie "
                "bleue ; au nord, deux grandes armoires de livres et une lunette de laiton sur son trépied ; au nord-est, le bureau d'Orbrun, couvert "
                "de carnets ouverts ; à l'ouest, deux longs établis chargés d'horloges de laiton, de rouages et de ressorts ; au sud-est, un établi "
                "d'automates à demi montés ; au sud, un grand planétaire de laiton ; à l'est, contre le mur, un automate de bronze grand comme un homme, "
                "immobile ; à l'ouest, par une seule porte, le petit palier dallé de l'escalier à vis, où veille une statue de pierre.",
    decor=[
        ("escalier à vis", [[2, 6, 3, 6], [1, 7, 3, 9]], "il descend dans la tour : terrain difficile"),
        ("établi aux horloges", [[10, 3, 10, 5], [9, 4, 9, 6]], "des horloges de laiton, des rouages, des ressorts : on monte dessus"),
        ("lunette de laiton", [[13, 3, 14, 3]], "sur son trépied, pointée vers la fenêtre du nord"),
        ("bureau d'Orbrun", [[16, 4, 17, 4], [17, 5, 18, 5]], "couvert de carnets ouverts : ceux que le baron veut"),
        ("établi aux automates", [[18, 10, 19, 10], [17, 11, 18, 11], [17, 12, 17, 12]], "des automates à demi montés, des outils fins"),
        ("établi aux rouages", [[9, 9, 9, 10], [10, 10, 10, 12], [11, 12, 11, 12], [12, 13, 12, 13]], "des mécanismes, une lampe"),
        ("planétaire de laiton", [[13, 11, 14, 12]], "des planètes de laiton et de verre qui tournent seules ; lourd : renversé, il écrase ce qui est à côté"),
        ("armoires de livres", [[11, 1, 16, 2]], "deux grandes armoires contre le mur du nord, pleines jusqu'en haut"),
        ("cercle de runes", [[12, 6, 16, 10]], "tracé à la craie bleue sur le parquet : Orbrun s'y tient pour lancer ses sorts ; on l'efface d'un coup de pied"),
        ("palier", [[4, 6, 6, 9]], "des dalles ; la porte du cabinet est à l'est"),
        ("mur de la tour", runs(["xxxxxxxxxxxx#####xxxxxxx", "xxxxxxxxxx#########xxxxx", "xxxxxxxxx###########xxxx", "xxxxxxxx##o..oo...###xxx", "xxxxxxx##oo.....oo.###xx",
                                 "#########oo......oo.##xx", "##oo..###o..........###x", "#ooo................###x", "#ooo................###x", "#ooo...##o..........###x",
                                 "#########oo.......oo###x", "xxxxxxx###o..oo..oo###xx", "xxxxxxx###oo.oo..o####xx", "xxxxxxxx####o....####xxx", "xxxxxxxxx###########xxxx",
                                 "xxxxxxxxxx#########xxxxx"], "#"), "de la pierre épaisse de deux mètres, des fenêtres étroites"),
        ("le vide autour de la tour", runs(["xxxxxxxxxxxx#####xxxxxxx", "xxxxxxxxxx#########xxxxx", "xxxxxxxxx###########xxxx", "xxxxxxxx##o..oo...###xxx", "xxxxxxx##oo.....oo.###xx",
                                            "#########oo......oo.##xx", "##oo..###o..........###x", "#ooo................###x", "#ooo................###x", "#ooo...##o..........###x",
                                            "#########oo.......oo###x", "xxxxxxx###o..oo..oo###xx", "xxxxxxx###oo.oo..o####xx", "xxxxxxxx####o....####xxx", "xxxxxxxxx###########xxxx",
                                            "xxxxxxxxxx#########xxxxx"], "x"), "vingt-cinq mètres jusqu'aux toits d'ardoise du château"),
    ])
THINGS["cabinet_d_orbrun"] = [
    thing("porte du cabinet", "porte", (7, 7), etat="verrouillée", taille=(1, 2), note="du chêne bardé de fer, fermée de l'intérieur ; Orbrun parle à travers"),
    thing("gardien de pierre", "statue", (4, 6), peint=True,
          note="un guerrier de pierre grise, les mains sur le pommeau de son épée : il garde l'escalier ; s'il s'éveille, pose son pion et retire la statue"),
    thing("automate de bronze", "statue", (19, 7), taille=(1, 2), peint=True,
          note="grand comme un homme, immobile contre le mur ; il obéit à Orbrun : s'il s'éveille, pose son pion et retire la statue"),
    thing("carnets d'Orbrun", "livre", (17, 4), etat="ouvert", note="sur le bureau : ce que le baron prépare pour le jour où la Reine mourra, de la main même de son mage"),
]

L["entrepot_des_quais"].update(sombre=True, arrivee="quai",
    grid=["########################",
          "########################",
          "##ooo..ooo..ooo..#o.ooo#",
          "##ooo..ooo..ooo..#o....#",
          "##ooo..ooo..ooo......oo#",
          "##ooo..ooo..ooo..#######",
          "##ooo..ooo..ooo.......##",
          "##ooo..ooo..ooo.oooooo##",
          "##....................##",
          "##...........oo.......##",
          "##oo.ooo.....oooo.oooo##",
          "##oo..............oooo##",
          "########....############",
          ".....o...........o......",
          "~~~~~~~~~~~~~~~~~~~~~~~~",
          "~~~~~~~~~~~~~~~~~~~~~~~~"],
    zones={"quai": [10, 13], "porte du quai": [10, 12], "allée du milieu": [10, 6], "allée de l'ouest": [5, 5], "allée de l'est": [15, 5], "palan": [12, 10],
           "bureau du contremaître": [19, 3], "ballots de drap": [18, 8], "fond de l'entrepôt": [10, 2], "tonneaux": [6, 11]},
    description="L'entrepôt des quais, à Port-Lumineux, vu de haut sans son toit, la nuit, à la lueur de quelques lanternes à huile : au sud, l'eau noire "
                "du port et le quai de pierre, deux bittes d'amarrage ; la grande porte de l'entrepôt s'ouvre au milieu du mur du sud ; dedans, une "
                "grande salle au vieux plancher, trois hautes piles de caisses de toutes tailles et deux allées entre elles, de la paille partout, des "
                "trous de rats au pied des murs ; à l'est, de gros ballots de drap serrés dans de la toile, et d'autres caisses ; près du mur du sud, "
                "des tonneaux et, au milieu, le palan de bois, sa chaîne et son crochet ; au nord-est, le bureau du contremaître, sa table, ses "
                "registres, son poêle de fonte, sa porte à l'ouest.",
    decor=[
        ("murs de l'entrepôt", [[0, 0, 23, 1], [0, 2, 1, 12], [2, 12, 7, 12], [12, 12, 23, 12], [17, 2, 17, 3], [17, 5, 23, 5], [23, 2, 23, 4], [22, 6, 23, 11]],
         "de la pierre ; sans toit sur l'image ; des trous de rats au pied"),
        ("piles de caisses", [[2, 2, 4, 7], [7, 2, 9, 7], [12, 2, 14, 7], [2, 10, 3, 11], [18, 10, 21, 11]],
         "hautes de deux mètres : on y grimpe, elles cachent tout ; l'une d'elles n'est peut-être pas une caisse"),
        ("ballots de drap", [[16, 7, 21, 7]], "du drap serré dans de la toile : on monte dessus, on s'y enfonce"),
        ("tonneaux", [[5, 10, 7, 10], [15, 10, 16, 10]], "de l'huile de lampe : ça brûle"),
        ("palan", [[13, 9, 14, 10]], "un treuil de bois, une chaîne, un crochet : il lève une caisse, et la lâche"),
        ("meubles du bureau", [[18, 2, 18, 3], [20, 2, 22, 2], [21, 4, 22, 4]], "une table, des registres, un poêle de fonte"),
        ("bittes d'amarrage", [[5, 13, 5, 13], [17, 13, 17, 13]], ""),
        ("quai", [[0, 13, 23, 13]], "de grosses pierres mouillées"),
        ("eau du port", [[0, 14, 23, 15]], "noire et froide, quatre mètres de fond"),
        ("allées", [[5, 2, 6, 9], [10, 2, 11, 9], [15, 2, 16, 6]], "de la paille par terre"),
    ])
THINGS["entrepot_des_quais"] = [
    thing("grande porte du quai", "porte", (8, 12), etat="ouverte", taille=(4, 1), note="deux vantaux et une rampe de planches ; fermée, on entend tout de même gratter dedans"),
    thing("porte du bureau", "porte", (17, 4)),
    thing("lanterne de l'allée de l'ouest", "lanterne", (5, 8), peint=True, note="pendue à une poutre"),
    thing("lanterne de l'allée du milieu", "lanterne", (10, 8), peint=True, note="pendue à une poutre"),
    thing("lanterne des ballots", "lanterne", (19, 6), peint=True, note="pendue à une poutre"),
    thing("registre du contremaître", "livre", (19, 2), note="les arrivages du mois : une caisse de draps que personne n'a commandée, entrée il y a neuf jours"),
    thing("coffre du contremaître", "coffre", (22, 3), etat="verrouillé", variante="b", note="la paie des débardeurs : une soixantaine de pièces d'argent"),
]

L["griffon_d_or"].update(sombre=False, arrivee="place de Griffemont",
    grid=["########################",
          "#..o..##################",
          "#.ooo.#....oo..o.#...oo#",
          "#.....#o...o...o.#.oo.o#",
          "#.....#o..ooo..o......o#",
          "#.....#o...o...o.#....o#",
          "###.###........o.#######",
          "#.......ooooo..o.#..ooo#",
          "#.o............oo#...oo#",
          "#.o.....ooooo........oo#",
          "#...oo...........#...oo#",
          "#................#ooo..#",
          "#########..#############",
          "#########..#############",
          "........................",
          "........................"],
    zones={"place de Griffemont": [10, 14], "porte du Griffon d'Or": [10, 12], "tableau des contrats": [14, 14], "grande salle": [13, 8], "foyer": [9, 4], "comptoir": [14, 5],
           "cabinet de l'intendant": [3, 4], "cuisine": [19, 4], "escalier des chambres": [19, 8], "tables rondes": [3, 10], "griffon de la place": [5, 14]},
    description="Le Griffon d'Or, l'auberge de la place de Griffemont, vue de haut sans son toit, le soir, à la lueur du feu : au sud, les pavés de la "
                "place, le griffon de pierre du baron sur son socle, la porte voûtée de l'auberge au milieu de la façade et, à droite de la porte, le "
                "tableau de bois des contrats ; dedans, la grande salle en équerre, un plancher ciré, au milieu un foyer ouvert dans son cercle de "
                "pierres, deux longues tables et leurs bancs, deux tables rondes à l'ouest, un long comptoir à l'est, des bannières vert et or au mur "
                "du nord et, entre elles, la statuette dorée du griffon ; au nord-ouest, le cabinet de l'intendant, un tapis rouge, un bureau et ses "
                "registres ; au nord-est, la cuisine carrelée, son âtre dans l'angle ; au sud-est, l'escalier des chambres et des tonneaux.",
    decor=[
        ("tableau des contrats", [[13, 12, 15, 13]], "un panneau de bois sur la façade, à droite de la porte : Maître Foulques y fait afficher les contrats du baron"),
        ("foyer", [[11, 3, 11, 3], [10, 4, 12, 4], [11, 5, 11, 5]], "un feu ouvert dans son cercle de pierres, au milieu de la salle"),
        ("grandes tables", [[8, 7, 12, 7], [8, 9, 12, 9]], "deux longues tables et leurs bancs : on monte dessus"),
        ("comptoir", [[15, 2, 15, 8], [16, 8, 16, 8]], "long, du chêne ciré, des tonnelets : on saute par-dessus"),
        ("console aux écritures", [[7, 3, 7, 5]], "des feuilles, de l'encre : c'est là qu'on signe pour prendre un contrat"),
        ("tablette du griffon d'or", [[11, 2, 12, 2]], "une statuette de griffon dorée entre deux bannières vert et or : on boit à la santé du baron en la regardant"),
        ("tables rondes", [[2, 8, 2, 9], [4, 10, 5, 10]], ""),
        ("bureau et fauteuil de l'intendant", [[3, 1, 3, 1], [2, 2, 4, 2]], "des registres ouverts"),
        ("âtre et meubles de la cuisine", [[21, 2, 22, 2], [19, 3, 20, 3], [22, 3, 22, 5]], ""),
        ("escalier des chambres", [[20, 7, 22, 7], [21, 8, 22, 10]], "il monte à l'étage : terrain difficile"),
        ("tonneaux", [[18, 11, 20, 11]], ""),
        ("place de Griffemont", [[0, 14, 23, 15]], "pavée ; le griffon de pierre du baron sur son socle"),
    ])
L["griffon_d_or"]["decor"].append(("murs du Griffon d'Or", runs(L["griffon_d_or"]["grid"], "#"), "de la pierre grise ; sans toit sur l'image"))
THINGS["griffon_d_or"] = [
    thing("porte du Griffon d'Or", "porte", (9, 13), etat="ouverte", taille=(2, 1), note="sous son arc de pierre ; ouverte tant que la salle est pleine"),
    thing("porte du cabinet de l'intendant", "porte", (3, 6), note="Maître Foulques la ferme derrière lui"),
    thing("porte de la cuisine", "porte", (17, 4), etat="ouverte"),
    thing("porte de l'escalier", "porte", (17, 9)),
    thing("feu du foyer", "feu", (11, 4), peint=True, note="le grand feu de la salle"),
    thing("griffon de pierre de la place", "statue", (3, 14), taille=(2, 2), peint=True, note="le griffon du baron, les ailes ouvertes, sur son socle"),
    thing("registre de l'intendant", "livre", (3, 2), etat="ouvert", note="le registre de Maître Foulques : qui a pris quel contrat, et ce que chacun doit au baron"),
    thing("coffre de l'intendant", "coffre", (5, 3), etat="verrouillé", variante="c", note="l'or des contrats : Maître Foulques paie comptant, et note tout"),
]

L["grand_essart"].update(sombre=False, arrivee="route de l'ouest",
    grid=["oooooooooooooooooooooooo",
          "oooo.....######......ooo",
          "ooo......#o..o#.oooo.ooo",
          "ooo......#o...#.......oo",
          "ooo...o..###.##.....oooo",
          "oo.......ooo....ooo...oo",
          "oo#####..ooo....ooo.....",
          "oo#o..................oo",
          "oo#o.o#...............oo",
          "oo#####.....ooooo.######",
          "........oo........#o.oo#",
          "......................o#",
          "oooooo.........ooo######",
          "oooooo.ooo.....ooo.....o",
          "ooo....ooo...........ooo",
          "oooooooooooooooooooooooo"],
    zones={"route de l'ouest": [1, 10], "pile aux contrats": [12, 6], "cabane de Gildas": [12, 3], "milieu du village": [11, 8], "scie de long": [14, 10],
           "meules de charbon": [6, 13], "cabane de l'ouest": [4, 8], "cabane de l'est": [20, 11], "grumes": [15, 7], "sentier de la Vieille-Chasse": [22, 6],
           "poteau du Pacte": [20, 5]},
    description="Grand-Essart, vu de haut, par un beau jour d'automne : le village des bûcherons, une grande clairière de terre battue, de copeaux et de "
                "sciure, fermée tout autour par la forêt rousse ; trois cabanes de rondins, sans toit sur l'image, un lit, une table et un âtre dans "
                "chacune : celle de Maître Gildas au nord, une à l'ouest, une à l'est ; devant la cabane de Gildas, la pile de bois fendu où sont "
                "clouées les feuilles des contrats ; au milieu, la scie de long, un grand tronc sur ses tréteaux, et une charrette chargée de bûches ; "
                "au sud-ouest, deux meules de charbon, des dômes de terre qui fument, et des sacs de charbon ; trois piles de grumes, au nord-est, à "
                "l'est et au sud ; la route arrive à l'ouest ; à l'est, un sentier part dans la Vieille-Chasse, à côté du haut poteau sculpté du "
                "Pacte, noué de rubans rouges.",
    decor=[
        ("murs des cabanes", [[9, 1, 14, 1], [9, 2, 9, 3], [14, 2, 14, 3], [9, 4, 11, 4], [13, 4, 14, 4], [2, 6, 6, 6], [2, 7, 2, 8], [6, 8, 6, 8], [2, 9, 6, 9], [18, 9, 23, 9],
                              [18, 10, 18, 10], [23, 10, 23, 11], [18, 12, 23, 12]], "des rondins ; sans toit sur l'image"),
        ("meubles des cabanes", [[10, 2, 10, 3], [13, 2, 13, 2], [3, 7, 3, 8], [5, 8, 5, 8], [19, 10, 19, 10], [21, 10, 22, 10], [22, 11, 22, 11]], "un lit, une table, un âtre de pierre"),
        ("pile aux contrats", [[9, 5, 11, 6]], "du bois fendu, bien rangé ; des feuilles clouées dessus : les contrats de Maître Gildas ; on y grimpe"),
        ("piles de grumes", [[16, 2, 19, 2], [16, 5, 18, 6], [15, 12, 17, 13]], "de longs troncs empilés : on y grimpe ; abri ; les coins ôtés, ils roulent"),
        ("scie de long", [[12, 9, 16, 9]], "un grand tronc sur ses tréteaux et la scie à deux hommes : on monte dessus, on passe dessous à quatre pattes"),
        ("charrette de bûches", [[8, 10, 9, 10]], ""),
        ("meules de charbon", [[4, 12, 5, 13], [7, 13, 8, 14]], "des dômes de terre et de mottes qui fument : brûlants ; crevés, ils crachent des braises"),
        ("sacs de charbon", [[3, 12, 3, 13], [9, 13, 9, 14]], ""),
        ("souche", [[6, 4, 6, 4]], ""),
        ("poteau du Pacte", [[20, 4, 20, 4]], "un haut poteau sculpté, noué de rubans rouges : au-delà, c'est la Vieille-Chasse, et le Pacte du Chêne"),
        ("lisière de la forêt", [[0, 0, 23, 0], [0, 1, 3, 1], [21, 1, 23, 2], [0, 2, 2, 4], [22, 3, 23, 3], [21, 4, 23, 4], [0, 5, 1, 9], [22, 5, 23, 5], [22, 7, 23, 8], [0, 12, 2, 14],
                                 [23, 13, 23, 13], [21, 14, 23, 14], [0, 15, 23, 15]], "de grands chênes et des hêtres roux : terrain difficile ; on s'y cache"),
        ("route de l'ouest", [[0, 10, 7, 11]], "des ornières de chariots"),
        ("sentier de la Vieille-Chasse", [[19, 6, 23, 6]], ""),
    ])
THINGS["grand_essart"] = [
    thing("porte de la cabane de Gildas", "porte", (12, 4)),
    thing("porte de la cabane de l'ouest", "porte", (6, 7)),
    thing("porte de la cabane de l'est", "porte", (18, 11)),
    thing("pile aux contrats", "tas de bois", (9, 5), taille=(3, 2), peint=True, note="Maître Gildas y cloue ses contrats : on décroche la feuille pour le prendre"),
    thing("charrette de bûches", "charrette", (8, 10), taille=(2, 1), peint=True, note="chargée ; ses brancards à terre"),
    thing("coffre de Maître Gildas", "coffre", (11, 2), etat="verrouillé", variante="", note="la caisse des bûcherons : l'or des contrats, et le vieux parchemin du Pacte du Chêne"),
]

# <<MAPS>>


def paint(place: str) -> str:
    import repaint_rues          # its fal call and data: URIs
    prompt = vr.HEAD + L[place]["prompt"] + vr.TAIL
    body = {"prompt": prompt, "image_urls": [repaint_rues.uri(vr.sketch(place))], "num_images": 1, "aspect_ratio": "3:2", "output_format": "jpeg", "resolution": "2K"}
    try:
        got = repaint_rues.call(vr.MODEL, body)
    except Exception as e:          # one map failing does not stop the others
        return f"{place}: FAILED {type(e).__name__} {e}"
    got.resize((COLS * C, ROWS * C), Image.LANCZOS).save(OUT / f"{place}.jpg", quality=93)
    (OUT / f"{place}.prompt.txt").write_text(f"{vr.MODEL} over the sketch of tools/build_contract_maps.py\n{prompt}\n", encoding="utf-8")
    return f"{place}: painted"


def whole(place: str) -> dict:
    """The map as it is written: grid, zones, scenery and things, checked against the rules of the board before anything touches the disk."""
    lay = L[place]
    g = lay["grid"]
    assert len(g) == ROWS and all(len(r) == COLS and set(r) <= set(".#o~x") for r in g), (place, [len(r) for r in g])
    zones = lay["zones"]
    bad = [(n, c, g[c[1]][c[0]]) for n, c in zones.items() if g[c[1]][c[0]] not in vr.WALK]
    assert not bad, (place, bad)
    a = zones[lay["arrivee"]]
    assert g[a[1]][a[0]] == ".", (place, "arrival", a)
    things = THINGS[place]
    assert len({t["nom"] for t in things}) == len(things), (place, "two things with one name")
    data = {"cols": COLS, "rows": ROWS, "image": f"map_{place}.jpg", "sombre": lay["sombre"], "arrivee": lay["arrivee"], "description": lay["description"],
            **({"vide_m": lay["vide_m"]} if lay.get("vide_m") else {}),          # how far a creature shoved over the edge falls (server/tactical.py shove)
            "zones": zones, "grille": g, "decor": [{"nom": n, "cases": c, **({"note": note} if note else {})} for n, c, note in lay["decor"]], "objets": things}
    for n, cases, _ in lay["decor"]:
        assert all(0 <= x0 <= x1 < COLS and 0 <= y0 <= y1 < ROWS for x0, y0, x1, y1 in cases), (place, n, cases)
    named = {(x, y) for _, cases, _ in lay["decor"] for x0, y0, x1, y1 in cases for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    bare = [(x, y) for y in range(ROWS) for x in range(COLS) if g[y][x] in "o#x" and (x, y) not in named]
    assert not bare, (place, "squares one climbs on, walls or drops with no name for the GM", bare)
    sys.path.insert(0, str(ROOT))
    from server.tactical import Board
    board = Board(ROOT / "data", ROOT / "web" / "art")
    board._load = lambda p: data if p == place else None          # the board reads the map from here, not from data/maps
    board.reset([{"id": f"p{i}", "nom": f"Essai {i}", "niveau": 3} for i in range(5)])
    board._enter(place)
    refused = sorted({t["nom"] for t in things} - {o["nom"] for o in board.objects.values()})
    assert not refused, (place, "refused by the rules of the board", refused)
    for t in things:          # a kind that only exists painted is painted; a state is one of its kind
        kind = board.kinds()[t["genre"]]
        assert t.get("etat", kind["defaut"]) in kind["etats"] and (t.get("peint") or not kind.get("peint_seul")), (place, t["nom"])
    traps = [o for o in board.objects.values() if board._trap(o) and not o.get("manuel")]
    caught = [(t["nom"], o["nom"]) for t in board.tokens.values() for o in traps if o["x"] <= t["x"] < o["x"] + o["w"] and o["y"] <= t["y"] < o["y"] + o["h"]]
    assert len(board.tokens) == 5 and not caught and all(g[t["y"]][t["x"]] == "." and not board._blocked(t["x"], t["y"]) for t in board.tokens.values()), (place, "the party's arrival", caught)
    seen, todo = {tuple(a)}, [tuple(a)]          # every named zone can be walked to from where the party arrives (shut doors open)
    while todo:
        x, y = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (x + dx, y + dy)
                if n not in seen and 0 <= n[0] < COLS and 0 <= n[1] < ROWS and g[n[1]][n[0]] in vr.WALK:
                    seen.add(n)
                    todo.append(n)
    lost = [z for z, c in zones.items() if tuple(c) not in seen and not lay.get("apart", {}).get(z)]
    assert not lost, (place, "zones one cannot walk to", lost)
    return data


def build(place: str) -> None:
    if "grid" not in L[place]:
        print(f"{place}: no grid yet (only its sketch)")
        return
    data = whole(place)
    path = ROOT / "data" / "maps" / f"{place}.json"
    tmp = OUT / f"{place}.json.tmp"          # written beside, then moved in one step: nobody reads half a file
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import map_view          # the map's "vue" (dessus / oblique) is kept (DND-l2n0)
    data = map_view.keep(place, data, 'dessus')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    print(f"{place}: {sum(r.count('.') for r in data['grille'])} free, {len(data['objets'])} things")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    names = list(L) if sys.argv[2:] == ["all"] and cmd != "paint" else sys.argv[2:]          # each paint is paid: its places by name, always
    if cmd not in ("sketch", "paint", "keep", "build") or not names or [n for n in names if n not in L]:
        sys.exit(__doc__ + f"\nunknown or missing names: {[n for n in names if n not in L]}\nmaps: {' '.join(L)}")
    OUT.mkdir(parents=True, exist_ok=True)
    if cmd == "sketch":
        for p in names:
            assert len(L[p]["sketch"]) == ROWS and all(len(r) == COLS for r in L[p]["sketch"]), (p, [len(r) for r in L[p]["sketch"]])
            vr.sketch(p).save(OUT / f"sketch_{p}.png")
            print(OUT / f"sketch_{p}.png")
    elif cmd == "paint":
        with ThreadPoolExecutor(8) as pool:
            for line in pool.map(paint, names):
                print(line, flush=True)
    elif cmd == "keep":
        for p in names:
            vr.keep(p)
    else:
        for p in names:
            build(p)
