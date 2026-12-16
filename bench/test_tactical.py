"""Unit checks of the tactical board: entering a place, GM moves by zone / next to / cell, player moves, the GM note."""
import sys
from pathlib import Path
sys.path.insert(0, ".")
from server.tactical import Board
ROOT = Path(".")
b = Board(ROOT / "data", ROOT / "web" / "art")
b.reset([{"nom": "Brannoc"}, {"nom": "Lysa"}, {"nom": "Odo", "portrait": "pj_roublard.jpg"}])
assert not b.active and b.public() is None
b.apply({"lieu": "sentier"})
pub = b.public()
assert pub["image"] == "map_sentier.jpg" and len(pub["pions"]) == 3 and all(t["pj"] and t["lamp"] == 4 for t in pub["pions"])
cells = {(t["x"], t["y"]) for t in pub["pions"]}
assert len(cells) == 3, "players must not stack"
assert all(not b._blocked(x, y) for x, y in cells)
assert b.tokens["odo"]["img"] == "pj_roublard.jpg"
b.apply({"pions": [{"nom": "Noyé un", "type": "zombie", "zone": "bord de la falaise"}, {"nom": "Noyé deux", "type": "zombie", "pres_de": "Lysa"},
                   {"nom": "Maëlle", "zone": "sentier nord"}]})
z1, z2, lysa = b.tokens["noye un"], b.tokens["noye deux"], b.tokens["lysa"]
assert (z1["x"], z1["y"]) == (15, 7) and z1["img"] == "tok_zombie.jpg" and not z1["neutre"]
assert b.distance(z2, lysa) == 1.5, "next to = adjacent cell"
assert b.tokens["maelle"]["img"] == "tok_maelle.jpg" and b.tokens["maelle"]["neutre"]
assert b.move_player("Brannoc", 16, 7) and b.distance(b.tokens["brannoc"], z1) == 1.5
assert not b.move_player("Brannoc", 15, 7), "cannot move onto another token"
assert not b.move_player("Brannoc", 3, 3), "cannot walk into the sea"
assert not b.move_player("Noyé un", 16, 8), "players cannot move the GM's tokens"
b.apply({"pions": [{"nom": "Noyé un", "case": [16, 7]}]})          # occupied by Brannoc: lands on the nearest free cell
assert (z1["x"], z1["y"]) != (16, 7) and b.distance(z1, b.tokens["brannoc"]) == 1.5
b.apply({"pions": [{"nom": "Noyé deux", "retire": True}, {"nom": "Noyé un", "zone": "le milieu du sentier"}]})   # tolerant zone name
assert "noye deux" not in b.tokens and (z1["x"], z1["y"]) == (18, 7)
note = b.note()
print(note)
assert note.startswith("(carte : ") and "Brannoc [16,7]" in note and "Noyé un à" in note and " m" in note
b.apply({"lieu": "taverne"})
assert set(b.tokens) == {"brannoc", "lysa", "odo"} and b.public()["sombre"] is False and b.tokens["lysa"]["lamp"] == 0
b.apply({"lieu": "nulle part"})          # a place with no map: the board and its tokens stay, the GM is told (DND-anc)
assert b.place == "taverne" and b.public()["lieu"] == "taverne" and set(b.tokens) == {"brannoc", "lysa", "odo"} and "pas de carte « nulle part »" in b.note()
sec = b.prompt_section()
assert "`grotte`" in sec and "zombie" in sec and "Lieu `grotte`" not in sec and "Lieu `grotte`" in b.place_sheet("grotte")
print("PASS")
