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
t = table(INIT, combat={"tour": "Eudes Kane", "initiative": [{"nom": "Jorund", "init": 12}, {"nom": "Isaure Dalf", "init": 9}]})
check("an initiative goes away once the fight has a turn and that character is in its order", t.settle("Eudes Kane", None) and names(t) == [], str(names(t)))
t = table(INIT, combat={"tour": "Eudes Kane", "initiative": [{"nom": "Jorund", "init": 12}]})
check("…but stays for a character not in the order yet (16 Dec 2026: Mathis had to ask for his die)", t.settle("Eudes Kane", None) and names(t) == [("Isaure Dalf", "Initiative")], str(names(t)))
TWO = [{"qui": "Eudes Kane", "jet": "Dégâts, Dague", "de": "1d4", "t": 9}, {"qui": "Eudes Kane", "jet": "Dégâts, Maléfice", "de": "1d6", "t": 9}]
t = table(TWO)
check("of two rolls asked, the one thrown is settled and the other stays", t.settle("Eudes Kane", {"qui": "Eudes Kane", "jet": "Dégâts, Maléfice"}) and names(t) == [("Eudes Kane", "Dégâts, Dague")], str(names(t)))
check("then the other", t.settle("Eudes Kane", {"qui": "Eudes Kane", "jet": "Dégâts, Dague"}) and names(t) == [])
t = table(TWO)
check("plain words answer nothing: the requests stay while the player speaks (14 Dec 2026)", not t.settle("Eudes Kane", None) and len(t.state["jets"]) == 2, str(names(t)))
t = table([{"qui": "numegonov", "jet": "Dégâts, Mousquet et Marque du chasseur", "de": "1d12+1d6", "t": 9}])
check("a d20 thrown does not answer a request for damage", not t.settle("numegonov", {"qui": "numegonov", "jet": "Attaque, Mousquet contre Loup", "de": "d20"}) and len(t.state["jets"]) == 1)
check("the damage dice do", t.settle("numegonov", {"qui": "numegonov", "jet": "Dégâts, Mousquet", "de": "1d12+1d6"}) and names(t) == [])

# the GM asks the same roll again (the player spoke meanwhile): it replaces the one waiting, never a second request
t = table([], turn=30)
t.answered = {}
t.take_ask({"qui": "numegonov", "jet": "Attaque, Mousquet", "de": "d20"})
for n, said in ((31, "nooon, je veux faire marque du chasseur"), (32, "je tire sur le loup sanguinaire")):
    t.turn_no = n
    t.settle("numegonov", None)
    t.take_ask({"qui": "numegonov", "jet": "Attaque, Mousquet", "de": "d20"})
check("asked three times (requests 30, 31, 32): one request, the newest", [(a["jet"], a["t"]) for a in t.state["jets"]] == [("Attaque, Mousquet", 32)], str(t.state["jets"]))
t.turn_no = 33
t.take_ask({"qui": "numegonov", "jet": "Attaque, Mousquet", "de": "d20", "avantage": "avantage"})
check("« Relance avec avantage »: it replaces the one waiting", [(a["jet"], a.get("avantage")) for a in t.state["jets"]] == [("Attaque, Mousquet", "avantage")], str(t.state["jets"]))
t = table([], turn=34)
t.answered = {}
t.take_ask({"qui": "Golgoth", "jet": "Dégâts, Hache à deux mains et rage", "de": "1d12+2"})
t.turn_no = 35
t.take_ask({"qui": "Golgoth", "jet": "Dégâts, rage comprise", "de": "1d12+2"})
check("damage asked again in other words in a later reply: still one request", names(t) == [("Golgoth", "Dégâts, rage comprise")], str(names(t)))
t.take_ask({"qui": "Golgoth", "jet": "Dégâts, Maléfice", "de": "1d6"})
check("two rolls asked in one reply both stay", names(t) == [("Golgoth", "Dégâts, rage comprise"), ("Golgoth", "Dégâts, Maléfice")], str(names(t)))

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
