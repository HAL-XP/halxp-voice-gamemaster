"""No server: a Pathfinder table keeps one initiative per character for the whole fight, as the D&D one does (DND-hep8; the D&D side
since DND-8dp, server/app.py Table.take_ask): once a character has rolled its initiative (a Perception roll for initiative), the GM asking
it again is refused with a note, and a second throw does not count. Played through Table.play on a Pathfinder adventure with a scripted GM.
Usage: python bench/pf2_initiative_test.py"""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
os.environ["DND_ENGINE"] = "script"
os.environ.pop("DND_CODE_MJ", None)
from server import engines  # noqa: E402
from server.app import Table  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


KYRA = {"id": "kyra", "nom": "Kyra", "systeme": "pf2", "niveau": 1, "classe": "Rôdeur", "espece": "Humain", "pv_max": 18, "ca": 17, "vitesse": 7.5,
        "modificateurs": {"FOR": 1, "DEX": 4, "CON": 2, "INT": 0, "SAG": 1, "CHA": 0},
        "attaques": [{"nom": "Arc court", "bonus": "+7", "degats": "1d6 perforants", "carac": "DEX", "distance": True}],
        "pf2": {"classe_id": "ranger", "perception": 2, "sauvegardes": {"vigueur": 2, "reflexes": 2, "volonte": 1}, "competences": {"Survie": 1}}}
ULF = dict(KYRA, id="ulf", nom="Ulf")
R = lambda who, jet, res, bonus: {"qui": who, "jet": jet, "de": "d20", "resultat": res, "bonus": bonus, "total": res + bonus}


class Screen:
    def __init__(self, name):
        self.name, self.got = name, []

    async def send_json(self, m):
        self.got.append(m)


async def say(t, who, text, replies, roll=None):
    engines.Script.lines = list(replies) if isinstance(replies, list) else [replies]
    await t.play(text, who, roll)


async def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "characters").mkdir()
        for s in (KYRA, ULF):
            (folder / "characters" / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
        t = Table(folder=folder)
        screens = {n: Screen(n) for n in ("Kyra", "Ulf")}
        t.clients = set(screens.values())
        t.devices = {sc: {"seat": [n]} for n, sc in screens.items()}
        t.cast = set(screens)
        engines.Script.lines, engines.Script.heard = ["[MJ] Le brouillard monte du port."], []
        await t.start("phare-de-brumesel-pf2")
        check("a Pathfinder table", t.pf2)
        t.state["jets"] = [{"qui": n, "jet": "Initiative (Perception)", "de": "d20", "t": t.turn_no} for n in ("Kyra", "Ulf")]
        await say(t, "Kyra", "Initiative : le d20 fait 12, +6, total 18.",
                  "[MJ] Ulf, ton initiative. Kyra, la tienne ?\n[JET] {\"qui\": \"Kyra\", \"jet\": \"Initiative (Perception)\", \"de\": \"d20\"}",
                  R("Kyra", "Initiative (Perception)", 12, 6))
        check("the initiative Kyra rolled is kept for the fight", t.inits.get("kyra") == ("Kyra", 18), str(getattr(t, "inits", None)))
        check("the GM asking it again: not put on her screen", not [j for j in t.state.get("jets") or [] if j["qui"] == "Kyra"], str(t.state.get("jets")))
        await t.play("Initiative : le d20 fait 19, +6, total 25.", "Kyra", R("Kyra", "Initiative (Perception)", 19, 6))
        check("a second throw does not count", t.inits.get("kyra") == ("Kyra", 18), str(t.inits))
        await t.reset()
    print("RESULT", "PASS" if results and all(results.values()) else "FAIL", f"{sum(results.values())}/{len(results)}")
    sys.exit(0 if results and all(results.values()) else 1)


asyncio.run(main())
