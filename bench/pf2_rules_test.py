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

# ---- conditions with a value (DND-1w1w; Player Core pp. 442-447) ----
check("frightened 2 and sickened 1: the worst status penalty only, -2", R.penalties(["effrayé 2", "malade 1"], "test", "FOR")[0] == -2)
check("clumsy 1 on AC and off-guard: -1 status and -2 circumstance add up", R.penalties(["maladroit 1", "pris au dépourvu"], "ca", "DEX")[0] == -3)
check("enfeebled 2 on Athletics, not on a Wisdom check", R.penalties(["affaibli 2"], "test", "FOR")[0] == -2 and R.penalties(["affaibli 2"], "test", "SAG")[0] == 0)
check("stupefied 1 on a spell attack; drained 1 on Fortitude; fatigued on saves", R.penalties(["stupéfié 1"], "attaque", "INT_SAG_CHA")[0] == -1
      and R.penalties(["drainé 1"], "sauvegarde", "CON")[0] == -1 and R.penalties(["fatigué"], "sauvegarde", "SAG")[0] == -1)
check("prone: -2 to attack rolls; unconscious: -4 AC and off-guard -2", R.penalties(["à terre"], "attaque", "FOR")[0] == -2 and R.penalties(["inconscient"], "ca", "DEX")[0] == -6)
check("frightened is not on damage; enfeebled is on Strength damage", R.penalties(["effrayé 3"], "degats", "FOR")[0] == 0 and R.penalties(["affaibli 1"], "degats", "FOR")[0] == -1)
check("an English table's names count too", R.penalties(["Frightened 2"], "test", "DEX")[0] == -2)
s = fight(turn="Ulf", conds=["effrayé 2"])
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Test d'Athlétisme DD 15", "resultat": 10, "total": 16})
check("a roll without the sheet's mark: frightened 2 taken off, 16 becomes 14, failure", any("14" in l and "effrayé 2" in l for l in lines) and any("échec" in l for l in lines), " / ".join(lines))
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Test d'Athlétisme, états -2 DD 15", "resultat": 10, "total": 14})
check("the sheet counted it (« états -2 » in the roll's name): not twice", not any("devient" in l for l in lines), " / ".join(lines))

# ---- a Strike against a creature's AC; maneuvers count toward the penalty; actions ----
R.BEASTS = lambda n: {"nom": "Guerrier gobelin", "ca": 16} if "gobelin" in n.lower() else None
s = fight(turn="Kyra"); s["etats"]["Gobelin"] = ["pris au dépourvu"]; s["pf2"]["actions"] = {"Kyra": 3}
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée longue contre Gobelin", "resultat": 15, "total": 24})
check("a Strike against an off-guard goblin: 24 against AC 14, critical hit, damage doubled", any("CA 14" in l and "réussite critique" in l and "doublés" in l for l in lines), " / ".join(lines))
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Test d'Athlétisme (Croc-en-jambe)", "resultat": 12, "total": 18})
check("a Trip after a Strike: the multiple attack penalty -5", any("-5" in l and "13" in l for l in lines), " / ".join(lines))
R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée longue, pénalité -10", "resultat": 12, "total": 8})
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée longue, pénalité -10", "resultat": 12, "total": 8})
check("a 4th attack with 3 actions: the table says it does not count", any("que 3 actions" in l for l in lines), " / ".join(lines))
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée longue contre Gobelin, pénalité -10", "resultat": 1, "total": 14})
check("a natural 1 that meets the AC: one degree worse, a miss", any("1 naturel" in l and "raté" in l for l in lines), " / ".join(lines))

# ---- Hero Points ----
s = fight(turn="Kyra"); s["pf2"]["heroisme"] = {"Kyra": 1}; s["pf2"]["attaques"] = {"Kyra": 1}
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée longue, pénalité -5, relance (point d'héroïsme)", "resultat": 17, "total": 22})
check("a reroll with a Hero Point: 1 spent, the attack not counted twice", R.heroes(s, "Kyra") == 0 and s["pf2"]["attaques"]["Kyra"] == 1, " / ".join(lines))
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Test de Discrétion, relance (point d'héroïsme)", "resultat": 17, "total": 22})
check("no Hero Point left: the reroll does not count", any("ne compte pas" in l for l in lines))
s = fight(); before = copy.deepcopy(s); s["pf2"]["heroisme"] = {"Kyra": 5}
R.on_state(s, before, 1)
check("Hero Points: 3 at most", R.heroes(s, "Kyra") == 3)
s = fight(turn="Gobelin", pv=0, conds=["mourant 2", "inconscient"]); s["pf2"]["heroisme"] = {"Kyra": 2}
lines = R.on_cast(s, "Kyra", "Kyra dépense tous ses points d'héroïsme pour éviter la mort.", None, {})
check("the screen's button « dépense tous ses points d'héroïsme »: stable at 0, no longer dying", R.condition(s, "Kyra", "mourant") == 0 and R.heroes(s, "Kyra") == 0, " / ".join(lines))

# ---- spells: slots, heightening, the divine font, Focus Points ----
cleric = {"nom": "Kyra", "niveau": 3, "emplacements": {"1": 3, "2": 2}, "pf2": {"focalisation_max": 1, "source_divine": {"sort": "Soins", "rang": 2, "n": 4}},
          "sorts_connus": [{"nom": "Soins", "niveau": 1}, {"nom": "Bénédiction", "niveau": 1}, {"nom": "Lumière", "niveau": 0}, {"nom": "Rayon de feu", "niveau": 1, "focalise": True}]}
R.SHEETS = lambda n: cleric if n == "Kyra" else None
s = fight(turn="Kyra")
lines = R.on_cast(s, "Kyra", "Kyra lance Bénédiction au rang 2.", None, {})
check("a spell heightened to rank 2: a rank-2 slot spent", s["emplacements"]["Kyra"] == {"1": 3, "2": 1}, " / ".join(lines))
lines = R.on_cast(s, "Kyra", "Kyra lance Soins au rang 2 sur Ulf.", None, {})
check("heal with a divine font: the font's spell first, no slot", s["emplacements"]["Kyra"] == {"1": 3, "2": 1} and s["pf2"]["source"]["Kyra"] == 1, " / ".join(lines))
R.on_cast(s, "Kyra", "Kyra lance Lumière.", None, {})
check("a cantrip spends nothing", s["emplacements"]["Kyra"] == {"1": 3, "2": 1})
lines = R.on_cast(s, "Kyra", "Kyra lance Rayon de feu, sort focalisé sur Gobelin.", None, {})
check("a focus spell: the Focus Point spent", s["pf2"]["focalisation"]["Kyra"] == 0, " / ".join(lines))
lines = R.on_cast(s, "Kyra", "Kyra lance Rayon de feu, sort focalisé sur Gobelin.", None, {})
check("no Focus Point left: the spell does not go off", any("ne part pas" in l for l in lines), " / ".join(lines))
R.on_cast(s, "Kyra", "Kyra lance Bénédiction au rang 2.", None, {})
lines = R.on_cast(s, "Kyra", "Kyra lance Bénédiction au rang 2.", None, {})
check("no rank-2 slot left: the spell does not go off", any("ne part pas" in l for l in lines), " / ".join(lines))
R.rest(s, "long", ["Kyra"], [cleric])
check("a night's rest: slots, Focus Points and the font back", "Kyra" not in (s.get("emplacements") or {}) and "Kyra" not in s["pf2"].get("focalisation", {}) and "Kyra" not in s["pf2"].get("source", {}))
cleric["pf2"]["ameliore"] = {"volonte": ["reussite"]}
s = fight(turn="Gobelin")
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Sauvegarde de Volonté DD 18", "resultat": 12, "total": 19})
check("Resolute Faith: a Will success becomes a critical success", any("réussite critique" in l for l in lines), " / ".join(lines))
R.SHEETS = R.BEASTS = None

# ---- the ranger: Hunt Prey and its hunter's edge (Player Core p. 154, DND-hep8) ----
check("flurry against the prey: -3/-6, agile -2/-4; Masterful Hunter with a master weapon -2/-4, agile -1/-2",
      [R.flurry_penalty(i) for i in range(3)] == [0, -3, -6] and [R.flurry_penalty(i, True) for i in range(3)] == [0, -2, -4]
      and [R.flurry_penalty(i, False, True) for i in (1, 2)] == [-2, -4] and [R.flurry_penalty(i, True, True) for i in (1, 2)] == [-1, -2])
check("precision: the first hit 1d8, 2d8 at 11th, 3d8 at 19th; no second-hit dice without Masterful Hunter",
      (R.precision_die(1, 1, False), R.precision_die(11, 1, False), R.precision_die(19, 1, False), R.precision_die(10, 2, False)) == ("1d8", "2d8", "3d8", None))
check("Masterful Hunter's precision: the second hit 1d8 at 17th; at 19th 2d8, and the third 1d8",
      (R.precision_die(17, 2, True), R.precision_die(19, 2, True), R.precision_die(19, 3, True), R.precision_die(17, 3, True)) == ("1d8", "2d8", "1d8", None))
ranger = {"nom": "Kyra", "niveau": 3, "pf2": {"classe_id": "ranger", "proie": True, "avantage": "deluge", "rangs_armes": {"martial": 1}, "competences": {"Discrétion": 2}},
          "attaques": [{"nom": "Épée courte", "bonus": "+7"}]}
R.SHEETS = lambda n: ranger if n == "Kyra" else None
R.BEASTS = lambda n: {"nom": n, "ca": 15} if "loup" in n.lower() else None
s = fight(turn="Kyra")
lines = R.on_cast(s, "Kyra", "Kyra chasse sa proie : Loup un.", None, {})
check("Hunt Prey: the table keeps the prey, and says the edge", R.prey(s, "Kyra") == "Loup un" and any("Déluge" in l for l in lines), " / ".join(lines))
R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée courte contre Loup un", "resultat": 10, "total": 17})
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée courte contre Loup un", "resultat": 10, "total": 17})
check("flurry: the second Strike on the prey at -3, not -5 (17 becomes 14)", any("-3" in l and "Déluge" in l and "14" in l for l in lines), " / ".join(lines))
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée courte contre Loup deux", "resultat": 10, "total": 17})
check("…a Strike on another creature: the usual -10 for the third", any("-10" in l and "7" in l for l in lines), " / ".join(lines))
lines = R.on_cast(s, "Kyra", "Kyra chasse sa proie : Loup deux.", None, {})
check("one prey at a time: a new Hunt Prey replaces the old", R.prey(s, "Kyra") == "Loup deux" and any("au lieu de Loup un" in l for l in lines), " / ".join(lines))
ranger["pf2"]["avantage"] = "precision"
s = fight(turn="Kyra"); s["pf2"]["proie"] = {"Kyra": "Loup un"}
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée courte contre Loup un", "resultat": 12, "total": 19})
check("precision: the first hit on the prey this round asks 1d8 precision damage more", s["pf2"]["precision_due"] == {"Kyra": "1d8"} and any("1d8 dégâts de précision" in l for l in lines), " / ".join(lines))
R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Dégâts, Épée courte contre Loup un", "de": "1d6+1d8", "resultat": 9, "total": 9})
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Frappe, Épée courte contre Loup un, pénalité -5", "resultat": 15, "total": 17})
check("…the damage rolled clears it; a second hit the same round: no more precision (no Masterful Hunter)", not (s["pf2"].get("precision_due") or {}) and not any("précision" in l for l in lines), " / ".join(lines))
ranger["pf2"]["avantage"] = "ruse"
s = fight(turn="Ulf"); s["pf2"]["proie"] = {"Kyra": "Loup un"}
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Test de Discrétion contre Loup un", "resultat": 10, "total": 15})
check("outwit: +2 circumstance to Stealth against the prey", any("Ruse" in l and "+2" in l and "17" in l for l in lines), " / ".join(lines))
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Test d'Athlétisme contre Loup un", "resultat": 10, "total": 15})
check("…not on Athletics", not any("Ruse" in l for l in lines), " / ".join(lines))
ranger["pf2"].update(chasseur_accompli=True, competences={"Discrétion": 3})
lines = R.on_roll(s, "Kyra", {"qui": "Kyra", "jet": "Test de Discrétion contre Loup un", "resultat": 10, "total": 15})
check("Masterful Hunter, master in Stealth: +4 against the prey", any("+4" in l and "19" in l for l in lines), " / ".join(lines))
R.rest(s, "long", ["Kyra"], [ranger])
check("the daily preparations: the prey is lost", R.prey(s, "Kyra") is None)

# ---- the bard's compositions and the focus spells of the new classes (Player Core pp. 97, 181, 298, 370) ----
bard = {"nom": "Kyra", "niveau": 1, "pf2": {"classe_id": "bard", "focalisation_max": 1},
        "sorts_connus": [{"nom": "Hymne de courage", "niveau": 0, "focalise": True, "tour_de_magie": True, "composition": True},
                         {"nom": "Contre-représentation", "niveau": 1, "focalise": True, "composition": True},
                         {"nom": "Hymne de guérison", "niveau": 1, "focalise": True, "composition": True},
                         {"nom": "Ode à l'ouroboros", "niveau": 5, "focalise": True, "composition": True, "niveau_min": 5}]}
R.SHEETS = lambda n: bard if n == "Kyra" else None
s = fight(turn="Kyra")
lines = R.on_cast(s, "Kyra", "Kyra lance Hymne de courage.", None, {})
check("Courageous Anthem: a composition cantrip, no Focus Point spent, active for the table", R.anthem(s) == "Kyra" and "Kyra" not in (s["pf2"].get("focalisation") or {}), " / ".join(lines))
lines = R.on_roll(s, "Ulf", {"qui": "Ulf", "jet": "Frappe, Hache contre Gobelin", "resultat": 10, "total": 15})
check("Courageous Anthem: an ally's attack +1 status (15 becomes 16)", any("Hymne de courage" in l and "16" in l for l in lines), " / ".join(lines))
lines = R.on_roll(s, "Ulf", {"qui": "Ulf", "jet": "Dégâts, Hache", "de": "1d12", "resultat": 7, "total": 9})
check("…and its damage +1", any("Hymne de courage" in l and "10" in l for l in lines), " / ".join(lines))
lines = R.on_roll(s, "Ulf", {"qui": "Ulf", "jet": "Sauvegarde de Volonté contre la peur DD 18", "resultat": 10, "total": 17})
check("…and a save against fear +1 (17 becomes 18, a success)", any("18" in l and "Hymne" in l for l in lines) and any("réussite" in l for l in lines), " / ".join(lines))
lines = R.on_roll(s, "Ulf", {"qui": "Ulf", "jet": "Sauvegarde de Vigueur DD 18", "resultat": 10, "total": 17})
check("…not another save", not any("Hymne" in l for l in lines), " / ".join(lines))
lines = R.on_cast(s, "Kyra", "Kyra lance Hymne de guérison sur Ulf.", None, {})
check("one composition a turn: a second one this turn does not go off, no Focus Point spent", any("une seule composition par tour" in l for l in lines) and "Kyra" not in (s["pf2"].get("focalisation") or {}), " / ".join(lines))
before = copy.deepcopy(s); s["combat"]["tour"] = "Gobelin"; R.on_state(s, before, 2)
check("the anthem lasts past the bard's turn…", R.anthem(s) == "Kyra")
before = copy.deepcopy(s); s["combat"]["round"] = 2; s["combat"]["tour"] = "Kyra"; lines = R.on_state(s, before, 3)
check("…and ends as the bard's next turn starts (1 round)", R.anthem(s) is None and any("prend fin" in l for l in lines), " / ".join(lines))
lines = R.on_cast(s, "Kyra", "Kyra lance Hymne de guérison sur Ulf.", None, {})
check("a composition focus spell: 1 Focus Point", s["pf2"]["focalisation"]["Kyra"] == 0, " / ".join(lines))
lines = R.on_cast(s, "Kyra", "Kyra lance Ode à l'ouroboros.", None, {})
check("a focus spell above half the level (rank 5 at level 1): it does not go off", any("rang minimum 5" in l for l in lines), " / ".join(lines))
witch = {"nom": "Kyra", "niveau": 1, "pf2": {"classe_id": "witch", "focalisation_max": 1},
         "sorts_connus": [{"nom": "Mauvais œil", "niveau": 0, "focalise": True, "tour_de_magie": True, "malefice": True},
                          {"nom": "Marionnette du patron", "niveau": 1, "focalise": True, "malefice": True}]}
R.SHEETS = lambda n: witch if n == "Kyra" else None
s = fight(turn="Kyra")
lines = R.on_cast(s, "Kyra", "Kyra lance Mauvais œil sur Gobelin.", None, {})
check("a hex cantrip: no Focus Point", "Kyra" not in (s["pf2"].get("focalisation") or {}), " / ".join(lines))
lines = R.on_cast(s, "Kyra", "Kyra lance Marionnette du patron.", None, {})
check("one hex a turn: the second fails, its actions lost, no Focus Point spent", any("un seul maléfice par tour" in l for l in lines) and "Kyra" not in (s["pf2"].get("focalisation") or {}), " / ".join(lines))
before = copy.deepcopy(s); s["combat"]["round"] = 2; R.on_state(s, before, 2)
lines = R.on_cast(s, "Kyra", "Kyra lance Marionnette du patron.", None, {})
check("…next turn the hex goes off: 1 Focus Point", s["pf2"]["focalisation"]["Kyra"] == 0, " / ".join(lines))
R.SHEETS = R.BEASTS = None

print("RESULT", "PASS" if all(results.values()) else "FAIL")
sys.exit(0 if all(results.values()) else 1)
