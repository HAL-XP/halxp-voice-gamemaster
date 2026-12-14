"""The six battle maps of the open world's road encounters hold together (Alex, 14 Dec 2026), without a server: the cliff road of the
coast, the snowy pass, the forest road, the Val-Royal's country road, the ash road and the night bivouac (tools/build_road_maps.py).
Each one is built 24x16 with its picture and its prompt, its zones on ground one can stand on, its scenery on the map; the board takes
every thing where it was put, and they are the things tools/build_map_objects.py lists; a party of five is put down on free ground and
off any trap; every named zone can be walked to from where the party arrives, and the road can be followed from one edge to the other
(around the lava crack, over the fallen tree); there is cover to play with; only the bivouac is dark, and it has its fire.
Where the open world's text is there (the family's copy): « Sur la route » names each map for its country, in French and in English,
and both « Lieux » lists hold the six.
Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
Usage: python bench/road_maps_test.py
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
import build_map_objects  # noqa: E402          importing it writes nothing

# map -> (the two ends of its road, dark or lit)
MAPS = {"route_falaise": ("route de l'ouest", "route de l'est", False), "route_col": ("piste de l'ouest", "piste de l'est", False),
        "route_foret": ("route de l'ouest", "route de l'est", False), "route_campagne": ("route de l'ouest", "route de l'est", False),
        "route_cendres": ("piste de l'ouest", "piste de l'est", False), "bivouac": ("route, à l'ouest", "route, à l'est", True)}
NAMES_EN = {"La route de la falaise": "The Cliff Road", "La route du col": "The Pass Road", "La route de la forêt": "The Forest Road",
            "La route du Val": "The Vale Road", "La piste des cendres": "The Ash Track", "Le bivouac": "The Bivouac"}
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


board = Board(DATA, ART)
kinds = board.kinds()
for mid, (west, east, dark) in MAPS.items():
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
    check(f"[{mid}] is {'dark' if dark else 'lit'}, as planned", m["sombre"] is dark)
    board.reset([{"id": f"p{i}", "nom": f"Essai {i}", "niveau": 3} for i in range(5)])
    board._enter(mid)
    on = {o["nom"] for o in board.objects.values()}
    listed = build_map_objects.OBJECTS.get(mid, [])
    check(f"[{mid}] its things are those tools/build_map_objects.py lists, of known kinds, and the board takes every one where it was put",
          m.get("objets") == listed and all(o["genre"] in kinds for o in listed) and {o["nom"] for o in listed} == on, str(sorted({o["nom"] for o in listed} - on)))
    traps = [o for o in board.objects.values() if board._trap(o) and not o.get("manuel")]
    caught = [(t["nom"], o["nom"]) for t in board.tokens.values() for o in traps if o["x"] <= t["x"] < o["x"] + o["w"] and o["y"] <= t["y"] < o["y"] + o["h"]]
    shut = [t["nom"] for t in board.tokens.values() if board._blocked(t["x"], t["y"])]
    check(f"[{mid}] a party of five is put down on free ground, nobody on a trap", len(board.tokens) == 5 and not caught and not shut
          and all(g[t["y"]][t["x"]] == "." for t in board.tokens.values()), str(caught or shut))
    doors = [o for o in board.objects.values() if kinds[o["genre"]].get("mur")]
    stuck = [o["nom"] for o in doors if not any(not board._blocked(x, y) for x in range(o["x"] - 1, o["x"] + o["w"] + 1) for y in range(o["y"] - 1, o["y"] + o["h"] + 1)
                                                if (x, y) not in [(o["x"] + i, o["y"] + j) for i in range(o["w"]) for j in range(o["h"])])]
    check(f"[{mid}] every door has a square to stand on beside it", not stuck, str(stuck))
    walk = reach(g, tuple(start))
    check(f"[{mid}] every named zone can be walked to from where the party arrives", all(tuple(c) in walk for c in zones.values()), str([z for z, c in zones.items() if tuple(c) not in walk]))
    check(f"[{mid}] its road has its two ends, on the west and east edges' side, and one can go from one to the other",
          west in zones and east in zones and zones[west][0] <= 2 and zones[east][0] >= 21 and tuple(zones[east]) in reach(g, tuple(zones[west])))
    check(f"[{mid}] has cover to play with: at least eight squares to climb on or hide in", sum(r.count("o") for r in g) >= 8, str(sum(r.count("o") for r in g)))
    if dark:
        check(f"[{mid}] a dark map has a light among its things", any(board._state(o).get("lumiere") for o in board.objects.values()))

names = json.loads((DATA / "places_en.json").read_text(encoding="utf-8"))["names"]
check("the six maps have an English name", all(names.get(fr) == en for fr, en in NAMES_EN.items()), str([fr for fr, en in NAMES_EN.items() if names.get(fr) != en]))

# ---------------------------------------------------------------- the open world sends its road encounters there (the family's copy)
TEXTS = {"fr": (DATA / "adventures" / "monde-ouvert.md", "## Sur la route", "## Lieux", r"Lieu `([a-z_]+)`"),
         "en": (DATA / "adventures" / "en" / "monde-ouvert.md", "## On the road", "## Places", r"Location `([a-z_]+)`")}
played = {}
for lang, (path, road, places, where) in TEXTS.items():
    if not path.exists():
        print(f"SKIP [{lang}] no {path.relative_to(ROOT).as_posix()} in this copy", flush=True)
        continue
    text = path.read_text(encoding="utf-8")
    section = text.split(road)[1].split("\n## ")[0] if road in text else ""
    played[lang] = re.findall(where, section)
    lines = [l for l in section.splitlines() if l.startswith("- **")]
    check(f"[{lang}] « Sur la route » names one map for each country and for the night camp, the six of them", sorted(played[lang]) == sorted(MAPS) and len(lines) == 6
          and all(len(re.findall(where, l)) == 1 for l in lines), str(played[lang]))
    listed = set(re.findall(r"`([a-z_]+)`", text.split(places)[1].split("\n## ")[0])) if places in text else set()
    check(f"[{lang}] the places list holds the six maps", set(MAPS) <= listed, str(sorted(set(MAPS) - listed)))
if len(played) == 2:
    check("French and English send each country to the same map", played["fr"] == played["en"], f"{played['fr']} / {played['en']}")

print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
