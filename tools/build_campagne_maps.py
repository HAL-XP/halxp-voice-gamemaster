"""The places of the campaign "Les Trois Vagues", chapter 1: movement grid, zones and scenery of each painted map, written by hand
from the picture (24 x 16 squares of 1.5 m, see tools/build_map_grids.py for the letters), and the world of the campaign
(data/monde/cote-des-brumes.json): places and roads laid on the painted region by looking at it.
Usage: python tools/build_campagne_maps.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLS, ROWS = 24, 16


def row(default, spec=""):
    cells = [default] * COLS
    for part in spec.split():
        span, ch = part.split(":")
        a, _, b = span.partition("-")
        for x in range(int(a), int(b or a) + 1):
            cells[x] = ch
    return "".join(cells)


def put(grid, ch, *cells):
    for x, y in cells:
        grid[y] = grid[y][:x] + ch + grid[y][x + 1:]
    return grid


MAPS = {}

MAPS["route_cotiere"] = {
    "image": "map_route_cotiere.jpg", "sombre": False, "arrivee": "route nord",
    "description": "La route de la côte, vue de haut, de jour sous un ciel gris : un chemin de terre qui descend du nord-ouest vers le sud dans la lande, des blocs de granit, un oratoire de pierre, une charrette renversée, et à l'est le bord de la falaise, la mer loin en dessous.",
    "grille": [
        row(".", "0:o 14-23:x"),
        row(".", "7:o 10:o 14-23:x"),
        row(".", "5:o 8-9:o 14-23:x"),
        row(".", "5:o 8-9:o 11-23:x"),
        row(".", "12-23:x"),
        row(".", "7-8:# 14-23:x"),
        row(".", "7-8:# 13:# 15-23:x"),
        row(".", "13:# 15-23:x"),
        row(".", "15-23:x"),
        row(".", "10-12:o 15-23:x"),
        row(".", "1-3:o 10-12:o 15-23:x"),
        row(".", "1-3:o 10-12:o 16-23:x"),
        row(".", "2-3:o 11-12:o 15-23:x"),
        row(".", "2:o 15-23:x"),
        row(".", "1:o 13-23:x"),
        row(".", "1:o 13-23:x"),
    ],
    "zones": {"route nord": [2, 0], "milieu de la route": [5, 7], "route sud": [9, 15], "charrette renversée": [9, 10], "oratoire": [9, 5],
              "bord de la falaise": [13, 9], "lande côté terre": [0, 6], "pierre levée": [12, 7]},
    "decor": [
        ("chemin de terre creusé d'ornières et de traces de pas, du nord-ouest au sud", [[1, 0, 10, 15]], "la route de Brumesel à Baie-Sacrée"),
        ("charrette à bras renversée, une roue en l'air", [[10, 9, 12, 12]], "celle de Jos le colporteur ; on peut grimper dessus ou s'abriter derrière"),
        ("oratoire : une pierre dressée creusée d'une niche, sur un socle de dalles", [[7, 5, 8, 6]], "une vieille pierre des marins, la niche est vide"),
        ("pierre levée, seule près du bord", [[13, 6, 13, 7]], "abri pour une personne"),
        ("cairn de pierres empilées en rond", [[8, 2, 9, 3]], "on peut grimper dessus"),
        ("blocs de granit dans la lande", [[5, 2, 5, 3], [7, 1, 7, 1], [1, 10, 3, 12], [1, 14, 1, 15]], "abri possible"),
        ("poteau de bois penché", [[10, 1, 10, 1]], ""),
        ("lande d'herbe rase", [[0, 0, 14, 15]], "aucun abri hors des pierres"),
        ("bord de la falaise, roche noire à pic", [[11, 0, 15, 15]], "une chute de douze mètres sur les rochers"),
        ("la mer et l'écume, loin en bas", [[15, 0, 23, 15]], "inaccessible"),
    ],
}

MAPS["baie_sacree"] = {
    "image": "map_baie_sacree.jpg", "sombre": True, "arrivee": "pied du sentier",
    "description": "Baie-Sacrée, vue de haut, au crépuscule : trois maisons de pierre à toit d'ardoise adossées à un mur, lanternes aux portes, une grève de sable et de galets avec des barques tirées au sec, un rond de pierres noirci, un ponton de bois à l'est, et la mer qui ferme tout le sud.",
    "grille": [
        row(".", "17-21:# 22-23:~"),
        row(".", "5-9:# 11-21:# 22-23:~"),
        row(".", "5-21:# 22-23:~"),
        row(".", "2-21:# 22-23:~"),
        row(".", "1-9:# 10-11:o 12-20:# 21-23:~"),
        row(".", "2-9:# 10-11:o 12-15:# 19-20:# 21-23:~"),
        row(".", "1-5:# 9-10:o 18:o 20-23:~"),
        row(".", "1-5:# 10-11:o 13-14:o 16-18:o 21-23:~"),
        row(".", "1-4:# 6:o 11:o 13-14:o 16-18:o 22-23:~"),
        row(".", "1:# 3:o 6-7:o 16-18:o 20:~ 22-23:~"),
        row(".", "0-1:# 3:o 6-7:o 20-23:~"),
        row("~", "0-1:# 2-4:. 14-17:o 18-19:."),
        row("~", "0-4:#"),
        row("~", "0-4:#"),
        row("~", "0-4:#"),
        row("~", "0-3:#"),
    ],
    "zones": {"pied du sentier": [2, 10], "grève devant les maisons": [9, 9], "maison de Tanguy": [5, 8], "rond de cendres": [15, 8], "barque de Tanguy": [5, 9],
              "ponton": [20, 7], "bout du ponton": [21, 9], "bord de l'eau": [10, 10], "barque à l'eau": [18, 11], "rochers de l'est": [17, 5]},
    "decor": [
        ("petite maison de pierre, la plus à l'ouest, une lanterne à la porte", [[2, 4, 5, 8]], "la maison de Tanguy et de Soazig"),
        ("grande maison de pierre au toit d'ardoise", [[5, 1, 9, 5]], "des pêcheurs qui ne sortent pas ce soir"),
        ("maison de pierre à l'est, cheminée carrée", [[12, 1, 15, 5]], ""),
        ("mur de pierres sèches qui ferme le hameau au nord", [[2, 2, 17, 4]], "on ne passe pas par là"),
        ("paniers d'osier et tonneaux empilés entre deux maisons", [[10, 4, 11, 5]], "on peut grimper dessus ou s'y cacher"),
        ("barque tirée au sec, au milieu de la grève", [[9, 6, 11, 8]], "on peut monter dedans"),
        ("longue barque à l'ouest, la proue vers la mer", [[6, 8, 7, 10]], "la barque de Tanguy : le douzième noyé y est couché sous une bâche"),
        ("fagots et filets sur un chevalet", [[13, 7, 14, 8]], ""),
        ("grand rond de pierres noirci, des cendres au milieu", [[16, 7, 18, 9]], "le bûcher de Tanguy : des os et des cendres"),
        ("casier à homards et bouée de verre", [[3, 9, 3, 10]], ""),
        ("carapace rouge d'un homard géant, clouée à plat sur le sable", [[7, 7, 9, 8]], "un trophée des pêcheurs"),
        ("ponton de bois sur pilotis, vers le sud-est", [[19, 6, 21, 9]], "glissant ; l'eau est profonde au bout"),
        ("caisses et nasses au pied du ponton", [[18, 6, 18, 6]], ""),
        ("barque à flot, amarrée au bord", [[14, 11, 17, 11]], "prête à partir"),
        ("grève de sable gris bordée de galets", [[2, 5, 20, 11]], ""),
        ("gros rochers sombres, à l'est et au sud-ouest", [[17, 0, 21, 5], [0, 4, 1, 11], [0, 12, 4, 15]], "infranchissables"),
        ("la mer", [[5, 11, 23, 15], [20, 0, 23, 10]], "on peut y nager"),
        ("herbe et sentier au-dessus du hameau", [[0, 0, 16, 3]], "le sentier vient de Brumesel et descend par l'ouest"),
    ],
}

ring = []
for y in range(ROWS):
    line = ""
    for x in range(COLS):
        k = ((x + .5 - 9.6) / 6.5) ** 2 + ((y + .5 - 8.1) / 5.6) ** 2
        line += "#" if .78 < k < 1.2 else "."
    ring.append(line)
edge = [13, 15, 17, 22, 22, 21, 20, 18, 17, 16, 15, 14, 14, 13, 13, 13]          # first square of the void on each row
ring = [r[:edge[y]] + "x" * (COLS - edge[y]) for y, r in enumerate(ring)]
put(ring, ".", (10, 13), (11, 13), (12, 13), (10, 14), (11, 14), (12, 14), (11, 12))          # the gap in the wall, to the south
put(ring, "#", (10, 4), (12, 5), (12, 6), (13, 8), (11, 10), (9, 11), (7, 11), (6, 9), (5, 8), (6, 6))      # the standing stones
put(ring, "o", (9, 7), (9, 8), (8, 8), (10, 7), (10, 9), (2, 2), (3, 2), (0, 0), (1, 0), (18, 4), (19, 4))
put(ring, "#", (6, 2), (8, 3), (6, 4), (8, 4))          # the sealed door's frame: the door stands at (7, 4), the head of the stair behind it at (7, 3)
MAPS["ruines_temple"] = {
    "image": "map_ruines_temple.jpg", "sombre": True, "arrivee": "entrée sud",
    "description": "Les pierres du promontoire, vues de haut, de nuit : un mur rond à demi écroulé ferme un cercle de dix pierres levées, une pierre d'autel au centre sur des dalles fendues, un brasier à son pied, une porte de pierre scellée dans le mur au nord-ouest, une brèche au sud, et à l'est le bord de la falaise.",
    "grille": ring,
    "zones": {"entrée sud": [11, 14], "brèche": [11, 13], "pied de l'autel": [9, 9], "près du brasier": [11, 9], "centre du cercle": [8, 7], "devant la porte scellée": [7, 5], "derrière la porte scellée": [7, 3],
              "bord de la falaise": [17, 6], "lande à l'ouest": [1, 8], "sentier des chèvres": [1, 14], "derrière le mur nord": [10, 0]},
    "decor": [
        ("mur d'enceinte rond, en gros blocs, haut de deux mètres", [[3, 2, 16, 14]], "arrête le regard et le passage ; on l'escalade avec un test d'Athlétisme difficulté 12"),
        ("brèche dans le mur, au sud", [[10, 12, 12, 14]], "la seule entrée"),
        ("pierre d'autel dressée au centre, gravée de trois vagues", [[9, 7, 9, 8]], "le douzième noyé est couché à son pied ; on peut grimper dessus"),
        ("éboulis de pierres autour de l'autel", [[8, 8, 8, 8], [10, 7, 10, 7]], "terrain difficile"),
        ("brasier sur les dalles", [[10, 9, 10, 9]], "un dé six de feu à qui y entre ou y est poussé ; il peut être renversé"),
        ("pierres levées en cercle, plus hautes qu'un homme", [[5, 4, 13, 11]], "abri contre les tirs"),
        ("porte de pierre scellée, dans le mur au nord-ouest, une lueur derrière", [[6, 3, 7, 4]], "un creux rond de la taille d'un anneau : l'anneau aux trois vagues l'ouvre ; derrière, un escalier descend dans la falaise"),
        ("dalles fendues couvertes de mousse", [[6, 5, 12, 11]], ""),
        ("lande et rochers hors du mur", [[0, 0, 12, 15]], ""),
        ("herbe entre le mur et le vide, à l'est", [[15, 2, 21, 8]], "étroit ; le bord s'effrite"),
        ("bord de la falaise", [[13, 0, 22, 15]], "une chute de neuf mètres sur les rochers"),
        ("la mer", [[17, 0, 23, 15]], "inaccessible"),
    ],
}

MAPS["crique_promontoire"] = {
    "image": "map_crique_promontoire.jpg", "sombre": True, "arrivee": "haut de l'escalier",
    "description": "Sous les pierres du promontoire, une crique cachée, vue de haut, de nuit : un escalier taillé dans la falaise descend au nord-ouest sur une plage de sable gris, un bassin d'eau de mer s'ouvre à l'est vers le large, un îlot de roche au milieu, et sous l'eau, tout près, une lueur bleue qui bat comme une respiration.",
    "grille": [
        "#" * 20 + "~" * 4,
        "####" + ".." + "#" * 14 + "~" * 4,
        "####" + ".." + "#" * 14 + "~" * 4,
        "#####" + ".." + "....." + "#" * 7 + "~" * 5,
        "#####" + ".." + "......" + "#" * 7 + "~" * 4,
        "###" + ".........." + "~~" + "#####" + "~" * 4,
        "##" + ".........." + "~" * 10 + "##",
        "##" + "........." + "~" * 10 + "###",
        "##" + "........" + "~~~" + "ooo" + "~~~~~" + "###",
        "##" + "........" + "~~~" + "ooo" + "~~~~~" + "###",
        "###" + "......." + "~~~" + "ooo" + "~~~~" + "####",
        "###" + "......." + "~" * 9 + "#####",
        "####" + "......" + "~" * 7 + "#" * 7,
        "#######" + "...." + "~~~~" + "#" * 9,
        "#######" + ".." + "#" * 15,
        "#" * 24,
    ],
    "zones": {"haut de l'escalier": [4, 1], "bas de l'escalier": [6, 5], "fond de la crique": [9, 3], "plage": [5, 9], "bord de l'eau": [9, 8], "îlot": [14, 9],
              "au-dessus de la lueur": [16, 9], "entre les rochers du sud": [8, 13], "passe vers le large": [21, 6]},
    "decor": [
        ("escalier taillé dans la falaise, raide et mouillé", [[4, 1, 6, 5]], "il remonte à la porte scellée des pierres"),
        ("plage de sable gris et de galets, sous la falaise", [[2, 3, 10, 14]], ""),
        ("fond de la crique, sous le surplomb, dans l'ombre", [[7, 3, 11, 4]], "à l'abri des embruns : on y a entreposé des choses"),
        ("bassin d'eau de mer, profond de trois mètres, qui monte et descend avec le ressac", [[10, 5, 20, 13]], "on y nage ; la houle y pousse vers les rochers"),
        ("îlot de roche au milieu du bassin", [[13, 8, 15, 10]], "glissant : terrain difficile"),
        ("lueur bleue sous l'eau, à l'est de l'îlot, à deux mètres de fond", [[16, 8, 16, 9]], "elle bat au rythme de la houle ; les noyés respirent avec elle"),
        ("passe vers le large, sous la falaise", [[19, 3, 23, 7]], "la mer ouverte : le courant y est fort (Athlétisme difficulté 12 pour en revenir)"),
        ("falaise et gros rochers tout autour", [[0, 0, 23, 15]], "infranchissables, sauf par l'escalier"),
    ],
}

WALK = set(".o~")
for place, m in MAPS.items():
    grid = m["grille"]
    assert len(grid) == ROWS and all(len(r) == COLS for r in grid), (place, [len(r) for r in grid])
    bad = [(n, c, grid[c[1]][c[0]]) for n, c in m["zones"].items() if grid[c[1]][c[0]] not in WALK]
    assert not bad, (place, bad)
    a = m["zones"][m["arrivee"]]
    assert grid[a[1]][a[0]] == ".", (place, a)
    seen, todo = {tuple(a)}, [tuple(a)]          # every named zone can be walked to from where one arrives
    while todo:
        x, y = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (x + dx, y + dy)
                if 0 <= n[0] < COLS and 0 <= n[1] < ROWS and n not in seen and grid[n[1]][n[0]] in WALK:
                    seen.add(n); todo.append(n)
    cut = [n for n, c in m["zones"].items() if tuple(c) not in seen]
    assert not cut, (place, "cannot be reached", cut)
    data = {"cols": COLS, "rows": ROWS, "image": m["image"], "sombre": m["sombre"], "arrivee": m["arrivee"], "description": m["description"], "zones": m["zones"], "grille": grid,
            "decor": [{"nom": n, "cases": c, **({"note": note} if note else {})} for n, c, note in m["decor"]]}
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import map_view          # the map's "vue" (dessus / oblique) is kept (DND-l2n0)
    data = map_view.keep(place, data, None)
    (ROOT / "data" / "maps" / f"{place}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{place}: {sum(r.count('.') for r in grid)} free, zones {list(m['zones'])}")
    print("\n".join("   " + r for r in grid))

# ---- the world: places and roads laid on web/art/monde_cote_des_brumes.jpg (x, y from 0 to 1, read on the picture) ----
WORLD = {
    "nom": "La Côte des Brumes", "image": "/static/art/monde_cote_des_brumes.jpg", "aventures": ["trois-vagues-1-les-cendres-de-la-baie"],
    "lieux": {
        "brumesel": {"nom": "Brumesel", "x": .255, "y": .32, "genre": "phare", "note": "village de pêcheurs et son phare, rallumé par le groupe ; Maëlle en est la maire, Corentin garde le feu"},
        "baie": {"nom": "Baie-Sacrée", "x": .485, "y": .405, "genre": "village", "note": "hameau de pêcheurs, le veilleur Tanguy, les pierres du vieux temple sur le promontoire"},
        "pointe": {"nom": "Pointe-Blanche", "x": .18, "y": .54, "genre": "phare", "note": "phare isolé au bout des falaises de craie ; son feu est déjà éteint depuis une lune, personne ne le sait encore à Brumesel"},
        "roche": {"nom": "Roche-aux-Épaves", "x": .645, "y": .78, "genre": "danger", "note": "cap de naufrageurs, épaves sur les récifs, une vieille tour à feu ; repaire d'une main du Cercle"},
        "abbaye": {"nom": "Abbaye du Silence", "x": .62, "y": .245, "genre": "abbaye", "note": "moines copistes, hospice pour les voyageurs ; ses archives parlent de la Dormeuse des Brisants"},
        "port": {"nom": "Port-Lumineux", "x": .79, "y": .16, "genre": "ville", "note": "la ville de la côte, trois mille âmes, remparts, grand phare ; celui qui tient la bourse du Cercle y vit"},
        "ardoise": {"nom": "Les Ardoisières", "x": .83, "y": .045, "genre": "village", "note": "village de carriers au nord de la ville"},
        "cap": {"nom": "Cap du Levant", "x": .89, "y": .33, "genre": "phare", "note": "le phare de l'est, tenu par deux sœurs"},
        "guet": {"nom": "Île du Guet", "x": .48, "y": .13, "genre": "phare", "note": "un rocher et sa tour à feu au nord, relevée par bateau chaque lune"},
        "cormorans": {"nom": "Île aux Cormorans", "x": .30, "y": .77, "genre": "ruine", "note": "île déserte au sud, ruines plus vieilles que les phares"},
    },
    "routes": [
        {"id": "brumesel-baie", "de": "brumesel", "a": "baie", "jours": 1, "genre": "route", "trace": [[.30, .345], [.385, .36], [.44, .375]], "note": "la route de la côte, par la lande"},
        {"id": "brumesel-pointe", "de": "brumesel", "a": "pointe", "jours": 1, "genre": "sentier", "trace": [[.235, .40], [.205, .47]], "note": "sentier des falaises blanches"},
        {"id": "baie-abbaye", "de": "baie", "a": "abbaye", "jours": 2, "genre": "route", "trace": [[.53, .365], [.60, .36], [.655, .315]]},
        {"id": "abbaye-port", "de": "abbaye", "a": "port", "jours": 1, "genre": "route", "trace": [[.675, .25], [.70, .16], [.75, .085], [.815, .09]]},
        {"id": "port-ardoise", "de": "port", "a": "ardoise", "jours": 1, "genre": "sentier", "trace": []},
        {"id": "port-cap", "de": "port", "a": "cap", "jours": 1, "genre": "sentier", "trace": [[.85, .23]]},
        {"id": "baie-roche", "de": "baie", "a": "roche", "jours": 2, "genre": "sentier", "trace": [[.56, .50], [.625, .62]], "note": "sentier de douaniers, mal famé"},
        {"id": "brumesel-guet", "de": "brumesel", "a": "guet", "jours": 1, "genre": "mer", "trace": [[.30, .22], [.40, .16]], "note": "en barque, par beau temps"},
        {"id": "guet-port", "de": "guet", "a": "port", "jours": 1, "genre": "mer", "trace": [[.56, .08], [.68, .03], [.74, .10]]},
        {"id": "baie-cormorans", "de": "baie", "a": "cormorans", "jours": 1, "genre": "mer", "trace": [[.43, .52], [.37, .66]]},
    ],
    "cartes": {
        "gardien": {"nom": "Carte du gardien", "aspect": "une feuille de vélin pliée en quatre, à l'encre brune, de la main de Gwenaël",
                    "lieux": ["brumesel", "baie", "abbaye", "port"], "routes": ["brumesel-baie", "baie-abbaye", "abbaye-port"],
                    "note": "La route de la côte, de Brumesel à Port-Lumineux, avec les heures de marche notées en marge."},
        "feux-morts": {"nom": "Carte des feux morts", "aspect": "un cuir huilé, chaque phare marqué d'un rond ; quatre sont barrés d'une croix",
                       "lieux": ["pointe", "roche", "guet", "cap"], "routes": ["brumesel-pointe", "baie-roche", "brumesel-guet"],
                       "note": "Les feux de la côte. Brumesel est barré, puis la croix a été grattée.",
                       "faux": "elle donne pour sûr le chenal au large de la Roche-aux-Épaves, qui est un piège à navires plein de récifs ; et la croix sur la Pointe-Blanche dit vrai : ce feu-là est déjà éteint"},
    },
    "depart": {"lieu": "brumesel", "cartes": []},
}
for r in WORLD["routes"]:
    assert r["de"] in WORLD["lieux"] and r["a"] in WORLD["lieux"], r
for c in WORLD["cartes"].values():
    assert all(p in WORLD["lieux"] for p in c["lieux"]) and all(any(r["id"] == x for r in WORLD["routes"]) for x in c["routes"]), c["nom"]
(ROOT / "data" / "monde").mkdir(exist_ok=True)
(ROOT / "data" / "monde" / "cote-des-brumes.json").write_text(json.dumps(WORLD, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("world:", len(WORLD["lieux"]), "places,", len(WORLD["routes"]), "roads,", len(WORLD["cartes"]), "maps")
