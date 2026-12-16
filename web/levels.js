/* What the class and subclass features of a D&D character do to its numbers (DND-gxd, Alex 15 Dec 2026: « que tous les effets/bonus
   soient bien pris en compte pour toutes les classes, sous-classes »). Pure functions, no page: the sheet editor, the level-up and the
   play screen (web/app.js) call them, and the fast test (bench/levels_test.py, through node) runs them for every class and subclass
   from level 1 to 20. The rules themselves are data: web/class_mechanics.json (each entry names its source), read with
   class_levels.json and subclass_levels.json; a free table (DND_CONTENT=srd) receives those three files sorted by server/content.py.
   A character here is a sheet as saved: classe, sous_classe, niveau, capacites (text), modificateurs, caracteristiques, competences,
   maitrise, sauvegardes, ressources. */
(function (root) {
  "use strict";
  let mech = { classes: {}, sous_classes: {} }, classLevels = {}, subclassLevels = {};
  const fold = s => String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[’‘]/g, "'").toLowerCase();
  const base = x => String(x || "").replace(/ \(.*\)$/, "");
  const ABIL = ["FOR", "DEX", "CON", "INT", "SAG", "CHA"];
  const lvlOf = c => Math.min(20, Math.max(1, Number(c && c.niveau) || 1));
  const modOf = (c, k) => { const m = (c && c.modificateurs) || {}; if (m[k] !== undefined) return Number(m[k]) || 0; const s = ((c && c.caracteristiques) || {})[k]; return s === undefined ? 0 : Math.floor((Number(s) - 10) / 2); };
  const profOf = c => Number(c && c.maitrise) || 2 + Math.floor((lvlOf(c) - 1) / 4);

  function setData(d) {
    mech = (d && d.mechanics) || mech; mech.classes = mech.classes || {}; mech.sous_classes = mech.sous_classes || {};
    classLevels = (d && d.classLevels) || classLevels; subclassLevels = (d && d.subclassLevels) || subclassLevels;
  }
  const className = name => Object.keys(classLevels).find(n => fold(n) === fold(name)) || Object.keys(mech.classes).find(n => fold(n) === fold(name)) || null;
  const subName = (cls, name) => Object.keys(subclassLevels).find(n => fold(n) === fold(name) && (!cls || subclassLevels[n].classe === cls))
    || Object.keys(mech.sous_classes).find(n => fold(n) === fold(name)) || null;

  /* The features gained up to a level, each with the level it came at (the class's own and its subclass's). */
  function gained(clsIn, subIn, level) {
    const cls = className(clsIn), sub = cls && subIn ? subName(cls, subIn) : null, out = [];
    const rows = (cls && classLevels[cls]) || {};
    for (let l = 1; l <= level; l++) for (const n of (rows[l] || {}).capacites || []) out.push({ nom: n, niveau: l, de: "classe" });
    const lane = sub && subclassLevels[sub];
    for (let l = 1; l <= level; l++) for (const [n] of ((lane && lane.niveaux[l]) || [])) out.push({ nom: n, niveau: l, de: "sous_classe" });
    return { cls, sub, list: out };
  }
  /* The effects of web/class_mechanics.json that the character has at this level. */
  function effects(clsIn, subIn, level) {
    const g = gained(clsIn, subIn, level), out = [];
    const take = (specs, from) => {
      for (const e of specs || []) {
        const hit = g.list.filter(f => f.de === from && (fold(f.nom) === fold(e.capacite) || fold(base(f.nom)) === fold(base(e.capacite))));
        if (hit.length) out.push(Object.assign({}, e, { niveau: Math.min(...hit.map(h => h.niveau)) }));
      }
    };
    take(((g.cls && mech.classes[g.cls]) || {}).effets, "classe");
    take(((g.sub && mech.sous_classes[g.sub]) || {}).effets, "sous_classe");
    return out;
  }
  const effectsOf = c => effects(c && c.classe, c && c.sous_classe, lvlOf(c));
  const byLevel = (table, level) => { let v = null; for (const k of Object.keys(table || {}).map(Number).sort((a, b) => a - b)) if (k <= level) v = table[k]; return v; };
  const linesOf = c => String((c && c.capacites) || "").split(/\n/).map(l => fold(l).trim());
  const hasLine = (c, start) => linesOf(c).some(l => l.startsWith(fold(start)));

  /* Resources the class table does not carry but the rules count: Lay on Hands, Bardic Inspiration uses, superiority dice... */
  function extraResources(clsIn, subIn, level, mods) {
    const out = [];
    for (const e of effects(clsIn, subIn, level)) {
      const r = e.ressource;
      if (!r) continue;
      let v = null;
      if (r.valeur !== undefined) v = String(r.valeur);
      else if (r.par_niveau) v = String(r.par_niveau * level);
      else if (r.carac) v = String(Math.max(r.min || 0, Number((mods || {})[r.carac]) || 0));
      else if (r.valeurs) v = byLevel(r.valeurs, level);
      if (v !== null && v !== undefined) out.push([r.nom, v]);
    }
    return out;
  }
  /* Saving throw proficiencies: the class's own, and those a feature adds (Disciplined Survivor: all of them). */
  function saves(clsIn, subIn, level, own) {
    const out = new Set(own || []);
    for (const e of effects(clsIn, subIn, level)) {
      if (e.sauvegardes === "toutes") ABIL.forEach(k => out.add(k));
      else for (const k of e.sauvegardes || []) out.add(k);
    }
    return ABIL.filter(k => out.has(k));
  }
  /* What is added to every saving throw besides the ability and proficiency (Aura of Protection, the Paladin's own). */
  function saveBonus(c) {
    let n = 0;
    for (const e of effectsOf(c)) if (e.sauvegardes_bonus) n = Math.max(n, Math.max(e.sauvegardes_bonus.min || 0, modOf(c, e.sauvegardes_bonus.carac)));
    return n;
  }
  /* A skill check's bonus: ability, proficiency (×2 with Expertise), half proficiency without it (Jack of All Trades), and an ability
     added to some skills (Thaumaturge, Magician, Otherworldly Glamour). */
  function skillBonus(c, skill, ability) {
    const lvl = Number(((c && c.competences) || {})[skill]) || 0, pb = profOf(c), fx = effectsOf(c);
    let n = modOf(c, ability) + pb * lvl;
    if (!lvl && fx.some(e => e.competences_demi)) n += Math.floor(pb / 2);
    for (const e of fx) {
      const b = e.bonus_competences;
      if (b && b.competences.some(s => fold(s) === fold(skill)) && (!b.si || hasLine(c, b.si))) n += Math.max(b.min || 0, modOf(c, b.carac));
    }
    return n;
  }
  /* Reliable Talent: a d20 of 9 or lower counts as 10 on a check with a skill the character is proficient in. */
  function skillFloor(c, skill) {
    if (!(Number(((c && c.competences) || {})[skill]) > 0)) return 0;
    return Math.max(0, ...effectsOf(c).map(e => e.plancher_competence || 0));
  }
  /* Advantage that a feature gives by itself: "initiative", "sauvegarde:DEX", "competence:Athlétisme". */
  function edge(c, kind) {
    return effectsOf(c).some(e => (e.avantage || []).some(k => fold(k) === fold(kind)));
  }
  function initiativeBonus(c) {
    let n = 0;
    for (const e of effectsOf(c)) if (e.initiative_bonus) n += modOf(c, e.initiative_bonus);
    return n;
  }
  function critMin(c) {
    return Math.min(20, ...effectsOf(c).map(e => e.critique || 20));
  }
  /* Speed: the species' metres, then what features add. gear: {armure: "" | "legere" | "intermediaire" | "lourde", bouclier: bool}. */
  function speedBonus(clsIn, subIn, level, gear, ressources) {
    const g = gear || {}, res = ressources || {};
    let n = 0;
    for (const e of effects(clsIn, subIn, level)) {
      const v = e.vitesse;
      if (!v) continue;
      if (v.sauf === "lourde" && g.armure === "lourde") continue;
      if (v.sauf === "armure_bouclier" && (g.armure || g.bouclier)) continue;
      if (v.m) n += v.m;
      if (v.ressource) {
        const said = res[v.ressource] ?? byLevel(Object.fromEntries(Object.entries(classLevels[className(clsIn)] || {}).map(([l, r]) => [l, resMap(r.ressources)[v.ressource]]).filter(([, x]) => x)), level);
        n += parseFloat(String(said || "0").replace(",", ".").replace(/[^\d.]/g, "")) || 0;
      }
    }
    return n;
  }
  const resMap = s => Object.fromEntries(String(s || "").split(", ").map(x => x.split(" : ")).filter(x => x.length === 2));
  /* Armor Class without armour: the best of the features the character has (10 + the abilities named), or null. */
  function unarmoredAC(clsIn, subIn, level, mods, shield) {
    let best = null;
    for (const e of effects(clsIn, subIn, level)) {
      if (!e.ca || (shield && !e.ca.bouclier)) continue;
      const ca = 10 + e.ca.carac.reduce((s, k) => s + (Number((mods || {})[k]) || 0), 0);
      if (!best || ca > best.ca) best = { ca, carac: e.ca.carac, capacite: e.capacite };
    }
    return best;
  }
  /* Ability scores a feature raises at exactly this level (Primal Champion, Body and Mind): {FOR: 4, CON: 4, max: 25}. */
  function capstone(clsIn, subIn, level) {
    const e = effects(clsIn, subIn, level).find(x => x.carac && x.niveau === level);
    return e ? e.carac : null;
  }
  /* A subclass that casts (Eldritch Knight, Arcane Trickster): its numbers at this level. */
  function casting(clsIn, subIn, level) {
    const e = effects(clsIn, subIn, level).find(x => x.incantation);
    if (!e) return null;
    const k = e.incantation;
    return { carac: k.carac, liste: k.liste, sorts_mineurs: byLevel(k.sorts_mineurs, level) || 0, prepares: byLevel(k.prepares, level) || 0, emplacements: byLevel(k.emplacements, level) || {} };
  }
  function spellLists(clsIn, subIn, level) {
    const out = [];
    for (const e of effects(clsIn, subIn, level)) for (const l of e.listes_sorts || []) if (!out.includes(l)) out.push(l);
    return out;
  }
  /* Weapon attacks: those of the Attack action, and the most one bonus action can add. */
  function attacks(clsIn, subIn, level) {
    let n = 1, bonus = 0;
    for (const e of effects(clsIn, subIn, level)) { n = Math.max(n, e.attaques || 1); bonus = Math.max(bonus, e.attaques_bonus || 0); }
    return { action: n, bonus };
  }
  /* The Martial Arts die of a Monk (« arts martiaux : 1d8 » in its resources), or null. */
  function martialDie(c) {
    if (!effectsOf(c).some(e => e.arts_martiaux)) return null;
    const said = ((c && c.ressources) || {})["arts martiaux"];
    if (said) return String(said);
    const row = (classLevels[className(c.classe)] || {})[lvlOf(c)];
    return resMap(row && row.ressources)["arts martiaux"] || "1d6";
  }
  /* Monk weapons: Simple Melee weapons and Martial Melee weapons with the Light property (SRD 5.2.1 l. 7384). */
  function monkWeapon(w) {
    const cat = fold(w && w.cat), props = fold(w && w.proprietes);
    if (fold(w && w.nom) === "frappe a mains nues") return true;
    if (!cat.includes("corps a corps")) return false;
    return cat.includes("courante") || (cat.includes("guerre") && /\blegere\b/.test(props));
  }
  const dieSize = d => { const m = /(\d*)d(\d+)/i.exec(String(d || "")); return m ? (+m[1] || 1) * (+m[2] + 1) / 2 : 0; };
  /* A weapon's attack line by the rules: ability (Strength, Dexterity for Finesse and ranged ones, the better for a Monk weapon),
     proficiency, Archery's +2; the damage die (the Martial Arts die when it is bigger). w: the catalogue's weapon. */
  function weaponLine(c, w, opts) {
    const o = opts || {}, md = martialDie(c), monk = md && monkWeapon(w) && !o.armure;
    const str = modOf(c, "FOR"), dex = modOf(c, "DEX");
    const a = monk ? Math.max(str, dex) : w.carac === "DEX" ? dex : w.carac === "finesse" ? Math.max(str, dex) : str;
    const die = monk && dieSize(md) > dieSize(w.degats || "1") ? md : (w.degats || "1");
    const bonus = a + (o.maitrise === false ? 0 : (o.prof ?? profOf(c))) + (o.archerie ? 2 : 0);
    return { bonus, degats: `${die}${a ? (a > 0 ? "+" : "") + a : ""} ${w.type || ""}`.trim() };
  }
  /* Extra damage dice a feature may add to a weapon hit. w: {melee, ranged, finesse, unarmed}; ctx: {raging, reckless}. Each rider:
     {nom, des, auto (always on that hit), une_fois (once per turn), option (the player chooses), type}. */
  function riders(c, w, ctx) {
    const out = [], x = ctx || {}, lvl = lvlOf(c), weapon = w || {};
    for (const e of effectsOf(c)) {
      const d = e.degats;
      if (!d) continue;
      if (d.si && !hasLine(c, d.si)) continue;
      if (d.rage && !x.raging) continue;
      if (d.temeraire && !x.reckless) continue;
      if (d.quand === "corps_a_corps" && !(weapon.melee || weapon.unarmed)) continue;
      if (d.quand === "finesse_distance" && !(weapon.finesse || weapon.ranged)) continue;
      if (d.quand === "mains_nues" && !weapon.unarmed) continue;
      let des = d.des || (d.des_par_niveau && byLevel(d.des_par_niveau, lvl)) || "";
      if (d.des_ressource) des = ((c && c.ressources) || {})[d.des_ressource] || resMap(((classLevels[className(c.classe)] || {})[lvl] || {}).ressources)[d.des_ressource] || "";
      if (d.des_rage) { const r = Number(String(((c && c.ressources) || {})["dégâts de rage"] || "").replace(/\D/g, "")) || (lvl >= 16 ? 4 : lvl >= 9 ? 3 : 2); des = `${r}d6`; }
      if (d.des_fanatique) des = `1d6+${Math.floor(lvl / 2)}`;
      if (d.des_arts_martiaux) { const md = martialDie(c) || "1d6"; const s = modOf(c, d.plus_carac); des = md + (s ? (s > 0 ? "+" : "-") + Math.abs(s) : ""); }
      if (!des) continue;
      out.push({ nom: e.capacite, des: String(des), auto: !!d.auto, une_fois: !!d.une_fois, option: !d.auto, type: d.type || "" });
    }
    return out;
  }
  /* What the level-up asks at level `to`, beside the subclass, ability scores, Epic Boon, Fighting Styles and spells. `c` is the sheet
     before the level, `sub` the subclass it will have. Each: {id, type, capacite, nombre, liste, groupe, options, niveau_sort, aide}. */
  function choices(c, clsIn, sub, from, to) {
    const cls = className(clsIn), out = [], rows = classLevels[cls] || {};
    const now = resMap((rows[to] || {}).ressources), was = resMap((rows[from] || {}).ressources);
    const grow = k => Math.max(0, (parseInt(now[k], 10) || 0) - (parseInt(was[k], 10) || 0));
    const add = (spec, n) => { if (n > 0) out.push(Object.assign({ id: `${fold(spec.capacite).replace(/[^a-z0-9]+/g, "_")}_${to}`, nombre: n }, spec, { nombre: n })); };
    for (const spec of ((cls && mech.classes[cls]) || {}).choix || []) {
      if (spec.nombre_ressource) add(spec, grow(spec.nombre_ressource));
      else if (spec.niveau === to) add(spec, spec.nombre || 1);
    }
    const s = cls && sub ? subName(cls, sub) : null;
    for (const spec of ((s && mech.sous_classes[s]) || {}).choix || []) if (spec.niveau === to) add(spec, spec.nombre || 1);
    // Weapon Mastery: one weapon more each time the class table's count grows (Barbarian 4 and 10, Fighter 4, 10, 16)
    if (grow("bottes d'arme")) add({ capacite: "Bottes d'arme", type: "botte" }, grow("bottes d'arme"));
    return out;
  }
  const api = { setData, fold, gained, effects, extraResources, saves, saveBonus, skillBonus, skillFloor, edge, initiativeBonus, critMin, speedBonus,
    unarmoredAC, capstone, casting, spellLists, attacks, martialDie, monkWeapon, weaponLine, riders, choices, resMap, byLevel };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.Levels = api;
})(typeof window !== "undefined" ? window : this);
