"""Bench of the links between two maps (server/tactical.py climb()): the rooftops of Clavière and the streets below. Down the ladder (free),
down and up the drainpipe (an Athletics check first: passed, the character goes; failed going down, it falls the whole height and lands below;
failed going up, it falls half way back), a jump into the alley (the whole fall, onto the same square of the street). The party may stand on
both maps at once: the GM plays the place where most of it stands, the screens get the other one in "ailleurs", the GM's note names it, a
character on the other map walks there and is moved there by the GM, never made twice. Then every link between two old maps (DND-b1jo) is
walked through and back, flat grid and floor grid. No server, no model.
Usage: python bench/links_test.py"""
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import traps                      # noqa: E402
from server.tactical import Board             # noqa: E402

ok = fail = 0


def check(name, cond, more=""):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print("FAIL", name, more)


def board():
    b = Board(ROOT / "data", ROOT / "web" / "art")
    b.reset([{"id": "a", "nom": "Aria"}, {"id": "b", "nom": "Bram"}, {"id": "c", "nom": "Cyd"}])
    b.apply({"lieu": "toits_de_claviere"})
    spots = {"aria": (1, 14), "bram": (17, 9), "cyd": (17, 10)}
    for k, (x, y) in spots.items():
        b.tokens[k]["x"], b.tokens[k]["y"] = x, y
    return b


def at(b, name):
    place = b.where(name)
    with b._at(place):
        t = b.tokens[name.lower()]
        return place, (t["x"], t["y"])


b = board()
pub = b.public()
names = [k["nom"] for k in pub["liens"]]
check("the rooftops list their three links", names == ["échelle de la cour", "gouttière de l'auberge", "le vide des ruelles et de la cour"], str(names))
check("a link sends its squares and its check", pub["liens"][1]["cases"] == [[16, 9]] and pub["liens"][1]["test"] == {"comp": "Athlétisme", "dd": 10}
      and len(pub["liens"][2]["cases"]) == 16 + 16 + 32, str(pub["liens"][1]))
check("Aria by the ladder can take it, not the drainpipe", [r["lien"] for r in b.reachable("Aria")] == [0], str(b.reachable("Aria")))
check("Bram by the drainpipe: the drainpipe and the drop", sorted(r["lien"] for r in b.reachable("Bram")) == [1, 2], str(b.reachable("Bram")))
check("a link out of reach is refused", not b.climb("Aria", 1)["ok"] and b.where("Aria") == "toits_de_claviere")

# down the ladder: free, the same square below; the GM goes on playing the rooftops where two of the three stand
r = b.climb("Aria", 0)
check("down the ladder", r["ok"] and r["moved"] and not r["fall"] and at(b, "Aria") == ("rues_de_claviere", (1, 15)), str((r, at(b, "Aria"))))
check("no fall for a ladder", not b.falls, str(b.falls))
check("the GM still plays the rooftops", b.place == "toits_de_claviere" and set(b.levels) == {"rues_de_claviere"}, str((b.place, list(b.levels))))
pub = b.public()
other = pub.get("ailleurs") or []
check("the screens get the street too", len(other) == 1 and other[0]["lieu"] == "rues_de_claviere" and [p["nom"] for p in other[0]["pions"]] == ["Aria"],
      str([(o["lieu"], [p["nom"] for p in o["pions"]]) for o in other]))
check("the street's own links go up (its house doors go in, DND-anc)", [k["sens"] for k in other[0]["liens"] if k["vers"] == "toits_de_claviere"] == ["haut", "haut"]
      and all(k["sens"] == "entrer" for k in other[0]["liens"] if k["vers"] != "toits_de_claviere"), str(other[0]["liens"]))
check("Aria is no longer on the rooftops", "aria" not in b.tokens and "Aria" not in [p["nom"] for p in pub["pions"]])
note = b.note()
check("the GM is told of the ladder and of the other map", "descend par « échelle de la cour »" in note and "`rues_de_claviere`" in note and "Aria [1,15]" in note
      and "le groupe est séparé" in note, note)
check("the next note still names the other map", "sur l'autre lieu `rues_de_claviere`" in b.note())

# Aria walks on the street; the GM moves her there without making a second Aria on the rooftops
check("Aria walks on the street", b.move_player("Aria", 1, 13) and at(b, "Aria") == ("rues_de_claviere", (1, 13)), str(at(b, "Aria")))
b.apply({"pions": [{"nom": "Aria", "zone": "porche"}]})
check("the GM moves Aria on the street", at(b, "Aria")[0] == "rues_de_claviere" and at(b, "Aria")[1][1] == 14 and "aria" not in b.tokens, str(at(b, "Aria")))
b.sync_pc({"id": "a", "nom": "Aria"})
check("a sheet saved does not place Aria again", "aria" not in b.tokens)

# the drainpipe down: a check asked first, then passed
r = b.climb("Bram", 1)
check("the drainpipe asks Athletics DC 10", r["ok"] and r["ask"]["comp"] == "Athlétisme" and r["ask"]["dd"] == 10 and r["ask"]["case"] == [16, 9]
      and r["ask"]["lieu"] == "toits_de_claviere" and b.where("Bram") == "toits_de_claviere", str(r))
r = b.climb("Bram", 1, [16, 9], 12)
check("passed: Bram lands at the foot of the drainpipe", r["passed"] and not r["fall"] and at(b, "Bram") == ("rues_de_claviere", (16, 9)) and not b.falls, str((r, at(b, "Bram"))))
check("two on the street, one above: the GM turns to the street", b.place == "rues_de_claviere" and set(b.levels) == {"toits_de_claviere"}, str((b.place, list(b.levels))))
check("the rooftops are now the other map", [o["lieu"] for o in b.public()["ailleurs"]] == ["toits_de_claviere"])
check("the note says it was passed", "(Athlétisme 12 contre DD 10, réussi)" in b.note())

# failed going down: the whole fall, and Cyd lands below anyway (next to Bram, who holds the square)
r = b.climb("Cyd", 1, None, 4)
place, (x, y) = at(b, "Cyd")
check("failed: Cyd falls 9 m to the street", not r["passed"] and r["fall"] == 9 and place == "rues_de_claviere" and max(abs(x - 16), abs(y - 9)) <= 1 and (x, y) != (16, 9)
      and b.falls == [("Cyd", 9.0, True)], str((r, place, (x, y), b.falls)))
check("nobody left on the rooftops: the place is left, its things kept", not b.levels and "toits_de_claviere" in b.kept and b.place == "rues_de_claviere", str((list(b.levels), list(b.kept))))
state = {"pv": {"Cyd": {"pv": 30, "max": 30}}}
line = traps.fall(state, "Cyd", b.falls[0][1], True, random.Random(3))
check("the table rolls 3d6 and lays Cyd prone", "3d6" in line and state["pv"]["Cyd"]["pv"] < 30 and "À terre" in state["etats"]["Cyd"], line)
b.falls = []
check("the note says the fall", "rate son test (Athlétisme 4 contre DD 10) et tombe" in b.note())

# up the drainpipe: failed, Bram falls half way back and stays below; passed, he is on the roof by the pipe
r = b.climb("Bram", 1, None, 3)
check("failed going up: 4.5 m, still below", r["ok"] and not r["moved"] and b.falls == [("Bram", 4.5, True)] and at(b, "Bram") == ("rues_de_claviere", (16, 9)), str((r, b.falls, at(b, "Bram"))))
check("a fall of 4.5 m is 1d6", traps.fall({"pv": {}}, "Bram", 4.5, True, random.Random(1)).startswith("CHUTE : Bram tombe de 4.5 m : 1d6"))
b.falls = []
r = b.climb("Bram", 1, None, 15)
check("passed going up: Bram on the roof by the pipe", r["passed"] and at(b, "Bram") == ("toits_de_claviere", (17, 9)), str(at(b, "Bram")))
check("the rooftops come back with their things as they were left", "toits_de_claviere" in b.levels and "nid de gaspard" in b.levels["toits_de_claviere"]["objects"])

# up the ladder, then a jump into the west alley: the whole fall, on the same square of the street
b.move_player("Aria", 1, 15)
r = b.climb("Aria", 0)
check("up the ladder", r["ok"] and at(b, "Aria") == ("toits_de_claviere", (1, 15)), str(at(b, "Aria")))
check("two on the roofs again: the GM plays the roofs", b.place == "toits_de_claviere")
b.move_player("Aria", 6, 5)
check("Aria by the west alley can jump", 2 in [x["lien"] for x in b.reachable("Aria")])
r = b.climb("Aria", 2, [7, 5])
check("the jump: 9 m, onto the same square of the street", r["fall"] == 9 and at(b, "Aria") == ("rues_de_claviere", (7, 5)) and b.falls == [("Aria", 9.0, True)],
      str((r, at(b, "Aria"), b.falls)))
check("the GM is told of the jump", "saute dans le vide depuis « le vide des ruelles et de la cour »" in b.note())
b.falls = []

# the GM names the other map: it plays it, nobody moves; a third place takes the whole party there
before = {n: at(b, n) for n in ("Aria", "Bram", "Cyd")}
b.apply({"lieu": "toits de claviere"})
check("the GM turns to the waiting map, nobody moves", b.place == "toits_de_claviere" and {n: at(b, n) for n in before} == before, str({n: at(b, n) for n in before}))
b.apply({"lieu": "taverne"})
check("a new place: the whole party goes, nothing waits", b.place == "taverne" and not b.levels and {"aria", "bram", "cyd"} <= set(b.tokens), str(list(b.tokens)))
sheets = "\n".join(b.place_sheet(p) for p in b._all_maps())          # the places' sheets, sent to the GM when the party gets there (DND-d3p)
check("the GM's sheet of a place names the links", re.search(r"passage vers `rues_de_claviere` \([^)]*\) : gouttière de l'auberge \(descendre, Athlétisme DD 10, raté : chute de 9 m\) depuis \[16,9\]", sheets)
      and re.search(r"passage vers `toits_de_claviere` \([^)]*\) : échelle de la cour \(monter\) depuis \[1,15\]", sheets))

# every link of every map leads somewhere real, from squares on the map, to a square one can stand on
for path in sorted((ROOT / "data" / "maps").glob("*.json")):
    b = Board(ROOT / "data", ROOT / "web" / "art")
    b.reset([])
    b.apply({"lieu": path.stem})
    for link in b.links():
        dest = b._load(link["vers"])
        check(f"{path.stem}: {link['nom']} goes to a map", dest is not None, link["vers"])
        check(f"{path.stem}: {link['nom']} squares on the map", all(0 <= x < b.map["cols"] and 0 <= y < b.map["rows"] for x, y in link["cells"]))
        for x, y in [link["arrivee"]] if link.get("arrivee") else link["cells"]:          # a jump onto a stall lands next to it: a square one can stand on there
            near = [dest["grille"][y + dy][x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if 0 <= y + dy < len(dest["grille"]) and 0 <= x + dx < len(dest["grille"][0])] if dest else []
            check(f"{path.stem}: {link['nom']} lands on a square one can stand on [{x},{y}]", dest and (dest["grille"][y][x] in ".o" or (not link.get("arrivee") and set(near) & set(".o"))),
                  dest and dest["grille"][y][x])

# the old maps' painted ways out (DND-b1jo, tools/interieurs/marques.py EXISTING): each is walked through and back, with the floor grid off and
# on (the live table plays the calibrated cave on its floor grid, DND_FLOOR=1): the character lands on a square one can stand on, on the grid
# of that map, and the way back brings it to the square written for it
sys.path.insert(0, str(ROOT / "tools"))
from interieurs.marques import EXISTING          # noqa: E402


def walk(b, name, place, link_name, vers):
    """Aria, put on the link's first square on `place`, takes the link: (place reached, (x, y), the grid there)."""
    with b._at(b.where(name)):
        link = next((k for k in b.links() if k["nom"] == link_name and k["vers"] == vers), None)
        if not link:
            return None, None, None
        t = b.tokens[name.lower()]
        t["x"], t["y"] = link["cells"][0]
        r = b.climb(name, link["i"])
    if not r.get("ok"):
        return None, None, None
    there = b.where(name)
    with b._at(there):
        t = b.tokens[name.lower()]
        return there, (t["x"], t["y"]), b.map["grille"]


for floor in (False, True):
    for e in EXISTING[4:]:          # the first four are the doors of the interiors' lots, walked in tools/test_doors_e2e.py
        b = Board(ROOT / "data", ROOT / "web" / "art")
        b.floor = floor
        b.reset([{"id": "a", "nom": "Aria"}])
        b.apply({"lieu": e["dehors"]})
        place, at, grid = walk(b, "Aria", e["dehors"], e["nom"], e["vers"])
        tag = f"[{'floor grid' if floor else 'flat grid'}] {e['dehors']} « {e['nom']} »"
        check(f"{tag}: goes to `{e['vers']}` and lands on a square one can stand on", place == e["vers"] and grid[at[1]][at[0]] in ".o"
              and max(abs(at[0] - e["dedans"][0]), abs(at[1] - e["dedans"][1])) <= 1, str((place, at)))
        if not e.get("sortie") or place != e["vers"]:
            continue
        place, at, grid = walk(b, "Aria", e["vers"], e["sortie"]["nom"], e["dehors"])
        want = e.get("sol_arrivee") if floor and e.get("sol_cases") else e["dehors_arrivee"]
        check(f"{tag}: back by « {e['sortie']['nom']} » onto its square [{want[0]},{want[1]}]", place == e["dehors"] and grid[at[1]][at[0]] in ".o"
              and max(abs(at[0] - want[0]), abs(at[1] - want[1])) <= 1, str((place, at)))

print(f"{ok} passed, {fail} failed")
print("RESULT", "PASS" if not fail else "FAIL")
sys.exit(1 if fail else 0)
