"""The rules texts are the sources' own words (Alex, 16 Dec 2026; DND-ndwx), and the French says the same thing with the same numbers.

- SRD entries: every paragraph of the English is in the SRD 5.2.1 as printed (data/srd/srd_5.2.1.txt, page artifacts aside).
- Book entries (data/livres/textes_en.json): a sample of 20 per kind, each paragraph read in its book (the OCR of data/livres/*.txt:
  at least 85 % of its runs of three words are there; the rest are the misread letters the copy fixed).
- French: one French text per English one, with the same lines and the same dice.
Skipped where the books or the SRD's text are not there (the public copy): tools/run_tests.py PRIVATE_DATA. No server."""
import json
import random
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from rules_text import ABILITY_ROW, SRD, _words, norm, reflow, srd_lines  # noqa: E402

LIVRES = ROOT / "data" / "livres"
fails = []
SAMPLE = 20


def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


@lru_cache(maxsize=None)
def srd_text() -> str:
    return norm(reflow(srd_lines(), _words(SRD)))


def _printed(p: str, full: str) -> bool:
    if norm(p) in full:
        return True
    if ABILITY_ROW.match(p):          # a stat block's abilities, read cell by cell and put on one line (tools/rules_text.py abilities)
        return all(f"{a} {s}" in full for a, s, _, _ in ABILITY_ROW.findall(p))
    if " | " in p:          # a table's row, written one row per line with its cells: each cell printed
        return all(norm(c) in full for c in p.split(" | ") if c.strip() and c.strip() not in ("—", "-"))
    words = norm(p).split(" ")          # a paragraph the PDF's columns cut in two (tools/rules_text.py MOVED): both halves printed
    return any(" ".join(words[:i]) in full and " ".join(words[i:]) in full for i in range(3, len(words) - 2))


def in_srd(text: str) -> list[str]:
    """The paragraphs of a text that the SRD does not print as they are."""
    full = srd_text()
    return [p for p in text.split("\n") if p.strip() and not _printed(p, full)]


def grams(text: str) -> list[tuple]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return list(zip(words, words[1:], words[2:]))


@lru_cache(maxsize=None)
def book_grams() -> set:
    out = set()
    for p in LIVRES.glob("*.txt"):
        t = p.read_text(encoding="utf-8")
        t = re.sub(r"-\s*\n\s*", "", t)          # words cut at the end of a line
        out |= set(grams(t))
    return out


def in_books(text: str) -> float:
    g = grams(text)
    return sum(1 for x in g if x in book_grams()) / max(1, len(g))


def dice(t: str) -> Counter:
    return Counter(re.sub(r"\s", "", d) for d in re.findall(r"\d+d\d+", t))


def same_shape(en: str, fr: str) -> str:
    if not fr.strip():
        return "no French"
    if en.count("\n") != fr.count("\n"):
        return f"{en.count(chr(10)) + 1} lines in English, {fr.count(chr(10)) + 1} in French"
    if dice(en) != dice(fr):
        return f"dice {dict(dice(en))} / {dict(dice(fr))}"
    return ""


books = json.loads((LIVRES / "textes_en.json").read_text(encoding="utf-8"))
rng = random.Random(16122026)

# ---- spells: web/spells.json (French), web/l10n/rules_en.json (English)
spells = json.loads((ROOT / "web" / "spells.json").read_text(encoding="utf-8"))["sorts"]
english = json.loads((ROOT / "web" / "l10n" / "rules_en.json").read_text(encoding="utf-8"))["spells"]
srd_spells = [s for s in spells if not s.get("a_verifier")]
book_spells = [s for s in spells if s.get("a_verifier")]
bad = {s["en"]: in_srd(english[s["nom"]].get("effect", "")) for s in srd_spells}
bad = {k: v for k, v in bad.items() if v}
check(not bad, f"the English of the {len(srd_spells)} SRD spells is the SRD's, word for word"
      + (f": {len(bad)} not, e.g. {next(iter(bad))}: {next(iter(bad.values()))[0][:120]}" if bad else ""))
check(all(english[s["nom"]].get("effect") for s in spells), "every spell has its English text")
check(sorted(books.get("sorts", {})) == sorted(s["en"] for s in book_spells), f"the {len(book_spells)} spells of the books have their English in data/livres/textes_en.json")
for s in rng.sample(book_spells, min(SAMPLE, len(book_spells))):
    en = books["sorts"].get(s["en"], "")
    score = in_books(en)
    check(en == english[s["nom"]].get("effect") and score >= 0.85, f"book spell {s['en']}: read in the Player's Handbook ({score:.0%} of its words' runs)")
shape = {s["en"]: same_shape(english[s["nom"]].get("effect", ""), s.get("effet", "")) for s in spells}
shape = {k: v for k, v in shape.items() if v}
check(not shape, "every spell's French has the English's lines and dice" + (f": {list(shape.items())[:5]}" if shape else ""))

# ---- class features, subclass features, class options: French in web/*.json, English in web/l10n/data_en.json
data_en = json.loads((ROOT / "web" / "l10n" / "data_en.json").read_text(encoding="utf-8"))
options = json.loads((ROOT / "web" / "options.json").read_text(encoding="utf-8"))
book_classes = {c["nom"] for c in options["classes"] if c.get("livre")}
feats = []          # (key as in data/livres/textes_en.json, French, from the SRD)
for cls, f in json.loads((ROOT / "web" / "class_features.json").read_text(encoding="utf-8"))["classes"].items():
    feats += [(f"{cls}||{n}", fr, cls not in book_classes) for n, fr in f.items()]
for sub, v in json.loads((ROOT / "web" / "subclass_levels.json").read_text(encoding="utf-8"))["sous_classes"].items():
    feats += [(f"{v['classe']}|{sub}|{lv}|{n}", fr, bool(v.get("srd"))) for lv, rows in v["niveaux"].items() for n, fr in rows]
for g in options["options_classe"]:
    feats += [(f"{g['classe']}|option:{g['groupe']}|{n}", fr, not g["groupe"].startswith("Manœuvre")) for n, fr in g["options"]]
check(all(fr in data_en for _, fr, _ in feats), f"every one of the {len(feats)} features has its English")
srd_feats = [(k, fr) for k, fr, srd in feats if srd]
bad = {k: in_srd(data_en.get(fr, "")) for k, fr in srd_feats}
bad = {k: v for k, v in bad.items() if v}
check(not bad, f"the English of the {len(srd_feats)} SRD features is the SRD's, word for word" + (f": {len(bad)} not, e.g. {next(iter(bad))}: {next(iter(bad.values()))[0][:120]}" if bad else ""))
book_feats = [(k, fr) for k, fr, srd in feats if not srd]
check(sorted(books.get("capacites", {})) == sorted(k for k, _ in book_feats), f"the {len(book_feats)} features of the books have their English in data/livres/textes_en.json")
for k, fr in rng.sample(book_feats, min(SAMPLE, len(book_feats))):
    en = books.get("capacites", {}).get(k, "")
    score = in_books(en)
    check(en == data_en.get(fr) and score >= 0.85, f"book feature {k}: read in its book ({score:.0%} of its words' runs)")
shape = {k: same_shape(data_en.get(fr, ""), fr) for k, fr, _ in feats}
shape = {k: v for k, v in shape.items() if v}
check(not shape, "every feature's French has the English's lines and dice" + (f": {list(shape.items())[:5]}" if shape else ""))

# ---- monsters: data/monstres.json (SRD; "livre": the free Basic Rules, family copy only), data/monstres_mm.json (Monster Manual)
SECTIONS = ("traits", "actions", "bonus_actions", "reactions", "legendary_actions")
bestiary = json.loads((ROOT / "data" / "monstres.json").read_text(encoding="utf-8"))["monstres"]
srd_monsters = [m for m in bestiary if not m.get("livre")]
bad = [(m["nom"], e[0]) for m in srd_monsters for s in SECTIONS for e in m.get(s) or [] if isinstance(e, list) and in_srd(e[1])]
check(not bad, f"every trait and action of the {len(srd_monsters)} SRD creatures is the SRD's, word for word" + (f": {bad[:5]}" if bad else ""))
mm = json.loads((ROOT / "data" / "monstres_mm.json").read_text(encoding="utf-8"))["monstres"]
for m in rng.sample(mm, min(SAMPLE, len(mm))):
    score = in_books(" ".join(e[1] for s in SECTIONS for e in m.get(s) or [] if isinstance(e, list)))
    check(score >= 0.7, f"Monster Manual creature {m['nom']}: read in the book ({score:.0%} of its words' runs)")

# ---- magic items: data/objets_magiques.json (SRD), data/objets_magiques_dmg.json (Dungeon Master's Guide); French in web/equipment.json
from rules_text import srd_magic_items  # noqa: E402
items = json.loads((ROOT / "data" / "objets_magiques.json").read_text(encoding="utf-8"))["objets"]
srd_items = srd_magic_items()
bad = [i["nom"] for i in items if i["texte"] != srd_items.get(i["nom"].replace("’", "'"))]
check(not bad, f"the {len(items)} SRD magic items are the SRD's text, word for word" + (f": {bad[:5]}" if bad else ""))
bad = {i["nom"]: in_srd(i["texte"]) for i in items}
bad = {k: v for k, v in bad.items() if v}
check(not bad, "and the SRD prints every paragraph of them" + (f": {list(bad.items())[:3]}" if bad else ""))
dmg = json.loads((ROOT / "data" / "objets_magiques_dmg.json").read_text(encoding="utf-8"))["objets"]
for i in rng.sample(dmg, min(SAMPLE, len(dmg))):
    score = in_books(i["texte"])
    check(score >= 0.8, f"Dungeon Master's Guide item {i['nom']}: read in the book ({score:.0%} of its words' runs)")
english_items = {i["nom"]: i for i in items}
gear = [o for o in json.loads((ROOT / "web" / "equipment.json").read_text(encoding="utf-8"))["objets"] if o["cat"] == "Objet magique"]
shape = {o["en"]: same_shape(english_items[o["en"]]["titre"] + "\n" + english_items[o["en"]]["texte"], o["detail"]) for o in gear}
shape = {k: v for k, v in shape.items() if v}
check(not shape, f"the French of the {len(gear)} magic items (web/equipment.json) has the English's lines and dice" + (f": {list(shape.items())[:5]}" if shape else ""))
check(all(data_en.get(o["detail"]) for o in gear), "and its English for the screens in English")

# ---- origins (web/origins.json, the family's copy): species traits, origin feats, background equipment
origins = json.loads((ROOT / "web" / "origins.json").read_text(encoding="utf-8"))
texts = [(f"espece|{sp}|{n}", fr) for sp, v in origins["especes"].items() for n, fr in v["traits"]]
texts += [(f"historique|{bg}|{f}", v[f]) for bg, v in origins["historiques"].items() for f in ("don_effet", "equipement")]
done = [(k, fr) for k, fr in texts if fr in data_en]
check(len(done) >= len(texts) - 4, f"{len(done)} of the {len(texts)} origin texts have their English (the half-elf and half-orc have no 2024 book)")
book_o = books.get("origines", {})
bad = [k for k, fr in done if k not in book_o and in_srd(data_en[fr])]
check(not bad, "the English of the SRD's species and backgrounds is the SRD's" + (f": {bad[:5]}" if bad else ""))
for k in rng.sample(sorted(book_o), min(SAMPLE, len(book_o))):
    score = in_books(book_o[k])
    check(score >= 0.85, f"book origin {k}: read in its book ({score:.0%} of its words' runs)")
shape = {k: same_shape(data_en[fr], fr) for k, fr in done}
shape = {k: v for k, v in shape.items() if v}
check(not shape, "every origin text's French has the English's lines and dice" + (f": {list(shape.items())[:5]}" if shape else ""))

print("RESULT " + ("FAIL" if fails else "PASS"))
sys.exit(1 if fails else 0)
