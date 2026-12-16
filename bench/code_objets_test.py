"""No server: the code holds coins and things (DND-p8x slice « objets », after DND-8dp; Alex, 16 Dec 2026: « 2, 3 et 4 »). The GM writes
intents in [ETAT]: "or" (a gain or a payment: gold pieces, or coins {"pa": -5}), "donne" and "retire" (things in and out of the bag),
"butin" as before. The table writes them on the sheet (the purse po/pa/pc, the bag « inventaire », the same fields the screens' bag
reads) and refuses what does not add up, with a note: a payment one cannot make (and the thing bought with it), a thing one does not
carry. An absolute "argent" that changes a purse is refused (an echo passes); "force": true overrides, logged. SRD 5.2.1, « Coins »:
1 GP = 10 SP = 100 CP. Played through Table.play with a scripted GM. Unticked: the purse of before.
Usage: python bench/code_objets_test.py"""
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


GOLGOTH = {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "pv_max": 24, "ca": 14, "po": 10, "pa": 3, "pc": 0,
           "inventaire": [{"nom": "Corde de chanvre", "qte": 1, "genre": "objet"}, {"nom": "Potion de soins", "qte": 1, "genre": "magique", "fiche": "Potion of Healing"}]}
LYSA = {"id": "lysa", "nom": "Lysa", "niveau": 2, "classe": "Roublard", "pv_max": 16, "ca": 14, "po": 2, "pa": 0, "pc": 0, "inventaire": []}
ST = lambda d: "[ETAT] " + json.dumps(d, ensure_ascii=False)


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
    engines.Script.lines, engines.Script.heard = ["[MJ] Le marché de Brumesel."], []
    await t.start("essai-la-cave-du-fanal")
    return t, screens


async def say(t, who, text, replies, roll=None):
    engines.Script.lines = list(replies) if isinstance(replies, list) else [replies]
    await t.play(text, who, roll)
    return engines.Script.heard[-1]


def sheet(folder, cid):
    return json.loads((folder / "characters" / f"{cid}.json").read_text(encoding="utf-8"))


def bag(folder, cid):
    return {i["nom"]: i.get("qte", 1) for i in sheet(folder, cid).get("inventaire") or []}


def journal(t, kind="code_mj"):
    return [json.loads(l) for l in t.log_file.read_text(encoding="utf-8").splitlines() if f'"type": "{kind}"' in l]


async def main():
    check("the slice is on by default, on its own", combat.flags(None, "")["objets"] and combat.flags(None, "objets")["objets"] and "objets" not in combat.NEEDS)
    check("coins: a payment keeps the gold it can and gives change (3 po − 15 pc = 2 po 8 pa 5 pc)", hors_combat.change({"po": 3, "pa": 0, "pc": 0}, -15) == {"po": 2, "pa": 8, "pc": 5})
    check("…a payment one cannot make: None", hors_combat.change({"po": 1, "pa": 2, "pc": 0}, -200) is None)
    check("\"or\" reads gold pieces and coins", hors_combat.said_cp(-15) == -1500 and hors_combat.said_cp(2.5) == 250 and hors_combat.said_cp({"pa": -5}) == -50
          and hors_combat.said_cp({"po": 1, "pc": 3}) == 103 and hors_combat.said_cp("x") is None)
    text = (ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8")
    on, off = combat.prompt(text, {"etat": True, "objets": True}), combat.prompt(text, {"etat": True})
    check("the GM's instructions follow the setting", '"or": {"Golgoth": -15}' in on and '"donne"' in on and '"argent": {"Nom"' not in on
          and '"argent": {"Nom"' in off and '"donne"' not in off and "<<" not in on + off)

    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        t, sc = await table(folder, [GOLGOTH, LYSA])
        # ---- a purchase in one [ETAT]
        heard = await say(t, "Golgoth", "J'achète une potion de soins.", "[MJ] Cinquante pièces d'or.\n" + ST({"or": {"Golgoth": -5}, "donne": {"Golgoth": ["Torche"]}}))
        check("a purchase: the coins paid and the thing in the bag, on the sheet", sheet(folder, "golgoth")["po"] == 5 and bag(folder, "golgoth").get("Torche") == 1,
              str((sheet(folder, "golgoth")["po"], bag(folder, "golgoth"))))
        check("…the purse the screens read is the table's", t.state["argent"]["Golgoth"] == {"po": 5, "pa": 3, "pc": 0}, str(t.state.get("argent")))
        check("…every screen reloads the sheets", any(m.get("type") == "characters" for m in sc["Lysa"].got[-12:]))
        heard = await say(t, "Golgoth", "Bien.", "[MJ] Bonne route.")
        check("…the GM is told what is left", "Golgoth paie 5 po : il lui reste 5 po 3 pa" in heard, heard[:300])
        # ---- a payment one cannot make: nothing paid, nothing given
        await say(t, "Lysa", "J'achète l'épée.", "[MJ] Quinze pièces.\n" + ST({"or": {"Lysa": -15}, "donne": {"Lysa": ["Épée longue"]}}))
        heard = await say(t, "Lysa", "Alors ?", "[MJ] Hm.")
        check("more than she has: refused, nothing paid, nothing given", sheet(folder, "lysa")["po"] == 2 and "Épée longue" not in bag(folder, "lysa")
              and "Lysa n'a que 2 po : pas de quoi payer 15 po" in heard and "n'est pas donné à Lysa" in heard, heard[:400])
        check("…in the journal", any(j["verbe"] == "refus" and j.get("sur") == "or" for j in journal(t)))
        await say(t, "Lysa", "Rien ?", "[MJ] Rien.\n" + ST({"or": {"Lysa": 0}, "pa": 0}))
        check("a stray coin key outside « or » never reaches the state (live bench)", "pa" not in t.state and t.state.get("argent", {}).get("Lysa") is None, str(t.state.get("argent")))
        # ---- coins of other kinds, change given
        await say(t, "Golgoth", "Une bière.", "[MJ] Quatre pièces de cuivre.\n" + ST({"or": {"Golgoth": {"pc": -4}}}))
        check("4 pc from 5 po 3 pa: the change in copper", t.state["argent"]["Golgoth"] == {"po": 5, "pa": 2, "pc": 6}, str(t.state["argent"]["Golgoth"]))
        # ---- loot
        await say(t, "Lysa", "Je fouille le coffre.", "[MJ] Des pièces et une dague.\n" + ST({"or": {"Lysa": 12.5}, "donne": {"Lysa": [{"nom": "Dague", "qte": 2}]}}))
        check("loot: 12.5 po is 12 po 5 pa, two daggers", t.state["argent"]["Lysa"] == {"po": 14, "pa": 5, "pc": 0} and bag(folder, "lysa").get("Dague") == 2,
              str((t.state["argent"]["Lysa"], bag(folder, "lysa"))))
        # ---- things out of the bag
        await say(t, None, "(suite)", "[MJ] Golgoth boit sa potion.\n" + ST({"retire": {"Golgoth": ["Potion de soins"]}}))
        check("« retire »: the potion drunk leaves the bag", "Potion de soins" not in bag(folder, "golgoth"), str(bag(folder, "golgoth")))
        await say(t, None, "(suite)", "[MJ] Et une autre.\n" + ST({"retire": {"Golgoth": ["Potion de soins"]}}))
        heard = await say(t, "Golgoth", "?", "[MJ] Non.")
        check("…one he does not carry: refused with a note", "Golgoth n'a pas « Potion de soins » dans son sac" in heard, heard[:300])
        await say(t, "Lysa", "Je donne une dague à Golgoth.", "[MJ] Tiens.\n" + ST({"retire": {"Lysa": ["Dague"]}, "donne": {"Golgoth": ["Dague"]}}))
        check("a thing handed over: out of one bag, into the other", bag(folder, "lysa").get("Dague") == 1 and bag(folder, "golgoth").get("Dague") == 1)
        await say(t, "Lysa", "Je vends trois dagues.", "[MJ] Non.\n" + ST({"retire": {"Lysa": [{"nom": "Dague", "qte": 3}]}}))
        heard = await say(t, "Lysa", "?", "[MJ] Bon.")
        check("more of a thing than carried: refused", bag(folder, "lysa").get("Dague") == 1 and "en 3 exemplaires (il en a 1)" in heard, heard[:300])
        await say(t, "Golgoth", "Corde.", "[MJ] Elle s'use.\n" + ST({"retire": {"Golgoth": ["corde"]}}))
        check("a name that starts the bag's one finds it (« corde » → « Corde de chanvre »)", "Corde de chanvre" not in bag(folder, "golgoth"), str(bag(folder, "golgoth")))
        # ---- a potion drunk from the bag's button: out of the bag by the table, its healing roll healed by the table (live bench, 16 Dec)
        await say(t, None, "(suite)", "[MJ] Une potion, et une chute.\n" + ST({"donne": {"Golgoth": [{"nom": "Potion de soins", "qte": 2}]}, "degats": {"Golgoth": 10}}))
        heard = await say(t, "Golgoth", "Je bois Potion de soins (action bonus).", "[MJ] Glou.\n[JET] {\"qui\": \"Golgoth\", \"jet\": \"Soins, Potion de soins\", \"de\": \"2d4+2\"}\n"
                          + ST({"retire": {"Golgoth": ["Potion de soins"]}}))
        check("« Je bois … »: one potion out of the bag, not two (the GM's « retire » in the same reply is the same potion)", bag(folder, "golgoth").get("Potion de soins") == 1,
              str(bag(folder, "golgoth")))
        check("…the GM is told the table took it out", "la table l'a retiré de son sac (il lui en reste 1)" in heard, heard[:400])
        pv = t.state["pv"]["Golgoth"]["pv"]
        heard = await say(t, "Golgoth", "Soins, Potion de soins : les dés font 5, +2, total 7.", "[MJ] Ça va mieux.\n" + ST({"soins": {"Golgoth": 7}}),
                          {"qui": "Golgoth", "jet": "Soins, Potion de soins", "de": "2d4+2", "resultat": 5, "bonus": 2, "total": 7})
        check("…its healing roll healed by the table, once (the GM's « soins » of the same 7 is not added)", t.state["pv"]["Golgoth"]["pv"] == pv + 7, f"{pv} -> {t.state['pv']['Golgoth']}")
        check("…the GM told", "la table a rendu 7 points de vie à Golgoth" in heard, heard[:400])
        heard = await say(t, "Lysa", "Je bois une potion de soins.", "[MJ] Tu n'en as pas.")
        check("a potion not carried: nothing drunk, the GM told", "Lysa n'a pas « une potion de soins » dans son sac" in heard, heard[:300])
        await say(t, "Golgoth", "Je fais boire Potion de soins à Lysa (action bonus).", "[MJ] Tiens.")
        check("« Je fais boire … à Lysa »: out of the giver's bag", "Potion de soins" not in bag(folder, "golgoth"), str(bag(folder, "golgoth")))
        await say(t, None, "(suite)", "[MJ] Lysa est blessée.\n" + ST({"degats": {"Lysa": 9}}))
        pv = t.state["pv"]["Lysa"]["pv"]
        t.state["jets"] = [{"qui": "Golgoth", "jet": "Soins, Potion de soins", "de": "2d4+2", "t": t.turn_no}]
        await say(t, "Golgoth", "Soins : 6", "[MJ] Elle respire.", {"qui": "Golgoth", "jet": "Soins, Potion de soins", "de": "2d4+2", "resultat": 4, "bonus": 2, "total": 6})
        check("…its healing goes to the one who drank it", t.state["pv"]["Lysa"]["pv"] == pv + 6, str(t.state["pv"]["Lysa"]))
        # ---- "butin" as before, now checked
        await say(t, "Golgoth", "Une gemme.", "[MJ] Brillante.\n" + ST({"butin": {"Golgoth": [{"nom": "Gemme bleue", "qte": 1, "detail": "Vaut 10 po."}]}}))
        check("« butin » still writes the bag", bag(folder, "golgoth").get("Gemme bleue") == 1)
        await say(t, "Golgoth", "Une autre.", "[MJ] Non.\n" + ST({"butin": {"Golgoth": [{"nom": "Gemme rouge", "qte": -1}]}}))
        heard = await say(t, "Golgoth", "?", "[MJ] Bon.")
        check("…a negative « butin » for a thing not carried is refused", "Golgoth n'a pas « Gemme rouge »" in heard, heard[:300])
        # ---- the absolute purse of before
        await say(t, "Golgoth", "Combien ?", "[MJ] Tu as 99 pièces.\n" + ST({"argent": {"Golgoth": {"po": 99, "pa": 0, "pc": 0}}}))
        heard = await say(t, "Golgoth", "?", "[MJ] Bon.")
        check("an absolute « argent » that changes the purse is refused, the GM told how", t.state["argent"]["Golgoth"]["po"] == 5 and "la table tient sa bourse" in heard and '"or"' in heard, heard[:300])
        now = dict(t.state["argent"]["Golgoth"])
        heard = await say(t, "Golgoth", "Ok.", "[MJ] Bon.\n" + ST({"argent": {"Golgoth": now}}))
        heard = await say(t, "Golgoth", "?", "[MJ] Bon.")
        check("…an echo of the table's purse passes silently", "la table tient sa bourse" not in heard)
        await say(t, None, "(suite)", "[MJ] Un don du roi.\n" + ST({"argent": {"Golgoth": {"po": 100, "pa": 0, "pc": 0, "force": True}}}))
        check("…\"force\": true overrides, logged", t.state["argent"]["Golgoth"]["po"] == 100 and sheet(folder, "golgoth")["po"] == 100
              and any(j["verbe"] == "passer_outre" and j.get("sur") == "argent" for j in journal(t)))
        check("the purse survives the game: on the sheet", sheet(folder, "lysa")["po"] == 14 and sheet(folder, "lysa")["pa"] == 5)
        await t.reset()

    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        t, sc = await table(folder, [GOLGOTH], code={"objets": False})
        await say(t, None, "(suite)", "[MJ] Tu as 99 pièces.\n" + ST({"argent": {"Golgoth": {"po": 99, "pa": 0, "pc": 0}}}))
        check("unticked: the GM's absolute purse, as before", sheet(folder, "golgoth")["po"] == 99)
        check("unticked: the old instructions", '"argent": {"Nom"' in t.system_prompt("essai-la-cave-du-fanal") and '"donne"' not in t.system_prompt("essai-la-cave-du-fanal"))
        await t.reset()

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
