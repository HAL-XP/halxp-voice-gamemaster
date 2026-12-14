"""The Val-Royal holds together (DND-nxg, Alex 14 Dec 2026: « plus de one-shots reliés au lore et à l'open world », « un setting plus
classique (forêt, château…) »), without a server and without the network: its region spec for tools/world_region.py, its town on the
open world's board, its four laddered one-shots (levels 1-2, 3-4, 5-6, 7-8) in French and English, and the plan of its new battle maps.

Phase A wrote the words and the plans; phase B painted the region, built the six maps (tools/build_val_royal_maps.py) and the covers, and
moved the one-shots from data/monde/regions/val-royal-aventures/ to data/adventures/, where the players see them. A planned map that is
built is checked as built: its grid, its zones, its picture, its things on the board (the portcullis, the ram of Fort-Gué).
Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
Usage: python bench/val_royal_test.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REGION = DATA / "monde" / "regions"
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail and not ok else ""), flush=True)


LADDER = {"unique-sceau-de-hautemure": [1, 2], "unique-chasse-du-cerf-blanc": [3, 4],
          "unique-veilleurs-de-corbelle": [5, 6], "unique-siege-de-fort-gue": [7, 8]}
def _family():
    """The family's names, never written in a file that goes public: the table's own sheets and the export's private list (both stay out of
    the public copy, where this check has nothing to look for)."""
    names = set()
    for f in (ROOT / "data" / "characters").glob("*.json"):
        try:
            names.add(json.loads(f.read_text(encoding="utf-8")).get("nom", "").split()[0])
        except (OSError, ValueError, IndexError, AttributeError):
            pass
    try:
        private = re.search(r'PRIVATE = re\.compile\(r"([^"]+)"', (ROOT / "tools" / "export_public.py").read_text(encoding="utf-8")).group(1)
        names |= {n for n in private.split("|") if re.fullmatch(r"(\\b)?[A-Z][a-zé]+(\\b)?", n)}
    except (OSError, AttributeError):
        pass
    names = {n.replace("\\b", "") for n in names if n}
    return re.compile(r"\b(" + "|".join(map(re.escape, sorted(names))) + r")\b") if names else re.compile(r"(?!x)x")


FAMILY = _family()
cues = json.loads((DATA / "audio_cues.json").read_text(encoding="utf-8"))
beasts = {m["nom"] for m in json.loads((DATA / "monstres.json").read_text(encoding="utf-8"))["monstres"]}
beasts |= set(re.findall(r"^## .*?\(([^)]+)\)", (DATA / "srd" / "monsters.md").read_text(encoding="utf-8"), re.M))
items = {o["nom"] for o in json.loads((DATA / "objets_magiques.json").read_text(encoding="utf-8"))["objets"]}
items |= {re.sub(r"^Potions ", "Potion ", i) for i in items}
maps = {p.stem for p in (DATA / "maps").glob("*.json")}
sys.path.insert(0, str(ROOT))
from server.tactical import Board, _key  # noqa: E402

board = Board(DATA, ROOT / "web" / "art")
board.reset([{"id": "a", "nom": "Essai", "niveau": 1}])
plan = json.loads((REGION / "val-royal-maps.json").read_text(encoding="utf-8"))
planned = {m["id"]: m for m in plan["cartes"]}
names_en = json.loads((DATA / "places_en.json").read_text(encoding="utf-8"))["names"]
world = json.loads((DATA / "monde" / "terres.json").read_text(encoding="utf-8"))
spec = json.loads((REGION / "val-royal.json").read_text(encoding="utf-8"))


def where(adv: str, lang: str, suffix: str) -> Path:
    """An adventure's file: data/adventures/ once it is released, else the region's waiting folder."""
    sub = "" if lang == "fr" else "en/"
    for base in (DATA / "adventures", REGION / "val-royal-aventures"):
        if (base / f"{sub}{adv}{suffix}").exists():
            return base / f"{sub}{adv}{suffix}"
    return DATA / "adventures" / f"{sub}{adv}{suffix}"


def sheets_fr(text: str) -> set:
    """Sheet names in « (fiche « X ») » and « (fiches « X », « Y ») »."""
    out = set()
    for group in re.findall(r"fiches? ((?:« [^»]+ »(?:, | et )?)+)", text):
        out |= set(re.findall(r"« ([^»]+) »", group))
    return out


def sheets_en(text: str) -> set:
    out = set()
    for group in re.findall(r'(?:stat blocks?|cards?) ((?:"[^"]+"(?:, | and )?)+)', text):
        out |= set(re.findall(r'"([^"]+)"', group))
    return out


def known(name: str) -> bool:
    return name in beasts or name in items or name.split(",")[0] in items


def sections(text: str) -> int:
    return len(re.findall(r"^## ", text, re.M))


# ---------------------------------------------------------------- the map plan
check("the map plan has 1 to 10 new maps, all of them built", 1 <= len(planned) <= 10 and set(planned) <= maps, str(sorted(set(planned) - maps)))
for mid, m in planned.items():
    g = m.get("croquis", [])
    ok = len(g) == m.get("rows") == 16 and all(len(r) == m.get("cols") == 24 for r in g) and all(set(r) <= set(".#o~x") for r in g)
    zones = {z["nom"]: z["case"] for z in m.get("zones", [])}
    free = all(g[y][x] in ".o" for x, y in zones.values()) if ok else False
    inside = all(0 <= o["case"][0] < 24 and 0 <= o["case"][1] < 16 for o in m.get("objets", []))
    check(f"[plan {mid}] a 24x16 sketch, its zones on free ground, its things on the map, its arrival a zone, a painting, an English name",
          ok and free and inside and m.get("arrivee") in zones and len(m.get("peinture", "")) > 100 and m.get("nom_en") and names_en.get(m["nom"]) == m["nom_en"], mid)
    if mid not in maps:
        continue
    b = json.loads((DATA / "maps" / f"{mid}.json").read_text(encoding="utf-8"))
    g = b["grille"]
    check(f"[map {mid}] built 24x16 with its picture and its prompt, the plan's zones on ground one can stand on, the arrival on free ground",
          len(g) == 16 and all(len(r) == 24 and set(r) <= set(".#o~x") for r in g) and (ROOT / "web" / "art" / b["image"]).exists()
          and (ROOT / "web" / "art" / b["image"]).with_suffix(".prompt.txt").exists() and set(zones) <= set(b["zones"])
          and all(g[y][x] in ".o~" for x, y in b["zones"].values()) and b["arrivee"] == m["arrivee"] and g[b["zones"][b["arrivee"]][1]][b["zones"][b["arrivee"]][0]] == "."
          and b["sombre"] == m["sombre"], str(sorted(set(zones) - set(b["zones"]))))
    board._enter(mid)
    on = {o["nom"] for o in board.objects.values()}
    check(f"[map {mid}] the things of the plan are on the map, and the board takes every thing where it was put",
          {o["nom"] for o in m["objets"]} <= {o["nom"] for o in b["objets"]} and {o["nom"] for o in b["objets"]} == on,
          str(sorted({o["nom"] for o in m["objets"]} - {o["nom"] for o in b["objets"]}) or sorted({o["nom"] for o in b["objets"]} - on)))

# ---------------------------------------------------------------- the four one-shots
model_keys = set(json.loads((DATA / "adventures" / "unique-horloge-de-maitre-cadran.fiche.json").read_text(encoding="utf-8")))
texts = {}
for adv, levels in LADDER.items():
    paths = {(lang, suf): where(adv, lang, suf) for lang in ("fr", "en") for suf in (".md", ".fiche.json")}
    check(f"[{adv}] its French and English text and card exist", all(p.exists() for p in paths.values()), str([str(p) for p in paths.values() if not p.exists()]))
    if not all(p.exists() for p in paths.values()):
        continue
    fr, en = paths["fr", ".md"].read_text(encoding="utf-8"), paths["en", ".md"].read_text(encoding="utf-8")
    texts[adv] = fr
    for lang in ("fr", "en"):
        card = json.loads(paths[lang, ".fiche.json"].read_text(encoding="utf-8"))
        check(f"[{adv}] its {lang} card has the models' keys, levels {levels}, 3 to 5 players, its cover aventure_{adv}.jpg",
              model_keys <= set(card) and all(card.get(k) for k in model_keys) and card["niveaux"] == levels and card["joueurs"] == [3, 5] and card["image"] == f"aventure_{adv}.jpg", str({k: card.get(k) for k in ("niveaux", "joueurs", "image")}))
    check(f"[{adv}] the English text has as many sections as the French ({sections(fr)})", sections(fr) == sections(en) >= 9, f"{sections(fr)} / {sections(en)}")
    for need in ("## L'essentiel pour le MJ", "## Personnages non joueurs", "## Lieux (identifiants pour `lieu`)", "## Fin", "## Échelle de difficulté", "## Quand un sort fait sauter une scène", "## Minutage", "Accroche pour la suite"):
        if need not in fr:
            check(f"[{adv}] has « {need} »", False)
    lo, hi = levels
    scale = fr.split("## Échelle")[1] if "## Échelle" in fr else ""
    check(f"[{adv}] its scale speaks of level {lo} and level {hi}", all(re.search(rf"[Nn]iveau {n}\b", scale) for n in levels))
    line = next((l for l in fr.split("## Lieux")[1].splitlines()[1:] if "`" in l), "") if "## Lieux" in fr else ""
    places = re.findall(r"`([a-z_]+)`", line)
    used = set(re.findall(r"Lieu `([a-z_]+)`", fr))
    check(f"[{adv}] its {len(places)} places are built maps or planned ones", places and all(p in maps or p in planned for p in places), str([p for p in places if p not in maps and p not in planned]))
    check(f"[{adv}] every scene is played in one of its places", used and used <= set(places), str(sorted(used - set(places))))
    things = {o["nom"] for p in places for o in (json.loads((DATA / "maps" / f"{p}.json").read_text(encoding="utf-8")).get("objets", []) if p in maps else planned[p]["objets"] if p in planned else [])}
    lost = set()
    for line in re.findall(r"\[CARTE\] (\{.*?\})`", fr + en):
        for o in json.loads(line).get("objets", []):
            if "case" in o:          # a new thing laid on the map carries its square (and its kind: the board makes nothing without one)
                if o.get("nom") not in things and not o.get("genre"):
                    lost.add(o.get("nom"))
                things.add(o.get("nom"))
            elif o.get("nom") not in things:
                lost.add(o.get("nom"))
    check(f"[{adv}] the things its [CARTE] lines change are on its maps", not lost, str(sorted(lost)))
    bad = sorted(n for n in sheets_fr(fr) if not known(n))
    check(f"[{adv}] its {len(sheets_fr(fr))} French sheets are in the SRD bestiary or the magic items", sheets_fr(fr) and not bad, str(bad))
    bad = sorted(n for n in sheets_en(en) if not known(n))
    check(f"[{adv}] its English sheets are in the SRD bestiary or the magic items, the same as the French", not bad and sheets_en(en) <= sheets_fr(fr) | items, str(bad or sorted(sheets_en(en) - sheets_fr(fr))))
    sounds = [("ambience", s) for s in re.findall(r"ambiance `([a-z_]+)`", fr)] + [("music", s) for l in re.findall(r"[Mm]usique (`[^\n.]+)", fr) for s in re.findall(r"`([a-z_]+)`", l)]
    check(f"[{adv}] its ambiences and musics exist", sounds and all(s in cues[k] for k, s in sounds), str(sorted({s for k, s in sounds if s not in cues[k]})))
    check(f"[{adv}] no first name of the family's players, no edition name", not FAMILY.search(fr + en) and not re.search(r"D&D|5\.5|Donjons et Dragons|Wizards", fr + en))

# ---------------------------------------------------------------- Fort-Gué on the board: its portcullis and its ram, as the adventure writes them
if "fort_gue" in maps and "unique-siege-de-fort-gue" in texts:
    siege = texts["unique-siege-de-fort-gue"]
    board._enter("fort_gue")
    RAM, WRECK = _key("bélier de la Horde"), _key("débris du bélier")
    gate = board.objects[_key("herse du pont")]
    cells = [(gate["x"] + i, gate["y"]) for i in range(gate["w"])]
    opened = gate["etat"] == "ouverte" and not any(board._blocked(x, y) for x, y in cells)
    board._set_things([{"nom": "herse du pont", "etat": "fermée"}])
    check("Fort-Gué's portcullis is open at the start and bars the bridge gate once closed", opened and all(board._blocked(x, y) for x, y in cells), gate["etat"])
    lines = [json.loads(l)["objets"] for l in re.findall(r"\[CARTE\] (\{.*?\})`", siege) if "bélier" in l]
    out = next((l for l in lines if any(o.get("retire") and o["nom"] == "bélier de la Horde" for o in l)), None)
    back = next((l for l in lines if any(o.get("case") and o["nom"] == "bélier de la Horde" for o in l)), None)
    ram = dict(board.objects[RAM])
    ok = bool(out and back)
    if ok:
        board._set_things(out)
        ok = RAM not in board.objects and board.objects.get(WRECK, {}).get("etat") == "brisée"
        board._set_things(back)
        again = board.objects.get(RAM, {})
        ok = ok and WRECK not in board.objects and all(again.get(k) == ram[k] for k in ("x", "y", "w", "h", "genre", "peint"))
    check("the ram of the Horde leaves the board under its wreckage and comes back where it is painted, as the adventure writes it", ok, str(lines))

# ---------------------------------------------------------------- the town on the open world's board
mo = (DATA / "adventures" / "monde-ouvert.md").read_text(encoding="utf-8")
mo_en = (DATA / "adventures" / "en" / "monde-ouvert.md").read_text(encoding="utf-8")
town = re.search(r"^## Hautemure.*?(?=^## )", mo, re.M | re.S)
check("the open world has a section for Hautemure, the region's town, in French and English", town and re.search(r"^## Highwall", mo_en, re.M))
check("the English open world has as many sections as the French", sections(mo) == sections(mo_en), f"{sections(mo)} / {sections(mo_en)}")
if town:
    t = town.group(0)
    contracts = re.findall(r"^- \*\*(.+?)\*\* \(niveaux (\d+) à (\d+)\)", t, re.M)
    check("the town has at least four contracts spread from level 1 to level 11", len(contracts) >= 4 and int(contracts[0][1]) == 1 and int(contracts[-1][2]) >= 9, str(contracts))
    cited = set(re.findall(r"\(`([a-z_]+)`\)", t)) | set(re.findall(r"Lieu[^`\n]{0,40}`([a-z_]+)`", t))          # « Lieu, une fois la région peinte : `x` » until phase B
    listed = set(re.findall(r"`([a-z_]+)`", mo.split("## Lieux")[1].split("## ")[0]))
    check(f"its {len(cited)} places are built or planned maps, and in the « Lieux » list", cited and all(p in maps or p in planned for p in cited) and cited <= listed, str(sorted(cited - listed) or [p for p in cited if p not in maps and p not in planned]))
    bad = sorted(n for n in sheets_fr(t) if not known(n))
    check(f"its {len(sheets_fr(t))} creatures are in the SRD bestiary", sheets_fr(t) and not bad, str(bad))
    rumours = re.findall(r"\(« ([^»]+) », niveaux", t)
    titles = {adv: (texts.get(adv, "").splitlines() or [""])[0].lstrip("# ").strip() for adv in LADDER}
    check("its rumours point to the four one-shots", set(titles.values()) <= set(rumours), str(sorted(set(titles.values()) - set(rumours))))

# ---------------------------------------------------------------- the region spec
x0, y0, x1, y1 = spec["boite"]
c = world.get("cadre") or [0, 0, 1, 1]
overlap = max(0, min(x1, c[2]) - max(x0, c[0])) * max(0, min(y1, c[3]) - max(y0, c[1]))
applied = any(r["id"] == spec["id"] for r in world.get("regions", []))          # painted: the world holds its places and roads
check("the region's box is inside the picture" + ("" if applied else " and outside the land as first painted"), 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1 and (applied or overlap == 0), f"{spec['boite']} / cadre {c}")
lieux = spec["lieux"]
if applied:
    check("the painted region is in the world with its box, places and roads",
          next(r for r in world["regions"] if r["id"] == spec["id"])["boite"] == spec["boite"] and set(lieux) <= set(world["lieux"])
          and {r["id"] for r in spec["routes"]} <= {r["id"] for r in world["routes"]})
else:
    check("no other region of the world overlaps it, its id is new", all(not (min(x1, r["boite"][2]) > max(x0, r["boite"][0]) and min(y1, r["boite"][3]) > max(y0, r["boite"][1])) and r["id"] != spec["id"] for r in world.get("regions", [])))
    check("its place and road ids are new to the world", not set(lieux) & set(world["lieux"]) and not {r["id"] for r in spec["routes"]} & {r["id"] for r in world["routes"]})
check(f"its {len(lieux)} places have a name, a kind, a note, u and v in 0..1",
      len(lieux) >= 8 and all(p.get("nom") and p.get("genre") and p.get("note") and 0 <= p["u"] <= 1 and 0 <= p["v"] <= 1 for p in lieux.values()))
ends = set(lieux) | set(world["lieux"])
routes = spec["routes"]
check(f"its {len(routes)} roads go between known places, take days, have new ids, their traces in the box",
      all(r["de"] in ends and r["a"] in ends and r.get("jours", 0) > 0 and (applied or all(0 <= u <= 1 and 0 <= v <= 1 for u, v in r.get("trace", []))) for r in routes)
      and len({r["id"] for r in routes}) == len(routes))
check("at least one road links it to a place of the Terres", any((r["de"] in lieux) != (r["a"] in lieux) for r in routes))
check("every place of the region can be reached by road", all(any(pid in (r["de"], r["a"]) for r in routes) for pid in lieux))
check("its adventures are the four one-shots, and they exist", spec["aventures"] == list(LADDER) and all(where(a, "fr", ".md").exists() for a in spec["aventures"]))
missing = [n for n in [spec["nom"], *(p["nom"] for p in lieux.values())] if n not in names_en]
check("every new place and the region have an English name", not missing, str(missing))
try:                                  # the tool's own check, before the painting, when its imports are there (PIL)
    sys.path.insert(0, str(ROOT / "tools"))
    import world_region  # noqa: E402
    if not applied:
        bad = world_region.check_spec(world, spec)
        check("tools/world_region.py accepts the spec", not bad, str(bad))
except ImportError as e:
    print(f"(tools/world_region.py not importable here: {e})")

print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
