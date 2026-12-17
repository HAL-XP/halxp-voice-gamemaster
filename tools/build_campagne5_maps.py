"""The places of the campaign "Les Trois Vagues", chapter 5 (La Dette du Prévôt): movement grid, zones and scenery of each painted map, written
by hand from the picture (24 x 16 squares of 1.5 m), and the plan of the city of the chapter (data/monde/port-lumineux.json).
The rooms are painted empty: their furniture is laid as things by tools/build_map_objects.py.
Usage: python tools/build_campagne5_maps.py     then python tools/build_map_objects.py"""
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

MAPS["quai_des_fanaux"] = {
    "image": "map_quai_des_fanaux.jpg", "sombre": True, "arrivee": "bout du quai, côté ville",
    "description": "Le quai des Fanaux, vu de haut, à la nuit, sous la pluie : un large quai de dalles mouillées, les façades de pierre de la ville au nord avec, au milieu, le porche de la Prévôté et ses deux lanternes, "
                   "une fontaine ronde à l'ouest, une voiture noire dételée à l'est, trois petits mâts de lanterne le long du bord ; au sud la mer, et deux jetées de pierre : la large est la chaussée du Fanal-Roi.",
    "grille": [
        row("#"), row("#"), row("#"),
        row("#", "11:."),
        row("#", "11:."),
        row(".", "8:o 14:o 21-23:o"),
        row(".", "21-23:o"),
        row(".", "21-23:o"),
        row(".", "4-5:o"),
        row(".", "4-5:o"),
        row("~", "10-11:. 20-21:."),
        row("~", "10-11:. 20-21:."),
        row("~", "10-11:. 20-21:."),
        row("~", "10-11:. 20-21:."),
        row("~", "10-11:. 20-21:."),
        row("~", "10-11:. 20-21:."),
    ],
    "zones": {"bout du quai, côté ville": [0, 7], "porche de la Prévôté": [11, 5], "sous le porche": [11, 3], "fontaine": [6, 8], "milieu du quai": [13, 7], "devant la voiture": [20, 7],
              "tête de la chaussée": [10, 9], "sur la chaussée": [10, 12], "bout de la chaussée": [11, 15], "petite jetée": [20, 12], "bord du quai": [15, 9]},
    "decor": [
        ("porche de la Prévôté, une arche de pierre entre deux lanternes", [[10, 2, 12, 4]], "la grille est verrouillée de l'intérieur ; derrière, la cour et l'escalier du cabinet"),
        ("façades de pierre, toits d'ardoise, portes closes", [[0, 0, 23, 4]], "personne aux fenêtres : on regarde le large de derrière les volets"),
        ("socles des deux lanternes du porche", [[8, 5, 8, 5], [14, 5, 14, 5]], ""),
        ("fontaine ronde à margelle de pierre", [[4, 8, 5, 9]], "abri ; pleine d'eau de pluie, et d'un peu d'eau de mer"),
        ("voiture noire dételée, lanternes éteintes", [[21, 5, 23, 7]], "celle qui devait ramener le Chantre ; abri total ; on peut monter dessus"),
        ("trois petits mâts de lanterne au bord du quai", [[8, 9, 8, 9], [15, 9, 15, 9], [22, 9, 22, 9]], "les allumeurs viennent de les éteindre"),
        ("chaussée du Fanal-Roi, une large jetée de pierre", [[10, 10, 11, 15]], "elle va jusqu'au rocher du phare ; la mer la couvre déjà au bout"),
        ("petite jetée de l'est", [[20, 10, 21, 15]], "des barques s'y amarrent d'ordinaire ; ce soir, aucune"),
        ("mur du quai, anneaux de fer", [[0, 10, 23, 10]], "deux mètres au-dessus de l'eau"),
        ("la mer, noire et haute", [[0, 10, 23, 15]], "on y nage ; remonter demande une jetée ou un test"),
        ("dalles mouillées du quai", [[0, 5, 23, 9]], ""),
    ],
}

study = [row("#") for _ in range(ROWS)]
for y in range(5, 10):
    study[y] = row("#", "3-19:.")
for y in range(10, 14):
    study[y] = row("#", "3-20:.")
study[5] = row("#", "3-6:. 12:o 13-19:.")
study[6] = row("#", "3-6:. 12-19:.")
study[14] = row("#", "11:.")
study[15] = row("#", "10-12:.")
MAPS["hotel_de_la_prevote"] = {
    "image": "map_hotel_de_la_prevote.jpg", "sombre": True, "arrivee": "double porte",
    "description": "Le grand cabinet du Prévôt des Lumières, vu de haut, de nuit : un parquet sombre, un grand tapis bleu marqué d'une rose des vents, des boiseries, une cheminée de pierre au nord où le feu est bas, "
                   "de hautes fenêtres où la pluie ruisselle, la double porte à l'ouest, une petite porte au sud. Les meubles sont les objets posés dans la pièce : la maquette de la côte, le bureau, le lutrin, le coffre.",
    "grille": study,
    "zones": {"double porte": [3, 9], "rose des vents": [11, 9], "devant la cheminée": [9, 7], "maquette de la côte": [6, 7], "bureau du Prévôt": [15, 8], "lutrin": [7, 11], "coffre": [17, 12],
              "fenêtres de l'est": [19, 8], "petite porte": [11, 13], "réduit": [11, 15]},
    "decor": [
        ("cheminée de pierre, feu bas", [[7, 2, 11, 6]], "une urne de cuivre sur le manteau : les cendres du premier Prévôt"),
        ("grand tapis bleu, une rose des vents en son centre", [[5, 7, 18, 12]], "le nord de la rose montre la cheminée ; son ouest, la mer"),
        ("hautes fenêtres à petits carreaux", [[2, 0, 6, 4], [12, 0, 19, 4], [20, 3, 21, 10]], "on y voit le quai et, au loin, le Fanal-Roi noir"),
        ("boiseries sombres", [[0, 0, 23, 4], [0, 5, 2, 15], [21, 5, 23, 15]], "une armure d'apparat dans chaque panneau"),
        ("double porte de l'ouest", [[1, 8, 2, 9]], "donne sur l'escalier et la cour"),
        ("petite porte du sud", [[11, 14, 11, 14]], "celle du réduit où Azenor est enfermée"),
        ("réduit sans fenêtre", [[10, 15, 12, 15]], "un lit de camp, une cruche"),
        ("tabouret près de la cheminée", [[12, 5, 12, 5]], ""),
    ],
}

tower = []
for y in range(ROWS):
    line = ""
    for x in range(COLS):
        inner = ((x + .5 - 11.9) / 5.7) ** 2 + ((y + .5 - 8.46) / 4.2) ** 2
        outer = ((x + .5 - 11.9) / 7.4) ** 2 + ((y + .5 - 8.2) / 5.7) ** 2
        line += "." if inner < 1 else "o" if outer < 1 else "x"
    tower.append(line)
put(tower, "#", (11, 6), (12, 6), (11, 7), (12, 7), (11, 8), (12, 8))          # the great lamp
put(tower, ".", (11, 2), (12, 2), (11, 3), (12, 3), (11, 4), (12, 4))          # the stairs come up through the wall at the north
put(tower, "#", (5, 1), (6, 1), (5, 2), (6, 2), (5, 3))          # the oil winch housing on the wall
MAPS["fanal_roi"] = {
    "image": "map_fanal_roi.jpg", "sombre": True, "arrivee": "haut de l'escalier",
    "description": "Le sommet du Fanal-Roi, vu de haut, de nuit, dans la tempête : une grande plate-forme ronde de dalles pâles à ciel ouvert, ceinte d'un mur large comme un chemin de ronde et d'un garde-fou de fer ; "
                   "au centre, la grande lampe de cuivre et de verre, éteinte, une barre de fer en travers de sa lentille ; au nord, l'escalier qui débouche par une brèche du mur ; tout autour, très loin en bas, la mer.",
    "grille": tower,
    "zones": {"haut de l'escalier": [11, 4], "pied de la lampe": [11, 10], "devant la lampe": [12, 5], "dalles de l'ouest": [8, 9], "dalles de l'est": [16, 9], "dalles du sud": [12, 12],
              "chemin de ronde, à l'ouest": [5, 9], "chemin de ronde, à l'est": [18, 9], "chemin de ronde, au sud": [12, 13], "près du treuil": [7, 4]},
    "decor": [
        ("grande lampe de cuivre et de verre, éteinte, une barre de fer en travers", [[10, 5, 13, 9]], "le Fanal-Roi : sa lentille est haute comme un homme ; abri total"),
        ("escalier des gardiens, par une brèche du mur", [[11, 2, 12, 5]], "trois cents marches jusqu'au rocher ; une trappe de fer le ferme"),
        ("mur d'enceinte, large comme un chemin de ronde", [[4, 3, 19, 14]], "on y monte en une enjambée ; terrain difficile, glissant ; c'est là que les vagues prennent pied"),
        ("garde-fou de fer, tout autour", [[4, 3, 19, 14]], "il tient : une créature poussée contre lui s'y arrête"),
        ("coffre du treuil à huile, sur le mur au nord-ouest", [[5, 1, 6, 3]], "le treuil qui monte les tonneaux depuis le rocher : sa chaîne a été décrochée"),
        ("le vide, la mer très loin en bas", [[0, 0, 23, 15]], "soixante mètres : on ne tombe pas par hasard"),
        ("dalles pâles de la plate-forme", [[6, 5, 17, 12]], "mouillées"),
    ],
}

WALK = set(".o~")
for place, m in MAPS.items():
    grid = m["grille"]
    assert len(grid) == ROWS and all(len(r) == COLS for r in grid), (place, [len(r) for r in grid])
    print(f"{place}: {sum(r.count('.') for r in grid)} free")
    print("\n".join(f"   {r}  {y}" for y, r in enumerate(grid)))
    bad = [(n, c, grid[c[1]][c[0]]) for n, c in m["zones"].items() if grid[c[1]][c[0]] not in WALK]
    assert not bad, (place, bad)
    a = m["zones"][m["arrivee"]]
    assert grid[a[1]][a[0]] == ".", (place, a)
    seen, todo = {tuple(a)}, [tuple(a)]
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

# ---- the plan of the city, laid on web/art/monde_port_lumineux.jpg ----
WORLD = {
    "nom": "Port-Lumineux", "image": "/static/art/monde_port_lumineux.jpg", "aventures": ["trois-vagues-5-la-dette-du-prevot"],
    "lieux": {
        "porte": {"nom": "Porte du Col", "x": .80, "y": .20, "genre": "route", "note": "la route des Monts-Chauves entre en ville par là"},
        "quai": {"nom": "Quai des Fanaux", "x": .50, "y": .74, "genre": "ville", "note": "cent lanternes le long de l'eau ; ce soir, on les éteint"},
        "prevote": {"nom": "Hôtel de la Prévôté", "x": .37, "y": .52, "genre": "ville", "note": "la maison de l'officier des phares, sur la grand-place"},
        "halle": {"nom": "Halle aux Huiles", "x": .52, "y": .50, "genre": "village", "note": "l'huile de tous les feux de la côte ; ce soir, celle du Fanal-Roi y dort sous scellés"},
        "chapelle": {"nom": "Chapelle des Gardiens", "x": .30, "y": .33, "genre": "abbaye", "note": "une tour blanche au-dessus des toits ; les gardiens morts y ont leur nom"},
        "basquais": {"nom": "Les Bas-Quais", "x": .17, "y": .64, "genre": "danger", "note": "le vieux port, le premier que la mer reprend"},
        "fanal": {"nom": "Le Fanal-Roi", "x": .28, "y": .93, "genre": "ruine", "note": "le plus grand phare de la côte, sur son rocher, au bout de la chaussée ; noir"},
    },
    "routes": [
        {"id": "porte-quai", "de": "porte", "a": "quai", "jours": 1, "genre": "route", "trace": [[.74, .34], [.62, .52], [.56, .66]], "note": "la grand-rue ; une heure à pied"},
        {"id": "quai-prevote", "de": "quai", "a": "prevote", "jours": 1, "genre": "route", "trace": [[.44, .64]], "note": "par le porche"},
        {"id": "prevote-halle", "de": "prevote", "a": "halle", "jours": 1, "genre": "sentier", "trace": [[.45, .50]], "note": "deux rues"},
        {"id": "prevote-chapelle", "de": "prevote", "a": "chapelle", "jours": 1, "genre": "sentier", "trace": [[.33, .42]]},
        {"id": "quai-fanal", "de": "quai", "a": "fanal", "jours": 1, "genre": "route", "trace": [[.36, .80], [.32, .86]], "note": "la chaussée du Fanal-Roi"},
        {"id": "chapelle-basquais", "de": "chapelle", "a": "basquais", "jours": 1, "genre": "sentier", "trace": [[.22, .48]], "note": "l'escalier des gardiens"},
        {"id": "basquais-fanal", "de": "basquais", "a": "fanal", "jours": 1, "genre": "mer", "trace": [[.18, .80]], "note": "en barque, à l'abri du rocher"},
    ],
    "cartes": {
        "feux": {"nom": "Plan des feux de la côte", "aspect": "un grand vélin roulé, chaque phare marqué d'une étoile d'or, et le Fanal-Roi d'une couronne",
                 "lieux": ["prevote", "halle", "fanal"], "routes": ["prevote-halle", "quai-fanal"],
                 "note": "La chaussée du Fanal-Roi, la Halle aux Huiles, et l'heure des marées de l'année.",
                 "faux": "le plan donne la chaussée pour praticable à toute heure ; cette nuit, à la grande marée, la mer la couvre jusqu'à la taille"},
        "azenor": {"nom": "Croquis d'Azenor", "aspect": "une page arrachée à un cahier d'apprentie, tracée à la mine, tachée d'huile",
                   "lieux": ["chapelle", "basquais"], "routes": ["prevote-chapelle", "chapelle-basquais", "basquais-fanal"],
                   "note": "L'escalier des gardiens, la barque cachée aux Bas-Quais, et la passe à l'abri du rocher jusqu'au pied du Fanal-Roi."},
    },
    "depart": {"lieu": "porte", "cartes": []},
}
for r in WORLD["routes"]:
    assert r["de"] in WORLD["lieux"] and r["a"] in WORLD["lieux"], r
for c in WORLD["cartes"].values():
    assert all(p in WORLD["lieux"] for p in c["lieux"]) and all(any(r["id"] == x for r in WORLD["routes"]) for x in c["routes"]), c["nom"]
(ROOT / "data" / "monde" / "port-lumineux.json").write_text(json.dumps(WORLD, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("world:", len(WORLD["lieux"]), "places,", len(WORLD["routes"]), "roads,", len(WORLD["cartes"]), "maps")
