"""No server: the code judges a check or a save the GM asks with a DC (DND-p8x slice « jets », after DND-8dp; Alex, 16 Dec 2026: « 2, 3
et 4 »). [JET] {"qui", "jet", "de", "dd"}: the DC stays with the table (never on a screen); the player's roll comes in, the table
compares the total and tells the GM « réussi » or « raté ». SRD 5.2.1, « Rolling 20 or 1 » and « D20 Tests »: a natural 20 or 1 does
nothing special for a check or a save; « Exhaustion »: the roll is reduced by 2 per level. The GM's "verdict" overrides, logged.
Played through Table.play with a scripted GM. Unticked: no verdict, the old instructions.
Usage: python bench/code_jets_test.py"""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
os.environ["DND_ENGINE"] = "script"
os.environ.pop("DND_CODE_MJ", None)
from server import combat, engines, hors_combat
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


GOLGOTH = {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "pv_max": 24, "ca": 14, "modificateurs": {"FOR": 3, "DEX": 1, "CON": 2, "SAG": 0},
           "attaques": [{"nom": "Hache à deux mains", "bonus": "+5", "degats": "1d12+3 tranchant"}]}
LYSA = {"id": "lysa", "nom": "Lysa", "niveau": 2, "classe": "Roublard", "pv_max": 16, "ca": 14, "modificateurs": {"DEX": 3, "SAG": 1}}
ST = lambda d: "[ETAT] " + json.dumps(d, ensure_ascii=False)
JET = lambda d: "[JET] " + json.dumps(d, ensure_ascii=False)
R = lambda who, jet, res, bonus: {"qui": who, "jet": jet, "de": "d20", "resultat": res, "bonus": bonus, "total": res + bonus}


class Screen:
    def __init__(self, name):
        self.name, self.got = name, []

    async def send_json(self, m):
        self.got.append(m)


async def table(folder, sheets, code=None):
    (folder / "characters").mkdir(exist_ok=True)
    for s in sheets:
        (folder / "characters" / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    if code is not None:
        (folder / "code_mj.json").write_text(json.dumps(code), encoding="utf-8")
    t = Table(folder=folder)
    screens = {s["nom"]: Screen(s["nom"]) for s in sheets}
    t.clients = set(screens.values())
    t.devices = {sc: {"seat": [n]} for n, sc in screens.items()}
    t.cast = set(screens)
    engines.Script.lines, engines.Script.heard = ["[MJ] La porte est là."], []
    await t.start("essai-la-cave-du-fanal")
    return t, screens


async def say(t, who, text, replies, roll=None):
    engines.Script.lines = list(replies) if isinstance(replies, list) else [replies]
    await t.play(text, who, roll)
    return engines.Script.heard[-1]


def journal(t, kind="code_mj"):
    return [json.loads(l) for l in t.log_file.read_text(encoding="utf-8").splitlines() if f'"type": "{kind}"' in l]


async def main():
    check("the slice is on by default, on its own", combat.flags(None, "")["jets"] and combat.flags(None, "jets")["jets"] and "jets" not in combat.NEEDS)
    check("a check's natural 20 does not succeed by itself, nor its natural 1 fail (2024 rules)", hors_combat.judge_check(20, 22, 25)[0] is False
          and hors_combat.judge_check(1, 16, 15)[0] is True and hors_combat.judge_check(20, 22, 25)[2])
    check("Exhaustion takes 2 per level off the roll", hors_combat.judge_check(10, 15, 15, 1)[:2] == (False, 13))
    check("the DC is read from \"dd\", \"dc\" or « DD 15 » in the roll's name", hors_combat.dc_of({"dd": 12}) == 12 and hors_combat.dc_of({"dc": "14"}) == 14
          and hors_combat.dc_of({"jet": "Test de Force (DD 15)"}) == 15 and hors_combat.dc_of({"jet": "Test de Force"}) is None)
    text = (ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8")
    on, off = combat.prompt(text, {"jets": True}), combat.prompt(text, {})
    check("the GM's instructions follow the setting", '"dd": 12' in on and '"verdict"' in on and '"dd": 12' not in off and '"verdict"' not in off and "<<" not in on + off)

    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), [GOLGOTH, LYSA])
        await say(t, "Golgoth", "J'enfonce la porte.", "[MJ] Golgoth, un test d'Athlétisme.\n" + JET({"qui": "Golgoth", "jet": "Test d'Athlétisme", "de": "d20", "dd": 15}))
        ask = next(a for a in t.state.get("jets") or [] if a["qui"] == "Golgoth")
        check("the roll is on Golgoth's screen, its DC is not", ask["jet"] == "Test d'Athlétisme" and "dd" not in ask
              and not any('"dd"' in json.dumps(m, ensure_ascii=False) for m in sc["Golgoth"].got if m.get("type") == "state"), str(ask))
        heard = await say(t, "Golgoth", "Test d'Athlétisme : le d20 fait 9, +5, total 14.", "[MJ] La porte tient.", R("Golgoth", "Test d'Athlétisme", 9, 5))
        check("14 against DD 15: failed, the GM told before he narrates", "Test d'Athlétisme de Golgoth : 14 contre DD 15, RATÉ" in heard, heard[:300])
        check("…in the journal", any(j["verbe"] == "jet" and j["dd"] == 15 and j["reussi"] is False for j in journal(t)))

        await say(t, None, "(suite)", "[MJ] Lysa, sauvegarde.\n" + JET({"qui": "Lysa", "jet": "Sauvegarde de Dextérité", "de": "d20", "dd": 13}))
        heard = await say(t, "Lysa", "Sauvegarde de Dextérité : le d20 fait 10, +3, total 13.", "[MJ] Tu esquives.", R("Lysa", "Sauvegarde de Dextérité", 10, 3))
        check("a save: 13 against DD 13 succeeds (equal reaches it)", "13 contre DD 13, RÉUSSI" in heard, heard[:300])

        await say(t, None, "(suite)", "[MJ] Golgoth, Perception.\n" + JET({"qui": "Golgoth", "jet": "Test de Perception", "de": "d20", "dd": 25}))
        heard = await say(t, "Golgoth", "Test de Perception : le d20 fait 20, +0, total 20.", "[MJ] Rien.", R("Golgoth", "Test de Perception", 20, 0))
        check("a natural 20 on a check below the DC fails, and the GM is told why", "20 contre DD 25, RATÉ" in heard and "un 20 naturel ne réussit pas tout seul" in heard, heard[:300])

        t.state["etats"] = {"Lysa": ["Épuisement 2"]}
        await say(t, None, "(suite)", "[MJ] Lysa, Discrétion.\n" + JET({"qui": "Lysa", "jet": "Test de Discrétion", "de": "d20", "dd": 12}))
        heard = await say(t, "Lysa", "Test de Discrétion : le d20 fait 11, +3, total 14.", "[MJ] On t'entend.", R("Lysa", "Test de Discrétion", 11, 3))
        check("Exhaustion 2: 14 − 4 = 10 against DD 12, failed", "Test de Discrétion de Lysa : 10 (Épuisement 2 : −4) contre DD 12, RATÉ" in heard, heard[:300])
        t.state["etats"] = {}

        heard = await say(t, None, "(suite)", "[MJ] En fait, Lysa avait l'aide de Golgoth.\n" + ST({"verdict": {"Lysa": "réussi"}}))
        check("the GM's \"verdict\" overrides, logged", any(j["verbe"] == "passer_outre" and j.get("sur") == "jet" and j.get("mj") is True and j.get("table") is False for j in journal(t)),
              str([j for j in journal(t) if j["verbe"] == "passer_outre"]))
        check("…and never reaches the state", "verdict" not in t.state)

        await say(t, None, "(suite)", "[MJ] Golgoth, Survie.\n" + JET({"qui": "Golgoth", "jet": "Test de Survie", "de": "d20"}))
        heard = await say(t, "Golgoth", "Test de Survie : le d20 fait 12, +0, total 12.", "[MJ] Tu trouves la piste.", R("Golgoth", "Test de Survie", 12, 0))
        check("no DC given: no verdict, the GM judges as before", "contre DD" not in heard, heard[:300])

        await say(t, None, "(suite)", "[MJ] Golgoth, Force.\n" + JET({"qui": "Golgoth", "jet": "Test de Force (DD 10)", "de": "d20"}))
        heard = await say(t, "Golgoth", "Test de Force (DD 10) : le d20 fait 8, +3, total 11.", "[MJ] Ça bouge.", R("Golgoth", "Test de Force (DD 10)", 8, 3))
        check("a DC written in the roll's name counts too", "11 contre DD 10, RÉUSSI" in heard, heard[:300])

        # the table's own rolls keep their own rules: a concentration save is not judged twice
        t.state["etats"] = {"Golgoth": ["Concentration (Bénédiction)"]}
        await say(t, None, "(suite)", "[MJ] Une pierre.\n" + ST({"degats": {"Golgoth": 4}}))
        heard = await say(t, "Golgoth", "Sauvegarde de Constitution pour garder la concentration (DD 10) : le d20 fait 12, +2, total 14.", "[MJ] Tu tiens.",
                          R("Golgoth", "Sauvegarde de Constitution pour garder la concentration (DD 10)", 12, 2))
        check("a concentration save: told once, by the concentration rule", heard.count("contre DD 10") == 1 and "réussit sa sauvegarde de concentration" in heard, heard[:400])
        await t.reset()

    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), [GOLGOTH], code={"jets": False})
        await say(t, None, "(suite)", "[MJ] Golgoth.\n" + JET({"qui": "Golgoth", "jet": "Test d'Athlétisme", "de": "d20", "dd": 15}))
        heard = await say(t, "Golgoth", "Test d'Athlétisme : le d20 fait 9, +5, total 14.", "[MJ] Ok.", R("Golgoth", "Test d'Athlétisme", 9, 5))
        check("unticked: no verdict from the table", "contre DD" not in heard, heard[:300])
        check("unticked: the old instructions", '"dd": 12' not in t.system_prompt("essai-la-cave-du-fanal"))
        await t.reset()

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
