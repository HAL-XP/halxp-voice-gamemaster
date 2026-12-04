"""A roll thrown twice for the same request counts once (Alex, 3 Dec 2026, family table: initiatives thrown two or three times while the
GM was still speaking). Without a server: Table.repeat_roll on the shared state.
Usage: python bench/roll_twice_test.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


t = Table()
t.answered, t.turn_no = {}, 27
t.state = {"jets": [{"qui": "Roland", "jet": "Initiative", "de": "d20", "t": 27}, {"qui": "Lysa", "jet": "Initiative", "de": "d20", "t": 27}], "combat": None}
roll = lambda who, jet, total: {"qui": who, "jet": jet, "de": "d20", "resultat": total, "bonus": 0, "total": total}
check("the first answer to a request counts", t.repeat_roll("Roland", roll("Roland", "Initiative", 22)) is None)
again = t.repeat_roll("Roland", roll("Roland", "Initiative", 11))
check("a second throw while the first is still on its way does not, and says which counts", again and again["total"] == 22, str(again))
check("another character's answer still counts", t.repeat_roll("Lysa", roll("Lysa", "Initiative", 3)) is None)
t.state["jets"] = []
t.state["combat"] = {"tour": "Roland", "initiative": [{"nom": "Roland", "init": 22, "pj": True}, {"nom": "Tancrède", "init": 10, "pj": True}]}
z = t.repeat_roll("Tancrède", roll("Tancrède", "Initiative", 20))
check("an initiative when the fight already has it does not count", z and z["total"] == 10, str(z))
t.state["combat"] = None
t.state["jets"] = [{"qui": "Tancrède", "jet": "Sauvegarde de Constitution", "de": "d20", "t": 30}]
t.turn_no = 30
check("a save asked with a DC: the answer counts", t.repeat_roll("Tancrède", roll("Tancrède", "Sauvegarde de Constitution (DD 11) contre Aiguille", 15)) is None)
t.state["jets"] = []
check("thrown again after it was answered: it does not", t.repeat_roll("Tancrède", roll("Tancrède", "Sauvegarde de Constitution", 2)) is not None)
t.state["jets"] = [{"qui": "Tancrède", "jet": "Sauvegarde de Constitution", "de": "d20", "t": 31}]
check("asked again by the GM: the new answer counts", t.repeat_roll("Tancrède", roll("Tancrède", "Sauvegarde de Constitution", 9)) is None)
t.state["jets"] = [{"qui": "Roland", "jet": "Attaque", "de": "d20", "t": 31}]
check("two attacks in a turn both count", t.repeat_roll("Roland", roll("Roland", "Attaque sur Goule avec Épée longue", 15)) is None
      and t.repeat_roll("Roland", roll("Roland", "Attaque sur Goule avec Épée longue", 9)) is None)
check("a roll nobody asked for counts", t.repeat_roll("Valère", roll("Valère", "Test de Perception", 12)) is None
      and t.repeat_roll("Valère", roll("Valère", "Test d'Athlétisme", 12)) is None)

failed = [k for k, v in results.items() if not v]
print(f"\n{len(results) - len(failed)}/{len(results)} passed" + (f"; failed: {failed}" if failed else ""))
sys.exit(1 if failed else 0)
