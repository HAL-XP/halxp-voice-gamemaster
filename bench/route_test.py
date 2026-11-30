"""No server needed: an enemy sent "next to" a character walks around walls and around the characters, stops at the first square in
contact on the side it comes from, and a walk that leaves an enemy's reach is told to the GM (opportunity attack)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.tactical import Board, _key

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


def board(grid, tokens):
    b = Board(ROOT / "data", ROOT / "web" / "art")
    b.place, b.map = "essai", {"cols": len(grid[0]), "rows": len(grid), "grille": grid, "zones": {}}
    b.tokens = {}
    for name, x, y, pj in tokens:
        b.tokens[_key(name)] = {"nom": name, "x": x, "y": y, "img": "", "pj": pj, "lamp": 0, "cache": False, "neutre": False}
    return b


OPEN = ["." * 9 for _ in range(9)]

# two characters side by side, the enemy comes from the south (Alex's capture)
b = board(OPEN, [("Roland", 3, 3, True), ("Corvin", 4, 3, True), ("Noyé", 3, 8, False)])
b.apply({"pions": [{"nom": "Noyé", "pres_de": "Corvin"}]})
n = b.tokens["noye"]
check("coming from the south it stops south of them, in contact, not behind them", n["y"] == 4 and abs(n["x"] - 4) <= 1, str((n["x"], n["y"])))
check("stopping at the first contact sets off no opportunity attack", b.alerts == [], str(b.alerts))

# the GM sends it to a square behind the characters: it walks around them, never through, and the walk is noticed
b = board(OPEN, [("Roland", 3, 3, True), ("Corvin", 4, 3, True), ("Noyé", 3, 4, False)])
path = b._route("noye", lambda x, y: (x, y) == (4, 1))
check("a way to a square behind them goes around, never through a character's square", path and (3, 3) not in path and (4, 3) not in path and path[-1] == (4, 1), str(path))
b.apply({"pions": [{"nom": "Noyé", "case": [4, 0]}]})
check("walking out of a character's reach is told to the GM as an opportunity attack to offer", any("sorti de la portée de Roland" in a and "demande à Roland" in a for a in b.alerts), str(b.alerts))
note = b.note()
check("the note for the GM carries it once, then forgets it", "(déplacement : en se déplaçant, Noyé est sorti de la portée de Roland" in note and "déplacement" not in b.note(), note[-260:])

# a wall between them: it goes through the door
WALL = [".........", ".........", "####.####", ".........", "........."]
b = board(WALL, [("Lysa", 1, 0, True), ("Garde", 1, 4, False)])
b.apply({"pions": [{"nom": "Garde", "pres_de": "Lysa"}]})
path = b._route("lysa", lambda x, y: (x, y) == (1, 4))
g = b.tokens["garde"]
check("with a wall in between it takes the door and ends in contact", max(abs(g["x"] - 1), abs(g["y"] - 0)) == 1 and g["y"] < 2, str((g["x"], g["y"])))
check("a route never crosses a wall", path is None or all(WALL[y][x] != "#" for x, y in path), str(path))

# a friend's square can be crossed, not stopped on
b = board(["...", "#.#", "..."], [("Roland", 1, 0, True), ("Noyé un", 1, 1, False), ("Noyé deux", 1, 2, False)])
path = b._route("noye deux", lambda x, y: max(abs(x - 1), abs(y - 0)) == 1)
check("a friend's square can be crossed but not stopped on", path and (1, 1) in path and path[-1] != (1, 1), str(path))

# a player's own walk away from an enemy
b = board(OPEN, [("Roland", 3, 3, True), ("Noyé", 3, 4, False)])
b.move_player("Roland", 3, 0)
check("a character walking away from an enemy is told too: the GM plays the enemy's attack", any("Roland est sorti de la portée de Noyé" in a and "joue-la" in a for a in b.alerts), str(b.alerts))
b = board(OPEN, [("Roland", 3, 3, True), ("Noyé", 3, 4, False)])
b.move_player("Roland", 4, 4)
check("moving around an enemy while staying in reach sets off nothing", b.alerts == [], str(b.alerts))

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
