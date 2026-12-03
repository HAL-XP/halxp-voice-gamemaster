"""No server needed: a wall laid on the ground (Mur de feu, Barrière de lames...): from the square chosen towards another, one square
thick, as long as the spell says; a ringed wall on its circle; the spell list gives the walls their area (SRD 5.2.1) (Alex, 3 Dec 2026:
"si je cast Mur de feu, je ne peux pas le poser par terre")."""
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
from server.tactical import Board

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


b = Board(Path("data"), Path("web/art"))
b.reset([{"nom": "Brannoc"}])
b.apply({"lieu": "taverne", "pions": [{"nom": "Brannoc", "case": [1, 1]}]})
cols, rows = b.map["cols"], b.map["rows"]
cells = lambda area: {tuple(c) for c in b.effect_cells(area)}

flat = cells({"nom": "Mur de feu", "forme": "mur", "taille": 9.0, "centre": [2, 5], "vers": [10, 5]})
check("a straight wall: from the square chosen, towards the other, as long as the spell says (9 m = 6 squares)",
      flat == {(x, 5) for x in range(2, 8)}, str(sorted(flat)))
up = cells({"nom": "Mur de feu", "forme": "mur", "taille": 9.0, "centre": [4, 8], "vers": [4, 0]})
check("it turns the way it is pointed", up == {(4, y) for y in range(3, 9)}, str(sorted(up)))
slant = sorted(cells({"nom": "Mur de feu", "forme": "mur", "taille": 9.0, "centre": [2, 2], "vers": [8, 8]}))
check("a slanting wall runs square to square, one thick", slant and slant[0] == (2, 2) and all(abs(a[0] - c[0]) <= 1 and abs(a[1] - c[1]) <= 1 for a, c in zip(slant, slant[1:]))
      and len(slant) == 6 and slant[-1] == (7, 7), str(slant))
lone = cells({"nom": "Mur de feu", "forme": "mur", "taille": 4.5, "centre": [3, 3]})
check("not pointed yet: it lies flat from the square chosen", lone == {(3, 3), (4, 3), (5, 3)}, str(sorted(lone)))
ring = cells({"nom": "Mur de feu", "forme": "anneau", "taille": 6.0, "centre": [8, 8]})
check("a ringed wall (6 m across): on its circle, the middle left free", ring and (8, 8) not in ring and all(abs(((x - 8) ** 2 + (y - 8) ** 2) ** .5 - 2) <= .75 for x, y in ring)
      and {(6, 8), (10, 8), (8, 6), (8, 10)} <= ring, str(sorted(ring)))

spells = {s["en"]: s for s in json.loads(Path("web/spells.json").read_text(encoding="utf-8"))["sorts"]}
check("the walls of the spell list have their area (SRD 5.2.1 lengths)",
      spells["Wall of Fire"].get("zone") == {"forme": "mur", "taille": 18.0} and spells["Wall of Fire"].get("zone_autre") == {"forme": "anneau", "taille": 6.0}
      and spells["Blade Barrier"]["zone"]["taille"] == 30.0 and spells["Wind Wall"]["zone"] == {"forme": "mur", "taille": 15.0}
      and spells["Wall of Force"].get("zone_autre") == {"forme": "sphere", "taille": 3.0} and spells["Grease"].get("zone") == {"forme": "cube", "taille": 3.0},
      str({k: (spells[k].get("zone"), spells[k].get("zone_autre")) for k in ("Wall of Fire", "Blade Barrier", "Wind Wall", "Wall of Force", "Grease")}))
print(f"RESULT {'PASS' if all(results.values()) else 'FAIL'} {sum(results.values())}/{len(results)}")
