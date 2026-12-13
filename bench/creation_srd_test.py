"""The public copy's guided creation (web/creation_srd.json, tools/build_creation_srd.py): only the free part, the SRD 5.2.1. Twelve
classes, nine species, four backgrounds, each read from the SRD; no Artificer, no species or background of the books. No server."""
import json
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"
fails = []


def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


d = json.loads((WEB / "creation_srd.json").read_text(encoding="utf-8"))
check(len(d["classes"]) == 12 and "Artificier" not in d["classes"], f"the 12 SRD classes ({len(d['classes'])})")
check(all(str(c.get("source", "")).startswith("SRD") for c in d["classes"].values()), "every class read from the SRD")
check(sorted(d["especes"]) == sorted(["Drakéide", "Elfe", "Gnome", "Goliath", "Halfelin", "Humain", "Nain", "Orc", "Tieffelin"]), f"the 9 SRD species ({sorted(d['especes'])})")
check(sorted(d["origines"]["historiques"]) == ["Acolyte", "Criminel", "Sage", "Soldat"], f"the 4 SRD backgrounds ({sorted(d['origines']['historiques'])})")
check(all(e.get("source") == "SRD 5.2.1" for g in d["origines"].values() for e in g.values()), "the origins say the SRD")
check(d["point_buy"]["budget"] == 27 and d["max_level1"] == 17 and d["standard_array"] == [15, 14, 13, 12, 10, 8], "point buy, array and the level-1 maximum")
for n, c in d["classes"].items():
    check(c["competences"]["nombre"] >= 2 and c.get("equipement"), f"{n}: skills and a starting kit")
print("RESULT " + ("FAIL" if fails else "PASS"))
sys.exit(1 if fails else 0)
