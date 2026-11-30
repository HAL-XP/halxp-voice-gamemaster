"""No server needed: when a player walks a character to another part of the place outside a fight, the GM is told a moment later
(so that what the adventure plans for "as soon as somebody steps towards the chest" can happen), once for the whole group, and never
during a fight or for a step inside the same part. A stand-in GM records what it is told."""
import asyncio, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


class Gm:
    alive = True

    def __init__(self):
        self.heard = []

    async def turn(self, message):
        self.heard.append(message)
        yield {"kind": "state", "patch": {}}


async def main():
    t = Table()
    t.log_file = None
    t.brain = Gm()

    async def keep(msg, log=True):
        pass
    t.send = keep
    t.state = {"started": True, "combat": None}
    t.board.pcs = [{"id": "a", "nom": "Roland", "niveau": 2}, {"id": "b", "nom": "Corvin", "niveau": 2}]
    t.board._enter("grotte")
    roland, corvin = t.board.tokens["roland"], t.board.tokens["corvin"]
    start = (roland["x"], roland["y"])
    t.walked("Roland")                       # where he stands at first is noted, nothing more
    await asyncio.sleep(3)
    first = len(t.brain.heard)

    t.board.move_player("Roland", 13, 9)     # down to the boat
    t.walked("Roland")
    await asyncio.sleep(0.5)
    check("nothing is said at once: the others may still be moving", len(t.brain.heard) == first)
    t.board.move_player("Corvin", 12, 9)
    t.walked("Corvin")
    await asyncio.sleep(3.2)
    told = t.brain.heard[first:]
    check("a moment after the last move the GM is told once, for both, with the positions",
          len(told) == 1 and "déplacement : Corvin, Roland viennent de se déplacer" in told[0] and "barque" in told[0] and "(carte :" in told[0], (told or [""])[0][:300])
    check("and is asked to play what it sets off or to stay silent", "joue-le maintenant" in told[0] and "[ETAT] {}" in told[0])

    n = len(t.brain.heard)
    t.board.move_player("Roland", 14, 9)     # one more step by the boat: the same part of the place
    t.walked("Roland")
    await asyncio.sleep(3)
    check("a step inside the same part of the place says nothing", len(t.brain.heard) == n, str(t.brain.heard[n:])[:200])

    t.state["combat"] = {"round": 1, "tour": "Roland", "initiative": []}
    t.board.move_player("Roland", start[0], start[1])
    t.walked("Roland")
    await asyncio.sleep(3)
    check("in a fight a move is not reported this way", len(t.brain.heard) == n)


asyncio.run(main())
bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
