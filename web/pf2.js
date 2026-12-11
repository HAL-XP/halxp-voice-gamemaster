/* Pathfinder 2e on the screens (step 3 of docs/plan_pathfinder.md). Loaded after app.js and using its helpers (el, icon, rollFor,
   rollDamage, say, state, characters, device, putSheet, loadCharacters...). A Pathfinder sheet ("systeme": "pf2") keeps the fields the
   dice, the map and the GM already read (nom, niveau, classe, espece, pv_max, ca, vitesse, attaques, modificateurs) and adds its own:
   "pf2": {perception, sauvegardes {vigueur, reflexes, volonte}, competences {Acrobatie: rang}, ...}, a rank being 0 untrained,
   1 trained, 2 expert, 3 master, 4 legendary (bonus = level + 2 x rank; untrained 0). Data: /api/pf2/<file> (data/pf2, in the table's language). Texts: t("pf2.*") for the screen, said() for what the GM reads. */
window.pf2 = (() => {
  const data = {};
  const load = async name => data[name] || (data[name] = await fetch("/api/pf2/" + name).then(r => r.ok ? r.json() : []).catch(() => []));
  const EN = (window.L10N?.lang || "fr") === "en", TABLE_EN = (window.L10N?.tableLang || "fr") === "en";          // this screen's language; the table's (what the GM reads)
  const RANK_LETTER = EN ? ["U", "T", "E", "M", "L"] : ["U", "Q", "E", "M", "L"];
  const RANK_WORD = EN ? ["untrained", "trained", "expert", "master", "legendary"] : ["non qualifié", "qualifié", "expert", "maître", "légendaire"];
  const ABIL = EN ? { FOR: "Strength", DEX: "Dexterity", CON: "Constitution", INT: "Intelligence", SAG: "Wisdom", CHA: "Charisma" }
    : { FOR: "Force", DEX: "Dextérité", CON: "Constitution", INT: "Intelligence", SAG: "Sagesse", CHA: "Charisme" };
  const ABBR = EN ? { FOR: "STR", DEX: "DEX", CON: "CON", INT: "INT", SAG: "WIS", CHA: "CHA" } : { FOR: "FOR", DEX: "DEX", CON: "CON", INT: "INT", SAG: "SAG", CHA: "CHA" };
  const SAVES = { vigueur: ["Vigueur", "CON", "Fortitude"], reflexes: ["Réflexes", "DEX", "Reflex"], volonte: ["Volonté", "SAG", "Will"] };
  const SKILLS = { Acrobatie: "DEX", Arcanes: "INT", Athlétisme: "FOR", Artisanat: "INT", Supercherie: "CHA", Diplomatie: "CHA", Intimidation: "CHA",
    Connaissance: "INT", Médecine: "SAG", Nature: "SAG", Occultisme: "INT", Représentation: "CHA", Religion: "SAG", Société: "INT", Discrétion: "DEX", Survie: "SAG", Larcin: "DEX" };
  const EN_SKILL = { Acrobatics: "Acrobatie", Arcana: "Arcanes", Athletics: "Athlétisme", Crafting: "Artisanat", Deception: "Supercherie", Diplomacy: "Diplomatie",
    Intimidation: "Intimidation", Lore: "Connaissance", Medicine: "Médecine", Nature: "Nature", Occultism: "Occultisme", Performance: "Représentation",
    Religion: "Religion", Society: "Société", Stealth: "Discrétion", Survival: "Survie", Thievery: "Larcin" };
  const FR_SKILL = Object.fromEntries(Object.entries(EN_SKILL).map(([en, fr]) => [fr, en]));          // the sheet keeps the French names; screens and GM may want English
  const skillName = (fr, english = EN) => english ? FR_SKILL[fr] || fr : fr;
  const saveName = (k, english = EN) => english ? SAVES[k][2] : SAVES[k][0];
  const speak = (key, params) => window.L10N ? L10N.proto(key, params) : key;          // a message for the GM, in the table's language
  const said = speak;
  const metres = m => window.L10N ? L10N.len(m) : `${String(m).replace(".", ",")} m`;
  const toSkill = s => EN_SKILL[s] || (/ Lore$/.test(s) ? "Connaissance" : s);          // a skill as data names it (English on an English table) to the sheet's key
  const prof = (level, rank) => rank > 0 ? level + 2 * rank : 0;
  const lv = c => Math.max(1, Number(c.niveau) || 1);
  const mod = (c, k) => Number((c.modificateurs || {})[k]) || 0;
  const of = c => c.pf2 || {};

  /* ---------- the bonus of a roll the GM asks for, read from the sheet ---------- */
  function bonus(c, jet) {
    const f = fold(jet), p = of(c);
    if (/perception|initiative/.test(f) && !Object.keys(SKILLS).some(s => f.includes(fold(s)) || f.includes(fold(FR_SKILL[s] || s)))) return mod(c, "SAG") + prof(lv(c), p.perception || 0);
    for (const [k, [name, ab, en]] of Object.entries(SAVES)) if (f.includes(fold(name)) || f.includes(fold(en))) return mod(c, ab) + prof(lv(c), (p.sauvegardes || {})[k] || 0);
    for (const [name, ab] of Object.entries(SKILLS)) if (f.includes(fold(name)) || f.includes(fold(FR_SKILL[name] || name))) return mod(c, ab) + prof(lv(c), (p.competences || {})[name] || 0);
    const a = (c.attaques || []).find(x => x.nom && f.includes(fold(x.nom)));
    if (a) return (parseInt(String(a.bonus).replace("+", ""), 10) || 0) + penalty(c, a);
    if (/attaque de sort|spell attack/.test(f)) return (c.sort_attaque || 0) + penalty(c, { traits: [] });
    if (/test nu|flat/.test(f)) return 0;
    return null;
  }

  /* ---------- the multiple attack penalty: attacks made this turn, by the server's count and this screen's ---------- */
  const made = {};
  const turnKey = () => [state.combat?.round, state.combat?.tour].join("|");
  const attacksSoFar = c => {
    if (!state.combat || state.combat.tour !== c.nom) return 0;
    const here = made[c.nom]?.key === turnKey() ? made[c.nom].n : 0;
    return Math.max(here, Number(((state.pf2 || {}).attaques || {})[c.nom]) || 0);
  };
  const agile = a => (a.traits || []).some(x => fold(x).startsWith("agile"));
  const penalty = (c, a) => { const n = attacksSoFar(c); return !n ? 0 : n === 1 ? (agile(a) ? -4 : -5) : (agile(a) ? -8 : -10); };
  function strike(c, a) {
    const base = parseInt(String(a.bonus).replace("+", ""), 10) || 0, pen = penalty(c, a), n = attacksSoFar(c);
    made[c.nom] = { key: turnKey(), n: n + 1 };
    rollFor(c, said("pf2.strike_roll", { weapon: a.nom }) + (pen ? said("pf2.penalty_roll", { n: pen }) : "") + (typeof target === "string" && target ? said("proto.against") + target : ""), base + pen);
  }

  /* ---------- the actions of a turn: 3 pips and the reaction, ticked by the player ---------- */
  const spent = {};
  function actionPips(c) {
    const mine = state.combat?.tour === c.nom, key = turnKey();
    if (!state.combat) return null;
    const n = Number(((state.pf2 || {}).actions || {})[c.nom]) || 3;
    const s = spent[c.nom] = spent[c.nom]?.key === key ? spent[c.nom] : { key, used: 0, reaction: spent[c.nom]?.reaction && !mine ? spent[c.nom].reaction : false };
    const pip = (on, label, fn, cls = "") => { const b = el("button", { type: "button", className: "pf2-pip " + cls + (on ? " used" : ""), title: label, ariaLabel: label }); b.onclick = fn; return b; };
    return el("div", { className: "pf2-actions" }, el("small", { textContent: mine ? t("pf2.my_actions") : t("pf2.not_my_turn") }),
      ...Array.from({ length: n }, (_, i) => pip(i < s.used, t("pf2.action_n", { n: i + 1 }), () => { s.used = i < s.used ? i : i + 1; renderSheet(); }, mine ? "" : "off")),
      pip(s.reaction, t("pf2.reaction"), () => { s.reaction = !s.reaction; renderSheet(); }, "reaction"));
  }

  /* ---------- the in-game sheet ---------- */
  function sheet(card, c) {
    const hp = (state.pv || {})[c.nom] || { pv: c.pv_max, max: c.pv_max }, pct = Math.max(0, Math.min(100, 100 * hp.pv / (hp.max || 1)));
    const p = of(c), conds = ((state.etats || {})[c.nom] || []), heroes = Number(((state.pf2 || {}).heroisme || {})[c.nom] ?? 1);
    const dying = conds.map(x => /^mourant (\d+)/i.exec(x)).find(Boolean);
    const row = (name, detail, value, fn, kind = "dice") => {
      const b = el("button", { type: "button", className: "act" }, icon(kind), el("span", { className: "what" }, el("span", { className: "label", textContent: name }),
        detail ? el("em", { textContent: detail }) : ""), el("strong", { textContent: value }));
      if (fn) b.onclick = fn; else b.disabled = true;
      return b;
    };
    const head = (kind, text) => el("h2", { className: "sec" }, icon(kind), el("span", { textContent: text }));
    const rankTag = r => el("small", { className: "pf2-rank r" + (r || 0), title: RANK_WORD[r || 0], textContent: RANK_LETTER[r || 0] });
    const perception = mod(c, "SAG") + prof(lv(c), p.perception || 0);
    card.replaceChildren(
      el("header", {}, el("img", { src: ART + portraitOf(c.nom), alt: "", className: "face-open" }),
        el("div", {}, el("h1", { textContent: c.nom }), el("small", { textContent: [c.classe, c.espece, c.heritage, t("pf2.level_n", { n: lv(c) })].filter(Boolean).join(", ") }))),
      el("div", { className: "vitals" },
        el("div", { className: "vital" }, el("b", {}, String(hp.pv), el("small", { textContent: ` / ${hp.max}` })), el("small", { textContent: t("pf2.hp") }),
          el("div", { className: "bar" + (pct <= 34 ? " low" : "") }, el("i", { style: `width:${pct}%` }))),
        el("div", { className: "vital" }, el("b", { textContent: c.ca ?? "?" }), el("small", { textContent: t("pf2.ac") })),
        el("div", { className: "vital" }, el("b", { textContent: metres(c.vitesse ?? 7.5) }), el("small", { textContent: t("pf2.speed") }))),
      el("p", { className: "pf2-heroes", title: t("pf2.hero_points_title") }, t("pf2.hero_points") + " ",
        ...Array.from({ length: 3 }, (_, i) => el("i", { className: i < heroes ? "full" : "" }))),
      ...(typeof owed === "function" && owed(c) ? [el("button", { type: "button", className: "levelup-call", onclick: () => levelUp(c) }, icon("path"),
        el("span", {}, el("b", { textContent: t("pf2.level_up_to", { n: lv(c) + 1 }) }), el("small", { textContent: t("pf2.gm_grants") })))] : []),
      ...(conds.length ? [el("p", { className: "warn small", textContent: conds.join(", ") })] : []),
      ...(dying ? [el("div", { className: "dying" }, el("b", { textContent: t("pf2.dying_n", { n: dying[1] }) }),
        el("small", { textContent: t("pf2.recovery_asked") }),
        ...(heroes ? [(() => { const b = el("button", { type: "button", textContent: t("pf2.spend_heroes") }); b.onclick = () => say(said("pf2.spends_heroes", { name: c.nom })); return b; })()] : []))] : []),
      ...(actionPips(c) ? [actionPips(c)] : []),
      el("div", { className: "abils" }, ...Object.keys(ABIL).map(k => el("button", { type: "button", disabled: true, title: ABIL[k] }, el("small", { textContent: ABBR[k] }), el("b", { textContent: signed(mod(c, k)) })))),
      row(t("pf2.perception_initiative"), RANK_WORD[p.perception || 0], signed(perception), () => rollFor(c, "Perception", perception), "eye"),
      head("sword", t("pf2.strikes")),
      ...(c.attaques || []).map(a => {
        const base = parseInt(String(a.bonus).replace("+", ""), 10) || 0, pen = penalty(c, a);
        const r = row(a.nom, [pen ? t("pf2.penalty_this_turn", { n: pen }) : "", (a.traits || []).join(", ")].filter(Boolean).join(" · "), signed(base + pen), () => strike(c, a), /arc|arbal|fronde|sarbacane/.test(fold(a.nom)) ? "bow" : "sword");
        if (!a.degats) return r;
        const dmg = el("button", { type: "button", className: "dmg", title: t("pf2.damage_title", { damage: a.degats }) }, icon("burst"), String(a.degats).split(" ")[0]);
        dmg.onclick = () => rollDamage(c, a);
        return el("div", { className: "attack-row" }, r, dmg);
      }),
      ...((c.sorts_connus || []).length ? [head("star", c.sort_dd ? t("pf2.spells_dc", { dc: c.sort_dd, attack: signed(c.sort_attaque || 0) }) : t("pf2.spells")),
        ...c.sorts_connus.map(s => row(s.nom, `${s.niveau ? t("pf2.rank_n", { n: s.niveau }) : t("pf2.cantrip")}${s.actions ? ", " + tn("pf2.n_actions", s.actions) : ""}`, "",
          () => say(said("proto.casts", { name: c.nom, spell: s.nom, target: typeof target === "string" && target ? said("proto.on") + target : "" })), "star"))] : []),
      head("dice", t("pf2.saves")),
      ...Object.entries(SAVES).map(([k, [name, ab]]) => { const r = (p.sauvegardes || {})[k] || 0, b = mod(c, ab) + prof(lv(c), r);
        const x = row(saveName(k), "", signed(b), () => rollFor(c, said("pf2.save_roll", { save: saveName(k, TABLE_EN) }), b)); x.querySelector(".label").append(" ", rankTag(r)); return x; }),
      head("dice", t("pf2.skills")),
      el("div", { className: "skills-grid pf2-skills" }, ...Object.entries(SKILLS).map(([name, ab]) => {
        const r = (p.competences || {})[name] || 0, b = mod(c, ab) + prof(lv(c), r);
        const x = el("button", { type: "button", className: "skill" + (r ? " trained" : "") }, rankTag(r), el("span", { textContent: skillName(name) }), el("b", { textContent: signed(b) }));
        x.onclick = () => rollFor(c, said("pf2.skill_roll", { skill: skillName(name, TABLE_EN) }), b);
        return x;
      })),
      ...(state.started && !state.combat && hp.pv > 0 ? [(() => { const b = el("button", { type: "button", textContent: t("pf2.offer_rest") });
        b.onclick = () => say(said("pf2.offers_rest", { name: c.nom })); return el("div", { className: "rest-row" }, b); })()] : []),
      ...((c.inventaire || []).length ? [head("bag", t("pf2.equipment")), el("p", { className: "small", textContent: c.inventaire.map(i => i.nom + (i.qte > 1 ? " x" + i.qte : "")).join(", ") })] : []));
  }

  /* ---------- the guided creation ---------- */
  const boostsOf = list => {          // ["CON", "SAG", "libre"] or ["Two free ability boosts"]: the fixed boosts and the number of free ones
    let free = 0, fixed = [];
    for (const x of list || []) {
      if (ABIL[x]) fixed.push(x);
      else if (x === "libre") free += 1;
      else { const m = /(two|deux|2)/i.test(x) ? 2 : 1; free += /free|libre/i.test(x) ? m : 0; }
    }
    return { fixed, free };
  };
  const ranked = (list, word) => {          // "Expert in martial weapons" -> 2 when the line names word
    const line = (list || []).find(l => l.toLowerCase().includes(word));
    return !line || /untrained/i.test(line) ? 0 : /legendary/i.test(line) ? 4 : /master/i.test(line) ? 3 : /expert/i.test(line) ? 2 : /trained/i.test(line) ? 1 : 0;
  };
  /* ---------- the numbers of a sheet, from what it keeps (pf2: base HP, weapons with their attribute and rank, armour) ---------- */
  const WORDS = TABLE_EN ? { Slashing: "slashing", Piercing: "piercing", Bludgeoning: "bludgeoning" } : { Slashing: "tranchants", Piercing: "perforants", Bludgeoning: "contondants" };
  function weapon(w, rank) {          // an item of data/pf2/equipement.json as a weapon of the sheet
    const finesse = (w.traits_en || []).some(x => /finesse/i.test(x)), ranged = w.type === "distance";
    return { nom: w.nom, de: w.degats?.de || "1d4", type: WORDS[(w.degats?.type_en || [])[0]] || "", traits: w.traits || [], categorie: w.categorie, groupe: w.groupe_en || "",
      finesse, distance: ranged, rang: rank };
  }
  function derive(c) {
    const L = lv(c), m = c.modificateurs || {}, p = c.pf2 || (c.pf2 = {});
    c.pv_max = (p.pv_ascendance || 0) + ((p.pv_classe || 0) + (m.CON || 0)) * L;
    const a = p.armure || { ca: 0, dex_max: null, rang: 1 };
    c.ca = 10 + Math.min(m.DEX || 0, a.dex_max ?? 99) + prof(L, a.rang ?? 1) + (a.ca || 0);
    c.attaques = (p.armes || []).map(w => {
      const ab = w.distance || (w.finesse && (m.DEX || 0) > (m.FOR || 0)) ? m.DEX || 0 : m.FOR || 0, dmg = w.distance ? 0 : m.FOR || 0;
      return { nom: w.nom, bonus: signed(ab + prof(L, w.rang || 0)), degats: `${w.de}${dmg ? signed(dmg) : ""} ${w.type}`.trim(), traits: w.traits || [] };
    });
    if (p.carac_cle) p.dd_classe = 10 + (m[p.carac_cle] || 0) + prof(L, p.rang_classe || 1);
    if (c.sort_carac) { c.sort_attaque = (m[c.sort_carac] || 0) + prof(L, p.rang_sorts || 1); c.sort_dd = 10 + c.sort_attaque; }
    return c;
  }
  /* what a level brings a class (its table, data/pf2/classes.json): feats, skill increases, boosts */
  function gains(cls, level) {
    const list = ((cls?.capacites_par_niveau_en || {})[String(level)] || []).map(x => x.toLowerCase());
    const has = w => list.some(x => x.includes(w));
    return { classFeat: list.some(x => x.endsWith(" feat") && !/skill|general|ancestry/.test(x)), skillFeat: has("skill feat"), generalFeat: has("general feat"),
      ancestryFeat: has("ancestry feat") || level === 1, skillIncrease: has("skill increase"), boosts: has("attribute boosts") && level > 1, features: list };
  }
  /* choosing feats: cards filtered by kind and level, the prerequisites shown */
  function featStep(feats, pick, level, draw, ancestryId = pick.ascendance?.id, classId = pick.classe?.id) {
    const g = gains(pick.classe, level), out = [];
    const block = (label, key, filter) => {
      const list = feats.filter(f => f.niveau <= level && filter(f));
      out.push(el("p", { className: "small" }, el("b", { textContent: label })));
      out.push(...list.map(f => card(f.nom, (f.prerequis ? t("pf2.prerequisites", { what: f.prerequis }) + " " : "") + (f.texte || ""), pick[key] === f, () => { pick[key] = f; draw(); })));
    };
    if (g.ancestryFeat) block(t("pf2.ancestry_feat"), "donAscendance", f => f.type === ancestryId);
    if (g.classFeat) block(t("pf2.class_feat"), "donClasse", f => f.type === classId);
    if (g.skillFeat) block(t("pf2.skill_feat"), "donCompetence", f => f.type === "competence");
    if (g.generalFeat) block(t("pf2.general_feat"), "donGeneral", f => f.type === "general" || f.type === "competence");
    return out;
  }
  function card(title, text, on, fn, extra = []) {
    const b = el("button", { type: "button", className: "lane pf2-card" + (on ? " on" : "") }, el("h4", { textContent: title }), el("p", { className: "small", textContent: text || "" }), ...extra);
    b.onclick = fn;
    return b;
  }
  async function create(onDone) {
    const [anc, bgs, cls, eq, spells] = await Promise.all(["ascendances", "historiques", "classes", "equipement", "sorts"].map(load));
    const d = document.getElementById("pf2-create") || document.body.appendChild(el("dialog", { id: "pf2-create", className: "pf2-create" }));
    const pick = { step: 0, nom: "", ascendance: null, heritage: null, historique: null, bgBoost: null, classe: null, cle: null, choix: {},
      libres: [], ancLibres: [], bgLibre: null, competences: [], donAscendance: null, donClasse: null, donCompetence: null, arme: null, armure: null, bouclier: false, tours: [], rang1: [] };
    // the screens' order: the class before the background, so the background can be advised for the class's key attribute (the helper);
    // the code keeps its own numbering of the steps (0 ancestry, 1 heritage, 2 background, 3 class...)
    const STEP = [0, 1, 3, 2, 4, 5, 6, 7, 8, 9];
    const steps = STEP.map(i => ["ancestry", "heritage", "background", "class", "attributes", "skills", "feats", "equipment", "spells", "name"][i]).map(k => t("pf2.step." + k));
    const feats = await load("dons");
    const caster = () => pick.classe && /cleric|wizard/.test(pick.classe.id);
    const tradition = () => pick.classe?.id === "cleric" ? "divine" : "arcane";
    const mods = () => {
      const m = { FOR: 0, DEX: 0, CON: 0, INT: 0, SAG: 0, CHA: 0 }, add = k => { if (k) m[k] += 1; };
      const a = pick.ascendance ? boostsOf(pick.ascendance.primes) : { fixed: [] };
      a.fixed.forEach(add); pick.ancLibres.forEach(add); (pick.ascendance?.defaut || []).forEach(k => { if (ABIL[k]) m[k] -= 1; });
      add(pick.bgBoost); add(pick.bgLibre); add(pick.cle); pick.libres.forEach(add);
      return m;
    };
    const skillSlots = () => {          // the class's trained skills: fixed ones, a choice of two, and a number plus Intelligence
      const lines = pick.classe?.competences_en || [], fixed = [], either = [];
      let more = 0;
      for (const l of lines) {
        const n = /equal to (\d+) plus/i.exec(l);
        if (n) { more += Number(n[1]); continue; }
        if (/determined by/i.test(l)) { more += 1; continue; }          // the deity's skill, the racket's: chosen here with the others
        const choice = /choice of (\w+) or (\w+)/i.exec(l);
        if (choice) { either.push([EN_SKILL[choice[1]], EN_SKILL[choice[2]]]); continue; }
        const one = /Trained in (\w+)/i.exec(l);
        if (one && EN_SKILL[one[1]]) fixed.push(EN_SKILL[one[1]]);
      }
      return { fixed, either, more: Math.max(0, more + mods().INT) };
    };
    const given = () => {          // the skills trained without choosing: the background's and the class's fixed ones
      const bg = (pick.historique?.competences || []).map(s => toSkill(s.split(" (")[0])).filter(s => SKILLS[s]);
      return [...new Set([...bg, ...skillSlots().fixed])];
    };
    const build = () => {
      const m = mods(), c = pick.classe, a = pick.ascendance;
      const weaponRank = cat => cat === "unarmed" ? ranked(c.attaques_en, "unarmed") : ranked(c.attaques_en, cat + " weapons");
      const armorRank = cat => ranked(c.defenses_en, "all armor") || ranked(c.defenses_en, cat + " armor") || (cat === "unarmored" ? ranked(c.defenses_en, "unarmored") : 0);
      const fist = eq.find(x => x.id === "fist");
      const skills = {};
      for (const s of [...given(), ...pick.competences]) skills[s] = 1;
      const key = pick.cle || (c.carac_cle || [])[0];
      const feats = [pick.donAscendance, pick.donClasse, pick.donCompetence].filter(Boolean);
      const sheet = {
        nom: pick.nom.trim(), systeme: "pf2", niveau: 1, classe: c.nom, espece: a.nom, heritage: pick.heritage?.nom || "", historique: pick.historique?.nom || "",
        modificateurs: m, vitesse: (a.vitesse_m || 7.5) + 0, maitrise: 0,
        pf2: { classe_id: c.id, ascendance_id: a.id, pv_ascendance: a.pv || 0, pv_classe: c.pv_par_niveau || 0,
          perception: c.maitrise?.perception || 1, sauvegardes: { vigueur: c.maitrise?.vigueur || 1, reflexes: c.maitrise?.reflexes || 1, volonte: c.maitrise?.volonte || 1 },
          competences: skills, carac_cle: key, choix: Object.fromEntries(Object.entries(pick.choix).map(([g, o]) => [g, o.nom])), heroisme: 1,
          armes: [pick.arme, fist].filter(Boolean).map(w => weapon(w, weaponRank(w.categorie))),
          armure: { nom: pick.armure?.nom || said("pf2.no_armor"), ca: pick.armure?.ca || 0, dex_max: pick.armure?.dex_max ?? null, categorie: pick.armure?.categorie || "unarmored", rang: armorRank(pick.armure?.categorie || "unarmored") },
          dons: feats.map(f => ({ nom: f.nom, niveau: 1, type: f.type })) },
        inventaire: [pick.arme, pick.armure, pick.bouclier ? eq.find(x => x.genre === "bouclier" && x.id === "wooden-shield") : null].filter(Boolean).map(x => ({ nom: x.nom, qte: 1, genre: x.genre === "arme" ? "arme" : x.genre === "bouclier" ? "bouclier" : "armure" })),
        capacites: [...Object.values(c.capacites || {}).filter(x => Number(x.niveau) <= 1).map(x => `${x.nom}${said("pf2.colon")}${x.texte}`), ...feats.map(f => `${f.nom} ${said("pf2.feat_tag")}${said("pf2.colon")}${f.texte || ""}`)].join(String.fromCharCode(10)),
      };
      if (caster()) {
        Object.assign(sheet, { sort_carac: c.id === "cleric" ? "SAG" : "INT", emplacements: { 1: 2 },
          sorts_connus: [...pick.tours.map(s => ({ nom: s.nom, niveau: 0, actions: s.actions })), ...pick.rang1.map(s => ({ nom: s.nom, niveau: 1, actions: s.actions }))] });
      }
      return derive(sheet);
    };
    const ready = () => [
      !!pick.ascendance, !!pick.heritage, !!pick.historique && !!pick.bgBoost && !!pick.bgLibre, !!pick.classe && groups().every(([g]) => pick.choix[g]) && !!(pick.cle || (pick.classe.carac_cle || []).length === 1),
      pick.libres.length === 4 && pick.ancLibres.length === (pick.ascendance ? boostsOf(pick.ascendance.primes).free : 0),
      pick.competences.length === skillSlots().more + skillSlots().either.length,
      !!pick.donAscendance && (!gains(pick.classe, 1).classFeat || !!pick.donClasse) && (!gains(pick.classe, 1).skillFeat || !!pick.donCompetence), !!pick.arme, !caster() || (pick.tours.length === 5 && pick.rang1.length === 2), !!pick.nom.trim()];
    /* the helper (Alex, 11 Dec 2026: « le helper de création de perso qui guide le joueur »): a word on each step, the advised choice
       marked on its card, « Choose for me » for this step and « The rest for me » to the name. The advice follows what is already chosen. */
    const ORDER = { FOR: ["FOR", "CON", "DEX", "SAG"], DEX: ["DEX", "CON", "SAG", "CHA"], INT: ["INT", "DEX", "CON", "SAG"], SAG: ["SAG", "CON", "FOR", "CHA"], CHA: ["CHA", "DEX", "CON", "SAG"] };
    const PRIORITY = { fighter: ["Athlétisme", "Intimidation", "Acrobatie", "Survie", "Médecine", "Société"], cleric: ["Médecine", "Diplomatie", "Religion", "Société", "Nature", "Survie"],
      rogue: ["Discrétion", "Larcin", "Acrobatie", "Supercherie", "Diplomatie", "Société", "Athlétisme", "Intimidation", "Arcanes", "Survie", "Médecine", "Représentation", "Nature", "Occultisme"],
      wizard: ["Arcanes", "Occultisme", "Société", "Artisanat", "Médecine", "Diplomatie"] };
    const keyOf = () => pick.cle || (pick.classe?.carac_cle || []).find(k => ABIL[k]) || "FOR";
    const order = () => ORDER[keyOf()] || ORDER.FOR;
    const harms = x => /dégâts|damage/i.test(x.texte || "");
    const advice = {
      ancestry: () => anc.find(a => a.id === "human") || anc[0],
      heritage: () => (pick.ascendance?.heritages || [])[0],
      background: () => bgs.find(b => (b.primes || []).includes(keyOf())) || bgs[0],
      klass: () => pick.classe || cls.find(c => c.id === "fighter") || cls[0],
      weapons: () => {
        const c = pick.classe, wRank = cat => cat === "unarmed" ? 1 : ranked(c?.attaques_en, cat + " weapons");
        const list = eq.filter(x => x.genre === "arme" && x.categorie !== "unarmed" && !/shield/.test(x.id) && wRank(x.categorie) > 0);
        const die = x => Number(String(x.degats?.de || "1d4").split("d")[1]) || 4, finesse = x => (x.traits_en || []).some(t => /finesse/i.test(t));
        return [...list].sort((a, b) => (keyOf() !== "FOR" && mods().DEX >= mods().FOR ? finesse(b) - finesse(a) : 0) || die(b) - die(a))[0];          // no Strength class: a finesse weapon
      },
      armor: () => {
        const c = pick.classe, aRank = cat => ranked(c?.defenses_en, "all armor") || ranked(c?.defenses_en, cat + " armor") || (cat === "unarmored" ? 1 : 0);
        const dex = mods().DEX, worth = a => (a.ca || 0) + Math.min(dex, a.dex_max ?? 99);
        return [...eq.filter(x => x.genre === "armure" && aRank(x.categorie) > 0)].sort((a, b) => worth(b) - worth(a))[0];
      },
    };
    function choose(s) {          // the advised choice of one step, written into pick
      if (s === 0 && !pick.ascendance) Object.assign(pick, { ascendance: advice.ancestry(), heritage: null, ancLibres: [] });
      if (s === 1 && !pick.heritage) pick.heritage = advice.heritage() || null;
      if (s === 2) {
        if (!pick.historique) Object.assign(pick, { historique: advice.background(), bgBoost: null, bgLibre: null });
        const h = pick.historique;
        if (!pick.bgBoost) pick.bgBoost = (h.primes || []).includes(keyOf()) ? keyOf() : (h.primes || []).find(k => ABIL[k]) || null;
        if (!pick.bgLibre) pick.bgLibre = order().find(k => k !== pick.bgBoost) || null;
      }
      if (s === 3) {
        if (!pick.classe) { const c = advice.klass(); Object.assign(pick, { classe: c, choix: {}, cle: null, competences: [], tours: [], rang1: [] }); }
        if (!pick.cle) pick.cle = (pick.classe.carac_cle || []).find(k => ABIL[k]) || null;
        for (const [g, v] of groups()) if (!pick.choix[g]) pick.choix[g] = Object.values(v.options)[0];
      }
      if (s === 4) {
        const fixed = pick.ascendance ? boostsOf(pick.ascendance.primes) : { fixed: [], free: 0 };
        if (pick.ancLibres.length < fixed.free) pick.ancLibres = order().filter(k => !fixed.fixed.includes(k)).concat(Object.keys(ABIL).filter(k => !order().includes(k) && !fixed.fixed.includes(k))).slice(0, fixed.free);
        if (pick.libres.length < 4) pick.libres = [...order()];
      }
      if (s === 5) {
        const slots = skillSlots(), have = given(), count = slots.more + slots.either.length;
        const want = [...slots.either.map(([x, y]) => [x, y].find(k => !have.includes(k)) || x), ...(PRIORITY[pick.classe?.id] || []), ...Object.keys(SKILLS)];
        pick.competences = [...new Set(want.filter(k => SKILLS[k] && !have.includes(k)))].slice(0, count);
      }
      if (s === 6) {
        const g = gains(pick.classe, 1), first = filter => { const list = feats.filter(f => f.niveau <= 1 && filter(f)); return list.find(f => !f.prerequis) || list[0] || null; };
        if (g.ancestryFeat && !pick.donAscendance) pick.donAscendance = first(f => f.type === pick.ascendance?.id);
        if (g.classFeat && !pick.donClasse) pick.donClasse = first(f => f.type === pick.classe?.id);
        if (g.skillFeat && !pick.donCompetence) pick.donCompetence = first(f => f.type === "competence");
      }
      if (s === 7) {
        if (!pick.arme) pick.arme = advice.weapons() || null;
        if (!pick.armure) pick.armure = advice.armor() || null;
        const two = (pick.arme?.traits_en || []).some(t => /two-hand/i.test(t)) || /great|maul|halberd|guisarme|ranseur|scythe|longspear|lance/.test(pick.arme?.id || "");
        const shieldOk = (pick.classe?.defenses_en || []).some(l => /all armor|shield/i.test(l)) || /fighter|cleric/.test(pick.classe?.id || "");
        pick.bouclier = shieldOk && !two;
      }
      if (s === 8 && caster()) {
        const list = spells.filter(x => (x.traditions || []).includes(tradition()));
        const ranked1 = list.filter(x => x.rang === 1), heal = ranked1.find(x => x.id === "heal");
        if (pick.tours.length < 5) pick.tours = [...list.filter(x => x.tour_de_magie)].sort((a, b) => harms(b) - harms(a)).slice(0, 5);
        if (pick.rang1.length < 2) pick.rang1 = [...new Set([...(heal ? [heal] : []), ...[...ranked1].sort((a, b) => harms(b) - harms(a))])].slice(0, 2);
      }
      if (s === 9 && !pick.nom.trim()) pick.nom = names.length ? names[Math.floor(Math.random() * names.length)] : "";
    }
    let names = [];
    fetch("/static/quickstart.json").then(r => r.ok ? r.json() : {}).then(q => { names = q.noms || []; }).catch(() => {});
    const advised = s => {          // what the helper would take at this step, to mark it (nothing changes in pick)
      if (s === 0) return [advice.ancestry()];
      if (s === 1) return [advice.heritage()];
      if (s === 2) return [advice.background()];
      if (s === 3) return pick.classe ? groups().map(([, v]) => Object.values(v.options)[0]) : [advice.klass()];
      if (s === 7) return [advice.weapons(), advice.armor()];
      return [];
    };
    const badge = on => on ? [el("small", { className: "pf2-advised", textContent: t("pf2.advised") })] : [];
    function guide(s) {          // the helper's word on this step
      const key = ["ancestry", "heritage", "background", "class", "attributes", "skills", "feats", "equipment", "spells", "name"][s];
      return el("p", { className: "pf2-guide" }, el("b", { textContent: t("pf2.guide_title") }), " ",
        t("pf2.guide." + key, { key: ABIL[keyOf()] || "", order: order().map(k => ABIL[k]).join(", "), skills: (PRIORITY[pick.classe?.id] || []).slice(0, 4).map(k => skillName(k)).join(", ") || "-" }));
    }
    const groups = () => Object.entries(pick.classe?.choix || {}).filter(([, v]) => v && v.options && Object.keys(v.options).length);          // the choices of the class (doctrine, divine font, school, thesis, racket)
    const boostRow = (label, count, chosen, taken = []) => el("div", { className: "pf2-boosts" }, el("b", { textContent: label }), ...Object.keys(ABIL).map(k => {
      const on = chosen.includes(k), b = el("button", { type: "button", className: "bag-chip" + (on ? " on" : ""), textContent: ABBR[k], disabled: !on && (chosen.length >= count || taken.includes(k)) });
      b.onclick = () => { const i = chosen.indexOf(k); if (i >= 0) chosen.splice(i, 1); else chosen.push(k); draw(); };
      return b;
    }));
    function body() {
      const s = STEP[pick.step];
      const tip = advised(s);
      if (s === 0) return [guide(s), ...anc.map(a => card(a.nom, `${a.pv} ${t("pf2.hp")}, ${metres(a.vitesse_m)}. ${a.texte || ""}`, pick.ascendance === a, () => { Object.assign(pick, { ascendance: a, heritage: null, ancLibres: [] }); draw(); }, badge(tip.includes(a))))];
      if (s === 1) return [guide(s), ...(pick.ascendance?.heritages || []).map(h => card(h.nom, h.texte, pick.heritage === h, () => { pick.heritage = h; draw(); }, badge(tip.includes(h))))];
      if (s === 2) return [guide(s), ...(pick.historique ? [el("div", { className: "pf2-boosts" }, el("b", { textContent: t("pf2.background_boost") }), ...pick.historique.primes.map(k => {
        const b = el("button", { type: "button", className: "bag-chip" + (pick.bgBoost === k ? " on" : ""), textContent: ABIL[k] || k }); b.onclick = () => { pick.bgBoost = k; if (pick.bgLibre === k) pick.bgLibre = null; draw(); }; return b; }),
        el("b", { textContent: t("pf2.and_one_free") }), ...Object.keys(ABIL).map(k => { const b = el("button", { type: "button", className: "bag-chip" + (pick.bgLibre === k ? " on" : ""), textContent: ABBR[k], disabled: k === pick.bgBoost });
          b.onclick = () => { pick.bgLibre = k; draw(); }; return b; }))] : []),
        ...bgs.map(b => card(b.nom, b.texte, pick.historique === b, () => { Object.assign(pick, { historique: b, bgBoost: null, bgLibre: null }); draw(); }, badge(tip.includes(b))))];
      if (s === 3) {
        const c = pick.classe;
        return [guide(s), ...(c && (c.carac_cle || []).length > 1 ? [el("div", { className: "pf2-boosts" }, el("b", { textContent: t("pf2.key_attribute") }), ...c.carac_cle.map(k => {
          const b = el("button", { type: "button", className: "bag-chip" + (pick.cle === k ? " on" : ""), textContent: ABIL[k] }); b.onclick = () => { pick.cle = k; draw(); }; return b; }))] : []),
          ...groups().flatMap(([g, v]) => [el("p", { className: "small" }, el("b", { textContent: v.nom + t("pf2.colon") }), v.texte || ""),
            ...Object.values(v.options).map(x => card(x.nom, x.texte, pick.choix[g] === x, () => { pick.choix[g] = x; draw(); }, badge(tip.includes(x))))]),
          ...cls.map(c => card(c.nom, t("pf2.hp_per_level", { n: c.pv_par_niveau }) + ` ${c.texte || ""}`, pick.classe === c, () => { Object.assign(pick, { classe: c, choix: {}, cle: (c.carac_cle || []).length === 1 ? c.carac_cle[0] : null, competences: [], tours: [], rang1: [] }); draw(); }, badge(!pick.classe && tip.includes(c))))];
      }
      if (s === 4) {
        const free = pick.ascendance ? boostsOf(pick.ascendance.primes).free : 0, m = mods();
        return [guide(s), el("p", { className: "small", textContent: t("pf2.boost_rule") }),
          ...(free ? [boostRow(t("pf2.ancestry_free_boosts", { n: free }), free, pick.ancLibres, boostsOf(pick.ascendance.primes).fixed)] : []),
          boostRow(t("pf2.four_free_boosts"), 4, pick.libres),
          el("p", { className: "pf2-mods" }, ...Object.keys(ABIL).map(k => el("span", {}, el("small", { textContent: ABBR[k] + " " }), el("b", { textContent: signed(m[k]) }))))];
      }
      if (s === 5) {
        const slots = skillSlots(), have = given();
        const either = slots.either.map(([x, y]) => el("p", { className: "small", textContent: t("pf2.class_gives_either", { a: skillName(x), b: skillName(y) }) }));
        const count = slots.more + slots.either.length;
        return [guide(s), el("p", { className: "small", textContent: t("pf2.already_trained", { list: have.map(x => skillName(x)).join(", ") || t("pf2.nothing") }) + " " + tn("pf2.pick_n_skills", count) }), ...either,
          el("div", { className: "pf2-skills-pick" }, ...Object.keys(SKILLS).filter(s => !have.includes(s)).map(s => {
            const on = pick.competences.includes(s), b = el("button", { type: "button", className: "bag-chip" + (on ? " on" : ""), textContent: skillName(s), disabled: !on && pick.competences.length >= count });
            b.onclick = () => { if (on) pick.competences = pick.competences.filter(x => x !== s); else pick.competences.push(s); draw(); };
            return b;
          }))];
      }
      if (s === 6) return [guide(s), ...featStep(feats, pick, 1, draw)];
      if (s === 7) {
        const c = pick.classe, wRank = cat => cat === "unarmed" ? 1 : ranked(c?.attaques_en, cat + " weapons"), aRank = cat => ranked(c?.defenses_en, "all armor") || ranked(c?.defenses_en, cat + " armor") || (cat === "unarmored" ? 1 : 0);
        const weapons = eq.filter(x => x.genre === "arme" && x.categorie !== "unarmed" && wRank(x.categorie) > 0);
        const armors = eq.filter(x => x.genre === "armure" && aRank(x.categorie) > 0);
        const shieldOk = (c?.defenses_en || []).some(l => /all armor|shield/i.test(l)) || /fighter|cleric/.test(c?.id || "");
        return [guide(s), el("p", { className: "small", textContent: t("pf2.weapon_armor_hint") }),
          el("div", { className: "pf2-skills-pick" }, ...weapons.map(w => { const b = el("button", { type: "button", className: "bag-chip" + (pick.arme === w ? " on" : ""), textContent: `${w.nom} (${w.degats?.de || "?"})` + (tip[0] === w ? " ★" : ""), title: tip[0] === w ? t("pf2.advised") : "" }); b.onclick = () => { pick.arme = w; draw(); }; return b; })),
          el("div", { className: "pf2-skills-pick" }, ...armors.map(a => { const b = el("button", { type: "button", className: "bag-chip" + (pick.armure === a ? " on" : ""), textContent: `${a.nom} (+${a.ca || 0})` + (tip[1] === a ? " ★" : ""), title: tip[1] === a ? t("pf2.advised") : "" }); b.onclick = () => { pick.armure = a; draw(); }; return b; })),
          ...(shieldOk ? [(() => { const b = el("button", { type: "button", className: "bag-chip" + (pick.bouclier ? " on" : ""), textContent: t("pf2.wooden_shield") }); b.onclick = () => { pick.bouclier = !pick.bouclier; draw(); }; return b; })()] : [])];
      }
      if (s === 8) {
        if (!caster()) return [el("p", { className: "small", textContent: t("pf2.no_spells_class") })];
        const list = spells.filter(x => (x.traditions || []).includes(tradition()));
        const chip = (x, arr, max) => { const on = arr.includes(x), b = el("button", { type: "button", className: "bag-chip" + (on ? " on" : ""), textContent: x.nom, title: x.texte || "", disabled: !on && arr.length >= max });
          b.onclick = () => { const i = arr.indexOf(x); if (i >= 0) arr.splice(i, 1); else arr.push(x); draw(); }; return b; };
        return [guide(s), el("p", { className: "small", textContent: t(tradition() === "divine" ? "pf2.spells_divine_hint" : "pf2.spells_arcane_hint") }),
          el("b", { textContent: t("pf2.cantrips_count", { n: pick.tours.length }) }), el("div", { className: "pf2-skills-pick" }, ...list.filter(x => x.tour_de_magie).map(x => chip(x, pick.tours, 5))),
          el("b", { textContent: t("pf2.rank1_count", { n: pick.rang1.length }) }), el("div", { className: "pf2-skills-pick" }, ...list.filter(x => x.rang === 1).map(x => chip(x, pick.rang1, 2)))];
      }
      const input = el("input", { value: pick.nom, maxLength: 40, placeholder: t("pf2.character_name") });
      input.oninput = () => { pick.nom = input.value; foot(); };
      const c = pick.classe && pick.ascendance ? build() : null;
      return [guide(s), input, ...(c ? [el("p", { className: "small", textContent: t("pf2.summary", { ancestry: c.espece, heritage: c.heritage, background: c.historique, klass: c.classe, hp: c.pv_max, ac: c.ca, speed: metres(c.vitesse),
          strikes: c.attaques.map(a => `${a.nom} ${a.bonus} (${a.degats})`).join(", ") }) })] : [])];
    }
    const nav = el("footer", { className: "pf2-nav" }), main = el("div", { className: "pf2-body" }), title = el("h3", {});
    function foot() {
      const ok = ready();
      const back = el("button", { type: "button", textContent: t("pf2.back"), disabled: pick.step === 0 }); back.onclick = () => { pick.step -= 1; draw(); };
      const last = pick.step === steps.length - 1, next = el("button", { type: "button", className: "primary", textContent: last ? t("pf2.create_character") : t("pf2.next"), disabled: !ok[STEP[pick.step]] });
      next.onclick = async () => {
        if (!last) { pick.step += 1; return draw(); }
        const sheet = build(), id = fold(sheet.nom).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "pf2";
        const r = await putSheet(id, sheet);
        if (!r.ok) { next.textContent = t("pf2.failed_retry"); return; }
        d.close(); await loadCharacters(); onDone?.(await r.json());
      };
      const close = el("button", { type: "button", textContent: t("pf2.cancel") }); close.onclick = () => d.close();
      const mine = el("button", { type: "button", className: "pf2-choose", textContent: t("pf2.choose_for_me") });
      mine.onclick = () => { choose(STEP[pick.step]); draw(); };
      const rest = el("button", { type: "button", className: "pf2-rest", textContent: t("pf2.rest_for_me"), hidden: last });
      rest.onclick = () => { for (let i = pick.step; i < steps.length; i++) choose(STEP[i]); pick.step = steps.length - 1; draw(); };
      nav.replaceChildren(close, back, el("small", { textContent: `${pick.step + 1} / ${steps.length}` }), mine, rest, next);
    }
    function draw() { title.textContent = t("pf2.new_character", { step: steps[pick.step] }); main.replaceChildren(...body()); foot(); }
    d.replaceChildren(el("header", {}, title), main, nav);
    draw();
    d.showModal();
  }
  /* ---------- level up, 2 to 5 (Player Core class tables) ---------- */
  const SLOTS = { 1: { 1: 2 }, 2: { 1: 3 }, 3: { 1: 3, 2: 2 }, 4: { 1: 3, 2: 3 }, 5: { 1: 3, 2: 3, 3: 2 } };          // cleric and wizard, Player Core
  // the class features of levels 2 to 5 that change a rank (Player Core: Bravery, perception expertise, reflex expertise, weapon tricks, second doctrine)
  const RANK_RULES = {
    "bravery": p => { p.sauvegardes.volonte = Math.max(p.sauvegardes.volonte || 0, 2); },
    "perception expertise": p => { p.perception = Math.max(p.perception || 0, 2); },
    "reflex expertise": p => { p.sauvegardes.reflexes = Math.max(p.sauvegardes.reflexes || 0, 2); },
    "weapon tricks": p => { for (const w of p.armes || []) if (["simple", "martial", "unarmed"].includes(w.categorie)) w.rang = Math.max(w.rang || 0, 2); },
    "second doctrine": p => { if (/cloîtr|cloistered/i.test(Object.values(p.choix || {}).join(" "))) p.sauvegardes.vigueur = Math.max(p.sauvegardes.vigueur || 0, 2);
      else for (const w of p.armes || []) if (w.categorie === "martial") w.rang = Math.max(w.rang || 0, 1); },
  };
  async function levelUp(c) {
    const [cls, feats, spells] = await Promise.all(["classes", "dons", "sorts"].map(load));
    const klass = cls.find(x => x.id === of(c).classe_id || x.nom === c.classe);
    if (!klass) return;
    const to = lv(c) + 1, g = gains(klass, to), p = of(c);
    const pick = { classe: klass, ascendance: { id: p.ascendance_id }, skill: null, boosts: [], master: null, sorts: [] };
    const slotsNow = SLOTS[lv(c)] || {}, slotsNew = SLOTS[to] || {};
    const owedSpells = c.sort_carac ? Object.entries(slotsNew).map(([r, n]) => [Number(r), n - (slotsNow[r] || 0)]).filter(([, n]) => n > 0) : [];
    const spellCount = owedSpells.reduce((n, [, k]) => n + k, 0);
    const tradition = p.classe_id === "cleric" ? "divine" : "arcane";
    const said = Object.values(klass.capacites || {}).filter(x => Number(x.niveau) === to);
    const d = document.getElementById("pf2-create") || document.body.appendChild(el("dialog", { id: "pf2-create", className: "pf2-create" }));
    const main = el("div", { className: "pf2-body" }), nav = el("footer", { className: "pf2-nav" });
    const ready = () => (!g.skillIncrease || pick.skill) && (!g.boosts || pick.boosts.length === 4) && (!g.classFeat || pick.donClasse) && (!g.skillFeat || pick.donCompetence)
      && (!g.generalFeat || pick.donGeneral) && (!g.ancestryFeat || pick.donAscendance) && (!g.features.includes("fighter weapon mastery") || pick.master) && pick.sorts.length === spellCount;
    const chip = (label, on, fn, disabled = false) => { const b = el("button", { type: "button", className: "bag-chip" + (on ? " on" : ""), textContent: label, disabled: !on && disabled }); b.onclick = fn; return b; };
    function draw() {
      const parts = [el("p", { textContent: t("pf2.levels_to", { name: c.nom, n: to, hp: (p.pv_classe || 0) + mod(c, "CON") }) })];
      if (said.length) parts.push(el("p", { className: "small" }, el("b", { textContent: t("pf2.features") }), said.map(x => `${x.nom}${t("pf2.colon")}${x.texte}`).join(" ")));
      if (g.skillIncrease) {
        parts.push(el("p", { className: "small" }, el("b", { textContent: t("pf2.skill_increase") }), t("pf2.skill_increase_hint")));
        parts.push(el("div", { className: "pf2-skills-pick" }, ...Object.keys(SKILLS).filter(sk => ((p.competences || {})[sk] || 0) < 2).map(sk => {
          const r = (p.competences || {})[sk] || 0;
          return chip(`${skillName(sk)}${t("pf2.colon")}${RANK_WORD[r + 1]}`, pick.skill === sk, () => { pick.skill = sk; draw(); });
        })));
      }
      if (g.boosts) {
        parts.push(el("p", { className: "small" }, el("b", { textContent: t("pf2.four_boosts") }), t("pf2.four_boosts_hint")));
        parts.push(el("div", { className: "pf2-boosts" }, ...Object.keys(ABIL).map(k => chip(ABBR[k], pick.boosts.includes(k), () => { const i = pick.boosts.indexOf(k); if (i >= 0) pick.boosts.splice(i, 1); else pick.boosts.push(k); draw(); }, pick.boosts.length >= 4))));
      }
      if (g.features.includes("fighter weapon mastery")) {
        parts.push(el("p", { className: "small" }, el("b", { textContent: t("pf2.weapon_mastery") }), t("pf2.weapon_mastery_hint")));
        parts.push(el("div", { className: "pf2-skills-pick" }, ...(p.armes || []).filter(w => w.categorie !== "unarmed").map(w => chip(w.nom, pick.master === w.nom, () => { pick.master = w.nom; draw(); }))));
      }
      parts.push(...featStep(feats, pick, to, draw, p.ascendance_id, p.classe_id));
      if (spellCount) {
        const max = Math.max(...Object.keys(slotsNew).map(Number));
        parts.push(el("p", { className: "small" }, el("b", { textContent: t("pf2.spells_count", { n: pick.sorts.length, of: spellCount }) }), t("pf2.more_per_day", { list: owedSpells.map(([r, n]) => t("pf2.n_of_rank", { n, r })).join(", ") })));
        parts.push(el("div", { className: "pf2-skills-pick" }, ...spells.filter(x => (x.traditions || []).includes(tradition) && !x.tour_de_magie && x.rang <= max && !(c.sorts_connus || []).some(k => k.nom === x.nom))
          .map(x => chip(`${x.nom} (${x.rang})`, pick.sorts.includes(x), () => { const i = pick.sorts.indexOf(x); if (i >= 0) pick.sorts.splice(i, 1); else pick.sorts.push(x); draw(); }, pick.sorts.length >= spellCount))));
      }
      main.replaceChildren(...parts);
      const ok = el("button", { type: "button", className: "primary", textContent: t("pf2.go_to_level", { n: to }), disabled: !ready() }), close = el("button", { type: "button", textContent: t("pf2.later") });
      close.onclick = () => d.close();
      ok.onclick = async () => {
        const next = JSON.parse(JSON.stringify(c));
        const q = next.pf2;
        next.niveau = to;
        if (pick.skill) q.competences = { ...(q.competences || {}), [pick.skill]: ((q.competences || {})[pick.skill] || 0) + 1 };
        for (const k of pick.boosts) {
          const now = next.modificateurs[k] || 0;
          if (now >= 4) { q.partiel = q.partiel || {}; if (q.partiel[k]) { next.modificateurs[k] = now + 1; delete q.partiel[k]; } else q.partiel[k] = true; }
          else next.modificateurs[k] = now + 1;
        }
        for (const f of g.features) RANK_RULES[f]?.(q);
        if (pick.master) for (const w of q.armes || []) if (w.nom === pick.master) w.rang = 3;
        const fs = [pick.donAscendance, pick.donClasse, pick.donCompetence, pick.donGeneral].filter(Boolean);
        q.dons = [...(q.dons || []), ...fs.map(f => ({ nom: f.nom, niveau: to, type: f.type }))];
        next.capacites = [next.capacites || "", ...said.map(x => `${x.nom}${speak("pf2.colon")}${x.texte}`), ...fs.map(f => `${f.nom} ${speak("pf2.feat_tag")}${speak("pf2.colon")}${f.texte || ""}`)].filter(Boolean).join(String.fromCharCode(10));
        if (next.sort_carac) {
          next.emplacements = { ...slotsNew };
          next.sorts_connus = [...(next.sorts_connus || []), ...pick.sorts.map(x => ({ nom: x.nom, niveau: x.rang, actions: x.actions }))];
        }
        derive(next);
        const r = await putSheet(c.id, next);
        if (!r.ok) { ok.textContent = t("pf2.failed_retry"); return; }
        d.close(); await loadCharacters();
      };
      nav.replaceChildren(close, el("small", { textContent: t("pf2.level_from_to", { from: lv(c), to }) }), ok);
    }
    d.replaceChildren(el("header", {}, el("h3", { textContent: t("pf2.name_levels_up", { name: c.nom, n: to }) })), main, nav);
    draw();
    d.showModal();
  }

  /* a Pathfinder sheet in the editor: what it is, and the way to delete it (the D&D form does not fit it) */
  function view(c, onDelete) {
    const d = document.getElementById("pf2-create") || document.body.appendChild(el("dialog", { id: "pf2-create", className: "pf2-create" }));
    const p = of(c), del = el("button", { type: "button", className: "danger", textContent: t("pf2.delete_character") }), close = el("button", { type: "button", textContent: t("pf2.close") });
    close.onclick = () => d.close();
    del.onclick = async () => { if (!confirm(t("pf2.delete_confirm", { name: c.nom }))) return; await fetch("/api/characters/" + c.id, { method: "DELETE" }); d.close(); await loadCharacters(); onDelete?.(); };
    d.replaceChildren(el("header", {}, el("h3", { textContent: c.nom })), el("div", { className: "pf2-body" },
      el("p", { textContent: [c.espece, c.heritage, c.historique, c.classe, t("pf2.level_n", { n: lv(c) })].filter(Boolean).join(", ") }),
      el("p", { className: "small", textContent: t("pf2.view_line", { hp: c.pv_max, ac: c.ca, perception: signed(mod(c, "SAG") + prof(lv(c), p.perception || 0)), dc: p.dd_classe || "?" }) }),
      el("p", { className: "small", textContent: Object.keys(ABIL).map(k => `${ABBR[k]} ${signed(mod(c, k))}`).join(", ") }),
      el("p", { className: "small", textContent: t("pf2.trained_in") + Object.keys(p.competences || {}).map(x => skillName(x)).join(", ") }),
      ...(Object.keys(p.choix || {}).length ? [el("p", { className: "small", textContent: t("pf2.choices") + Object.values(p.choix).join(", ") })] : [])),
      el("footer", { className: "pf2-nav" }, close, del));
    d.showModal();
  }
  return { bonus, sheet, create, view, levelUp, derive, gains, load, prof, penalty, data };
})();
