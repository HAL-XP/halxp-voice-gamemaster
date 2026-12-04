"""Bench of the doors of Baie-Sacrée (DND-15e): from the beach (baie_sacree) one goes into the three stone houses (maisons_baie) by their
doors, and back out. A door is a link with "moyen": "porte" and "sens": "entrer" / "sortir": no check, no fall, the screens say Enter /
Leave, the GM is told who went in where. With the floor grid on (DND_FLOOR=1) the beach uses its doors on the floor grid, and coming out
lands on the floor grid's square. The houses' things are there: Tanguy's bed (the sixty gold pieces), Soazig's pallet, the boathooks.
No server, no model. Usage: python bench/house_doors_test.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.tactical import Board             # noqa: E402

ok = fail = 0


def check(name, cond, more=""):
    global ok, fail
    if cond:
        ok += 1
        print("PASS", name)
    else:
        fail += 1
        print("FAIL", name, more)


def board(floor=False):
    b = Board(ROOT / "data", ROOT / "web" / "art")
    b.floor = floor
    b.reset([{"id": "a", "nom": "Aria"}, {"id": "b", "nom": "Bram"}])
    b.apply({"lieu": "baie_sacree"})
    return b


def put(b, name, x, y):
    t = b.tokens[name.lower()]
    t["x"], t["y"] = x, y


def at(b, name):
    place = b.where(name)
    with b._at(place):
        t = b.tokens[name.lower()]
        return place, (t["x"], t["y"])


inside = json.loads((ROOT / "data" / "maps" / "maisons_baie.json").read_text(encoding="utf-8"))
g = inside["grille"]
check("the houses' map is 24 by 16 with its picture", len(g) == 16 and all(len(r) == 24 for r in g) and (ROOT / "web" / "art" / inside["image"]).exists())
check("each way in lands on a free square inside", all(g[k["arrivee"][1]][k["arrivee"][0]] != "#" for k in json.loads(
    (ROOT / "data" / "maps" / "baie_sacree.json").read_text(encoding="utf-8"))["liens"]))
check("each way out stands on a doorway", all(g[c[1]][c[0]] == "." for k in inside["liens"] for c in k["cases"]))

b = board()
pub = b.public()
doors = [k for k in pub["liens"] if k["moyen"] == "porte"]
check("the beach offers three doors, each one a way in", [k["nom"] for k in doors] == ["porte de Tanguy", "porte de la grande maison", "porte du fumoir"]
      and {k["sens"] for k in doors} == {"entrer"}, str(doors))
put(b, "Aria", 5, 8)
check("Aria in front of Tanguy's door can go in", [r["lien"] for r in b.reachable("Aria")] == [0], str(b.reachable("Aria")))
r = b.climb("Aria", 0)
check("she goes in, no check, no fall", r["ok"] and r["moved"] and not r["fall"] and not b.falls and at(b, "Aria") == ("maisons_baie", (3, 11)), str((r, at(b, "Aria"))))
note = b.note()
check("the GM is told she went in", "entre par « porte de Tanguy »" in note and "`maisons_baie`" in note, note)
other = (b.public().get("ailleurs") or [{}])[0]
check("the screens get the houses, their doors are ways out", other.get("lieu") == "maisons_baie" and {k["sens"] for k in other["liens"]} == {"sortir"}, str(other.get("liens")))
names = {o["nom"] for o in other.get("objets", [])}
check("Tanguy's things are there to touch", {"lit clos de Tanguy", "paillasse de Soazig", "âtre de Tanguy", "râtelier à gaffes", "coffre des pêcheurs"} <= names, str(names))
with b._at("maisons_baie"):
    gold = b.objects.get("lit clos de tanguy", {})
check("the sixty gold pieces are under Tanguy's bed", "soixante pièces d'or" in (gold.get("note") or ""), str(gold))
r = b.climb("Aria", 0)
check("she comes out in front of the door, on the beach", r["ok"] and at(b, "Aria") == ("baie_sacree", (5, 8)), str((r, at(b, "Aria"))))
check("and the GM is told", "sort par « porte de Tanguy »" in b.note())

# the smokehouse, from the east door
put(b, "Bram", 14, 6)
r = b.climb("Bram", 2)
check("Bram goes into the smokehouse", r["ok"] and at(b, "Bram") == ("maisons_baie", (19, 11)), str((r, at(b, "Bram"))))

# the floor grid: the doors and the landing squares of the floor grid
b = board(floor=True)
pub = b.public()
check("on the floor grid the beach's doors are where the paint has them", [k["cases"] for k in pub["liens"]] == [[[8, 1]], [[12, 2]], [[15, 7]]], str(pub["liens"]))
put(b, "Aria", 12, 3)
r = b.climb("Aria", 1)
check("into the big house from the floor grid", r["ok"] and at(b, "Aria") == ("maisons_baie", (11, 11)), str((r, at(b, "Aria"))))
r = b.climb("Aria", 1)
check("out again onto the floor grid's square", r["ok"] and at(b, "Aria") == ("baie_sacree", (12, 3)), str((r, at(b, "Aria"))))

print(f"RESULT {'PASS' if not fail else 'FAIL'} {ok}/{ok + fail}")
sys.exit(1 if fail else 0)
