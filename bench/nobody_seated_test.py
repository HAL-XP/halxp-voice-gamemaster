"""Online, a game never starts with every sheet of the table when nobody ticked who plays (Alex, 13 Dec 2026: « il a ajouté tous les
personnages possibles, Golgoth inclus »): the table says to tick first, and starts nothing. Without accounts (the home wifi) the old
way stays: nobody ticked means everybody. No server, no model."""
import asyncio
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["DND_ENGINE"] = "script"
from server import app, accounts  # noqa: E402

fails = []


def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


async def main():
    with tempfile.TemporaryDirectory() as d:
        t = app.Table("famille-abc123", {"rules": "srd"}, Path(d))
        sent = []

        async def send(msg, log=True):
            sent.append(msg)
        t.send = send
        screen = object()
        t.clients, t.devices = {screen}, {screen: {"sound": True, "seat": []}}
        was = accounts.ON
        try:
            accounts.ON = True
            await t.start("phare-de-brumesel")
            check(not t.state.get("started") and t.brain is None, "online, nobody ticked: no game")
            check(any(m.get("key") == "server.nobody_seated" for m in sent), "the screens are told to tick who plays")
            t.devices[screen]["seat"] = ["Brannoc"]
            sent.clear()
            await t.start("phare-de-brumesel")
            check(t.brain is not None and not any(m.get("key") == "server.nobody_seated" for m in sent), "someone ticked: the game starts")
            if t.brain:
                await t.brain.stop()
            accounts.ON = False
            t.devices[screen]["seat"] = []
            t.brain = None
            await t.start("phare-de-brumesel")
            check(t.brain is not None, "on the home wifi (no accounts) nobody ticked still starts, with everybody")
            if t.brain:
                await t.brain.stop()
        finally:
            accounts.ON = was

asyncio.run(main())
print("RESULT " + ("FAIL" if fails else "PASS"))
sys.exit(1 if fails else 0)
