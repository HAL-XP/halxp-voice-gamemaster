"""The open world's contract boards hold together (DND-vfe, Alex 14 Dec 2026: « Et faire plus de contrats »), without a server:
data/adventures/monde-ouvert.md and its English mirror. Every town section has at least four contracts, each with its levels, a battle map
that exists (data/maps and its picture) and is in the « Lieux » list, and SRD creatures by their sheet name; the English file has the same
towns, the same contracts in the same order, with the same levels and maps; every level from 1 to 15 is offered by at least two contracts,
so characters can level up in the open world from level 1.
Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
Usage: python bench/open_world_contracts_test.py
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail and not ok else ""), flush=True)


fr = (DATA / "adventures" / "monde-ouvert.md").read_text(encoding="utf-8")
en = (DATA / "adventures" / "en" / "monde-ouvert.md").read_text(encoding="utf-8")
maps = {p.stem for p in (DATA / "maps").glob("*.json")}
pictures = {p.stem[4:] for p in (ROOT / "web" / "art").glob("map_*.jpg")}
cr = {m["nom"]: m["cr"] for m in json.loads((DATA / "monstres.json").read_text(encoding="utf-8"))["monstres"]}


def as_number(v) -> float:
    s = str(v)
    if "/" in s:
        a, b = s.split("/")
        return int(a) / int(b)
    return float(s)


LANG = {
    "fr": {"board": "**Le tableau :**", "levels": r"\(niveaux (\d+) à (\d+)\)", "sheets": r"fiches? ((?:« [^»]+ »(?:, | et )?)+)",
           "name": r"« ([^»]+) »", "places": "## Lieux", "where": r"^Lieu `([a-z_]+)`|\. Lieu `([a-z_]+)`"},
    "en": {"board": "**The board:**", "levels": r"\(levels (\d+) to (\d+)\)", "sheets": r"stat blocks? ((?:\"[^\"]+\"(?:, | and )?)+)",
           "name": r"\"([^\"]+)\"", "places": "## Places", "where": r"Location `([a-z_]+)`"},
}


def towns(text: str, lang: str) -> list:
    """[(heading, location of the arrival scene, [contract dicts])] for every section that has a board."""
    L = LANG[lang]
    out = []
    for sec in re.split(r"^## ", text, flags=re.M)[1:]:
        if L["board"] not in sec:
            continue
        head = sec.splitlines()[0]
        where = [g for m in re.findall(L["where"], sec, re.M) for g in (m if isinstance(m, tuple) else (m,)) if g]
        board = sec.split(L["board"])[1].split("\n\n")[0]
        contracts = []
        for line in board.splitlines():
            if not line.startswith("- **"):
                continue
            name = re.match(r"- \*\*(.+?)\*\*", line).group(1)
            lv = re.match(r"- \*\*.+?\*\* " + L["levels"], line)
            sheets = set()
            for group in re.findall(L["sheets"], line):
                sheets |= set(re.findall(L["name"], group))
            contracts.append({"name": name, "levels": (int(lv.group(1)), int(lv.group(2))) if lv else None,
                              "maps": re.findall(r"\(`([a-z_]+)`", line), "sheets": sheets})
        out.append((head, where, contracts))
    return out


T = {"fr": towns(fr, "fr"), "en": towns(en, "en")}
listed = {lang: set(re.findall(r"`([a-z_]+)`", text.split(LANG[lang]["places"])[1].split("\n## ")[0])) for lang, text in (("fr", fr), ("en", en))}

check(f"the open world has at least eleven boards ({len(T['fr'])})", len(T["fr"]) >= 11, str([h for h, _, _ in T["fr"]]))
check("the English file has as many boards as the French", len(T["fr"]) == len(T["en"]), f"{len(T['fr'])} / {len(T['en'])}")

for lang in ("fr", "en"):
    every = [c for _, _, cs in T[lang] for c in cs]
    small = [(h, len(cs)) for h, _, cs in T[lang] if len(cs) < 4]
    check(f"[{lang}] every board has at least four contracts", not small, str(small))
    nolv = [c["name"] for c in every if not c["levels"] or not (1 <= c["levels"][0] <= c["levels"][1] <= 20)]
    check(f"[{lang}] every one of the {len(every)} contracts says its levels", not nolv, str(nolv))
    nomap = [c["name"] for c in every if not c["maps"]]
    check(f"[{lang}] every contract names the battle map it plays on", not nomap, str(nomap))
    used = {m for c in every for m in c["maps"]} | {w for _, ws, _ in T[lang] for w in ws}
    missing = sorted(m for m in used if m not in maps or m not in pictures)
    check(f"[{lang}] its {len(used)} maps exist in data/maps with their picture", not missing, str(missing))
    check(f"[{lang}] every map it uses is in the places list", used <= listed[lang], str(sorted(used - listed[lang])))
    nowhere = [h for h, ws, _ in T[lang] if not ws]
    check(f"[{lang}] every board says where its arrival scene plays", not nowhere, str(nowhere))
    nobody = [c["name"] for c in every if not c["sheets"]]
    check(f"[{lang}] every contract names its creatures by their sheet", not nobody, str(nobody))
    unknown = sorted({s for c in every for s in c["sheets"] if s not in cr})
    check(f"[{lang}] every creature sheet is in the SRD bestiary (data/monstres.json)", not unknown, str(unknown))
    big = [(c["name"], max(c["sheets"], key=lambda s: as_number(cr[s]))) for c in every if c["levels"] and c["sheets"] and all(s in cr for s in c["sheets"])
           and max(as_number(cr[s]) for s in c["sheets"]) > c["levels"][1] + 3]
    check(f"[{lang}] no contract sends a creature far above its levels (challenge at most the top level + 3)", not big, str(big))
    dup = [n for n, k in Counter(c["name"] for c in every).items() if k > 1]
    check(f"[{lang}] contract names are unique (they are written on the sheets when done)", not dup, str(dup))

# ---------------------------------------------------------------- the English mirrors the French
pairs = list(zip(T["fr"], T["en"]))
diff_n = [(hf, len(cf), len(ce)) for (hf, _, cf), (he, _, ce) in pairs if len(cf) != len(ce)]
check("the English has the same number of contracts per board as the French", not diff_n, str(diff_n))
diff_lv = [(a["name"], b["name"]) for (_, _, cf), (_, _, ce) in pairs for a, b in zip(cf, ce) if a["levels"] != b["levels"]]
check("the English contracts have the same levels, in the same order", not diff_lv, str(diff_lv))
diff_map = [(a["name"], b["name"]) for (_, _, cf), (_, _, ce) in pairs for a, b in zip(cf, ce) if a["maps"] != b["maps"]]
check("the English contracts play on the same maps", not diff_map, str(diff_map))
diff_sh = [(a["name"], sorted(a["sheets"] ^ b["sheets"])) for (_, _, cf), (_, _, ce) in pairs for a, b in zip(cf, ce) if a["sheets"] != b["sheets"]]
check("the English contracts use the same creature sheets", not diff_sh, str(diff_sh))
diff_where = [hf for (hf, wf, _), (he, we, _) in pairs if wf != we]
check("the English boards open on the same arrival scene", not diff_where, str(diff_where))

# ---------------------------------------------------------------- levelling up from level 1
cover = Counter(lv for _, _, cs in T["fr"] for c in cs if c["levels"] for lv in range(c["levels"][0], c["levels"][1] + 1))
thin = [lv for lv in range(1, 16) if cover[lv] < 2]
check("every level from 1 to 15 is offered by at least two contracts", not thin, f"levels {thin}: {[cover[lv] for lv in thin]}")

print("RESULT", "PASS" if all(results) else "FAIL", f"{sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
