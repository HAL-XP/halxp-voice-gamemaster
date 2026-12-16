"""No server: the code rolls the monsters' dice, the GM may soften (DND-8dp slice « monstres »; Alex, 15 Dec 2026: « le code lance [les dés
des monstres], le MJ peut adoucir »). Each table message in a fight carries the coming creatures' attacks, rolled ahead from their stat
blocks (two d20 for Advantage and Disadvantage, the damage, a Critical Hit's damage), with whom each would hit. The GM writes [ATTAQUE]
{"qui", "cible", "attaque"}; the table plays the announced roll against the target's AC, shows the dice, takes the damage off (Unconscious
at 0, death saves, concentration) and tells the GM. « adoucir » (a number, or "rate") is hidden from the players and kept in the journal.
Through Table.play with a scripted GM; a part replays the dire wolf's bite of 14 Dec 2026, 21:31.
Usage: python bench/code_monstres_test.py"""
import asyncio, copy, json, os, random, re, sys, tempfile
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


GOLGOTH = {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "pv_max": 14, "ca": 14, "modificateurs": {"FOR": 3},
           "attaques": [{"nom": "Hache à deux mains", "bonus": "+5", "degats": "1d12+3 tranchant"}]}
NUMEGONOV = {"id": "numegonov", "nom": "numegonov", "niveau": 2, "classe": "Rôdeur", "pv_max": 21, "ca": 15, "modificateurs": {"DEX": 3},
             "attaques": [{"nom": "Mousquet", "bonus": "+5", "degats": "1d12+3 perforant"}]}
ST = lambda d: "[ETAT] " + json.dumps(d, ensure_ascii=False)
CARTE = lambda d: "[CARTE] " + json.dumps(d, ensure_ascii=False)
ATT = lambda d: "[ATTAQUE] " + json.dumps(d, ensure_ascii=False)
ON = {"etat": True, "touche": True, "monstres": True}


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
    engines.Script.lines = ["[MJ] Les loups !\n" + CARTE({"lieu": "village", "pions": [
        {"nom": "Golgoth", "case": [10, 10]}, {"nom": "numegonov", "case": [4, 4]},
        {"nom": "Loup un", "type": "loup", "fiche": "Wolf", "case": [11, 10]}, {"nom": "Loup sanguinaire", "type": "loup", "fiche": "Dire Wolf", "case": [10, 11]}]})
        + "\n" + ST({"combat": {"initiative": [{"nom": "Loup un", "init": 21}, {"nom": "Loup sanguinaire", "init": 16}, {"nom": "numegonov", "init": 8}, {"nom": "Golgoth", "init": 5}]}})]
    await t.play("(début du combat)", None)
    return t, sc


async def say(t, who, text, replies, roll=None):
    engines.Script.lines = list(replies) if isinstance(replies, list) else [replies]
    await t.play(text, who, roll)
    return engines.Script.heard[-1]


def journal(t):
    return [json.loads(l) for l in t.log_file.read_text(encoding="utf-8").splitlines() if '"type": "code_mj"' in l]


def dice(s):
    return [m["roll"] for m in s.got if m.get("type") == "dice"]


async def main():
    beasts = json.loads((ROOT / "data" / "monstres.json").read_text(encoding="utf-8"))["monstres"]
    wolf = next(m for m in beasts if m["nom"] == "Wolf")
    spider = next(m for m in beasts if m["nom"] == "Giant Spider")
    captain = next(m for m in beasts if m["nom"] == "Bandit Captain")
    check("a stat block's attacks are read (bonus, dice, type)", combat.attacks(wolf) == [{"nom": "Bite", "bonus": 4, "dice": "1d6+2", "kind": "piercing", "dice2": "", "kind2": "", "portee": "melee"}])
    check("an extra damage (« plus 7 (2d6) Poison ») is read, a saving-throw action is not", combat.attacks(spider)[0]["dice2"] == "2d6" and len(combat.attacks(spider)) == 1)
    check("Multiattack: two attacks", combat.multiattack(captain) == 2 and combat.multiattack(wolf) == 1)
    check("305 creatures of 333 have attacks the table can roll", sum(1 for m in beasts if combat.attacks(m)) >= 300)
    rng = random.Random(4)
    r = combat.preroll(combat.attacks(wolf)[0], rng)
    a = combat.attacks(wolf)[0]
    s = combat.strike(a, {**r, "d20": [20, 3]}, 30)
    check("a natural 20 hits whatever the AC, with the Critical Hit's damage (dice twice, the bonus once)", s["hit"] and s["crit"] and s["degats"] == r["critique"] and len(r["faces_crit"]) == 2)
    check("Advantage takes the higher die, Disadvantage the lower", combat.strike(a, {**r, "d20": [3, 17]}, 10, "avantage")["nat"] == 17 and combat.strike(a, {**r, "d20": [3, 17]}, 10, "desavantage")["nat"] == 3)
    check("conditions: a prone target is easier from 1.5 m and harder from afar; both sides cancel", combat.edge([], ["À terre"], True, True) == "avantage"
          and combat.edge([], ["À terre"], False, False) == "desavantage" and combat.edge(["Empoisonné"], ["Aveuglé"], True, True) == "")

    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp))
        given, pinned = {}, {}
        line = t.monster_line

        def hook():          # what the GM was handed for the reply it is about to write; a test may pin a set's dice
            out = line()
            for k, v in pinned.items():
                if k in t.prerolls:
                    t.prerolls[k]["sets"][0].update(v)
            given.clear()
            given.update(copy.deepcopy(t.prerolls))
            return out
        t.monster_line = hook
        check("the wolves open the fight", t.state["combat"]["tour"] == "Loup un", str(t.state.get("combat")))
        heard = await say(t, "Golgoth", "Je lève ma hache.", "[MJ] Le loup gris bondit.")
        check("the GM is handed the coming creatures' attacks, rolled ahead, with whom they hit", "(attaques de tes créatures, lancées par la table" in heard
              and "Loup un — Bite" in heard and "Loup sanguinaire — Bite" in heard and "CA Golgoth 14, numegonov 15" in heard, heard[-900:])
        check("…outside what stays in the conversation", "(attaques de tes créatures" not in heard.split("(tenu par la table")[0])
        # the GM plays the wolf with the numbers it was handed
        hp0 = t.state["pv"]["Golgoth"]["pv"]
        heard = await say(t, None, "(suite)", "[MJ] Le loup gris mord.\n" + ATT({"qui": "Loup un", "cible": "Golgoth", "attaque": "Bite"}) + "\n[MJ] …\n" + ST({"combat": {"tour": "Loup sanguinaire"}}))
        want = combat.strike(combat.attacks(wolf)[0], given[("loup un", "bite")]["sets"][0], 14, "")
        shown = [d for d in dice(sc["numegonov"]) if d["qui"] == "Loup un"]
        check("[ATTAQUE] plays the roll the GM was handed: the screens see it", shown and shown[0]["resultat"] == want["nat"] and shown[0]["total"] == want["total"], f"{shown} {want}")
        check("…and its damage, taken off the target by the table", t.state["pv"]["Golgoth"]["pv"] == max(0, hp0 - want["degats"]) and (len(shown) == 2) == want["hit"], f"{hp0} {t.state['pv']} {want}")
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("the GM is told what the table played", "Attaque jouée par la table : Loup un, Bite contre Golgoth" in heard, heard[:400])
        check("the attack is in the journal", any(j["verbe"] == "attaque" and j["qui"] == "Loup un" for j in journal(t)))
        # softened: a blow of 8 that would drop Golgoth (at 3) brought down to 1, never shown as softened
        t.state["pv"]["Golgoth"]["pv"] = 3
        pinned[("loup sanguinaire", "bite")] = {"d20": [15, 15], "degats": 8, "critique": 14}
        before = len(dice(sc["Golgoth"]))
        await say(t, None, "(suite)", "[MJ] Le grand loup le frôle.\n" + ATT({"qui": "Loup sanguinaire", "cible": "Golgoth", "attaque": "Bite", "adoucir": 1}))
        shown = dice(sc["Golgoth"])[before:]
        check("« adoucir »: the damage brought down to what the GM said", t.state["pv"]["Golgoth"]["pv"] == 2, str(t.state["pv"]["Golgoth"]))
        check("…shown on the screens as if the dice had fallen so (no word of softening)", shown and shown[-1]["total"] == 1
              and "adouc" not in json.dumps([m for s in sc.values() for m in s.got], ensure_ascii=False), str(shown))
        check("…kept in the journal with the real roll", any(j["verbe"] == "adoucir" and j["avant"]["degats"] == 8 and j["apres"]["degats"] == 1 for j in journal(t)))
        await say(t, None, "(suite)", "[MJ] Il rate de peu.\n" + ATT({"qui": "Loup sanguinaire", "cible": "Golgoth", "attaque": "Bite", "adoucir": "rate"}))
        last = [d for d in dice(sc["Golgoth"]) if d["qui"] == "Loup sanguinaire"][-1]
        check("« adoucir »: \"rate\" turns the hit into a miss, the d20 shown misses", t.state["pv"]["Golgoth"]["pv"] == 2 and last["total"] < 14 and last["jet"].startswith("Bite"), str(last))
        # down to 0: Unconscious and Prone
        heard = await say(t, None, "(suite)", "[MJ] Les crocs.\n" + ATT({"qui": "Loup sanguinaire", "cible": "Golgoth", "attaque": "Bite"}))
        e = (t.state.get("etats") or {}).get("Golgoth") or []
        check("a monster's hit at 2 hit points (8 damage): down, Unconscious and Prone", t.state["pv"]["Golgoth"]["pv"] == 0 and "Inconscient" in e and "À terre" in e, str((t.state["pv"]["Golgoth"], e)))
        heard = await say(t, None, "(suite)", "[MJ] …")
        ahead = heard[heard.find("(attaques de tes créatures"):]
        check("a downed character in reach: the attacks ahead say Advantage, a hit is a Critical Hit", "Golgoth (avantage)" in ahead
              and ("critique sur Golgoth" in ahead or "rate Golgoth" in ahead), ahead[:600])
        pinned[("loup sanguinaire", "bite")] = {"d20": [12, 4], "degats": 6, "critique": 11}
        await say(t, None, "(suite)", "[MJ] Il s'acharne.\n" + ATT({"qui": "Loup sanguinaire", "cible": "Golgoth", "attaque": "Bite"}))
        check("hit at 0 from 1.5 m: a Critical Hit, two failed death saves (Advantage takes the 12)", (t.state.get("mort") or {}).get("Golgoth", {}).get("echecs") == 2, str(t.state.get("mort")))
        # the GM's own [DE] for a creature with a stat block (live bench, 16 Dec: the first bite of the fight): judged by the table, damage taken off
        t.state["pv"]["numegonov"]["pv"] = 21
        heard = await say(t, None, "(suite)", "[MJ] Le loup gris bondit sur numegonov.\n[DE] {\"qui\": \"Loup un\", \"jet\": \"Attaque contre numegonov\", \"de\": \"d20\", \"resultat\": 14, \"bonus\": 9, \"total\": 23}\n"
                          "[DE] {\"qui\": \"Loup un\", \"jet\": \"Dégâts, Morsure\", \"de\": \"1d6\", \"resultat\": 3, \"bonus\": 2, \"total\": 5}\n" + ST({"degats": {"numegonov": 5}}))
        shown = [d for d in dice(sc["numegonov"]) if d["qui"] == "Loup un" and d["jet"].startswith("Attaque contre")][-1]
        check("a GM's [DE] attack of a sheet creature: the stat block's bonus (+4), judged against the AC (18 vs 15: a hit)", shown["total"] == 18 and shown["bonus"] == 4, str(shown))
        check("…its damage [DE] taken off once, the GM's « degats » repeating it ignored", t.state["pv"]["numegonov"]["pv"] == 16, str(t.state["pv"]["numegonov"]))
        heard = await say(t, None, "(suite)", "[MJ] Le loup gris retente.\n[DE] {\"qui\": \"Loup un\", \"jet\": \"Attaque contre numegonov\", \"de\": \"d20\", \"resultat\": 3, \"bonus\": 4, \"total\": 7}\n"
                          "[DE] {\"qui\": \"Loup un\", \"jet\": \"Dégâts, Morsure\", \"de\": \"1d6\", \"resultat\": 4, \"bonus\": 2, \"total\": 6}\n" + ST({"degats": {"numegonov": 6}}))
        check("…a miss: its damage is refused", t.state["pv"]["numegonov"]["pv"] == 16, str(t.state["pv"]["numegonov"]))
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("…and the GM is told, with [ATTAQUE] as the way", "jugé par la table : 7 contre CA 15, raté" in heard and "écris [ATTAQUE]" in heard and "non appliqués" in heard, heard[:500])
        # refusals
        await say(t, None, "(suite)", "[MJ] …\n" + ATT({"qui": "Brigand masqué", "cible": "numegonov", "attaque": "Gourdin"}))
        before = len([d for d in dice(sc["numegonov"]) if d["qui"] == "Loup sanguinaire"])
        heard = await say(t, None, "(suite)", "[MJ] …\n" + ATT({"qui": "Loup sanguinaire", "cible": "numegonov", "attaque": "Morsure"}))
        check("a creature without a stat block: refused with a note (the GM rolls it)", "Brigand masqué n'a pas de fiche que la table sait lire" in heard, heard[:300])
        check("a creature with one attack: the GM's French name for it plays it", len([d for d in dice(sc["numegonov"]) if d["qui"] == "Loup sanguinaire"]) > before)
        await t.reset()

    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), {"etat": True, "touche": True, "monstres": False})
        heard = await say(t, "Golgoth", "Je lève ma hache.", "[MJ] Le loup gris bondit.\n" + ATT({"qui": "Loup un", "cible": "Golgoth", "attaque": "Bite"}))
        check("unticked: no attacks rolled ahead, [ATTAQUE] does nothing", "(attaques de tes créatures" not in heard and t.state["pv"]["Golgoth"]["pv"] == 14
              and not [d for d in dice(sc["Golgoth"]) if d["qui"] == "Loup un"])
        check("unticked: the instructions keep the GM's own dice and softening", "Écris alors directement la valeur adoucie" in t.system_prompt("essai-la-cave-du-fanal"))
        await t.reset()

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
