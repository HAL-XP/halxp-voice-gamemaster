"""Pathfinder's English is the books' rules text, word for word (DND-kotf, Alex 16 Dec 2026: « si la licence autorise, reprend exactement
les mots »; ORC License). For a sample of 20 entries of data/pf2/en/, the source text (runtime/pf2/raw, the Archives of Nethys data:
python tools/pf2_fetch.py, never committed), with its markup stripped here on its own, is found word for word in our text. Without
runtime/pf2/raw (the public copy) the test is skipped, and tools/run_tests.py skips it through PRIVATE_DATA. No server.
Usage: python bench/pf2_rules_text_test.py"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "runtime" / "pf2" / "raw"
EN = ROOT / "data" / "pf2" / "en"
results = {}

if not RAW.exists():
    print(f"SKIP: no {RAW.relative_to(ROOT).as_posix()} in this copy (the books' text, python tools/pf2_fetch.py)")
    sys.exit(0)


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


def words(text: str) -> list[str]:
    """The words of a text, markup gone: tags, links, bold and italics, glyphs written [2 actions], degree labels, punctuation."""
    t = re.sub(r"<actions[^>]*/>|\[(?:\d|reaction|free)[^\]]*\]", " ", text)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\*\*(Critical Success|Success|Failure|Critical Failure)\*\*|\b(Critical Success|Success|Failure|Critical Failure):", " ", t)
    t = t.replace("’", "'").replace("*", " ").replace("_", " ")
    return re.findall(r"[a-z0-9']+", t.lower())


def body(md: str) -> str:
    """The rules text of an entry: after its title, traits and header (Source, Range, Trigger...), before the heightened entries and
    the site's own additions (« leads to... », critical specialization)."""
    t = re.sub(r"^\s*<title[^>]*>.*?</title>\s*", "", md, count=1, flags=re.S)
    t = re.sub(r"^<traits>.*?</traits>\s*", "", t, count=1, flags=re.S)
    if t.startswith("<column"):
        t = t.split("</column>", 1)[1]
    t = re.sub(r"(?m)^\*\*Source\*\*.*$", "", t)
    t = re.sub(r"^\s*---\s*", "", t)
    return re.split(r"\n---\n|<title\s+level=\"2\"", t)[0]


def row(kind: str, name: str) -> dict:
    rows = [r for r in json.loads((RAW / f"{kind}.json").read_text(encoding="utf-8")) if r["name"] == name]
    return next((r for r in rows if r.get("primary_source") == "Player Core"), rows[0])


def ours(file: str, *path: str) -> str:
    x = json.loads((EN / f"{file}.json").read_text(encoding="utf-8"))
    for k in path:
        x = x[k]
    parts = [x.get("texte", "")] + [x.get("resultats", {}).get(k, "") for k in ("reussite_critique", "reussite", "echec", "echec_critique")]
    return " ".join(parts)


def inside(small: list[str], big: list[str]) -> bool:
    n = len(small)
    return n > 0 and any(big[i:i + n] == small for i in range(len(big) - n + 1))


SAMPLE = [("actions", "action", "Demoralize"), ("actions", "action", "Trip"), ("actions", "action", "Seek"),
          ("etats", "condition", "Frightened"), ("etats", "condition", "Prone"), ("etats", "condition", "Concealed"),
          ("dons", "feat", "Shield Block"), ("dons", "feat", "Stonemason's Eye"), ("dons", "feat", "Toughness"), ("dons", "feat", "Reactive Shield"),
          ("sorts", "spell", "Fireball"), ("sorts", "spell", "Heal"), ("sorts", "spell", "Fear"), ("sorts", "spell", "Force Barrage"),
          ("heritages", "heritage", "Arctic Elf"), ("historiques", "background", "Artisan"), ("competences", "skill", "Intimidation"),
          ("equipement", "equipment", "Torch")]
for file, kind, name in SAMPLE:
    src, mine = words(body(row(kind, name)["markdown"])), words(ours(file, name))
    check(f"{file}: {name} is the book's text word for word", len(src) > 8 and inside(src, mine), f"{len(src)} words of the book, ours: « {' '.join(mine[:14])}… »")

# a creature's ability as its stat block prints it, a class feature as the class prints it
gob = next(r for r in json.loads((RAW / "creature.json").read_text(encoding="utf-8")) if r["name"] == "Goblin Warrior" and r.get("primary_source") == "Monster Core")
line = re.search(r"\*\*Goblin Scuttle\*\*(.*)", gob["markdown"]).group(1)
check("creatures: the goblin warrior's Goblin Scuttle as its stat block prints it", inside(words(line), words(ours("creatures", "Goblin Warrior", "capacites", "Goblin Scuttle"))))
fighter = row("class", "Fighter")["markdown"]
bravery = re.search(r">Bravery</title>(.*?)<title", fighter, flags=re.S).group(1)
check("classes: the fighter's Bravery as the class prints it", inside(words(bravery), words(ours("classes", "Fighter", "capacites", "Bravery"))))

failed = [k for k, v in results.items() if not v]
print(f"\n{len(results) - len(failed)}/{len(results)} PASS" + (f" — FAIL: {failed}" if failed else ""))
sys.exit(1 if failed else 0)
