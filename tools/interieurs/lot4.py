"""Lot 4a of the interiors (docs/plan_interieurs.html, group C2, « passe-partout »): four generic interiors, each one sketch and one
grid painted in several dresses ("styles"), for the doors no text names. Their doors out lead back where the party came in ("@retour").
  auberge_de_hameau    a village or roadside inn: common room, kitchen, two small bedrooms (coast / mountain / Val)
  chambres_d_auberge   an inn's upper floor: corridor, five bedrooms, the stair down (Val timber / coast stone); the stairs of the
                       Fanal, the Golden Griffon and the Eel lead up to it
  echoppe              a shop: counter, shelves, store room (coast / Clavière brick / Val half-timber)
  cave_et_cellier      the cellar under a house or an inn (stone vault / brick and earth); the Fanal's trapdoor leads down to it"""
from build_contract_maps import thing, runs  # noqa: F401

L, THINGS, DOORS, EN = {}, {}, [], {}

WOOD, DARK, STRAW, LINEN, FIRE, TILE = (104, 68, 40), (70, 46, 30), (200, 170, 90), (214, 206, 190), (232, 130, 40), (170, 110, 84)

# ================= the sketches =================
L["auberge_de_hameau"] = {
    "sketch": ["########################",
               "#..............#.......#",
               "#..............#.......#",
               "#......................#",
               "#..............#.......#",
               "#..............#########",
               "#..............#.......#",
               "#......................#",
               "#..............#.......#",
               "#..............#########",
               "#..............#.......#",
               "#......................#",
               "#..............#.......#",
               "######..################",
               "........................",
               "........................"],
    "pal": {"#": (58, 52, 48), ".": (150, 108, 70)},
    "ops": [("r", (128, 120, 110), 0, 14, 24, 16),
            ("r", (120, 116, 110), 1, 5, 2, 8.4), ("r", FIRE, 1, 5.8, 1.8, 7.6),
            ("r", DARK, 9, 1, 14.4, 1.7), ("r", WOOD, 9, 3.3, 14.4, 4.1), ("r", WOOD, 9, 1.7, 9.8, 4.1),
            ("d", WOOD, 4, 3, .8), ("d", WOOD, 4, 10.5, .8), ("d", WOOD, 12, 10.5, .8),
            ("r", WOOD, 6, 7.3, 11, 8.1),
            ("r", TILE, 16, 1, 23, 5), ("r", FIRE, 20.4, 1, 22.9, 1.8), ("r", WOOD, 17.6, 2.9, 20.4, 3.7), ("d", DARK, 17, 1.6, .45),
            ("r", LINEN, 16.2, 6.1, 17.5, 8), ("r", LINEN, 21.5, 6.1, 22.8, 8), ("r", DARK, 19.2, 6.1, 20, 6.8),
            ("r", LINEN, 21.5, 10.1, 22.8, 12), ("r", STRAW, 16.2, 11, 18, 12.8), ("r", DARK, 19.2, 10.1, 20, 10.8)],
    "prompt": "The ground floor of a small village inn, with the roof removed. Along the bottom edge of the picture, outside: a strip of "
              "ground in front of the inn (the grey band); the inn's front doorway is in the bottom wall, left of the middle. The big room on "
              "the left: the common room, a plank floor; a stone fireplace with a fire in the middle of its left wall (orange block in a "
              "grey block); a short bar counter in its top right corner, in an L (brown blocks), with a shelf of small kegs and mugs against "
              "the top wall behind it (dark block); three round wooden tables with stools (brown discs) and one long table with two benches "
              "in the middle. On the right, three small rooms one above the other, each with one doorway in its left wall opening on the "
              "common room. Top right room: the kitchen, a tile floor, a cooking hearth with a fire in its top right corner, a work table, "
              "a barrel. Middle right room: a small bedroom with two narrow wooden beds against its top wall, one at each end, with "
              "blankets (the pale blocks), a small chest between them. Bottom right room: a smaller bedroom with one wooden bed against its "
              "right wall and a straw pallet on the floor on the left (the yellow block), a stool.",
    "styles": {"": "A fishing hamlet inn on a rocky coast, on a grey windy afternoon: walls of grey granite rubble, a floor of worn dark "
                   "planks, slate flagstones in the kitchen, fishing nets, cork floats and coils of rope hung on the walls, a ship's lantern, "
                   "salted fish hanging in the kitchen; outside, wet grey cobbles and sand.",
               "b": "A mountain inn on a pass road, on a cold winter afternoon: thick walls of grey stone with larch log partitions, a floor of "
                    "pale larch planks, sheepskins and fur rugs on the benches and the beds, antlers on the walls, snowshoes by the door; "
                    "outside, deep fresh snow with a trodden path to the doorway and snow blown just inside the door.",
               "c": "A roadside inn in a green river valley, on a warm afternoon: whitewashed half-timbered walls with dark oak beams, a floor "
                    "of honey-coloured planks, garlands of dried hops hung from the beams over the bar, red and white checked cloths, copper "
                    "pans in the kitchen; outside, a dry earth road with tufts of grass and a few flowers."},
}

L["chambres_d_auberge"] = {
    "sketch": ["########################",
               "#.......#.......#......#",
               "#.......#.......#......#",
               "#.......#.......#......#",
               "#.......#.......#......#",
               "#.......#.......#......#",
               "####.#######.#######.###",
               "#......................#",
               "#......................#",
               "####.#######.#####...###",
               "#.......#.......#......#",
               "#.......#.......#......#",
               "#.......#.......#......#",
               "#.......#.......#......#",
               "#.......#.......#......#",
               "########################"],
    "pal": {"#": (58, 52, 48), ".": (150, 108, 70)},
    "ops": [("r", (130, 50, 44), 2, 7.3, 21, 7.9),
            ("r", (176, 140, 100), 20, 10, 23, 11), ("r", (164, 128, 90), 20, 11, 23, 12), ("r", (150, 116, 80), 20, 12, 23, 13),
            ("r", (136, 104, 70), 20, 13, 23, 14), ("r", (118, 90, 60), 20, 14, 23, 15),
            ("r", LINEN, 1.2, 1.2, 3.8, 3.4), ("r", DARK, 6.2, 1.2, 7.8, 1.9), ("r", (120, 60, 50), 2, 4, 5, 5.4),
            ("r", LINEN, 9.2, 1.2, 10.4, 3.4), ("r", LINEN, 14.6, 1.2, 15.8, 3.4), ("r", DARK, 11.5, 1.2, 13.4, 1.9),
            ("r", LINEN, 21, 1.2, 22.8, 3.4), ("r", WOOD, 17.2, 1.2, 18.4, 2), ("r", DARK, 17.2, 4.6, 18.6, 5.8),
            ("r", LINEN, 1.2, 12.6, 2.4, 14.8), ("r", LINEN, 6.6, 12.6, 7.8, 14.8), ("r", DARK, 3.8, 14.1, 5.2, 14.8),
            ("r", LINEN, 13.6, 12.4, 15.8, 14.8), ("r", WOOD, 9.2, 10.2, 11.2, 11), ("r", DARK, 9.2, 13.8, 10.4, 14.8),
            ("d", (226, 190, 60), 1.5, 7.5, .3), ("d", (226, 190, 60), 22.5, 8.5, .3)],
    "prompt": "The upper floor of an inn, at dusk, with the roof removed, warm candle light, every part of the map readable. A long "
              "corridor crosses the whole picture from left to right through the middle (rows of plain floor), with a long red runner carpet "
              "on its floorboards and a small lit lantern on the wall at each end. Above the corridor, three bedrooms side by side, each with "
              "one doorway in its bottom wall on the corridor: the top left room has one big double bed in its top left corner (pale block), a "
              "chest, and a rug; the top middle room has two narrow single beds against its top wall, one at each end, and a small table "
              "between them; the top right room has one bed in its top right corner, a washstand with a basin and a jug, and a chest by its "
              "doorway. Below the corridor, from left to right: a bedroom with two narrow single beds against its bottom wall, one at each "
              "end, and a small chest between them; a bedroom with one big bed in its bottom right corner, a little writing table and a "
              "stool; and on the right the stair hall, open on the corridor by a wide doorway in its top wall, with a wooden staircase going "
              "down along its right wall (the light-to-dark bands, steps getting darker as they go down) to the floor below.",
    "styles": {"": "A half-timbered town inn of a green river valley: whitewashed plaster walls framed by dark oak beams, a floor of wide "
                   "honey-coloured pine planks, patchwork quilts and linen pillows on the beds, small rag rugs.",
               "b": "A stone inn of a fishing port on a rocky coast: walls of grey granite with a lime wash gone grey, a floor of dark "
                    "tarred planks, thick undyed woollen blankets on the beds, a sea chest at the foot of each bed, a ship's lantern in the "
                    "corridor."},
}

L["echoppe"] = {
    "sketch": ["########################",
               "#...............#......#",
               "#...............#......#",
               "#...............#......#",
               "#......................#",
               "#......................#",
               "#...............#......#",
               "#...............#......#",
               "#...............#......#",
               "#...............#......#",
               "#...............#......#",
               "#...............#......#",
               "#######..###############",
               "........................",
               "........................",
               "........................"],
    "pal": {"#": (58, 52, 48), ".": (150, 108, 70)},
    "ops": [("r", (128, 124, 118), 0, 13, 24, 16),
            ("r", DARK, 1, 1, 16, 1.7), ("r", DARK, 1, 6.5, 1.7, 12), ("r", DARK, 15.3, 6.5, 16, 12),
            ("r", WOOD, 1, 5.2, 12.8, 6),
            ("r", WOOD, 5, 8.4, 9, 9.4), ("d", DARK, 3, 10.8, .55), ("d", DARK, 12.6, 10.8, .55), ("r", STRAW, 9.6, 10.5, 11, 11.6),
            ("r", (120, 60, 50), 6, 10.4, 9, 12),
            ("r", WOOD, 3, 2.6, 4.6, 3.4),
            ("r", DARK, 17, 1, 23, 1.7), ("r", DARK, 22.3, 1.7, 23, 7),
            ("r", (150, 120, 80), 19.6, 8.2, 22.8, 11.8), ("r", (160, 140, 110), 17.2, 4.6, 18.4, 6.8), ("r", WOOD, 17.2, 9.8, 18.6, 11.8)],
    "prompt": "A small shop of a market town, on a bright afternoon, with the roof removed. Along the bottom of the picture, outside: a "
              "strip of street (the grey band); the shop's front doorway is in its bottom wall, a little left of the middle. The big room on "
              "the left: the shop. A long wooden counter crosses the room from its left wall to just short of its right part, about a third "
              "of the way down (the brown band), leaving a gap at its right end to walk behind it. Behind the counter (above it), against the "
              "top wall: tall shelves full of goods all along the wall (the dark band), and a little desk with a ledger and a stool. In "
              "front of the counter (the customers' side, below it): shelves of goods along the left and right walls (dark bands), a display "
              "table in the middle (brown block), a barrel on each side, sacks and a basket by the doorway, a rug inside the door. In the "
              "shop's right wall, behind the counter, an open doorway two squares wide into the room on the right (the gap in the wall "
              "between the two rooms, near its top: the floor runs straight through it, no wall, no door leaf, no shelf across it): the store room, shelves along its top and right "
              "walls (dark bands), a big stack of crates in its bottom right part, sacks of goods on the left, a small work table in its "
              "bottom left corner.",
    "styles": {"": "A ship chandler's and general shop of a fishing port: walls of grey granite, a floor of worn grey flagstones, the "
                   "shelves full of coils of rope, folded sailcloth, lanterns, tin cups, jars of tar and salt, fishing hooks and floats; "
                   "outside, wet cobbles.",
               "b": "A shop of a city of locksmiths and clockmakers: walls of red brick, a floor of red terracotta tiles, the shelves full of "
                    "padlocks, keys on hooks, small brass clocks, tools, candles and soap; outside, dark wet cobbles.",
               "c": "A village draper's and general shop of a green river valley: whitewashed half-timbered walls with dark oak beams, a floor "
                    "of honey-coloured planks, the shelves full of bolts of coloured cloth, pottery, baskets, jars of honey and preserves; "
                    "outside, a dry earth street."},
}

L["cave_et_cellier"] = {
    "sketch": ["########################",
               "#..............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#......................#",
               "#..............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "#..............#.......#",
               "########################"],
    "pal": {"#": (40, 38, 38), ".": (96, 90, 82)},
    "ops": [("r", (150, 146, 138), 1, 1, 3, 1.8), ("r", (132, 128, 120), 1, 1.8, 3, 2.6), ("r", (116, 112, 104), 1, 2.6, 3, 3.4),
            ("r", (102, 98, 92), 1, 3.4, 3, 4.2),
            ("r", (40, 38, 38), 7, 5, 8, 6), ("r", (40, 38, 38), 7, 10, 8, 11), ("r", (40, 38, 38), 11, 5, 12, 6), ("r", (40, 38, 38), 11, 10, 12, 11),
            ("r", DARK, 5, 1, 15, 1.7),
            ("d", (120, 80, 46), 3, 13.4, .7), ("d", (120, 80, 46), 4.6, 13.4, .7), ("d", (120, 80, 46), 6.2, 13.4, .7), ("d", (120, 80, 46), 7.8, 13.4, .7),
            ("d", (120, 80, 46), 11, 13.4, .7), ("d", (120, 80, 46), 12.6, 13.4, .7),
            ("d", (120, 80, 46), 1.8, 9.5, .6), ("d", (120, 80, 46), 1.8, 11, .6),
            ("r", DARK, 22.3, 1, 23, 14.8), ("r", DARK, 16, 1, 21, 1.7),
            ("r", (150, 120, 80), 16.2, 11.6, 18.4, 14.8), ("r", (176, 150, 100), 19.2, 12.6, 21.6, 14.8),
            ("r", (160, 140, 110), 17, 4.4, 20, 6.2), ("d", (226, 190, 60), 9.5, 7.5, .3)],
    "prompt": "A cellar under a house, in the dark, lit by one lantern hung from the vault in the middle; dim, but every part of the map "
              "stays readable. Top left corner: a narrow flight of stone steps coming down from above along the left wall (the light-to-dark "
              "bands), its top step against the top wall. The big room on the left: a low vaulted cellar with four square stone pillars "
              "(the dark squares), a wooden rack of wine bottles all along its top wall (the dark band), a row of six big barrels lying on "
              "wooden cradles along its bottom wall (brown discs), and two more barrels against its left wall. The wall between the two "
              "rooms is only two short pieces of wall, one from the top wall and one from the bottom wall: in its middle a wide open gap, six "
              "squares long, where the floor runs straight through from one room to the other, with no arch, no door, no step, no beam and no "
              "wall across it; one can walk freely from room to room. The room on the right: the store, shelves of jars and crocks along its top and "
              "right walls (dark bands), hams and strings of onions hanging, a bin of potatoes and turnips in its bottom left corner, a "
              "heap of sacks in its bottom right corner, a low table in its upper middle.",
    "styles": {"": "An old inn's cellar: walls and vault of grey stone, damp and moss in the joints, a floor of uneven flagstones, wine "
                   "barrels of dark oak with iron hoops, cobwebs.",
               "b": "A farmhouse cellar: walls of rough brick and fieldstone, a floor of beaten earth with straw, cider barrels, wooden "
                    "racks of apples, a crock of butter, cobwebs."},
}

EN = {}

# ================= corrected by looking at the paint (every variant) =================
L["chambres_d_auberge"].update(sombre=False, arrivee="palier de l'escalier",
    grid=["########################",
          "#ooo....#oo...oo#....oo#",
          "#ooo....#oo...oo#....oo#",
          "#ooo....#oo...oo#....oo#",
          "#.......#.......#......#",
          "#.......#.......#......#",
          "####.#######.#######.###",
          "#......................#",
          "#......................#",
          "####.#######.#####...###",
          "#.......#.......#..oooo#",
          "#.......#.......#..oooo#",
          "#oo...oo#.....oo#..oooo#",
          "#oo...oo#.....oo#......#",
          "#oo...oo#.....oo#......#",
          "########################"],
    zones={"palier de l'escalier": [18, 10], "escalier": [21, 11], "couloir": [11, 7], "bout ouest du couloir": [2, 8], "bout est du couloir": [21, 8],
           "grande chambre": [5, 3], "chambre aux deux lits": [12, 3], "chambre du coin": [19, 3], "chambre des deux lits du bas": [4, 12],
           "chambre au bureau": [11, 12], "bas de la cage d'escalier": [20, 14]},
    description="L'étage d'une auberge, vu de haut sans son toit, le soir, à la lueur des chandelles : au milieu, d'ouest en est, un long couloir "
                "et son tapis rouge, une lanterne pendue au mur à chaque bout ; au nord du couloir, trois chambres, chacune sa porte sur le couloir : "
                "à l'ouest la grande chambre, un grand lit, un coffre, un tapis ; au milieu la chambre aux deux lits, une petite table entre eux ; à "
                "l'est la chambre du coin, un lit, une table de toilette, sa cuvette et son broc ; au sud du couloir, deux chambres : à l'ouest deux "
                "lits étroits, au milieu un grand lit et un petit bureau ; au sud-est, la cage d'escalier, ouverte sur le couloir, l'escalier de "
                "bois qui descend le long de son mur est vers la salle du bas. Selon la maison, des murs blanchis entre des poutres de chêne et "
                "des courtepointes, ou du granit gris, un plancher goudronné et de grosses couvertures de laine.",
    decor=[
        ("grand lit de la grande chambre", [[1, 1, 3, 3]], "on dort, on se cache dessous, on saute par-dessus"),
        ("lits de la chambre aux deux lits", [[9, 1, 10, 3], [14, 1, 15, 3]], "deux lits étroits"),
        ("lit de la chambre du coin", [[21, 1, 22, 3]], ""),
        ("lits de la chambre du bas", [[1, 12, 2, 14], [6, 12, 7, 14]], "deux lits étroits"),
        ("grand lit de la chambre au bureau", [[14, 12, 15, 14]], ""),
        ("escalier", [[19, 10, 22, 12]], "l'escalier de bois descend vers la salle commune : terrain difficile ; on y tient à un de front"),
    ])
L["chambres_d_auberge"]["decor"].append(("murs de l'étage", runs(L["chambres_d_auberge"]["grid"], "#"), "des cloisons épaisses ; sans toit sur l'image"))
L["chambres_d_auberge"]["sorties"] = [{"nom": "escalier de la salle", "en": "the stair down to the common room", "cases": [[20, 11], [21, 11]], "vers": "@retour",
                                       "dedans": [18, 10], "sens": "bas", "moyen": "escalier"}]
THINGS["chambres_d_auberge"] = [
    thing("grand lit de la grande chambre", "lit", (1, 1), taille=(3, 3), peint=True),
    thing("lit de la fenêtre", "lit", (9, 1), taille=(2, 3), peint=True),
    thing("lit de la porte", "lit", (14, 1), taille=(2, 3), peint=True),
    thing("lit de la chambre du coin", "lit", (21, 1), taille=(2, 3), peint=True),
    thing("lit de l'ouest", "lit", (1, 12), taille=(2, 3), peint=True),
    thing("lit de l'est", "lit", (6, 12), taille=(2, 3), peint=True),
    thing("grand lit de la chambre au bureau", "lit", (14, 12), taille=(2, 3), peint=True),
    thing("coffre de la grande chambre", "coffre", (6, 1), note="au pied du mur : les affaires du voyageur qui dort là"),
    thing("lanterne du couloir ouest", "lanterne murale", (1, 8), peint=True),
    thing("lanterne du couloir est", "lanterne murale", (22, 8), peint=True),
]
EN["L'étage d'une auberge"] = "An inn's upper floor"

L["echoppe"].update(sombre=False, arrivee="entrée",
    grid=["########################",
          "#...ooooooooooo.#ooooo.#",
          "#..oooooooooooo.#ooooo.#",
          "#..o............#....oo#",
          "#....................oo#",
          "#oooooooooooo...#....oo#",
          "#..............o#....oo#",
          "#oo............o#...ooo#",
          "#oo..oooo......o#...ooo#",
          "#oo............o#oo.ooo#",
          "#.ooo.....oooo.o#oo.ooo#",
          "#.ooo.....oooo.o#...ooo#",
          "#######..###############",
          "........................",
          "........................",
          "........................"],
    zones={"entrée": [7, 10], "rue": [11, 14], "devant le comptoir": [9, 6], "derrière le comptoir": [8, 4], "bout du comptoir": [14, 5],
           "table des marchandises": [7, 9], "porte de la réserve": [16, 4], "réserve": [19, 4], "fond de la réserve": [19, 10]},
    description="Une échoppe, vue de haut sans son toit, l'après-midi : au sud, la rue et la porte de la boutique ; dedans, la boutique, un "
                "long comptoir de bois qui la traverse d'ouest en est au tiers de sa hauteur, ouvert à son bout est pour passer derrière ; derrière "
                "le comptoir, de hautes étagères pleines tout le long du mur du nord et, dans le coin, un petit bureau, son registre et son tabouret ; "
                "devant, côté clients, des étagères le long du mur de l'ouest et du mur de l'est, une table de marchandises au milieu, des tonneaux, "
                "des sacs et des paniers près de la porte, un tapis sur le seuil ; à l'est, derrière le comptoir, une porte dans le mur mène à la "
                "réserve : des étagères au nord et à l'est, des sacs, un établi dans le coin sud-ouest et une grosse pile de caisses au sud-est. "
                "Selon la ville, une boutique de granit et de dalles grises, pleine de cordages, de lanternes et de goudron (un shipchandler de la "
                "côte), une boutique de brique rouge et de tomettes, pleine de cadenas, de clés et de petites horloges (Clavière), ou une boutique à "
                "colombages blanchis et à plancher blond, pleine de draps de couleur, de poteries et de pots de miel (le Val).",
    decor=[
        ("comptoir", [[1, 5, 12, 5]], "du bois épais : on saute par-dessus, on s'abrite derrière (abri partiel) ; ouvert à son bout est"),
        ("étagères du mur du nord", [[4, 1, 14, 2]], "hautes, pleines de marchandises : on y grimpe (Athlétisme difficulté 10), on les renverse"),
        ("bureau du marchand", [[3, 2, 3, 3]], "son registre, son encrier, le tabouret devant"),
        ("étagères des clients", [[1, 7, 2, 9], [15, 6, 15, 11]], "le long des murs de l'ouest et de l'est"),
        ("table des marchandises", [[5, 8, 8, 8]], "ce qui est à vendre aujourd'hui ; on la renverse pour s'abriter"),
        ("tonneaux, sacs et paniers", [[2, 10, 4, 11], [10, 10, 13, 11]], "près de la porte : terrain difficile ; abri partiel"),
        ("étagères de la réserve", [[17, 1, 21, 2], [21, 3, 22, 6]], "les réserves de la boutique"),
        ("pile de caisses", [[20, 7, 22, 11]], "des caisses de marchandises, jusqu'à hauteur d'homme : on y grimpe ; abri"),
        ("établi de la réserve", [[17, 9, 18, 10]], "des outils, de la ficelle, des étiquettes"),
        ("rue", [[0, 13, 23, 15]], "pavée ou de terre battue selon la ville"),
    ])
L["echoppe"]["decor"].append(("murs et cloisons", runs(L["echoppe"]["grid"], "#"), "de la pierre, de la brique ou des colombages selon la ville ; sans toit sur l'image"))
L["echoppe"]["sorties"] = [{"nom": "porte de la boutique", "en": "the shop door", "cases": [[7, 12], [8, 12]], "vers": "@retour", "dedans": [7, 11]}]
THINGS["echoppe"] = [
    thing("porte de la réserve", "porte", (16, 4), note="une porte basse dans le mur, derrière le comptoir ; le marchand la ferme à clé la nuit"),
    thing("registre du marchand", "livre", (3, 3), peint=True, note="ce qui s'est vendu, à qui, et ce que chacun doit encore"),
    thing("cassette du marchand", "coffre", (12, 4), etat="verrouillé", variante="b", note="sous le comptoir : la recette du jour"),
]
EN["Une échoppe"] = "A shop"

L["cave_et_cellier"].update(sombre=True, arrivee="pied de l'escalier",
    grid=["########################",
          "#ooo.oooooooooo#ooooooo#",
          "#oooooooooooooo#ooooooo#",
          "#oooo..........#.....oo#",
          "#ooo...........#.ooo.oo#",
          "#ooo...#...#...#.ooo.oo#",
          "#..............#.....oo#",
          "#....................oo#",
          "#..............#.....oo#",
          "#ooo...........#.....oo#",
          "#ooo...#...#...#.......#",
          "#ooo...........#oo.ooo.#",
          "#.ooooooo.ooooo#oo.ooo.#",
          "#.ooooooo.ooooo#oo.ooo.#",
          "#..............#oo.ooo.#",
          "########################"],
    zones={"pied de l'escalier": [2, 7], "escalier": [2, 3], "cave": [9, 7], "râtelier à bouteilles": [9, 3], "rangée de tonneaux": [9, 12],
           "porte du cellier": [15, 7], "cellier": [18, 8], "coin des sacs": [22, 13]},
    description="Une cave, vue de haut sans son plafond, dans le noir, à la lueur d'une lanterne pendue à la voûte : au nord-ouest, un escalier "
                "de pierre étroit qui monte le long du mur de l'ouest vers la maison ; à l'ouest, la grande cave voûtée, quatre piliers carrés, tout le "
                "long du mur du nord un râtelier de bouteilles, un tonneau dans le coin, deux tonneaux couchés contre le mur de l'ouest et, le long "
                "du mur du sud, une rangée de sept gros tonneaux sur leurs chantiers ; au milieu du mur de l'est, une porte mène au cellier : des "
                "étagères de jarres et de pots au nord et à l'est, des jambons et des chapelets d'oignons pendus, une table basse, un coffre à "
                "pommes de terre et à navets au sud-ouest, un tas de sacs au sud-est. Selon la maison, de la pierre grise moussue et des dalles "
                "(la cave d'une auberge), ou de la brique, des moellons et de la terre battue semée de paille (la cave d'une ferme).",
    decor=[
        ("escalier de la cave", [[1, 1, 3, 5]], "il monte vers la maison : étroit, on y tient à un de front ; terrain difficile"),
        ("râtelier à bouteilles", [[5, 1, 14, 2]], "du vin, du cidre, de l'eau-de-vie : on le renverse, ça se brise ; on y grimpe mal"),
        ("tonneau du coin", [[4, 2, 4, 3]], ""),
        ("piliers de la voûte", [[7, 5, 7, 5], [11, 5, 11, 5], [7, 10, 7, 10], [11, 10, 11, 10]], "de la pierre : abri total"),
        ("tonneaux couchés", [[1, 9, 3, 11]], "deux tonneaux sur leur chantier, contre le mur de l'ouest : on s'abrite derrière"),
        ("rangée de tonneaux", [[2, 12, 8, 13], [10, 12, 14, 13]], "sept gros tonneaux sur leurs chantiers : on grimpe dessus, on s'abrite derrière ; percés, ils inondent la cave"),
        ("étagères du cellier", [[16, 1, 22, 2], [21, 3, 22, 9]], "des jarres, des pots de graisse et de confit, des cruchons ; des jambons et des oignons pendus"),
        ("table basse du cellier", [[17, 4, 19, 5]], ""),
        ("coffre à légumes", [[16, 11, 17, 14]], "des pommes de terre, des navets"),
        ("tas de sacs", [[19, 11, 21, 14]], "de la farine, des pois, du grain : terrain difficile ; abri partiel"),
    ])
L["cave_et_cellier"]["decor"].append(("murs de la cave", runs(L["cave_et_cellier"]["grid"], "#"), "de la pierre ou de la brique, sous la voûte"))
L["cave_et_cellier"]["sorties"] = [{"nom": "escalier de la maison", "en": "the stair up to the house", "cases": [[1, 1], [2, 1]], "vers": "@retour",
                                    "dedans": [2, 6], "sens": "haut", "moyen": "escalier"}]
THINGS["cave_et_cellier"] = [
    thing("porte du cellier", "porte", (15, 7), note="une porte de planches dans le mur de l'est ; on entend parfois gratter derrière"),
    thing("lanterne de la voûte", "lanterne", (9, 7), peint=True, note="pendue à un crochet de la voûte ; décrochée, elle éclaire où on la porte"),
    thing("tonneau de vin", "tonneau", (5, 4), note="un tonneau en perce, son robinet de bois"),
    thing("caisse de bouteilles", "caisse", (13, 3)),
]
EN["Une cave"] = "A cellar"

L["auberge_de_hameau"].update(sombre=False, arrivee="entrée",
    grid=["########################",
          "########################",
          "##.oo....oooooo#....ooo#",
          "##.oo....o.............#",
          "##.......ooooo.#.....o.#",
          "####...........#########",
          "##o#...........#oo...oo#",
          "##o#..ooo.......oo...oo#",
          "####..ooo......#.....oo#",
          "##.............#########",
          "##.o...........#.....oo#",
          "##.o............oo...oo#",
          "##.............#oo...oo#",
          "######..################",
          "........................",
          "........................"],
    zones={"entrée": [7, 11], "devant l'auberge": [11, 14], "salle commune": [11, 8], "coin de la cheminée": [4, 6], "comptoir": [11, 5],
           "derrière le comptoir": [11, 3], "grande table": [7, 9], "cuisine": [18, 3], "chambre aux deux lits": [19, 7], "petite chambre": [19, 11]},
    description="Une auberge de hameau, vue de haut sans son toit, l'après-midi : au sud, devant la porte, le chemin ; dedans, à l'ouest, la salle "
                "commune, un plancher, une cheminée de pierre allumée au milieu du mur de l'ouest, un comptoir en équerre au nord devant l'étagère "
                "aux tonnelets et aux chopes, trois tables rondes et leurs tabourets, une grande table entre deux bancs au milieu ; à l'est, trois "
                "petites pièces l'une au-dessus de l'autre, chacune sa porte sur la salle : au nord la cuisine, son âtre, sa table de travail et un "
                "tonneau ; au milieu une chambre à deux ou trois lits et un coffre ; au sud une petite chambre, un lit et une paillasse. Selon le "
                "pays, du granit gris, des filets, des flotteurs et du poisson séché, les pavés mouillés devant la porte (la côte) ; de la pierre, "
                "du mélèze, des peaux et des fourrures, de la neige jusque sur le seuil (la montagne) ; ou des colombages blanchis, du houblon pendu "
                "aux poutres, des nappes à carreaux et une route de terre (le Val).",
    decor=[
        ("cheminée", [[2, 5, 3, 5], [3, 6, 3, 7], [2, 8, 3, 8]], "un gros manteau de pierre"),
        ("feu de la cheminée", [[2, 6, 2, 7]], "dedans, on brûle (1d10 de feu) ; il éclaire et chauffe la salle"),
        ("comptoir", [[9, 2, 9, 4], [10, 4, 13, 4]], "en équerre : on saute par-dessus, on s'abrite derrière (abri partiel)"),
        ("étagère aux tonnelets", [[10, 2, 14, 2]], "des tonnelets de bière et de cidre, des chopes"),
        ("tables rondes", [[3, 2, 4, 3], [3, 10, 3, 11]], "on monte dessus, on les renverse pour s'abriter"),
        ("grande table", [[6, 7, 8, 8]], "entre deux bancs"),
        ("âtre et buffet de la cuisine", [[20, 2, 22, 2]], "le feu sous la marmite, les casseroles"),
        ("tonneau de la cuisine", [[21, 4, 21, 4]], ""),
        ("lits de la chambre aux deux lits", [[16, 6, 17, 7], [21, 6, 22, 8]], "étroits, de bois ; on dort, on se cache dessous"),
        ("paillasse", [[16, 11, 17, 12]], "de la paille fraîche dans un sac de toile"),
        ("lit de la petite chambre", [[21, 10, 22, 12]], ""),
        ("chemin devant l'auberge", [[0, 14, 23, 15]], "des pavés mouillés, de la neige ou de la terre battue selon le pays"),
    ])
L["auberge_de_hameau"]["decor"].append(("murs et cloisons", runs(L["auberge_de_hameau"]["grid"], "#"), "de la pierre ou des colombages selon le pays ; sans toit sur l'image"))
L["auberge_de_hameau"]["sorties"] = [{"nom": "porte de l'auberge", "en": "the inn door", "cases": [[6, 13], [7, 13]], "vers": "@retour", "dedans": [7, 12]}]
L["auberge_de_hameau"]["liens"] = [{"nom": "couloir des chambres", "en": "the passage to the rooms upstairs", "cases": [[14, 12]], "vers": "chambres_d_auberge",
                                   "arrivee": [18, 10], "sens": "haut", "moyen": "escalier", "dans": "l'étage de l'auberge"}]          # no stair painted in its three paintings: a corridor in the corner (Alex, 15 Dec 2026: more beds)
L["auberge_de_hameau"]["description"] += (" À l'angle du sud-est de la salle, près de la porte de la petite chambre : le couloir des chambres, et l'escalier qui monte"
                                          " à l'étage, cinq chambres et sept lits de plus.")
THINGS["auberge_de_hameau"] = [
    thing("feu de la cheminée", "feu", (2, 6), peint=True, note="le feu de la salle"),
    thing("feu de l'âtre", "feu", (20, 2), peint=True, note="des braises sous la marmite"),
    thing("porte de la cuisine", "porte", (15, 3), etat="ouverte"),
    thing("porte de la chambre aux deux lits", "porte", (15, 7)),
    thing("porte de la petite chambre", "porte", (15, 11)),
    thing("lit de l'ouest", "lit", (16, 6), taille=(2, 2), peint=True),
    thing("lit de l'est", "lit", (21, 6), taille=(2, 3), peint=True),
    thing("lit de la petite chambre", "lit", (21, 10), taille=(2, 3), peint=True),
    thing("paillasse", "paillasse", (16, 11), taille=(2, 2), peint=True),
    thing("coffre de la chambre", "coffre", (19, 6), peint=True, note="pour les affaires des voyageurs ; la clé est à l'aubergiste"),
    thing("coffre de l'aubergiste", "coffre", (12, 3), etat="verrouillé", variante="b", note="sous le comptoir : la recette, quelques pièces d'argent"),
]
EN["Une auberge de hameau"] = "A hamlet inn"

# ================= the other side: the stairs and doors of existing maps that lead into these generic interiors =================
DOORS += [
    {"dehors": "taverne", "decor": None, "nom": "escalier des chambres", "en": "the stair up to the rooms", "cases": [[11, 4]], "dehors_arrivee": [11, 5],
     "vers": "chambres_d_auberge", "sortie": "escalier de la salle", "dans": "l'étage du Fanal", "moyen": "escalier", "sens": "haut"},
    {"dehors": "griffon_d_or", "decor": None, "nom": "escalier des chambres", "en": "the stair up to the rooms", "cases": [[21, 8], [21, 9]], "dehors_arrivee": [20, 9],
     "vers": "chambres_d_auberge", "sortie": "escalier de la salle", "dans": "l'étage du Griffon d'Or", "moyen": "escalier", "sens": "haut"},
    {"dehors": "auberge_de_l_anguille", "decor": None, "nom": "escalier des chambres", "en": "the stair up to the rooms", "cases": [[15, 7]], "dehors_arrivee": [14, 7],
     "vers": "chambres_d_auberge", "sortie": "escalier de la salle", "dans": "l'étage de l'Anguille", "moyen": "escalier", "sens": "haut"},
    {"dehors": "place_des_lanternes", "decor": None, "nom": "porte de l'échoppe", "en": "the shop door", "cases": [[10, 1]], "dehors_arrivee": [10, 2],
     "vers": "echoppe", "sortie": "porte de la boutique", "dans": "l'échoppe de la place"},
]
# auberge_du_corn's cellar trapdoor ([4, 1], [5, 1]) leads here: its link is written with the inn (lot1.py, DND-04q)
