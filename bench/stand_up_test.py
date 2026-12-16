"""A character lying on the ground who says it gets up is no longer À terre, whatever the GM writes (Alex, 14 Dec 2026, during a game
online: « J'ai dit au MJ que mon personnage se relevait de par terre et il ne m'a pas relevé. Il faut que ça soit systématique »).
No server, no network. Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.app import Table  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "characters").mkdir()
    t = Table("table-essai", {"name": "Table d'essai"}, Path(tmp))
    t.state["etats"] = {"Golgoth": ["À terre", "Empoigné"], "Brune": ["Concentration"]}
    t.state["combat"] = {"tour": "Golgoth", "round": 2}
    check("« je me releve et hache a 2 mains » (as typed in the game) gets the character up", t.stand_heard("Golgoth", "je me releve et hache a 2 mains"))
    check("only « À terre » goes, the other states stay", t.state["etats"]["Golgoth"] == ["Empoigné"], str(t.state["etats"]))
    check("the GM is told, with the half Speed it costs in a fight", t.rule_notes and "se relève" in t.rule_notes[-1] and "moitié de sa vitesse" in t.rule_notes[-1], str(t.rule_notes))
    check("said again when already up, nothing happens", not t.stand_heard("Golgoth", "je me relève"))
    t.state["etats"]["Golgoth"] = ["À terre"]
    check("« je ne me relève pas » keeps it on the ground", not t.stand_heard("Golgoth", "je ne me relève pas") and t.state["etats"]["Golgoth"] == ["À terre"])
    check("« je relève Golgoth » said by another is not getting up oneself", not t.stand_heard("Brune", "je relève Golgoth") and t.state["etats"]["Golgoth"] == ["À terre"])
    t.state["combat"] = None
    t.rule_notes = []
    check("in English too, and out of a fight with no Speed cost", t.stand_heard("Golgoth", "I stand up") and "vitesse" not in t.rule_notes[-1] and not t.state["etats"].get("Golgoth"))
    check("one who is not lying down is left alone", not t.stand_heard("Brune", "je me lève") and t.state["etats"]["Brune"] == ["Concentration"])

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
