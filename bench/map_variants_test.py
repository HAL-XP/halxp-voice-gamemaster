"""A place painted several ways (a map's "variantes"): each visit shows one of the pictures, the grid and the things stay the same,
and a variant whose file is missing is never shown. Usage: python bench/map_variants_test.py"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.tactical import Board             # noqa: E402

ok = True


def check(name, good, more=""):
    global ok
    ok &= bool(good)
    print(("PASS " if good else "FAIL ") + name + (f" — {more}" if more else ""))


spec = json.loads((ROOT / "data" / "maps" / "toits_de_claviere.json").read_text(encoding="utf-8"))
pictures = {spec["image"], *spec.get("variantes", [])}
check("the rooftops have variants, all painted", len(pictures) >= 3 and all((ROOT / "web" / "art" / p).exists() for p in pictures), str(sorted(pictures)))
seen, grids = set(), set()
random.seed(7)
for _ in range(60):
    b = Board(ROOT / "data", ROOT / "web" / "art")
    b.reset([{"id": "a", "nom": "Aria"}])
    b.apply({"lieu": "toits_de_claviere"})
    pub = b.public()
    seen.add(pub["image"])
    grids.add(json.dumps(b.map["grille"]))
check("each visit shows one of the pictures", seen <= pictures and len(seen) >= 3, str(sorted(seen)))
check("the grid is the same whatever the picture", len(grids) == 1)
b = Board(ROOT / "data", ROOT / "web" / "art")
b.reset([{"id": "a", "nom": "Aria"}])
b.apply({"lieu": "toits_de_claviere"})
first = b.public()["image"]
b.apply({"pions": [{"nom": "Aria", "case": [2, 14]}]})
check("the picture stays during the visit", b.public()["image"] == first)
b.map = {**b.map, "variantes": ["nope.jpg"]}
b.place = None
real = b._load
b._load = lambda place: {**real(place), "variantes": ["nope.jpg"]}
for _ in range(20):
    b._enter("toits_de_claviere")
    if b.map["image"] == "nope.jpg":
        break
check("a missing variant is never shown", b.map["image"] != "nope.jpg")
print("RESULT", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
