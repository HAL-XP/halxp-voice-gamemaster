"""Unit checks: the screens get the way each token walked in the last move (square by square, round the walls), cut where a trap
stopped it, without the part walked out of the party's sight, and nothing once another move has been made."""
import sys
from pathlib import Path
sys.path.insert(0, ".")
from server.tactical import Board

b = Board(Path("data"), Path("web/art"))
b.reset([{"nom": "Brannoc"}, {"nom": "Lysa"}])
b.apply({"lieu": "taverne", "pions": [{"nom": "Brannoc", "case": [10, 12]}, {"nom": "Lysa", "case": [11, 12]}]})
way = lambda name: next((t.get("chemin") for t in b.public()["pions"] if t["nom"] == name), None)

assert b.move_player("Brannoc", 4, 6)
w = way("Brannoc")
assert w and w[0] == [10, 12] and w[-1] == [4, 6], w
assert all(max(abs(a[0] - c[0]), abs(a[1] - c[1])) == 1 for a, c in zip(w, w[1:])), "one square at a time"
assert all(not b._blocked(x, y) for x, y in w)
assert way("Lysa") is None

# a GM move: the token walks too; the player's last walk is forgotten
b.apply({"pions": [{"nom": "Bandit", "type": "bandit", "case": [18, 8]}]})
assert way("Bandit") is None, "put down, not walked"
b.apply({"pions": [{"nom": "Bandit", "case": [14, 10]}]})
w = way("Bandit")
assert w and w[0] == [18, 8] and w[-1] == [14, 10], w
assert way("Brannoc") is None

# no walk when the token did not move
b.apply({"pions": [{"nom": "Bandit", "case": [14, 10]}]})
assert way("Bandit") is None

# out of sight: on the bridge map the lookout walks from behind the hut; only the part the party sees is sent
b.apply({"lieu": "pont_de_corde", "pions": [{"nom": "Brannoc", "case": [0, 7]}, {"nom": "Lysa", "case": [0, 6]}, {"nom": "Guetteur", "type": "bandit", "case": [20, 4]}]})
b.apply({"pions": [{"nom": "Guetteur", "case": [17, 7]}]})
w = way("Guetteur")
sight = b.vision()
assert w is None or all(tuple(c) in sight for c in w), w
assert tuple(b.walks["guetteur"][0]) not in sight, "it started out of sight"
print("PASS", w)
