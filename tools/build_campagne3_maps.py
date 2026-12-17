"""The places of the campaign "Les Trois Vagues", chapter 3 (La Foire aux Sels): movement grid, zones and scenery of each painted map, written by hand
from the picture (24 x 16 squares of 1.5 m), and the country of the chapter (data/monde/mares-grises.json).
The fourth place of the chapter, the salt galleries, is a maze made by tools/gen_maze.py (galeries_de_sel sel 11).
Usage: python tools/build_campagne3_maps.py     then python tools/build_map_objects.py"""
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

MAPS["chaussee_noyee"] = {
    "image": "map_chaussee_noyee.jpg", "sombre": True, "arrivee": "chaussée ouest",
    "description": "La chaussée noyée, vue de haut, au crépuscule : une vieille route de pierre traverse le marais d'ouest en est, bordée de roseaux, coupée en son milieu par une brèche où l'eau passe ; "
                   "un sentier dallé part vers le sud entre deux étangs ; deux torches plantées de part et d'autre de la brèche ; une charrette de sel abandonnée ; des îlots dans l'eau.",
    "grille": [
        row(".", "0-6:o 7-14:~ 15-23:o"),
        row(".", "0-4:o 1:# 5-15:~ 18:# 22-23:o"),
        row(".", "0-4:o 5-15:~ 17:o 18:# 22-23:o"),
        row(".", "0-4:o 5-15:~ 22-23:o"),
        row(".", "0-5:o 6-19:~ 20-23:o"),
        row(".", "0-5:o 2:# 6-19:~ 20-23:o"),
        row(".", "0-4:o 5:# 6-9:o 10:# 11-12:~ 13:# 14-23:o"),
        row(".", "6-8:o 11-12:~"),
        row(".", "6-8:o"),
        row(".", "0-10:o 13-23:o"),
        row(".", "0:o 1-9:~ 10:o 13:o 14-22:~ 23:o"),
        row(".", "0:o 1-9:~ 10:o 13:o 14-22:~ 23:o"),
        row(".", "0:o 1:# 2:~ 7-9:~ 10:o 13:o 14-16:~ 21-22:~ 23:o"),
        row(".", "0:o 1-2:~ 7-9:~ 10:o 13:o 14-16:~ 18:# 21-22:~ 23:o"),
        row(".", "0:o 1-9:~ 10:o 13:o 14-16:~ 21-22:~ 23:o"),
        row(".", "0:o 1-9:~ 10:o 13:o 14-22:~ 23:o"),
    ],
    "zones": {"chaussée ouest": [0, 8], "près de la charrette": [9, 8], "bord de la brèche": [10, 7], "passage de la brèche": [11, 8], "chaussée est": [23, 8], "sentier du sud": [11, 12],
              "bout du sentier": [11, 15], "radeau": [4, 12], "îlot de l'arbre mort": [19, 12], "îlot de la hutte": [19, 3], "roselière": [2, 3], "eau du nord": [10, 3], "étang de l'est": [16, 11]},
    "decor": [
        ("chaussée de grosses pierres claires, d'ouest en est", [[0, 7, 23, 8]], "la vieille route du sel ; trois mètres de large"),
        ("brèche dans la chaussée, l'eau passe au travers", [[11, 7, 12, 7]], "il ne reste que la moitié sud de la route : on y passe un par un"),
        ("deux torches plantées de part et d'autre de la brèche", [[10, 6, 10, 6], [13, 6, 13, 6]], "allumées par quelqu'un : personne n'habite ici"),
        ("charrette de sel abandonnée, quatre sacs blancs dessus", [[6, 7, 8, 8]], "abri ; les sacs sont lourds ; les brancards sont vides, pas de bête"),
        ("panneau de bois noirci au bord de la route", [[5, 6, 5, 6]], "on y lisait un nom : il a été gratté au couteau"),
        ("sentier dallé qui part vers le sud entre deux étangs", [[11, 9, 12, 15]], "vers les salines"),
        ("radeau de planches amarré à un pieu", [[3, 12, 6, 13]], "on peut le détacher et le pousser à la perche"),
        ("îlot de sable, une hutte de branches, des planches", [[16, 1, 21, 3]], "un abri de saunier, vide ; on y voit la chaussée"),
        ("îlot de vase, un arbre mort", [[17, 12, 20, 14]], ""),
        ("roseaux hauts comme un homme", [[0, 0, 6, 6], [14, 6, 23, 6], [0, 9, 10, 9], [13, 9, 23, 9], [10, 10, 10, 15], [13, 10, 13, 15]], "on s'y cache ; on y avance à demi-vitesse"),
        ("eau immobile et noire du marais", [[5, 0, 19, 5], [1, 10, 9, 15], [14, 10, 22, 15]], "un mètre de fond et de la vase : on y marche à demi-vitesse"),
    ],
}

fair = [row("#") for _ in range(ROWS)]
fair[3] = row(".", "0-5:# 6-7:o 9:o 10-13:# 14-15:o 17-19:~ 20-23:#")
fair[4] = row(".", "0-6:# 9:o 10:# 13:# 14-15:o 17-19:~ 20-23:#")
fair[5] = row(".", "0:# 2-3:# 4-6:~ 17-19:~ 22-23:#")
fair[6] = row(".", "0:# 2-3:# 4-6:~ 9:o 14:o 17-19:~ 21-23:#")
fair[7] = row(".", "0-3:# 4-6:~ 10-14:o 17-19:~ 21-23:#")
fair[8] = row(".", "0-1:# 4-6:~ 10:o 11-13:x 14:o 17-19:~ 22-23:#")
fair[9] = row(".", "0-1:# 4-6:~ 10:o 11-13:x 14:o 22-23:#")
fair[10] = row(".", "0-1:# 2:o 4-6:~ 10-14:o 18-19:~ 21:o 22-23:#")
fair[11] = row(".", "0:# 4-6:~ 18-19:~ 22-23:#")
fair[12] = row(".", "0:# 1-2:o 4-6:~ 16:o 18-19:~ 22-23:#")
fair[13] = row(".", "0:# 4-10:~ 13-19:~ 22-23:#")
fair[14] = row(".", "0:# 4-10:~ 13-19:~ 22-23:#")
fair[15] = row(".", "0:# 4-19:~ 22-23:#")
MAPS["foire_aux_sels"] = {
    "image": "map_foire_aux_sels.jpg", "sombre": True, "arrivee": "ponton sud",
    "description": "La place de la Foire aux Sels, vue de haut, de nuit : un grand plancher sur pilotis éclairé de lanternes, un puits rond à margelle de pierre en son centre, la maison du poids au nord sous son auvent, "
                   "des tas de sel, des paniers et des barriques, des canaux d'eau sombre de chaque côté, une passerelle vers le quai de l'est, un petit ponton au sud.",
    "grille": fair,
    "zones": {"ponton sud": [11, 14], "place, côté sud": [11, 12], "devant le puits": [12, 6], "margelle du puits": [12, 10], "seuil de la maison du poids": [11, 5], "sous l'auvent": [12, 4],
              "place, côté ouest": [8, 8], "place, côté est": [16, 8], "estrade des enchères": [9, 11], "passerelle": [18, 9], "quai de l'est": [20, 11], "quai de l'ouest": [2, 11],
              "tas de sel": [15, 12], "paniers du nord": [8, 4], "canal de l'ouest": [5, 10], "canal de l'est": [18, 12]},
    "decor": [
        ("puits rond à margelle de pierre, au centre de la place", [[10, 7, 14, 10]], "personne n'y puise et personne ne dit son nom ; la margelle porte une inscription martelée ; qui y tombe descend de douze mètres dans la saumure"),
        ("gueule du puits, de l'eau très loin en bas", [[11, 8, 13, 9]], "le vide : une chute de douze mètres dans l'eau (deux dés six)"),
        ("maison du poids : une halle de bois à auvent, un banc sous le porche", [[10, 0, 13, 4]], "là où la Peseuse tient ses registres ; sa cave donne sur les vieilles galeries de sel"),
        ("deux lanternes posées de part et d'autre du puits", [[9, 6, 9, 6], [14, 6, 14, 6]], ""),
        ("paniers de sel gris et barriques, au nord de la place", [[6, 3, 7, 3], [9, 3, 9, 4], [14, 3, 15, 4]], "on peut s'y cacher ou grimper dessus"),
        ("sacs de sel blancs, au sud-est de la place", [[16, 12, 16, 12]], ""),
        ("grand plancher de la place, planches mouillées", [[7, 5, 17, 12]], "là où se tient la foire : étals démontés le soir, on y vend aux enchères"),
        ("passerelle de bois vers le quai de l'est", [[17, 9, 19, 9]], "étroite : un seul de front"),
        ("petit ponton au sud, deux marches", [[11, 13, 12, 14]], "là où accostent les barques des sauniers"),
        ("quais de planches à l'ouest et à l'est, caisses et paniers", [[1, 5, 3, 15], [20, 5, 21, 15]], ""),
        ("grandes meules de sel blanc ficelées", [[0, 3, 3, 7], [17, 0, 18, 2], [21, 6, 21, 7]], "hautes comme deux hommes : on ne passe pas, on peut y grimper (Athlétisme difficulté 12)"),
        ("canaux d'eau sombre", [[4, 5, 6, 15], [17, 3, 19, 8], [18, 10, 19, 15], [4, 13, 19, 15]], "deux mètres de fond : on y nage"),
        ("maisons de bois sur pilotis, toits d'ardoise", [[0, 0, 23, 2], [0, 7, 1, 15], [22, 3, 23, 15]], "fermées pour la nuit"),
    ],
}

cave = []
for y in range(ROWS):
    line = ""
    for x in range(COLS):
        cx, cy = x * 64 + 32, y * 64 + 32
        room = ((cx - 790) / 640) ** 2 + ((cy - 540) / 470) ** 2
        pool = ((cx - 765) / 215) ** 2 + ((cy - 600) / 205) ** 2
        line += "#" if room > 1 else "~" if pool < .5 else "o" if pool < 1.05 else "."
    cave.append(line)
block = lambda x0, y0, x1, y1: [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
put(cave, "#", *block(7, 0, 9, 5), *block(14, 0, 16, 4), *block(3, 3, 5, 9), *block(19, 6, 20, 9), *block(19, 10, 20, 11), *block(15, 13, 16, 15), *block(1, 10, 4, 14))      # the salt pillars
put(cave, ".", *block(5, 1, 6, 4), *block(0, 5, 2, 9), *block(10, 0, 13, 2), *block(18, 1, 19, 4))                                                                    # the galleries that leave
put(cave, "o", (9, 3), (10, 3), (5, 6), (6, 6), (5, 7), (6, 7), (17, 4), (16, 8), (6, 11), *block(7, 13, 9, 14), *block(16, 11, 19, 13), (3, 10), (4, 10), (4, 11), (5, 11))
MAPS["puits_sans_nom"] = {
    "image": "map_puits_sans_nom.jpg", "sombre": True, "arrivee": "galerie de l'est",
    "description": "La salle du puits, vue de haut : une grande caverne de sel blanc sous la place, de gros piliers de sel, un bassin rond de saumure sombre dans une margelle de blocs, et au-dessus de lui la corde et le seau "
                   "qui pendent du puits ; des galeries noires s'ouvrent au nord, à l'ouest et à l'est ; des caisses, des tonneaux, un treuil de bois, une rampe de sel.",
    "grille": cave,
    "zones": {"galerie de l'est": [18, 2], "galerie du nord": [11, 1], "galerie de l'ouest": [1, 7], "galerie du nord-ouest": [5, 2], "pied de la corde": [12, 5], "margelle": [12, 6],
              "dans la saumure": [12, 9], "près du treuil": [5, 12], "tonneaux": [10, 13], "rampe de sel": [17, 12], "blocs de sel": [7, 7], "pied de l'échelle": [18, 8], "fond de la salle": [12, 14]},
    "decor": [
        ("bassin rond de saumure sombre, au centre", [[10, 7, 14, 11]], "froide, un mètre cinquante de fond ; ce qui dort au fond du pays affleure ici"),
        ("margelle de gros blocs de sel blanc", [[8, 6, 15, 12]], "haute comme la taille ; terrain difficile ; une brèche au sud"),
        ("corde et seau qui pendent du puits, loin au-dessus", [[11, 3, 12, 6]], "la voix de la place descend par là ; on peut y grimper (Athlétisme difficulté 13, douze mètres)"),
        ("gros piliers de sel gris", [[7, 0, 9, 5], [14, 0, 16, 4], [3, 3, 5, 9], [19, 6, 20, 9], [19, 10, 20, 11], [15, 13, 16, 15], [1, 10, 4, 14]], "ils portent la place ; abri total"),
        ("treuil de bois à manivelle, au pied du pilier sud-ouest", [[3, 10, 5, 11]], "il descend la dalle qui ferme le puits d'en bas : deux actions, ou une avec un test de Force difficulté 13"),
        ("tonneaux de saumure debout", [[7, 13, 9, 14]], "abri ; percés, ils rendent le sol glissant"),
        ("caisses et blocs de sel taillés", [[9, 3, 10, 3], [5, 6, 6, 7], [17, 4, 17, 4], [16, 8, 16, 8], [6, 11, 6, 11]], "abri bas"),
        ("rampe de sel taillée, au sud-est, une lanterne posée dessus", [[16, 11, 19, 13]], "monte vers une niche ; terrain difficile"),
        ("échelle de bois contre le pilier de l'est", [[19, 7, 20, 8]], "monte à une corniche à trois mètres : un bon poste de tir"),
        ("galeries noires qui s'ouvrent dans la paroi", [[10, 0, 13, 2], [0, 5, 2, 9], [5, 1, 6, 4], [18, 1, 19, 4]], "celle de l'est vient des vieilles galeries ; celle du nord monte à la cave de la maison du poids"),
        ("sol de sel blanc craquelé", [[2, 1, 21, 14]], ""),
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

# ---- the country of the chapter, laid on web/art/monde_mares_grises.jpg ----
WORLD = {
    "nom": "Les Mares-Grises", "image": "/static/art/monde_mares_grises.jpg", "aventures": ["trois-vagues-3-la-foire-aux-sels"],
    "lieux": {
        "debarcadere": {"nom": "Le Débarcadère", "x": .14, "y": .85, "genre": "village", "note": "le bout de la vieille route du sel, là où la chaussée entre dans l'eau"},
        "selgris": {"nom": "Sel-Gris", "x": .52, "y": .40, "genre": "ville", "note": "le bourg de la Foire aux Sels, sur pilotis ; son puits n'a pas de nom qu'on dise"},
        "salines": {"nom": "Les Salines", "x": .62, "y": .64, "genre": "village", "note": "les bassins où les sauniers font le sel ; presque tous doivent de l'argent à la Peseuse"},
        "herons": {"nom": "L'Île aux Hérons", "x": .11, "y": .55, "genre": "ruine", "note": "une île d'arbres morts ; le vieux Gweltaz y vit seul depuis qu'il a rendu sa charge de peseur"},
        "chapelle": {"nom": "Chapelle des Noyés", "x": .75, "y": .19, "genre": "abbaye", "note": "une chapelle de marais, au nord-est ; la route des Monts-Chauves y passe"},
        "bac": {"nom": "Le Bac", "x": .93, "y": .46, "genre": "danger", "note": "une digue de planches vers l'est ; au-delà, les collines, puis la montagne"},
    },
    "routes": [
        {"id": "debarcadere-selgris", "de": "debarcadere", "a": "selgris", "jours": 1, "genre": "route", "trace": [[.24, .76], [.36, .62], [.44, .50]], "note": "la chaussée noyée : on la suit à gué par endroits"},
        {"id": "selgris-salines", "de": "selgris", "a": "salines", "jours": 1, "genre": "sentier", "trace": [[.58, .52]], "note": "une heure par les digues"},
        {"id": "debarcadere-herons", "de": "debarcadere", "a": "herons", "jours": 1, "genre": "mer", "trace": [[.17, .72]], "note": "en barque ou sur un radeau"},
        {"id": "selgris-chapelle", "de": "selgris", "a": "chapelle", "jours": 1, "genre": "route", "trace": [[.62, .33], [.69, .26]], "note": "une digue de planches"},
        {"id": "selgris-bac", "de": "selgris", "a": "bac", "jours": 1, "genre": "route", "trace": [[.70, .42], [.82, .44]]},
        {"id": "chapelle-bac", "de": "chapelle", "a": "bac", "jours": 1, "genre": "sentier", "trace": [[.86, .30]]},
    ],
    "cartes": {
        "sauniere": {"nom": "Carte de la saunière", "aspect": "un carré de toile cirée où Nolwenn a tracé au charbon les digues sûres",
                     "lieux": ["debarcadere", "selgris", "salines", "herons"], "routes": ["debarcadere-selgris", "selgris-salines", "debarcadere-herons"],
                     "note": "Les digues qui tiennent encore, et une croix sur celles qui se sont noyées cet hiver."},
        "peseur": {"nom": "Registre du vieux peseur", "aspect": "un cahier relié de peau de poisson, des colonnes de poids et, sur la dernière page, un chemin dessiné",
                   "lieux": ["chapelle", "bac"], "routes": ["selgris-chapelle", "selgris-bac", "chapelle-bac"],
                   "note": "La route des Monts-Chauves, et une phrase : « Le troisième se chante là-haut. Qu'on ne l'apprenne à personne. »",
                   "faux": "le registre donne le Bac pour ouvert ; le passeur est mort cet hiver et le bac est coulé : il faut passer par la Chapelle des Noyés"},
    },
    "depart": {"lieu": "debarcadere", "cartes": []},
}
for r in WORLD["routes"]:
    assert r["de"] in WORLD["lieux"] and r["a"] in WORLD["lieux"], r
for c in WORLD["cartes"].values():
    assert all(p in WORLD["lieux"] for p in c["lieux"]) and all(any(r["id"] == x for r in WORLD["routes"]) for x in c["routes"]), c["nom"]
(ROOT / "data" / "monde" / "mares-grises.json").write_text(json.dumps(WORLD, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("world:", len(WORLD["lieux"]), "places,", len(WORLD["routes"]), "roads,", len(WORLD["cartes"]), "maps")
