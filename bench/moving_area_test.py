"""No server needed: lasting spell areas (Alex, 3 Dec 2026: "oui, on doit supporter le bouge"). An area centred on its caster follows
him; Rayon de lune is moved up to 18 m, no farther; a drifting cloud moves 3 m away from its caster at the start of the caster's turn;
an area whose spell has ended is taken off; several areas at once, one per caster and spell; the spell list says how each moves (SRD 5.2.1)."""
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
from server.tactical import Board

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


b = Board(Path("data"), Path("web/art"))
b.reset([{"nom": "Brannoc"}, {"nom": "Lysa"}])
b.apply({"lieu": "taverne", "pions": [{"nom": "Brannoc", "case": [5, 8]}, {"nom": "Lysa", "case": [12, 8]}]})
areas = lambda: {a["nom"]: a for a in b.public()["effets"]}

b.lay_area({"nom": "Esprits gardiens", "forme": "sphere", "taille": 4.5, "centre": "Brannoc"}, "Brannoc")
before = {tuple(c) for c in areas()["Esprits gardiens"]["cells"]}
assert b.move_player("Brannoc", 7, 8)
after = {tuple(c) for c in areas()["Esprits gardiens"]["cells"]}
check("an emanation follows its caster", (5, 8) in before and (8, 8) in after and after == {(x + 2, y) for x, y in before}, f"{sorted(before)[:3]} -> {sorted(after)[:3]}")

b.lay_area({"nom": "Rayon de lune", "forme": "sphere", "taille": 1.5, "centre": [10, 4]}, "Lysa", {"mode": "action", "m": 18.0})
check("several lasting areas at once, each with how it moves", set(areas()) == {"Esprits gardiens", "Rayon de lune"} and areas()["Rayon de lune"]["bouge"] == {"mode": "action", "m": 18.0}
      and areas()["Rayon de lune"]["centre"] == [10, 4], str(list(areas())))
check("Rayon de lune moved up to 18 m (12 squares)", b.move_area("Lysa", "Rayon de lune", [20, 6]) and areas()["Rayon de lune"]["centre"] == [20, 6])
check("not farther", not b.move_area("Lysa", "Rayon de lune", [3, 6]) and areas()["Rayon de lune"]["centre"] == [20, 6])
check("nor by somebody else", not b.move_area("Brannoc", "Rayon de lune", [19, 6]))
check("an emanation is not moved by hand: it goes with its caster", not b.move_area("Brannoc", "Esprits gardiens", [6, 8]))

b.lay_area({"nom": "Nuage mortel", "forme": "sphere", "taille": 6.0, "centre": [7, 3]}, "Brannoc", {"mode": "vent", "m": 3.0})
moved = b.drift("Brannoc")          # Brannoc at [7, 8]: the cloud goes 2 squares farther north
check("a drifting cloud goes 3 m away from its caster at the start of his turn", moved == ["Nuage mortel"] and areas()["Nuage mortel"]["centre"] == [7, 1], str(areas()["Nuage mortel"]["centre"]))
check("not on somebody else's turn", b.drift("Lysa") == [] and areas()["Nuage mortel"]["centre"] == [7, 1])

b.lay_area({"nom": "Rayon de lune", "forme": "sphere", "taille": 1.5, "centre": [4, 4]}, "Lysa", {"mode": "action", "m": 18.0})
check("cast again, it replaces the old one", len([a for a in b.public()["effets"] if a["nom"] == "Rayon de lune"]) == 1 and areas()["Rayon de lune"]["centre"] == [4, 4])
gone = b.prune_areas(lambda caster, spell: spell != "Rayon de lune")
check("an area whose spell has ended is taken off", gone == ["Rayon de lune"] and "Rayon de lune" not in areas())
check("the GM is told what each lasting area touches", "zone de « Esprits gardiens » (Brannoc, dure) : touche" in b.note(), b.note()[-300:])
b.apply({"lieu": "pont_de_corde", "pions": [{"nom": "Brannoc", "case": [0, 7]}]})
check("a new place starts with no lasting area", b.public()["effets"] == [])

spells = {s["en"]: s for s in json.loads(Path("web/spells.json").read_text(encoding="utf-8"))["sorts"]}
check("the spell list says how each area moves (SRD 5.2.1)",
      spells["Moonbeam"].get("zone_bouge") == {"mode": "action", "m": 18.0} and spells["Flaming Sphere"].get("zone_bouge") == {"mode": "bonus", "m": 9.0}
      and spells["Flaming Sphere"].get("zone") == {"forme": "sphere", "taille": 1.5} and spells["Cloudkill"].get("zone_bouge") == {"mode": "vent", "m": 3.0}
      and spells["Conjure Animals"].get("zone_bouge") == {"mode": "avec", "m": 9.0} and "zone_bouge" not in spells["Insect Plague"],
      str({k: spells[k].get("zone_bouge") for k in ("Moonbeam", "Flaming Sphere", "Cloudkill", "Conjure Animals", "Insect Plague")}))
print(f"RESULT {'PASS' if all(results.values()) else 'FAIL'} {sum(results.values())}/{len(results)}")
