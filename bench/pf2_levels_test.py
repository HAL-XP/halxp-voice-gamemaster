"""Pathfinder 2e, every class from level 1 to 20 through the screen's own level-up (web/pf2.js applyLevel, run in node), the sheets
checked against the rules (DND-1w1w, the Pathfinder twin of bench/levels_test.py):
- each class with each of its level-1 choices that changes numbers (cleric doctrines, the ruffian racket, a wizard's school or not);
- proficiency ranks at milestone levels, written here from the Player Core text (class features pp. 108-200, doctrines p. 112,
  rackets p. 166), not from data/pf2/mecanique.json: the mechanics file is what is tested;
- attribute boosts at 5, 10, 15, 20 (four each, partial above +4); skill increases never past expert before 7 nor master before 15;
- the feats each level of the class table gives, of the right kind and level; class features of the level written on the sheet in French;
- spell slots per rank (the classes' Spells per Day tables, pp. 109 and 193), the school's curriculum slot, the divine font 4/5/6,
  cantrips 5 (+1 curriculum), focus spells and the focus pool (p. 298).
Usage: python bench/pf2_levels_test.py"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "pf2"
results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    if not ok or "--verbose" in sys.argv:
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


HARNESS = r"""
const fs = require("fs");
global.window = {};
global.fold = s => String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
global.signed = n => (n >= 0 ? "+" : "") + n;
global.state = {};
eval(fs.readFileSync(process.argv[2], "utf8"));
const pf2 = window.pf2, input = JSON.parse(fs.readFileSync(0, "utf8"));
const { classes, feats, spells, cases } = input;
const SKILLS = ["Acrobatie", "Arcanes", "Athlétisme", "Artisanat", "Supercherie", "Diplomatie", "Intimidation", "Connaissance", "Médecine", "Nature", "Occultisme", "Représentation", "Religion", "Société", "Discrétion", "Survie", "Larcin"];
const out = [];
for (const k of cases) {
  const klass = classes.find(c => c.id === k.classe);
  const choix = {};
  for (const [g, en] of Object.entries(k.choix)) choix[g] = klass.choix[g].options[en].nom;
  const p = { classe_id: klass.id, ascendance_id: "human", pv_ascendance: 8, pv_classe: klass.pv_par_niveau, choix, carac_cle: klass.carac_cle[0],
    competences: { [SKILLS[0]]: 1, [SKILLS[1]]: 1, [SKILLS[2]]: 1 }, dons: [],
    armes: [{ nom: "Épée longue", de: "1d8", type: "tranchants", categorie: "martial", groupe: "Sword", rang: 0 }, { nom: "Dague", de: "1d4", type: "perforants", categorie: "simple", groupe: "Knife", rang: 0, finesse: true },
      { nom: "Poing", de: "1d4", type: "contondants", categorie: "unarmed", groupe: "Brawling", rang: 0 }],
    armure: { nom: "Armure de cuir", ca: 1, dex_max: 4, categorie: "light", rang: 0 } };
  p.choix_en = { ...k.choix };
  pf2.initialRanks(p, klass);
  let c = { nom: "Test", niveau: 1, modificateurs: k.mods || { FOR: 3, DEX: 2, CON: 2, INT: 1, SAG: 1, CHA: 0 }, pf2: p, capacites: "" };
  const caster = !!klass.mecanique.sorts;
  if (caster) {
    const focus = k.domaine ? [spells.find(s => s.en === k.domaine)] : pf2.focusSpells(klass, p, "initial", spells);
    c.sort_carac = klass.mecanique.sorts.carac; c.emplacements = pf2.slotsAt(klass, p, 1);
    c.sorts_connus = focus.filter(Boolean).map(s => ({ nom: s.nom, niveau: s.rang, focalise: true }));
    if (focus.length) p.focalisation_max = focus.length;
    const font = pf2.fontOf(klass, p, 1, spells); if (font) p.source_divine = font;
  }
  if (klass.mecanique.sorts?.spontane) c.spontane = true;
  if (p.tradition) c.tradition = p.tradition;
  pf2.applyGrants(c, klass, spells, feats, x => ":");          // DND-hep8: the feats, focus spells and spells level 1 gives by name (muse, order, patron, hexes)
  pf2.derive(c);
  const levels = [JSON.parse(JSON.stringify({ c, cantrips: caster ? pf2.cantripsAt(klass, p) : 0 }))];
  for (let to = 2; to <= 20; to++) {
    const plan = pf2.levelPlan(c, klass, to, spells), g = plan.g, q = c.pf2;
    const pick = { boosts: [], sorts: [] };
    if (g.skillIncrease) pick.skill = SKILLS.find(s => ((q.competences || {})[s] || 0) < pf2.skillMax(to));
    if (g.boosts) pick.boosts = ["FOR", "DEX", "CON", "SAG"];
    const have = new Set((q.dons || []).map(d => d.nom));
    const first = f => feats.find(x => x.niveau <= to && f(x) && !have.has(x.nom) && !x.a_traduire);
    if (g.ancestryFeat) pick.donAscendance = first(x => x.type === "human");
    if (g.classFeat) pick.donClasse = (k.advanced && to === 8 && feats.find(x => x.en === k.advanced)) || ((k.feats || {})[to] && feats.find(x => x.en === k.feats[to])) || first(x => x.type === klass.id);
    const fc = pick.donClasse ? pf2.focusChoices(klass, pick.donClasse, spells).filter(x => !(c.sorts_connus || []).some(s => s.nom === x.nom)) : [];
    if (fc.length) pick.focusChoice = fc[0];          // a warden spell of its tier, a witch's lesson
    if (g.skillFeat) pick.donCompetence = first(x => x.type === "competence");
    if (g.generalFeat) pick.donGeneral = first(x => x.type === "general" || x.type === "competence");
    if (plan.groups.length) pick.groupe = "Sword";
    if (pick.donClasse && pick.donClasse.en === "Advanced Domain") pick.focus = spells.find(s => s.focalise && s.domaine_en === (spells.find(x => x.en === k.domaine) || {}).domaine_en && s.palier === "avance");
    const known = new Set((c.sorts_connus || []).map(s => s.nom));
    const pool = spells.filter(s => (s.traditions || []).includes(klass.mecanique.sorts?.tradition || q.tradition) && !s.tour_de_magie && !s.focalise && !known.has(s.nom) && !s.a_traduire && s.rang <= Math.max(...Object.keys(plan.slotsNew).map(Number).filter(r => r < 10), 0));
    pick.sorts = plan.spontane ? plan.owed.flatMap(([r, n]) => pool.filter(s => s.rang === r).slice(0, n))          // a bard: a spell of each new slot's rank
      : pool.sort((a, b) => b.rang - a.rang).slice(0, plan.spellCount);
    c = pf2.applyLevel(c, klass, to, pick, spells, x => ":");
    levels.push({ c, pick: { feats: [pick.donAscendance, pick.donClasse, pick.donCompetence, pick.donGeneral].filter(Boolean).map(f => [f.en, f.type, f.niveau]), skill: pick.skill,
      sorts: pick.sorts.length, owed: plan.spellCount }, gains: g, cantrips: caster ? pf2.cantripsAt(klass, c.pf2) : 0 });
  }
  out.push({ name: k.name, levels });
}
process.stdout.write(JSON.stringify(out));
"""

classes = json.loads((DATA / "classes.json").read_text(encoding="utf-8"))
feats = json.loads((DATA / "dons.json").read_text(encoding="utf-8"))
spells = json.loads((DATA / "sorts.json").read_text(encoding="utf-8"))
first_domain = next(s["en"] for s in spells if s.get("focalise") and s.get("classe") == "cleric" and s.get("palier") == "initial")
CASES = [
    {"name": "fighter", "classe": "fighter", "choix": {}},
    {"name": "cleric cloistered", "classe": "cleric", "choix": {"doctrine": "Cloistered Cleric", "divine font": "Healing Font"}, "domaine": first_domain, "advanced": "Advanced Domain"},
    {"name": "cleric warpriest", "classe": "cleric", "choix": {"doctrine": "Warpriest", "divine font": "Harmful Font"}},
    {"name": "rogue thief", "classe": "rogue", "choix": {"racket": "Thief"}, "mods": {"FOR": 1, "DEX": 4, "CON": 2, "INT": 1, "SAG": 1, "CHA": 0}},
    {"name": "rogue ruffian", "classe": "rogue", "choix": {"racket": "Ruffian"}},
    {"name": "wizard battle", "classe": "wizard", "choix": {"arcane school": "School of Battle Magic", "arcane thesis": "Spell Blending"}, "advanced": "Advanced School Spell"},
    {"name": "wizard unified", "classe": "wizard", "choix": {"arcane school": "School of Unified Magical Theory", "arcane thesis": "Staff Nexus"}},
    # DND-hep8: the other four classes of the Player Core, each with its main choices
    {"name": "bard warrior", "classe": "bard", "choix": {"muse": "Warrior"}, "feats": {2: "Hymn of Healing"}, "mods": {"FOR": 1, "DEX": 2, "CON": 2, "INT": 0, "SAG": 1, "CHA": 4}},
    {"name": "bard maestro", "classe": "bard", "choix": {"muse": "Maestro"}, "mods": {"FOR": 0, "DEX": 2, "CON": 2, "INT": 1, "SAG": 1, "CHA": 4}},
    {"name": "bard enigma", "classe": "bard", "choix": {"muse": "Enigma"}},
    {"name": "bard polymath", "classe": "bard", "choix": {"muse": "Polymath"}},
    {"name": "druid storm", "classe": "druid", "choix": {"druidic order": "Storm", "voice of nature": "Animal Empathy"}, "feats": {8: "Wind Caller", 18: "Invoke Disaster"}, "mods": {"FOR": 1, "DEX": 2, "CON": 2, "INT": 0, "SAG": 4, "CHA": 1}},
    {"name": "druid untamed", "classe": "druid", "choix": {"druidic order": "Untamed", "voice of nature": "Plant Empathy"}},
    {"name": "druid animal", "classe": "druid", "choix": {"druidic order": "Animal", "voice of nature": "Animal Empathy"}},
    {"name": "druid leaf", "classe": "druid", "choix": {"druidic order": "Leaf", "voice of nature": "Plant Empathy"}},
    {"name": "ranger precision", "classe": "ranger", "choix": {"hunter's edge": "Precision"}, "feats": {2: "Initiate Warden"}, "mods": {"FOR": 1, "DEX": 4, "CON": 2, "INT": 0, "SAG": 2, "CHA": 0}},
    {"name": "ranger flurry", "classe": "ranger", "choix": {"hunter's edge": "Flurry"}},
    {"name": "ranger outwit", "classe": "ranger", "choix": {"hunter's edge": "Outwit"}},
    {"name": "witch resentment", "classe": "witch", "choix": {"patron": "The Resentment", "witch hex": "Patron's Puppet"}, "feats": {2: "Basic Lesson", 4: "Cackle"}, "mods": {"FOR": 0, "DEX": 2, "CON": 2, "INT": 4, "SAG": 1, "CHA": 1}},
    {"name": "witch flamekeeper", "classe": "witch", "choix": {"patron": "Faith's Flamekeeper", "witch hex": "Phase Familiar"}},
    {"name": "witch inscribed", "classe": "witch", "choix": {"patron": "The Inscribed One", "witch hex": "Patron's Puppet"}},
    {"name": "witch snow", "classe": "witch", "choix": {"patron": "Silence in Snow", "witch hex": "Phase Familiar"}},
    {"name": "witch threads", "classe": "witch", "choix": {"patron": "Spinner of Threads", "witch hex": "Patron's Puppet"}},
    {"name": "witch shadow", "classe": "witch", "choix": {"patron": "Starless Shadow", "witch hex": "Phase Familiar"}},
    {"name": "witch steward", "classe": "witch", "choix": {"patron": "Wilding Steward", "witch hex": "Patron's Puppet"}},
]
harness = ROOT / "runtime" / "test" / "pf2_levels_harness.js"
harness.parent.mkdir(parents=True, exist_ok=True)
harness.write_text(HARNESS, encoding="utf-8")
run = subprocess.run(["node", str(harness), str(ROOT / "web" / "pf2.js")], input=json.dumps({"classes": classes, "feats": feats, "spells": spells, "cases": CASES}),
                     capture_output=True, text=True, encoding="utf-8", timeout=120)
if run.returncode:
    print("FAIL the level-up in node —", run.stderr[-2000:])
    sys.exit(1)
runs = {r["name"]: r["levels"] for r in json.loads(run.stdout)}

# ---- the ranks of the Player Core, by milestone (rank 0-4) ----
S, M, U, A = "simple", "martial", "unarmed", "advanced"
EXPECT = {          # name: {level: {"perception", "vigueur", "reflexes", "volonte", "classe", "sorts", "armes": {...}, "armures": {...}}}
    "fighter": {1: {"perception": 2, "vigueur": 2, "reflexes": 2, "volonte": 1, "classe": 1, "armes": {S: 2, M: 2, U: 2, A: 1}, "armures": {"light": 1, "heavy": 1, "unarmored": 1}},
                3: {"volonte": 2}, 7: {"perception": 3, "spec": 1}, 9: {"vigueur": 3}, 11: {"classe": 2, "armures": {"light": 2, "medium": 2, "heavy": 2, "unarmored": 2}},
                13: {"armes": {S: 3, M: 3, U: 3, A: 2}}, 15: {"reflexes": 3, "spec": 2}, 17: {"armures": {"heavy": 3, "unarmored": 3}},
                20: {"perception": 3, "vigueur": 3, "reflexes": 3, "volonte": 2, "classe": 3, "armes": {S: 4, M: 4, U: 4, A: 3}, "armures": {"light": 3, "medium": 3, "heavy": 3, "unarmored": 3}}},
    "cleric cloistered": {1: {"perception": 1, "vigueur": 1, "reflexes": 1, "volonte": 2, "sorts": 1, "armes": {S: 1, U: 1, M: 0}, "armures": {"unarmored": 1, "light": 0}},
                          3: {"vigueur": 2}, 5: {"perception": 2}, 7: {"sorts": 2}, 9: {"volonte": 3}, 11: {"reflexes": 2, "armes": {S: 2, U: 2}}, 13: {"armures": {"unarmored": 2, "light": 0}, "spec": 1},
                          15: {"sorts": 3}, 20: {"perception": 2, "vigueur": 2, "reflexes": 2, "volonte": 3, "sorts": 4, "armes": {S: 2, U: 2, M: 0}}},
    "cleric warpriest": {1: {"vigueur": 2, "sorts": 1, "armures": {"light": 1, "medium": 1, "heavy": 0}, "armes": {M: 0}}, 3: {"armes": {M: 1}},
                         7: {"armes": {S: 2, M: 2, U: 2}, "sorts": 1}, 11: {"sorts": 2}, 13: {"armures": {"light": 2, "medium": 2, "unarmored": 2}}, 15: {"vigueur": 3},
                         20: {"vigueur": 3, "sorts": 3, "volonte": 3, "perception": 2}},
    "rogue thief": {1: {"perception": 2, "vigueur": 1, "reflexes": 2, "volonte": 2, "classe": 1, "armes": {S: 1, M: 1, U: 1}, "armures": {"light": 1, "medium": 0}, "sournoise": "1d6"},
                    5: {"armes": {S: 2, M: 2, U: 2}, "sournoise": "2d6"}, 7: {"reflexes": 3, "perception": 3}, 9: {"vigueur": 2}, 11: {"classe": 2, "sournoise": "3d6"},
                    13: {"reflexes": 4, "perception": 4, "armures": {"light": 2, "unarmored": 2, "medium": 0}, "armes": {S: 3, M: 3, U: 3}}, 17: {"volonte": 3, "sournoise": "4d6"},
                    20: {"perception": 4, "vigueur": 2, "reflexes": 4, "volonte": 3, "classe": 3, "armures": {"light": 3, "unarmored": 3}}},
    "rogue ruffian": {1: {"armures": {"medium": 1}}, 13: {"armures": {"medium": 2}}, 20: {"armures": {"medium": 3, "light": 3}}},
    "wizard battle": {1: {"perception": 1, "vigueur": 1, "reflexes": 1, "volonte": 2, "sorts": 1, "armes": {S: 1, U: 1, M: 0}, "armures": {"unarmored": 1, "light": 0}},
                      5: {"reflexes": 2}, 7: {"sorts": 2}, 9: {"vigueur": 2}, 11: {"perception": 2, "armes": {S: 2, U: 2}}, 13: {"armures": {"unarmored": 2}}, 15: {"sorts": 3},
                      17: {"volonte": 3}, 20: {"perception": 2, "vigueur": 2, "reflexes": 2, "volonte": 3, "sorts": 4}},
    "wizard unified": {20: {"sorts": 4}},
    # DND-hep8, from the Player Core text: bard pp. 94-97, druid pp. 122-124, ranger pp. 152-154 (and the warden spells p. 156), witch pp. 178-183
    "bard warrior": {1: {"perception": 2, "vigueur": 1, "reflexes": 1, "volonte": 2, "classe": 1, "sorts": 1, "armes": {S: 1, M: 1, U: 1, A: 0}, "armures": {"light": 1, "unarmored": 1, "medium": 0}},
                     3: {"reflexes": 2}, 7: {"sorts": 2}, 9: {"vigueur": 2, "volonte": 3}, 11: {"armes": {S: 2, M: 2, U: 2}, "perception": 3},
                     13: {"armures": {"light": 2, "unarmored": 2, "medium": 0}, "spec": 1}, 15: {"sorts": 3}, 17: {"volonte": 4},
                     20: {"perception": 3, "vigueur": 2, "reflexes": 2, "volonte": 4, "classe": 1, "sorts": 4, "armes": {S: 2, M: 2, U: 2, A: 0}, "armures": {"light": 2, "unarmored": 2}}},
    "bard maestro": {20: {"volonte": 4, "sorts": 4}},
    "druid storm": {1: {"perception": 1, "vigueur": 1, "reflexes": 1, "volonte": 2, "classe": 1, "sorts": 1, "armes": {S: 1, U: 1, M: 0}, "armures": {"light": 1, "medium": 1, "unarmored": 1, "heavy": 0}},
                    3: {"vigueur": 2, "perception": 2}, 5: {"reflexes": 2}, 7: {"sorts": 2}, 11: {"armes": {S: 2, U: 2, M: 0}, "volonte": 3},
                    13: {"armures": {"light": 2, "medium": 2, "unarmored": 2}, "spec": 1}, 15: {"sorts": 3},
                    20: {"perception": 2, "vigueur": 2, "reflexes": 2, "volonte": 3, "classe": 1, "sorts": 4}},
    "druid untamed": {20: {"volonte": 3, "sorts": 4}},
    "ranger precision": {1: {"perception": 2, "vigueur": 2, "reflexes": 2, "volonte": 1, "classe": 1, "armes": {S: 1, M: 1, U: 1, A: 0}, "armures": {"light": 1, "medium": 1, "unarmored": 1, "heavy": 0}},
                         2: {"sorts": 1}, 3: {"volonte": 2}, 5: {"armes": {S: 2, M: 2, U: 2}}, 7: {"reflexes": 3, "perception": 3, "spec": 1}, 9: {"classe": 2, "sorts": 2},
                         11: {"vigueur": 3, "armures": {"light": 2, "medium": 2, "unarmored": 2}}, 13: {"armes": {S: 3, M: 3, U: 3, A: 0}},
                         15: {"reflexes": 4, "perception": 4, "spec": 2}, 17: {"classe": 3, "sorts": 3}, 19: {"armures": {"light": 3, "medium": 3, "unarmored": 3}},
                         20: {"perception": 4, "vigueur": 3, "reflexes": 4, "volonte": 2, "classe": 3, "sorts": 3}},
    "ranger flurry": {20: {"perception": 4, "vigueur": 3, "reflexes": 4, "volonte": 2, "classe": 3}},
    "witch resentment": {1: {"perception": 1, "vigueur": 1, "reflexes": 1, "volonte": 2, "classe": 1, "sorts": 1, "armes": {S: 1, U: 1, M: 0}, "armures": {"unarmored": 1, "light": 0}},
                         5: {"vigueur": 2}, 7: {"sorts": 2}, 9: {"reflexes": 2}, 11: {"perception": 2, "armes": {S: 2, U: 2}}, 13: {"armures": {"unarmored": 2}, "spec": 1},
                         15: {"sorts": 3}, 17: {"volonte": 3}, 20: {"perception": 2, "vigueur": 2, "reflexes": 2, "volonte": 3, "classe": 1, "sorts": 4}},
    "witch flamekeeper": {20: {"sorts": 4, "volonte": 3}},
}


def rank_of(c, key):
    p = c["pf2"]
    return {"perception": p.get("perception", 0), "classe": p.get("rang_classe", 0), "sorts": p.get("rang_sorts", 0)}.get(key, (p.get("sauvegardes") or {}).get(key, 0))


for name, by_level in EXPECT.items():
    levels = runs[name]
    for lvl, want in by_level.items():
        c = levels[lvl - 1]["c"]
        p = c["pf2"]
        bad = []
        for k, v in want.items():
            if k in ("armes", "armures"):
                got = p.get("rangs_" + k) or {}
                bad += [f"{k}.{cat} {got.get(cat, 0)} != {r}" for cat, r in v.items() if got.get(cat, 0) != r]
            elif k == "spec":
                bad += [] if p.get("specialisation", 0) == v else [f"specialisation {p.get('specialisation')} != {v}"]
            elif k == "sournoise":
                bad += [] if p.get("sournoise") == v else [f"sneak attack {p.get('sournoise')} != {v}"]
            elif rank_of(c, k) != v:
                bad.append(f"{k} {rank_of(c, k)} != {v}")
        check(f"{name} level {lvl}: ranks of the Player Core", not bad, "; ".join(bad))

# ---- every level: boosts, skills, feats, features, numbers ----
DAILY = {r: {lvl: (3 if lvl >= 2 * r else 2 if lvl == 2 * r - 1 else 0) for lvl in range(1, 21)} for r in range(1, 10)}
DAILY[1][1] = 2
GENERIC = re.compile(r"^(ancestry and background|attribute boosts|initial proficiencies|.* feat|skill increase|\d+(st|nd|rd|th)-rank spells)$", re.I)
for name, levels in runs.items():
    klass = next(c for c in classes if c["id"] == next(k for k in CASES if k["name"] == name)["classe"])
    problems = []
    for i, L in enumerate(levels[1:], start=2):
        c, before = L["c"], levels[i - 2]["c"]
        if c["niveau"] != i:
            problems.append(f"{i}: level {c['niveau']}")
        part, part0 = c["pf2"].get("partiel") or {}, before["pf2"].get("partiel") or {}          # a boost raises the modifier, or leaves a partial boost (+4 or more)
        boosts = sum(1 for k in c["modificateurs"] if c["modificateurs"][k] > before["modificateurs"][k] or (part.get(k) and not part0.get(k)))
        if i in (5, 10, 15, 20) and boosts not in (4, 3, 2):
            problems.append(f"{i}: boosts {boosts}")
        if i not in (5, 10, 15, 20) and boosts:
            problems.append(f"{i}: boosts at a level without them")
        top = 4 if i >= 15 else 3 if i >= 7 else 2
        if max((c["pf2"].get("competences") or {}).values()) > top:
            problems.append(f"{i}: a skill past rank {top}")
        g = L["gains"]
        want = sum([g["classFeat"], g["skillFeat"], g["generalFeat"], g["ancestryFeat"]])
        if len(L["pick"]["feats"]) != want:
            problems.append(f"{i}: {len(L['pick']['feats'])} feats for {want} slots")
        for en, kind, fl in L["pick"]["feats"]:
            if fl > i:
                problems.append(f"{i}: feat {en} of level {fl}")
        added = len(c["pf2"]["dons"]) - len(before["pf2"]["dons"])
        if added != want:
            problems.append(f"{i}: {added} feats written")
        for feat in klass["capacites_par_niveau_en"].get(str(i), []):
            if GENERIC.match(feat):
                continue
            f = (klass.get("capacites") or {}).get(feat)
            if not f or not f.get("nom") or not f.get("texte"):
                problems.append(f"{i}: feature « {feat} » has no French")
            elif f["nom"] not in c.get("capacites", ""):
                problems.append(f"{i}: feature « {f['nom']} » not on the sheet")
        hp = (8 + (klass["pv_par_niveau"] + c["modificateurs"]["CON"]) * i)
        if c["pv_max"] != hp:
            problems.append(f"{i}: HP {c['pv_max']} != {hp}")
        if klass["mecanique"].get("sorts"):
            slots = c.get("emplacements") or {}
            curriculum = 1 if klass["id"] == "wizard" and "unified" not in name else 0
            want_slots = {str(r): DAILY[r][i] + curriculum for r in range(1, 10) if DAILY[r][i]}
            if i >= 19:
                want_slots["10"] = 1
            if slots != want_slots:
                problems.append(f"{i}: slots {slots} != {want_slots}")
            if L["pick"]["sorts"] != L["pick"]["owed"]:
                problems.append(f"{i}: {L['pick']['sorts']} spells for {L['pick']['owed']} new slots")
            if klass["id"] == "cleric":
                font = c["pf2"].get("source_divine") or {}
                n = 6 if i >= 15 else 5 if i >= 5 else 4
                top_rank = max(int(r) for r in want_slots if r != "10")
                if font.get("n") != n or font.get("rang") != top_rank:
                    problems.append(f"{i}: divine font {font} != {n} at rank {top_rank}")
            if L["cantrips"] != 5 + curriculum:
                problems.append(f"{i}: cantrips {L['cantrips']}")
            ac = c.get("sort_attaque")
            if ac != c["modificateurs"][c["sort_carac"]] + i + 2 * c["pf2"].get("rang_sorts", 1):
                problems.append(f"{i}: spell attack {ac}")
    check(f"{name}: levels 2 to 20 (boosts, skills, feats, class features, HP, spells)", not problems, "; ".join(problems[:8]) + (f" (+{len(problems) - 8})" if len(problems) > 8 else ""))

# ---- numbers derived from the ranks ----
f20 = runs["fighter"][19]["c"]
sword = next(a for a in f20["attaques"] if a["nom"] == "Épée longue")
check("fighter 20: the longsword of the chosen group legendary (13th), +8 greater specialization on its damage",
      sword["bonus"] == f"+{f20['modificateurs']['FOR'] + 20 + 8}" and sword["degats"].startswith(f"1d8+{f20['modificateurs']['FOR'] + 8}"), str(sword))
f5 = runs["fighter"][4]["c"]
check("fighter 5: weapon mastery makes the sword master, the dagger stays expert",
      next(a for a in f5["attaques"] if a["nom"] == "Épée longue")["bonus"] == f"+{f5['modificateurs']['FOR'] + 5 + 6}"
      and next(w for w in f5["pf2"]["armes"] if w["nom"] == "Dague")["rang"] == 2)
f9 = runs["fighter"][8]["c"]
check("fighter 9: Battle Hardened, a Fortitude success becomes a critical success", "reussite" in (f9["pf2"].get("ameliore") or {}).get("vigueur", []))
r13 = runs["rogue thief"][12]["c"]
check("rogue 13: Reflex success -> critical success, critical failure -> failure", set((r13["pf2"].get("ameliore") or {}).get("reflexes", [])) == {"reussite", "echec_critique"})
dagger = next(a for a in runs["rogue thief"][0]["c"]["attaques"] if a["nom"] == "Dague")
check("thief (STR +1, DEX +4): a finesse weapon hits and deals damage with Dexterity", dagger["bonus"] == "+7" and dagger["degats"].startswith("1d4+4"), str(dagger))
wb, cl = runs["wizard battle"], runs["cleric cloistered"]
check("wizard (Battle Magic): its school's focus spell, a focus pool of 1; Advanced School Spell at 8 makes it 2",
      wb[0]["c"]["pf2"].get("focalisation_max") == 1 and wb[7]["c"]["pf2"].get("focalisation_max") == 2
      and sum(1 for s in wb[19]["c"]["sorts_connus"] if s.get("focalise")) == 2, str(wb[7]["c"]["pf2"].get("focalisation_max")))
check("wizard (Unified Theory): no curriculum, its own school spell", runs["wizard unified"][0]["c"]["emplacements"] == {"1": 2}
      and any(s.get("focalise") for s in runs["wizard unified"][0]["c"]["sorts_connus"]))
check("cloistered cleric: a domain spell, then Advanced Domain at 8: 2 focus points", cl[0]["c"]["pf2"].get("focalisation_max") == 1 and cl[7]["c"]["pf2"].get("focalisation_max") == 2,
      str([cl[0]["c"]["pf2"].get("focalisation_max"), cl[7]["c"]["pf2"].get("focalisation_max")]))
warp = runs["cleric warpriest"][0]["c"]
check("warpriest: harm as divine font", (warp["pf2"].get("source_divine") or {}).get("n") == 4)

# ---- DND-hep8: the bard, druid, ranger and witch ----
foc = lambda c: [s["nom"] for s in c.get("sorts_connus") or [] if s.get("focalise")]
fr_spell = {s["en"]: s for s in spells}
names = lambda *en: [fr_spell[e]["nom"] for e in en]
bw = runs["bard warrior"]
b1, b2, b20 = bw[0]["c"], bw[1]["c"], bw[19]["c"]
check("bard: Counter Performance and the Courageous Anthem cantrip, a pool of 1; the warrior muse's Martial Performance and fear",
      set(names("Counter Performance", "Courageous Anthem")) <= set(foc(b1)) and b1["pf2"].get("focalisation_max") == 1
      and any(d.get("en") == "Martial Performance" for d in b1["pf2"]["dons"]) and fr_spell["Fear"]["nom"] in [s["nom"] for s in b1["sorts_connus"]]
      and b1.get("spontane") is True and b1.get("sort_carac") == "CHA", str(foc(b1)))
check("bard: the composition cantrip is free (no Focus Point counted), Hymn of Healing at 2 makes the pool 2",
      next(s for s in b1["sorts_connus"] if s["nom"] == fr_spell["Courageous Anthem"]["nom"]).get("tour_de_magie") is True and b2["pf2"].get("focalisation_max") == 2)
rep20 = {r: sum(1 for s in b20["sorts_connus"] if not s.get("focalise") and s.get("niveau") == r) for r in range(1, 10)}
check("bard 20: the repertoire, a spell of each new slot's rank (the 2nd level's rank-1 and the muse's fear; 3 a rank from 2 to 9; the creation's two are not in this run)", rep20 == {1: 2, **{r: 3 for r in range(2, 10)}}, str(rep20))
sig = sorted(s["niveau"] for s in b20["sorts_connus"] if s.get("emblematique"))
check("bard: signature spells from 3rd level, one a rank (ranks 1 to 9 at 20)", sig == list(range(1, 10)) and not any(s.get("emblematique") for s in bw[1]["c"]["sorts_connus"]), str(sig))
mae = runs["bard maestro"][0]["c"]
check("maestro muse: Lingering Composition (feat and focus spell, pool 2) and soothe", fr_spell["Lingering Composition"]["nom"] in foc(mae) and mae["pf2"].get("focalisation_max") == 2
      and fr_spell["Soothe"]["nom"] in [s["nom"] for s in mae["sorts_connus"]])
check("enigma muse: Bardic Lore and sure strike; polymath: Versatile Performance and phantasmal minion",
      any(d.get("en") == "Bardic Lore" for d in runs["bard enigma"][0]["c"]["pf2"]["dons"]) and fr_spell["Sure Strike"]["nom"] in [s["nom"] for s in runs["bard enigma"][0]["c"]["sorts_connus"]]
      and any(d.get("en") == "Versatile Performance" for d in runs["bard polymath"][0]["c"]["pf2"]["dons"]) and fr_spell["Phantasmal Minion"]["nom"] in [s["nom"] for s in runs["bard polymath"][0]["c"]["sorts_connus"]])
ds = runs["druid storm"]
check("storm druid: Shield Block, Storm Born, Animal Empathy, Acrobatics trained, tempest surge (pool 1)",
      {"Shield Block", "Storm Born", "Animal Empathy"} <= {d.get("en") for d in ds[0]["c"]["pf2"]["dons"]} and ds[0]["c"]["pf2"]["competences"].get("Acrobatie", 0) >= 1
      and foc(ds[0]["c"]) == names("Tempest Surge") and ds[0]["c"]["pf2"].get("focalisation_max") == 1 and ds[0]["c"].get("sort_carac") == "SAG", str(foc(ds[0]["c"])))
check("storm druid: Wind Caller at 8 (stormwind flight, pool 2), Invoke Disaster at 18 (storm lord, pool 3)",
      ds[7]["c"]["pf2"].get("focalisation_max") == 2 and fr_spell["Storm Lord"]["nom"] in foc(ds[17]["c"]) and ds[17]["c"]["pf2"].get("focalisation_max") == 3)
du = runs["druid untamed"][0]["c"]
check("untamed druid: Untamed Shift, and the Untamed Form feat's spell: a pool of 2; Intimidation trained", set(names("Untamed Shift", "Untamed Form")) <= set(foc(du))
      and du["pf2"].get("focalisation_max") == 2 and du["pf2"]["competences"].get("Intimidation", 0) >= 1, str(foc(du)))
check("animal druid: Animal Companion and heal animal; leaf druid: Leshy Familiar, cornucopia, a familiar",
      any(d.get("en") == "Animal Companion" for d in runs["druid animal"][0]["c"]["pf2"]["dons"]) and foc(runs["druid animal"][0]["c"]) == names("Heal Animal")
      and any(d.get("en") == "Leshy Familiar" for d in runs["druid leaf"][0]["c"]["pf2"]["dons"]) and foc(runs["druid leaf"][0]["c"]) == names("Cornucopia")
      and runs["druid leaf"][0]["c"]["pf2"].get("familier"))
rp = runs["ranger precision"]
check("ranger: Hunt Prey and its edge on the sheet (precision, flurry, outwit)", rp[0]["c"]["pf2"].get("proie") and rp[0]["c"]["pf2"].get("avantage") == "precision"
      and runs["ranger flurry"][0]["c"]["pf2"].get("avantage") == "deluge" and runs["ranger outwit"][0]["c"]["pf2"].get("avantage") == "ruse")
check("ranger: no spells at 1; Initiate Warden at 2: an initial warden spell, a pool of 1, Wisdom, trained spell attack",
      not rp[0]["c"].get("sorts_connus") and len(foc(rp[1]["c"])) == 1 and rp[1]["c"]["pf2"].get("focalisation_max") == 1 and rp[1]["c"].get("sort_carac") == "SAG"
      and rp[1]["c"].get("sort_attaque") == rp[1]["c"]["modificateurs"]["SAG"] + 2 + 2, str(foc(rp[1]["c"])))
check("ranger 17: Masterful Hunter on the sheet (the edges' better numbers)", rp[16]["c"]["pf2"].get("chasseur_accompli") and not rp[15]["c"]["pf2"].get("chasseur_accompli"))
wr = runs["witch resentment"]
check("witch (the Resentment): occult tradition, Occultism, evil eye (hex cantrip), patron's puppet, enfeeble known; a pool of 1",
      wr[0]["c"]["pf2"].get("tradition") == "occult" and wr[0]["c"]["pf2"]["competences"].get("Occultisme", 0) >= 1 and set(names("Evil Eye", "Patron's Puppet")) <= set(foc(wr[0]["c"]))
      and fr_spell["Enfeeble"]["nom"] in [s["nom"] for s in wr[0]["c"]["sorts_connus"]] and wr[0]["c"]["pf2"].get("focalisation_max") == 1 and wr[0]["c"].get("sort_carac") == "INT", str(foc(wr[0]["c"])))
check("witch: Basic Lesson at 2 (a hex and its spell, pool 2), Cackle at 4 (pool 3)", wr[1]["c"]["pf2"].get("focalisation_max") == 2 and wr[3]["c"]["pf2"].get("focalisation_max") == 3
      and fr_spell["Cackle"]["nom"] in foc(wr[3]["c"]), str([wr[1]["c"]["pf2"].get("focalisation_max"), wr[3]["c"]["pf2"].get("focalisation_max")]))
fam = [wr[i - 1]["c"]["pf2"]["familier"]["capacites_jour"] for i in (1, 5, 6, 11, 12, 17, 18, 20)]
check("witch's familiar: 2 + 2 abilities a day, one more at 6, 12 and 18", fam == [4, 4, 5, 5, 6, 6, 7, 7], str(fam))
trad = {n: runs[n][0]["c"]["pf2"].get("tradition") for n in ("witch flamekeeper", "witch inscribed", "witch snow", "witch threads", "witch shadow", "witch steward")}
check("each patron's tradition", trad == {"witch flamekeeper": "divine", "witch inscribed": "arcane", "witch snow": "primal", "witch threads": "occult", "witch shadow": "occult", "witch steward": "primal"}, str(trad))
hexes = {n: foc(runs[n][0]["c"]) for n in ("witch flamekeeper", "witch inscribed", "witch snow", "witch threads", "witch shadow", "witch steward")}
want_hex = {"witch flamekeeper": ("Stoke the Heart", "Phase Familiar"), "witch inscribed": ("Discern Secrets", "Patron's Puppet"), "witch snow": ("Clinging Ice", "Phase Familiar"),
            "witch threads": ("Nudge Fate", "Patron's Puppet"), "witch shadow": ("Shroud of Night", "Phase Familiar"), "witch steward": ("Wilding Word", "Patron's Puppet")}
check("each patron's hex cantrip, and the first hex chosen", all(set(names(*want_hex[n])) == set(hexes[n]) for n in hexes), str(hexes))

# ---- the data behind it ----
for c in classes:
    m = c.get("mecanique") or {}
    keys = {e["cle"] for es in (m.get("niveaux") or {}).values() for e in es}
    table = {x for lvl, xs in c["capacites_par_niveau_en"].items() for x in xs if not GENERIC.match(x)}
    loose = [k for k in keys if k not in table]
    check(f"{c['id']}: every mechanics entry names a feature of the class table", not loose, str(loose))
    check(f"{c['id']}: the mechanics have a source", bool(m.get("source")))
for kind, lo, hi in (("fighter", 1, 20), ("cleric", 1, 20), ("rogue", 1, 20), ("wizard", 1, 20), ("bard", 1, 20), ("druid", 1, 20), ("ranger", 1, 20), ("witch", 1, 20)):
    levels = {f["niveau"] for f in feats if f["type"] == kind}
    check(f"{kind}: class feats up to level 20 in the data", max(levels) == 20 and min(levels) == 1, str(sorted(levels)))
check("spells of every rank 1 to 10 for the four traditions", all(any(s["rang"] == r and t in s["traditions"] and not s.get("focalise") for s in spells) for r in range(1, 11) for t in ("arcane", "divine", "occult", "primal")))
check("focus spells of the new classes: the 4 order spells, the 7 patrons' hex cantrips, the 10 lessons' hexes, warden spells of every tier, the bard's compositions",
      all(any(s["en"] == en and s.get("focalise") for s in spells) for en in ("Heal Animal", "Cornucopia", "Tempest Surge", "Untamed Shift", "Stoke the Heart", "Discern Secrets", "Evil Eye",
          "Clinging Ice", "Nudge Fate", "Shroud of Night", "Wilding Word", "Counter Performance", "Courageous Anthem"))
      and all(any(s["en"] == l["malefice"] for s in spells) for l in classes[7]["mecanique"]["lecons"].values())
      and {s.get("palier") for s in spells if s.get("classe") == "ranger"} == {"initial", "avance", "maitre", "sans_egal"})
check("focus spells: every wizard school has its two, every cleric domain its initial one", all(sum(1 for s in spells if s.get("ecole_en") == opt) == 2 for opt in classes[3]["choix"]["arcane school"]["options"])
      and len({s["domaine_en"] for s in spells if s.get("domaine_en") and s["palier"] == "initial"}) >= 30)

passed = sum(results.values())
print("RESULT", "PASS" if all(results.values()) else "FAIL", f"{passed}/{len(results)}")
sys.exit(0 if all(results.values()) else 1)
