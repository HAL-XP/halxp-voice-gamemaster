"""No server: every battle map says how it is painted, its "vue" (DND-l2n0, Alex 17 Dec 2026: « détecter les cartes qui sont prises de
haut, et seulement dans ces cas mettre les figurines à 60 »): "dessus" (straight from above, the Horn Inn) or "oblique" (at an angle, the
village quay), set by eye from each painting. The board sends it to the screens ("prise"), web/figs.js sees the figurines from 60° on the
first and 42° on the second; the map builders keep it when they write a map again (tools/map_view.py), and a new map without one fails here.
Usage: python bench/map_view_test.py"""
import json, os, re, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import map_view
from server.tactical import Board, VIEWS

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


maps = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data" / "maps").glob("*.json"))}
missing = [n for n, m in maps.items() if m.get("vue") not in VIEWS]
check(f"every map ({len(maps)}) has a \"vue\" of {VIEWS} (a new map: look at its painting and write it)", not missing, str(missing))
check("the same two words in the server and the tools", tuple(map_view.VIEWS) == tuple(VIEWS))
count = {v: sum(m.get("vue") == v for m in maps.values()) for v in VIEWS}
print("  counts:", count)
check("both kinds are there", all(count.values()), str(count))
check("the Horn Inn is painted from above, the village quay at an angle", maps["auberge_du_corn"].get("vue") == "dessus" and maps["village"].get("vue") == "oblique")
calibrated = [n for n, m in maps.items() if m.get("sol")]
check("the maps whose grid was laid on a painted floor in perspective are all oblique", calibrated and all(maps[n]["vue"] == "oblique" for n in calibrated), str(calibrated))

# the builders keep it
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "lieu.json").write_text(json.dumps({"image": "a.jpg", "vue": "oblique"}), encoding="utf-8")
    kept = map_view.keep("lieu", {"cols": 24, "image": "a.jpg", "sombre": False}, "dessus", maps_dir=d)
    check("a map written again keeps the vue set by eye, right after its image", kept["vue"] == "oblique" and list(kept)[:3] == ["cols", "image", "vue"], str(kept))
    check("a new map takes the builder's own way of painting", map_view.keep("neuve", {"image": "b.jpg"}, "dessus", maps_dir=d).get("vue") == "dessus")
    check("a builder that does not know leaves it out (and the first check fails)", "vue" not in map_view.keep("neuve", {"image": "b.jpg"}, None, maps_dir=d))
writers = []
for f in sorted((ROOT / "tools").glob("*.py")):
    text = f.read_text(encoding="utf-8")
    if re.search(r'("maps"|MAPS) / f"\{\w+\}\.json"', text) and re.search(r"(?<![\w.])data = (\{|whole\()", text):
        writers.append(f.name)
lost = [w for w in writers if "map_view.keep(" not in (ROOT / "tools" / w).read_text(encoding="utf-8")]
check(f"every builder that writes a map afresh ({len(writers)}) keeps its vue", len(writers) >= (15 if (ROOT / "data" / "livres").exists() else 5) and not lost, str(lost or writers))          # the public copy has fewer builders
check("a bastion's plan, painted from above, says so", '"vue": "dessus"' in (ROOT / "server" / "bastion_map.py").read_text(encoding="utf-8"))

# the board sends it, the figurines follow it
board = Board(ROOT / "data", ROOT / "web" / "art")
board.reset([{"nom": "Lysa"}])
board.apply({"lieu": "auberge_du_corn"})
inn = board.public().get("prise")
board.apply({"lieu": "village"})
check("the board tells the screens how its map is painted", inn == "dessus" and board.public().get("prise") == "oblique", str((inn, board.public().get("prise"))))
figs = (ROOT / "web" / "figs.js").read_text(encoding="utf-8")
check("web/figs.js: 60° on a map from above, 42° on the others, ?pitch= still forces one", "PITCHES = { dessus: 60, oblique: 42 }" in figs and "pitchFor(map.prise)" in figs and 'get("pitch")' in figs)

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
