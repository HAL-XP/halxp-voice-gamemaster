"""Bench of the long jump the board keeps (server/tactical.py move_player(..., jump=True)): within the character's long jump
(SRD 5.2.1: the Strength score in feet after a 10-foot run-up, half standing), in a straight line that no wall cuts, onto a square
one can stand on; the void, water and low things are jumped over; leaving an enemy's reach still gives an opportunity attack; the
GM is told; every screen gets the start and the landing with "saut" so it shows an arc. No server, no model.
Usage: python tools/test_jump.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.tactical import Board             # noqa: E402

ok = fail = 0


def check(name, cond, more=""):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print("FAIL", name, more)


def board():
    b = Board(ROOT / "data", ROOT / "web" / "art")
    # Strength 12: 3.6 m with a run-up (2 squares), 1.8 m standing (1 square); Strength 8 from its modifier: 2.4 m
    b.reset([{"id": "a", "nom": "Aria", "caracteristiques": {"FOR": 12}}, {"id": "b", "nom": "Bram", "modificateurs": {"FOR": -1}}])
    b.apply({"lieu": "pont de corde"})
    for t in b.tokens.values():
        t["x"], t["y"] = 0, 8
    b.tokens["aria"]["x"], b.tokens["aria"]["y"] = 17, 4          # the ledge on the east lip of the gorge
    return b


b = board()
check("long jump from the score", abs(b.long_jump("Aria") - 3.6) < 1e-9 and abs(b.long_jump("Aria", False) - 1.8) < 1e-9)
check("long jump from the modifier", abs(b.long_jump("Bram") - 2.4) < 1e-9)
check("the screens get the void", [18, 3, 18, 3] in b.public()["vide"] or any(r[1] == 3 and r[0] <= 18 <= r[2] for r in b.public()["vide"]))

# across the corner of the gorge: (17,4) -> (19,2) over the void at (18,3), 3 m
check("a jump over the void, with a run-up", b.move_player("Aria", 19, 2, True, True))
a = b.tokens["aria"]
check("it lands there", (a["x"], a["y"]) == (19, 2))
pub = next(p for p in b.public()["pions"] if p["nom"] == "Aria")
check("the screens get the start, the landing and the jump", pub.get("chemin") == [[17, 4], [19, 2]] and pub.get("saut") is True, str(pub))
note = b.note()
check("the GM is told", "Aria saute de [17,4] à [19,2] (3 m, avec élan)" in note, note[-300:])
check("told once", "saute" not in b.note())

# the next ordinary walk is a walk again
b.move_player("Aria", 20, 2)
pub = next(p for p in b.public()["pions"] if p["nom"] == "Aria")
check("a walk after it is not a jump", "saut" not in pub, str(pub))

# the fog of this place: the party no longer sees the ledge it jumped from (round the rock), its own way still shows
b = board()
b.tokens["bram"]["x"], b.tokens["bram"]["y"] = 20, 4
b.move_player("Aria", 19, 2, True, True)
check("the start is out of sight now", b.vision() is not None and (17, 4) not in b.vision())
pub = next(p for p in b.public()["pions"] if p["nom"] == "Aria")
check("a character's own jump still shows", pub.get("chemin") == [[17, 4], [19, 2]] and pub.get("saut"), str(pub))

# standing, the same jump is too long
b = board()
check("standing: half, refused", not b.move_player("Aria", 19, 2, True, False))
check("refused: it stays", (b.tokens["aria"]["x"], b.tokens["aria"]["y"]) == (17, 4))
check("beyond the long jump: refused", not b.move_player("Aria", 20, 1, True, True))          # 3 squares, 4.5 m > 3.6 m
check("onto the void: refused", not b.move_player("Aria", 17, 2, True, True))
check("a wall in the way: refused", not b.move_player("Aria", 19, 4, True, True))            # the rock at (18,4)
b.tokens["bram"]["x"], b.tokens["bram"]["y"] = 19, 2
check("onto somebody: refused", not b.move_player("Aria", 19, 2, True, True))
check("nothing told for a refused jump", "saute" not in b.note())

# leaving an enemy's reach while jumping: the opportunity attack is told
b = board()
b.apply({"pions": [{"nom": "Bandit", "type": "bandit", "case": [18, 5]}]})
check("the bandit is next to her", max(abs(b.tokens["bandit"]["x"] - 17), abs(b.tokens["bandit"]["y"] - 4)) == 1, str(b.tokens["bandit"]))
b.note()
check("jump away from the bandit", b.move_player("Aria", 19, 2, True, True))
note = b.note()
check("opportunity attack told", "sorti de la portée de Bandit" in note and "saute" in note, note[-400:])

# water and low things are jumped over too (the cove: from the beach onto the rocks of the islet)
b = Board(ROOT / "data", ROOT / "web" / "art")
b.reset([{"id": "a", "nom": "Aria", "caracteristiques": {"FOR": 16}}])
b.apply({"lieu": "crique promontoire"})
b.tokens["aria"]["x"], b.tokens["aria"]["y"] = 10, 7
check("over water onto the rocks", b.move_player("Aria", 13, 8, True, True) and (b.tokens["aria"]["x"], b.tokens["aria"]["y"]) == (13, 8))

print(f"{ok}/{ok + fail} checks passed")
sys.exit(1 if fail else 0)
