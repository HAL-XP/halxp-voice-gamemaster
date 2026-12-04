"""A spell that lasts but whose area only picks its targets (Dragon's Breath, Fear, Sleep...) leaves no area on the map (Alex, 3 Dec
2026: a dragon's breath stayed red on the screens). Without a server: the flag in web/spells.json, read by the server and the screens.
Usage: python bench/instant_area_test.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.app import instant_area

spells = json.loads((ROOT / "web" / "spells.json").read_text(encoding="utf-8"))["sorts"]
flagged = [s for s in spells if s.get("zone_instant")]
ok = {
    "Dragon's Breath leaves no lasting area": instant_area("Souffle du dragon"),
    "Fear, Sleep, Hypnotic Pattern neither": all(instant_area(n) for n in ("Peur", "Sommeil", "Motif hypnotique")),
    "Moonbeam, Fog Cloud, Spirit Guardians stay": not any(instant_area(n) for n in ("Rayon de lune", "Nappe de brouillard", "Esprits gardiens")),
    "every flagged spell has an area and a duration": all(s.get("zone") and s.get("duree") for s in flagged) and len(flagged) == 10,
    "the screens read the flag": "!facts.zone_instant" in (ROOT / "web" / "app.js").read_text(encoding="utf-8"),
}
for k, v in ok.items():
    print(("PASS " if v else "FAIL ") + k)
print(f"\n{sum(ok.values())}/{len(ok)} passed")
sys.exit(0 if all(ok.values()) else 1)
