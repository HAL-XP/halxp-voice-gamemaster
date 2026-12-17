"""The places of the campaign "Les Trois Vagues", chapter 2 (Le Silence de l'Abbaye): movement grid, zones and scenery of each painted map,
written by hand from the picture (24 x 16 squares of 1.5 m, same letters as tools/build_campagne_maps.py), and the country of the chapter
(data/monde/bois-muet.json): places and roads laid on the painted view by looking at it.
Usage: python tools/build_campagne2_maps.py"""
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

MAPS["gue_du_bois"] = {
    "image": "map_gue_du_bois.jpg", "sombre": False, "arrivee": "route ouest",
    "description": "Le gué du Bois-Muet, vu de haut, un après-midi gris : une rivière claire coule du nord au sud entre des berges de gros galets, une chaussée de pierres plates la traverse d'ouest en est, "
                   "un chemin de terre y mène des deux côtés, de grands hêtres ferment le haut et le bas de l'image.",
    "grille": [
        row(".", "0-3:# 5-6:# 8:# 10-11:o 12-14:~ 15-16:o 17-23:#"),
        row(".", "0-2:# 5-6:# 10-11:o 12-14:~ 15-16:o 17-23:#"),
        row(".", "1-2:# 6:# 10-11:o 12-14:~ 15-16:o 18-22:#"),
        row(".", "1-2:# 9-10:o 11-14:~ 15-16:o 19-21:#"),
        row(".", "1:# 9:o 10-14:~ 15-16:o 19-21:#"),
        row(".", "4-5:o 9:o 10-13:~ 14-16:o 19-21:#"),
        row(".", "4-5:o 9:o 10-13:~ 14-16:o"),
        row("."),
        row(".", "4-6:o 20-21:#"),
        row(".", "0:# 4-5:o 8-16:~ 20-21:#"),
        row(".", "0-1:# 3-8:o 9-15:~ 16-17:o 20-21:#"),
        row(".", "0-2:# 3-7:o 8-16:~ 17-18:o 21-23:#"),
        row(".", "0-2:# 3-16:~ 17-18:o 20-23:#"),
        row(".", "0-3:# 4-6:~ 7-12:o 13-17:~ 18-19:o 20-23:#"),
        row(".", "0-3:# 4-5:o 8-9:# 13-17:~ 18:o 19-23:#"),
        row(".", "0-3:# 4-5:o 8-9:# 12:o 13-17:~ 18-23:#"),
    ],
    "zones": {"route ouest": [0, 7], "près de la caisse": [6, 6], "croix du gué": [8, 5], "entrée du gué": [9, 7], "milieu du gué": [12, 7], "rive est": [17, 7], "sous le vieux chêne": [18, 5],
              "souche": [19, 9], "tronc couché": [5, 8], "route est": [23, 7], "amont": [12, 2], "aval": [12, 11], "sous-bois ouest": [3, 3], "îlot du sud": [10, 14]},
    "decor": [
        ("chaussée de pierres plates et de galets qui traverse la rivière", [[8, 7, 16, 8]], "le gué : on y passe à pied sec ; de part et d'autre l'eau monte à la taille"),
        ("chemin de terre, de l'ouest vers le gué puis vers l'est", [[0, 6, 8, 8], [16, 7, 23, 8]], "la route de la côte à l'abbaye"),
        ("caisse de bois cerclée, tombée du bât, des paquets ficelés autour", [[4, 5, 5, 6]], "la charge du mulet de l'abbaye : des cierges ; on peut s'abriter derrière"),
        ("petite croix de bois plantée au bord du chemin", [[8, 4, 8, 4]], "une croix de voyageurs ; un bout d'étoffe y est noué"),
        ("tronc couché ficelé d'une corde, au bord de la route", [[4, 8, 6, 9]], "abri bas ; on peut l'enjamber"),
        ("vieux chêne aux racines énormes, sur la rive est", [[19, 2, 21, 5]], "on peut y grimper (Athlétisme, difficulté 10) : c'est là que se cache le frère Josse"),
        ("souche large comme une table, une cognée plantée dedans", [[20, 8, 21, 10]], "abri pour une personne"),
        ("gros galets gris des berges", [[9, 0, 11, 6], [14, 0, 16, 6], [3, 10, 8, 11], [16, 10, 19, 13]], "terrain difficile, glissant"),
        ("la rivière, claire et froide", [[10, 0, 14, 6], [8, 9, 16, 12], [4, 13, 6, 13], [13, 13, 17, 15]], "peu profonde : on y marche à demi-vitesse, on n'y nage pas"),
        ("îlot de galets et d'herbe, au sud", [[6, 13, 12, 15]], ""),
        ("grands hêtres, troncs et racines", [[0, 0, 8, 4], [17, 0, 23, 2], [0, 9, 3, 15], [19, 11, 23, 15]], "on ne passe pas entre les troncs serrés"),
        ("herbe et fougères des deux rives", [[2, 2, 9, 9], [16, 3, 23, 10]], ""),
    ],
}

abbey = [row(".") for _ in range(ROWS)]
for y in (1, 2, 13, 14):
    abbey[y] = row(".", "1-22:#")
for y in range(3, 13):
    abbey[y] = row(".", "1-2:# 21-22:#")
put(abbey, "#", (10, 0), (11, 0), (12, 0), (13, 0))                                          # the bell tower, over the church porch
put(abbey, ".", (11, 1), (12, 1), (11, 2), (12, 2), (11, 13), (12, 13), (11, 14), (12, 14))  # the church porch to the north, the gate and its steps to the south
# the west rooms: the scriptorium (closed, its door at row 4), the chapter room (open at row 7), the library (open on the gallery)
put(abbey, "#", *[(6, y) for y in (2, 3, 5, 6, 8, 9, 10)], *[(x, 6) for x in range(3, 6)], *[(x, 10) for x in range(3, 6)])
# the east rooms: the cellarer's counting room (closed, its door at row 4), the refectory (open at row 7), the guest room (open on the gallery)
put(abbey, "#", *[(17, y) for y in (2, 3, 5, 6, 8, 9, 10)], *[(x, 6) for x in range(18, 21)], *[(x, 10) for x in range(18, 21)])
put(abbey, "#", (19, 12))                                                                    # an old cupboard left in the guest room
put(abbey, "#", (11, 7), (12, 7), (11, 8), (12, 8))                                          # the well
MAPS["abbaye_cloitre"] = {
    "image": "map_abbaye_cloitre.jpg", "sombre": True, "arrivee": "porterie",
    "description": "L'Abbaye du Silence, vue de haut, toits ôtés, au crépuscule : un cloître carré dallé autour de deux carrés d'herbe et d'un puits rond, de gros murs gris tout autour, "
                   "des salles éclairées aux chandelles à l'ouest et à l'est, le porche de l'abbatiale au nord sous la tour, la porterie au sud.",
    "grille": abbey,
    "zones": {"porterie": [11, 15], "porche sud": [11, 12], "puits du cloître": [10, 8], "galerie ouest": [7, 8], "galerie est": [16, 8], "galerie nord": [9, 3], "scriptorium": [4, 4],
              "porte du scriptorium": [6, 4], "salle du chapitre": [4, 8], "bibliothèque": [4, 11], "devant le grand livre": [6, 12], "réfectoire": [19, 8], "salle des hôtes": [18, 11],
              "comptoir du cellérier": [19, 4], "porte du comptoir": [17, 4], "porche de l'abbatiale": [11, 3], "carré d'herbe ouest": [9, 6], "carré d'herbe est": [14, 10], "dehors, mur ouest": [0, 8]},
    "decor": [
        ("puits rond à margelle de pierre, deux cierges allumés de part et d'autre", [[11, 7, 12, 8]], "profond ; on y entend, très bas, un bourdon de bronze quand la cloche d'en bas vibre"),
        ("deux carrés d'herbe du cloître, des touffes de fleurs aux coins", [[8, 5, 10, 12], [13, 5, 15, 12]], ""),
        ("galeries dallées qui font le tour du cloître", [[7, 3, 16, 4], [7, 13, 16, 13], [7, 3, 7, 13], [16, 3, 16, 13], [11, 3, 12, 13]], "les moines y marchent sans un mot, les mains dans les manches"),
        ("scriptorium, pièce fermée au nord-ouest, éclairée de chandelles", [[3, 3, 5, 5]], "les copistes y travaillent jusqu'à complies ; les registres du cellérier n'y sont pas"),
        ("salle du chapitre, à l'ouest : un banc le long du mur", [[3, 7, 5, 9]], "les moines s'y réunissent après l'office, sans un mot, chacun son ardoise"),
        ("bibliothèque, au sud-ouest, ouverte sur la galerie", [[3, 11, 5, 12]], "la chronique de l'abbaye y est ouverte sur un lutrin ; elle parle de la Cloche Noyée à qui la lit vraiment"),
        ("comptoir du cellérier, petite pièce fermée au nord-est", [[18, 3, 20, 5]], "fermée à clé ; frère Anselme en porte la clé au cou"),
        ("réfectoire, à l'est", [[18, 7, 20, 9]], "on y mange en silence pendant qu'un frère lit"),
        ("salle des hôtes, au sud-est, ouverte sur la galerie", [[18, 11, 20, 12]], "là où dorment les voyageurs ; un vieux placard dans le coin"),
        ("porche de l'abbatiale, sous la tour : des marches et une porte de chêne", [[11, 0, 12, 2]], "l'église est au-delà ; l'escalier de la crypte s'ouvre sous la tour, derrière une grille"),
        ("tour du clocher, sans cloche", [[10, 0, 13, 3]], "le clocher est vide depuis toujours : l'abbaye n'a jamais sonné"),
        ("porterie : la grande porte du sud et ses marches", [[11, 13, 12, 15]], "frère Malo y accueille les voyageurs"),
        ("gros murs gris de l'abbaye", [[1, 1, 22, 2], [1, 14, 22, 14], [1, 1, 2, 14], [21, 1, 22, 14]], "trois mètres de haut ; on les escalade avec un test d'Athlétisme difficulté 15"),
        ("l'herbe sombre autour de l'abbaye", [[0, 0, 23, 0], [0, 15, 23, 15], [0, 0, 0, 15], [23, 0, 23, 15]], ""),
    ],
}

crypt = []
for y in range(ROWS):
    line = ""
    for x in range(COLS):
        cx, cy = x * 64 + 32, y * 64 + 32
        wall = ((cx - 768) / 610) ** 2 + ((cy - 520) / 470) ** 2
        pool = ((cx - 768) / 300) ** 2 + ((cy - 560) / 250) ** 2
        line += "#" if wall > 1 else "~" if pool < .5 else "o" if pool < 1.05 else "."
    crypt.append(line)
put(crypt, ".", (11, 0), (12, 0), (13, 0), (11, 1), (12, 1), (13, 1))                         # the stair and the door, to the north
put(crypt, "#", (11, 6), (12, 6), (11, 7), (12, 7), (11, 8), (12, 8), (11, 9), (12, 9))                                           # the bell, hanging just above the water
put(crypt, "#", (7, 2), (7, 3), (10, 1), (10, 2), (15, 1), (15, 2), (17, 3), (18, 3), (17, 4), (4, 5), (5, 5), (20, 8), (20, 9), (4, 11), (4, 12), (17, 14), (3, 8), (8, 14))      # tombs and plinths
MAPS["crypte_cloche"] = {
    "image": "map_crypte_cloche.jpg", "sombre": True, "arrivee": "bas de l'escalier",
    "description": "La crypte de la Cloche Noyée, vue de haut : une salle ronde aux murs épais, percés de niches, un bassin d'eau noire au centre dans une margelle de pierre, et, pendue juste au-dessus de l'eau, "
                   "une énorme cloche de bronze verdie ; des tombeaux dressés en cercle, des cierges au sol, des gargouilles de pierre accrochées aux murs, la porte et ses marches au nord.",
    "grille": crypt,
    "zones": {},          # filled below, once the round room is drawn
    "decor": [
        ("énorme cloche de bronze verdie, couverte de coquillages, pendue au-dessus du bassin", [[11, 8, 12, 9]], "la Cloche Noyée ; sa corde monte à un anneau de fer ; classe d'armure 17, on ne la brise pas d'un coup"),
        ("corde de la cloche, grosse comme le poignet", [[11, 5, 12, 7]], "la couper : une attaque contre une classe d'armure 11, 8 points de vie"),
        ("bassin d'eau noire, immobile", [[8, 6, 15, 11]], "un mètre de fond ; l'eau est salée, à vingt lieues de la mer"),
        ("margelle de pierre du bassin, haute comme le genou", [[7, 5, 16, 12]], "on monte dessus sans effort ; terrain difficile"),
        ("tombeaux de pierre dressés en cercle, gravés de visages", [[4, 2, 20, 14]], "les premiers abbés ; abri contre les tirs"),
        ("gargouilles de pierre accrochées au mur, sept, la gueule ouverte", [[2, 0, 22, 11]], "elles ne bougent pas tant que la cloche se tait"),
        ("niches vides dans le mur", [[3, 1, 21, 10]], "on peut s'y cacher, une personne par niche"),
        ("cierges de cire noire posés au sol, flamme bleue", [[5, 3, 19, 14]], "ils ne chauffent pas ; les souffler ne change rien au rite"),
        ("porte ferrée et marches, au nord", [[11, 0, 13, 1]], "l'escalier remonte sous la tour de l'abbatiale"),
        ("dalles mouillées, flaques", [[2, 1, 21, 14]], ""),
    ],
}
MAPS["crypte_cloche"]["zones"] = {"bas de l'escalier": [12, 2], "porte de la crypte": [12, 0], "devant la cloche": [12, 4], "margelle nord": [12, 5], "margelle sud": [11, 12], "margelle ouest": [7, 8],
                                  "margelle est": [16, 8], "dans le bassin": [10, 10], "anneau de la corde": [10, 4], "tombeaux de l'ouest": [5, 7], "tombeaux de l'est": [19, 6],
                                  "fond de la crypte": [12, 14], "niche du nord-ouest": [5, 3], "niche de l'est": [20, 6], "pied de l'abbé enchaîné": [6, 12]}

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

# ---- the country of the chapter, laid on web/art/monde_bois_muet.jpg (x, y from 0 to 1, read on the picture) ----
WORLD = {
    "nom": "Le Bois-Muet", "image": "/static/art/monde_bois_muet.jpg", "aventures": ["trois-vagues-2-le-silence-de-l-abbaye"],
    "lieux": {
        "lisiere": {"nom": "La Lisière", "x": .06, "y": .40, "genre": "village", "note": "là où la lande de la côte s'arrête et où les hêtres commencent ; une borne, un abri de bûcherons"},
        "abbaye": {"nom": "Abbaye du Silence", "x": .50, "y": .43, "genre": "abbaye", "note": "moines copistes sous vœu de silence, hospice pour les voyageurs ; son clocher n'a jamais eu de cloche"},
        "viviers": {"nom": "Les Viviers", "x": .665, "y": .575, "genre": "village", "note": "les étangs à carpes de l'abbaye, tenus par deux frères convers"},
        "charbonniers": {"nom": "Les Charbonnières", "x": .17, "y": .17, "genre": "village", "note": "une clairière de charbonniers sous les arbres ; ils vendent leur charbon à l'abbaye et n'y entrent jamais"},
        "pont": {"nom": "Pont-aux-Pierres", "x": .80, "y": .665, "genre": "ruine", "note": "une arche de pierre sur la rivière, plus vieille que l'abbaye"},
        "mares": {"nom": "Les Mares-Grises", "x": .74, "y": .115, "genre": "danger", "note": "au nord-est la forêt s'ouvre sur un pays d'eau morte et de roseaux ; la route de la Foire aux Sels y passe"},
    },
    "routes": [
        {"id": "lisiere-abbaye", "de": "lisiere", "a": "abbaye", "jours": 1, "genre": "route", "trace": [[.14, .44], [.24, .47], [.31, .44], [.40, .40]], "note": "la route de la côte, par le gué"},
        {"id": "abbaye-viviers", "de": "abbaye", "a": "viviers", "jours": 1, "genre": "sentier", "trace": [[.58, .53]], "note": "une heure de marche par les prés"},
        {"id": "abbaye-charbonniers", "de": "abbaye", "a": "charbonniers", "jours": 1, "genre": "sentier", "trace": [[.38, .36], [.27, .27]], "note": "un sentier de mulets sous les hêtres"},
        {"id": "viviers-pont", "de": "viviers", "a": "pont", "jours": 1, "genre": "sentier", "trace": [[.74, .63]]},
        {"id": "pont-mares", "de": "pont", "a": "mares", "jours": 2, "genre": "route", "trace": [[.90, .55], [.93, .33], [.84, .18]], "note": "la vieille route du sel, vers le nord-est"},
    ],
    "cartes": {
        "hotelier": {"nom": "Plan du frère hôtelier", "aspect": "une ardoise où frère Malo a tracé à la craie les chemins autour de l'abbaye",
                     "lieux": ["lisiere", "abbaye", "viviers", "charbonniers"], "routes": ["lisiere-abbaye", "abbaye-viviers", "abbaye-charbonniers"],
                     "note": "Les chemins sûrs autour de l'abbaye, et l'heure des offices notée dans un coin."},
        "silences": {"nom": "Rouleau des trois silences", "aspect": "un rouleau de parchemin très ancien, trois cercles peints : une cloche, un puits, une bouche close",
                     "lieux": ["pont", "mares"], "routes": ["viviers-pont", "pont-mares"],
                     "note": "Trois silences tiennent la Dormeuse : la cloche qui ne sonne pas, le puits qu'on ne nomme pas, le chant qu'on ne chante pas. Le deuxième est au bout de la route du sel.",
                     "faux": "le rouleau compte deux jours jusqu'aux Mares-Grises ; depuis qu'il a été peint, la route s'est noyée par endroits et il en faut trois"},
    },
    "depart": {"lieu": "lisiere", "cartes": []},
}
for r in WORLD["routes"]:
    assert r["de"] in WORLD["lieux"] and r["a"] in WORLD["lieux"], r
for c in WORLD["cartes"].values():
    assert all(p in WORLD["lieux"] for p in c["lieux"]) and all(any(r["id"] == x for r in WORLD["routes"]) for x in c["routes"]), c["nom"]
(ROOT / "data" / "monde" / "bois-muet.json").write_text(json.dumps(WORLD, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("world:", len(WORLD["lieux"]), "places,", len(WORLD["routes"]), "roads,", len(WORLD["cartes"]), "maps")
