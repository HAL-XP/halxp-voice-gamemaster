"""The six battle maps of the open world's road encounters (Alex, 14 Dec 2026): « Sur la route » of data/adventures/monde-ouvert.md
named no map. One per landscape, each a real place to fight or talk on the road: the cliff road of the coast, the snowy pass of the
Monts-Chauves, the deep forest road of the east, the country road and its bridge in the Val-Royal, the ash road of the Hautes-Cendres,
and a night bivouac in a clearing by the road.
Made as the Val-Royal's maps (tools/build_val_royal_maps.py, whose sketch and keep are used here): a colour-block sketch of each planned
grid, painted over by Gemini 3 Pro image edit in the realistic aerial style of the family's maps, then the grid, the zones, the scenery
and the things written by looking at the paint. Grid: "." free, "#" wall, "o" climbable / difficult, "~" water, "x" void.
Every command wants its places by name and touches only those. A map is written once, whole, with its things (listed with every
other map's in tools/build_map_objects.py, taken from there), after the board has taken every one of them and put a party of five down
on free ground: a test reading data/maps while this runs never finds half a map.
Usage: python tools/build_road_maps.py sketch place ...     -> runtime/routes/sketch_<place>.png
       python tools/build_road_maps.py paint place ...      -> runtime/routes/<place>.jpg (one paid call each, ~0.15 USD)
       python tools/build_road_maps.py keep place ...       -> web/art/map_<place>.jpg (+ .prompt.txt)
       python tools/build_road_maps.py build place ...      -> data/maps/<place>.json, grid, zones, scenery and things
       ("all" in place of the names, except for paint: the six maps of this file)"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_val_royal_maps as vr  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runtime" / "routes"
COLS, ROWS, C = vr.COLS, vr.ROWS, vr.C

L = {}

# ================= the sketches: the planned grids, and what is drawn on them =================
# ops: ("r", colour, x0, y0, x1, y1) a rectangle in squares (x1, y1 excluded) ; ("d", colour, cx, cy, rx[, ry]) a disc

L["route_falaise"] = {
    "sketch": ["oo......o.........ooo...",
               "o..................oo...",
               "........................",
               "............oo..........",
               "............oo..........",
               "........................",
               "........................",
               "........................",
               "........................",
               "........................",
               "........................",
               "..xxxx............xxxxxx",
               "xxxxxxxx........xxxxxxxx",
               "xxxxxxxxxx....xxxxxxxxxx",
               "xxxxxxxxxxxxxxxxxxxxxxxx",
               "xxxxxxxxxxxxxxxxxxxxxxxx"],
    "pal": {".": (118, 122, 84), "o": (130, 128, 122), "x": (44, 74, 92)},
    "ops": [("r", (152, 134, 104), 0, 6, 24, 9),
            ("r", (96, 68, 42), 0, 10.42, 2, 10.58), ("r", (96, 68, 42), 6, 10.42, 24, 10.58),
            ("r", (188, 184, 174), 7.1, 3.7, 8.9, 4.9), ("d", (236, 214, 150), 8, 5.15, .16),
            ("d", (34, 72, 44), 3.5, 2.5, .85), ("d", (34, 72, 44), 16.5, 1.8, .85), ("d", (34, 72, 44), 19.6, 4.3, .85), ("d", (34, 72, 44), 11.5, 11.9, .8)],
    "prompt": "A coast road on top of high sea cliffs, on a windy grey afternoon. The lower part of the picture (the blue-grey area) is the sea "
              "far below, seen from straight above: dark teal water, white surf breaking on black rocks at the foot of the cliff. Its ragged "
              "outline is the cliff edge, where the grass stops at a sheer drop of bare rock; a grassy headland juts out into the sea at the "
              "bottom middle. A road of dirt and gravel with cart ruts (the pale brown band) crosses the whole picture from the left edge to "
              "the right edge. Below the road, along the cliff side: an old wooden post-and-rail fence (the thin brown line) running from the "
              "left edge to the right edge; on the left, a stretch of it is broken (the gap in the line): snapped rails hanging over the drop. "
              "Above the road, left of centre: a small wayside shrine of stacked grey stones with a slate roof, a niche holding a small "
              "weathered statue, candle stubs and seashells left as offerings in front of it (the pale block). Four small wind-bent pines, all "
              "leaning the same way, seen from above (the dark green discs): three above the road, one on the headland. Grey boulders half "
              "sunk in the heather (the grey patches). Short wind-combed grass, heather and yellow gorse.",
}

L["route_col"] = {
    "sketch": ["########################",
               "##############oo########",
               "###ooo...#####oo#####ooo",
               "#oo...........oo......oo",
               "..............oo........",
               "....oo........oo........",
               "....oo........oo........",
               "........................",
               "........................",
               "..............oo........",
               ".........oo...oo....oo..",
               ".........oo...oo....oo..",
               "ooo...........oo.....ooo",
               "xxxxx......xxxxxxx..xxxx",
               "xxxxxxxxxxxxxxxxxxxxxxxx",
               "xxxxxxxxxxxxxxxxxxxxxxxx"],
    "pal": {".": (228, 232, 238), "#": (82, 80, 84), "o": (150, 150, 156), "x": (74, 88, 106)},
    "ops": [("r", (198, 198, 202), 0, 7, 24, 9), ("r", (172, 208, 228), 14, 1, 16, 13), ("r", (124, 116, 106), 13.5, 6.9, 16.5, 9.1),
            ("d", (112, 108, 104), 8.5, 5.5, .42)],
    # painted twice: the first came out drawn, with ink outlines, the rock wall and the precipice seen from the side
    "prompt": "A satellite photograph taken exactly from above, photorealistic, not a drawing, no outlines, of a road over a high mountain "
              "pass in winter, cold bright light, deep snow. Nothing is seen from the side: no rock face, no cliff face, no horizon. Along the "
              "top: a mass of dark grey rock seen from above (the dark blocks), a jumble of ledges and blocks with snow lying on them, fallen "
              "boulders at its foot (the grey patches). Along the bottom: the edge of a precipice: the snow ends at a ragged edge of bare "
              "rock, and beyond it (the blue-grey area) there is only the void, a deep valley very far below, blurred, drowned in grey mist. "
              "A track of trampled snow with hoof prints and sledge marks (the grey band) crosses the whole picture from the left edge to the "
              "right edge. A frozen mountain stream (the pale blue band), two squares wide, comes out of a cleft in the rock at the top, runs "
              "straight down across the picture and stops at the precipice; its ice is pale blue-green, cracked, dusted with snow. Where the "
              "track crosses it: a small bridge of rough stone seen from above, its deck as wide as the track, with a low parapet on each side "
              "(the grey-brown block). Above the track, on the left: a cairn of piled stones seen from above, with a wooden pole and faded rags "
              "of cloth tied to it (the small dark disc). Big snow-capped boulders on both sides of the track (the grey patches). Wind-carved "
              "snow drifts, a few tufts of yellow grass.",
}

L["route_foret"] = {
    "sketch": ["########################",
               "oooooooooooooooooooooooo",
               "..oo............o.......",
               "........................",
               "...............oo.......",
               "...............oo.......",
               "........................",
               "........................",
               "........................",
               "........................",
               "................oooooo..",
               "......oo........o....o..",
               "......oo........oooooo..",
               "..o.........o...........",
               "oooooooooooooooooooooooo",
               "########################"],
    "pal": {".": (88, 86, 58), "#": (20, 34, 22), "o": (44, 74, 40)},
    "ops": [("r", (118, 96, 66), 0, 6, 24, 9), ("d", (52, 46, 34), 18.5, 11.5, 2.4, 1.3),
            ("d", (70, 48, 32), 8, 2.2, 1.0), ("d", (70, 48, 32), 19, 2.2, 1.0), ("d", (70, 48, 32), 2, 11, 1.0),
            ("d", (70, 48, 32), 4.5, 4.5, .48), ("d", (70, 48, 32), 21.5, 5.5, .48), ("d", (70, 48, 32), 13.5, 12.5, .48), ("d", (70, 48, 32), 22.5, 13.3, .48),
            ("d", (70, 48, 32), 12.5, 3.5, .48),
            ("r", (104, 74, 46), 11.1, 4.9, 11.9, 10.3), ("d", (84, 58, 38), 11.5, 4.6, .72)],
    "prompt": "An old road through a deep ancient forest, in dim green daylight under the leaves. Along the top and the bottom edges (the "
              "black-green bands): the dense crowns of the forest seen from above, which nobody can cross, with thick undergrowth of ferns, "
              "brambles and hazel at their feet (the green bands and patches). Inside the picture the tree crowns are removed, as the roofs of "
              "a battle map: each great tree shows only its massive trunk and its spreading mossy roots seen from straight above (the brown "
              "discs: three huge old oaks, each two squares across, and five smaller trunks), with the dappled shadow of its leaves on the "
              "ground. A forest track of dark earth with deep cart ruts and puddles (the brown band) crosses the whole picture from the left "
              "edge to the right edge. A big dead tree has fallen right across the track from top to bottom (the long brown bar): a thick "
              "mossy trunk lying on the ground, its upturned root plate at its top end, broken branches around it. Lower right: a hollow, a "
              "sunken dell with steep earth banks all round (the dark oval), full of dead leaves, ferns on its rim. Ground of dead leaves, "
              "moss, mushrooms, patches of fern (green).",
}

L["route_campagne"] = {
    "sketch": ["..........~~~...........",
               "..........~~~######.....",
               "..........~~~#....#.....",
               "..........~~~#....#.....",
               "..........~~~#....#.....",
               "..........~~~###.##.....",
               "..........~~~...........",
               "........................",
               "........................",
               "oooo.oooo.~~~.ooooo..ooo",
               "........o.~~~...........",
               "........o.~~~...........",
               "........o.~~~...........",
               "........o.~~~...........",
               "........o.~~~...........",
               "........o.~~~..........."],
    "pal": {".": (106, 134, 70), "#": (70, 66, 62), "o": (38, 76, 40), "~": (62, 104, 122)},
    "ops": [("r", (196, 168, 88), 14, 10, 24, 16), ("r", (170, 150, 112), 0, 7, 24, 9),
            ("r", (166, 162, 152), 9.5, 6.85, 13.5, 9.15), ("r", (104, 100, 94), 9.5, 6.85, 13.5, 7.05), ("r", (104, 100, 94), 9.5, 8.95, 13.5, 9.15),
            ("r", (150, 120, 88), 14, 2, 18, 5), ("r", (150, 120, 88), 16, 5, 17, 6), ("r", (92, 64, 40), 12.05, 2.1, 12.95, 3.9),
            ("d", (178, 174, 166), 15, 3.1, .78), ("r", (216, 206, 178), 17.05, 2.1, 17.9, 2.9),
            ("d", (58, 112, 50), 2.5, 11.5, .9), ("d", (58, 112, 50), 5.5, 11.5, .9), ("d", (58, 112, 50), 2.5, 14.2, .9), ("d", (58, 112, 50), 5.5, 14.2, .9),
            ("d", (208, 178, 84), 18, 12, .95), ("d", (208, 178, 84), 21.2, 14.2, .95),
            ("d", (206, 204, 196), 7.5, 6.4, .28), ("d", (58, 104, 56), 8.6, 2.8, 1.1)],
    "prompt": "A country road in a peaceful farming valley on a sunny late summer afternoon. A river about three squares wide (the blue band) "
              "flows from the top edge to the bottom edge, clear green water, reeds on its banks. A dirt road with cart ruts (the pale brown "
              "band) crosses the whole picture from the left edge to the right edge and goes over the river on an old stone bridge with a "
              "low stone parapet on each side (the grey block with two darker lines). Top, on the right bank of the river: a small stone "
              "watermill (the dark walls), its roof removed so its floor is visible: a plank floor, a big round millstone, a few sacks of "
              "flour against a wall, one doorway in its bottom wall facing the road; on its left wall, in the river, a big wooden mill wheel "
              "seen from above (the brown block). Thick green hawthorn hedges (the dark green strips): one along the bottom side of the road, "
              "with gaps, and one running down along the left bank of the river. Bottom left, inside the hedges: an orchard of four apple "
              "trees heavy with red apples (the green discs), fallen apples in the grass. Bottom right: a field of golden wheat stubble (the "
              "yellow block) with two round haystacks (the yellow discs). Upper left: a meadow of grass and wild flowers, a big willow on the "
              "river bank, and a small old milestone at the roadside (the pale dot).",
}

L["route_cendres"] = {
    "sketch": ["###oo..........xx..o####",
               "##o............xx....o##",
               "#o......##.....xx.......",
               "........##.....xx.......",
               "....o..........x........",
               "...............x...oo...",
               "..............xx...oo...",
               "..............x.........",
               "..............x.........",
               "..............x.........",
               "...##.........x.........",
               "...##...o...............",
               "..................##....",
               "#o....oo..........##..o#",
               "##o...oo.............o##",
               "####o..............oo###"],
    "pal": {".": (104, 98, 94), "#": (32, 30, 32), "o": (62, 58, 58), "x": (240, 112, 24)},
    "ops": [("r", (130, 122, 114), 0, 6, 24, 9), ("r", (240, 112, 24), 14, 6, 16, 7), ("r", (240, 112, 24), 14, 7, 15, 9),
            ("r", (108, 74, 44), 10.3, 6.2, 12.9, 7.7), ("r", (150, 196, 206), 10.4, 7.9, 12.6, 8.8), ("r", (90, 62, 40), 9.2, 7.3, 10.0, 8.0),
            ("d", (14, 12, 12), 2.5, 5.5, .22), ("d", (14, 12, 12), 7.5, 5.5, .22), ("d", (14, 12, 12), 18.5, 9.5, .22), ("d", (14, 12, 12), 22.5, 5.5, .22),
            ("d", (14, 12, 12), 5.5, 9.5, .22), ("d", (14, 12, 12), 10.5, 9.5, .22)],
    "prompt": "A road across a volcanic waste under a sky of ash, dim red-grey daylight; every part of the map stays readable. The ground is "
              "grey volcanic ash and cinders with cracked crusts of black lava. A track of packed pale ash (the lighter band) crosses the "
              "whole picture from the left edge to the right edge, marked along its edges by six charred, blackened wooden posts (the small "
              "black dots), some of them leaning. A jagged crack in the ground (the orange line), glowing orange-red with lava deep inside, "
              "its lips of black scorched rock, runs from the top edge down across the track and ends a little below it; it is wide at the "
              "top and narrow where it cuts the track. On the track, just left of the crack: the wreck of a glass merchant's four-wheeled "
              "wagon (the brown block) tipped on its side, one wheel broken, its canvas cover torn and scorched, with wooden crates split "
              "open (the small brown block), and sparkling shards and broken panes of coloured glass, blue, green and amber, strewn on the "
              "ash beside it (the pale blue patch). Big blocks of black basalt and obsidian (the black blocks) and smaller dark rocks (the "
              "dark grey patches) on both sides of the track; heaps of black rock in the four corners. Thin wisps of smoke, stains of yellow "
              "sulphur.",
}

L["bivouac"] = {
    "sketch": ["########################",
               "#####oo######ooo########",
               "###oo..........ooo..####",
               "##o...................##",
               "##....................##",
               "#o....................##",
               "#o....................##",
               "#.....................##",
               "#o....................##",
               "##....................##",
               "##o..................o##",
               "###oo...............oo##",
               "#####ooo.....oooo#######",
               "........................",
               "........................",
               "########################"],
    "pal": {".": (70, 78, 52), "#": (14, 22, 16), "o": (34, 52, 32)},
    "ops": [("r", (104, 86, 62), 0, 13, 24, 15), ("r", (86, 80, 56), 8, 12, 13, 13),
            ("d", (66, 46, 30), 3.4, 3.0, .7), ("d", (66, 46, 30), 9.0, 1.8, .7), ("d", (66, 46, 30), 14.2, 1.9, .7), ("d", (66, 46, 30), 19.8, 2.9, .7),
            ("d", (66, 46, 30), 21.3, 5.4, .7), ("d", (66, 46, 30), 21.3, 8.6, .7), ("d", (66, 46, 30), 19.6, 11.4, .7), ("d", (66, 46, 30), 5.8, 12.0, .7),
            ("d", (66, 46, 30), 2.5, 10.3, .7), ("d", (66, 46, 30), 1.5, 6.6, .7),
            ("d", (120, 116, 108), 11.5, 6.5, .62), ("d", (255, 150, 40), 11.5, 6.5, .42), ("r", (96, 68, 42), 9.3, 5.6, 9.8, 7.5),
            ("r", (150, 70, 50), 13.15, 5.1, 13.85, 6.9), ("r", (150, 70, 50), 10.1, 8.15, 11.9, 8.85), ("r", (150, 70, 50), 9.1, 3.15, 10.9, 3.85),
            ("r", (206, 196, 166), 5.05, 3.05, 6.95, 4.95), ("r", (206, 196, 166), 16.05, 3.05, 17.95, 4.95),
            ("r", (100, 70, 44), 16.1, 9.1, 17.9, 10.9), ("r", (196, 186, 160), 16.3, 9.3, 17.4, 10.7),
            ("r", (150, 130, 96), 21.22, 5.4, 21.38, 8.6), ("r", (112, 72, 40), 20.1, 6.6, 20.8, 7.3), ("d", (196, 170, 90), 20.4, 8.0, .35),
            ("r", (110, 80, 50), 7.2, 7.2, 7.9, 7.9)],
    "prompt": "A satellite photograph taken exactly from above, at night, of a travellers' bivouac in a small forest clearing beside a road, lit "
              "by its campfire: warm orange light around the fire, pale moonlight elsewhere; dim, but every part of the map stays readable. No "
              "sky, no moon, no horizon, nothing seen from the side. All round the clearing (the black-green blocks): the dense crowns of the "
              "forest seen from above, which nobody can cross, with brush and ferns at their feet (the dark green patches). At the clearing's "
              "edge: a ring of ten big old trees of which only the thick trunks and the roots are seen from above, their crowns removed (the "
              "dark brown discs). Along the bottom: a dirt road with cart ruts (the brown band) crossing the picture from the left edge to the "
              "right edge, and a gap in the trees between the road and the clearing. Ground of short trampled grass and dead leaves. In the "
              "middle: a campfire burning in a ring of stones (the orange disc), a small iron cooking pot beside it, a log to sit on at its "
              "left (the brown bar). Around the fire: three bedrolls, blankets laid flat on the ground, empty (the three red-brown blocks). "
              "Upper left and upper right: two small ridge tents of pale canvas seen from above, each two squares wide (the two pale blocks). "
              "Lower right: a two-wheeled cart, its shafts resting on the ground, loaded with sacks under a pale tarpaulin (the brown block "
              "with a pale top). On the right: a picket rope stretched between two of the big trees (the thin pale line), and beside it a "
              "saddle, a wooden bucket and a pile of hay on trampled ground. A small stack of firewood left of the fire (the small brown "
              "block).",
}


# ================= corrected by looking at the paint =================
# In the scenery, what one stands on ("o") comes first: the board names a square by the first item that covers it.
L["route_falaise"].update(sombre=False, arrivee="route de l'ouest", vide_m=25,
    grid=[".o.....oo........ooooo..",
          "o..........#....#..oooo.",
          "...#......o.............",
          ".......##...oo..........",
          "oo.o.o.##...oo.....#....",
          "o.......................",
          "........................",
          "........................",
          "........................",
          "o..............oo.oo..oo",
          "ooo.xxoooooooooooooooooo",
          "..xxxxx....#...xxxxxxxxx",
          "xxxxxxxxxx...xxxxxxxxxxx",
          "xxxxxxxxxxx..xxxxxxxxxxx",
          "xxxxxxxxxxxxxxxxxxxxxxxx",
          "xxxxxxxxxxxxxxxxxxxxxxxx"],
    zones={"route de l'ouest": [1, 7], "route de l'est": [22, 7], "milieu de la route": [11, 7], "devant l'oratoire": [8, 5], "cabane en ruine": [13, 5],
           "barrière rompue": [3, 9], "promontoire": [10, 12], "lande du nord": [14, 1]},
    description="La route de la falaise, vue de haut, un après-midi gris de grand vent : une route de terre et de gravier, creusée d'ornières, traverse toute "
                "l'image d'ouest en est sur le haut de la falaise ; au sud, la mer, loin en bas, et son écume sur des rochers noirs ; le long du bord, une "
                "vieille barrière de bois, rompue à l'ouest, ses lisses pendues au-dessus du vide ; au sud, au milieu, un promontoire d'herbe rase qui avance "
                "dans la mer, un petit pin dessus ; au nord de la route, à l'ouest du milieu, un oratoire de pierres grises au toit d'ardoise, sa niche "
                "tournée vers la route, une petite statue usée, des bouts de chandelle et des coquillages ; à l'est de l'oratoire, la ruine d'une cabane de "
                "pierre, sans toit, des murs à hauteur de taille ; quatre pins courbés par le vent, des blocs gris, de la bruyère et des ajoncs jaunes.",
    decor=[
        ("barrière de bois du bord de la falaise", [[0, 10, 2, 10], [6, 10, 23, 10]], "on l'enjambe : terrain difficile ; elle ne cache rien ; à l'ouest, ses lisses rompues pendent sur le vide"),
        ("ruine d'une cabane de pierre", [[12, 3, 13, 4]], "sans toit, des murs à hauteur de taille : on les enjambe, on s'y abrite du vent et des flèches"),
        ("blocs gris dans la bruyère", [[1, 0, 1, 0], [0, 1, 0, 1], [8, 0, 8, 0], [18, 0, 19, 0], [19, 1, 20, 1], [5, 4, 5, 4]], "on y grimpe ; abri"),
        ("ajoncs et bruyère", [[7, 0, 7, 0], [17, 0, 17, 0], [20, 0, 21, 0], [21, 1, 22, 1], [0, 4, 1, 4], [3, 4, 3, 4], [0, 5, 0, 5], [0, 9, 0, 9], [15, 9, 16, 9], [18, 9, 19, 9], [22, 9, 23, 9]],
         "terrain difficile qui pique ; on s'y cache"),
        ("pins courbés par le vent", [[3, 2, 3, 2], [11, 1, 11, 1], [10, 2, 10, 2], [16, 1, 16, 1], [19, 4, 19, 4], [11, 11, 11, 11]], "petits et touffus : on se cache derrière"),
        ("oratoire des marins", [[7, 3, 8, 4]], "de pierres grises, un toit d'ardoise ; sa niche regarde la route"),
        ("bord rompu de la falaise", [[3, 10, 5, 10]], "là où la barrière a cédé : le vide est à un pas"),
        ("promontoire, un seul", [[7, 11, 14, 11], [10, 12, 12, 12], [11, 13, 12, 13]], "de l'herbe rase, le vide de trois côtés ; on n'y va qu'en enjambant la barrière"),
        ("falaise et mer", [[2, 11, 6, 11], [15, 11, 23, 11], [0, 12, 9, 12], [13, 12, 23, 12], [0, 13, 10, 13], [13, 13, 23, 13], [0, 14, 23, 15]], "vingt-cinq mètres de chute sur les rochers et l'écume"),
        ("route de la falaise", [[0, 6, 23, 8]], "de la terre et du gravier, des ornières"),
    ])

L["route_col"].update(sombre=False, arrivee="piste de l'ouest", vide_m=60,
    grid=["##############oo########",
          "##############oo########",
          "######...#####oo########",
          ".o.o.o........oo....oooo",
          ".o............oo....ooo.",
          "...ooo..o.....oo....o...",
          "....oo........oo...oo...",
          "........................",
          "........................",
          ".......o......oo........",
          "......o..oo...oo....oo..",
          "......o..oo...oo....ooo.",
          "ooo...........oo......ox",
          "xxxxx....o.oxxxxxoooxxxx",
          "xxxxxxxxxxxxxxxxxxxxxxxx",
          "xxxxxxxxxxxxxxxxxxxxxxxx"],
    zones={"piste de l'ouest": [1, 7], "piste de l'est": [22, 8], "pont du torrent": [14, 7], "cairn": [8, 6], "torrent gelé, en amont": [14, 4],
           "torrent gelé, en aval": [15, 10], "bord du précipice": [7, 13], "pied de la paroi": [7, 2], "blocs de l'est": [19, 4]},
    description="La route du col, vue de haut, en plein hiver, dans une lumière froide et vive : une piste de neige tassée, pleine de traces de sabots et de "
                "traîneaux, traverse toute l'image d'ouest en est ; au nord, la paroi de roche sombre, de la neige sur ses corniches ; au sud, le bord du "
                "précipice, et au-delà rien que le vide et la brume de la vallée ; un torrent gelé, large de deux pas, sort d'une faille de la paroi, coupe "
                "l'image du nord au sud et finit en cascade de glace au bord du vide ; la piste le passe sur un petit pont de pierre à parapets bas ; au "
                "nord de la piste, à l'ouest, un cairn de pierres plates, sa perche et ses chiffons délavés ; de gros blocs coiffés de neige des deux côtés "
                "de la piste, des congères, quelques touffes d'herbe jaune.",
    decor=[
        ("torrent gelé, un seul, que le pont enjambe", [[14, 0, 15, 6], [14, 9, 15, 12]], "de la glace vive sous un peu de neige : terrain difficile ; qui y court : Acrobaties difficulté 10, sinon À terre ; elle porte un homme, pas un chariot"),
        ("cairn du col", [[8, 5, 8, 5]], "un tas de pierres plates haut comme un homme, une perche, des chiffons"),
        ("gros blocs coiffés de neige", [[1, 3, 1, 4], [3, 3, 3, 3], [5, 3, 5, 3], [20, 3, 23, 3], [20, 4, 22, 4], [3, 5, 5, 5], [4, 6, 5, 6], [20, 5, 20, 6], [19, 6, 19, 6], [7, 9, 7, 9],
                                         [6, 10, 6, 11], [9, 10, 10, 11], [20, 10, 21, 11], [22, 11, 22, 11]], "on y grimpe : terrain difficile ; on s'abrite derrière"),
        ("rebord du précipice", [[0, 12, 2, 12], [22, 12, 22, 12], [9, 13, 9, 13], [11, 13, 11, 13], [17, 13, 19, 13]], "de la roche nue et verglacée au ras du vide : terrain difficile"),
        ("paroi de roche", [[0, 0, 13, 1], [16, 0, 23, 1], [0, 2, 5, 2], [9, 2, 13, 2], [16, 2, 23, 2]], "on ne passe pas ; de la neige sur les corniches"),
        ("précipice", [[0, 13, 4, 13], [12, 13, 16, 13], [20, 13, 23, 13], [23, 12, 23, 12], [0, 14, 23, 15]], "soixante mètres de vide, la vallée dans la brume"),
        ("pont de pierre du torrent", [[12, 7, 17, 8]], "un petit pont en dos d'âne, large comme la piste, un parapet bas de chaque côté"),
        ("piste du col", [[0, 7, 23, 8]], "de la neige tassée, des traces de sabots et de traîneaux"),
    ])

L["route_foret"].update(sombre=False, arrivee="route de l'ouest",
    grid=["########################",
          "ooooooo#ooooooooooo##ooo",
          "ooooooo##.ooooooooo##ooo",
          "#..##.o##o..ooo..o##ooo#",
          "##o.#o.oo.o##o.ooooo.o##",
          "oo....o....oo..oo....o#o",
          "...........o............",
          "...........o............",
          "...........o............",
          "o...o......o.oo.o....ooo",
          "##o.o.....oo.o.ooooooooo",
          "##o...oo..o....o.....o.o",
          "......oo..o..o..oo..ooo#",
          "..ooooooooooooooo...oooo",
          "oooooooooooooooooooooooo",
          "########################"],
    zones={"route de l'ouest": [1, 7], "route de l'est": [22, 7], "devant l'arbre couché": [9, 7], "derrière l'arbre couché": [13, 7], "souche arrachée": [11, 3],
           "creux": [18, 11], "bord du creux": [18, 10], "chêne de l'ouest": [5, 3], "chêne de l'est": [16, 3], "fougères du sud": [7, 12]},
    description="La route de la forêt, vue de haut, dans le jour vert et bas d'une vieille futaie : une route de terre noire aux ornières profondes, pleines "
                "de flaques, traverse toute l'image d'ouest en est ; un grand arbre mort est tombé en travers, du nord au sud, son tronc moussu sur la "
                "route, sa souche arrachée dressée au nord ; de grands chênes aux racines moussues, larges de trois pas, de chaque côté de la route ; au "
                "sud-est, un creux, une cuvette aux bords raides pleine de feuilles mortes ; des fougères, des souches couvertes de champignons, des "
                "feuilles mortes ; au nord et au sud, le sous-bois s'épaissit jusqu'à ne plus laisser passer personne.",
    decor=[
        ("grand arbre couché en travers de la route, un seul tronc", [[11, 5, 11, 9], [12, 5, 12, 5], [10, 10, 11, 10], [10, 11, 10, 13]],
         "un tronc moussu épais comme un homme : on l'escalade (terrain difficile), on s'abrite derrière ; un chariot ne passe pas"),
        ("bords du creux, tout autour sauf au sud", [[15, 10, 21, 10], [15, 11, 15, 11], [21, 11, 21, 11], [16, 12, 17, 12], [20, 12, 21, 12]], "un talus de terre raide sous les fougères : terrain difficile ; d'en haut, on voit tout le creux"),
        ("racines des grands chênes", [[6, 3, 6, 3], [9, 3, 9, 3], [7, 4, 8, 4], [17, 3, 17, 3], [20, 3, 20, 3], [18, 4, 19, 4], [2, 4, 2, 4], [0, 5, 1, 5], [5, 4, 5, 4], [21, 4, 21, 5],
                                       [23, 5, 23, 5], [2, 10, 2, 11], [22, 12, 22, 12], [10, 4, 10, 4], [13, 4, 13, 4]], "moussues, hautes jusqu'au genou : terrain difficile"),
        ("souches moussues aux champignons", [[4, 9, 4, 10], [13, 12, 13, 12], [6, 5, 6, 5]], ""),
        ("fougères et sous-bois", [[0, 1, 6, 1], [8, 1, 18, 1], [21, 1, 23, 1], [0, 2, 6, 2], [10, 2, 18, 2], [21, 2, 23, 2], [12, 3, 14, 3], [21, 3, 22, 3], [15, 4, 17, 4], [15, 5, 16, 5],
                                   [0, 9, 0, 9], [13, 9, 14, 9], [16, 9, 16, 9], [21, 9, 23, 9], [13, 10, 13, 10], [22, 10, 23, 10], [23, 11, 23, 11], [6, 11, 7, 12], [2, 13, 16, 13],
                                   [20, 13, 23, 13], [0, 14, 23, 14]], "terrain difficile ; on s'y cache"),
        ("souche arrachée de l'arbre couché", [[11, 4, 12, 4]], "une galette de racines et de terre haute de deux mètres : on ne voit pas au travers"),
        ("grands chênes", [[7, 1, 7, 3], [8, 2, 8, 3], [19, 1, 20, 2], [19, 3, 19, 3], [18, 3, 18, 3], [0, 3, 0, 4], [1, 4, 1, 4], [3, 3, 4, 3], [4, 4, 4, 4], [23, 3, 23, 4], [22, 4, 22, 5],
                           [0, 10, 1, 11], [23, 12, 23, 12]], "des troncs larges de trois pas : on ne voit pas au travers, on se cache derrière"),
        ("creux, un seul", [[16, 11, 20, 11], [18, 12, 19, 12]], "une cuvette pleine de feuilles mortes, un bon mètre plus bas que la route : qui s'y couche est caché ; on y descend sans peine par le sud"),
        ("mur de la forêt", [[0, 0, 23, 0], [0, 15, 23, 15]], "trop serré pour passer"),
        ("route forestière", [[0, 6, 23, 8]], "de la terre noire, des ornières profondes, des flaques"),
    ])

L["route_campagne"].update(sombre=False, arrivee="route de l'ouest",
    grid=["..........o~~o..........",
          "........#.o~~######.....",
          "........oo~~o#oo.o#.....",
          "........oo~~o#oo.o#.....",
          "........ooo~o#o...#.....",
          "........oo~~~###.##.....",
          ".........o~~~...........",
          "........................",
          "........................",
          "oooo.ooo.o~~~oooooo..ooo",
          "........oo~~~o..........",
          "..#..#..oo~~oo...oo.....",
          "........oo~~oo...oo.....",
          "........oo~~oo......oo..",
          "..#..#..oo~~oo......oo..",
          "........oo~~oo.........."],
    zones={"route de l'ouest": [1, 7], "route de l'est": [22, 7], "pont": [11, 7], "devant le moulin": [16, 6], "moulin": [16, 3], "verger": [3, 12],
           "champ aux meules": [16, 12], "pré du saule": [5, 3], "borne": [7, 5]},
    description="La route du Val, vue de haut, par un bel après-midi de fin d'été : une route de terre aux ornières traverse toute l'image d'ouest en est et "
                "passe la rivière sur un vieux pont de pierre à parapets bas ; la rivière, claire et verte, large de trois pas, coule du nord au sud entre "
                "des roseaux ; au nord, sur la rive est, un petit moulin à eau de pierre, sans toit sur l'image, son plancher, sa grosse meule, des sacs de "
                "farine, sa porte au sud, et sa grande roue de bois dans la rivière ; au sud de la route, des haies d'aubépine épaisses, percées de deux "
                "passages ; au sud-ouest, un verger de quatre pommiers chargés de pommes rouges ; au sud-est, un champ de chaume doré et deux meules de "
                "foin ; au nord-ouest, un pré en fleurs, un grand saule sur la berge et une vieille borne au bord de la route.",
    decor=[
        ("meule du moulin", [[14, 2, 15, 3]], "une grosse meule de pierre couchée : on monte dessus"),
        ("sacs de farine du moulin", [[17, 2, 17, 3], [14, 4, 14, 4]], "en tas : on monte dessus, on s'abrite derrière"),
        ("roue du moulin", [[12, 2, 12, 4]], "une grande roue de bois qui tourne dans le courant : on s'y accroche à ses risques"),
        ("meules de foin, deux", [[17, 11, 18, 12], [20, 13, 21, 14]], "on y grimpe, on s'y cache ; ça brûle"),
        ("ailes du pont", [[9, 6, 9, 6], [9, 9, 9, 9], [13, 9, 13, 9]], "les murets de pierre où finissent les parapets : on les enjambe"),
        ("haies d'aubépine", [[0, 9, 3, 9], [5, 9, 7, 9], [14, 9, 18, 9], [21, 9, 23, 9], [8, 10, 9, 15]], "épaisses, hautes comme un homme : on s'y fraie un passage en s'écorchant (terrain difficile), on s'y cache"),
        ("roseaux et buissons des berges", [[10, 0, 10, 1], [13, 0, 13, 0], [8, 2, 9, 5], [10, 4, 10, 4], [13, 10, 13, 10], [12, 11, 13, 15]], "terrain difficile ; on s'y cache"),
        ("pommiers du verger", [[2, 11, 2, 11], [5, 11, 5, 11], [2, 14, 2, 14], [5, 14, 5, 14]], "bas, chargés de pommes rouges ; un tronc cache un homme"),
        ("saule de la berge", [[8, 1, 8, 1]], "ses branches tombent jusqu'à terre : qui se tient dessous est à l'ombre, à demi caché"),
        ("moulin à eau", [[13, 1, 18, 5]], "de pierre, sans toit sur l'image ; un plancher, la meule, des sacs ; une seule porte, au sud"),
        ("pont de pierre", [[9, 7, 13, 8]], "deux cases de large, un parapet bas de chaque côté : qui passe par-dessus tombe dans la rivière"),
        ("la rivière, une seule, du nord au sud", [[11, 0, 12, 1], [10, 2, 11, 3], [11, 4, 11, 4], [10, 5, 12, 6], [10, 9, 12, 10], [10, 11, 11, 15]], "claire, trois mètres de fond, un courant tranquille : on la passe à la nage"),
        ("verger", [[0, 10, 7, 15]], "des pommes tombées dans l'herbe"),
        ("champ de chaume", [[14, 10, 23, 15]], ""),
        ("pré du saule", [[0, 0, 7, 6]], "de l'herbe haute et des fleurs"),
        ("route du Val", [[0, 7, 23, 8]], "de la terre, des ornières"),
    ])

L["route_cendres"].update(sombre=False, arrivee="piste de l'ouest", vide_m=6,
    grid=["###o............xx..o###",
          "#ooo...........ox...oo##",
          "#ooo..o.##.....ox....oo#",
          "oo......##.....ox......o",
          "....o..........xx.......",
          "...............x...oo...",
          "..........ooo..x........",
          "........ooooo.xx........",
          ".........oooo.x.........",
          "...........oo.x.........",
          ".o.##........xx......o..",
          "...##...o...xx..........",
          "............x.....##....",
          "#oo...##.o..o.....##.o##",
          "##oooo##...oo......oo###",
          "###oo......o.......oo###"],
    zones={"piste de l'ouest": [1, 7], "piste de l'est": [22, 7], "devant le chariot": [8, 6], "entre le chariot et la fissure": [13, 7], "est de la fissure": [16, 7],
           "passage du sud": [12, 14], "blocs du nord": [10, 3], "bloc du sud-ouest": [5, 10]},
    description="La piste des cendres, vue de haut, sous un ciel de cendre, dans un jour rouge et gris : une piste de cendre pâle et tassée traverse toute "
                "l'image d'ouest en est, balisée de poteaux calcinés, noirs et penchés ; une fissure rougeoyante de lave, aux lèvres de roche brûlée, "
                "coupe toute l'image du nord au sud en passant par la piste, large au nord, étroite au sud où on l'enjambe ; sur la piste, juste à l'ouest "
                "de la fissure, le chariot d'un marchand de verre couché sur le flanc, une roue brisée, sa bâche brûlée, des caisses éventrées, et des "
                "tessons de verre bleu, vert et ambre répandus sur la cendre ; de gros blocs de basalte noir et des rochers plus petits des deux côtés de "
                "la piste, des tas de roche noire aux quatre coins ; des fumerolles, des taches de soufre jaune.",
    decor=[
        ("chariot du verrier", [[10, 6, 12, 7]], "couché sur le flanc, une roue brisée, sa bâche brûlée : on y grimpe, on s'abrite derrière"),
        ("caisses de verrerie", [[8, 7, 9, 7], [9, 8, 9, 8]], "éventrées, de la paille et du verre ; abri bas"),
        ("tessons de verre, une seule nappe au sud du chariot", [[10, 8, 12, 8], [11, 9, 12, 9]], "du verre bleu, vert et ambre sur la cendre : terrain difficile ; qui y tombe se coupe"),
        ("passage étroit de la fissure, un seul, au sud", [[12, 13, 12, 14], [11, 14, 11, 15]], "là, elle n'a plus qu'un pas de large et la lave est loin : on l'enjambe (terrain difficile)"),
        ("lèvres de roche brûlée", [[15, 1, 15, 3]], "terrain difficile ; la chaleur de la fissure y cuit le visage"),
        ("rochers noirs", [[3, 0, 3, 0], [1, 1, 3, 2], [0, 3, 1, 3], [6, 2, 6, 2], [4, 4, 4, 4], [20, 0, 20, 1], [21, 1, 21, 2], [22, 2, 22, 2], [23, 3, 23, 3], [19, 5, 20, 5], [1, 10, 1, 10],
                           [21, 10, 21, 10], [8, 11, 8, 11], [1, 13, 2, 13], [2, 14, 5, 14], [3, 15, 4, 15], [9, 13, 9, 13], [21, 13, 21, 13], [19, 14, 20, 15]], "on y grimpe : terrain difficile ; abri"),
        ("blocs de basalte", [[0, 0, 2, 0], [0, 1, 0, 2], [21, 0, 23, 0], [22, 1, 23, 1], [23, 2, 23, 2], [8, 2, 9, 3], [3, 10, 4, 11], [18, 12, 19, 13], [6, 13, 7, 14], [0, 13, 0, 13],
                              [0, 14, 1, 14], [0, 15, 2, 15], [22, 13, 23, 13], [21, 14, 23, 15]], "hauts de deux mètres : on ne voit pas au travers, on se cache derrière"),
        ("fissure de lave, une seule, du nord au sud", [[16, 0, 17, 0], [16, 1, 16, 4], [15, 4, 15, 7], [14, 7, 14, 10], [13, 10, 13, 11], [12, 11, 12, 12]],
         "large d'un à deux pas, la lave rougeoie six mètres plus bas : on la saute ; qui y tombe se rattrape à une corniche brûlante ou brûle, au MJ de doser selon le niveau"),
        ("poteaux calcinés", [[2, 5, 2, 5], [7, 5, 7, 5], [12, 5, 12, 5], [17, 5, 17, 5], [22, 5, 22, 5], [0, 9, 0, 9], [5, 9, 5, 9], [10, 9, 10, 9], [18, 9, 18, 9], [23, 9, 23, 9]],
         "les balises de la piste, noires, penchées ou couchées"),
        ("piste de cendre", [[0, 6, 23, 8]], "de la cendre pâle et tassée"),
    ])

L["bivouac"].update(sombre=True, arrivee="près du feu",
    grid=["########################",
          "##########.oo###########",
          "####o...#o...o#o...#####",
          "####o.o.........oo.#o###",
          "#oo..ooo.......ooo..o###",
          "#oo...oo........o...o###",
          "###o.....o.o........o###",
          "##o....o.o..........o.##",
          "##o...............ooo###",
          "##oo............ooooo###",
          "###o............oooo####",
          "##ooo##o..........o#####",
          "##ooo#o..........ooooooo",
          "........................",
          "........................",
          "####oooooooooooooo######"],
    zones={"près du feu": [11, 9], "feu de camp": [12, 6], "tente de l'ouest": [6, 4], "tente de l'est": [16, 4], "charrette": [15, 10], "piquet des chevaux": [19, 6],
           "route, à l'ouest": [1, 13], "route, à l'est": [22, 13], "sortie sur la route": [12, 12], "lisière du nord": [10, 2]},
    description="Un bivouac au bord de la route, vu de haut, la nuit, à la lueur de son feu : une petite clairière dans la forêt, fermée tout autour par de "
                "gros arbres dont on voit les troncs et les racines, et par le noir des feuillages ; au sud, la route de terre passe d'ouest en est, et la "
                "clairière s'ouvre sur elle ; au milieu, un feu de camp dans son cercle de pierres, une marmite, un tronc pour s'asseoir, un tas de bois ; "
                "autour du feu, cinq couchages vides ; au nord-ouest et au nord-est, deux petites tentes de toile claire ; au sud-est, une charrette à deux "
                "roues, ses brancards à terre, des sacs sous une bâche ; à l'est, une corde tendue entre deux arbres pour attacher les bêtes, une selle, un "
                "seau et un tas de foin ; de l'herbe rase, des feuilles mortes, des fougères à la lisière.",
    decor=[
        ("feu de camp", [[11, 6, 11, 6]], "dans son cercle de pierres, une marmite à côté ; il éclaire le milieu de la clairière"),
        ("tronc pour s'asseoir", [[9, 6, 9, 7]], "couché près du feu ; abri bas"),
        ("tas de bois", [[7, 7, 7, 7]], ""),
        ("tentes de toile, deux : une au nord-ouest, une au nord-est", [[6, 3, 6, 3], [5, 4, 7, 4], [6, 5, 7, 5], [16, 3, 17, 3], [15, 4, 17, 4], [16, 5, 16, 5]], "deux petites tentes : on s'y glisse (terrain difficile) ; qui est dedans est caché, et ne voit rien dehors"),
        ("charrette", [[16, 9, 17, 10]], "à deux roues, les brancards à terre, des sacs sous une bâche : on y grimpe, on s'abrite derrière"),
        ("piquet des bêtes : tas de foin, selle et seau", [[18, 8, 19, 9], [20, 6, 20, 7]],
         "une corde tendue entre deux arbres ; un cheval ou une mule y est à l'attache si la scène en veut : c'est un pion à poser, il n'est pas peint"),
        ("racines et fougères de la lisière", [[11, 1, 12, 1], [4, 2, 4, 3], [9, 2, 9, 2], [13, 2, 13, 2], [15, 2, 15, 2], [20, 3, 20, 5], [1, 4, 2, 5], [3, 6, 3, 6], [2, 7, 2, 9], [3, 9, 3, 10],
                                               [20, 8, 20, 9], [18, 10, 19, 10], [2, 11, 4, 12], [7, 11, 7, 11], [18, 11, 18, 11], [6, 12, 6, 12], [17, 12, 23, 12]], "terrain difficile ; on s'y cache"),
        ("talus du sud de la route", [[4, 15, 17, 15]], "des buissons bas : terrain difficile ; on s'y cache"),
        ("forêt et gros troncs de la lisière", [[0, 0, 23, 0], [0, 1, 9, 1], [13, 1, 23, 1], [0, 2, 3, 3], [8, 2, 8, 2], [14, 2, 14, 2], [19, 2, 23, 2], [19, 3, 19, 3], [21, 3, 23, 6], [0, 4, 0, 5],
                                                [0, 6, 2, 6], [0, 7, 1, 10], [2, 10, 2, 10], [22, 7, 23, 7], [21, 8, 23, 9], [20, 10, 23, 10], [0, 11, 1, 12], [5, 11, 6, 11], [5, 12, 5, 12],
                                                [19, 11, 23, 11], [0, 15, 3, 15], [18, 15, 23, 15]], "on ne passe pas, on ne voit pas au travers ; on se cache derrière les troncs"),
        ("couchages, cinq", [[9, 3, 10, 3], [13, 5, 13, 6], [10, 8, 11, 8], [5, 8, 6, 9], [7, 9, 8, 10]], "cinq couvertures autour du feu"),
        ("route", [[0, 13, 23, 14]], "de la terre, des ornières"),
    ])


import build_map_objects  # noqa: E402          the things of every map are listed there; importing it writes nothing

THINGS = {place: build_map_objects.OBJECTS[place] for place in L}
vr.L, vr.OUT = L, OUT          # the Val-Royal builder's sketch() and keep() work on this file's maps


def paint(place: str) -> str:
    import repaint_rues          # its fal call and data: URIs
    prompt = vr.HEAD + L[place]["prompt"] + vr.TAIL
    body = {"prompt": prompt, "image_urls": [repaint_rues.uri(vr.sketch(place))], "num_images": 1, "aspect_ratio": "3:2", "output_format": "jpeg", "resolution": "2K"}
    try:
        got = repaint_rues.call(vr.MODEL, body)
    except Exception as e:          # one map failing does not stop the others
        return f"{place}: FAILED {type(e).__name__} {e}"
    got.resize((COLS * C, ROWS * C), Image.LANCZOS).save(OUT / f"{place}.jpg", quality=93)
    (OUT / f"{place}.prompt.txt").write_text(f"{vr.MODEL} over the sketch of tools/build_road_maps.py\n{prompt}\n", encoding="utf-8")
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
    assert len(board.tokens) == 5 and not caught and all(g[t["y"]][t["x"]] == "." for t in board.tokens.values()), (place, "the party's arrival", caught)
    return data


def build(place: str) -> None:
    if "grid" not in L[place]:
        print(f"{place}: no grid yet (only its sketch)")
        return
    data = whole(place)
    path = ROOT / "data" / "maps" / f"{place}.json"
    tmp = OUT / f"{place}.json.tmp"          # written in runtime/routes, then moved in one step: nobody reads half a file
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
            vr.sketch(p).save(OUT / f"sketch_{p}.png")
            print(OUT / f"sketch_{p}.png")
    elif cmd == "paint":
        with ThreadPoolExecutor(6) as pool:
            for line in pool.map(paint, names):
                print(line, flush=True)
    elif cmd == "keep":
        for p in names:
            vr.keep(p)
    else:
        for p in names:
            build(p)
