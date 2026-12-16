"""No server needed: the rules the table keeps itself (server/rules.py), so the GM never has to: Concentration (a second spell ends
the first, damage asks the Constitution save at the right DC, 0 hit points or an incapacitating condition end it) and death saving
throws (asked at the start of the turn, counted, a 1 is two failures, a 20 gives 1 hit point, three of a kind decide, damage at 0
is a failure, healing resets). Then a whole turn through the table with a written GM."""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ.setdefault("DND_CODE_MJ", "off")          # the GM writes the combat state here (the setting's fallback); the code holding it: bench/code_etat_test.py (DND-8dp)
os.environ["DND_LIGHTS"] = "off"
from server import engines, rules
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


spells = json.loads((ROOT / "web" / "spells.json").read_text(encoding="utf-8"))["sorts"]
known = rules.concentration_spells(spells, [{"sorts_connus": [{"nom": "Brume maison", "detail": "niveau 1, concentration 1 minute"}]}])
check("the spells that need Concentration are known, a sheet's own spell too; a spell without it is not",
      all(rules.fold(n) in known for n in ("Immobilisation de personne", "Bénédiction", "Maléfice", "Brume maison")) and rules.fold("Mains brûlantes") not in known, str(len(known)))

st = {"pv": {"Isaure": {"pv": 20, "max": 20}}, "etats": {"Isaure": ["Empoisonné"]}, "jets": []}
said = rules.on_cast(st, "Isaure", "Isaure lance Immobilisation de personne.", None, known)
check("a concentration spell cast: marked on the token, other conditions kept", st["etats"]["Isaure"] == ["Empoisonné", "Concentration (Immobilisation de personne)"] and "se concentre sur Immobilisation de personne" in said[0], str(st["etats"]))
said = rules.on_cast(st, "Isaure", "Je lance Maléfice sur Gobelin : le d20 fait 12.", {"jet": "Je lance Maléfice sur Gobelin"}, known)
check("a second one ends the first, and the GM is told the first effect stops", st["etats"]["Isaure"] == ["Empoisonné", "Concentration (Maléfice)"] and "sa concentration sur Immobilisation de personne prend fin" in said[0], said)
check("a spell without concentration changes nothing", rules.on_cast(st, "Isaure", "Isaure lance Mains brûlantes.", None, known) == [] and st["etats"]["Isaure"][-1] == "Concentration (Maléfice)")
check("casting the same spell again is not a new concentration", rules.on_cast(st, "Isaure", "Isaure lance Maléfice sur Orque.", None, known) == [])

before = {"pv": {"Isaure": {"pv": 20, "max": 20}}}
st["pv"] = {"Isaure": {"pv": 13, "max": 20}}
said = rules.on_state(st, before, 5)
ask = [a for a in st["jets"] if a.get("regle") == "concentration"]
check("7 damage: a Constitution save DC 10 is asked of the screen", len(ask) == 1 and ask[0]["dd"] == 10 and ask[0]["jet"].startswith("Sauvegarde de Constitution") and "DD 10" in said[0], str(ask))
before = {"pv": {"Isaure": {"pv": 13, "max": 20, "temp": 5}}}
st["pv"] = {"Isaure": {"pv": 1, "max": 20, "temp": 0}}
rules.on_state(st, before, 6, {"Isaure"})
ask = [a for a in st["jets"] if a.get("regle") == "concentration"]
check("17 damage through temporary hit points: DC 8 is raised to... half of 17 rounded down is 8, so DC 10; War Caster gives advantage; one request only",
      len(ask) == 1 and ask[0]["dd"] == 10 and ask[0].get("avantage") == "avantage", str(ask))
st["pv"] = {"Isaure": {"pv": 50, "max": 90}}
rules.on_state(st, {"pv": {"Isaure": {"pv": 90, "max": 90}}}, 7)
check("40 damage: DC 20", [a["dd"] for a in st["jets"] if a.get("regle") == "concentration"] == [20])
said = rules.on_roll(st, "Isaure", {"qui": "Isaure", "jet": "Sauvegarde de Constitution pour garder la concentration (DD 20)", "resultat": 15, "bonus": 2, "total": 17})
check("the save failed (17 against 20): concentration ends, the GM is told the effect stops, the request is gone",
      rules.concentrating(st, "Isaure") is None and "prend fin" in said[0] and not [a for a in st["jets"] if a.get("regle") == "concentration"] and st["etats"]["Isaure"] == ["Empoisonné"], said)
rules.on_cast(st, "Isaure", "Isaure lance Bénédiction.", None, known)
rules.on_state(st, {"pv": {"Isaure": {"pv": 50, "max": 90}}} | {"pv": {"Isaure": {"pv": 52, "max": 90}}}, 8)
st["pv"] = {"Isaure": {"pv": 48, "max": 90}}
rules.on_state(st, {"pv": {"Isaure": {"pv": 52, "max": 90}}}, 8)
said = rules.on_roll(st, "Isaure", {"qui": "Isaure", "jet": "Sauvegarde de Constitution pour garder la concentration (DD 10)", "resultat": 9, "bonus": 3, "total": 12})
check("the save made (12 against 10): concentration holds", rules.concentrating(st, "Isaure") == "Bénédiction" and "tient" in said[0], said)
st["etats"]["Isaure"] = st["etats"]["Isaure"] + ["Étourdi"]
said = rules.on_state(st, {"pv": dict(st["pv"])}, 9)
check("stunned (incapacitated): concentration ends", rules.concentrating(st, "Isaure") is None and "étourdi" in said[0], said)
rules.on_cast(st, "Isaure", "Isaure lance Bénédiction.", None, known)
st["etats"]["Isaure"] = ["Concentration (Bénédiction)"]
st["pv"] = {"Isaure": {"pv": 0, "max": 90}}
said = rules.on_state(st, {"pv": {"Isaure": {"pv": 48, "max": 90}}}, 10)
check("dropped to 0 hit points: concentration ends, no save is asked, the death count starts",
      rules.concentrating(st, "Isaure") is None and not [a for a in st["jets"] if a.get("regle") == "concentration"] and st["mort"]["Isaure"] == {"succes": 0, "echecs": 0}, said)

st2 = {"jets": [{"qui": "Isaure", "jet": "Sauvegarde de Constitution pour garder la concentration (DD 12)", "regle": "concentration", "dd": 12}]}
check("the GM asking the same Concentration save is not asked twice; another roll is",
      rules.asked_by_table(st2, {"qui": "Isaure", "jet": "Sauvegarde de Constitution (concentration)"}) and not rules.asked_by_table(st2, {"qui": "Isaure", "jet": "Sauvegarde de Dextérité"})
      and not rules.asked_by_table(st2, {"qui": "Eudes", "jet": "Sauvegarde de Constitution (concentration)"}))

# ---- death saving throws ----
st["combat"] = {"ordre": ["Gobelin", "Isaure"], "tour": "Isaure"}
said = rules.on_state(st, {"pv": dict(st["pv"]), "combat": {"ordre": ["Gobelin", "Isaure"], "tour": "Gobelin"}}, 11)
ask = [a for a in st["jets"] if a.get("regle") == "mort"]
check("her turn starts at 0 hit points: the screen asks her death saving throw, a plain d20", len(ask) == 1 and ask[0]["jet"] == "Jet contre la mort" and ask[0]["de"] == "d20" and "jet contre la mort" in said[-1], str(ask))
check("the same turn sent again does not ask twice", rules.on_state(st, {"pv": dict(st["pv"]), "combat": dict(st["combat"])}, 11) == [] and len([a for a in st["jets"] if a.get("regle") == "mort"]) == 1)
roll = lambda d: rules.on_roll(st, "Isaure", {"qui": "Isaure", "jet": "Jet contre la mort", "resultat": d, "bonus": 0, "total": d})
said = roll(12)
check("12: one success, the request is gone", st["mort"]["Isaure"] == {"succes": 1, "echecs": 0} and not [a for a in st["jets"] if a.get("regle") == "mort"] and "une réussite" in said[0], said)
said = roll(1)
check("a natural 1: two failures", st["mort"]["Isaure"] == {"succes": 1, "echecs": 2}, said)
st["pv"] = {"Isaure": {"pv": 0, "max": 90}}
said = rules.on_state(st, {"pv": {"Isaure": {"pv": 0, "max": 90, "temp": 3}}}, 12)
check("damage while at 0: the third failure, she dies", st["mort"]["Isaure"].get("mort") and "meurt" in said[0], said)
check("a dead character rolls no more", roll(15) == [])

st = {"pv": {"Jorund": {"pv": 0, "max": 28}}, "etats": {"Jorund": ["Inconscient"]}, "jets": [], "mort": {"Jorund": {"succes": 1, "echecs": 1}}}
said = rules.on_roll(st, "Jorund", {"qui": "Jorund", "jet": "Jet contre la mort", "resultat": 20, "bonus": 0, "total": 20})
check("a natural 20: 1 hit point back, conscious again, the count cleared", st["pv"]["Jorund"]["pv"] == 1 and "Jorund" not in st["mort"] and "Jorund" not in st["etats"], said)
st = {"pv": {"Jorund": {"pv": 0, "max": 28}}, "jets": [], "mort": {"Jorund": {"succes": 2, "echecs": 2}}}
said = rules.on_roll(st, "Jorund", {"qui": "Jorund", "jet": "Jet contre la mort", "resultat": 10, "bonus": 0, "total": 10})
check("10 is a success: the third, stable, both counts reset", st["mort"]["Jorund"] == {"succes": 0, "echecs": 0, "stable": True} and "stable" in said[0], said)
st["combat"] = {"tour": "Jorund"}
check("a stable character is not asked at the start of its turn", rules.on_state(st, {"pv": dict(st["pv"]), "combat": {"tour": "Gobelin"}}, 3) == [] and not st["jets"])
st["pv"] = {"Jorund": {"pv": 0, "max": 28}}
said = rules.on_state(st, {"pv": {"Jorund": {"pv": 0, "max": 28, "temp": 4}}}, 4)
check("damage on a stable character: no longer stable, one failure", st["mort"]["Jorund"] == {"succes": 0, "echecs": 1}, said)
st["pv"] = {"Jorund": {"pv": 6, "max": 28}}
said = rules.on_state(st, {"pv": {"Jorund": {"pv": 0, "max": 28}}}, 5)
check("healed: the counts are reset", "Jorund" not in st["mort"] and "remis à zéro" in said[0], said)
st = {"pv": {"Eudes": {"pv": 0, "max": 19}}, "jets": [], "mort": {"Eudes": {"succes": 0, "echecs": 0}}}
st["pv"] = {"Eudes": {"pv": 0, "max": 19}}
said = rules.on_state(st, {"pv": {"Eudes": {"pv": 0, "max": 19, "temp": 19}}}, 6)
check("at 0, damage as large as the maximum: dead at once", st["mort"]["Eudes"].get("mort"), said)


async def game():
    """A whole turn through the table, with a written GM: the cast, the damage, the save asked, the verdict told to the GM."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "characters").mkdir()
        (folder / "characters" / "isaure.json").write_text(json.dumps({"id": "isaure", "nom": "Isaure", "niveau": 3, "pv_max": 20,
            "sorts_connus": [{"nom": "Nuée de dagues", "niveau": 2, "detail": "niveau 2, action, concentration 1 minute"}]}), encoding="utf-8")
        engines.Script.lines, engines.Script.heard = [
            '[MJ] La cave.\n[CARTE] {"lieu": "taverne"}\n[ETAT] {"scene": "La cave", "pv": {"Isaure": {"pv": 20, "max": 20}}}',
            '[MJ] Les dagues tournoient. Le gobelin vous frappe.\n[ETAT] {"pv": {"Isaure": {"pv": 11, "max": 20}}}',
            "[MJ] Bien.", "[MJ] Bien encore."], []
        t = Table(folder=folder)
        await t.start("essai-la-cave-du-fanal")
        await t.play("Isaure lance Nuée de dagues.", "Isaure")
        asked = [a for a in t.state.get("jets") or [] if a.get("regle") == "concentration"]
        check("in a real turn: the spell is marked, the GM's damage asks the save", t.state["etats"].get("Isaure") == ["Concentration (Nuée de dagues)"] and len(asked) == 1 and asked[0]["dd"] == 10, str(t.state.get("etats")) + str(asked))
        await t.play("Sauvegarde de Constitution pour garder la concentration (DD 10) : le d20 fait 4, +1, total 5.", "Isaure",
                     {"qui": "Isaure", "jet": "Sauvegarde de Constitution pour garder la concentration (DD 10)", "de": "d20", "resultat": 4, "bonus": 1, "total": 5})
        last = engines.Script.heard[-1]
        check("the roll answers: concentration ends on the token, the request is gone, the GM is told in that very message",
              not t.state["etats"].get("Isaure") and not t.state.get("jets") and "(règles tenues par la table" in last and "sa concentration sur Nuée de dagues prend fin" in last
              and "se concentre sur Nuée de dagues" in engines.Script.heard[-2], last[-600:])
        await t.reset()


os.environ["DND_ENGINE"] = "script"
asyncio.run(game())
bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
