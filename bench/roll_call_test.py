"""No server: when a campaign is taken up with a player missing, or a new one, the GM is told at the opening of the session and plays
for those who are there."""
import json, os, sys, tempfile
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


with tempfile.TemporaryDirectory() as tmp:
    app.CHAR_DIR = Path(tmp)
    for n in ("Roland", "Corvin", "Katell"):
        (Path(tmp) / f"{n.lower()}.json").write_text(json.dumps({"id": n.lower(), "nom": n, "niveau": 2}), encoding="utf-8")
    t = app.Table()
    t.campaign = {"id": "x", "nom": "X", "seances": [{"date": "2026-11-16 15:28", "memoire": {}, "etat_fin": {"pv": {"Roland": {"pv": 9, "max": 20}, "Corvin": {"pv": 14, "max": 14}, "Noyé un": {"pv": 0, "max": 22}}}}]}
    t.party = lambda: [{"nom": "Roland", "niveau": 2}, {"nom": "Corvin", "niveau": 2}]
    check("the same players as last time: nothing is said", t.roll_call() == "", t.roll_call())
    t.party = lambda: [{"nom": "Roland", "niveau": 2}]
    said = t.roll_call()
    check("a player missing: the GM is told who plays, who does not, to keep that character out of the scene and to count one character",
          "ce soir jouent Roland." in said and "Corvin ne joue pas ce soir" in said and "ne pose pas son pion" in said and "à 1 personnage :" in said and "Noyé" not in said, said)
    t.party = lambda: [{"nom": "Roland", "niveau": 2}, {"nom": "Katell", "niveau": 2}]
    said = t.roll_call()
    check("one leaves and one joins: both are told", "Corvin ne joue pas" in said and "Katell rejoint le groupe" in said and "à 2 personnages" in said, said)
    t.campaign["seances"][-1]["etat_fin"] = {"joueurs": ["Roland", "Katell"]}
    check("a session that kept who played is read first", t.roll_call() == "")
    t.campaign["seances"] = []
    check("a first session says nothing", t.roll_call() == "")

    # the end of a session keeps who played, even a character whose screen left before the end (17 nov: Jorund was dropped so)
    import asyncio
    kept = {}

    async def close(campaign, end, model=""):
        kept.update(end)
    t.campaigns.close = close
    t.party = lambda: [{"nom": "Roland", "niveau": 2}, {"nom": "Corvin", "niveau": 2}, {"nom": "Katell", "niveau": 2}]
    t.campaign = {"id": "x", "nom": "X", "seances": []}
    t.devices = {"ecran-1": {"seat": ["Roland"]}}          # only Roland's screen is still there at the end
    t.state = {"started": False, "pv": {"Roland": {"pv": 9, "max": 20}, "Corvin": {"pv": 3, "max": 14}}}
    asyncio.run(t._finish())
    check("a character whose screen left before the end is still saved as having played; one who never played is not",
          kept.get("joueurs") == ["Roland", "Corvin"], str(kept.get("joueurs")))

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
