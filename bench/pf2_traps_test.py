"""Traps on a Pathfinder table (DND-dfr, 11 Dec 2026): the map's traps (server/traps.py) are played with Pathfinder's rules there: the
save that matches, the DC of the party's level (GM Core), four degrees of a basic save. A D&D table keeps the SRD's. No server."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from server import traps  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


cat = traps.catalog()
tid = next(k for k, v in cat.items() if v.get("sauvegarde") and v["sauvegarde"]["carac"] == "Dextérité" and v["degats"][0])
fresh = lambda: {"pv": {"Kyra": {"pv": 40, "max": 40}}, "jets": []}          # noqa: E731
st = fresh()
traps.spring(st, {"piege": tid, "qui": "Kyra", "pj": ["Kyra"]}, 3, "fr", 2, pf2=True)
ask = st["jets"][0]
check("a Pathfinder table asks a Reflex save at the DC of its level", ask["jet"].startswith("Sauvegarde de Réflexes (DD 18)") and ask["dd"] == 18 and ask.get("pf2"), ask["jet"])
st_en = fresh()
traps.spring(st_en, {"piege": tid, "qui": "Kyra", "pj": ["Kyra"]}, 3, "en", 2, pf2=True)
check("in English too", st_en["jets"][0]["jet"].startswith("Reflex save (DC 18)"), st_en["jets"][0]["jet"])


def outcome(total, face):
    s = fresh()
    s["jets"] = [dict(ask)]
    out = traps.on_roll(s, "Kyra", {"qui": "Kyra", "jet": ask["jet"], "total": total, "resultat": face}, random.Random(7))
    return out, 40 - s["pv"]["Kyra"]["pv"]


crit, _ = outcome(28, 10)
succ, half = outcome(19, 9)
fail, full = outcome(12, 6)
cfail, double = outcome(5, 3)
nat20, _ = outcome(18, 20)
check("critical success: nothing", "réussite critique" in crit[0] and "rien" in crit[0], crit[0])
check("success: half, failure: all, critical failure: double", 0 < half < full and double == 2 * full, f"{half} / {full} / {double}")
check("a natural 20 makes a success a critical success", "réussite critique" in nat20[0], nat20[0])
dnd = fresh()
traps.spring(dnd, {"piege": tid, "qui": "Kyra", "pj": ["Kyra"]}, 3, "fr", 2)
check("a D&D table keeps the SRD's save and DC", "Dextérité" in dnd["jets"][0]["jet"] and not dnd["jets"][0].get("pf2"), dnd["jets"][0]["jet"])
print("RESULT", "PASS" if all(results.values()) else "FAIL", f"{sum(results.values())}/{len(results)}")
sys.exit(0 if all(results.values()) else 1)
