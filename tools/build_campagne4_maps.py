"""The places of the campaign "Les Trois Vagues", chapter 4 (Le Chant des Monts-Chauves): movement grid, zones and scenery of each painted map,
written by hand from the picture (24 x 16 squares of 1.5 m), and the country of the chapter (data/monde/monts-chauves.json).
Usage: python tools/build_campagne4_maps.py     then python tools/build_map_objects.py"""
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


MAPS = {}

MAPS["pont_de_corde"] = {
    "image": "map_pont_de_corde.jpg", "sombre": False, "arrivee": "sentier de l'ouest",
    "description": "Le pont de corde, vu de haut, par un jour froid : une gorge profonde coupe l'image du nord au sud, un torrent blanc très loin en bas ; un seul pont de planches et de cordes la traverse d'ouest en est, "
                   "amarré à quatre poteaux ; à l'ouest un sentier muletier entre des névés ; à l'est une cabane de péage en pierre au toit d'ardoise, un tas de bûches, un feu de camp, le sentier qui repart vers le nord-est.",
    "grille": [
        row(".", "1:# 3:# 4-18:x 21:#"),
        row(".", "4-18:x 23:#"),
        row(".", "4-18:x 23:#"),
        row(".", "2-18:x 23:#"),
        row(".", "2:o 3-16:x 18:# 23:#"),
        row(".", "6-16:x"),
        row(".", "6-16:x 20-23:#"),
        row(".", "20-23:#"),
        row(".", "20-23:#"),
        row(".", "6-16:x 20-23:#"),
        row(".", "6-17:x 21:# 22:o"),
        row(".", "5-18:x"),
        row(".", "4-19:x"),
        row(".", "4-20:x"),
        row(".", "4-21:x"),
        row(".", "3-22:x"),
    ],
    "zones": {"sentier de l'ouest": [0, 7], "tête de pont ouest": [5, 7], "milieu du pont": [11, 8], "tête de pont est": [17, 8], "devant la cabane": [19, 9], "feu des péagers": [20, 12],
              "sentier du nord-est": [20, 0], "replat de l'ouest": [1, 1], "névé du sud-ouest": [1, 13], "rocher de l'est": [19, 4], "bord de la gorge, côté est": [17, 5]},
    "decor": [
        ("pont de planches et de cordes, d'une rive à l'autre", [[6, 7, 16, 8]], "dix-huit mètres de long, deux de front ; il bouge : courir dessus demande un test de Dextérité (Acrobaties) difficulté 10 ou l'on tombe À terre ; "
                                                                             "ses quatre cordes porteuses peuvent être coupées (deux de chaque côté, classe d'armure 11, 8 points de vie chacune)"),
        ("gorge, un torrent blanc très loin en bas", [[6, 0, 16, 6], [6, 9, 16, 15], [4, 0, 5, 3], [17, 0, 18, 3], [4, 12, 5, 15], [17, 11, 20, 15]], "le vide : trente mètres de chute dans l'eau glacée (dix dés six) ; "
                                                                                                                                              "qui tombe du pont se rattrape aux cordes avec un jet de sauvegarde de Dextérité difficulté 13"),
        ("quatre poteaux d'amarrage cerclés de fer", [[5, 7, 5, 8], [17, 7, 17, 8]], "là où tiennent les cordes porteuses"),
        ("cabane de péage en pierre, toit d'ardoise", [[20, 6, 23, 9]], "une seule pièce, deux paillasses, une porte côté pont ; on peut monter sur le toit (Athlétisme difficulté 10)"),
        ("tas de bûches contre la cabane", [[22, 10, 22, 10]], "abri bas"),
        ("feu de camp dans un cercle de pierres", [[21, 11, 21, 11]], ""),
        ("gros rochers ronds", [[18, 4, 18, 4], [21, 0, 21, 0], [3, 0, 3, 0]], "abri total"),
        ("sapin", [[23, 1, 23, 4]], ""),
        ("arbre mort", [[1, 0, 1, 0]], ""),
        ("sentier muletier, terre et herbe jaune", [[0, 5, 5, 9], [17, 4, 20, 9], [19, 0, 22, 3]], ""),
        ("névés, vieille neige dure", [[0, 0, 3, 4], [0, 10, 5, 15], [17, 9, 23, 15]], ""),
    ],
}

village = [row("#") for _ in range(ROWS)]
village[4] = row("#", "11-12:.")
village[5] = row("#", "7-15:. 16:o")
village[6] = row("#", "6-17:.")
village[7] = row("#", "6-16:.")
village[8] = row("#", "5-16:. 6:o")
village[9] = row("#", "4-16:. 16:o")
village[10] = row("#", "2-17:. 3:o")
village[11] = row("#", "3-18:. 19:o")
village[12] = row("#", "4-20:.")
village[13] = row("#", "5-19:.")
village[14] = row("#", "7-17:.")
village[15] = row("#", "8-15:.")
MAPS["haut_corn"] = {
    "image": "map_haut_corn.jpg", "sombre": True, "arrivee": "chemin muletier",
    "description": "La place de Haut-Corn, vue de haut, à la tombée de la nuit, la veille de la fête : un creux abrité entre des talus de neige et de sapins, un grand feu au centre, quatre longues tables dressées autour, "
                   "des lanternes et des branches de sapin dessus ; au nord la chapelle et la maison commune, à l'ouest la maison de Mamm Goz, à l'est l'auberge ; des caisses, un tonneau.",
    "grille": village,
    "zones": {"chemin muletier": [11, 15], "près du feu": [12, 11], "porche de la chapelle": [11, 5], "porte de la chapelle": [12, 4], "table des bergers": [8, 8], "table des carriers": [15, 8],
              "table de la chapelle": [9, 13], "table des anciens": [14, 13], "seuil de Mamm Goz": [5, 9], "seuil de l'auberge": [16, 10], "cabane du sonneur": [7, 5], "tonneau de cidre": [15, 5],
              "caisses de l'est": [18, 12], "bas de la place": [11, 14]},
    "decor": [
        ("grand feu de la veille, au centre de la place", [[10, 8, 13, 10]], "il brûle toute la nuit avant la fête ; on y voit clair à dix mètres ; terrain difficile, et un dé six de feu pour qui le traverse"),
        ("quatre longues tables dressées, lanternes et branches de sapin", [[8, 6, 10, 7], [13, 6, 15, 7], [8, 11, 10, 12], [13, 11, 15, 12]], "une par chœur et une pour les anciens : on y répète ce soir"),
        ("chapelle de pierre, porche ouvert, clocheton vide", [[10, 0, 13, 4]], "le clocheton n'a jamais eu de cloche : ici on appelle les gens avec le grand cor ; le chœur de la chapelle y répète"),
        ("maison commune, toit d'ardoise", [[7, 0, 10, 4]], "fermée ; c'est là que loge le Chantre"),
        ("cabane du sonneur de cor", [[6, 3, 7, 4]], "le cor n'y est plus : on l'a monté au col pour la fête"),
        ("maison de Mamm Goz", [[1, 4, 5, 9]], "la plus vieille bergère du pays ; une lanterne au-dessus de la porte"),
        ("auberge du Corn", [[17, 6, 23, 10]], "une salle basse ; les muletiers y dorment"),
        ("tonneau de cidre et tabouret", [[16, 4, 16, 5]], ""),
        ("caisses de la fête", [[6, 8, 6, 8], [3, 9, 3, 10], [16, 9, 16, 9], [19, 11, 19, 11], [13, 4, 13, 4]], "des bols, des chandelles, des rubans ; abri bas"),
        ("talus de roche et de neige, sapins", [[0, 0, 6, 3], [14, 0, 23, 5], [0, 10, 2, 15], [20, 11, 23, 15]], "on ne passe pas ; on peut y grimper (Athlétisme difficulté 12) et voir toute la place"),
        ("place de terre battue, plaques de neige", [[2, 5, 20, 15]], ""),
    ],
}

organ = [row("#") for _ in range(ROWS)]
organ[6] = row("#", "8:. 11-12:. 15:.")
organ[7] = row("#", "8:o 11-12:o 15:o")
organ[8] = row("#", "5-6:. 8-9:o 10-13:. 14-15:o")
organ[9] = row("#", "5:. 6:o 7-16:. 17:o")
organ[10] = row("#", "5-17:. 11-12:#")
organ[11] = row("#", "5-17:. 11-12:#")
organ[12] = row("#", "5-17:.")
organ[13] = row("#", "5-17:.")
organ[14] = row("#", "6-17:. 10:o 14-17:o")
organ[15] = row("#", "6-17:. 14-17:o")
MAPS["orgue_de_pierre"] = {
    "image": "map_orgue_de_pierre.jpg", "sombre": True, "arrivee": "sentier du col",
    "description": "L'Orgue de pierre, vu de haut, de nuit, sous la neige : au col, un cirque de colonnes de basalte hautes comme des tours, serrées comme des tuyaux d'orgue ; entre elles, cinq niches en ogive fermées "
                   "de portes de bois, des marches devant chacune ; trois veilleuses brûlent devant les bouches de l'ouest, du milieu et de l'est ; au centre d'un sol de dalles à six côtés, une pierre levée gravée ; "
                   "près de l'entrée, le chevalet du grand cor.",
    "grille": organ,
    "zones": {"sentier du col": [8, 15], "pied de la pierre levée": [11, 13], "devant la pierre levée": [12, 9], "bouche de l'ouest": [5, 8], "bouche du milieu": [11, 6], "bouche de l'est": [17, 9],
              "niche du nord-ouest": [8, 6], "niche du nord-est": [15, 6], "marches de l'ouest": [8, 8], "marches de l'est": [14, 8], "chevalet du cor": [10, 13], "névé": [15, 14],
              "dalles de l'ouest": [6, 12], "dalles de l'est": [16, 12]},
    "decor": [
        ("colonnes de basalte, hautes de vingt mètres", [[0, 0, 23, 5], [0, 6, 4, 15], [18, 6, 23, 15], [7, 6, 7, 8], [9, 6, 10, 7], [13, 6, 14, 7], [16, 6, 16, 8]], "les tuyaux de l'orgue : le vent y passe par les bouches et en sort en notes graves ; "
                                                                                                                                                       "on y grimpe (Athlétisme difficulté 15)"),
        ("bouche de l'ouest, une veilleuse devant", [[5, 8, 6, 9]], "une niche profonde ; son conduit monte dans la falaise ; le chœur des bergers s'y tient"),
        ("bouche du milieu, une veilleuse sur les marches", [[11, 6, 12, 7]], "la plus haute ; le chœur de la chapelle s'y tient"),
        ("bouche de l'est, une veilleuse devant", [[17, 9, 17, 10]], "la plus étroite ; le chœur des carriers s'y tient"),
        ("niches du nord-ouest et du nord-est, portes closes", [[8, 6, 8, 7], [15, 6, 15, 7]], "muettes depuis toujours : leurs conduits sont éboulés ; on peut s'y abriter du vent"),
        ("marches de pierre devant les niches", [[8, 7, 9, 8], [11, 7, 12, 7], [14, 8, 15, 8], [6, 9, 6, 9], [17, 9, 17, 9]], "terrain difficile"),
        ("pierre levée gravée, sur un socle rond", [[11, 9, 12, 12]], "trois strophes martelées, illisibles à l'œil ; abri total ; c'est d'ici que le Chantre bat la mesure"),
        ("chevalet de bois du grand cor", [[10, 13, 10, 15]], "le cor des bergers, long de trois mètres, y est posé pour la fête ; souffler dedans est une action"),
        ("tronc couché sous la neige", [[15, 15, 16, 15]], "abri bas"),
        ("névé, neige fraîche", [[14, 14, 17, 15]], "terrain difficile"),
        ("sol de dalles de basalte à six côtés", [[5, 8, 17, 15]], "verglacé par endroits"),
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

# ---- the country of the chapter, laid on web/art/monde_monts_chauves.jpg ----
WORLD = {
    "nom": "Les Monts-Chauves", "image": "/static/art/monde_monts_chauves.jpg", "aventures": ["trois-vagues-4-le-chant-des-monts-chauves"],
    "lieux": {
        "chapelle": {"nom": "Chapelle des Noyés", "x": .60, "y": .77, "genre": "abbaye", "note": "là où finissent les marais ; le sentier muletier y commence à monter"},
        "pont": {"nom": "Le Pont de corde", "x": .67, "y": .62, "genre": "danger", "note": "le seul passage sur la gorge du Hurleur ; on y paie un péage depuis cet automne"},
        "hautcorn": {"nom": "Haut-Corn", "x": .63, "y": .50, "genre": "village", "note": "un village de bergers et de carriers sous le col ; on y fredonne un air dont personne ne chante les paroles"},
        "ardoisieres": {"nom": "Les Ardoisières", "x": .86, "y": .52, "genre": "village", "note": "la carrière d'ardoise ; les carriers y dorment en semaine"},
        "bergeries": {"nom": "Les Bergeries hautes", "x": .50, "y": .58, "genre": "village", "note": "des enclos de pierre sèche sur l'autre rive du torrent ; vides l'hiver, sauf une"},
        "orgue": {"nom": "L'Orgue de pierre", "x": .75, "y": .30, "genre": "ruine", "note": "au col, une falaise de colonnes de basalte où le vent joue ; la fête du solstice s'y tient"},
        "descente": {"nom": "La Descente", "x": .91, "y": .23, "genre": "route", "note": "au-delà du col, la route tombe vers la plaine et Port-Lumineux"},
    },
    "routes": [
        {"id": "chapelle-pont", "de": "chapelle", "a": "pont", "jours": 1, "genre": "sentier", "trace": [[.70, .74], [.71, .68]], "note": "le sentier muletier, en lacets"},
        {"id": "pont-hautcorn", "de": "pont", "a": "hautcorn", "jours": 1, "genre": "sentier", "trace": [[.66, .57]], "note": "une demi-journée"},
        {"id": "hautcorn-ardoisieres", "de": "hautcorn", "a": "ardoisieres", "jours": 1, "genre": "sentier", "trace": [[.74, .53]], "note": "le chemin des carriers"},
        {"id": "hautcorn-bergeries", "de": "hautcorn", "a": "bergeries", "jours": 1, "genre": "sentier", "trace": [[.57, .53]], "note": "par le gué"},
        {"id": "hautcorn-orgue", "de": "hautcorn", "a": "orgue", "jours": 1, "genre": "sentier", "trace": [[.67, .42], [.71, .35]], "note": "deux heures de montée raide"},
        {"id": "bergeries-orgue", "de": "bergeries", "a": "orgue", "jours": 1, "genre": "sentier", "trace": [[.56, .44], [.66, .34]], "note": "la sente des bergers, par la crête"},
        {"id": "orgue-descente", "de": "orgue", "a": "descente", "jours": 1, "genre": "route", "trace": [[.83, .27]], "note": "la route de Port-Lumineux"},
    ],
    "cartes": {
        "bergere": {"nom": "Corde à nœuds de Mamm Goz", "aspect": "une cordelette de laine où chaque nœud est un lieu et chaque brin une sente : la carte des bergers qui ne savent pas lire",
                    "lieux": ["hautcorn", "bergeries", "orgue", "ardoisieres"], "routes": ["hautcorn-bergeries", "hautcorn-orgue", "bergeries-orgue", "hautcorn-ardoisieres"],
                    "note": "Les sentes des bêtes, et la sente de la crête, que les gens d'en bas ne connaissent pas : elle arrive à l'Orgue par-derrière."},
        "chantre": {"nom": "Carnet du Chantre", "aspect": "un carnet de musique relié de toile, des portées à l'encre, et sur la dernière page un itinéraire d'une écriture soignée",
                    "lieux": ["pont", "orgue", "descente"], "routes": ["pont-hautcorn", "orgue-descente"],
                    "note": "La route du col et la descente vers Port-Lumineux, avec une adresse : « Hôtel de la Prévôté, quai des Fanaux. »",
                    "faux": "le carnet compte un jour du col à Port-Lumineux ; il en faut trois à pied : le Chantre devait être attendu au col par une voiture"},
    },
    "depart": {"lieu": "chapelle", "cartes": []},
}
for r in WORLD["routes"]:
    assert r["de"] in WORLD["lieux"] and r["a"] in WORLD["lieux"], r
for c in WORLD["cartes"].values():
    assert all(p in WORLD["lieux"] for p in c["lieux"]) and all(any(r["id"] == x for r in WORLD["routes"]) for x in c["routes"]), c["nom"]
(ROOT / "data" / "monde" / "monts-chauves.json").write_text(json.dumps(WORLD, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("world:", len(WORLD["lieux"]), "places,", len(WORLD["routes"]), "roads,", len(WORLD["cartes"]), "maps")
