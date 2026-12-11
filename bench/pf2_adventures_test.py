"""The Pathfinder adventures (data/adventures/*-pf2.md and their English in data/adventures/en/): DND-dfr, Alex 11 Dec 2026, « 2 one-shots
+ Braise 1-2 + peaufinage » before the release. Each one is a Pathfinder version of one of our D&D adventures: same story, same maps,
the table's Pathfinder bestiary for its creatures. No server. Usage: python bench/pf2_adventures_test.py [adventure-id ...]"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADV = ROOT / "data" / "adventures"
results = {}
FICHE = re.compile(r"`fiche`\s*(?:«|\"|“)\s*([^»\"”]+?)\s*(?:»|\"|”)")
TICK = re.compile(r"`([a-z0-9_]+)`")
OWN = re.compile(r"(?:n'a pas son bloc|does not have its stat block|not in the bestiary|n'est pas dans le bestiaire)", re.I)
NOT_MAPS = {"fiche", "lieu", "combat", "boss", "tension", "mystere", "exploration", "calme", "victoire", "triste", "taverne_musique"}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


creatures = json.loads((ROOT / "data" / "pf2" / "creatures.json").read_text(encoding="utf-8"))
known = {c["nom"].casefold() for c in creatures if c.get("nom")} | {c["en"].casefold() for c in creatures}
level_of = {**{c["nom"].casefold(): c["niveau"] for c in creatures if c.get("nom")}, **{c["en"].casefold(): c["niveau"] for c in creatures}}
cues = json.loads((ROOT / "data" / "audio_cues.json").read_text(encoding="utf-8"))
sounds = {k for kind in cues.values() for k in kind}
maps = {p.stem for p in (ROOT / "data" / "maps").glob("*.json")}

wanted = set(sys.argv[1:])
for md in sorted(ADV.glob("*-pf2.md")):
    aid = md.stem
    if wanted and aid not in wanted:
        continue
    text = md.read_text(encoding="utf-8")
    source = ADV / (aid[:-4] + ".md")
    fiche = json.loads((ADV / f"{aid}.fiche.json").read_text(encoding="utf-8"))
    check(f"{aid}: a Pathfinder card", fiche.get("systeme") == "pf2" and fiche.get("niveaux") and fiche.get("accroche"), str(fiche.get("systeme")))
    check(f"{aid}: a Pathfinder version of {source.name}", source.exists())
    # creatures: from the bestiary, or a block of the adventure's own
    named = FICHE.findall(text)
    own_blocks = {m.group(1).casefold() for m in FICHE.finditer(text) if OWN.search(text[m.end(): m.end() + 120])}
    missing = sorted({n for n in named if n.casefold() not in known and n.casefold() not in own_blocks})
    check(f"{aid}: every `fiche` is a creature of the Pathfinder bestiary or a block given in the adventure", named and not missing, f"{len(named)} named; unknown: {missing[:8]}")
    top = max([level_of.get(n.casefold(), -9) for n in named] or [-9])
    check(f"{aid}: no creature of the bestiary far above the party", top <= max(fiche.get("niveaux") or [1]) + 4, f"highest {top}")
    # the same places and sounds as the D&D adventure, and nothing the table does not have
    ids = set(TICK.findall(text)) - NOT_MAPS
    src_ids = set(TICK.findall(source.read_text(encoding="utf-8"))) if source.exists() else set()
    strange = sorted(i for i in ids if i not in src_ids and i not in maps and i not in sounds)
    check(f"{aid}: its maps and sounds are those of the D&D adventure or of the table", not strange, str(strange[:8]))
    check(f"{aid}: rules of Pathfinder named (not the SRD's)", "Pathfinder" in text and not re.search(r"SRD 5\.2 uniquement|jet de sauvegarde de (Force|Dextérité|Constitution|Sagesse|Charisme)\b", text))
    m = re.search(r"^Suite de : (.+)$", text, re.M)
    if m:
        prev = re.findall(r"[a-z0-9][a-z0-9-]+", m.group(1))
        check(f"{aid}: the chapter it follows is a Pathfinder adventure here", prev and all((ADV / f"{p}.md").exists() and p.endswith("-pf2") for p in prev), str(prev))
    # its English
    en = ADV / "en" / f"{aid}.md"
    if not en.exists():
        check(f"{aid}: English version", False, f"{en} missing")
        continue
    etext = en.read_text(encoding="utf-8")
    heads = lambda t: [len(h) for h in re.findall(r"^(#+) ", t, re.M)]          # noqa: E731
    check(f"{aid}: English with the same headings and the same ids", heads(etext) == heads(text) and set(TICK.findall(etext)) == set(TICK.findall(text)),
          f"{len(heads(text))}/{len(heads(etext))} headings; ids only FR {sorted(set(TICK.findall(text)) - set(TICK.findall(etext)))[:5]} only EN {sorted(set(TICK.findall(etext)) - set(TICK.findall(text)))[:5]}")
    enamed = FICHE.findall(etext)
    eown = {m.group(1).casefold() for m in FICHE.finditer(etext) if OWN.search(etext[m.end(): m.end() + 120])}
    emissing = sorted({n for n in enamed if n.casefold() not in known and n.casefold() not in eown})
    check(f"{aid}: the English names its creatures as the English bestiary does", enamed and not emissing, str(emissing[:8]))
    check(f"{aid}: English in feet", not re.search(r"\d+(?:[.,]\d+)?\s*m\b(?!in)", etext))
    efiche = json.loads((ADV / "en" / f"{aid}.fiche.json").read_text(encoding="utf-8"))
    check(f"{aid}: English card", efiche.get("systeme") == "pf2" and set(efiche) == set(fiche))

print("RESULT", "PASS" if results and all(results.values()) else "FAIL", f"{sum(results.values())}/{len(results)}")
sys.exit(0 if results and all(results.values()) else 1)
