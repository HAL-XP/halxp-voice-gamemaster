"""Pathfinder 2e, step 2 of docs/plan_pathfinder.md: the rules the table keeps (server/pf2/rules.py), the fight budget
(server/pf2/balance.py), the bestiary blocks (server/pf2/bestiary.py) and the GM prompt laid over D&D's (server/pf2/prompt.py).
Numbers from the Remaster books' text (Player Core pp. 11, 401-402, 410-413, 439, 443-447; GM Core pp. 42, 56, 75-76).
Usage: python bench/pf2_rules_test.py"""
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.pf2 import balance, bestiary, prompt, rules as R  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


# ---- degrees of success, proficiency, multiple attack penalty ----
check("degrees: DC met, beaten by 10, missed by 10", [R.degree(t, 15) for t in (15, 25, 14, 5)] == ["reussite", "reussite_critique", "echec", "echec_critique"])
check("a natural 20 is one degree better, a 1 one degree worse", R.degree(14, 15, 20) == "reussite" and R.degree(25, 15, 1) == "reussite" and R.degree(15, 15, 1) == "echec")
check("a natural 20 against a very high DC can still fail", R.degree(24, 35, 20) == "echec")
check("proficiency: untrained 0, trained level+2, legendary level+8", (R.proficiency(5, 0), R.proficiency(5, "qualifié"), R.proficiency(5, 4), R.proficiency(3, "expert")) == (0, 7, 13, 7))
check("multiple attack penalty: 0, -5, -10; agile 0, -4, -8", [R.attack_penalty(i) for i in range(4)] == [0, -5, -10, -10] and [R.attack_penalty(i, True) for i in range(3)] == [0, -4, -8])

# ---- actions at the start of a turn ----
def acts(conds):
    s = {"etats": {"A": conds}}
    n, _ = R.actions_at_turn_start(s, "A")
    return n, s["etats"].get("A", [])

check("3 actions; slowed 1: 2; quickened: 4", acts([])[0] == 3 and acts(["ralenti 1"])[0] == 2 and acts(["accéléré"])[0] == 4)
check("stunned 4: no action, stunned 1 left", acts(["étourdi 4"]) == (0, ["étourdi 1"]))
check("stunned 1 and slowed 2: one action (stunned overrides, its loss counts toward slowed)", acts(["étourdi 1", "ralenti 2"])[0] == 1)

# ---- knocked out, dying, recovery, wounded, doomed ----
def fight(turn="Gobelin", pv=10, conds=None):
    return {"pv": {"Kyra": {"pv": pv, "max": 20}}, "etats": {"Kyra": conds or []}, "jets": [], "pf2": {"pj": ["Kyra"]},
            "combat": {"round": 1, "tour": turn, "initiative": [{"nom": "Kyra", "init": 18, "pj": True}, {"nom": "Ulf", "init": 15, "pj": True}, {"nom": "Gobelin", "init": 9}]}}

s = fight(); before = copy.deepcopy(s); s["pv"]["Kyra"]["pv"] = 0
lines = R.on_state(s, before, 3)
order = [e["nom"] for e in s["combat"]["initiative"]]
check("0 HP: dying 1, unconscious, moved to just before the goblin's turn", R.condition(s, "Kyra", "mourant") == 1 and any(c == "inconscient" for c in s["etats"]["Kyra"])
      and order == ["Ulf", "Kyra", "Gobelin"], f"{s['etats']} {order} {lines}")
s = fight(conds=["blessé 1"]); before = copy.deepcopy(s); s["pv"]["Kyra"]["pv"] = 0; s["pf2"]["critique"] = ["Kyra"]
R.on_state(s, before, 3)
check("0 HP from a critical hit while wounded 1: dying 3", R.condition(s, "Kyra", "mourant") == 3 and "critique" not in s["pf2"])
s = fight(pv=0, conds=["mourant 1", "inconscient"]); before = copy.deepcopy(s); s["pf2"]["touche"] = ["Kyra"]
R.on_state(s, before, 4)
check("hit while dying: dying +1", R.condition(s, "Kyra", "mourant") == 2)

s = fight(turn="Gobelin", pv=0, conds=["mourant 1", "inconscient"]); before = copy.deepcopy(s); s["combat"]["tour"] = "Kyra"
lines = R.on_state(s, before, 5)
ask = next((a for a in s["jets"] if a.get("regle") == "recuperation"), None)
check("its turn starts: the table asks the recovery check, flat DC 11", ask and ask["dd"] == 11 and ask["qui"] == "Kyra", str(s["jets"]))
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": ask["jet"], "resultat": 20, "total": 20})
check("a natural 20 on DC 11: critical success, dying 1 - 2: no longer dying, wounded 1, still unconscious at 0",
      R.condition(s, "Kyra", "mourant") == 0 and R.condition(s, "Kyra", "blesse") == 1 and not s["jets"], " / ".join(lines))

s = fight(turn="Kyra", pv=0, conds=["mourant 2", "inconscient", "condamné 1"]); s["jets"] = [{"qui": "Kyra", "jet": "Test de récupération (test nu DD 12)", "de": "d20", "regle": "recuperation", "dd": 12}]
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Test de récupération (test nu DD 12)", "resultat": 5, "total": 5})
check("a failed recovery at dying 2 with doomed 1: dying 3 = death", any(c == "mort" for c in s["etats"]["Kyra"]) and "meurt" in " ".join(lines), " / ".join(lines))

s = fight(turn="Ulf", pv=0, conds=["mourant 1", "inconscient"]); before = copy.deepcopy(s); s["pv"]["Kyra"]["pv"] = 6
lines = R.on_state(s, before, 6)
check("healed above 0: awake, no longer dying, wounded 1", R.condition(s, "Kyra", "mourant") == 0 and R.condition(s, "Kyra", "blesse") == 1
      and not any(c == "inconscient" for c in s["etats"]["Kyra"]), str(s["etats"]))

s = fight(turn="Kyra", conds=["effrayé 2"]); before = copy.deepcopy(s); s["combat"]["tour"] = "Ulf"
R.on_state(s, before, 7)
check("frightened 2 becomes frightened 1 at the end of its turn", R.condition(s, "Kyra", "effraye") == 1)

s = fight(turn="Kyra", pv=0, conds=["mourant 3", "inconscient"]); s["pf2"]["heroisme"] = {"Kyra": 2}
line = R.spend_heroes_to_live(s, "Kyra")
check("all hero points: stable at 0, no longer dying, points spent", R.condition(s, "Kyra", "mourant") == 0 and R.heroes(s, "Kyra") == 0 and line)

# ---- multiple attack penalty counted for a player's attacks ----
s = fight(turn="Kyra"); s["pf2"]["attaques"] = {}
R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée longue", "resultat": 12, "total": 19})
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée longue", "resultat": 14, "total": 21})
check("the second Strike of a turn: -5, total corrected", any("-5" in l and "16" in l for l in lines), " / ".join(lines))
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Dague", "resultat": 14, "total": 20, "agile": True})
check("the third with an agile weapon: -8", any("-8" in l for l in lines), " / ".join(lines))

# ---- rest ----
s = {"pv": {"Kyra": {"pv": 3, "max": 30}}, "etats": {"Kyra": ["fatigué", "condamné 2", "drainé 1"]}}
R.rest(s, "long", ["Kyra"], [{"nom": "Kyra", "niveau": 3, "modificateurs": {"CON": 2}}])
check("8 hours: +6 HP (CON 2 x level 3), fatigue gone, doomed 1, drained gone", s["pv"]["Kyra"]["pv"] == 9 and s["etats"]["Kyra"] == ["condamné 1"], str(s))
check("no short rest in Pathfinder", R.rest(s, "court", ["Kyra"], [{"nom": "Kyra"}]) == [])

# ---- the fight budget ----
four = [{"niveau": 3}] * 4
check("budget for four: 40/60/80/120/160", list(balance.budget(four).values()) == [40, 60, 80, 120, 160])
check("budget for five: +10/20/20/30/40", list(balance.budget(four + [{"niveau": 3}]).values()) == [50, 80, 100, 150, 200])
check("creature XP by level against the party's", [balance.xp(l, 3) for l in (-1, 0, 1, 2, 3, 4, 5, 6, 7, 8)] == [10, 15, 20, 30, 40, 60, 80, 120, 160, None])
line = balance.line(four, [("Gobelin un", "Guerrier gobelin", 1), ("Gobelin deux", "Guerrier gobelin", 1), ("Chef", "Commandant orc", 3)])
check("two level-1 goblins and a level-3 chief against level 3: 80 XP, moderate", "= 80 PX" in line and "modérée" in line, line)

# ---- the bestiary and the prompt ----
b = bestiary.Bestiary(ROOT / "data" / "pf2" / "creatures.json")
g = b.find("Guerrier gobelin") or {}
block = bestiary.Bestiary.sheet(g) if g else ""
check("the bestiary finds a creature by its French or English name", g and b.find("Goblin Warrior") is g)
check("its block: level, AC 16, HP 6, the strike in French", "créature -1" in block and "CA 16" in block and "PV 6" in block and "tranche-chien" in block, block[:200])
wolf = bestiary.Bestiary.sheet(b.find("Wolf"))
check("a Strike with Knockdown brings the rule of Knockdown into the block", "Renversement (1 action" in wolf and "Saisir (1 action" not in wolf)
base = (ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8")
merged = prompt.merge(base, (ROOT / "prompts" / "gm_system_pf2.md").read_text(encoding="utf-8"))
check("the GM prompt: Pathfinder's role, dice and combat; D&D's map and style kept", "Pathfinder, deuxième édition" in merged and "Trois actions et une réaction" in merged
      and "# LA CARTE" in merged and "# STYLE À L'ORAL" in merged and "Donjons & Dragons" not in merged)
check("no D&D-only rule left in it", not any(w in merged for w in ("attaque d'opportunité", "Les actions de base ont un bouton", "Repos et agonie", "Concentration (pour qui")))
check("the D&D prompt itself is untouched", "Donjons & Dragons" in base and "attaque d'opportunité" in base)

print("RESULT", "PASS" if all(results.values()) else "FAIL")
sys.exit(0 if all(results.values()) else 1)
