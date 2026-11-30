"""No server: which roll request a table message answers (Table.settle)."""
import os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
from server import app

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


def table(jets, turn=10, combat=None):
    t = app.Table()
    t.turn_no = turn
    t.state["jets"] = [dict(j) for j in jets]
    if combat:
        t.state["combat"] = combat
    return t


names = lambda t: [(a["qui"], a["jet"]) for a in t.state["jets"]]
INIT = [{"qui": "Jorund", "jet": "Initiative", "de": "d20", "t": 9}, {"qui": "Isaure Dalf", "jet": "Initiative", "de": "d20", "t": 9}]
t = table(INIT)
check("a name written another way still answers (jorund for Jorund)", t.settle("jorund", {"qui": "Jorund", "jet": "Initiative"}) and names(t) == [("Isaure Dalf", "Initiative")], str(names(t)))
t = table(INIT)
check("the roll's own character counts when the speaker has another name", t.settle("Gandalf", {"qui": "Isaure Dalf", "jet": "Initiative"}) and names(t) == [("Jorund", "Initiative")], str(names(t)))
t = table(INIT)
check("a stranger's message settles nothing", not t.settle("Gandalf", {"qui": "La table", "jet": "Jet de d20"}) and len(t.state["jets"]) == 2)
t = table(INIT, turn=12)
check("a request three messages old goes away by itself", t.settle("Eudes Kane", None) and names(t) == [], str(names(t)))
t = table(INIT, combat={"tour": "Eudes Kane"})
check("an initiative goes away once the fight has a turn", t.settle("Eudes Kane", None) and names(t) == [], str(names(t)))
TWO = [{"qui": "Eudes Kane", "jet": "Dégâts, Dague", "de": "1d4", "t": 9}, {"qui": "Eudes Kane", "jet": "Dégâts, Maléfice", "de": "1d6", "t": 9}]
t = table(TWO)
check("of two rolls asked, the one thrown is settled and the other stays", t.settle("Eudes Kane", {"qui": "Eudes Kane", "jet": "Dégâts, Maléfice"}) and names(t) == [("Eudes Kane", "Dégâts, Dague")], str(names(t)))
check("then the other", t.settle("Eudes Kane", {"qui": "Eudes Kane", "jet": "Dégâts, Dague"}) and names(t) == [])
t = table(TWO)
check("plain words answer everything asked of the speaker", t.settle("Eudes Kane", None) and names(t) == [])

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
