"""The interiors and the door rule (DND-anc, docs/plan_interieurs.html, Alex 15 Dec 2026: « Tout (37 cartes, ~8,30 USD) »), without a server.
1. Each interior map of tools/build_interior_maps.py: built 24x16 with its picture(s) and prompt, zones on ground one can stand on, a name for
   every wall, drop and square one climbs on; the board takes every thing; a party of five is put down on free ground; every zone and every
   door out can be walked to; a dark map has a light; an inn has beds; a generic interior's variants are all painted; its English name.
2. Doors both ways: every door out of an interior leads to a map (or back where the party came in, "@retour"), and the outdoor map has the
   door in ("entrer", on its floor grid too when calibrated), landing on free ground on both sides. The old maps' painted ways out (DND-b1jo):
   each link of marques.py both ways (one way when the other map is painted again for other places), and every painted door, stair,
   trapdoor, ladder or grate of those maps is in the list of where it leads: linked to its map, or marked « sans intérieur ».
3. Coverage: on every map the open world and the Val-Royal send the party to, a building in the scenery (an inn, a house, a chapel...) has a
   door to its interior, or is marked « sans intérieur » ("ici": painted roofless on that map, "aucun": played in words).
4. The server's guard: a place with no map leaves the board and its tokens as they are, and the GM is told; a generic interior's way out
   leads back to the door the party came in by; a place painted several ways never shows the same picture twice in a row; the GM's list
   says which building has an interior.
5. The texts: every map the open world and the Val-Royal's adventures name exists; the open world lists each town's interiors.
Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
Usage: python bench/interior_maps_test.py            (INTERIEURS_PARTIAL=1: only the maps built so far, while the lots are being made)"""
import glob
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ART = ROOT / "web" / "art"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from server.tactical import Board  # noqa: E402
import build_interior_maps as bim  # noqa: E402          importing it writes nothing

PARTIAL = os.environ.get("INTERIEURS_PARTIAL") == "1"
PLANNED = {          # docs/plan_interieurs.html: lot -> maps (the generic ones with their number of paintings)
    "lot1": ["auberge_du_corn", "chapelle_de_haut_corn", "maisons_de_haut_corn", "auberge_de_claviere", "auberge_de_port_lumineux", "auberge_de_sel_gris",
             "auberge_de_fondebrune", "auberge_de_hautemure", "pavillon_du_cerf_blanc", "cabinet_de_la_reine", "caves_de_hautemure"],
    "lot2": ["bal_de_la_prevote", "cabinet_d_enguerrand", "repaire_des_rats", "chapelle_de_corbelle", "abbaye_des_gisants", "chapelle_basse_des_gisants",
             "caves_murees_du_guet", "coeur_de_l_orgue", "chapelle_des_noyes"],
    "lot3": ["maisons_du_quai_de_brumesel", "halle_aux_huiles", "maison_du_poids", "atelier_du_souffleur", "donjon_de_rochebise", "chapelle_de_griffemont",
             "cabane_du_peage", "ferme_de_gervais", "tertre_des_rois"],
    "lot4": ["auberge_de_hameau", "chambres_d_auberge", "echoppe", "maison_villageoise", "chapelle_de_village", "temple_de_ville", "forge_de_village", "cave_et_cellier"],
}
PAINTINGS = {"auberge_de_hameau": 3, "chambres_d_auberge": 2, "echoppe": 3, "maison_villageoise": 3, "chapelle_de_village": 2, "temple_de_ville": 1,
             "forge_de_village": 1, "cave_et_cellier": 2}
INNS = {"auberge_du_corn", "auberge_de_claviere", "auberge_de_port_lumineux", "auberge_de_sel_gris", "auberge_de_fondebrune", "auberge_de_hautemure",
        "chambres_d_auberge"}
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail and not ok else ""), flush=True)


def load(mid):
    p = DATA / "maps" / f"{mid}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def reach(grid, start):
    seen, todo = {tuple(start)}, [tuple(start)]
    while todo:
        x, y = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if (nx, ny) not in seen and 0 <= nx < 24 and 0 <= ny < 16 and grid[ny][nx] in ".o~":
                    seen.add((nx, ny))
                    todo.append((nx, ny))
    return seen


def cells(c):
    return [(c[0], c[1])] if len(c) == 2 else [(x, y) for y in range(c[1], c[3] + 1) for x in range(c[0], c[2] + 1)]


def near_free(grid, cs):
    return any(0 <= x + dx < 24 and 0 <= y + dy < 16 and grid[y + dy][x + dx] in ".o~" for x, y in cs for dx in (-1, 0, 1) for dy in (-1, 0, 1))


# ---------------------------------------------------------------- 1. the interiors
planned = [m for lot in PLANNED.values() for m in lot]
check("the builder plans the 37 maps of the plan, and no other", set(bim.L) <= set(planned) and (PARTIAL or set(bim.L) == set(planned)), str(sorted(set(bim.L) ^ set(planned))))
built = [m for m in planned if load(m) and m in bim.L]
check(f"the 37 interiors are built ({len(built)} so far)", PARTIAL or len(built) == 37, str(sorted(set(planned) - set(built))))
board = Board(DATA, ART)
kinds = board.kinds()
names_en = json.loads((DATA / "places_en.json").read_text(encoding="utf-8"))["names"]
for mid in built:
    m = load(mid)
    g, zones = m["grille"], m["zones"]
    start = zones.get(m["arrivee"], [0, 0])
    pics = [m["image"], *m.get("variantes", [])]
    check(f"[{mid}] built 24x16 with its picture(s) and prompt(s), zones on ground one can stand on, the arrival on free ground",
          m["cols"] == 24 and m["rows"] == 16 and len(g) == 16 and all(len(r) == 24 and set(r) <= set(".#o~x") for r in g)
          and all((ART / p).exists() and (ART / p).with_suffix(".prompt.txt").exists() for p in pics)
          and all(g[y][x] in ".o~" for x, y in zones.values()) and g[start[1]][start[0]] == ".", str([p for p in pics if not (ART / p).exists()]))
    if mid in PAINTINGS:
        check(f"[{mid}] a generic interior painted {PAINTINGS[mid]} way(s), each one its own picture", len(set(pics)) == PAINTINGS[mid], str(pics))
    named = {(x, y) for d in m["decor"] for x0, y0, x1, y1 in d["cases"] for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    bare = [(x, y) for y in range(16) for x in range(24) if g[y][x] in "o#x" and (x, y) not in named]
    check(f"[{mid}] every square one climbs on, every wall and every drop has a name for the GM", len(m["decor"]) >= 4 and not bare, str(bare[:8]))
    board.reset([{"id": f"p{i}", "nom": f"Essai {i}", "niveau": 3} for i in range(5)])
    board._enter(mid)
    listed = bim.THINGS.get(mid, [])
    on = {o["nom"] for o in board.objects.values()}
    check(f"[{mid}] its things are the builder's, of known kinds and states, all on the board",
          m.get("objets") == listed and all(o["genre"] in kinds and o.get("etat", kinds[o["genre"]]["defaut"]) in kinds[o["genre"]]["etats"] for o in listed)
          and {o["nom"] for o in listed} == on, str(sorted({o["nom"] for o in listed} - on)))
    shut = [t["nom"] for t in board.tokens.values() if board._blocked(t["x"], t["y"]) or g[t["y"]][t["x"]] != "."]
    check(f"[{mid}] a party of five is put down on free ground", sum(t["pj"] for t in board.tokens.values()) == 5 and not shut, str(shut))          # the place's own people (the innkeeper) stand there too (DND-czob)
    walk = reach(g, start)
    check(f"[{mid}] every zone and every door out can be walked to from the arrival",
          all(tuple(c) in walk for c in zones.values()) and all(any(near in walk for c in k["cases"] for near in [(x + dx, y + dy) for x, y in cells(c) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]) for k in m.get("liens", [])),
          str([z for z, c in zones.items() if tuple(c) not in walk]))
    check(f"[{mid}] room to play: at least sixty free squares", sum(r.count(".") for r in g) >= 60, str(sum(r.count(".") for r in g)))
    if m["sombre"] and not bim.L[mid].get("sans_feu"):
        check(f"[{mid}] a dark map has a light among its things", any(board._state(o).get("lumiere") for o in board.objects.values()))
    if mid in INNS:
        check(f"[{mid}] an inn has beds for a long rest (two or more)", sum(o["genre"] == "lit" for o in listed) >= 2, str(sum(o["genre"] == "lit" for o in listed)))
    fr = next((k for k in bim.EN if m["description"].startswith(k + ", ")), None)
    check(f"[{mid}] its description opens on its name, which has an English name", fr and names_en.get(fr) == bim.EN[fr], m["description"][:50])

# ---------------------------------------------------------------- 2. doors both ways
for mid in built:
    m = load(mid)
    outs = [k for k in m.get("liens", []) if k.get("sens") in ("sortir", "haut", "bas") and (k["vers"] == "@retour" or (k["vers"] not in bim.L or k in []))]
    exits = [k for k in m.get("liens", []) if k.get("moyen") == "porte" and k.get("sens") == "sortir" or k["vers"] == "@retour"]
    check(f"[{mid}] has a way out", bool(m.get("liens")))
    for k in m.get("liens", []):
        if k["vers"] == "@retour":
            check(f"[{mid}] « {k['nom']} » leads back where the party came in, from a square one can stand beside", near_free(m["grille"], [c for cc in k["cases"] for c in cells(cc)]))
            continue
        other = load(k["vers"])
        if not other:
            check(f"[{mid}] « {k['nom']} » leads to a map", False, k["vers"])
            continue
        back = [b for b in other.get("liens", []) if b["vers"] == mid]
        land = k.get("arrivee")
        if not back and any(b["vers"] == "@retour" for b in other.get("liens", [])):          # up to a generic floor (an inn's rooms): its way down leads back
            check(f"[{mid}] « {k['nom']} » to `{k['vers']}` lands on free ground there, and its « @retour » brings the party back to this square, ground one can stand on (an open trapdoor is difficult ground)",
                  bool(land) and other["grille"][land[1]][land[0]] == "." and all(m["grille"][y][x] in ".o" for cc in k["cases"] for x, y in cells(cc)), f"lands {land}")
            continue
        ok = bool(back) and land and other["grille"][land[1]][land[0]] in ".o" and any(m["grille"][b["arrivee"][1]][b["arrivee"][0]] == "." for b in back if b.get("arrivee"))
        if other.get("sol") and other.get("sol_grille"):
            sb = [b for b in other.get("sol_liens", []) if b["vers"] == mid]
            ls = k.get("arrivee_sol")
            ok = ok and bool(sb) and ls and other["sol_grille"][ls[1]][ls[0]] in ".o"
        check(f"[{mid}] « {k['nom']} » to `{k['vers']}` goes both ways, landing on free ground on each side{' and on its floor grid' if other.get('sol') else ''}", ok,
              f"back: {[b['nom'] for b in back]}, lands {land}")

# every inn sleeps a whole table (Alex, 15 Dec 2026: « pas beaucoup de lits pour une auberge non ? »): the beds of its common room and its alcoves,
# plus those of the rooms upstairs it climbs to (chambres_d_auberge, by its « couloir » or « escalier des chambres »)
PARTY = 6          # a full table: the family plus a guest or two
for mid in sorted({m for m in built if m.startswith("auberge")} | {"taverne", "auberge_de_l_anguille", "griffon_d_or"}):
    m = load(mid)
    beds = lambda mm: sum(o.get("genre") == "lit" for o in mm.get("objets", []))
    ups = [k for k in m.get("liens", []) if k.get("sens") == "haut" and k.get("vers") == "chambres_d_auberge"]
    total = beds(m) + sum(beds(load(k["vers"])) for k in ups)
    check(f"[{mid}] an inn sleeps a table of {PARTY}: {beds(m)} bed(s) downstairs + the rooms upstairs = {total}", ups and total >= PARTY,
          f"links up: {[k['nom'] for k in ups]}")

for e in bim.EXISTING:          # doors between two maps made before (tools/interieurs/marques.py), and the old maps' painted ways out (DND-b1jo)
    out, ins = load(e["dehors"]), load(e["vers"])
    go = [k for k in out.get("liens", []) if k["vers"] == e["vers"] and k["nom"] == e["nom"]]
    land = go[0]["arrivee"] if go else [0, 0]
    ok = bool(go) and ins["grille"][land[1]][land[0]] == "." and near_free(out["grille"], [c for cc in go[0]["cases"] for c in cells(cc)])
    if not e.get("sortie"):          # one way only: the other map is painted again for other places
        check(f"[{e['dehors']}] « {e['nom']} » to `{e['vers']}` (one way: `{e['vers']}` is painted again for other places) lands on free ground there, from a square one can stand beside", ok)
    else:
        back = [k for k in ins.get("liens", []) if k["vers"] == e["dehors"] and k["nom"] == e["sortie"]["nom"]]
        ok = ok and bool(back) and out["grille"][back[0]["arrivee"][1]][back[0]["arrivee"][0]] == "." and near_free(ins["grille"], [c for cc in back[0]["cases"] for c in cells(cc)])
        check(f"[{e['dehors']}] « {e['nom']} » to `{e['vers']}` goes both ways, landing on free ground on each side", ok)
    if out.get("sol"):          # a calibrated board (the cave): the same way on its floor grid, and the way back lands on that grid
        sgo = [k for k in out.get("sol_liens", []) if k["vers"] == e["vers"] and k["nom"] == e["nom"]]
        sback = [k for k in ins.get("liens", []) if k["vers"] == e["dehors"] and e.get("sortie") and k["nom"] == e["sortie"]["nom"]]
        al = sback[0].get("arrivee_sol") if sback else None
        check(f"[{e['dehors']}] « {e['nom']} » on its floor grid too, from a square one can stand beside, and the way back lands on free ground of that grid",
              sgo and near_free(out["sol_grille"], [c for cc in sgo[0]["cases"] for c in cells(cc)])
              and (not e.get("sortie") or (al and out["sol_grille"][al[1]][al[0]] == ".")), f"{sgo[:1]} back {al}")

# every painted door, stair, trapdoor, ladder, grate... of the old maps the adventures send the party to (DND-b1jo, Alex 16 Dec 2026, idea 3)
# leads somewhere: to a map, by a link from its squares; or it is marked « sans intérieur » ("aucun": played in words, "ici": what lies behind
# is painted on the same map); "dedans": a door between two rooms of the same map. Each was read on the painting and in the adventures.
WAYS_OUT = {
    ("phare_bas", "porte d'entrée, lumière orange, trois marches qui descendent dans la pièce"): "sentier",
    ("phare_bas", "échelle de bois dressée contre le mur, vers l'étage"): "phare_haut",
    ("phare_bas", "trappe ronde à croisillons de bois, au centre du sol"): "grotte",
    ("phare_bas", "deux veilleuses dans le mur, de part et d'autre de la porte"): "sentier",
    ("phare_haut", "trappe et haut de l'échelle, cadre de bois"): "phare_bas",
    ("grotte", "escalier taillé dans la roche, qui monte vers le phare"): "phare_bas",
    ("grotte", "porte cintrée dans la paroi, lumière orange derrière"): "taverne",
    ("taverne", "porte de l'arrière-salle, en bois cintré, dans le mur nord"): "chambres_d_auberge",
    ("taverne", "porte d'entrée, dans le mur sud"): "aucun",
    ("crypte_cimeclaire", "escalier de la crypte"): "monastere_cimeclaire",
    ("crypte_cimeclaire", "soupirail de l'ouest"): "aucun",
    ("crypte_cimeclaire", "ancien passage du sud"): "aucun",
    ("monastere_cimeclaire", "cellier, sous son toit et son arche"): "crypte_cimeclaire",
    ("monastere_cimeclaire", "terrasse de l'est"): "pont_du_ciel",
    ("monastere_cimeclaire", "escalier du chemin du col"): "aucun",
    ("atelier_horloger", "escalier en colimaçon de la tour"): "grande_horloge",
    ("atelier_horloger", "ruelle du Carillon, devant la porte"): "aucun",
    ("grande_horloge", "escalier en colimaçon"): "atelier_horloger",
    ("grande_horloge", "envers du grand cadran de verre"): "ici",
    ("grande_horloge", "le cœur de l'horloge, coffre de cuivre au petit cadran"): "dedans",
    ("grande_horloge", "le vide derrière le cadran"): "dedans",
    ("chancellerie", "Escalier des Fondateurs, derrière sa grille"): "porte_des_sept",
    ("chancellerie", "porte d'entrée de la Chancellerie, au sud"): "aucun",
    ("chancellerie", "cour des cuisines"): "aucun",
    ("porte_des_sept", "palier rond de l'Escalier des Fondateurs"): "chancellerie",
    ("porte_des_sept", "grille du Souffle, dans le coin nord-est"): "aucun",
    ("porte_des_sept", "vieille porte murée du sud"): "aucun",
    ("porte_des_sept", "la Porte des Sept, un disque de métal au sol, sept serrures en cercle"): "dedans",
    ("porte_des_sept", "niche rougeoyante du nord"): "dedans",
    ("crypte_cloche", "porte ferrée et marches, au nord"): "abbaye_cloitre",
    ("abbaye_cloitre", "porche de l'abbatiale, sous la tour : des marches et une porte de chêne"): "crypte_cloche",
    ("abbaye_cloitre", "porterie : la grande porte du sud et ses marches"): "aucun",
    ("abbaye_cloitre", "scriptorium, pièce fermée au nord-ouest, sa porte donne sur la salle du chapitre, éclairée de chandelles"): "dedans",
    ("abbaye_cloitre", "comptoir du cellérier, petite pièce fermée au nord-est, sa porte donne sur le réfectoire"): "dedans",
    ("egouts_de_griffemont", "grille d'arrivée d'eau"): "aucun",
    ("egouts_de_griffemont", "grille de sortie"): "aucun",
    ("egouts_de_griffemont", "escalier de la tour"): "aucun",
    ("cabinet_d_orbrun", "escalier à vis"): "aucun",
    ("cabinet_d_orbrun", "palier"): "dedans",
    ("carene_d_aube_haute", "escalier de la Régente"): "aucun",
    ("carene_d_aube_haute", "niche du mur est"): "aucun",
    ("fanal_roi", "escalier des gardiens, par une brèche du mur"): "quai_des_fanaux",
    ("oreille_du_titan", "escalier du trésor"): "ici",
    ("crique_promontoire", "escalier taillé dans la falaise, raide et mouillé"): "ruines_temple",
    ("ruines_temple", "porte de pierre scellée, dans le mur au nord-ouest, une lueur derrière"): "crique_promontoire",
    ("ruines_temple", "brèche dans le mur, au sud"): "dedans",
}
WAY = re.compile(r"\b(portes?|escaliers?|trappe|échelle|grilles?|soupirail|passage|ruelle|niche|cadran|brèche|porterie|porche|palier|marches)\b", re.I)
unread, wrong = [], []
for mid in sorted({m for m, _ in WAYS_OUT}):
    m = load(mid)
    names = {d["nom"]: d for d in m["decor"]}
    unread += [f"{mid}: « {n} »" for n in names if WAY.search(n) and (mid, n) not in WAYS_OUT]
    for (wm, n), to in WAYS_OUT.items():
        if wm != mid:
            continue
        d = names.get(n)
        if not d:
            wrong.append(f"{mid}: no scenery « {n} »")
            continue
        here = {c for cc in d["cases"] for c in cells(cc)}
        linked = sorted({k["vers"] for k in m.get("liens", []) if here & {c for cc in k["cases"] for c in cells(cc)}})
        if to in ("aucun", "ici"):
            ok = d.get("sans_interieur") == to and not linked
        elif to == "dedans":
            ok = not linked and not d.get("sans_interieur")
        else:
            ok = to in linked and (to in bim.L or load(to) is not None)
        if not ok:
            wrong.append(f"{mid}: « {n} » should be {to}, is {linked or d.get('sans_interieur')}")
check(f"every painted way out of the {len({m for m, _ in WAYS_OUT})} old maps (DND-b1jo) has been read: none left out of the list", not unread, "; ".join(unread))
check("each leads where the list says: a link to its map from its squares, or marked « sans intérieur » (aucun / ici)", not wrong, "; ".join(wrong))

# ---------------------------------------------------------------- 3. coverage of the buildings on the maps the texts send the party to
TEXTS = ["monde-ouvert.md", "unique-sceau-de-hautemure.md", "unique-chasse-du-cerf-blanc.md", "unique-veilleurs-de-corbelle.md", "unique-siege-de-fort-gue.md",
         *[Path(p).name for p in sorted(glob.glob(str(DATA / "adventures" / "couronne-*.md")))]]
all_maps = {Path(p).stem for p in glob.glob(str(DATA / "maps" / "*.json"))}
sent = set()
for t in TEXTS:
    sent |= set(re.findall(r"`([a-z_]+)`", (DATA / "adventures" / t).read_text(encoding="utf-8"))) & all_maps
sent |= set(built)
BUILDING = re.compile(r"^(?:(?:la |le |les |l')?(?:façade|murs?|porte|seuil)s? (?:de la |de l'|du |des |de ))?(?:la |le |les |l'|une |un )?"
                      r"(auberge|maisons?|chapelle|église|cabanes?|halle|grange|entrepôt|temple|taverne|moulin|hutte|remise|tour du|tour de|donjon|grand donjon|"
                      r"forge|atelier|échoppe|boutique|écuries|cuisines|fumoir|pavillon|ferme)\b", re.I)
missing = []
for mid in sorted(sent):
    m = load(mid)
    ins = {k["vers"] for k in m.get("liens", []) if k.get("sens") in ("entrer", "bas", "haut")}
    for d in m.get("decor", []):
        if not BUILDING.match(d["nom"]):
            continue
        if d.get("interieur"):
            if d["interieur"] not in ins or not load(d["interieur"]):
                missing.append(f"{mid}: « {d['nom']} » -> {d['interieur']} without its door")
        elif d.get("sans_interieur") not in ("ici", "aucun"):
            missing.append(f"{mid}: « {d['nom']} »")
check(f"every building on the {len(sent)} maps the texts send the party to has a door to its interior or is marked « sans intérieur »", not missing,
      f"{len(missing)}: " + "; ".join(missing[:40]))

# ---------------------------------------------------------------- 4. the server
b = Board(DATA, ART)
b.reset([{"id": "a", "nom": "Aria"}, {"id": "b", "nom": "Brann"}])
b.apply({"lieu": "haut_corn"})
before = {k: (t["x"], t["y"]) for k, t in b.tokens.items()}
b.apply({"lieu": "auberge du Corn inventée", "pions": [{"nom": "Aubergiste", "type": "humain", "case": [12, 12]}]})
note = b.note()
check("a place with no map leaves the board, its tokens and the GM's new token as they are, and the GM is told",
      b.place == "haut_corn" and b.map and all((b.tokens[k]["x"], b.tokens[k]["y"]) == v for k, v in before.items()) and "aubergiste" in b.tokens
      and "pas de carte « auberge du Corn inventée »" in note, note[-200:])
check("the screens still get the map", (b.public() or {}).get("lieu") == "haut_corn")

GEN = {"cols": 24, "rows": 16, "image": "map_haut_corn.jpg", "variantes": ["map_village.jpg", "map_taverne.jpg"], "sombre": False, "arrivee": "seuil",
       "description": "Une maison, essai.", "zones": {"seuil": [5, 5]}, "grille": ["." * 24] * 16, "decor": [], "objets": [],
       "liens": [{"nom": "porte de la maison", "en": "the house door", "cases": [[5, 4]], "vers": "@retour", "sens": "sortir", "moyen": "porte"}]}
b = Board(DATA, ART)
real = b._load
b._load = lambda p: json.loads(json.dumps(GEN)) if p == "maison_essai" else (lambda m: m and {**m, "liens": [*(m.get("liens") or []),
          {"nom": "porte d'essai", "en": "test door", "cases": [[16, 10]], "vers": "maison_essai", "arrivee": [5, 5], "sens": "entrer", "moyen": "porte"}]} if p == "haut_corn" else m)(real(p))
b.reset([{"id": "a", "nom": "Aria"}])
b.apply({"lieu": "haut_corn"})
b.tokens["aria"]["x"], b.tokens["aria"]["y"] = 16, 11
door = next(k["i"] for k in b.links() if k["vers"] == "maison_essai")
went = b.climb("Aria", door)
out = [k for k in b.links() if k["nom"] == "porte de la maison"]
check("through a door into a generic interior, its way out leads back to the place the party came from", went.get("place") == "maison_essai" and out and out[0]["vers"] == "haut_corn", str(out))
b.tokens["aria"]["x"], b.tokens["aria"]["y"] = 5, 5
back = b.climb("Aria", out[0]["i"]) if out else {}
check("and lands at the door it came in by", back.get("place") == "haut_corn" and max(abs(b.tokens["aria"]["x"] - 16), abs(b.tokens["aria"]["y"] - 10)) <= 1, str((b.tokens["aria"]["x"], b.tokens["aria"]["y"])))
b2 = Board(DATA, ART)
b2._load = b._load
b2.reset([{"id": "a", "nom": "Aria"}])
b2.apply({"lieu": "maison_essai"})
check("a generic interior entered first has no way out to show (nowhere to go back to)", not b2.links())
b2.apply({"lieu": "village"})
b2.apply({"lieu": "maison_essai"})
check("taken in by the GM, its way out leads back to the place the GM left", [k["vers"] for k in b2.links()] == ["village"], str(b2.links()))
seen, last, twice = set(), None, False
for _ in range(40):
    b2.apply({"lieu": "village"})
    b2.apply({"lieu": "maison_essai"})
    img = b2.public()["image"]
    twice |= img == last
    last = img
    seen.add(img)
check("a place painted several ways never shows the same picture twice in a row, and shows them all", not twice and len(seen) == 3, str(seen))
bb = Board(DATA, ART)
lines = "\n".join(bb.place_sheet(p) for p in bb._all_maps())          # the places' sheets (DND-d3p)
linked = [(mid, d) for mid in sorted(sent) for d in load(mid).get("decor", []) if d.get("interieur")]
check("the GM's list says which building has an interior, and which has none", (not linked or f"(intérieur : `{linked[0][1]['interieur']}`" in lines)
      and ("sans intérieur" in lines or PARTIAL), str(linked[:1]))
check("the GM's rules hold the door rule", "Les portes des bâtiments" in (ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- 5. the texts
gone = sorted({x for t in TEXTS for x in re.findall(r"[Ll]ieu `([a-z_]+)`", (DATA / "adventures" / t).read_text(encoding="utf-8"))} - all_maps)
check("every place the open world and the Val-Royal's adventures name has its map", not gone, str(gone))
ow = (DATA / "adventures" / "monde-ouvert.md").read_text(encoding="utf-8")
lieux = set(re.findall(r"`([a-z_]+)`", ow.split("## Lieux")[1].split("\n## ")[0]))
own = [m for m in built if m in bim.L and m not in PAINTINGS]
check("the open world's « Lieux » list holds the interiors", PARTIAL or set(planned) <= lieux, str(sorted(set(planned) - lieux)))
towns = [s for s in re.split(r"^## ", ow, flags=re.M) if "**Le tableau :**" in s]
check("each town of the open world lists its interiors", PARTIAL or all("Intérieurs" in s for s in towns), str([s.splitlines()[0] for s in towns if "Intérieurs" not in s]))

print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
