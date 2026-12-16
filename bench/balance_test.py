"""No server needed: the table weighs a fight for the characters present (2024 budgets per character and level), tells the GM once,
and weighs again when the creatures or the party change (a player joins in the middle of a game, a level is gained)."""
import os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
from server import balance
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


two = [{"id": "a", "nom": "Roland", "niveau": 2}, {"id": "b", "nom": "Corvin", "niveau": 2}]
check("two characters of level 2: 200, 300, 400", balance.budget(two) == (200, 300, 400), str(balance.budget(two)))
mixed = two + [{"id": "c", "nom": "Lysa", "niveau": 5}]
check("each character brings the budget of its own level", balance.budget(mixed) == (700, 1050, 1500), str(balance.budget(mixed)))
check("the rulebook's examples: four of level 1 low is 200, five of level 3 moderate is 1125, six of level 15 high is 46800",
      balance.budget([{"niveau": 1}] * 4)[0] == 200 and balance.budget([{"niveau": 3}] * 5)[1] == 1125 and balance.budget([{"niveau": 15}] * 6)[2] == 46800)
v = [balance.verdict(x, (200, 300, 400)) for x in (50, 200, 300, 400, 700)]
check("the verdict follows the budget", v[0].startswith("très faible") and v[1] == "faible" and v[2] == "modérée" and v[3].startswith("élevée") and v[4].startswith("au-delà"), str(v))

t = Table()
t.board.place, t.board.map = "essai", {"cols": 12, "rows": 12, "zones": {}}
t.board.pcs = list(two)
for name, x, pj in (("Roland", 2, True), ("Corvin", 3, True), ("Noyé un", 6, False), ("Noyé deux", 7, False), ("Maëlle", 9, False)):
    t.board.tokens[name.lower().replace("é", "e").replace("ë", "e")] = {"nom": name, "x": x, "y": 2, "img": "", "pj": pj, "lamp": 0, "cache": False, "neutre": name == "Maëlle"}
t.foe_sheets = {"noye un": "Zombie", "noye deux": "Zombie"}
first = t.balance_line()
check("two zombies against two characters of level 2: 100 experience, a low fight; bystanders are not counted",
      "2 personnages de niveau 2" in first and "faible 200, modéré 300, élevé 400" in first and "2 Zombie (50 PX chacun) = 100 PX" in first and "difficulté faible" in first, first)
check("it is said once, not at every message", t.balance_line() == "")

t.board.pcs.append({"id": "c", "nom": "Lysa", "niveau": 2})
again = t.balance_line()
check("a player joins in the middle of the game: the fight is weighed again for three", "3 personnages de niveau 2" in again and "faible 300, modéré 450, élevé 600" in again and "très faible" in again, again)
t.board.pcs[0] = {"id": "a", "nom": "Roland", "niveau": 3}
check("a level gained weighs it again too", "niveaux 2, 2, 3" in t.balance_line())

for i in range(5):
    t.board.tokens[f"goule {i}"] = {"nom": f"Goule {i}", "x": i, "y": 5, "img": "", "pj": False, "lamp": 0, "cache": False, "neutre": False}
    t.foe_sheets[f"goule {i}"] = "Ghoul"
t.board.tokens["chose"] = {"nom": "Chose", "x": 1, "y": 7, "img": "", "pj": False, "lamp": 0, "cache": False, "neutre": False}
big = t.balance_line()
check("more creatures: the count grows, too many is said, a creature without a sheet is left to the GM",
      "5 Ghoul (200 PX chacun)" in big and "= 1100 PX" in big and "trop dangereux" in big and "1 créature sans fiche" in big and "Plus de deux créatures par personnage" in big, big)
for k in [k for k, v in t.board.tokens.items() if not v["pj"]]:
    del t.board.tokens[k]
check("when the fight is over nothing is said, and the next one is weighed afresh", t.balance_line() == "" and t.balance_told is None)

prompt = balance.prompt_section(two)
check("the GM is told the budget of the party and what to do with it", "faible 200, modéré 300, élevé 400" in prompt and "c'est le budget qui décide" in prompt and "(équilibre : ...)" in prompt, prompt[:160])
gm = Table()
gm.party = lambda: two          # its own party: the table's sheets (none in the public copy) do not count here
full = gm.system_prompt("phare-de-brumesel")
check("it is part of the GM's instructions", "# ÉQUILIBRE DES COMBATS" in full)

solo = [{"nom": "numegonov", "niveau": 2}]
check("a character alone: budgets one notch lower (16 Dec 2026, Mathis against five archers)", balance.budget(solo) == (50, 100, 150), str(balance.budget(solo)))
five = balance.line(solo, [(f"Bandit {i}", "Bandit", 25) for i in range(5)])
check("…five bandits against him: too dangerous, at most two acting, never several shooters", "trop dangereuse pour un personnage seul" in five and "au plus deux créatures" in five and "plusieurs tireurs" in five, five)
check("…one wolf: low, no warning", "difficulté faible" in balance.line(solo, [("Loup", "Wolf", 50)]))
check("…and the instructions say how to play a character alone", "joue SEUL" in balance.prompt_section(solo))
bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
