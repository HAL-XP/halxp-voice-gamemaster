"""No server needed: the GM's ledger of the enemies' hit points stays between the GM and the table. No screen ever sees it.
A stand-in GM answers; no voice, no model."""
import asyncio, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ.setdefault("DND_CODE_MJ", "off")          # the GM writes the combat state here (the setting's fallback); the code holding it: bench/code_etat_test.py (DND-8dp)
os.environ["DND_LIGHTS"] = "off"
from server.app import Table  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


class Gm:
    alive = True

    def __init__(self):
        self.script, self.heard = [], []

    async def turn(self, message):
        self.heard.append(message)
        for ev in self.script:
            yield ev


async def main():
    t = Table()
    t.log_file = None
    t.brain = Gm()
    sent = []

    async def keep(msg, log=True):
        sent.append(json.loads(json.dumps(msg)))
    t.send = keep
    fight = {"round": 1, "tour": "Brannoc", "initiative": [{"nom": "Brannoc", "init": 15, "pj": True}, {"nom": "Noyé un", "init": 9}, {"nom": "Noyé deux", "init": 4}]}
    t.state = {"started": True, "combat": None}

    t.brain.script = [{"kind": "state", "patch": {"combat": dict(fight), "ennemis": {"Noyé un": {"pv": 15, "max": 15}, "Noyé deux": {"pv": 15, "max": 15}}}}]
    await t.play("On avance sur le sentier.", "Brannoc")
    check("the table keeps the ledger", t.foes == {"Noyé un": {"pv": 15, "max": 15}, "Noyé deux": {"pv": 15, "max": 15}}, str(t.foes))
    check("no screen is sent it, in any message", "ennemis" not in json.dumps(sent) and "ennemis" not in t.state, str([m.get("type") for m in sent]))
    check("the first message of the fight does not carry it yet", "points de vie des ennemis" not in t.brain.heard[0])

    t.brain.script = [{"kind": "say", "speaker": "MJ", "text": "Ta lame entaille le noyé."}, {"kind": "state", "patch": {"ennemis": {"Noyé un": {"pv": 6}}}}]
    await t.play("J'attaque Noyé un à l'épée longue : 17 pour toucher, 9 dégâts.", "Brannoc")
    check("the GM is handed its ledger back, for itself only", "(points de vie des ennemis, pour toi seul : Noyé un 15/15, Noyé deux 15/15)" in t.brain.heard[1], t.brain.heard[1][-200:])
    check("a wound changes one line and keeps its maximum", t.foes == {"Noyé un": {"pv": 6, "max": 15}, "Noyé deux": {"pv": 15, "max": 15}}, str(t.foes))

    t.brain.script = [{"kind": "state", "patch": {"ennemis": {"Noyé un": {"pv": 0}, "Noyé deux": None, "Truc": {"pv": "beaucoup"}}}}]
    await t.play("Je frappe encore.", "Brannoc")
    check("a fallen enemy stays at 0, one sent as null leaves, nonsense is ignored", t.foes == {"Noyé un": {"pv": 0, "max": 15}}, str(t.foes))
    check("the next message shows it", "Noyé un 6/15, Noyé deux 15/15" in t.brain.heard[2])

    t.brain.script = [{"kind": "state", "patch": {"combat": None}}]
    await t.play("On souffle.", "Brannoc")
    check("the ledger closes with the fight", t.foes == {} and t.state.get("combat") is None, str(t.foes))
    t.brain.script = []
    await t.play("On repart.", "Brannoc")
    check("and is no longer handed over", "points de vie des ennemis" not in t.brain.heard[-1])
    check("still nothing of it on any screen", "ennemis" not in json.dumps(sent) and "Noyé un 6" not in json.dumps(sent, ensure_ascii=False))
    prompt = (ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8")
    check("the GM's instructions describe the ledger and ration the speech tics", "`ennemis` est ton carnet secret" in prompt and "Un tic est une épice" in prompt)


asyncio.run(main())
print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
