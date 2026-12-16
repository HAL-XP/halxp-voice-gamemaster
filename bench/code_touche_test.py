"""No server: the code decides whether a player's attack hits, the GM may overrule (DND-8dp slice « touche »; Alex, 15 Dec 2026: « le code
décide [des touchés], le MJ peut passer outre »). The attack's total against the target's AC (a stat block's, an enemy inscribed with
"ca", a character's sheet); a natural 20 hits as a Critical Hit, a natural 1 misses (2024 rules, « D20 Tests » and « Critical Hits »);
a hit on a Paralyzed or Unconscious target from within 1.5 m is a Critical Hit. The damage opens on a hit and is taken off the target
(Resistance halves, Vulnerability doubles); [TOUCHE] now overrides, logged in the journal; a target without a known AC is left to the
GM's [TOUCHE] as before. Through Table.play with a scripted GM; the end replays 14 Dec 2026 (the wolves of Haut-Corn).
Usage: python bench/code_touche_test.py"""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
os.environ["DND_ENGINE"] = "script"
os.environ.pop("DND_CODE_MJ", None)
from server import combat, engines
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


GOLGOTH = {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "pv_max": 24, "ca": 14, "modificateurs": {"FOR": 3},
           "attaques": [{"nom": "Hache à deux mains", "bonus": "+5", "degats": "1d12+3 tranchant"}, {"nom": "Masse", "bonus": "+5", "degats": "1d6+3 contondant"}]}
NUMEGONOV = {"id": "numegonov", "nom": "numegonov", "niveau": 2, "classe": "Rôdeur", "pv_max": 21, "ca": 15, "modificateurs": {"DEX": 3},
             "attaques": [{"nom": "Mousquet", "bonus": "+5", "degats": "1d12+3 perforant"}]}
ST = lambda d: "[ETAT] " + json.dumps(d, ensure_ascii=False)
CARTE = lambda d: "[CARTE] " + json.dumps(d, ensure_ascii=False)
R = lambda who, jet, de, res, bonus: {"qui": who, "jet": jet, "de": de, "resultat": res, "bonus": bonus, "total": res + bonus}
ON = {"etat": True, "touche": True}


class Screen:
    def __init__(self, name):
        self.name, self.got = name, []

    async def send_json(self, m):
        self.got.append(m)


async def table(folder, code=ON):
    (folder / "characters").mkdir(exist_ok=True)
    for s in (GOLGOTH, NUMEGONOV):
        (folder / "characters" / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    (folder / "code_mj.json").write_text(json.dumps(code), encoding="utf-8")
    t = Table(folder=folder)
    sc = {n: Screen(n) for n in ("Golgoth", "numegonov")}
    t.clients = set(sc.values())
    t.devices = {s: {"seat": [n]} for n, s in sc.items()}
    t.cast = set(sc)
    engines.Script.lines, engines.Script.heard = ["[MJ] La nuit tombe."], []
    await t.start("essai-la-cave-du-fanal")
    engines.Script.lines = ["[MJ] Des créatures !\n" + CARTE({"lieu": "village", "pions": [
        {"nom": "Golgoth", "case": [10, 10]}, {"nom": "numegonov", "case": [4, 4]},
        {"nom": "Loup un", "type": "loup", "fiche": "Wolf", "case": [11, 10]}, {"nom": "Loup sanguinaire", "type": "loup", "fiche": "Dire Wolf", "case": [6, 4]},
        {"nom": "Arbuste", "type": "arbuste", "fiche": "Awakened Shrub", "case": [8, 8]}, {"nom": "Chef", "type": "bandit", "case": [14, 14]}]})
        + "\n" + ST({"ennemis": {"Chef": {"pv": 30, "max": 30}}, "combat": {"initiative": [{"nom": "Golgoth", "init": 20}, {"nom": "numegonov", "init": 18},
                                                                                         {"nom": "Loup un", "init": 10}, {"nom": "Loup sanguinaire", "init": 9}]}})]
    await t.play("(début du combat)", None)
    return t, sc


async def say(t, who, text, replies, roll=None):
    engines.Script.lines = list(replies) if isinstance(replies, list) else [replies]
    await t.play(text, who, roll)
    return engines.Script.heard[-1]


def refused(s):
    return [m.get("key") for m in s.got if m.get("type") == "error" and m.get("refused")]


def journal(t):
    return [json.loads(l) for l in t.log_file.read_text(encoding="utf-8").splitlines() if '"type": "code_mj"' in l]


async def main():
    check("the slice needs the hit points held by the code", not combat.flags(None, "touche")["touche"] and combat.flags(None, "etat,touche")["touche"])
    check("the target a roll names", combat.target_of("J'attaque Loup un avec Hache à deux mains") == "Loup un" and combat.target_of("Attaque, Mousquet contre Loup sanguinaire") == "Loup sanguinaire"
          and combat.target_of("Je lance Rayon de givre sur Arbuste") == "Arbuste" and combat.target_of("Attaque, Mousquet") is None)
    check("a natural 20 hits as a Critical Hit, a natural 1 misses, else the total against the AC", combat.verdict(20, 5, 30) == (True, True) and combat.verdict(1, 40, 10) == (False, False)
          and combat.verdict(10, 13, 13) == (True, False) and combat.verdict(10, 12, 13) == (False, False) and combat.verdict(19, 20, 25, 19) == (True, True))
    check("Resistance halves (rounded down), Vulnerability doubles, Immunity cancels", combat.weigh(9, "piercing", {"resistances": "Piercing"}) == (4, "résistance, moitié")
          and combat.weigh(5, "fire", {"vulnerabilities": "Fire"})[0] == 10 and combat.weigh(7, "poison", {"immunities": "Poison; Poisoned"})[0] == 0)

    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp))
        check("the order is set, Golgoth plays", t.state["combat"]["tour"] == "Golgoth", str(t.state.get("combat")))
        heard = await say(t, "Golgoth", "J'attaque Loup un avec Hache à deux mains : le d20 fait 10, +5, total 15.", "[MJ] La hache mord le loup.",
                          R("Golgoth", "J'attaque Loup un avec Hache à deux mains", "d20", 10, 5))
        check("an attack against a stat block's AC is judged by the table (15 against AC 12: a hit)", "15 contre CA 12, touché" in heard and t.state["coups"]["degats"] == 1
              and not t.state["coups"]["attente"], heard[:300])
        dmg = [a for a in t.state.get("jets") or [] if a.get("qui") == "Golgoth" and "gâts" in a.get("jet", "")]
        check("16 Dec (Mathis online): on a hit the weapon's damage dice come onto the player's screen, the GM told not to ask them again",
              dmg and dmg[-1]["de"] == "1d12" and "ne les redemande pas" in heard, f"{dmg} | {heard[:200]}")
        heard = await say(t, "Golgoth", "Dégâts de Hache à deux mains contre Loup un : les dés font 5, +3, total 8 tranchant.", "[MJ] Il vacille.\n" + ST({"degats": {"Loup un": 8}}),
                          R("Golgoth", "Dégâts, Hache à deux mains", "1d12", 5, 3))
        check("its damage is taken off the wolf by the table, the GM told what is left", "il lui reste 3/11" in heard, heard[:400])
        check("…and the damage request is gone once thrown", not [a for a in t.state.get("jets") or [] if a.get("qui") == "Golgoth" and "gâts" in a.get("jet", "")], str(t.state.get("jets")))
        heard = await say(t, "Golgoth", "?", "[MJ] Il tient.")
        check("a GM « degats » repeating the player's damage in that reply is taken once", t.foes["Loup un"]["pv"] == 3 and any(j["verbe"] == "doublon" for j in journal(t)), str(t.foes["Loup un"]))
        await say(t, "Golgoth", "Je termine mon tour.", "[MJ] numegonov, à toi.")
        heard = await say(t, "numegonov", "Attaque, Mousquet contre Loup sanguinaire : le d20 fait 2, +5, total 7.", "[MJ] La balle siffle.",
                          R("numegonov", "Attaque, Mousquet contre Loup sanguinaire", "d20", 2, 5))
        check("14 Dec, 21:34: the 7 against the dire wolf's AC 14 is a miss, said by the table", "7 contre CA 14, raté" in heard and t.state["coups"]["degats"] == 0, heard[:300])
        await say(t, "numegonov", "Dégâts de Mousquet : total 16.", "[MJ] Non.", R("numegonov", "Dégâts, Mousquet", "1d12+1d6", 16, 0))
        check("…its damage never opens", refused(sc["numegonov"])[-1:] == ["server.dice_no_damage"], str(refused(sc["numegonov"])))
        heard = await say(t, None, "(suite)", "[MJ] En fait la balle ricoche et touche !\n[TOUCHE] {\"qui\": \"numegonov\", \"cible\": \"Loup sanguinaire\", \"touche\": true}")
        check("[TOUCHE] overrides the table: the damage opens, the journal keeps it", t.state["coups"]["degats"] == 1
              and any(j["verbe"] == "passer_outre" and j.get("sur") == "touche" for j in journal(t)), str(t.state.get("coups")))
        await say(t, "numegonov", "Dégâts de Mousquet contre Loup sanguinaire : total 10 perforant.", "[MJ] Aïe.", R("numegonov", "Dégâts, Mousquet", "1d12", 7, 3))
        check("the overruled hit's damage is taken off", t.foes["Loup sanguinaire"]["pv"] == 22 - 10, str(t.foes["Loup sanguinaire"]))
        await say(t, None, "(suite)", "[MJ] Non, finalement il esquive.\n[TOUCHE] {\"qui\": \"numegonov\", \"touche\": false}")
        check("overruled back to a miss after the damage: the hit points come back", t.foes["Loup sanguinaire"]["pv"] == 22, str(t.foes["Loup sanguinaire"]))
        await say(t, None, "(suite)", "[MJ] Bien.\n[TOUCHE] {\"qui\": \"numegonov\", \"touche\": false}")
        check("a [TOUCHE] that agrees changes nothing", t.foes["Loup sanguinaire"]["pv"] == 22 and t.state["coups"]["degats"] == 0)
        await say(t, "numegonov", "Je termine mon tour.", "[MJ] Les loups.\n" + ST({"combat": {"tour": "Golgoth"}}))
        check("round 2: Golgoth (the wolves played)", t.state["combat"]["tour"] == "Golgoth" and t.state["combat"]["round"] == 2, str(t.state["combat"]))
        heard = await say(t, "Golgoth", "J'attaque Loup sanguinaire avec Hache à deux mains : le d20 fait 1, +5, total 6.", "[MJ] Raté.",
                          R("Golgoth", "J'attaque Loup sanguinaire avec Hache à deux mains", "d20", 1, 5))
        check("a natural 1 misses", "1 naturel" in heard and "raté" in heard and t.state["coups"]["degats"] == 0, heard[:300])

        # a creature without a stat block: the GM's verdict, then its damage still taken off the ledger
        t.state["coups"]["max"] = 3
        heard = await say(t, "Golgoth", "J'attaque Chef avec Hache à deux mains : le d20 fait 12, +5, total 17.", "[TOUCHE] {\"qui\": \"Golgoth\", \"cible\": \"Chef\", \"touche\": true}\n[MJ] Touché.",
                          R("Golgoth", "J'attaque Chef avec Hache à deux mains", "d20", 12, 5))
        check("no AC known: the GM judges with [TOUCHE] as before", t.state["coups"]["degats"] == 1 and "touché" not in heard.split("\n")[1:2], heard[:200])
        await say(t, "Golgoth", "Dégâts de Hache à deux mains contre Chef : total 9 tranchant.", "[MJ] Il grogne.", R("Golgoth", "Dégâts, Hache à deux mains", "1d12", 6, 3))
        check("…and the damage is taken off the GM's creature in the ledger", t.foes["Chef"]["pv"] == 21, str(t.foes["Chef"]))
        await say(t, None, "(suite)", "[MJ] Le chef lève son bouclier.\n" + ST({"ennemis": {"Chef": {"ca": 16}}}))
        heard = await say(t, "Golgoth", "J'attaque Chef avec Hache à deux mains : le d20 fait 9, +5, total 14.", "[MJ] Bloqué.", R("Golgoth", "J'attaque Chef avec Hache à deux mains", "d20", 9, 5))
        check("inscribed with « ca »: the table judges (14 against AC 16, a miss)", "14 contre CA 16, raté" in heard, heard[:300])

        # Resistance from the stat block, an automatic Critical Hit on a paralyzed target in reach
        await say(t, "Golgoth", "Je termine mon tour.", "[MJ] numegonov.")
        t.state.setdefault("etats", {})["Arbuste"] = ["Paralysé"]
        heard = await say(t, "numegonov", "Attaque, Mousquet contre Arbuste : le d20 fait 8, +5, total 13.", "[MJ] Touché.", R("numegonov", "Attaque, Mousquet contre Arbuste", "d20", 8, 5))
        check("paralyzed but out of reach (a musket at range): a plain hit", "touché" in heard and "COUP CRITIQUE" not in heard and not t.state["coups"]["critique"], heard[:300])
        heard = await say(t, "numegonov", "Dégâts de Mousquet contre Arbuste : total 9 perforant.", "[MJ] Des éclats.", R("numegonov", "Dégâts, Mousquet", "1d12", 6, 3))
        check("the shrub resists piercing: 9 becomes 4", t.foes["Arbuste"]["pv"] == 6 and "résistance, moitié" in heard, heard[:400])
        t.board.apply({"pions": [{"nom": "numegonov", "case": [9, 8]}]})
        t.state["coups"]["max"] = 3
        heard = await say(t, "numegonov", "Attaque, Mousquet contre Arbuste : le d20 fait 8, +5, total 13.", "[MJ] Touché.", R("numegonov", "Attaque, Mousquet contre Arbuste", "d20", 8, 5))
        check("paralyzed and within 1.5 m: a hit is a Critical Hit", "COUP CRITIQUE" in heard and t.state["coups"]["critique"] == 1, heard[:300])
        check("what the table decided is in the journal", sum(1 for j in journal(t) if j["verbe"] == "touche") >= 6)
        await t.reset()

    with tempfile.TemporaryDirectory() as tmp:          # an attack whose roll names no target (live bench, 16 Dec: the GM's [TOUCHE] every time)
        t, sc = await table(Path(tmp))
        heard = await say(t, "Golgoth", "Je frappe !", "[MJ] Frappe.\n[JET] {\"qui\": \"Golgoth\", \"jet\": \"Attaque, Hache à deux mains\", \"de\": \"d20\", \"cible\": \"Loup un\"}")
        heard = await say(t, "Golgoth", "Attaque, Hache à deux mains : le d20 fait 9, +5, total 14.", "[MJ] …", R("Golgoth", "Attaque, Hache à deux mains", "d20", 9, 5))
        check("the GM's [JET] names the target: the table judges the attack it asked", "Attaque de Golgoth contre Loup un : 14 contre CA 12, touché" in heard, heard[:300])
        t.state["coups"]["max"] = 3
        t.board.apply({"pions": [{"nom": "Golgoth", "pres_de": "Loup un"}]})
        heard = await say(t, "Golgoth", "Attaque, Hache à deux mains : le d20 fait 3, +5, total 8.", "[MJ] …", R("Golgoth", "Attaque, Hache à deux mains", "d20", 3, 5))
        check("no target named: the one enemy within 1.5 m", "Attaque de Golgoth contre Loup un : 8 contre CA 12, raté" in heard, heard[:300])
        await t.reset()

    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), {"etat": True, "touche": False})
        heard = await say(t, "Golgoth", "J'attaque Loup un avec Hache à deux mains : le d20 fait 10, +5, total 15.", "[MJ] Hmm.",
                          R("Golgoth", "J'attaque Loup un avec Hache à deux mains", "d20", 10, 5))
        check("unticked: the attack waits for the GM's [TOUCHE] as before", t.state["coups"]["attente"] and not t.state["coups"]["degats"] and "contre CA" not in heard, str(t.state.get("coups")))
        check("unticked: the instructions say « juge-la toi-même »", "juge-la toi-même" in t.system_prompt("essai-la-cave-du-fanal"))
        await t.reset()

    with tempfile.TemporaryDirectory() as tmp:          # 16 Dec 2026, Mathis online: the GM opened the fight with the bandits' initiative only
        folder = Path(tmp)
        (folder / "characters").mkdir(exist_ok=True)
        (folder / "characters" / "numegonov.json").write_text(json.dumps(NUMEGONOV, ensure_ascii=False), encoding="utf-8")
        (folder / "code_mj.json").write_text(json.dumps(ON), encoding="utf-8")
        t = Table(folder=folder)
        s1 = Screen("numegonov")
        t.clients, t.devices, t.cast = {s1}, {s1: {"seat": ["numegonov"]}}, {"numegonov"}
        engines.Script.lines, engines.Script.heard = ["[MJ] La lande."], []
        await t.start("essai-la-cave-du-fanal")
        await say(t, "numegonov", "Je tire sur les bandits !", "[MJ] Initiative, numegonov !\n" + CARTE({"lieu": "village", "pions": [{"nom": "numegonov", "case": [4, 4]},
                  {"nom": "Bandit un", "type": "bandit", "fiche": "Bandit", "case": [10, 4]}]}) + "\n" + ST({"combat": {"initiative": [{"nom": "Bandit un", "init": 15}]}}))
        fight = t.state.get("combat") or {}
        asks = [a for a in t.state.get("jets") or [] if a.get("qui") == "numegonov" and "nitiative" in a.get("jet", "")]
        check("16 Dec: a fight opened without a character's initiative waits for it: no turn yet, his die is on his screen", fight.get("tour") is None and fight.get("attente") == ["numegonov"] and asks, f"{fight} {asks}")
        heard = await say(t, "numegonov", "?", "[MJ] Lance ton dé.")
        check("…the GM is told to wait for it, and the request is not dropped meanwhile", [a for a in t.state.get("jets") or [] if "nitiative" in a.get("jet", "")] and "personne ne joue avant son jet" in heard, f"{t.state.get('jets')} | {heard[:300]}")
        heard = await say(t, "numegonov", "Initiative : le d20 fait 12, +3, total 15.", "[MJ] À toi.", R("numegonov", "Initiative", "d20", 12, 3))
        fight = t.state.get("combat") or {}
        check("…his roll goes into the order and the first one plays", fight.get("tour") in ("numegonov", "Bandit un") and "attente" not in fight
              and any(e.get("nom") == "numegonov" and e.get("init") == 15 for e in fight.get("initiative") or []) and "Tout le monde a son initiative" in heard, f"{fight} | {heard[:300]}")
        await t.reset()

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
