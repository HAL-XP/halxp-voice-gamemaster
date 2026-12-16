"""No server: the code holds the rests (DND-p8x slice « repos », after DND-8dp; Alex, 16 Dec 2026: « 2, 3 et 4 »). The GM grants a rest
with an intent ([ETAT] {"repos": "court"} / "long"); the table does it, by the SRD 5.2.1 (« Short Rest », « Long Rest », the classes'
features): a Short Rest gives back one use of Rage and Second Wind, all of Action Surge, a Warlock's pact slots, and counts the Hit
Point Dice the players roll (at least 1 hit point each, none once spent); a Long Rest gives back all hit points and ALL the Hit Point
Dice (2024 rules), slots and uses, one Exhaustion level less; nobody at 0 hit points rests, nor in a fight. The uses are counted when
the player says them on its screen (Rage, « J'utilise Second souffle ») or when the GM writes "usage". Played through Table.play
with a scripted GM. Unticked, the rest of before (rules.rest) and the old instructions.
Usage: python bench/code_repos_test.py"""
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


GOLGOTH = {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "pv_max": 24, "ca": 14, "modificateurs": {"FOR": 3, "DEX": 1, "CON": 2},
           "attaques": [{"nom": "Hache à deux mains", "bonus": "+5", "degats": "1d12+3 tranchant"}], "capacites_liste": [{"nom": "Rage"}], "ressources": {"rages": "2"}}
BRUNE = {"id": "brune", "nom": "Brune", "niveau": 3, "classe": "Guerrier", "pv_max": 28, "ca": 16, "modificateurs": {"FOR": 3, "CON": 2},
         "capacites_liste": [{"nom": "Second souffle"}, {"nom": "Fougue"}], "ressources": {"second souffle": "2"}}
MORGANE = {"id": "morgane", "nom": "Morgane", "niveau": 2, "classe": "Occultiste", "pv_max": 15, "ca": 12, "modificateurs": {"CHA": 3},
           "emplacements": {"1": 2}, "sorts_connus": [{"nom": "Maléfice", "niveau": 1, "concentration": True}]}
ST = lambda d: "[ETAT] " + json.dumps(d, ensure_ascii=False)
R = lambda who, jet, de, res, bonus: {"qui": who, "jet": jet, "de": de, "resultat": res, "bonus": bonus, "total": res + bonus}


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
    engines.Script.lines, engines.Script.heard = ["[MJ] La nuit tombe."], []
    await t.start("essai-la-cave-du-fanal")
    return t, screens


async def say(t, who, text, replies, roll=None):
    engines.Script.lines = list(replies) if isinstance(replies, list) else [replies]
    await t.play(text, who, roll)
    return engines.Script.heard[-1]


def journal(t, kind="code_mj"):
    return [json.loads(l) for l in t.log_file.read_text(encoding="utf-8").splitlines() if f'"type": "{kind}"' in l]


async def main():
    # ---- the setting and the rules' pieces
    check("the slice is on by default, needs the code to hold the hit points", combat.flags(None, "")["repos"] and not combat.flags(None, "etat")["repos"]
          and combat.NEEDS["repos"] == "etat")
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "code_mj.json"
        f.write_text('{"etat": false}', encoding="utf-8")
        check("without the hit points held by the code, no rests by the code", not combat.flags(f, "")["repos"])
    check("Hit Point Dice by class (SRD): Barbarian d12, Fighter d10, Warlock d8, Wizard d6", [hors_combat.hit_die({"classe": c}) for c in ("Barbare", "Guerrier", "Occultiste", "Magicien")] == [12, 10, 8, 6])
    check("Action Surge: one use from Fighter level 2, two from 17", hors_combat.top_uses(BRUNE, "fougue") == 1 and hors_combat.top_uses(dict(BRUNE, niveau=17), "fougue") == 2
          and hors_combat.top_uses(GOLGOTH, "fougue") is None)
    check("the uses come from the sheet's « ressources », else its class table at its level", hors_combat.top_uses(GOLGOTH, "rages") == 2
          and hors_combat.top_uses({"nom": "X", "classe": "Barbare", "niveau": 3}, "rages") == 3)
    text = (ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8")
    on, off = combat.prompt(text, {"etat": True, "repos": True}), combat.prompt(text, {"etat": True})
    check("the GM's instructions follow the setting", '"repos": "court"' in on and '"usage"' in on and '"repos": "court"' not in off and '"repos": {"court": ["Nom", …]}' in off
          and "<<" not in on + off)

    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), [GOLGOTH, BRUNE, MORGANE])
        check("the game starts with every character's Hit Point Dice held by the table", t.state["des_de_vie"] == {"Golgoth": {"reste": 2, "max": 2, "de": 12},
              "Brune": {"reste": 3, "max": 3, "de": 10}, "Morgane": {"reste": 2, "max": 2, "de": 8}}, str(t.state.get("des_de_vie")))

        # ---- uses counted: Rage on its turn, « J'utilise Second souffle », the GM's "usage"
        await say(t, None, "(suite)", "[MJ] Des rats !\n" + ST({"combat": {"initiative": [{"nom": "Golgoth", "init": 20}, {"nom": "Brune", "init": 15}, {"nom": "Morgane", "init": 10}]}}))
        heard = await say(t, "Golgoth", "J'entre en rage !", "[MJ] Il hurle.")
        check("Rage said on its turn: one use counted", t.state["usages"]["Golgoth"]["rages"] == 1 and "utilise Rage" in heard and "il lui en reste 1 sur 2" in heard, heard[:300])
        await say(t, "Golgoth", "Je termine mon tour.", "[MJ] Brune ?")
        heard = await say(t, "Brune", "J'utilise Second souffle.", "[MJ] Tu reprends ton souffle.")
        check("« J'utilise Second souffle » (its button): one use counted", t.state["usages"]["Brune"]["second souffle"] == 1, str(t.state.get("usages")))
        heard = await say(t, "Brune", "J'utilise ma fougue !", "[MJ] Encore une action.")
        check("Action Surge said on its turn: its one use counted", t.state["usages"]["Brune"]["fougue"] == 1, str(t.state.get("usages")))
        heard = await say(t, "Brune", "Je réutilise ma fougue, fougue !", "[MJ] Non.")
        check("…a second Action Surge: none left, refused, the GM told", t.state["usages"]["Brune"]["fougue"] == 1 and "n'a plus d'usage de Fougue" in heard, heard[:300])
        await say(t, None, "(suite)", "[MJ] Elle souffle encore.\n" + ST({"usage": {"Brune": "Second souffle"}}))
        check("the GM's \"usage\": the second Second Wind", t.state["usages"]["Brune"]["second souffle"] == 2, str(t.state.get("usages")))
        heard = await say(t, None, "(suite)", "[MJ] Et encore.\n" + ST({"usage": {"Brune": "Second souffle"}}))
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("…a third: refused, the GM told none is left", t.state["usages"]["Brune"]["second souffle"] == 2 and "n'a plus d'usage de Second souffle" in heard, heard[:300])
        check("the GM reads the uses left with each message", "usages restants : " in heard and "Golgoth Rage 1/2" in heard and "Brune Second souffle 0/2" in heard, heard[-500:])
        heard = await say(t, None, "(suite)", "[MJ] On se repose ?\n" + ST({"repos": "court"}))
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("no rest in a fight: nothing given back, the GM told", t.state["usages"]["Brune"]["second souffle"] == 2 and "Pas de repos en plein combat" in heard, heard[:300])

        # ---- hurt, then a Short Rest
        await say(t, None, "(suite)", "[MJ] Les rats fuient.\n" + ST({"degats": {"Golgoth": 15, "Brune": 10, "Morgane": 15}}) + "\n" + ST({"combat": None}))
        check("Morgane at 0, the others hurt", t.state["pv"]["Morgane"]["pv"] == 0 and t.state["pv"]["Golgoth"]["pv"] == 9, str(t.state["pv"]))
        t.state["emplacements"] = {"Morgane": {"1": 0}}
        heard = await say(t, "Golgoth", "Je propose un repos court.", "[MJ] Une heure au calme.\n" + ST({"repos": "court"}))
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("Short Rest: one use of Rage and of Second Wind back, all of Action Surge", t.state["usages"]["Golgoth"]["rages"] == 0 and t.state["usages"]["Brune"]["second souffle"] == 1
              and t.state["usages"]["Brune"]["fougue"] == 0, str(t.state["usages"]))
        check("…at 0 hit points, no rest: Morgane's pact slots stay spent", t.state["emplacements"]["Morgane"] == {"1": 0} and "Morgane est à 0 point de vie : pas de repos" in heard, heard[:600])
        check("…the GM is told what came back and the dice left", "REPOS COURT fait par la table pour Golgoth" in heard and "il lui en reste 2 sur 2 (d12)" in heard, heard[:600])
        check("…hit points are not given by a Short Rest itself", t.state["pv"]["Golgoth"]["pv"] == 9)

        # ---- Hit Point Dice: healed and counted, at least 1, none once spent
        heard = await say(t, "Golgoth", "Dé de vie : 9", "[MJ] Ça va mieux.", R("Golgoth", "Dé de vie, repos court", "1d12", 7, 2))
        check("a Hit Point Die heals its total and is counted", t.state["pv"]["Golgoth"]["pv"] == 18 and t.state["des_de_vie"]["Golgoth"]["reste"] == 1
              and "il lui reste 1 dé de vie sur 2" in heard, heard[:300])
        t.state["pv"]["Golgoth"]["pv"] = 10
        heard = await say(t, "Golgoth", "Dé de vie : 1, -2", "[MJ] Bof.", {"qui": "Golgoth", "jet": "Dé de vie, repos court", "de": "1d12", "resultat": 1, "bonus": -2, "total": -1})
        check("…at least 1 hit point per die (SRD « Spend Hit Point Dice »)", t.state["pv"]["Golgoth"]["pv"] == 11 and t.state["des_de_vie"]["Golgoth"]["reste"] == 0, str(t.state["pv"]["Golgoth"]))
        why = t.roll_gate("Golgoth", R("Golgoth", "Dé de vie, repos court", "1d12", 5, 2))
        check("…none left: the next Hit Die is refused before the GM hears it", why and why["key"] == "server.no_hit_dice", str(why))
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("the GM reads the Hit Point Dice left", "dés de vie restants : Golgoth 0/2" in heard, heard[-500:])
        await say(t, "Brune", "Dé de vie : 6", "[MJ] Bien.", R("Brune", "Dé de vie, repos court", "1d10", 4, 2))
        check("Brune's die too: 18 + 6", t.state["pv"]["Brune"]["pv"] == 24 and t.state["des_de_vie"]["Brune"]["reste"] == 2, str(t.state["pv"]["Brune"]))
        full = t.state["pv"]["Brune"]["max"]
        t.state["pv"]["Brune"]["pv"] = full
        await say(t, "Brune", "Dé de vie : 6", "[MJ] Bien.", R("Brune", "Dé de vie, repos court", "1d10", 4, 2))
        check("a die rolled at full hit points is not spent", t.state["des_de_vie"]["Brune"]["reste"] == 2)

        # ---- a Long Rest
        await say(t, None, "(suite)", "[MJ] On la soigne.\n" + ST({"soins": {"Morgane": 3}}))
        t.state["etats"] = {**(t.state.get("etats") or {}), "Golgoth": ["Épuisement 2"], "Brune": ["Épuisement"]}
        t.state["pv"]["Golgoth"]["temp"] = 4
        await say(t, None, "(suite)", "[MJ] Morgane lance un sort.\n" + ST({"emplacement": {"Morgane": 1}}))
        heard = await say(t, None, "(suite)", "[MJ] Une nuit à l'auberge.\n" + ST({"repos": "long"}))
        heard = await say(t, None, "(suite)", "[MJ] Au matin…")
        check("Long Rest: all hit points back, temporary ones gone", all(t.state["pv"][n]["pv"] == t.state["pv"][n]["max"] for n in ("Golgoth", "Brune", "Morgane"))
              and "temp" not in t.state["pv"]["Golgoth"], str(t.state["pv"]))
        check("…ALL the Hit Point Dice back (2024 rules, not half)", t.state["des_de_vie"]["Golgoth"]["reste"] == 2 and t.state["des_de_vie"]["Brune"]["reste"] == 3, str(t.state["des_de_vie"]))
        check("…slots and uses back", "Morgane" not in (t.state.get("emplacements") or {}) and "Brune" not in (t.state.get("usages") or {}), str((t.state.get("emplacements"), t.state.get("usages"))))
        check("…one Exhaustion level less", t.state["etats"].get("Golgoth") == ["Épuisement 1"] and not t.state["etats"].get("Brune"), str(t.state.get("etats")))
        check("…the GM is told, once per character", heard.count("REPOS LONG fait par la table") == 3 and "Épuisement 2 → 1" in heard, heard[:800])
        check("the GM's line holds nothing spent once all is back", "dés de vie restants" not in heard.split("(tenu par la table")[-1] and "usages restants" not in heard.split("(tenu par la table")[-1])
        await say(t, None, "(suite)", "[MJ] Golgoth seul se repose.\n" + ST({"repos": {"court": ["Golgoth"]}}))
        check("a rest for some only", any(j["verbe"] == "repos" and j.get("qui") == ["Golgoth"] for j in journal(t)), str([j for j in journal(t) if j["verbe"] == "repos"]))
        check("every rest and use is in the journal", sum(1 for j in journal(t) if j["verbe"] == "usage") >= 5)
        await t.reset()

    # ---- the campaign goes on: the dice and the uses where the last session left them
    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), [GOLGOTH])
        t.code_start({"pv": {"Golgoth": {"pv": 10, "max": 24}}, "des_de_vie": {"Golgoth": {"reste": 0, "max": 2, "de": 12}}, "usages": {"Golgoth": {"rages": 2}}})
        check("a campaign's next session starts with the dice and the uses left", t.state["des_de_vie"]["Golgoth"]["reste"] == 0 and t.state["usages"]["Golgoth"]["rages"] == 2)
        await t.reset()

    # ---- unticked: the rest of before
    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), [GOLGOTH, MORGANE], code={"repos": False})
        check("unticked: no Hit Point Dice held", "des_de_vie" not in t.state)
        await say(t, None, "(suite)", "[MJ] Aïe.\n" + ST({"degats": {"Golgoth": 10}}))
        t.state["emplacements"] = {"Morgane": {"1": 0}}
        heard = await say(t, None, "(suite)", "[MJ] Repos.\n" + ST({"repos": {"court": ["Morgane"]}}))
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("unticked: the short rest of before (pact slots back, its words)", "Morgane" not in t.state.get("emplacements", {}) and "Ses dés de vie, c'est lui qui les lance" in heard, heard[:400])
        await say(t, "Golgoth", "J'entre en rage !", "[MJ] Grr.")
        check("unticked: no uses counted", "usages" not in t.state)
        check("unticked: the old instructions", '"repos": {"court": ["Nom", …]}' in t.system_prompt("essai-la-cave-du-fanal"))
        await t.reset()

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
