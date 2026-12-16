"""No server needed: the table itself remembers that a character ended its turn (combat.fini), until the GM moves the turn.
A stand-in GM answers; no voice, no model."""
import asyncio, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ.setdefault("DND_CODE_MJ", "off")          # the GM writes the combat state here (the setting's fallback); the code holding it: bench/code_etat_test.py (DND-8dp)
os.environ["DND_LIGHTS"] = "off"
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


class Gm:
    alive = True

    def __init__(self):
        self.script = []

    async def turn(self, message):
        for ev in self.script:
            yield ev


async def main():
    t = Table()
    t.log_file = None
    t.brain = Gm()
    sent = []

    async def keep(msg, log=True):
        sent.append(msg)
    t.send = keep
    fight = {"round": 1, "tour": "Tancrède", "initiative": [{"nom": "Tancrède", "init": 15, "pj": True}, {"nom": "Corvin", "init": 12, "pj": True}, {"nom": "Noyé un", "init": 9}]}
    t.state = {"started": True, "combat": dict(fight)}

    t.brain.script = [{"kind": "say", "speaker": "MJ", "text": "La flèche se plante."}]
    await t.play("J'attaque Noyé un avec Arc long : le d20 fait 12, +5, total 17.", "Tancrède")
    check("an action does not end the turn", "fini" not in t.state["combat"], str(t.state["combat"].get("fini")))

    t.brain.script = [{"kind": "say", "speaker": "MJ", "text": "Noyé un frappe Corvin."}, {"kind": "say", "speaker": "MJ", "text": "Corvin, lances-tu Bouclier en réaction ?"}]
    start = len(sent)
    await t.play("Je termine mon tour.", "Tancrède")
    states = [m for m in sent if m.get("type") == "state"]
    check("ending one's turn is kept by the table at once, even when the GM leaves the turn marker where it was", t.state["combat"].get("fini") == "Tancrède" and t.state["combat"]["tour"] == "Tancrède"
          and states and states[-1]["state"]["combat"].get("fini") == "Tancrède", str(t.state["combat"]))
    order = [m.get("type") for m in sent[start:]]
    check("the screens are told before the player's line and the GM's answer", order.index("state") < order.index("player") < order.index("say"), str(order))

    t.brain.script = []
    await t.play("Je termine mon tour.", "Corvin")
    check("another character cannot end a turn that is not its own", t.state["combat"].get("fini") == "Tancrède")

    t.brain.script = [{"kind": "state", "patch": {"combat": {**fight, "tour": "Corvin"}}}, {"kind": "say", "speaker": "MJ", "text": "Corvin, à toi."}]
    await t.play("Non, pas de Bouclier.", "Corvin")
    check("when the GM moves the turn on, nothing is left of the ended turn", t.state["combat"]["tour"] == "Corvin" and "fini" not in t.state["combat"], str(t.state["combat"]))

    t.brain.script = [{"kind": "state", "patch": {"combat": {**fight, "round": 2, "tour": "Tancrède"}}}]
    await t.play("Je termine mon tour.", "Corvin")
    check("the next time the turn comes back to the first character it is its turn again", t.state["combat"]["tour"] == "Tancrède" and "fini" not in t.state["combat"], str(t.state["combat"]))


asyncio.run(main())
bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
