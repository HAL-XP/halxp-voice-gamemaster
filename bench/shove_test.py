"""Bench of Shove, kept by the table (server/shove.py, server/tactical.py Board.shove): the DC, the save the target picks, the size
limit, the reach, a push that moves, one stopped by a wall or by somebody, one over the edge of the void (a fall), one onto a hidden
pit (it opens) or into an open one, and a knock down to Prone. No server, no model. Usage: python bench/shove_test.py"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import shove                      # noqa: E402
from server.monsters import Bestiary          # noqa: E402
from server.tactical import Board             # noqa: E402

ok = fail = 0


def check(name, cond, more=""):
    global ok, fail
    if cond:
        ok += 1
        print("PASS", name)
    else:
        fail += 1
        print("FAIL", name, more)


BEASTS = Bestiary(ROOT / "data" / "monstres.json")
TANC = {"id": "tancrede", "nom": "Tancrède", "niveau": 2, "espece": "Elfe", "maitrise": 2, "modificateurs": {"FOR": 1, "DEX": 3}, "sauvegardes": ["FOR", "DEX"]}
LYSA = {"id": "lysa", "nom": "Lysa", "niveau": 3, "espece": "Halfelin", "maitrise": 2, "modificateurs": {"FOR": -1, "DEX": 2}, "sauvegardes": ["INT", "SAG"]}


class Fixed(random.Random):
    """Dice that fall as told: the d20 first, then the damage dice."""
    def __init__(self, *faces):
        super().__init__(1)
        self.faces = list(faces)

    def randint(self, a, b):
        return self.faces.pop(0) if self.faces else super().randint(a, b)


def board(place, pions, objets=None):
    b = Board(ROOT / "data", ROOT / "web" / "art")
    b.reset([TANC, LYSA])
    b.apply({"lieu": place, "pions": [{"nom": n, "case": list(c), **({"type": "bandit"} if n not in ("Tancrède", "Lysa") else {})} for n, c in pions.items()]})
    for n, c in pions.items():          # exactly there, not on the nearest free square
        t = b.tokens[shove.board_key(n)]
        t["x"], t["y"] = c
    if objets:
        b.apply({"objets": objets})
    return b


def beast_of(name):
    return BEASTS.find("Bandit") if "andit" in name else BEASTS.find("Ogre") if "Ogre" in name else None


def state():
    return {"pv": {"Tancrède": {"pv": 18, "max": 18}, "Lysa": {"pv": 16, "max": 16}}, "etats": {}, "jets": []}


def pos(b, name):
    t = b.tokens.get(shove.board_key(name))
    return (t["x"], t["y"]) if t else None


# 1. the numbers
check("DC = 8 + Strength mod + proficiency", shove.dc(TANC) == 11 and shove.dc(LYSA) == 9, f"{shove.dc(TANC)} {shove.dc(LYSA)}")
check("a character's saves: proficiency counted", shove.sheet_saves(TANC) == {"FOR": 3, "DEX": 5} and shove.sheet_saves(LYSA) == {"FOR": -1, "DEX": 2})
bandit = BEASTS.find("Bandit")
check("a creature's saves read on its stat block", shove.beast_saves(bandit) == {"FOR": 0, "DEX": 1}, str(shove.beast_saves(bandit)))
captain = BEASTS.find("Bandit Captain")
check("a captain's saves (+4/+5)", shove.beast_saves(captain) == {"FOR": 4, "DEX": 5})
s = shove.roll_save({"FOR": 4, "DEX": 1}, [], Fixed(10))
check("the target picks its better save (Strength)", s["carac"] == "FOR" and s["total"] == 14)
s = shove.roll_save({"FOR": 0, "DEX": 1}, [], Fixed(10))
check("the target picks its better save (Dexterity)", s["carac"] == "DEX" and s["total"] == 11)
check("Paralyzed: the save fails by itself", shove.roll_save({"FOR": 9, "DEX": 9}, ["Paralysé"], Fixed(20))["auto"])
check("sizes: Medium bandit, Large ogre, Small halfling", shove.beast_size(bandit) == 2 and shove.beast_size(BEASTS.find("Ogre")) == 3 and shove.sheet_size(LYSA) == 1 and shove.sheet_size(TANC) == 2)

# 2. a push that moves, on the tavern floor: Tancrède [5,8] pushes the bandit [6,8] east to [7,8]
b, st = board("taverne", {"Tancrède": (5, 8), "Lysa": (5, 12), "Bandit": (6, 8)}), state()
r = shove.resolve(b, st, TANC, "Bandit", "pousser", beast_of, {}, rng=Fixed(3))
check("failed save: pushed one square straight away", r["ok"] and r["failed"] and r["how"] == "moved" and pos(b, "Bandit") == (7, 8), str(r))
check("the roll shown as a table roll", r["roll"]["qui"] == "Bandit" and r["roll"]["total"] == 4 and "DD 11" in r["roll"]["jet"] and r["roll"]["de"] == "d20", str(r["roll"]))
check("the screens see the push as a walk", b.walks.get("bandit") == [[6, 8], [7, 8]])
check("the GM is told the save and the push", "4 contre DD 11" in r["lines"][0] and "[7,8]" in r["lines"][0], r["lines"][0])
r = shove.resolve(b, st, TANC, "Bandit", "pousser", beast_of, {}, rng=Fixed(15))
check("out of reach now: refused", not r["ok"] and r["reason"] == "reach", str(r))
b.tokens["bandit"]["x"] = 6
r = shove.resolve(b, st, TANC, "Bandit", "pousser", beast_of, {}, rng=Fixed(15))
check("a passed save: nothing moves", r["ok"] and not r["failed"] and pos(b, "Bandit") == (6, 8) and "réussie" in r["lines"][0], str(r))

# 3. Prone
b, st = board("taverne", {"Tancrède": (5, 8), "Lysa": (5, 12), "Bandit": (6, 8)}), state()
r = shove.resolve(b, st, TANC, "Bandit", "terre", beast_of, {}, rng=Fixed(2))
check("knocked Prone, not moved", r["how"] == "prone" and st["etats"].get("Bandit") == ["À terre"] and pos(b, "Bandit") == (6, 8), str(r))

# 4. stopped: a wall behind (row 5 is the top row of the floor, row 4 is stone), somebody behind
b, st = board("taverne", {"Tancrède": (5, 6), "Lysa": (5, 12), "Bandit": (5, 5)}), state()
r = shove.resolve(b, st, TANC, "Bandit", "pousser", beast_of, {}, rng=Fixed(2))
check("a wall behind: it does not move", r["how"] == "obstacle" and pos(b, "Bandit") == (5, 5), str(r))
b, st = board("taverne", {"Tancrède": (5, 8), "Lysa": (7, 8), "Bandit": (6, 8)}), state()
r = shove.resolve(b, st, TANC, "Bandit", "pousser", beast_of, {}, rng=Fixed(2))
check("somebody behind: it does not move", r["how"] == "occupied" and pos(b, "Bandit") == (6, 8), str(r))
b.tokens["lysa"]["mort"] = True
r = shove.resolve(b, st, TANC, "Bandit", "pousser", beast_of, {}, rng=Fixed(2))
check("a body behind is stepped over", r["how"] == "moved" and pos(b, "Bandit") == (7, 8), str(r))

# 5. over the edge of the gorge (pont de corde: [5,5] floor, [6,5] void): a fall the table rolls, the token leaves the map
b, st = board("pont de corde", {"Tancrède": (4, 5), "Lysa": (1, 8), "Bandit": (5, 5)}), state()
foes = {"Bandit": {"pv": 11, "max": 11}}
r = shove.resolve(b, st, TANC, "Bandit", "pousser", beast_of, foes, rng=Fixed(4, 2, 3, 1))
check("over the edge: into the void, off the map", r["how"] == "void" and pos(b, "Bandit") is None, str(r))
check("the fall: 3d6 for 9 m, rolled by the table, Prone, off the ledger", any("3d6 = 6" in x for x in r["lines"]) and foes["Bandit"]["pv"] == 5 and st["etats"].get("Bandit") == ["À terre"],
      f"{r['lines']} {foes}")
b, st = board("pont de corde", {"Tancrède": (4, 5), "Lysa": (5, 5), "Bandit": (1, 8)}), state()
r = shove.resolve(b, st, TANC, "Lysa", "pousser", beast_of, {}, rng=Fixed(1))
check("a character at the edge holds on (stays)", r["how"] == "edge" and pos(b, "Lysa") == (5, 5), str(r))

# 6. onto a hidden pit: it opens under the bandit, the table rolls its fall; into an open pit, the same
pit = [{"nom": "Dalle branlante", "genre": "fosse cachée", "case": [12, 11]}]
b, st = board("taverne", {"Tancrède": (10, 11), "Lysa": (5, 12), "Bandit": (11, 11)}, pit), state()
foes = {"Bandit": {"pv": 11, "max": 11}}
r = shove.resolve(b, st, TANC, "Bandit", "pousser", beast_of, foes, rng=Fixed(5, 4))
o = b.objects["dalle branlante"]
check("pushed onto a hidden pit: it goes off and shows", r["how"] == "trap" and o["etat"] == "déclenché" and not o["cache"] and pos(b, "Bandit") == (12, 11), str(r))
check("the pit's fall rolled by the table for the GM's creature, Prone, off the ledger", any("lancés par la table" in x for x in r["lines"]) and foes["Bandit"]["pv"] == 7 and "À terre" in st["etats"].get("Bandit", []),
      f"{r['lines']} {foes} {st['etats']}")
b.apply({"pions": [{"nom": "Bandit deux", "type": "bandit", "case": [11, 12]}]})
b.tokens["bandit deux"]["x"], b.tokens["bandit deux"]["y"] = 11, 12
b.tokens["tancrede"]["x"], b.tokens["tancrede"]["y"] = 10, 12
r = shove.resolve(b, st, TANC, "Bandit deux", "pousser", beast_of, {}, rng=Fixed(5, 6))
check("into the open pit: it falls in", r["how"] == "pit" and pos(b, "Bandit deux") == (12, 12) and any("déjà ouverte" in x and "6 dégâts" in "".join(r["lines"]) for x in r["lines"]), str(r))
check("no GM dice left to roll", not any("à lancer toi-même" in x for x in r["lines"]), str(r["lines"]))

# 7. a character shoved by a friend onto the hidden pit: the character's hit points fall, Prone
b, st = board("taverne", {"Tancrède": (10, 11), "Lysa": (11, 11), "Bandit": (5, 5)}, pit), state()
r = shove.resolve(b, st, TANC, "Lysa", "pousser", beast_of, {}, rng=Fixed(1, 3))
check("a character shoved onto the pit: its hit points drop, Prone", st["pv"]["Lysa"]["pv"] == 13 and "À terre" in st["etats"].get("Lysa", []), f"{st} {r['lines']}")

# 8. size: a halfling (Small) cannot shove an ogre (Large); a Medium elf can
b, st = board("taverne", {"Tancrède": (5, 10), "Lysa": (5, 8), "Ogre": (6, 8)}), state()
r = shove.resolve(b, st, LYSA, "Ogre", "terre", beast_of, {}, rng=Fixed(1))
check("more than one size larger: refused, nothing rolled", not r["ok"] and r["reason"] == "too_big" and not st["etats"], str(r))
b.tokens["tancrede"]["x"], b.tokens["tancrede"]["y"] = 5, 9
r = shove.resolve(b, st, TANC, "Ogre", "terre", beast_of, {}, rng=Fixed(1))
check("one size larger: allowed", r["ok"] and r["how"] == "prone", str(r))
r = shove.resolve(b, st, TANC, "Ogre", "jeter", beast_of, {}, rng=Fixed(1))
check("an unknown choice: refused", not r["ok"] and r["reason"] == "choice")
b.tokens["ogre"]["mort"] = True
r = shove.resolve(b, st, TANC, "Ogre", "terre", beast_of, {}, rng=Fixed(1))
check("a body is not shoved", not r["ok"] and r["reason"] == "target")

print(f"{ok} passed, {fail} failed")
print("RESULT", "PASS" if not fail else "FAIL")
sys.exit(1 if fail else 0)
