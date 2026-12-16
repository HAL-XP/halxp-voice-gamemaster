"""No server: an unclear sentence in a fight becomes two buttons on the player's screen (DND-8dp slice « confirmer »; Alex, 15 Dec 2026:
« confirmation à 2 boutons », the GM never guesses). The GM writes [CONFIRME] {"qui", "a", "b"}; the table puts the two readings in the
state for that player's screen, takes back any roll the GM asked of him in that reply and refuses one asked or judged until he answers;
his next message (a button, or other words) takes the question away, and the GM hears only that. Replays numegonov's 21:33 of 14 Dec 2026
(« Je pense que la douleur sera moins grave. » — the GM guessed the dire wolf and opened a shot; « nooon »).
Usage: python bench/code_confirmer_test.py"""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
os.environ["DND_ENGINE"] = "script"
os.environ.pop("DND_CODE_MJ", None)
from server import engines
from server.app import Table
from server.brain import parse_line

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


GOLGOTH = {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "pv_max": 14, "ca": 14, "attaques": [{"nom": "Hache à deux mains", "bonus": "+5", "degats": "1d12+3 tranchant"}]}
NUMEGONOV = {"id": "numegonov", "nom": "numegonov", "niveau": 2, "classe": "Rôdeur", "pv_max": 21, "ca": 15, "attaques": [{"nom": "Mousquet", "bonus": "+5", "degats": "1d12+3 perforant"}]}
ST = lambda d: "[ETAT] " + json.dumps(d, ensure_ascii=False)
CONF = lambda d: "[CONFIRME] " + json.dumps(d, ensure_ascii=False)
JET = lambda d: "[JET] " + json.dumps(d, ensure_ascii=False)
A, B = "Je tire sur le loup sanguinaire", "Je pose Marque du chasseur sur le loup sanguinaire"


class Screen:
    def __init__(self, name):
        self.name, self.got = name, []

    async def send_json(self, m):
        self.got.append(m)


async def table(folder, code=None):
    (folder / "characters").mkdir(exist_ok=True)
    for s in (GOLGOTH, NUMEGONOV):
        (folder / "characters" / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    if code is not None:
        (folder / "code_mj.json").write_text(json.dumps(code), encoding="utf-8")
    t = Table(folder=folder)
    sc = {n: Screen(n) for n in ("Golgoth", "numegonov")}
    t.clients = set(sc.values())
    t.devices = {s: {"seat": [n]} for n, s in sc.items()}
    t.cast = set(sc)
    engines.Script.lines, engines.Script.heard = ["[MJ] La nuit tombe."], []
    await t.start("essai-la-cave-du-fanal")
    return t, sc


async def say(t, who, text, replies, roll=None):
    engines.Script.lines = list(replies) if isinstance(replies, list) else [replies]
    await t.play(text, who, roll)
    return engines.Script.heard[-1]


async def main():
    check("[CONFIRME] is read like the other JSON tags", parse_line(CONF({"qui": "numegonov", "a": A, "b": B})) == {"kind": "confirm", "confirm": {"qui": "numegonov", "a": A, "b": B}})
    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp))
        await say(t, None, "(combat)", "[MJ] Les loups.\n" + ST({"combat": {"initiative": [{"nom": "numegonov", "init": 8}, {"nom": "Golgoth", "init": 5}, {"nom": "Loup sanguinaire", "init": 3}]}}))
        check("numegonov plays", t.state["combat"]["tour"] == "numegonov")
        await say(t, "numegonov", "Je pense que la douleur sera moins grave.",
                  "[MJ] numegonov, tu voulais dire quoi ?\n" + CONF({"qui": "numegonov", "a": A, "b": B}) + "\n" + JET({"qui": "numegonov", "jet": "Attaque, Mousquet", "de": "d20"})
                  + "\n[TOUCHE] {\"qui\": \"numegonov\", \"touche\": true}")
        check("the two readings are in the state, for his screen", t.state.get("confirmer", {}).get("a") == A and t.state["confirmer"]["b"] == B and t.state["confirmer"]["qui"] == "numegonov",
              str(t.state.get("confirmer")))
        check("the screens are told", any((m.get("state") or {}).get("confirmer") for m in sc["numegonov"].got if m.get("type") == "state"))
        check("no roll opens for him while he chooses (the GM's guess at 21:33 opened a shot)", not [j for j in t.state.get("jets") or [] if j.get("qui") == "numegonov"]
              and not (t.state.get("coups") or {}).get("degats"), str((t.state.get("jets"), t.state.get("coups"))))
        heard = await say(t, "numegonov", B, "[MJ] La marque se pose sur le grand loup.")
        check("he taps a reading: the question goes away", "confirmer" not in t.state)
        check("the GM hears only the reading chosen, as his message", heard.startswith(f"[numegonov] {B}"), heard[:120])
        check("the journal keeps question and answer", sum(1 for l in t.log_file.read_text(encoding="utf-8").splitlines() if '"verbe": "confirmer"' in l) == 2)
        await say(t, None, "(suite)", "[MJ] ?\n" + CONF({"qui": "numegonov", "a": A, "b": B}))
        heard = await say(t, "numegonov", "euh attends non le truc là", "[MJ] Alors ?")
        check("free words while the buttons wait keep them (live bench, 16 Dec: « euh attends non le truc là » was taken as his choice)", (t.state.get("confirmer") or {}).get("qui") == "numegonov")
        heard = await say(t, "numegonov", "?", "[MJ] D'accord.\n" + CONF({"qui": "numegonov", "clos": True}))
        check("…the GM is told not to guess, and may close them", "n'a pas encore choisi" in heard and "confirmer" not in t.state, heard[:300])
        await say(t, None, "(suite)", "[MJ] ?\n" + CONF({"qui": "numegonov", "a": A, "b": B}))
        await say(t, "numegonov", A.lower() + ".", "[MJ] Tu tires.")
        check("saying one reading is the same as tapping it", "confirmer" not in t.state)
        await say(t, None, "(suite)", "[MJ] ?\n" + CONF({"qui": "Golgoth", "a": A, "b": B}))
        await say(t, "numegonov", "Je tire.", "[MJ] D'accord.")
        check("another player's message leaves the question in place", (t.state.get("confirmer") or {}).get("qui") == "Golgoth")
        await say(t, "Golgoth", A, "[MJ] Bien.\n" + ST({"combat": None}))
        heard = await say(t, None, "(suite)", "[MJ] ?\n" + CONF({"qui": "numegonov", "a": A, "b": B}))
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("outside a fight: no buttons, the GM is told to ask aloud", "confirmer" not in t.state and "[CONFIRME] sert en combat" in heard, heard[:200])
        await t.reset()

    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), {"confirmer": False})
        await say(t, None, "(combat)", "[MJ] Les loups.\n" + ST({"combat": {"initiative": [{"nom": "numegonov", "init": 8}, {"nom": "Golgoth", "init": 5}]}}))
        await say(t, "numegonov", "Je pense que…", "[MJ] ?\n" + CONF({"qui": "numegonov", "a": A, "b": B}))
        check("unticked: no buttons", "confirmer" not in t.state)
        check("unticked: the instructions do not name [CONFIRME]", "[CONFIRME]" not in t.system_prompt("essai-la-cave-du-fanal"))
        await t.reset()

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
