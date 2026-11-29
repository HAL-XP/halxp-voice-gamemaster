"""The movement grid and the scenery of each painted map, written by hand from the picture (one square = 1.5 m), stored in data/maps/<place>.json.

Squares:  .  free     #  wall or rock face: stops movement and sight     o  something one can climb on (table, boat, crates, boulders):
difficult terrain, two squares of movement each     ~  water one can swim in: difficult terrain     x  the void (cliff, off the tower): nobody stands there.

`decor` names what is painted and where, for the GM: it tells the story with what the players see, and knows what each token stands on.
Usage: python tools/build_map_grids.py            (rewrites the six maps, checks every named zone can be stood on)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLS, ROWS = 24, 16


def row(default, spec=""):
    """`default` fills the row; then "6-7:. 8:o" overrides ranges of columns."""
    cells = [default] * COLS
    for part in spec.split():
        span, ch = part.split(":")
        a, _, b = span.partition("-")
        for x in range(int(a), int(b or a) + 1):
            cells[x] = ch
    return "".join(cells)


def disc(cx, cy, rx, ry, inside, outside):
    return ["".join(inside if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 < 1 else outside for x in range(COLS)) for y in range(ROWS)]


def put(grid, ch, *cells):
    for x, y in cells:
        grid[y] = grid[y][:x] + ch + grid[y][x + 1:]
    return grid


MAPS = {}

MAPS["village"] = {
    "description": "Le quai de Brumesel, vu de haut, de nuit : un quai pavé mouillé bordé de maisons à toits d'ardoise au nord, l'eau sombre du port au sud et à l'est. "
                   "Les caisses, tonneaux, cordages et lanternes ne sont pas peints : ce sont les objets posés sur le quai.",
    "grille": [
        row("#"), row("#"), row("#"), row("#"),
        row("#", "10-11:. 22-23:~"),
        row("#", "6-10:. 12-13:o 16-20:. 21-23:~"),
        row("#", "6-19:. 20-23:~"),
        row("#", "5-18:. 13-17:o 19-23:~"),
        row("#", "3-17:. 9:o 13-17:o 18-23:~"),
        row("~", "1-16:. 5:o 9-11:o"),
        row("~", "8-15:. 10-12:o"),
        row("~", "9-15:."),
        row("~", "11-15:."),
        row("~"), row("~"), row("~"),
    ],
    "decor": [
        ("maison à la porte ouverte, lumière chaude qui déborde sur les pavés", [[5, 3, 7, 5]], "seule porte ouverte du quai"),
        ("maisons aux fenêtres éclairées, volets clos, toits d'ardoise", [[0, 0, 23, 3]], "portes fermées ; une porte rouge tout au nord-est"),
        ("entrepôt à double porte de bois et petit perron de trois marches", [[11, 2, 15, 5]], "fermé"),
        ("barque tirée au sec, rames posées à côté", [[13, 7, 17, 8]], "coque retournable, abri possible"),
        ("seconde barque tirée au sec, avec ses rames", [[9, 8, 12, 10]], ""),
        ("petit ponton de planches qui avance sur l'eau", [[13, 10, 15, 12]], ""),
        ("escaliers de pierre qui descendent du quai jusqu'à l'eau", [[5, 9, 5, 9], [3, 10, 4, 10]], "seuls accès faciles pour sortir de l'eau"),
        ("pieux d'amarrage le long du bord du quai", [[6, 9, 17, 12]], ""),
        ("eau du port, noire et froide, deux mètres en contrebas du quai", [[0, 10, 23, 15], [18, 4, 23, 9]], "on y nage ; remonter demande un escalier ou un test"),
    ],
    "zones": {"caisses": [14, 6], "quai": [8, 7], "devant la maison éclairée": [7, 5], "barques échouées": [12, 9], "ponton": [14, 11], "escalier du quai": [4, 9]},
}

MAPS["taverne"] = {
    "description": "La salle de la taverne du Fanal, vue de dessus : murs de grosses pierres, plancher, une grande cheminée allumée au nord-est, la porte de l'arrière-salle au nord, l'entrée au sud. "
                   "Les meubles ne sont pas peints : ce sont les objets posés dans la salle (longue table commune à l'ouest, tables rondes, chaises, tonneaux), que l'on peut déplacer, renverser ou briser.",
    "grille": [
        row("#"), row("#"), row("#"), row("#"), row("#"),
        row("#", "3-16:."),
        row("#", "3-15:. 16:o"),
        row("#", "3-16:. 17:o 20:."),
        row("#", "3-20:."),
        row("#", "3-20:."),
        row("#", "3-20:."),
        row("#", "3-20:."),
        row("#", "3-20:."),
        row("#", "3-20:."),
        row("#", "11-12:."),
        row("#"),
    ],
    "decor": [
        ("grande cheminée de pierre, feu vif, pierres d'âtre au sol", [[16, 5, 20, 7]], "seule vraie source de chaleur ; le feu brûle qui y tombe"),
        ("porte de l'arrière-salle, en bois cintré, dans le mur nord", [[11, 3, 12, 4]], "fermée"),
        ("porte d'entrée, dans le mur sud", [[11, 14, 12, 14]], "seule sortie vers le quai"),
        ("lanternes accrochées aux murs", [[2, 7, 2, 7], [7, 3, 7, 3], [14, 3, 14, 3], [21, 10, 21, 10]], "éteintes, la salle n'est éclairée que par le feu et les chandelles"),
    ],
    "zones": {"tonneaux": [19, 9]},
    "rename": {"comptoir": "longue table"},
}

MAPS["grotte"] = {
    "description": "La grotte des naufrageurs, vue de haut : une plage de sable et de galets enfermée dans la roche, un escalier taillé qui monte au nord, une porte éclairée à l'ouest, l'eau de mer qui entre par l'est et le sud. "
                   "Une barque est tirée sur le sable ; les caisses, les tonnelets et les cordages sont les objets posés sur la plage.",
    "grille": [
        row("#", "11-12:."),
        row("#", "10-11:."),
        row("#", "9-10:."),
        row("#", "9:."),
        row("#", "6:. 8-9:. 14-16:. 17-19:~"),
        row("#", "6-9:. 12-16:. 17-19:~"),
        row("#", "5-15:. 12:o 16-20:~"),
        row("#", "5-14:. 11-12:o 15-21:~"),
        row("#", "5-13:. 11:o 14-21:~"),
        row("#", "6-12:. 13-21:~"),
        row("#", "5-10:. 7:o 11-20:~"),
        row("#", "4-8:. 9-20:~"),
        row("#", "4-7:. 8-19:~"),
        row("#", "5:. 6-19:~"),
        row("#", "8:~ 10-16:~"),
        row("#"),
    ],
    "decor": [
        ("escalier taillé dans la roche, qui monte vers le phare", [[9, 0, 12, 3], [8, 4, 9, 5]], "seul chemin vers le haut"),
        ("porte cintrée dans la paroi, lumière orange derrière", [[6, 3, 7, 4]], "entrée par la cave"),
        ("barque à fond plat tirée sur le sable", [[11, 6, 12, 8]], "peut être mise à l'eau à deux"),
        ("lanterne allumée posée sur une caisse", [[7, 10, 7, 10]], "si elle tombe ou s'éteint, la plage est dans le noir"),
        ("piliers et éboulis de roche", [[10, 2, 13, 5], [3, 7, 4, 10]], "bloquent la vue"),
        ("eau de mer, peu profonde au bord puis noire", [[8, 4, 21, 14]], "on y nage ; elle sort vers la mer par le sud-est"),
        ("stalactites et parois ruisselantes au-dessus de l'eau", [[17, 0, 23, 5]], ""),
    ],
    "zones": {"barque": [13, 8], "caisses": [6, 8], "bord de l'eau": [8, 11], "bas de l'escalier": [9, 6], "porte éclairée": [6, 5], "plage": [8, 8], "lanterne": [8, 10], "sortie vers la mer": [17, 12]},
}

g = disc(11.92, 8.46, 5.6, 4.1, ".", "#")          # the round room, painted empty: its furniture is laid as things (tools/build_map_objects.py)
put(g, ".", (6, 9), (17, 7), (17, 9), (7, 11), (16, 11), (8, 12), (9, 12), (10, 12), (13, 12), (14, 12), (15, 12))          # the floor is a little wider at the bottom of the picture
put(g, "o", (8, 5), (9, 5), (10, 5))          # the three steps under the door
MAPS["phare_bas"] = {
    "description": "Le rez-de-chaussée du phare, vu de haut : une pièce ronde aux murs de pierre épais, sol dallé fissuré, une trappe ronde au centre, la porte et ses trois marches au nord-ouest, "
                   "l'échelle de l'étage au nord-est. La chambre du gardien a été mise à sac : le lit, les bureaux, le coffre, les caisses et les chaises sont les objets posés dans la pièce.",
    "grille": g,
    "decor": [
        ("porte d'entrée, lumière orange, trois marches qui descendent dans la pièce", [[8, 3, 10, 5]], "seule sortie vers le sentier"),
        ("échelle de bois dressée contre le mur, vers l'étage", [[15, 3, 16, 6]], "c'est une échelle, pas un escalier : on y monte un par un"),
        ("trappe ronde à croisillons de bois, au centre du sol", [[11, 7, 12, 8]], "descend vers la grotte"),
        ("deux veilleuses dans le mur, de part et d'autre de la porte", [[7, 4, 7, 4], [10, 3, 10, 3]], ""),
        ("dalles fissurées", [[6, 5, 17, 12]], "trace de lutte ou de fouille : des éclats de bois partout"),
    ],
    "zones": {"porte": [9, 6], "lit renversé": [8, 8], "bureau": [8, 10], "trappe": [11, 9], "échelle": [15, 6], "centre de la pièce": [12, 10], "coffre": [11, 11]},
    "rename": {"escalier": "échelle"},
}

g = disc(12.1, 8.0, 5.45, 5.45, ".", "x")
put(g, "o", (11, 7), (12, 7), (11, 8), (12, 8), (8, 5), (8, 4), (12, 4), (13, 4), (14, 4), (14, 5), (15, 5), (15, 6), (15, 7))
MAPS["phare_haut"] = {
    "description": "Le sommet du phare, vu de dessus : une plate-forme ronde de pierre cerclée d'une rambarde de fer, le mécanisme de cuivre de la lampe au centre, le vide et la brume tout autour.",
    "grille": g,
    "decor": [
        ("mécanisme de la lampe : un gros moyeu de cuivre à huit bras, éteint", [[11, 7, 12, 8]], "c'est lui qu'il faut rallumer ; on peut grimper dessus"),
        ("trappe et haut de l'échelle, cadre de bois", [[8, 4, 9, 5]], "seul accès"),
        ("muret courbe de pierre, à hauteur de genou, au nord-est", [[12, 4, 15, 7]], "abri partiel ; on l'enjambe"),
        ("rambarde de fer et ses montants, tout le tour de la plate-forme", [[6, 2, 17, 13]], "l'image ne montre pas de brèche : si l'histoire en demande une, décris des montants descellés au nord-est"),
        ("le vide, vingt mètres de chute", [[0, 0, 23, 15]], "au-delà de la rambarde"),
    ],
    "zones": {},
}

MAPS["sentier"] = {
    "description": "Le sentier de la falaise, vu de haut : un chemin dallé qui serpente du sud au nord dans l'herbe, des rochers épars, et à l'ouest le bord de la falaise, des rochers noirs battus par l'écume six mètres plus bas.",
    "grille": [
        row("x", "12:. 13:o 14-15:. 16:o 17-21:. 22:o 23:."),
        row("x", "12-23:."),
        row("x", "15-23:."),
        row("x", "15-20:. 21-22:o 23:."),
        row("x", "16-23:."),
        row("x", "16-21:. 22:o 23:."),
        row("x", "15-21:. 22:o 23:."),
        row("x", "15-23:."),
        row("x", "14-20:. 21-23:o"),
        row("x", "13:. 14-15:o 16-19:. 20:o 21:. 22-23:o"),
        row("x", "14-23:."),
        row("x", "14-20:. 21-22:o 23:."),
        row("x", "17-20:. 21-22:o 23:."),
        row("x", "17-21:. 22-23:o"),
        row("x", "17-22:. 23:o"),
        row("x", "17-23:."),
    ],
    "decor": [
        ("chemin de dalles bordé de pierres, qui serpente du sud au nord", [[17, 0, 20, 15]], "mène au phare par le nord"),
        ("herbe rase entre le chemin et le bord de la falaise", [[12, 0, 17, 11]], "aucun abri"),
        ("bord de la falaise, plaques de terre nue qui s'effritent", [[13, 2, 16, 11]], "une chute de six mètres sur les rochers"),
        ("gros rochers gris dans l'herbe, côté terre", [[21, 3, 23, 13]], "abri possible, on peut grimper dessus"),
        ("rochers épars près du bord", [[13, 0, 16, 0], [14, 9, 15, 9]], ""),
        ("rochers noirs et écume au pied de la falaise", [[5, 0, 13, 15]], "inaccessible sans corde"),
        ("la mer", [[0, 0, 6, 15]], ""),
    ],
    "zones": {},
}

WALK = set(".o~")
for place, m in MAPS.items():
    path = ROOT / "data" / "maps" / f"{place}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    grid = m["grille"]
    assert len(grid) == data["rows"] == ROWS and all(len(r) == data["cols"] == COLS for r in grid), place
    data["description"] = m["description"]
    data["grille"] = grid
    data["decor"] = [{"nom": n, "cases": c, **({"note": note} if note else {})} for n, c, note in m["decor"]]
    for name, cell in m.get("zones", {}).items():
        assert name in data["zones"], (place, name)
        data["zones"][name] = cell
    for old, new in m.get("rename", {}).items():
        if old in data["zones"]:
            data["zones"] = {(new if k == old else k): v for k, v in data["zones"].items()}
    for key in ("interdit_zones", "opaque", "interdit"):      # the grid replaces the old rectangles
        data.pop(key, None)
    bad = [(n, c) for n, c in data["zones"].items() if grid[c[1]][c[0]] not in WALK]
    assert not bad, (place, bad)
    arrive = data["zones"].get(data.get("arrivee"))
    assert arrive and grid[arrive[1]][arrive[0]] == ".", (place, data.get("arrivee"), arrive)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    free = sum(r.count(".") for r in grid)
    print(f"{place}: {free} free, {sum(r.count('o') for r in grid)} to climb, {sum(r.count('~') for r in grid)} water, zones {list(data['zones'])}")
    print("\n".join("   " + r for r in grid))
