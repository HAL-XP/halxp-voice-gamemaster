/* Runs web/levels.js (the rules of class and subclass features, DND-gxd) for every class and subclass from level 1 to 20 and prints
   what it finds, one JSON object; bench/levels_test.py checks it against the rules. Usage: node bench/levels_harness.js <data dir>
   (the dir holds class_mechanics.json, class_levels.json, subclass_levels.json, options.json as a table of that mode serves them). */
const fs = require("fs"), path = require("path");
const L = require(path.join(__dirname, "..", "web", "levels.js"));
const dir = process.argv[2];
const read = n => JSON.parse(fs.readFileSync(path.join(dir, n + ".json"), "utf8"));
const mechanics = read("class_mechanics"), classLevels = read("class_levels").classes, subclassLevels = read("subclass_levels").sous_classes, options = read("options");
L.setData({ mechanics, classLevels, subclassLevels });

// One sample character: FOR 16 (+3), DEX 14 (+2), CON 12 (+1), INT 10 (0), SAG 18 (+4), CHA 8 (−1)
const SCORES = { FOR: 16, DEX: 14, CON: 12, INT: 10, SAG: 18, CHA: 8 };
const MODS = Object.fromEntries(Object.entries(SCORES).map(([k, v]) => [k, Math.floor((v - 10) / 2)]));
const prof = l => 2 + Math.floor((l - 1) / 4);
const WEAPONS = {
  rapier: { nom: "Rapière", cat: "Arme de guerre de corps à corps", degats: "1d8", type: "perforant", proprietes: "finesse", carac: "finesse" },
  quarterstaff: { nom: "Bâton", cat: "Arme courante de corps à corps", degats: "1d6", type: "contondant", proprietes: "polyvalente (1d8)", carac: "FOR" },
  greataxe: { nom: "Hache à deux mains", cat: "Arme de guerre de corps à corps", degats: "1d12", type: "tranchant", proprietes: "lourde, à deux mains", carac: "FOR" },
  unarmed: { nom: "Frappe à mains nues", cat: "Arme courante de corps à corps", degats: "1", type: "contondant", proprietes: "", carac: "FOR" },
};
const out = { classes: {}, sous_classes: Object.keys(subclassLevels) };
for (const cls of options.classes) {
  const subs = [null, ...(cls.sous_classes || []).map(s => s.nom)];
  for (const sub of subs) {
    const key = cls.nom + (sub ? " / " + sub : ""), rows = [];
    for (let l = 1; l <= 20; l++) {
      const s = sub && l >= 3 ? sub : "";
      const lines = [`Frappes bénies : Frappe divine`, `Furie élémentaire : Frappe primitive`, `Proie du chasseur : Tueur de colosses`, `Ordre divin : Thaumaturge`].join("\n");
      const res = Object.fromEntries(String(classLevels[cls.nom]?.[l]?.ressources || "").split(", ").map(x => x.split(" : ")).filter(x => x.length === 2));
      const c = { classe: cls.nom, sous_classe: s, niveau: l, capacites: lines, caracteristiques: SCORES, modificateurs: MODS, maitrise: prof(l),
        competences: { "Perception": 1, "Discrétion": 1, "Athlétisme": 1 }, ressources: res };
      rows.push({
        niveau: l,
        ressources: L.extraResources(cls.nom, s, l, MODS),
        sauvegardes: L.saves(cls.nom, s, l, cls.sauvegardes),
        bonus_sauvegardes: L.saveBonus(c),
        histoire: L.skillBonus(c, "Histoire", "INT"), religion: L.skillBonus(c, "Religion", "INT"), perception: L.skillBonus(c, "Perception", "SAG"),
        plancher_perception: L.skillFloor(c, "Perception"),
        avantage: ["initiative", "sauvegarde:DEX", "competence:Athlétisme"].filter(k => L.edge(c, k)),
        initiative: L.initiativeBonus(c), critique: L.critMin(c),
        vitesse: { nu: L.speedBonus(cls.nom, s, l, {}, res), lourde: L.speedBonus(cls.nom, s, l, { armure: "lourde" }, res), legere: L.speedBonus(cls.nom, s, l, { armure: "legere" }, res) },
        ca: { nu: L.unarmoredAC(cls.nom, s, l, MODS, false)?.ca ?? null, bouclier: L.unarmoredAC(cls.nom, s, l, MODS, true)?.ca ?? null },
        carac: L.capstone(cls.nom, s, l), incantation: L.casting(cls.nom, s, l), listes: L.spellLists(cls.nom, s, l), attaques: L.attacks(cls.nom, s, l),
        arts_martiaux: L.martialDie(c), baton: L.weaponLine(c, WEAPONS.quarterstaff), mains_nues: L.weaponLine(c, WEAPONS.unarmed),
        riders: {
          rapiere: L.riders(c, { melee: true, finesse: true }).map(r => [r.nom, r.des, r.auto]),
          hache: L.riders(c, { melee: true }).map(r => [r.nom, r.des, r.auto]),
          hache_rage: L.riders(c, { melee: true }, { raging: true, reckless: true }).map(r => [r.nom, r.des, r.auto]),
          mains_nues: L.riders(c, { unarmed: true }).map(r => [r.nom, r.des, r.auto]),
        },
        choix: l > 1 ? L.choices({ ...c, niveau: l - 1, sous_classe: sub && l - 1 >= 3 ? sub : "", competences: c.competences, capacites: "" }, cls.nom, s, l - 1, l)
          .map(x => ({ type: x.type, capacite: x.capacite, nombre: x.nombre, groupe: x.groupe || null, niveau_sort: x.niveau_sort || null })) : [],
        capacites: L.gained(cls.nom, s, l).list.filter(f => f.niveau === l).map(f => f.nom),
      });
    }
    out.classes[key] = rows;
  }
}
process.stdout.write(JSON.stringify(out));
