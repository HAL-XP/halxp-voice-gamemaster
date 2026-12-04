"""Bench of the ground under painted things (DND-2nq): a thing painted on the map ("peint") gets the patch of ground painted without
it (web/art/unpaint/index.json, tools/unpaint_things.py) only once its state is no longer the painted one; on a map played on its floor
grid, the patch made for the floor grid. No server, no model. Usage: python bench/unpaint_test.py"""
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


idx = json.loads((ROOT / "web" / "art" / "unpaint" / "index.json").read_text(encoding="utf-8"))
check("the index names patches that exist, with a rectangle inside the picture", idx and all(
    (ROOT / "web" / "art" / p["img"]).exists() and 0 <= p["r"][0] < p["r"][2] <= 1 and 0 <= p["r"][1] < p["r"][3] <= 1 for things in idx.values() for p in things.values()))


def thing(b, name):
    return next((o for o in b.public()["objets"] if o["nom"] == name), None)


b = Board(ROOT / "data", ROOT / "web" / "art")
b.floor = False
b.reset([{"id": "a", "nom": "Aria"}])
b.apply({"lieu": "maisons_baie"})
t = thing(b, "table de Tanguy")
check("a painted table as painted: shown by the painting, no patch", t and t["peint"] and "efface" not in t, str(t))
b.apply({"objets": [{"nom": "table de Tanguy", "etat": "renversée"}]})
t = thing(b, "table de Tanguy")
check("knocked over: no longer painted, the ground without it is sent", t and not t["peint"] and t.get("efface", {}).get("img") == "unpaint/maisons_baie/table_de_tanguy.webp", str(t))
b.apply({"objets": [{"nom": "table de Tanguy", "etat": "debout"}]})
t = thing(b, "table de Tanguy")
check("set up again: the painting shows it, the patch goes", t and t["peint"] and "efface" not in t, str(t))
check("a door is never patched", "efface" not in (thing(b, "porte de Tanguy") or {}))

if "haut_corn" in idx and any(k.endswith("@sol") for k in idx["haut_corn"]):
    b = Board(ROOT / "data", ROOT / "web" / "art")
    b.floor = True
    b.reset([{"id": "a", "nom": "Aria"}])
    b.apply({"lieu": "haut_corn"})
    b.apply({"objets": [{"nom": "table des bergers", "etat": "renversée"}]})
    t = thing(b, "table des bergers")
    check("on the floor grid, the patch made for it", t and t.get("efface", {}).get("img") == "unpaint/haut_corn/table_des_bergers@sol.webp", str(t))

print(f"RESULT {'PASS' if not fail else 'FAIL'} {ok}/{ok + fail}")
sys.exit(1 if fail else 0)
