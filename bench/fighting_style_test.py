"""Fighting Styles on the sheet (DND-pu6, Alex 14 Dec 2026, online: numegonov « n'a pas compté sa capacité archerie pour ajouter deux
points », chosen aloud at creation and never written). No server, no network, no model.
- server/styles.py reads the styles as the creation writes them, and keeps Archery's +2 in a ranged weapon's stored bonus, never twice;
- the lists agree: creation, the table's feats, the free (SRD) list, the class levels that bring a style;
- the background assistant (/api/historique-perso) sends back the style and the other choices the player said, only from the lists.
Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
"""
import asyncio
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import server.app as app  # noqa: E402
from server import content, styles  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


RANGER = {"nom": "Numegonov", "classe": "Rôdeur", "niveau": 2, "maitrise": 2,
          "modificateurs": {"FOR": 0, "DEX": 3, "CON": 1, "INT": 0, "SAG": 3, "CHA": -1},
          "attaques": [{"nom": "Mousquet", "bonus": "+5", "degats": "1d12+3 perforant"}, {"nom": "Cimeterre", "bonus": "+5", "degats": "1d6+3 tranchant"},
                       {"nom": "Arc court +1", "bonus": "+6", "degats": "1d6+4 perforant"}, {"nom": "Dague", "bonus": "+5", "degats": "1d4+3 perforant"}],
          "capacites": "Rôdeur niveau 2 : Incantation, Ennemi juré, Bottes d'arme, Explorateur habile, Style de combat",
          "capacites_liste": [{"nom": "Style de combat", "effet": "un don de style de combat au choix (Défense, Archerie, Duel…)", "origine": "Rôdeur", "auto": True}]}

# 1. reading the styles
s = copy.deepcopy(RANGER)
check("the class feature « Style de combat » and its text naming styles are not a style", styles.of(s) == [], str(styles.of(s)))
s["capacites"] += "\nArcherie (style de combat)"
check("« Archerie (style de combat) » (the creation's line) is Archery", styles.of(s) == ["Archerie"])
check("« Style de combat : Duel » is Dueling", styles.of({"capacites": "Style de combat : Duel"}) == ["Duel"])
check("« Défense sans armure » is not the Defense style", styles.of({"capacites": "Défense sans armure : 10 + DEX + CON"}) == [])
check("a style wanted for a later level is not the character's yet", styles.of({"capacites": "Style de combat (choix dit pour le niveau 2) : Archerie"}) == [])
check("a card of capacites_liste counts (a sheet fixed by hand)", styles.of({"capacites_liste": [{"nom": "Archerie", "effet": "", "origine": "style de combat"}]}) == ["Archerie"])

# 2. settle: Archery in the stored bonus of ranged weapons only, never twice
s = copy.deepcopy(RANGER)
s["capacites"] += "\nArcherie (style de combat)"
changed = styles.settle(s, app.weapon_of)
bonus = {a["nom"]: a["bonus"] for a in s["attaques"]}
check("the musket goes from +5 to +7 (DEX 3 + proficiency 2 + Archery 2)", changed and bonus["Mousquet"] == "+7", str(bonus))
check("a magic bow +1 at its plain +6 goes to +8", bonus["Arc court +1"] == "+8", str(bonus))
check("melee weapons and a thrown dagger (a melee weapon) keep their bonus", bonus["Cimeterre"] == "+5" and bonus["Dague"] == "+5", str(bonus))
again = styles.settle(s, app.weapon_of)
check("settled twice: nothing more (never +4)", not again and s["attaques"][0]["bonus"] == "+7", str(s["attaques"][0]))
hand = copy.deepcopy(RANGER)          # numegonov's sheet as fixed by hand on 14 Dec: the card only, the musket at +7
hand["capacites_liste"].append({"nom": "Archerie", "effet": "", "origine": "style de combat", "auto": False})
hand["attaques"][0]["bonus"] = "+7"
styles.settle(hand, app.weapon_of)
check("a bonus already raised by hand stays +7", hand["attaques"][0]["bonus"] == "+7", str(hand["attaques"][0]))
check("the card added by hand gets its line in the features, so the form's next save keeps it", "Archerie (style de combat)" in hand["capacites"], hand["capacites"][-60:])
odd = copy.deepcopy(RANGER)
odd["capacites"] += "\nArcherie (style de combat)"
odd["attaques"][0]["bonus"] = "+9"
styles.settle(odd, app.weapon_of)
check("a bonus the player set to something else is left alone", odd["attaques"][0]["bonus"] == "+9")
none = copy.deepcopy(RANGER)
check("no style: nothing changes", not styles.settle(none, app.weapon_of) and none == RANGER)
pf2 = dict(copy.deepcopy(RANGER), systeme="pf2", capacites="Archerie (style de combat)")
check("a Pathfinder sheet is never touched", not styles.settle(pf2, app.weapon_of))

# 3. write_sheet settles what it writes
tmp = ROOT / "runtime" / "test" / "fighting_style_tmp.json"
tmp.parent.mkdir(parents=True, exist_ok=True)
w = copy.deepcopy(RANGER)
w["capacites"] += "\nArcherie (style de combat)"
app.write_sheet(tmp, w)
check("a sheet written by the server carries the +2", json.loads(tmp.read_text(encoding="utf-8"))["attaques"][0]["bonus"] == "+7")
tmp.unlink()

# 4. the lists agree
creation = json.loads((ROOT / "web" / "creation.json").read_text(encoding="utf-8"))
offered = next(c for c in creation["classes"]["Guerrier"]["niveau1"]["choix"] if c["id"] == "style_de_combat")["options"]
opts = json.loads((ROOT / "web" / "options.json").read_text(encoding="utf-8"))
group = next(g for g in opts["dons"] if g["groupe"] == "Style de combat")["noms"]
check("creation, the table's feats and server/styles.py name the same ten styles", sorted(offered) == sorted(group) == sorted(styles.STYLES), str(offered))
free = [n for n in content.options(opts)["dons"] if n["groupe"] == "Style de combat"][0]["noms"]
check("a free (SRD) table offers the SRD's four only", sorted(free) == sorted(["Archerie", "Défense", "Combat aux armes à deux mains", "Combat à deux armes"]), str(free))
levels = json.loads((ROOT / "web" / "class_levels.json").read_text(encoding="utf-8"))["classes"]
brings = sorted((c, int(l)) for c, rows in levels.items() for l, r in rows.items() if "Style de combat" in r.get("capacites", []))
check("the levels that bring a style: Fighter 1, Paladin 2, Ranger 2 (SRD 5.2.1)", brings == [("Guerrier", 1), ("Paladin", 2), ("Rôdeur", 2)], str(brings))
fr = json.loads((ROOT / "web" / "l10n" / "fr.json").read_text(encoding="utf-8"))
en = json.loads((ROOT / "web" / "l10n" / "en.json").read_text(encoding="utf-8"))
import re  # noqa: E402
keys = ["style_desc." + re.sub(r"[^a-z]+", "_", app.rules.fold(n)) for n in styles.STYLES]
check("every style has its one-line effect in French and in English", all(k in fr and k in en for k in keys), str([k for k in keys if k not in fr or k not in en]))

# 5. the background assistant keeps every choice said aloud
said = {}


async def fake_brain(prompt, text, **kw):
    said["prompt"], said["text"] = prompt, text
    return json.dumps({"nom": "Chasseur", "resume": "Tu as traqué le gibier.", "caracteristiques": ["DEX", "SAG", "CON"], "don": "Doué",
                       "competences": ["Survie", "Nature"], "outil": "Outils de bricolage", "style_de_combat": "archerie",
                       "competences_classe": ["Perception", "Voler"], "autres": ["veut un mousquet", ""]})

app.brain_ask = fake_brain
got = asyncio.run(app.own_background({"texte": "un chasseur des collines, je prends le style Archerie et je veux être bon en Perception", "classe": "Rôdeur",
                                       "listes": {"dons": ["Doué", "Vigilant"], "outils": ["Outils de bricolage"], "styles": ["Archerie", "Défense", "Duel"]}}))
check("the assistant is asked for the style among the table's styles", "style_de_combat" in said["prompt"] and "Archerie, Défense, Duel" in said["prompt"], said["prompt"][-400:])
check("the style said comes back under the table's own name", got.get("style_de_combat") == "Archerie", str(got))
check("the class skills said come back, only real skills", got.get("competences_classe") == ["Perception"], str(got.get("competences_classe")))
check("other choices said are kept as short lines", got.get("autres") == ["veut un mousquet"], str(got.get("autres")))
got = asyncio.run(app.own_background({"texte": "un chasseur", "classe": "Rôdeur", "listes": {"dons": ["Doué"], "outils": ["Outils de bricolage"], "styles": ["Défense"]}}))
check("a style the table does not allow is not sent back", got.get("style_de_combat") is None, str(got.get("style_de_combat")))

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
