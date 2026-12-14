"""The sixteen battle maps made for the open world's contracts hold together (Alex, 14 Dec 2026: « Ne pas hésiter à créer des cartes pour
les contrats, etc, sinon on ne verra que les mêmes maps tout le temps »), without a server: tools/build_contract_maps.py.
Each one is built 24x16 with its picture and its prompt, its zones on ground one can stand on, a name for every wall, drop and square one
climbs on; the board takes every thing where the builder put it; a party of five is put down on free ground, nobody on a trap or in a shut
door; every door has a square to stand on beside it; every named zone can be walked to from where the party arrives; a dark map has a
light among its things (the unicorn's glade excepted: nothing burns there); each has its English name.
Where the open world's text is there (the family's copy): the contracts and the boards that played on a borrowed map now name their own,
in French and in English, and both « Lieux » lists hold the sixteen.
Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
Usage: python bench/contract_maps_test.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ART = ROOT / "web" / "art"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from server.tactical import Board  # noqa: E402
import build_contract_maps  # noqa: E402          importing it writes nothing

# map -> (dark or lit, its French name, its English name)
MAPS = {
    "lande_des_tertres": (False, "La lande des Tertres", "The Barrows Heath"),
    "bles_de_la_sauvelle": (False, "Les blés de Pré-sur-Sauvelle", "The Wheat Fields of Sauvelle Meadow"),
    "quai_aux_barges": (False, "Le quai aux barges d'Aigueport", "The Barge Quay of Tideport"),
    "marche_aux_volailles": (False, "Le marché aux volailles d'Aigueport", "The Poultry Market of Tideport"),
    "auberge_de_l_anguille": (True, "L'auberge de l'Anguille", "The Eel Inn"),
    "place_de_rochebise": (False, "La place de Rochebise", "Windrock Square"),
    "chateau_de_rochebise": (False, "Le château de Rochebise", "Windrock Castle"),
    "carriere_de_rochebise": (False, "La carrière de Rochebise", "Windrock Quarry"),
    "source_de_la_licorne": (True, "La source du Pacte", "The Spring of the Pact"),
    "grand_essart": (False, "Grand-Essart", "Broadclearing"),
    "griffon_d_or": (False, "Le Griffon d'Or", "The Golden Griffon"),
    "crypte_de_griffemont": (True, "La crypte des Griffemont", "The Griffemont Crypt"),
    "egouts_de_griffemont": (True, "Les égouts de Griffemont", "The Sewers of Griffemont"),
    "festin_d_aglae": (True, "Le festin d'Aglaé", "Aglaé's Feast"),
    "cabinet_d_orbrun": (False, "Le cabinet d'Orbrun", "Orbrun's Study"),
    "entrepot_des_quais": (True, "L'entrepôt des quais", "The Quayside Warehouse"),
}
NO_FIRE = {"source_de_la_licorne"}          # starlight and the spring: the party's own lamps light it
# the contracts (by their French name, as written on the sheets) and the boards (by the town of their heading) -> the map they now play on
CONTRACTS = {
    "Le chat de la Prévôté": "entrepot_des_quais", "La caisse qui mange": "entrepot_des_quais",
    "Les détrousseurs de la lande": "lande_des_tertres", "Le requin des blés": "bles_de_la_sauvelle",
    "Les kobolds de l'Anguille": "auberge_de_l_anguille", "Les poules de pierre": "marche_aux_volailles", "Les barges sans péage": "quai_aux_barges",
    "Les hippogriffes des Crêtes": "place_de_rochebise", "Les deux têtes de la carrière": "carriere_de_rochebise", "La nuit du loup": "place_de_rochebise",
    "Les géants des Crêtes": "chateau_de_rochebise", "La licorne du Pacte": "source_de_la_licorne",
    "Les œufs de l'aire": "lande_des_tertres", "La crypte des Griffemont": "crypte_de_griffemont", "Les égouts du château": "egouts_de_griffemont",
    "Le festin de la vieille Aglaé": "festin_d_aglae", "Le mage du baron": "cabinet_d_orbrun",
}
BOARDS = {"Aigueport": "quai_aux_barges", "Rochebise": "place_de_rochebise", "Grand-Essart": "grand_essart", "Griffemont": "griffon_d_or"}
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail and not ok else ""), flush=True)


def reach(grid: list, start: tuple) -> set:
    """The squares one can walk to from there: free ground, what one climbs on, water; never a wall or the void."""
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if (nx, ny) not in seen and 0 <= nx < 24 and 0 <= ny < 16 and grid[ny][nx] in ".o~":
                    seen.add((nx, ny))
                    todo.append((nx, ny))
    return seen


check("the builder makes the sixteen maps of this test, and no other", set(build_contract_maps.L) == set(MAPS), str(sorted(set(build_contract_maps.L) ^ set(MAPS))))
board = Board(DATA, ART)
kinds = board.kinds()
for mid, (dark, name, _) in MAPS.items():
    path = DATA / "maps" / f"{mid}.json"
    if not path.exists():
        check(f"[{mid}] is built", False)
        continue
    m = json.loads(path.read_text(encoding="utf-8"))
    g, zones = m["grille"], m["zones"]
    start = zones.get(m["arrivee"], [0, 0])
    check(f"[{mid}] built 24x16 with its picture and its prompt, its zones on ground one can stand on, the arrival on free ground",
          m["cols"] == 24 and m["rows"] == 16 and len(g) == 16 and all(len(r) == 24 and set(r) <= set(".#o~x") for r in g) and (ART / m["image"]).exists()
          and (ART / m["image"]).with_suffix(".prompt.txt").exists() and all(g[y][x] in ".o~" for x, y in zones.values()) and g[start[1]][start[0]] == ".",
          str([z for z, (x, y) in zones.items() if g[y][x] not in ".o~"]))
    named = {(x, y) for d in m["decor"] for x0, y0, x1, y1 in d["cases"] for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    off = [d["nom"] for d in m["decor"] if any(not (0 <= c[0] <= c[2] < 24 and 0 <= c[1] <= c[3] < 16) for c in d["cases"])]
    bare = [(x, y) for y in range(16) for x in range(24) if g[y][x] in "o#x" and (x, y) not in named]
    check(f"[{mid}] its scenery is on the map, and every square one climbs on, every wall and every drop has a name for the GM", len(m["decor"]) >= 5 and not off and not bare, str(off or bare))
    check(f"[{mid}] is {'dark' if dark else 'lit'}, as planned, and its description opens on its name, « {name} »", m["sombre"] is dark and m["description"].startswith(name + ", "))
    board.reset([{"id": f"p{i}", "nom": f"Essai {i}", "niveau": 3} for i in range(5)])
    board.kept = {}
    board._enter(mid)
    on = {o["nom"] for o in board.objects.values()}
    listed = build_contract_maps.THINGS.get(mid, [])
    check(f"[{mid}] its things are those the builder lists, of known kinds and states, and the board takes every one where it was put",
          m.get("objets") == listed and all(o["genre"] in kinds and o.get("etat", kinds[o["genre"]]["defaut"]) in kinds[o["genre"]]["etats"] for o in listed)
          and {o["nom"] for o in listed} == on, str(sorted({o["nom"] for o in listed} - on)))
    traps = [o for o in board.objects.values() if board._trap(o) and not o.get("manuel")]
    caught = [(t["nom"], o["nom"]) for t in board.tokens.values() for o in traps if o["x"] <= t["x"] < o["x"] + o["w"] and o["y"] <= t["y"] < o["y"] + o["h"]]
    shut = [t["nom"] for t in board.tokens.values() if board._blocked(t["x"], t["y"])]
    check(f"[{mid}] a party of five is put down on free ground, nobody on a trap or in a shut door", len(board.tokens) == 5 and not caught and not shut
          and all(g[t["y"]][t["x"]] == "." for t in board.tokens.values()), str(caught or shut))
    doors = [o for o in board.objects.values() if kinds[o["genre"]].get("mur")]
    cells = lambda o: [(o["x"] + i, o["y"] + j) for i in range(o["w"]) for j in range(o["h"])]
    stuck = [o["nom"] for o in doors if not any(g[y][x] in ".o~" for cx, cy in cells(o) for x, y in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1))
                                                if 0 <= x < 24 and 0 <= y < 16 and (x, y) not in cells(o))]
    check(f"[{mid}] every door and gate has a square to stand on beside it", not stuck, str(stuck))
    walk = reach(g, tuple(start))
    check(f"[{mid}] every named zone can be walked to from where the party arrives", all(tuple(c) in walk for c in zones.values()), str([z for z, c in zones.items() if tuple(c) not in walk]))
    check(f"[{mid}] has room to fight and cover to play with: at least ninety free squares, eight to climb on or hide in",
          sum(r.count(".") for r in g) >= 90 and sum(r.count("o") for r in g) >= 8, f"{sum(r.count('.') for r in g)} free, {sum(r.count('o') for r in g)} to climb")
    if dark and mid not in NO_FIRE:
        check(f"[{mid}] a dark map has a light among its things", any(board._state(o).get("lumiere") for o in board.objects.values()))

names = json.loads((DATA / "places_en.json").read_text(encoding="utf-8"))["names"]
check("the sixteen maps have an English name", all(names.get(fr) == en for _, fr, en in MAPS.values()), str([fr for _, fr, en in MAPS.values() if names.get(fr) != en]))

# ---------------------------------------------------------------- the open world sends its contracts there (the family's copy)
TEXTS = {"fr": (DATA / "adventures" / "monde-ouvert.md", "**Le tableau :**", "## Lieux", r"Lieu `([a-z_]+)`"),
         "en": (DATA / "adventures" / "en" / "monde-ouvert.md", "**The board:**", "## Places", r"Location `([a-z_]+)`")}
played = {}
for lang, (path, tableau, places, where) in TEXTS.items():
    if not path.exists():
        print(f"SKIP [{lang}] no {path.relative_to(ROOT).as_posix()} in this copy", flush=True)
        continue
    text = path.read_text(encoding="utf-8")
    listed = set(re.findall(r"`([a-z_]+)`", text.split(places)[1].split("\n## ")[0])) if places in text else set()
    check(f"[{lang}] the places list holds the sixteen maps", set(MAPS) <= listed, str(sorted(set(MAPS) - listed)))
    lines, heads = [], []
    for sec in re.split(r"^## ", text, flags=re.M)[1:]:
        if tableau not in sec:
            continue
        heads.append((sec.splitlines()[0], re.findall(where, sec.split(tableau)[0])))
        lines += [(re.match(r"- \*\*(.+?)\*\*", l).group(1), re.findall(r"\(`([a-z_]+)`", l)) for l in sec.split(tableau)[1].split("\n\n")[0].splitlines() if l.startswith("- **")]
    played[lang] = (lines, heads)
    used = {m for _, ms in lines for m in ms} | {m for _, ms in heads for m in ms}
    check(f"[{lang}] every one of the sixteen maps is played by a contract or opens a board", set(MAPS) <= used, str(sorted(set(MAPS) - used)))
if "fr" in played:
    lines, heads = played["fr"]
    at = dict(lines)
    wrong = [(c, at.get(c)) for c, m in CONTRACTS.items() if at.get(c) != [m]]
    check(f"the {len(CONTRACTS)} contracts that played on a borrowed map now play on their own", not wrong, str(wrong))
    opened = {town: ms for h, ms in heads for town in BOARDS if h.startswith(town)}
    wrong = [(t, opened.get(t)) for t, m in BOARDS.items() if opened.get(t) != [m]]
    check("the boards of Aigueport, Rochebise, Grand-Essart and Griffemont open on their own map", not wrong, str(wrong))
if len(played) == 2:
    fr, en = played["fr"], played["en"]
    check("French and English send every contract and every board to the same map", [m for _, m in fr[0]] == [m for _, m in en[0]] and [m for _, m in fr[1]] == [m for _, m in en[1]])

print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
