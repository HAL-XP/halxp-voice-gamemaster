"""The interiors (DND-anc, docs/plan_interieurs.html, Alex 15 Dec 2026: « Tout (37 cartes, ~8,30 USD) »): a map for every building one
can walk into in the open world and the Val-Royal. Made as the contract maps (tools/build_contract_maps.py): a colour-block sketch of each
planned 24x16 grid, painted over by Gemini 3 Pro image edit in the realistic aerial style of the family's maps, then the grid, the zones,
the scenery and the things written by LOOKING at the paint. Grid: "." free, "#" wall, "o" climbable / difficult, "~" water, "x" void.
The maps are in four lots, one file each (tools/interieurs/lot1.py ... lot4.py), each holding:
  L[place]       the sketch ("sketch", "pal", "ops"), the paint "prompt" (and for a generic interior "styles": {"": ..., "b": ..., "c": ...},
                 one painting per style on the same sketch, each checked against the one grid), then, written by looking at the paint:
                 "grid", "zones", "sombre", "arrivee", "description", "decor" [(name, [[x0, y0, x1, y1]], note)], "sorties" (the doors out:
                 {"nom", "en", "cases", "vers": outdoor place or "@retour" (a generic interior: back where the party came in), "dedans":
                 [x, y] the free square inside where one lands coming in}), "liens" (other links, written as they are: a cellar stair)
  THINGS[place]  the things that change (build_contract_maps.thing)
  DOORS          the outdoor side of each door: {"dehors": outdoor place, "decor": the building's scenery name there (or None), "nom", "en",
                 "cases": [[x, y]], "dehors_arrivee": [x, y] (free square outside, where one lands coming out), on a calibrated board also
                 "sol_cases" and "sol_arrivee" (the same on its floor grid), "vers": the interior, "sortie": the name of its door out, "dans"; a stair or a
                 trapdoor rather than a door: "moyen": "escalier" / "trappe", "sens": "bas" or "haut" here, and the way back in "sorties" says
                 the other "sens" and the same "moyen"}
  EN             French name of each new place (its description opens on it) -> English name, for data/places_en.json
  EXISTING       (marques.py) doors between two maps made before: as DOORS, with "dedans" (inside landing) and "sortie": {"nom", "en",
                 "cases"} (the way back out, written into the interior too; its own "moyen" if it differs, a trapdoor above a stair;
                 None: one way only); also the old maps' painted ways out between two maps (DND-b1jo), "dehors" being then any map
  MARKS          outdoor buildings with no map of their own: {outdoor place: {scenery name: "ici" (painted roofless on that map) or "aucun"}}
Every paint is paid (~0.15 USD) and counted in runtime/interieurs/ledger.jsonl; a lot never goes past 130 % of its estimate.
Usage: python tools/build_interior_maps.py sketch place ...            -> runtime/interieurs/sketch_<place>.png
       python tools/build_interior_maps.py paint place[:style] ...    -> runtime/interieurs/<place>[_<style>].jpg (one paid call each)
       python tools/build_interior_maps.py keep place ...             -> web/art/map_<place>[_<style>].jpg (+ .prompt.txt)
       python tools/build_interior_maps.py build place ...            -> data/maps/<place>.json, whole, checked on the board first
       python tools/build_interior_maps.py doors                      -> the outdoor maps' door links, marks and data/places_en.json
       python tools/build_interior_maps.py spent                      -> the paid calls per lot against the budget
       ("all" in place of the names, except for paint)"""
import importlib
import json
import os
import shutil
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_val_royal_maps as vr  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runtime" / "interieurs"
ART = ROOT / "web" / "art"
MAPS = ROOT / "data" / "maps"
COLS, ROWS, C = vr.COLS, vr.ROWS, vr.C
LOTS = {"lot1": 2.00, "lot2": 1.60, "lot3": 1.60, "lot4": 3.10}          # USD estimated per lot (docs/plan_interieurs.html)
PRICE, OVER = 0.15, 1.30
WALK = set(".o~")

L, THINGS, DOORS, EN, MARKS, LOT_OF, EXISTING = {}, {}, [], {}, {}, {}, []
for _lot in [*LOTS, "lot4b", "marques"]:          # marques.py: the marks of the outdoor buildings that keep no map of their own
    try:
        _m = importlib.import_module(f"interieurs.{_lot}")
    except ModuleNotFoundError as e:
        if e.name != f"interieurs.{_lot}":
            raise
        continue
    for _p in getattr(_m, "L", {}):
        assert _p not in L, ("two lots make", _p)
        LOT_OF[_p] = _lot.rstrip("b")          # lot4b: the second half of lot 4, on lot 4's budget
    L.update(getattr(_m, "L", {}))
    THINGS.update(getattr(_m, "THINGS", {}))
    DOORS += getattr(_m, "DOORS", [])
    EXISTING += getattr(_m, "EXISTING", [])          # marques.py: doors between an outdoor map and an interior both made before
    EN.update(getattr(_m, "EN", {}))
    for _o, _marks in getattr(_m, "MARKS", {}).items():
        MARKS.setdefault(_o, {}).update(_marks)


def styles(place: str) -> list[str]:
    return list(L[place].get("styles") or {"": ""})


def pic(place: str, style: str = "") -> str:
    return f"{place}_{style}" if style else place


# ================= sketch and paint =================
def sketch(place: str) -> Image.Image:
    """The colour-block plan the paint is laid over (as tools/build_val_royal_maps.py)."""
    lay = L[place]
    pal = lay["pal"]
    assert len(lay["sketch"]) == ROWS and all(len(r) == COLS for r in lay["sketch"]), (place, [len(r) for r in lay["sketch"]])
    im = Image.new("RGB", (COLS * C, ROWS * C))
    d = ImageDraw.Draw(im)
    for y, row in enumerate(lay["sketch"]):
        for x, ch in enumerate(row):
            d.rectangle([x * C, y * C, (x + 1) * C - 1, (y + 1) * C - 1], fill=pal.get(ch, pal["."]))
    for op in lay["ops"]:
        if op[0] == "d":
            _, col, cx, cy, rx, *ry = op
            ry = ry[0] if ry else rx
            d.ellipse([(cx - rx) * C, (cy - ry) * C, (cx + rx) * C, (cy + ry) * C], fill=col)
        else:
            _, col, x0, y0, x1, y1 = op
            d.rectangle([x0 * C, y0 * C, x1 * C - 1, y1 * C - 1], fill=col)
    return im.filter(ImageFilter.GaussianBlur(.8))


LEDGER = OUT / "ledger.jsonl"
_lock = threading.Lock()


def spent() -> dict:
    out = {lot: 0 for lot in LOTS}
    if LEDGER.exists():
        for line in LEDGER.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out[json.loads(line)["lot"]] += 1
    return out


def paint(job: str) -> str:
    place, _, style = job.partition(":")
    lot = LOT_OF[place]
    assert style in styles(place), (place, style, styles(place))
    with _lock:          # the call is booked before it is made: parallel paints never pass the cap together
        done = spent()[lot]
        if (done + 1) * PRICE > LOTS[lot] * OVER + 1e-9:
            return f"{job}: REFUSED, {lot} has had {done} paints ({done * PRICE:.2f} USD), the cap is {LOTS[lot] * OVER:.2f} USD: stop and report"
        OUT.mkdir(parents=True, exist_ok=True)
        with LEDGER.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"lot": lot, "place": place, "style": style, "t": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n")
    import repaint_rues          # its fal call (the key read from the credentials, never printed) and data: URIs
    prompt = vr.HEAD + L[place]["prompt"] + ((" " + L[place]["styles"][style]) if L[place].get("styles") else "") + vr.TAIL
    body = {"prompt": prompt, "image_urls": [repaint_rues.uri(sketch(place))], "num_images": 1, "aspect_ratio": "3:2", "output_format": "jpeg", "resolution": "2K"}
    try:
        got = repaint_rues.call(vr.MODEL, body)
    except Exception as e:          # one map failing does not stop the others
        return f"{job}: FAILED {type(e).__name__} {str(e)[:200]}"
    got.resize((COLS * C, ROWS * C), Image.LANCZOS).save(OUT / f"{pic(place, style)}.jpg", quality=93)
    (OUT / f"{pic(place, style)}.prompt.txt").write_text(f"{vr.MODEL} over the sketch of tools/build_interior_maps.py\n{prompt}\n", encoding="utf-8")
    return f"{job}: painted -> {OUT / (pic(place, style) + '.jpg')}"


def keep(place: str) -> None:
    for s in styles(place):
        shutil.copy2(OUT / f"{pic(place, s)}.jpg", ART / f"map_{pic(place, s)}.jpg")
        shutil.copy2(OUT / f"{pic(place, s)}.prompt.txt", ART / f"map_{pic(place, s)}.prompt.txt")
    print("kept", place, styles(place))


# ================= the map, whole =================
def _exits(place: str) -> list[dict]:
    """The interior's doors out, each with the square where one lands outside (from the outdoor side in DOORS)."""
    out = []
    for s in L[place].get("sorties", []):
        link = {"nom": s["nom"], "en": s["en"], "cases": s["cases"], "vers": s["vers"], "sens": s.get("sens", "sortir"), "moyen": s.get("moyen", "porte")}
        if s["vers"] != "@retour":
            door = [d for d in DOORS if d["vers"] == place and d["dehors"] == s["vers"] and d["sortie"] == s["nom"]]
            assert len(door) == 1, (place, "no single outdoor door for", s["nom"], len(door))
            link["arrivee"] = door[0]["dehors_arrivee"]
            outdoor = json.loads((MAPS / f"{s['vers']}.json").read_text(encoding="utf-8"))
            if outdoor.get("sol"):          # a calibrated board: where one lands on its floor grid too
                link["arrivee_sol"] = door[0].get("sol_arrivee") or to_floor(outdoor, door[0]["dehors_arrivee"])
        out.append(link)
    return out + list(L[place].get("liens", []))


def whole(place: str) -> dict:
    """The map as it is written: grid, zones, scenery, things and doors, checked against the rules of the board before anything touches the disk."""
    lay = L[place]
    g = lay["grid"]
    assert len(g) == ROWS and all(len(r) == COLS and set(r) <= set(".#o~x") for r in g), (place, [len(r) for r in g])
    zones = lay["zones"]
    bad = [(n, c, g[c[1]][c[0]]) for n, c in zones.items() if g[c[1]][c[0]] not in WALK]
    assert not bad, (place, bad)
    a = zones[lay["arrivee"]]
    assert g[a[1]][a[0]] == ".", (place, "arrival", a)
    things = THINGS.get(place, [])
    assert len({t["nom"] for t in things}) == len(things), (place, "two things with one name")
    links = _exits(place)
    assert links, (place, "an interior with no door out")
    for s in lay.get("sorties", []):
        x, y = s["dedans"]
        assert g[y][x] == ".", (place, "landing inside the door on free ground", s["nom"], s["dedans"])
    data = {"cols": COLS, "rows": ROWS, "image": f"map_{place}.jpg", "sombre": lay["sombre"], "arrivee": lay["arrivee"], "description": lay["description"],
            **({"variantes": [f"map_{pic(place, s)}.jpg" for s in styles(place) if s]} if lay.get("styles") and len(styles(place)) > 1 else {}),
            "zones": zones, "grille": g, "decor": [{"nom": n, "cases": c, **({"note": note} if note else {})} for n, c, note in lay["decor"]], "objets": things,
            "liens": links}
    for n, cases, _ in lay["decor"]:
        assert all(0 <= x0 <= x1 < COLS and 0 <= y0 <= y1 < ROWS for x0, y0, x1, y1 in cases), (place, n, cases)
    named = {(x, y) for _, cases, _ in lay["decor"] for x0, y0, x1, y1 in cases for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    bare = [(x, y) for y in range(ROWS) for x in range(COLS) if g[y][x] in "o#x" and (x, y) not in named]
    assert not bare, (place, "squares one climbs on, walls or drops with no name for the GM", bare)
    sys.path.insert(0, str(ROOT))
    from server.tactical import Board
    board = Board(ROOT / "data", ART)
    real = board._load
    board._load = lambda p: data if p == place else real(p)          # the board reads this map from here, not from data/maps
    board.reset([{"id": f"p{i}", "nom": f"Essai {i}", "niveau": 3} for i in range(5)])
    board._enter(place)
    refused = sorted({t["nom"] for t in things} - {o["nom"] for o in board.objects.values()})
    assert not refused, (place, "refused by the rules of the board", refused)
    for t in things:          # a kind that only exists painted is painted; a state is one of its kind
        kind = board.kinds()[t["genre"]]
        assert t.get("etat", kind["defaut"]) in kind["etats"] and (t.get("peint") or not kind.get("peint_seul")), (place, t["nom"])
    traps = [o for o in board.objects.values() if board._trap(o) and not o.get("manuel")]
    caught = [(t["nom"], o["nom"]) for t in board.tokens.values() for o in traps if o["x"] <= t["x"] < o["x"] + o["w"] and o["y"] <= t["y"] < o["y"] + o["h"]]
    assert sum(t["pj"] for t in board.tokens.values()) == 5 and not caught and all(g[t["y"]][t["x"]] == "." and not board._blocked(t["x"], t["y"]) for t in board.tokens.values()), (place, "the party's arrival", caught)
    seen, todo = {tuple(a)}, [tuple(a)]          # every named zone and every door out can be walked to from where the party arrives
    while todo:
        x, y = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (x + dx, y + dy)
                if n not in seen and 0 <= n[0] < COLS and 0 <= n[1] < ROWS and g[n[1]][n[0]] in WALK:
                    seen.add(n)
                    todo.append(n)
    lost = [z for z, c in zones.items() if tuple(c) not in seen and not lay.get("apart", {}).get(z)]
    assert not lost, (place, "zones one cannot walk to", lost)
    shut = [k["nom"] for k in links if not any((cx + dx, cy + dy) in seen for c in k["cases"] for cx, cy in [c[:2]] for dx in (-1, 0, 1) for dy in (-1, 0, 1))]
    assert not shut, (place, "doors out one cannot reach", shut)
    if lay["sombre"] and not lay.get("sans_feu"):
        assert any(board._state(o).get("lumiere") for o in board.objects.values()), (place, "a dark map with no light among its things")
    return data


def build(place: str) -> None:
    if "grid" not in L[place]:
        print(f"{place}: no grid yet (only its sketch)")
        return
    data = whole(place)
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / f"{place}.json.tmp"          # written beside, then moved in one step: nobody reads half a file
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import map_view          # the map's "vue" (dessus / oblique) is kept (DND-l2n0)
    data = map_view.keep(place, data, 'dessus')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, MAPS / f"{place}.json")
    print(f"{place}: {sum(r.count('.') for r in data['grille'])} free, {len(data['objets'])} things, {len(data['liens'])} links")


# ================= the outdoor side: doors, marks, English names =================
def to_floor(m: dict, cell) -> list[int]:
    """A square of a calibrated board's flat grid -> the square of its floor grid under the same spot of the picture (server/floorgrid.py),
    for a door whose "sol_cases" / "sol_arrivee" are not written by hand."""
    sys.path.insert(0, str(ROOT))
    from server.floorgrid import convert
    one = convert({**m, "zones": {"z": list(cell)}, "objets": [], "decor": []}, None)
    return one["sol_zones"]["z"]


def doors() -> None:
    """Every outdoor map named in DOORS, EXISTING or MARKS gets its door links ("liens", and "sol_liens" on a calibrated board) to the
    interiors that are built, its building's scenery says which interior (or "sans_interieur"); an existing interior of EXISTING gets its
    way back out; data/places_en.json gets the English names. Links that are not these doors (a ladder, a drainpipe) are kept as they are."""
    ours = set(L)
    pairs = {(e["vers"], e["nom"]) for e in EXISTING} | {(e["dehors"], e["sortie"]["nom"]) for e in EXISTING if e.get("sortie")}
    touched = sorted({d["dehors"] for d in DOORS} | {e["dehors"] for e in EXISTING} | {e["vers"] for e in EXISTING if e.get("sortie")} | set(MARKS))
    for place in touched:
        path = MAPS / f"{place}.json"
        m = json.loads(path.read_text(encoding="utf-8"))
        mine = [d for d in DOORS if d["dehors"] == place and (MAPS / f"{d['vers']}.json").exists()]
        mine += [{**e, "sortie": (e.get("sortie") or {}).get("nom"), "_dedans": e["dedans"]} for e in EXISTING if e["dehors"] == place]
        backs = [e for e in EXISTING if e["vers"] == place and e.get("sortie")]          # "sortie": None, a way one only takes one way (marques.py)
        assert not (backs and m.get("sol")), (place, "a way back written onto a calibrated board: put that board as \"dehors\" (marques.py)")
        for key, cells in (("liens", "cases"), ("sol_liens", "sol_cases")):
            if key == "sol_liens" and not m.get("sol"):
                continue
            kept = [k for k in m.get(key, []) if k.get("vers") not in ours and (k.get("vers"), k.get("nom")) not in pairs]
            new = []
            for d in mine:
                if key == "sol_liens" and not d.get(cells):          # not written by hand: the same spots of the picture on the floor grid
                    d = {**d, "sol_cases": [to_floor(m, c) for c in d["cases"]], "sol_arrivee": d.get("sol_arrivee") or to_floor(m, d["dehors_arrivee"])}
                assert d.get(cells), (place, d["nom"], "no cases")
                inside = d.get("_dedans") or next(s for s in L[d["vers"]]["sorties"] if s["nom"] == d["sortie"])["dedans"]
                new.append({"nom": d["nom"], "en": d["en"], "cases": d[cells], "vers": d["vers"], "arrivee": inside, "sens": d.get("sens", "entrer"),
                            "moyen": d.get("moyen", "porte"), **({"dans": d["dans"]} if d.get("dans") else {})})
            for e in backs:          # the existing interior's way back out, to the square in front of the door outside
                outdoor = json.loads((MAPS / f"{e['dehors']}.json").read_text(encoding="utf-8"))
                back = {"entrer": "sortir", "bas": "haut", "haut": "bas"}[e.get("sens", "entrer")]
                new.append({"nom": e["sortie"]["nom"], "en": e["sortie"]["en"], "cases": e["sortie"]["cases"], "vers": e["dehors"], "arrivee": e["dehors_arrivee"],
                            **({"arrivee_sol": e.get("sol_arrivee") or to_floor(outdoor, e["dehors_arrivee"])} if outdoor.get("sol") else {}),
                            "sens": back, "moyen": e["sortie"].get("moyen") or e.get("moyen", "porte")})          # a trapdoor above, a stair below
            m[key] = kept + new
            if not m[key]:
                m.pop(key)
        names = {it["nom"]: it for it in m.get("decor", [])} | {it["nom"]: it for it in m.get("sol_decor", [])}
        for it in m.get("decor", []) + m.get("sol_decor", []):
            if it.get("interieur"):
                it.pop("interieur")
        for d in mine:
            if d.get("decor"):
                assert d["decor"] in names, (place, "no scenery named", d["decor"])
                for it in m.get("decor", []) + m.get("sol_decor", []):
                    if it["nom"] == d["decor"]:
                        it["interieur"] = d["vers"]
                        it.pop("sans_interieur", None)
        for name, how in MARKS.get(place, {}).items():
            assert name in names and how in ("ici", "aucun"), (place, name, how)
            for it in m.get("decor", []) + m.get("sol_decor", []):
                if it["nom"] == name and not it.get("interieur"):
                    it["sans_interieur"] = how
        tmp = OUT / f"{place}.json.tmp"
        OUT.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        os.replace(tmp, path)
        print(f"{place}: {len(mine)} doors in, {len(backs)} ways back, {len(MARKS.get(place, {}))} marks")
    pe = ROOT / "data" / "places_en.json"
    names = json.loads(pe.read_text(encoding="utf-8"))
    names["names"].update(EN)
    tmp = OUT / "places_en.json.tmp"
    tmp.write_text(json.dumps(names, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, pe)
    print(f"places_en: {len(EN)} names")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "doors":
        doors()
        sys.exit(0)
    if cmd == "spent":
        for lot, n in spent().items():
            print(f"{lot}: {n} paints, {n * PRICE:.2f} USD of {LOTS[lot]:.2f} estimated (cap {LOTS[lot] * OVER:.2f})")
        sys.exit(0)
    names = list(L) if sys.argv[2:] == ["all"] and cmd != "paint" else sys.argv[2:]          # each paint is paid: its places by name, always
    unknown = [n for n in names if n.partition(":")[0] not in L]
    if cmd not in ("sketch", "paint", "keep", "build") or not names or unknown:
        sys.exit(__doc__ + f"\nunknown or missing names: {unknown}\nmaps: {' '.join(L)}")
    OUT.mkdir(parents=True, exist_ok=True)
    if cmd == "sketch":
        for p in names:
            sketch(p).save(OUT / f"sketch_{p}.png")
            print(OUT / f"sketch_{p}.png")
    elif cmd == "paint":
        with ThreadPoolExecutor(6) as pool:
            for line in pool.map(paint, names):
                print(line, flush=True)
    elif cmd == "keep":
        for p in names:
            keep(p)
    else:
        for p in names:
            build(p)
