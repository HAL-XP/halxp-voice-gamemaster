"""Bench of the traps the table keeps (server/traps.py, server/tactical.py): set off by a walk, by the GM, found by a search,
disarmed, the save asked and weighed, the damage and the condition applied. No server, no model. Usage: python tools/test_traps.py"""
import copy
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import traps                      # noqa: E402
from server.tactical import Board             # noqa: E402

ok = fail = 0


def check(name, cond, more=""):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print("FAIL", name, more)


def board(level=1):
    b = Board(ROOT / "data", ROOT / "web" / "art")
    b.reset([{"id": "a", "nom": "Aria", "niveau": level}, {"id": "b", "nom": "Bram", "niveau": level}])
    b.apply({"lieu": "taverne"})
    return b


def free_row(b, length=6):
    """A row of free squares to walk along, away from the arrival."""
    for y in range(b.map["rows"]):
        for x in range(b.map["cols"] - length):
            if all(b._cell(x + i, y) == "." and not b._blocked(x + i, y) for i in range(length)) and all(b._cell(x + i, y + 1) == "." for i in range(length)):
                return x, y
    raise SystemExit("no free row on the map")


def place(b, x, y):
    for t in b.tokens.values():
        t["x"], t["y"] = 0, 0
    b.tokens["aria"]["x"], b.tokens["aria"]["y"] = x, y
    b.tokens["bram"]["x"], b.tokens["bram"]["y"] = x, y + 3 if y + 3 < b.map["rows"] and not b._blocked(x, y + 3) else 0


rng = random.Random(7)
state0 = {"pv": {"Aria": {"pv": 20, "max": 20}, "Bram": {"pv": 20, "max": 20}}, "etats": {}, "jets": []}

# 1. a hidden pit: hidden from the players, it opens under the walker, who stops in it and takes the fall (no save)
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Dalle du couloir", "genre": "fosse cachée", "case": [x + 2, y]}]})
o = b.objects["dalle du couloir"]
check("pit hidden at first", o["cache"] and o["etat"] == "armé")
check("pit not on the players' screens", not any(t["nom"] == "Dalle du couloir" for t in b.public()["objets"]))
check("GM's note names the trap", "(piège : fosse cachée)" in b.note())
b.move_player("Aria", x + 5, y)
check("walker stopped in the pit", (b.tokens["aria"]["x"], b.tokens["aria"]["y"]) in {(x + 2, y), (x + 3, y), (x + 2, y + 1), (x + 3, y + 1)}, str((b.tokens["aria"], o)))
check("pit open and shown", o["etat"] == "déclenché" and not o["cache"] and any(t["nom"] == "Dalle du couloir" for t in b.public()["objets"]))
ev = b.sprung.pop()
check("pit caught Aria only", ev["pj"] == ["Aria"] and ev["autres"] == [], str(ev))
st = copy.deepcopy(state0)
lines = traps.spring(st, ev, 1, "fr", 1, rng)
check("fall damage 1d6 applied", 14 <= st["pv"]["Aria"]["pv"] <= 19 and not st["jets"], str(st["pv"]))
check("fall told to the GM", any("tombe dans la fosse" in l for l in lines), str(lines))
b.move_player("Bram", x + 2, y)
check("an open pit does not go off twice", not b.sprung)

# 2. darts: the save is asked with the DC for the party's levels; a failure takes 1d3 darts of 1d6 poison; resets twice more
b = board(level=7)
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Dalle gravée", "genre": "fléchettes empoisonnées", "case": [x + 1, y]}]})
b.move_player("Aria", x + 3, y)
ev = b.sprung.pop()
st = copy.deepcopy(state0)
traps.spring(st, ev, traps.party_level(b.pcs), "fr", 4, rng)
ask = st["jets"][0] if st["jets"] else {}
check("darts ask a Dex save DC 13", ask.get("regle") == "piege" and ask.get("dd") == 13 and "Dextérité" in ask.get("jet", ""), str(ask))
lines = traps.on_roll(st, "Aria", {"qui": "Aria", "jet": ask["jet"], "resultat": 4, "total": 6}, rng)
hurt = 20 - st["pv"]["Aria"]["pv"]
check("darts at level 7: 2d6 per dart, 1 to 3 darts", 2 <= hurt <= 36 and not st["jets"], str(lines))
check("darts stay armed after one go", b.objects["dalle gravee"]["etat"] == "armé" and not b.objects["dalle gravee"]["cache"])
b.move_player("Aria", x + 1, y)      # a plate one has seen is walked around; stepping right onto it still sets it off
b.move_player("Aria", x + 3, y)
b.move_player("Aria", x + 1, y)
check("darts went off twice more, then spent", len(b.sprung) == 2 and b.objects["dalle gravee"]["etat"] == "déclenché", str(b.sprung))
lines = traps.on_roll(st, "Aria", {"qui": "Aria", "jet": "Sauvegarde de Dextérité", "total": 15}, rng)
check("no ask left: a later roll does nothing", lines == [])

# 3. collapsing roof: a seen wire is stepped over; a hidden one catches everyone under the roof, half damage on a success
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Fil du porche", "genre": "plafond piégé", "case": [x + 2, y], "cache": False}]})
b.move_player("Aria", x + 5, y)
check("seen wire stepped over (route goes around or over it, nothing goes off)", not b.sprung and b.objects["fil du porche"]["etat"] == "armé")
b = board()
x, y = free_row(b)
place(b, x, y)
b.tokens["bram"]["x"], b.tokens["bram"]["y"] = x + 3, y + 1
b.apply({"objets": [{"nom": "Fil du porche", "genre": "plafond piégé", "case": [x + 2, y]}]})
b.move_player("Aria", x + 5, y)
ev = b.sprung.pop() if b.sprung else {}
check("roof catches both", sorted(ev.get("pj", [])) == ["Aria", "Bram"], str(ev))
st = copy.deepcopy(state0)
traps.spring(st, ev, 1, "en", 2, rng)
check("English label", st["jets"] and st["jets"][0]["jet"].startswith("Dexterity saving throw (DC 13)"), str(st["jets"]))
traps.on_roll(st, "Bram", {"qui": "Bram", "jet": st["jets"][1]["jet"], "total": 18}, rng)
check("success: half of 2d10", 20 - st["pv"]["Bram"]["pv"] <= 10, str(st["pv"]))
check("rubble slows", [x + 2, y, x + 3, y + 1] in b.public()["lent"] or any(r[0] <= x + 2 <= r[2] and r[1] <= y <= r[3] for r in b.public()["lent"]))

# 4. net: Restrained on a failure, no damage
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Fil entre les colonnes", "genre": "filet piégé", "case": [x + 2, y]}]})
b.move_player("Aria", x + 5, y)
check("net stops the walker", (b.tokens["aria"]["x"], b.tokens["aria"]["y"]) == (x + 2, y))
ev = b.sprung.pop()
st = copy.deepcopy(state0)
traps.spring(st, ev, 1, "fr", 1, rng)
traps.on_roll(st, "Aria", {"qui": "Aria", "jet": st["jets"][0]["jet"], "total": 3}, rng)
check("net: Restrained", "Entravé" in st["etats"].get("Aria", []) and st["pv"]["Aria"]["pv"] == 20, str(st))

# 5. found by a search: Perception near the wire at DC 11; a roll too low or too far finds nothing
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Fil", "genre": "filet piégé", "case": [x + 2, y]}]})
check("low roll finds nothing", b.search("Aria", "Perception", 8) == [] and b.objects["fil"]["cache"])
check("Investigation is not the skill for a wire", b.search("Aria", "Investigation", 20) == [])
lines = b.search("Aria", "Perception", 12)
check("found and shown", lines and not b.objects["fil"]["cache"] and any(t["nom"] == "Fil" for t in b.public()["objets"]), str(lines))
check("skill from a roll label", traps.skill_of("Sagesse (Perception)") == "Perception" and traps.skill_of("Wisdom (Perception) check") == "Perception"
      and traps.skill_of("Dextérité (Escamotage)") == "Escamotage" and traps.skill_of("Sleight of Hand") == "Escamotage")

# 6. needle on a chest: invisible on the screens, found, a failed disarm sets it off (Con save, Poisoned on a failure)
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Coffre du marchand", "genre": "coffre", "case": [x + 1, y]}, {"nom": "Aiguille du coffre", "genre": "aiguille empoisonnée", "case": [x + 1, y]}]})
b.move_player("Aria", x + 3, y)
check("walking past a needle does nothing", not b.sprung)
b.tokens["aria"]["x"], b.tokens["aria"]["y"] = x, y
b.search("Aria", "Perception", 16)
n = b.objects["aiguille du coffre"]
check("needle found but never drawn", not n["cache"] and not any(t["nom"] == "Aiguille du coffre" for t in b.public()["objets"]))
lines = b.search("Aria", "Escamotage", 9)
ev = b.sprung.pop() if b.sprung else {}
check("failed disarm sets it off on Aria", ev.get("pj") == ["Aria"] and n["etat"] == "déclenché", str((lines, ev)))
st = copy.deepcopy(state0)
traps.spring(st, ev, 1, "fr", 1, rng)
check("needle: Con save DC 11", st["jets"][0]["dd"] == 11 and "Constitution" in st["jets"][0]["jet"])
traps.on_roll(st, "Aria", {"qui": "Aria", "jet": st["jets"][0]["jet"], "total": 5}, rng)
check("needle: Poisoned", "Empoisonné" in st["etats"].get("Aria", []))
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Aiguille", "genre": "aiguille empoisonnée", "case": [x + 1, y], "cache": False}]})
lines = b.search("Aria", "Escamotage", 15)
check("disarmed at DC 15", b.objects["aiguille"]["etat"] == "désamorcé" and not b.sprung, str(lines))

# 7. the GM sets a trap off itself (a lock forced): the character next to it is caught
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Aiguille", "genre": "aiguille empoisonnée", "case": [x + 1, y]}]})
b.apply({"objets": [{"nom": "Aiguille", "etat": "déclenché"}]})
ev = b.sprung.pop() if b.sprung else {}
check("GM-set trap catches the one next to it", ev.get("pj") == ["Aria"], str(ev))
b.apply({"objets": [{"nom": "Aiguille", "etat": "déclenché"}]})
check("a trap already gone off does not go off again", not b.sprung)

# 8. statue: a cone from the statue towards the walker, shown as an area; stays armed
b = board(level=12)
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Plaque devant la statue", "genre": "statue de feu", "case": [x + 2, y], "source": [x, y + 1]}]})
b.move_player("Aria", x + 4, y)
ev = b.sprung.pop() if b.sprung else {}
check("statue catches the walker", "Aria" in ev.get("pj", []), str(ev))
check("statue's cone shown", b.effect and b.effect["forme"] == "cone" and b.effect["cells"], str(b.effect))
check("statue rearms", b.objects["plaque devant la statue"]["etat"] == "armé")
st = copy.deepcopy(state0)
traps.spring(st, ev, 12, "fr", 1, rng)
check("statue DC 15 at level 12", st["jets"][0]["dd"] == 15)

# 9. disarmed traps never go off; the walk goes around a trap one has seen when it can
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Dalle", "genre": "fosse cachée", "case": [x + 2, y], "etat": "désamorcé"}]})
b.move_player("Aria", x + 5, y)
check("disarmed pit: nothing", not b.sprung)

# 9b. a trap only the GM sets off is not set off by a walk, but goes off when the GM says so
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Filet des leviers", "genre": "filet piégé", "case": [x + 2, y], "manuel": True}]})
b.move_player("Aria", x + 5, y)
check("manual trap: a walk does nothing", not b.sprung)
b.tokens["aria"]["x"], b.tokens["aria"]["y"] = x + 2, y
b.apply({"objets": [{"nom": "Filet des leviers", "etat": "déclenché", "qui": "Aria"}]})
check("manual trap: the GM sets it off on Aria", b.sprung and b.sprung[-1]["pj"] == ["Aria"], str(b.sprung))

# 10. a hidden thing with a DC to find (a secret door, a chest under a slab) is shown by a search that reaches it
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Coffre sous la dalle", "genre": "coffre", "case": [x + 2, y], "cache": True, "trouver": {"comp": "Investigation", "dd": 14}}]})
check("hidden chest not shown", not any(t["nom"] == "Coffre sous la dalle" for t in b.public()["objets"]))
check("Perception is not its skill", b.search("Aria", "Perception", 20) == [])
check("Investigation 13 is not enough", b.search("Aria", "Investigation", 13) == [])
lines = b.search("Aria", "Investigation", 14)
check("Investigation 14 finds it", lines and any(t["nom"] == "Coffre sous la dalle" for t in b.public()["objets"]), str(lines))
check("secret door hidden by default", b.kinds()["porte secrète"].get("cache") is True)

# 10b. falls: 1d6 per 3 m, 20d6 at most, Prone when hurt; the GM's creatures get the dice to roll; the board notes who the GM said fell
st = copy.deepcopy(state0)
line = traps.fall(st, "Aria", 9, True, rng)
check("9 m fall: 3d6 and Prone", 3 <= 20 - st["pv"]["Aria"]["pv"] <= 18 and "À terre" in st["etats"]["Aria"] and "3d6" in line, line)
st = copy.deepcopy(state0)
st["pv"]["Aria"] = {"pv": 500, "max": 500}
line = traps.fall(st, "Aria", 200, True, rng)
check("a fall caps at 20d6", "20d6" in line and 500 - st["pv"]["Aria"]["pv"] <= 120, line)
st = copy.deepcopy(state0)
check("under 3 m: no damage, not Prone", "aucun dégât" in traps.fall(st, "Aria", 2, True, rng) and st["pv"]["Aria"]["pv"] == 20 and not st["etats"].get("Aria"))
check("a creature's fall gives the GM the dice", "6d6" in traps.fall(st, "Gobelin", 18, False, rng))
b = board()
b.apply({"pions": [{"nom": "Aria", "chute": 6}]})
check("the board notes a fall the GM sends", b.falls == [("Aria", 6, True)], str(b.falls))

# 10c. a lever works its gate (and a trap) by itself
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": "Levier", "genre": "levier", "case": [x + 1, y + 1], "agit": {"baissé": {"Coffre du fond": "ouvert", "Filet": "déclenché"}, "levé": {"Coffre du fond": "fermé"}}},
                    {"nom": "Coffre du fond", "genre": "coffre", "case": [x + 3, y + 1]},
                    {"nom": "Filet", "genre": "filet piégé", "case": [x, y], "manuel": True}]})
b.apply({"objets": [{"nom": "Levier", "etat": "baissé", "qui": "Aria"}]})
check("lever opens the chest", b.objects["coffre du fond"]["etat"] == "ouvert", str(b.objects["coffre du fond"]))
check("lever sets off the net on Aria", b.sprung and b.sprung[-1]["pj"] == ["Aria"], str(b.sprung))
b.apply({"objets": [{"nom": "Levier", "etat": "levé"}]})
check("lever back shuts the chest", b.objects["coffre du fond"]["etat"] == "fermé")

# 10d. a combination: the chest opens only when all three levers stand right, and shuts again otherwise
b = board()
x, y = free_row(b)
place(b, x, y)
b.apply({"objets": [{"nom": f"Levier {n}", "genre": "levier", "case": [x + i, y + 1]} for i, n in enumerate("ABC")]
         + [{"nom": "Coffre secret", "genre": "coffre", "case": [x + 4, y + 1], "condition": {"si": {"Levier A": "baissé", "Levier B": "levé", "Levier C": "baissé"}, "alors": "ouvert", "sinon": "fermé"}}]})
b.apply({"objets": [{"nom": "Levier A", "etat": "baissé"}]})
check("one lever right is not enough", b.objects["coffre secret"]["etat"] == "fermé")
b.apply({"objets": [{"nom": "Levier C", "etat": "baissé"}]})
check("the right combination opens it", b.objects["coffre secret"]["etat"] == "ouvert", str(b.objects["coffre secret"]))
b.apply({"objets": [{"nom": "Levier B", "etat": "baissé"}]})
check("a wrong lever shuts it again", b.objects["coffre secret"]["etat"] == "fermé")

# 11. the GM's instructions list every trap with its numbers
text = "\n".join(traps.prompt_lines())
check("prompt lists the 8 traps", all(t["nom"] in text for t in traps.catalog().values()) and "DD 13" in text)
check("rules line for level 5-10 roof", "4d10" in traps.rules_line(traps.catalog()["plafond"], 7) and "DD 15" in traps.rules_line(traps.catalog()["plafond"], 7))

print(f"traps: {ok}/{ok + fail}")
sys.exit(1 if fail else 0)
