"""The first campaign of the Val-Royal holds together, « La Couronne d'Aubry » (DND-vb7, Alex 14 Dec 2026: « un truc forêt / villages /
châteaux / cryptes / etc classique », no sea), without a server and without the network: its eight chapters (levels 3 to 10), French and
English, in data/adventures/ and served by the world (phase B moved them there from data/monde/regions/val-royal-campagne/ once their maps
and covers were painted); its eight battle maps, planned in val-royal-campagne-maps.json and built by tools/build_couronne_maps.py (their
grid, zones, picture, their things on the board, nobody put down on a trap); and the region's spec that tells its threat.

Each chapter has the sections of the other campaigns' chapters, its card, a level one higher than the last, follows the one before, plays
its scenes on built or planned maps, names only creatures of the SRD bestiary (and items of the SRD), sets its place on the world map with
journeys along real roads, and the French says nothing of the sea.
Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
Usage: python bench/couronne_test.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REGION = DATA / "monde" / "regions"
PARK = DATA / "adventures"          # where the chapters are (they waited in data/monde/regions/val-royal-campagne/ until phase B)
ART = ROOT / "web" / "art"
TITLE = "La Couronne d'Aubry"
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail and not ok else ""), flush=True)


sys.path.insert(0, str(ROOT))
from server.world import World  # noqa: E402
from server.tactical import Board, _key  # noqa: E402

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
SEA_FR = re.compile(r"\b(mers?|marées?|noy[ée]e?s?|noyade|estuaires?|mascaret|(?-i:Dormeuse)|vagues?|naufrag\w*|navires?|bateaux?|mouettes?|houle|ressac|écume|embruns?|goélands?|salée?s?)\b", re.I)
SEA_EN = re.compile(r"\b(seas?|tides?|estuary|drown\w*|waves?|shipwreck\w*|seagulls?|gulls?|surf|brine|Sleeper)\b", re.I)
cues = json.loads((DATA / "audio_cues.json").read_text(encoding="utf-8"))
beasts = {m["nom"] for m in json.loads((DATA / "monstres.json").read_text(encoding="utf-8"))["monstres"]}
items = {o["nom"] for o in json.loads((DATA / "objets_magiques.json").read_text(encoding="utf-8"))["objets"]}
items |= {re.sub(r"^Potions ", "Potion ", i) for i in items}
kinds = set(json.loads((DATA / "tokens.json").read_text(encoding="utf-8"))["types"])
thing_kinds = set(json.loads((DATA / "objets_carte.json").read_text(encoding="utf-8"))["genres"])
maps = {p.stem for p in (DATA / "maps").glob("*.json")}
plan = json.loads((REGION / "val-royal-campagne-maps.json").read_text(encoding="utf-8"))
planned = {m["id"]: m for m in plan["cartes"]}
names_en = json.loads((DATA / "places_en.json").read_text(encoding="utf-8"))["names"]
spec = json.loads((REGION / "val-royal.json").read_text(encoding="utf-8"))
model_keys = ("accroche", "resume", "duree", "joueurs", "niveaux", "ambiance", "image")
SECTIONS_FR = ["## Le niveau du groupe (à lire avant tout)", "## La campagne en ", "## Ce qui s'est passé avant", "## L'essentiel du chapitre pour le MJ",
               "## Personnages non joueurs", "## Lieux (identifiants pour `lieu`)", "## La carte du monde", "## Scène 1 ", "## Scène 2 ", "## Scène 3 ",
               "## Fin du chapitre", "## Échelle de difficulté", "## Quand un sort fait sauter une scène", "## Minutage"]
SECTIONS_EN = ["## The party's level (read this first)", "## The campaign in ", "## What happened before", "## The essentials of the chapter for the GM",
               "## Non-player characters", "## Places (identifiers for `lieu`)", "## The World Map", "## Scene 1 ", "## Scene 2 ", "## Scene 3 ",
               "## End of the Chapter", "## Difficulty scaling", "## When a spell skips a scene", "## Timing"]


def sheets_fr(text: str) -> set:
    out = set()
    for group in re.findall(r"fiches? ((?:« [^»]+ »(?:, | et )?)+)", text):
        out |= set(re.findall(r"« ([^»]+) »", group))
    return out


def sheets_en(text: str) -> set:
    out = set()
    for group in re.findall(r'(?:stat blocks?|cards?) ((?:"[^"]+"(?:, | and )?)+)', text):
        out |= set(re.findall(r'"([^"]+)"', group))
    return out


def sections(text: str) -> list:
    return re.findall(r"^## .*$", text, re.M)


def in_order(text: str, wanted: list) -> bool:
    at = -1
    for w in wanted:
        at = text.find(w, at + 1)
        if at < 0:
            return False
    return True


def things_of(place: str) -> set:
    if place in maps:
        return {o["nom"] for o in json.loads((DATA / "maps" / f"{place}.json").read_text(encoding="utf-8")).get("objets", [])}
    return {o["nom"] for o in planned.get(place, {}).get("objets", [])}


# ---------------------------------------------------------------- the eight chapters
chapters = {}
for p in sorted(PARK.glob("couronne-*.md")):
    m = re.match(r"couronne-(\d)-[a-z0-9-]+$", p.stem)
    if m:
        chapters[int(m.group(1))] = p.stem
check("eight chapters couronne-1-… to couronne-8-… in data/adventures", sorted(chapters) == list(range(1, 9)), str(sorted(chapters)))
check("nothing of the campaign is left in the parking folder", not list(REGION.glob("val-royal-campagne/**/couronne-*")))
world = World(DATA / "monde")
world.data = json.loads((DATA / "monde" / "terres.json").read_text(encoding="utf-8"))
world.id = "terres"
served = [r.get("aventures", []) for r in world.data.get("regions", []) if r.get("id") == "val-royal"]
check("the world serves the eight chapters, in its own list and in the Val-Royal's", all(c in world.data["aventures"] and served and c in served[0] for c in chapters.values()),
      str([c for c in chapters.values() if c not in world.data["aventures"] or not served or c not in served[0]]))
board = Board(DATA, ART)


def fresh(place: str, party: int = 1) -> None:
    """The place as a party first finds it."""
    board.reset([{"id": f"p{i}", "nom": f"Essai {i}", "niveau": 3} for i in range(party)])
    board.kept = {}
    board._enter(place)


def laid(text: str, places: list) -> list:
    """What goes wrong when the board is given the chapter's [CARTE] lines one after the other, each in the place the text has named last
    (« Lieu `x` » at the head of a scene, « lieu `x` » or « le lieu devient `x` » inside it; in « Lieux », the place its paragraph names first):
    a new thing the board refuses (a wall, an unknown kind), a thing that is not on that place, a state its kind has not."""
    wrong = []
    board.reset([{"id": "p0", "nom": "Essai", "niveau": 3}])
    board.kept, board.place, board.map = {}, None, None
    for part in re.split(r"\n(?=## )", text):
        index = part.startswith(("## Lieux", "## Places"))
        for block in (part.split("\n\n") if index else [part]):
            named = [(m.start(), m.group(1)) for m in re.finditer(r"`([a-z_]+)`" if index else r"(?:[Ll]ieu|[Pp]lace)[^`\n]{0,20}`([a-z_]+)`", block) if m.group(1) in places]
            if index:
                named = named[:1]
            for line in re.finditer(r"\[CARTE\] (\{.*?\})`", block):
                before = [p for at, p in named if at < line.start()]
                if not before:
                    continue
                if board.place != before[-1]:
                    board._enter(before[-1])          # the things of the place left are kept as they were, as at the table
                for o in json.loads(line.group(1)).get("objets", []):
                    had = board.objects.get(_key(o["nom"])) or next((v for k, v in board.objects.items() if _key(o["nom"]) in k or k in _key(o["nom"])), None)
                    board._set_things([o])
                    now = board.objects.get(_key(o["nom"]))
                    if o.get("retire"):
                        continue          # taking away a thing of another story that is already gone does no harm
                    if not had and not now:
                        wrong.append(f"{before[-1]}: {o['nom']} refused")
                    elif "etat" in o and not board._state_name((now or had)["genre"], o["etat"]):
                        wrong.append(f"{before[-1]}: {o['nom']} has no state {o['etat']}")
    return wrong


used_maps, titles, last_lo = set(), [], 0
for n in range(1, 9):
    adv = chapters.get(n)
    if not adv:
        continue
    paths = {"fr": PARK / f"{adv}.md", "en": PARK / "en" / f"{adv}.md", "fr card": PARK / f"{adv}.fiche.json", "en card": PARK / "en" / f"{adv}.fiche.json"}
    check(f"[{n}] French and English text and card exist", all(p.exists() for p in paths.values()), str([k for k, p in paths.items() if not p.exists()]))
    if not all(p.exists() for p in paths.values()):
        continue
    fr, en = paths["fr"].read_text(encoding="utf-8"), paths["en"].read_text(encoding="utf-8")
    first = fr.splitlines()[0]
    tm = re.match(rf"# {re.escape(TITLE)}, chapitre {n} : (.+)$", first)
    check(f"[{n}] its title line « # {TITLE}, chapitre {n} : … »", tm, first)
    titles.append(tm.group(1).strip() if tm else "")
    check(f"[{n}] its English title line « # The Crown of Aubry, Chapter {n}: … »", re.match(rf"# The Crown of Aubry, Chapter {n}: .+$", en.splitlines()[0]), en.splitlines()[0])
    follows = re.search(r"^Suite de : (.+)$", fr, re.M)
    back = re.findall(r"`([a-z0-9-]+)`", follows.group(1)) if follows else []
    if n > 1:
        check(f"[{n}] follows chapter {n - 1}", chapters.get(n - 1) in back, str(back))
    exists = all((PARK / f"{b}.md").exists() or (DATA / "adventures" / f"{b}.md").exists() for b in back)
    check(f"[{n}] what it follows exists", exists, str(back))
    sequel = re.search(r"^Sequel to: (.+)$", en, re.M)
    check(f"[{n}] the English follows the same chapters", re.findall(r"`([a-z0-9-]+)`", sequel.group(1) if sequel else "") == back)
    check(f"[{n}] has the sections of a campaign chapter, in order", in_order(fr, SECTIONS_FR), str([s for s in SECTIONS_FR if s not in fr]))
    check(f"[{n}] the English has the same sections, in order", in_order(en, SECTIONS_EN), str([s for s in SECTIONS_EN if s not in en]))
    check(f"[{n}] the English has as many sections as the French ({len(sections(fr))})", len(sections(fr)) == len(sections(en)), f"{len(sections(fr))} / {len(sections(en))}")
    check(f"[{n}] scenes have durations", all(re.search(r"\(\d+", s) for s in sections(fr) if s.startswith("## Scène")), str([s for s in sections(fr) if s.startswith("## Scène") and not re.search(r"\(\d+", s)]))
    lo = n + 2
    hi = min(lo + 1, 10)
    for lang in ("fr", "en"):
        card = json.loads(paths[lang + " card"].read_text(encoding="utf-8"))
        check(f"[{n}] its {lang} card has hook, summary, length, players 3-5, levels {[lo, hi]}, ambience, cover aventure_{adv}.jpg",
              all(card.get(k) for k in model_keys) and card["joueurs"] == [3, 5] and card["niveaux"] == [lo, hi] and card["image"] == f"aventure_{adv}.jpg",
              str({k: card.get(k) for k in ("niveaux", "joueurs", "image")}))
    check(f"[{n}] its cover is painted (web/art/aventure_{adv}.jpg, with its prompt)", (ART / f"aventure_{adv}.jpg").exists() and (ART / f"aventure_{adv}.prompt.txt").exists())
    check(f"[{n}] the levels climb (chapter {n} starts at level {lo})", lo > last_lo)
    last_lo = lo
    head = fr.split("## La campagne")[0]
    check(f"[{n}] written for level {lo}", re.search(rf"niveau {lo}\b", head), head[:200])
    scale = fr.split("## Échelle")[1].split("\n## ")[0] if "## Échelle" in fr else ""
    check(f"[{n}] its scale speaks of level {lo} and level {hi}, and of PX", all(re.search(rf"[Nn]iveau {k}\b", scale) for k in (lo, hi)) and "PX" in scale)
    end = fr.split("## Fin du chapitre")[1].split("\n## ")[0] if "## Fin du chapitre" in fr else ""
    if n < 8:
        check(f"[{n}] the end grants level {lo + 1} (`niveau`)", re.search(rf"niveau {lo + 1}\b", end) and "`niveau`" in end)
        check(f"[{n}] the end hooks the next chapter", re.search(r"[Aa]ccroche", end))
    line = next((l for l in fr.split("## Lieux")[1].splitlines()[1:] if "`" in l), "") if "## Lieux" in fr else ""
    places = re.findall(r"`([a-z_]+)`", line)
    used = set(re.findall(r"Lieu `([a-z_]+)`", fr))
    used_maps |= set(places)
    check(f"[{n}] its {len(places)} places are built maps", places and all(p in maps for p in places), str([p for p in places if p not in maps]))
    check(f"[{n}] every scene is played in one of its places", used and used <= set(places), str(sorted(used - set(places))))
    check(f"[{n}] the English plays the same places", set(re.findall(r"Place `([a-z_]+)`", en)) == used, str(sorted(set(re.findall(r"Place `([a-z_]+)`", en)) ^ used)))
    things = set().union(*(things_of(p) for p in places)) if places else set()
    lost = set()
    for js in re.findall(r"\[CARTE\] (\{.*?\})`", fr + en):
        try:
            objs = json.loads(js).get("objets", [])
        except json.JSONDecodeError:
            lost.add("bad json: " + js[:40])
            continue
        for o in objs:
            if "case" in o:
                if o.get("nom") not in things and o.get("genre") not in thing_kinds:
                    lost.add(o.get("nom"))
                things.add(o.get("nom"))
            elif o.get("nom") not in things:
                lost.add(o.get("nom"))
    check(f"[{n}] the things its [CARTE] lines change are on its maps", not lost, str(sorted(lost)))
    wrong = laid(fr, places) + laid(en, places)
    check(f"[{n}] the board takes every [CARTE] line where the chapter writes it: new things on ground one can stand on, states their kind has", not wrong, str(wrong))
    bad = sorted(s for s in sheets_fr(fr) if s not in beasts and s not in items)
    check(f"[{n}] its {len(sheets_fr(fr))} sheets are SRD creatures (data/monstres.json) or magic items", sheets_fr(fr) and not bad, str(bad))
    check(f"[{n}] it fights SRD creatures", any(s in beasts for s in sheets_fr(fr)))
    bad = sorted(s for s in sheets_en(en) if s not in beasts and s not in items)
    check(f"[{n}] its English sheets are the same SRD names", not bad and sheets_en(en) <= sheets_fr(fr), str(bad or sorted(sheets_en(en) - sheets_fr(fr))))
    tk = sorted(set(re.findall(r"[Tt]ype de pion « ([^»]+) »", fr)))
    check(f"[{n}] its {len(tk)} token types exist", all(k in kinds for k in tk), str([k for k in tk if k not in kinds]))
    sounds = [("ambience", s) for s in re.findall(r"ambiance `([a-z_]+)`", fr)] + [("music", s) for l in re.findall(r"[Mm]usique (`[^\n.]+)", fr) for s in re.findall(r"`([a-z_]+)`", l)]
    check(f"[{n}] its ambiences and musics exist", sounds and all(s in cues[k] for k, s in sounds), str(sorted({s for k, s in sounds if s not in cues[k]})))
    monde_fr = re.findall(r"\[MONDE\] (\{.*?\})`", fr)
    check(f"[{n}] the English has the same [MONDE] lines", sorted(set(monde_fr)) == sorted(set(re.findall(r"\[MONDE\] (\{.*?\})`", en))))
    put = re.search(r'\[MONDE\] \{"lieu": "([^"]+)"\}', fr)
    check(f"[{n}] it sets its place on the world map, a place of the Val-Royal", put and world.place(put.group(1)) in spec["lieux"], put.group(1) if put else "none")
    cards = set(re.findall(r'\[MONDE\] \{"carte": "([^"]+)"\}', fr))
    check(f"[{n}] it hands out the « Carte du Val-Royal » (to a party that lacks it), and only maps of the world", "Carte du Val-Royal" in cards and all(world._card(c) for c in cards), str(cards))
    goes = sorted(set(re.findall(r'"voyage": \{"vers": "([^"]+)"\}', fr)))
    check(f"[{n}] its journeys go to places of the world", all(world.place(g) for g in goes), str([g for g in goes if not world.place(g)]))
    if put and all(world.place(g) for g in goes):
        froms = [world.place(put.group(1))] + [world.place(g) for g in goes]
        moved = [any(f != world.place(g) and world.road(f, world.place(g)) for f in froms) for g in goes]
        check(f"[{n}] its journeys ({', '.join(goes) or 'none'}) follow roads from where it starts or from one another", all(moved), str(dict(zip(goes, moved))))
    sea = sorted(set(m.group(0) for m in SEA_FR.finditer(fr + paths["fr card"].read_text(encoding="utf-8"))))
    check(f"[{n}] the French says nothing of the sea", not sea, str(sea))
    sea = sorted(set(m.group(0) for m in SEA_EN.finditer(en + paths["en card"].read_text(encoding="utf-8"))))
    check(f"[{n}] the English says nothing of the sea", not sea, str(sea))
    check(f"[{n}] no first name of the family's players, no edition name", not FAMILY.search(fr + en) and not re.search(r"D&D|5\.5|Donjons et Dragons|Wizards", fr + en))

# ---------------------------------------------------------------- the exotic creatures woven into the chapters (DND-vrh, promised 14 Dec 2026)
# chapter: (stat block, French name as the scale prices it, token type, place, zones where it stands, how many as written)
EXOTIC = {
    1: [("Griffon", "griffon", "griffon", "basse_cour_de_hautemure", ["écuries"], 1)],
    2: [("Harpy", "harpie", "harpie", "peage_des_bornes", ["éboulis du nord"], 3)],
    3: [("Giant Spider", "araignée géante", "araignee geante", "antre_de_la_ronce", ["arbres aux offrandes"], 2)],
    4: [("Gargoyle", "gargouille", "gargouille", "abbaye_des_gisants", ["tour sans cloche", "jardin du cloître"], 2)],
    5: [("Griffon", "griffon", "griffon", "cour_de_griffemont", ["chemin de ronde ouest", "chemin de ronde est"], 2)],
    6: [("Griffon", "griffon", "griffon", "abbaye_des_gisants", ["tour sans cloche", "jardin du cloître"], 1)],
    7: [("Wyvern", "vouivre", "vouivre", "gue_du_bois", ["amont"], 1)],
    8: [("Griffon", "griffon", "griffon", "basse_cour_de_hautemure", ["milieu de la cour", "perron du donjon"], 2)],
}
BUDGET4 = {lvl: tuple(4 * b for b in row) for lvl, row in {3: (150, 225, 400), 4: (250, 375, 500), 5: (500, 750, 1100), 6: (600, 1000, 1400),
                                                             7: (750, 1300, 1700), 8: (1000, 1700, 2100), 9: (1300, 2000, 2600), 10: (1600, 2300, 3100)}.items()}
srd = {m["nom"]: m for m in json.loads((DATA / "monstres.json").read_text(encoding="utf-8"))["monstres"]}
books = ({m["nom"] for m in json.loads((DATA / "monstres_mm.json").read_text(encoding="utf-8")).get("monstres", [])} if (DATA / "monstres_mm.json").exists() else set()) | set(srd)          # the public copy has no books
token_img = json.loads((DATA / "tokens.json").read_text(encoding="utf-8"))["types"]
figs = json.loads((ART / "fig" / "index.json").read_text(encoding="utf-8"))
check("every chapter has an exotic creature woven in", sorted(EXOTIC) == list(range(1, 9)))
for n, rows in EXOTIC.items():
    adv = chapters.get(n)
    if not adv:
        continue
    fr = (PARK / f"{adv}.md").read_text(encoding="utf-8")
    en = (PARK / "en" / f"{adv}.md").read_text(encoding="utf-8")
    lo, hi = n + 2, min(n + 3, 10)
    scale = fr.split("## Échelle")[1].split("\n## ")[0] if "## Échelle" in fr else ""
    for sheet, nom, kind, place, zones, count in rows:
        m = srd.get(sheet)
        check(f"[{n}] {sheet}: in the SRD bestiary (data/monstres.json), so in both content modes", m is not None and sheet in books)
        check(f"[{n}] {sheet}: named by its stat block in French and English", f"fiche « {sheet} »" in fr and f'stat block "{sheet}"' in en)
        img = token_img.get(kind, "")
        check(f"[{n}] {sheet}: its token type « {kind} » exists, with its token picture and a figurine", kind in kinds and (ART / img).exists() and img in figs,
              f"{kind} -> {img or 'no type'}")
        check(f"[{n}] {sheet}: the French and English give its token type", f"ype de pion « {kind} »" in fr and f"oken type « {kind} »" in en)
        b = json.loads((DATA / "maps" / f"{place}.json").read_text(encoding="utf-8")) if place in maps else {}
        check(f"[{n}] {sheet}: stands on {place}, a map of the chapter, in its zones {zones}", b and all(z in b.get("zones", {}) for z in zones)
              and place in set(re.findall(r"Lieu `([a-z_]+)`", fr)), str([z for z in zones if z not in b.get("zones", {})]))
        scenes = [s for s in re.split(r"\n(?=## )", fr) if s.startswith("## Scène") and re.search(rf"Lieu `{place}`", s)]
        here = [p for s in scenes for p in s.split("\n") if f"fiche « {sheet} »" in p and all(f"« {z} »" in p for z in zones)]
        check(f"[{n}] {sheet}: the scene played on {place} brings it in with its zones, and the chapter gives its tactics", here
              and any("actique" in p and f"fiche « {sheet} »" in p for p in fr.split("\n")))
        scenes_en = [s for s in re.split(r"\n(?=## )", en) if s.startswith("## Scene") and re.search(rf"Place `{place}`", s)]
        here_en = [p for s in scenes_en for p in s.split("\n") if f'stat block "{sheet}"' in p and all(f'"{z}"' in p for z in zones)]
        check(f"[{n}] {sheet}: the English scene does the same", here_en and any("actics" in p and f'stat block "{sheet}"' in p for p in en.split("\n")))
        if m:
            cr = eval(m["cr"], {"__builtins__": {}}) if "/" in m["cr"] else float(m["cr"])
            check(f"[{n}] {sheet} (CR {m['cr']}, {m['xp']} XP x{count}) fits levels {lo}-{hi}: CR at most {hi}, as written under a Moderate fight for four on its own",
                  cr <= hi and m["xp"] * count <= BUDGET4[lo][1], f"{m['xp'] * count} > {BUDGET4[lo][1]}")
            xp = f"{m['xp']:,}".replace(",", " ")
            check(f"[{n}] {sheet}: the difficulty scale prices it (« {nom} {xp} »)", re.search(rf"\b(un|une|la|le) {re.escape(nom)} {xp}\b", scale), scale[:120])

# ---------------------------------------------------------------- the plan of the new maps
check(f"the plan has 8 to 12 new maps ({len(planned)})", 8 <= len(planned) <= 12)
check("every planned map is played by a chapter", set(planned) <= used_maps, str(sorted(set(planned) - used_maps)))
for mid, m in planned.items():
    g = m.get("croquis", [])
    ok = len(g) == m.get("rows") == 16 and all(len(r) == m.get("cols") == 24 for r in g) and all(set(r) <= set(".#o~x") for r in g)
    zones = {z["nom"]: z["case"] for z in m.get("zones", [])}
    free = ok and all(g[y][x] in ".o" for x, y in zones.values())
    inside = all(0 <= o["case"][0] and o["case"][0] + o.get("taille", [1, 1])[0] <= 24 and 0 <= o["case"][1] and o["case"][1] + o.get("taille", [1, 1])[1] <= 16 for o in m.get("objets", []))
    check(f"[plan {mid}] a 24x16 sketch, its zones on free ground, its things on the map and of known kinds, its arrival a zone, a painting, an English name",
          ok and free and inside and all(o["genre"] in thing_kinds for o in m.get("objets", [])) and m.get("arrivee") in zones
          and len(m.get("peinture", "")) > 100 and m.get("nom_en") and names_en.get(m["nom"]) == m["nom_en"], mid)
    if mid not in maps:
        check(f"[map {mid}] is built", False)
        continue
    b = json.loads((DATA / "maps" / f"{mid}.json").read_text(encoding="utf-8"))
    g = b["grille"]
    start = b["zones"].get(b["arrivee"], [0, 0])
    check(f"[map {mid}] built 24x16 with its picture and its prompt, the plan's zones on ground one can stand on, the arrival on free ground, dark or lit as planned",
          len(g) == 16 and all(len(r) == 24 and set(r) <= set(".#o~x") for r in g) and (ART / b["image"]).exists() and (ART / b["image"]).with_suffix(".prompt.txt").exists()
          and set(zones) <= set(b["zones"]) and all(g[y][x] in ".o~" for x, y in b["zones"].values()) and b["arrivee"] == m["arrivee"] and g[start[1]][start[0]] == "."
          and b["sombre"] == m["sombre"], str(sorted(set(zones) - set(b["zones"])) or [z for z, (x, y) in b["zones"].items() if g[y][x] not in ".o~"]))
    fresh(mid, 5)
    on = {o["nom"] for o in board.objects.values()}
    check(f"[map {mid}] the things of the plan are on the map, and the board takes every thing where it was put (doors in a line of wall, nothing in the rock)",
          {o["nom"] for o in m["objets"]} <= {o["nom"] for o in b["objets"]} and {o["nom"] for o in b["objets"]} == on,
          str(sorted({o["nom"] for o in m["objets"]} - {o["nom"] for o in b["objets"]}) or sorted({o["nom"] for o in b["objets"]} - on)))
    traps = [o for o in board.objects.values() if board._trap(o) and not o.get("manuel")]
    caught = [(t["nom"], o["nom"]) for t in board.tokens.values() for o in traps if o["x"] <= t["x"] < o["x"] + o["w"] and o["y"] <= t["y"] < o["y"] + o["h"]]
    shut = [t["nom"] for t in board.tokens.values() if board._blocked(t["x"], t["y"])]
    check(f"[map {mid}] a party of five is put down on free ground, nobody on a trap", len(board.tokens) == 5 and not caught and not shut
          and all(g[t["y"]][t["x"]] == "." for t in board.tokens.values()), str(caught or shut))
    doors = [o for o in board.objects.values() if board.kinds()[o["genre"]].get("mur")]
    stuck = [o["nom"] for o in doors if not any(not board._blocked(x, y) for x in range(o["x"] - 1, o["x"] + o["w"] + 1) for y in range(o["y"] - 1, o["y"] + o["h"] + 1)
                                                if (x, y) not in [(o["x"] + i, o["y"] + j) for i in range(o["w"]) for j in range(o["h"])])]
    check(f"[map {mid}] every door and gate has a square to stand on beside it", not stuck, str(stuck))
for mid in plan.get("reutilisees", {}):
    check(f"[reused {mid}] is a built map", mid in maps)

# ---------------------------------------------------------------- the region's spec tells the same story
roy = spec["royaume"]
camp = roy["campagnes_a_venir"][0]
check("the region's first campaign is this one, levels 3 to 10, its eight chapters by their titles",
      camp.get("titre") == TITLE and camp.get("niveaux") == [3, 10] and len(camp.get("chapitres", [])) == 8
      and all(c.startswith(t + " :") for c, t in zip(camp["chapitres"], titles)), str([c.split(" :")[0] for c in camp.get("chapitres", [])]) + " / " + str(titles))
check("the campaign is where the region says, in data/adventures", camp.get("dossier") == "data/adventures")
text = roy["menace"] + " " + roy["dormants"] + " " + camp["menace"]
check("the region's threat is the crown and the Oak Pact, with nothing of the sea or of the tide", "Pacte du Chêne" in roy["menace"] and "couronne" in roy["menace"].lower()
      and not SEA_FR.search(text) and "Sauvelle" not in roy["dormants"], str(sorted(set(m.group(0) for m in SEA_FR.finditer(text)))))

print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
