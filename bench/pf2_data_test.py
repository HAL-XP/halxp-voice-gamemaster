"""Pathfinder 2e data, step 1 of docs/plan_pathfinder.md (data/pf2/, made by tools/pf2_build.py).

- the numbers read from the books' data are right on known entries (Goblin Warrior, dwarf, fighter, Demoralize, longsword...);
- every entry has its French name and text, and no English prose (the English name stays in "en", the rules words in *_en fields
  are for the build only);
- no French text is the books' text: when runtime/pf2/raw is here (the family's copy), no run of 8 words is shared with the English.
  --partial: report the entries still without French instead of failing on them (while the French layer is being written).
Usage: python bench/pf2_data_test.py [--partial] [file ...]"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "pf2"
RAW = ROOT / "runtime" / "pf2" / "raw"
FILES = ["ascendances", "historiques", "classes", "dons", "competences", "actions", "etats", "sorts", "creatures", "equipement"]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
PARTIAL = "--partial" in sys.argv
results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


def load(f):
    return {e["en"]: e for e in json.loads((DATA / f"{f}.json").read_text(encoding="utf-8"))}


data = {f: load(f) for f in FILES}

# ---- the numbers ----
g = data["creatures"]["Goblin Warrior"]
check("Goblin Warrior: level -1, AC 16, HP 6, saves +5 +7 +3, 7.5 m", (g["niveau"], g["ca"], g["pv"], g["vigueur"], g["reflexes"], g["volonte"], g["vitesses_m"].get("sol"))
      == (-1, 16, 6, 5, 7, 3, 7.5), str(g)[:200])
check("its strikes: dogslicer +7 1d6, shortbow +7 1d6", [(s["en"], s["bonus"], s["degats_en"].split()[0]) for s in g["frappes"]] == [("dogslicer", 7, "1d6"), ("shortbow", 7, "1d6")])
d = data["ascendances"]["Dwarf"]
check("dwarf: 10 HP, 6 m, CON SAG free, flaw CHA, darkvision, 5 heritages",
      (d["pv"], d["vitesse_m"], d["primes"], d["defaut"], d["vision"], len(d["heritages"])) == (10, 6.0, ["CON", "SAG", "libre"], ["CHA"], "vision dans le noir", 5))
f = data["classes"]["Fighter"]
check("fighter: 10 HP a level, expert perception and Fortitude and Reflex", f["pv_par_niveau"] == 10 and f["maitrise"] == {"perception": 2, "vigueur": 2, "reflexes": 2, "volonte": 1})
dm = data["actions"]["Demoralize"]
check("Demoralize: 1 action, Intimidation, critical success and success", dm["actions"] == 1 and dm["competence_en"] == "Intimidation" and dm["degres"] == ["reussite_critique", "reussite"])
check("Trip: three degrees", data["actions"]["Trip"]["degres"] == ["reussite_critique", "reussite", "echec_critique"])
check("frightened has a value, prone has none", data["etats"]["Frightened"]["valeur"] and not data["etats"]["Prone"]["valeur"])
fb = data["sorts"]["Fireball"]
check("fireball: rank 3, 2 actions, 150 m, basic Reflex", (fb["rang"], fb["actions"], fb["portee_m"], fb["defense"], fb["defense_basique"]) == (3, 2, 150.0, "reflexes", True))
check("cantrips are rank 0", all(s["rang"] == 0 for s in data["sorts"].values() if s["tour_de_magie"]) and sum(s["tour_de_magie"] for s in data["sorts"].values()) >= 20)
ls = data["equipement"]["Longsword"]
check("longsword: martial, 1d8, 1 po", ls["categorie"] == "martial" and ls["degats"]["de"] == "1d8" and ls["prix"]["po"] == 1)
check("17 skills with their attribute", len(data["competences"]) == 17 and data["competences"]["Athletics"]["carac"] == "FOR")
check("the slice's sizes", len(data["ascendances"]) == 7 and len(data["classes"]) == 4 and len(data["etats"]) >= 40 and len(data["sorts"]) >= 120
      and len(data["creatures"]) >= 80 and len(data["dons"]) >= 150, {k: len(v) for k, v in data.items()})

# ---- the French ----
ENGLISH = re.compile(r"\b(the|you|your|and|with|when|creature|spell|damage|target|attack|this|that|which|of the)\b", re.I)


def texts(e, path=""):
    """Every French string of an entry (not the *_en fields, not en/id/source)."""
    for k, v in e.items():
        if k in ("en", "id", "source") or k.endswith("_en") or k in ("traditions", "primes", "defaut", "taille", "carac", "competences", "type", "genre", "categorie", "rarete", "degres", "defense", "vision"):
            continue
        if isinstance(v, str):
            yield f"{path}{k}", v
        elif isinstance(v, dict):
            yield from texts(v, f"{path}{k}.")
        elif isinstance(v, list):
            for i, x in enumerate(v):
                if isinstance(x, dict):
                    yield from texts(x, f"{path}{k}[{i}].")
                elif isinstance(x, str):
                    yield f"{path}{k}[{i}]", x


def words(t):
    return re.findall(r"[a-zà-ÿ0-9']+", t.lower())


raw = {}
if RAW.exists():
    for kind in ("ancestry", "heritage", "background", "class", "feat", "skill", "action", "condition", "spell", "creature", "weapon", "armor", "shield", "equipment"):
        p = RAW / f"{kind}.json"
        if p.exists():
            for r in json.loads(p.read_text(encoding="utf-8")):
                raw[r["name"]] = r.get("text") or ""

for file in args or FILES:
    entries = list(data[file].values())
    entries += [h for e in entries for h in e.get("heritages", [])]
    missing = [e["en"] for e in entries if e.get("a_traduire") or not e.get("nom")]
    english, copied = [], []
    for e in entries:
        if e.get("a_traduire"):
            continue
        for path, t in texts(e):
            if len(ENGLISH.findall(t)) >= 2:
                english.append(f"{e['en']}.{path}: {t[:60]}")
            src = words(raw.get(e["en"], ""))
            if len(src) >= 8:
                grams = {" ".join(src[i:i + 8]) for i in range(len(src) - 7)}
                w = words(t)
                if any(" ".join(w[i:i + 8]) in grams for i in range(len(w) - 7)):
                    copied.append(f"{e['en']}.{path}")
    if PARTIAL:
        print(f"INFO {file}: {len(entries) - len(missing)}/{len(entries)} in French")
    else:
        check(f"{file}: every entry in French", not missing, f"{len(missing)} without: {missing[:5]}")
    check(f"{file}: no English prose", not english, "; ".join(english[:3]))
    check(f"{file}: nothing copied from the books (8 words in a row)", not copied, "; ".join(copied[:3]))

# ---- the shared vocabulary: every rules word a screen will show has its French name ----
glossary = json.loads((DATA / "fr" / "glossaire.json").read_text(encoding="utf-8")) if (DATA / "fr" / "glossaire.json").exists() else {}
seen = set()


def collect(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "traits_en":
                seen.update(v)
            else:
                collect(v)
    elif isinstance(x, list):
        for y in x:
            collect(y)


collect([list(v.values()) for v in data.values()])
gaps = sorted(t for t in seen if t not in glossary.get("traits", {}))
if PARTIAL:
    print(f"INFO glossary: {len(seen) - len(gaps)}/{len(seen)} traits named in French")
elif not args:
    check("glossary: every trait has its French name", not gaps, f"{len(gaps)} missing: {gaps[:8]}")

print("RESULT", "PASS" if all(results.values()) else "FAIL")
sys.exit(0 if all(results.values()) else 1)
