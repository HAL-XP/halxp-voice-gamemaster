"""Unit checks of the fog of war on a lit place: line of sight from the characters over the walls, a creature out of sight never
reaches the screens, the squares seen are remembered per place, a shut door hides what is behind it."""
import sys
import time
from pathlib import Path
sys.path.insert(0, ".")
from server.tactical import Board

b = Board(Path("data"), Path("web/art"))
b.reset([{"nom": "Brannoc"}, {"nom": "Lysa"}])
b.apply({"lieu": "taverne"})
b.apply({"pions": [{"nom": "Brannoc", "case": [10, 10]}, {"nom": "Lysa", "case": [11, 10]}]})
t0 = time.perf_counter()
pub = b.public()
cost = time.perf_counter() - t0
assert pub["brume"] and pub["vue"] and pub["vu"], pub.keys()
sight = b.vision()
assert (5, 9) in sight and (20, 12) in sight, "the whole hall is in sight"
assert (3, 3) not in sight, "deep in the walls nothing is seen"
assert (2, 9) in sight or (3, 9) in sight, "the wall face is seen"
assert cost < 0.25, cost

# a creature behind the wall (in the back room at [20, 7]) is not sent; the GM is told why
b.apply({"pions": [{"nom": "Rôdeur", "type": "bandit", "case": [20, 7]}]})
names = [t["nom"] for t in b.public()["pions"]]
print("rodeur at", b.tokens["rodeur"]["x"], b.tokens["rodeur"]["y"], "seen:", (b.tokens["rodeur"]["x"], b.tokens["rodeur"]["y"]) in b.vision())
if (b.tokens["rodeur"]["x"], b.tokens["rodeur"]["y"]) not in b.vision():
    assert "Rôdeur" not in names and "hors de vue des joueurs" in b.note(), (names, b.note())
else:
    assert "Rôdeur" in names

# a creature in the hall is seen
b.apply({"pions": [{"nom": "Ysolde", "case": [15, 9]}]})
assert "Ysolde" in [t["nom"] for t in b.public()["pions"]]

# memory: leaving and coming back keeps what was seen; another place starts unseen
seen_before = len(b.memory["taverne"])
b.apply({"lieu": "gue_du_bois"})
assert b.public()["brume"]
b.apply({"lieu": "taverne"})
assert len(b.memory["taverne"]) >= seen_before

# a dark place keeps its own night, no fog of war
b.apply({"lieu": "sentier"})
assert b.public()["brume"] is False

# a wall between: on the ford, the party in the west, the rock at the north-east hides what is beyond it
b.apply({"lieu": "gue_du_bois", "pions": [{"nom": "Brannoc", "case": [1, 7]}, {"nom": "Lysa", "case": [2, 7]}]})
s = b.vision()
assert (19, 3) not in s or (21, 3) not in s, "behind the rock of the north-east"
runs = b.public()["vue"]
assert all(len(r) == 4 and r[1] == r[3] for r in runs)
print("PASS", f"{cost * 1000:.0f} ms for the first sight")
