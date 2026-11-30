"""Unit checks: hidden tokens, darkness, lanterns, and the cells and targets of each area-of-effect shape."""
import sys
from pathlib import Path
sys.path.insert(0, ".")
from server.tactical import Board

b = Board(Path("data"), Path("web/art"))
b.reset([{"nom": "Brannoc"}, {"nom": "Lysa"}])
b.apply({"lieu": "sentier"})                       # dark map; players enter at the south end of the path with torches
names = lambda: sorted(t["nom"] for t in b.public()["pions"])

# an ambush: hidden until revealed
b.apply({"pions": [{"nom": "Noyé un", "type": "zombie", "pres_de": "Brannoc", "cache": True}]})
assert names() == ["Brannoc", "Lysa"], names()
assert "Noyé un" in b.note() and "caché des joueurs" in b.note()
b.apply({"pions": [{"nom": "Noyé un", "cache": False}]})
assert "Noyé un" in names()

# darkness: far from any torch means unseen; a lantern makes its bearer visible
b.apply({"pions": [{"nom": "Noyé deux", "type": "zombie", "zone": "sentier nord"}]})
assert "Noyé deux" not in names() and "dans le noir" in b.note()
b.apply({"pions": [{"nom": "Noyé deux", "lumiere": 4}]})
assert "Noyé deux" in names()
b.apply({"pions": [{"nom": "Noyé deux", "lumiere": 0}, {"nom": "Brannoc", "zone": "milieu du sentier"}]})
assert b.move_player("Brannoc", 19, 8)
far = max(abs(b.tokens["noye deux"]["x"] - 19), abs(b.tokens["noye deux"]["y"] - 8))
assert ("Noyé deux" in names()) == (far <= 8), (far, names())

# who holds what light: a character a torch (a lantern if its sheet has one), a creature a lantern unless the GM says a torch;
# a character's light can be put out and lit again
pub = {t["nom"]: t for t in b.public()["pions"]}
assert pub["Brannoc"]["lamp"] == 4 and pub["Brannoc"]["tient"] == "torche", pub["Brannoc"]
b.apply({"pions": [{"nom": "Brannoc", "lumiere": 0}]})
assert b.tokens["brannoc"]["lamp"] == 0 and "(sans lumière)" in b.note() and "Lysa (sans" not in b.note(), b.note()
b.apply({"pions": [{"nom": "Brannoc", "lumiere": 4}, {"nom": "Gobelin", "type": "gobelin", "case": [19, 9], "lumiere": 4, "tient": "torche"}, {"nom": "Noyé deux", "lumiere": 4}]})
assert b.tokens["brannoc"]["lamp"] == 4 and b.tokens["gobelin"]["tient"] == "torche" and b.tokens["noye deux"]["tient"] == "lanterne"
assert "(torche allumée)" in b.note() and "(lanterne allumée)" in b.note() and "sans lumière" not in b.note(), b.note()
b.apply({"pions": [{"nom": "Gobelin", "retire": True}, {"nom": "Noyé deux", "lumiere": 0}]})
from server.tactical import _carried_light
assert _carried_light({"inventaire": [{"nom": "Lanterne à capote"}]}) == "lanterne" and _carried_light({"inventaire": [{"nom": "Torche"}]}) == "torche"

# a lit place hides nothing but what the GM hides
b.apply({"lieu": "taverne", "pions": [{"nom": "Ysolde", "zone": "comptoir"}, {"nom": "Bandit un", "type": "bandit", "zone": "tonneaux", "cache": True}]})
assert names() == ["Brannoc", "Lysa", "Ysolde"], names()

# areas of effect
b.apply({"lieu": "sentier", "pions": [{"nom": "Lysa", "case": [18, 10]}, {"nom": "Noyé un", "type": "zombie", "case": [18, 8]},
                                      {"nom": "Noyé deux", "type": "zombie", "case": [19, 7]}, {"nom": "Brannoc", "case": [22, 12]}]})
b.apply({"zone_effet": {"nom": "Mains brûlantes", "forme": "cone", "taille": 4.5, "origine": "Lysa", "vers": "Noyé un"}})
e = b.effect
assert e["touches"] == ["Noyé un", "Noyé deux"] or sorted(e["touches"]) == ["Noyé deux", "Noyé un"], e["touches"]
assert [18, 10] not in e["cells"] and [18, 7] in e["cells"] and [18, 6] not in e["cells"], "a 4.5 m cone is three squares long"
assert "Lysa" not in e["touches"] and "Brannoc" not in e["touches"]
assert "zone d'effet « Mains brûlantes » : touche" in b.note()
assert b.public()["effet"]["nom"] == "Mains brûlantes" and "touches" not in b.public()["effet"]

b.apply({"zone_effet": {"nom": "Boule de feu", "forme": "sphere", "taille": 6, "centre": "Noyé un"}})
e = b.effect
assert [18, 8] in e["cells"] and [18, 4] in e["cells"] and [18, 3] not in e["cells"], "a 6 m radius reaches four squares"
assert set(e["touches"]) == {"Noyé un", "Noyé deux", "Lysa"}, e["touches"]

b.apply({"zone_effet": {"nom": "Éclair", "forme": "ligne", "taille": 9, "origine": "Lysa", "vers": [18, 0]}})
e = b.effect
assert all(c[0] == 18 for c in e["cells"]) and len(e["cells"]) == 6 and e["touches"] == ["Noyé un"], (e["cells"], e["touches"])

b.apply({"zone_effet": {"nom": "Vague", "forme": "cube", "taille": 4.5, "centre": [20, 11]}})
assert len(b.effect["cells"]) == 9, len(b.effect["cells"])

b.apply({"zone_effet": None})
assert b.effect is None and b.public()["effet"] is None
b.apply({"zone_effet": {"forme": "sphere", "taille": "beaucoup", "centre": "Lysa"}})     # nonsense from the model must not break the board
assert b.effect is None
b.apply({"zone_effet": {"nom": "x", "forme": "sphere", "taille": 3, "centre": "Lysa"}})
b.apply({"lieu": "grotte"})
assert b.effect is None, "an effect does not follow the party to another place"
print("PASS")
