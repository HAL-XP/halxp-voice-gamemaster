"""Checks web/creation.json, the data of the guided level-1 character creation (no server).

Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
The expected numbers are hard-coded from the books (line numbers of the extracted texts in comments).
"""
import itertools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
fails = 0


def check(ok, msg):
    global fails
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails += 1


def load(name):
    return json.loads((WEB / name).read_text(encoding="utf-8"))


try:
    cr = load("creation.json")
    check(True, "creation.json loads as UTF-8 JSON")
except Exception as e:  # noqa: BLE001
    print(f"FAIL creation.json does not load: {e}")
    print("RESULT FAIL")
    sys.exit(1)

opts = load("options.json")
equip = {i["nom"] for i in load("equipment.json")["objets"]}
origins = load("origins.json")
spell_names = {s["nom"] for s in load("spells.json")["sorts"]}
app = (WEB / "app.js").read_text(encoding="utf-8")
m = re.search(r"const SKILL_AB = \{(.*?)\};", app, re.S)
SKILLS = set(re.findall(r"([A-Za-zÀ-ÿ]+):\s*\"(?:FOR|DEX|CON|INT|SAG|CHA)\"", m.group(1))) if m else set()
check(len(SKILLS) == 18, f"SKILL_AB read from app.js: {len(SKILLS)} skills")
ABS = {"FOR", "DEX", "CON", "INT", "SAG", "CHA"}

# --- every class and species of options.json is present
opt_classes = [c["nom"] for c in opts["classes"]]
opt_species = [e["nom"] for e in opts["especes"]]
check(set(opt_classes) == set(cr["classes"]), f"the {len(opt_classes)} classes of options.json, no more: {sorted(set(opt_classes) ^ set(cr['classes'])) or 'ok'}")
check(set(opt_species) == set(cr["especes"]), f"the {len(opt_species)} species of options.json, no more: {sorted(set(opt_species) ^ set(cr['especes'])) or 'ok'}")

# --- point buy (SRD 5.2.1 l. 2354-2381) and standard array (l. 2349-2350)
pb = cr["point_buy"]
cost = {int(k): v for k, v in pb["cost"].items()}
check(pb["budget"] == 27 and pb["min"] == 8 and pb["max"] == 15, "point buy: 27 points, scores 8 to 15")
check(cost == {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}, "point buy costs as the SRD table (14 costs 7, 15 costs 9)")
check(6 * cost[15] > pb["budget"], "six 15s are impossible within 27 points")
check(sum(cost[s] for s in cr["standard_array"]) == pb["budget"], "the standard array costs exactly 27 points")
check(cr["standard_array"] == [15, 14, 13, 12, 10, 8], "standard array 15 14 13 12 10 8")
check(not any(sum(cost[s] for s in combo) <= 27 and combo.count(15) >= 3 and min(combo) >= 13 for combo in itertools.combinations_with_replacement(range(8, 16), 6)),
      "no spread with three 15s and nothing under 13 fits 27 points")
check(cr["max_level1"] == pb["max"] + 2 == 17, "max at level 1 = 15 + 2 = 17 (SRD l. 2484-2488)")
check("2" in cr["background_bonus"] and "1" in cr["background_bonus"] and "20" in cr["background_bonus"], "background bonus text names +2/+1, +1 x3, cap 20")
check(set(cr["correspondance_competences"].values()) <= SKILLS, "skill mapping targets are SKILL_AB names")
bad_bg = [(n, s) for n, b in origins["historiques"].items() for s in b["competences"]
          if cr["correspondance_competences"].get(s, s) not in SKILLS]
check(not bad_bg, f"every background skill of origins.json maps to a sheet skill: {bad_bg or 'ok'}")

# --- classes
# Expected skill counts and lists read in the books:
EXPECTED = {
    # SRD 5.2.1 l. 3536-3539: Choose 2: Animal Handling, Athletics, Intimidation, Nature, Perception, Survival
    "Barbare": (2, {"Dressage", "Athlétisme", "Intimidation", "Nature", "Perception", "Survie"}),
    # SRD 5.2.1 l. 3924-3926: Choose any 3 skills
    "Barde": (3, SKILLS),
    # SRD 5.2.1 l. 4929-4932: Choose 2: History, Insight, Medicine, Persuasion, Religion
    "Clerc": (2, {"Histoire", "Perspicacité", "Médecine", "Persuasion", "Religion"}),
    # SRD 5.2.1 l. 5902-5905: Choose 2 of 8
    "Druide": (2, {"Dressage", "Arcanes", "Perspicacité", "Médecine", "Nature", "Perception", "Religion", "Survie"}),
    # SRD 5.2.1 l. 7054-7057: Choose 2 of 9
    "Guerrier": (2, {"Acrobaties", "Dressage", "Athlétisme", "Histoire", "Perspicacité", "Intimidation", "Persuasion", "Perception", "Survie"}),
    # SRD 5.2.1 l. 7346-7348: Choose 2 of 6
    "Moine": (2, {"Acrobaties", "Athlétisme", "Histoire", "Perspicacité", "Religion", "Discrétion"}),
    # SRD 5.2.1 l. 7766-7768: Choose 2 of 6
    "Paladin": (2, {"Athlétisme", "Perspicacité", "Intimidation", "Médecine", "Persuasion", "Religion"}),
    # SRD 5.2.1 l. 8445-8448: Choose 3 of 8
    "Rôdeur": (3, {"Dressage", "Athlétisme", "Perspicacité", "Investigation", "Nature", "Perception", "Discrétion", "Survie"}),
    # SRD 5.2.1 l. 9079-9083: Choose 4 of 10
    "Roublard": (4, {"Acrobaties", "Athlétisme", "Tromperie", "Perspicacité", "Intimidation", "Investigation", "Perception", "Persuasion", "Escamotage", "Discrétion"}),
    # SRD 5.2.1 l. 9415-9417: Choose 2 of 6
    "Ensorceleur": (2, {"Arcanes", "Tromperie", "Perspicacité", "Intimidation", "Persuasion", "Religion"}),
    # SRD 5.2.1 l. 10569-10571: Choose 2 of 7
    "Occultiste": (2, {"Arcanes", "Tromperie", "Histoire", "Intimidation", "Investigation", "Nature", "Religion"}),
    # SRD 5.2.1 l. 11499-11501: Choose 2 of 7
    "Magicien": (2, {"Arcanes", "Histoire", "Perspicacité", "Investigation", "Médecine", "Nature", "Religion"}),
    # Forge of the Artificer l. 269-270: Choose 2 of 7
    "Artificier": (2, {"Arcanes", "Histoire", "Investigation", "Médecine", "Nature", "Perception", "Escamotage"}),
}
# Level-1 spell numbers (cantrips, prepared, level-1 slots): SRD Spellcasting features and Features tables
# (Bard l. 4313-4330, Wizard l. 11533 + table, Warlock l. 10630-10660) and Forge of the Artificer l. 318-338.
SPELLS1 = {"Barde": (2, 4, 2), "Clerc": (3, 4, 2), "Druide": (2, 4, 2), "Ensorceleur": (4, 2, 2), "Occultiste": (2, 2, 1),
           "Magicien": (3, 4, 2), "Paladin": (0, 2, 2), "Rôdeur": (0, 2, 2), "Artificier": (2, 2, 2),
           "Barbare": (0, 0, 0), "Guerrier": (0, 0, 0), "Moine": (0, 0, 0), "Roublard": (0, 0, 0)}
# Weapon Mastery counts: Barbarian l. 3741 (two), Fighter l. 7221 (three), Paladin l. 8083, Ranger l. 8532, Rogue l. 9146 (two)
MASTERY = {"Barbare": 2, "Guerrier": 3, "Paladin": 2, "Rôdeur": 2, "Roublard": 2}
# Starting gold of the all-gold option: SRD Core Traits tables, Forge l. 284
GOLD = {"Barbare": 75, "Barde": 90, "Clerc": 110, "Druide": 50, "Guerrier": 155, "Moine": 50, "Paladin": 150, "Rôdeur": 150,
        "Roublard": 100, "Ensorceleur": 50, "Occultiste": 100, "Magicien": 55, "Artificier": 150}
REQUIRED_CHOICE = {"Guerrier": "style_de_combat", "Clerc": "ordre_divin", "Druide": "ordre_primitif", "Occultiste": "invocations",
                   "Roublard": "expertise", "Magicien": "grimoire", "Barde": "instruments", "Moine": "outil", "Artificier": "outil_artisan"}
fs_feats = next(g["noms"] for g in opts["dons"] if g["groupe"] == "Style de combat")
manq = set(cr.get("manquants", []))
saves = {c["nom"]: c for c in opts["classes"]}

for name, c in cr["classes"].items():
    comp = c["competences"]
    ok_names = set(comp["liste"]) <= SKILLS
    check(ok_names, f"{name}: class skills are sheet names")
    n, lst = EXPECTED[name]
    check(comp["nombre"] == n and set(comp["liste"]) == lst, f"{name}: choose {n} skills from the book's list ({len(lst)})")
    n1 = c["niveau1"]
    exp = SPELLS1[name]
    got = (n1["sorts_mineurs"], n1["sorts_prepares"], n1["emplacements"].get("1", 0))
    check(got == exp, f"{name}: level 1 cantrips/prepared/slots {got} == {exp}")
    cl = load("class_levels.json")["classes"][name]["1"]["emplacements"]
    check({k: v for k, v in n1["emplacements"].items()} == cl, f"{name}: slots agree with class_levels.json")
    ids = {ch["id"]: ch for ch in n1["choix"]}
    if name in MASTERY:
        check(ids.get("bottes", {}).get("nombre") == MASTERY[name], f"{name}: {MASTERY[name]} weapon masteries")
    else:
        check("bottes" not in ids, f"{name}: no weapon mastery at level 1")
    if name in REQUIRED_CHOICE:
        check(REQUIRED_CHOICE[name] in ids, f"{name}: level-1 choice '{REQUIRED_CHOICE[name]}' present")
    for ch in n1["choix"]:
        check(bool(ch.get("options")) and ch.get("nombre", 0) >= 1, f"{name}: choice '{ch['id']}' has options and a count")
    check(set(c["caracteristique_principale"]) <= ABS and c["caracteristique_principale"], f"{name}: primary ability codes")
    check(c["sous_classe_niveau"] == 3, f"{name}: subclass at level 3")
    eq = c["equipement"]
    gold_only = [k for k, v in eq.items() if "objets" not in v]
    check(len(gold_only) == 1 and eq[gold_only[0]]["po"] == GOLD[name], f"{name}: all-gold option {GOLD[name]} po")
    for k, v in eq.items():
        for o in v.get("objets", []) + list(v.get("quantites", {})):
            check(o in equip, f"{name} {k}: '{o}' exists in equipment.json")
        for o in v.get("objets_manquants", []):
            check(o in manq and o not in equip, f"{name} {k}: '{o}' listed in manquants")
        for co in v.get("choix_objet", []):
            check(co["options"] and all(o in equip for o in co["options"]), f"{name} {k}: item choice '{co['nom']}' names equipment.json items")
    if "repartition_conseillee" in c:
        r = c["repartition_conseillee"]
        check(sorted(r.values(), reverse=True) == cr["standard_array"] and set(r) == ABS, f"{name}: advised spread is the standard array")
        best = max(r, key=r.get)
        check(best in c["caracteristique_principale"], f"{name}: advised 15 goes to a primary ability ({best})")

# specific level-1 options
g = cr["classes"]
check(set(ids_ := next(ch for ch in g["Guerrier"]["niveau1"]["choix"] if ch["id"] == "style_de_combat")["options"]) == set(fs_feats) and len(ids_) == 10,
      "Fighter: the 10 Fighting Style feats of options.json (PHB 2024 l. 19195-19254)")
inv = next(ch for ch in g["Occultiste"]["niveau1"]["choix"] if ch["id"] == "invocations")
check(inv["nombre"] == 1 and set(inv["options"]) == {"Armure d'ombres", "Esprit occulte", "Pacte de la chaîne", "Pacte de la lame", "Pacte du grimoire"},
      "Warlock: one invocation among the five without prerequisite (SRD l. 10911-11104)")
check(next(ch for ch in g["Roublard"]["niveau1"]["choix"] if ch["id"] == "expertise")["nombre"] == 2, "Rogue: Expertise in 2 skills (SRD l. 9115-9117)")
check(next(ch for ch in g["Magicien"]["niveau1"]["choix"] if ch["id"] == "grimoire")["nombre"] == 6, "Wizard: six level 1 spells in the spellbook (SRD l. 11878)")
check(next(ch for ch in g["Barde"]["niveau1"]["choix"] if ch["id"] == "instruments")["nombre"] == 3, "Bard: three musical instruments (SRD l. 3928-3929)")
check(g["Guerrier"]["equipement"]["A"]["quantites"].get("Javeline") == 8 and g["Barbare"]["equipement"]["A"]["quantites"].get("Hachette") == 4,
      "quantities: Fighter 8 javelins, Barbarian 4 handaxes")
check("Commun" in cr["langues"]["standard"] and len(cr["langues"]["standard"]) == 10, "10 standard languages, Common included (SRD l. 2290-2312)")

# --- species
SPEED = {"Drakéide": 9, "Elfe": 9, "Gnome": 9, "Goliath": 10.5, "Halfelin": 9, "Humain": 9, "Nain": 9, "Orc": 9, "Tieffelin": 9}  # SRD l. 12875-13158
SIZE = {"Gnome": "Petite", "Halfelin": "Petite", "Humain": ["Moyenne", "Petite"], "Tieffelin": ["Moyenne", "Petite"], "Nain": "Moyenne",
        "Kalashtar": "Moyenne", "Changelin": ["Moyenne", "Petite"], "Aasimar": ["Moyenne", "Petite"]}  # SRD l. 12999-13156, Forge l. 2177-2202, PHB l. 17567
MUST_CHOOSE = {"Drakéide": "ascendance", "Elfe": "lignage", "Gnome": "lignage", "Goliath": "ascendance", "Tieffelin": "heritage",
               "Humain": "don_origine", "Changelin": "competence", "Féral": "forme_bestiale", "Forgelier": "outil"}
origin_feats = next(gr["noms"] for gr in opts["dons"] if gr["groupe"] == "Don d'origine")
for name, e in cr["especes"].items():
    if e.get("a_verifier"):
        check("note" in e, f"{name}: marked à vérifier, with a note")
        continue
    check(e["vitesse"] == next(o["vitesse"] for o in opts["especes"] if o["nom"] == name), f"{name}: speed {e['vitesse']} m agrees with options.json")
    if name in SPEED:
        check(e["vitesse"] == SPEED[name], f"{name}: speed from the SRD")
    if name in SIZE:
        check(e["taille"] == SIZE[name], f"{name}: size {SIZE[name]}")
    t = e["taille"] if isinstance(e["taille"], list) else [e["taille"]]
    check(set(t) <= {"Moyenne", "Petite"}, f"{name}: size words")
    check(set(e["competences_fixes"]) <= SKILLS, f"{name}: fixed skills are sheet names")
    for ch in e["choix"]:
        opts_ = ch.get("options")
        check(bool(opts_), f"{name}: choice '{ch['id']}' has non-empty options")
        if ch["id"] == "competence" and isinstance(opts_, list):
            check(set(opts_) <= SKILLS, f"{name}: skill options are sheet names")
        if ch["id"] == "don_origine":
            check(set(opts_) == set(origin_feats), f"{name}: origin feats = options.json Don d'origine")
        if ch["id"] == "carac_incantation":
            check(set(opts_) == {"INT", "SAG", "CHA"}, f"{name}: spellcasting ability INT/SAG/CHA")
        if "details" in ch:
            check(set(ch["details"]) == set(opts_), f"{name}: every option of '{ch['id']}' has its detail")
    if name in MUST_CHOOSE:
        check(MUST_CHOOSE[name] in {ch["id"] for ch in e["choix"]}, f"{name}: creation choice '{MUST_CHOOSE[name]}'")
dr = next(ch for ch in cr["especes"]["Drakéide"]["choix"] if ch["id"] == "ascendance")
check(len(dr["options"]) == 10, "Dragonborn: 10 dragon ancestors (SRD l. 12885-12905)")
check(len(next(ch for ch in cr["especes"]["Goliath"]["choix"] if ch["id"] == "ascendance")["options"]) == 6, "Goliath: 6 giant ancestries (SRD l. 13041-13090)")
check(next(ch for ch in cr["especes"]["Changelin"]["choix"] if ch["id"] == "competence")["nombre"] == 2, "Changeling: 2 skills of 5 (Forge l. 2180)")
# spell names quoted in species details exist in spells.json
quoted = {"Lumières dansantes", "Prestidigitation", "Druidisme", "Illusion mineure", "Réparation", "Bouffée de poison", "Contact glacial", "Trait de feu"}
check(quoted <= spell_names, "spell names used in lineage details exist in spells.json")

# --- manquants really are missing
check(all(x not in equip for x in manq), f"manquants are absent from equipment.json: {sorted(manq)}")

print("RESULT " + ("PASS" if fails == 0 else "FAIL"))
sys.exit(0 if fails == 0 else 1)
