"""Pathfinder in English (DND-dfr, Alex 11 Dec 2026: « Pathfinder publiable »): every French text of data/pf2/fr/ has its English in
data/pf2/en/, the same keys and the same shape, in English (no French left), feet for distances, and the screens and the GM get it on an
English table. No server. Usage: python bench/pf2_en_test.py [file ...]   (only those files: what a translator checks as it goes)"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FR, EN = ROOT / "data" / "pf2" / "fr", ROOT / "data" / "pf2" / "en"
results, bad_lines = {}, []
FRENCH = re.compile(r"[éèàùçêâîôûœ]|\b(le|la|les|des|une|vous|dégâts|avec|dans|sur|qui|est|sont|aucun|chaque|réussite|échec)\b", re.I)
METRES = re.compile(r"\d+(?:[.,]\d+)?\s*m\b(?!in)")          # 9 m, 1,5 m (but not "min")
PROPER_FRENCH_OK = {"Érudit"}          # nothing expected: kept for names a translation must keep as they are


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


def shape(fr, en, path, problems):
    """Same keys, same lists, and every string of English in English."""
    if isinstance(fr, dict):
        if not isinstance(en, dict):
            problems.append(f"{path}: an object in French, not in English")
            return
        missing, extra = set(fr) - set(en), set(en) - set(fr)
        if missing:
            problems.append(f"{path}: missing {sorted(missing)[:5]}")
        if extra:
            problems.append(f"{path}: keys not in the French {sorted(extra)[:5]}")
        for k in set(fr) & set(en):
            shape(fr[k], en[k], f"{path}.{k}", problems)
    elif isinstance(fr, list):
        if not isinstance(en, list) or len(en) != len(fr):
            problems.append(f"{path}: a list of {len(fr)} in French, {len(en) if isinstance(en, list) else type(en).__name__} in English")
            return
        for i, (a, b) in enumerate(zip(fr, en)):
            shape(a, b, f"{path}[{i}]", problems)
    elif isinstance(fr, str):
        if not isinstance(en, str) or (fr.strip() and not en.strip()):
            problems.append(f"{path}: no English text")
        elif FRENCH.search(en) and not any(w in en for w in PROPER_FRENCH_OK):
            problems.append(f"{path}: still French? « {FRENCH.search(en).group(0)} » in « {en[:90]} »")
        elif METRES.search(en):
            problems.append(f"{path}: metres in English (use feet: 1.5 m = 5 feet): « {METRES.search(en).group(0)} »")
    else:
        if fr != en:
            problems.append(f"{path}: {fr!r} changed to {en!r} (numbers stay as they are)")


wanted = set(sys.argv[1:])
files = sorted(p.stem for p in FR.glob("*.json") if not wanted or p.stem in wanted)
for name in files:
    fr = json.loads((FR / f"{name}.json").read_text(encoding="utf-8"))
    path = EN / f"{name}.json"
    if not path.exists():
        check(f"{name}: English file", False, f"{path} missing")
        continue
    try:
        en = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        check(f"{name}: English file", False, f"not JSON: {e}")
        continue
    problems = []
    shape(fr, en, name, problems)
    check(f"{name}: {len(fr)} entries in English, same shape, no French, feet", not problems, "; ".join(problems[:6]) + (f" (+{len(problems) - 6})" if len(problems) > 6 else ""))

if not wanted:
    sys.path.insert(0, str(ROOT))
    from server.pf2 import lang  # noqa: E402
    sorts = lang.data("sorts", "en")
    first = next(s for s in sorts if s["id"] == "caustic-blast")
    check("an English table gets the English name and text of a spell", first["nom"] == "Caustic Blast" and not FRENCH.search(first["texte"]), first["texte"][:80])
    fr_first = next(s for s in lang.data("sorts", "fr") if s["id"] == "caustic-blast")
    check("a French table keeps the French", fr_first["nom"] == json.loads((FR / "sorts.json").read_text(encoding="utf-8"))["Caustic Blast"]["nom"] != "Caustic Blast", fr_first["nom"])
    beasts = lang.data("creatures", "en")
    broom = next(c for c in beasts if c["id"] == "animated-broom")
    check("a creature's abilities and strikes come in English too", broom["nom"] == "Animated Broom" and all(not FRENCH.search(a["texte"]) for a in broom.get("capacites", {}).values() if isinstance(a, dict) and a.get("texte")),
          str(broom.get("capacites"))[:120])

print("RESULT", "PASS" if results and all(results.values()) else "FAIL", f"{sum(results.values())}/{len(results)}")
sys.exit(0 if results and all(results.values()) else 1)
