/* D&D 2024 character creation, guided step by step in Baldur's Gate 3's order (DND-4tu, Alex 13 Dec 2026: « on demande des trucs pas
   dans le bon ordre… les points peuvent dépasser… des compétences pas liées aux choix… regarde Baldur's Gate 3… tout automatique et
   carré »): species, class, background, abilities, skills, the class's level-1 choices, equipment, spells, name. Each step offers only
   what the steps before allow, and the numbers come from web/creation.json (read from the 2024 books, bench/creation_data_test.py):
   27-point buy or the standard array, the background's +2/+1 or +1/+1/+1 on its three abilities, the class's skill list and count, its
   level-1 choices, its starting equipment. The sheet is then filled through the editor's own code (as the quick character did), so its
   hit points, armour class, saves and spell numbers are the editor's. */
const dndCreate = (() => {
  const ABIL = ["FOR", "DEX", "CON", "INT", "SAG", "CHA"];
  const ABIL_NAME = { FOR: "Force", DEX: "Dextérité", CON: "Constitution", INT: "Intelligence", SAG: "Sagesse", CHA: "Charisme" };
  const FULL = Object.fromEntries(Object.entries(ABIL_NAME).map(([k, v]) => [fold(v), k]));
  const STEPS = ["species", "class", "background", "abilities", "skills", "choices", "equipment", "spells", "name"];
  let data = null;
  const mod = n => Math.floor((n - 10) / 2);
  const toSkill = s => { const f = fold(String(s || "")); return SKILLS.find(k => fold(k) === f) || ({ intuition: "Perspicacité" })[f] || null; };
  const chip = (label, on, fn, disabled = false, title = "") => {
    const b = el("button", { type: "button", className: "bag-chip" + (on ? " on" : ""), textContent: label, disabled: !on && disabled, title });
    b.onclick = fn;
    return b;
  };
  const card = (title, text, on, fn, extra = []) => {
    const b = el("button", { type: "button", className: "lane pf2-card" + (on ? " on" : "") }, el("h4", { textContent: title }), el("p", { className: "small", textContent: text || "" }), ...extra);
    b.onclick = fn;
    return b;
  };
  const badge = on => on ? [el("small", { className: "pf2-advised", textContent: t("pf2.advised") })] : [];

  async function open() {
    // the books' numbers, else the free part only (web/creation_srd.json: the public copy, tools/build_creation_srd.py)
    const get = name => fetch("/static/" + name).then(r => r.ok ? r.json() : null).catch(() => null);
    data = data || await get("creation.json") || await get("creation_srd.json");
    if (!data) return openQuick();
    if (!origins || !Object.keys(origins).length) origins = await get("origins.json") || data.origines || {};
    quick = quick || await (await fetch("/static/quickstart.json")).json();
    const og = origins || {}, C = data.classes || {}, S = data.especes || {};
    const species = (options.especes || []).filter(s => S[s.nom] || og.especes?.[s.nom]);
    const classes = (options.classes || []).filter(c => C[c.nom]);
    // what this table's rules hold: a free table (the SRD only) gets lists already sorted (/static/options.json), the origins follow them
    const allowed = new Set((options.historiques || []).map(h => h.nom));
    const backgrounds = Object.entries(og.historiques || {}).filter(([nom]) => allowed.has(nom)).map(([nom, h]) => ({ nom, ...h }));
    const knownFeats = new Set((options.dons || []).flatMap(g => g.noms));
    const featOk = f => !knownFeats.size || knownFeats.has(String(f).replace(/ \(.+\)$/, ""));
    if (!backgrounds.length || !classes.length) return openQuick();          // a copy without the books' origins (the public one): the quick character
    const pick = { step: 0, espece: null, especeChoix: {}, classe: null, choix: {}, historique: null, methode: "achat",
      scores: Object.fromEntries(ABIL.map(k => [k, 8])), serie: Object.fromEntries(ABIL.map(k => [k, null])), bonus: { mode: "2-1", plus2: null, plus1: null },
      competences: [], equipClasse: null, equipHisto: "A", mineurs: [], sorts: [], donChoix: {}, nom: "",
      voulu: { style: "", competences: [], autres: [] },          // what the player said in his own words (DND-pu6): placed where it belongs, never lost
      perso: { custom: true, nom: "", resume: "", caracteristiques: [], don: "", competences: [], outil: "", equipement: "50 po", texte: "" } };
    // one's own background, by the SRD's « Creating a Background » (Alex, 13 Dec 2026): three abilities, an Origin feat, two skills, a tool, 50 gp
    const originFeats = () => ((options.dons || []).find(g => /origine/.test(fold(g.groupe)))?.noms || [])
      .flatMap(f => /^initie a la magie$/.test(fold(f)) ? ["Clerc", "Druide", "Magicien"].map(c => `${f} (${c})`) : [f]);
    const customDone = () => { const b = pick.perso; return !!b.nom.trim() && b.caracteristiques.length === 3 && !!b.don && b.competences.length === 2 && !!b.outil; };
    const cls = () => C[pick.classe?.nom] || {};
    const sp = () => S[pick.espece?.nom] || {};
    const bgAbil = () => (pick.historique?.caracteristiques || []).map(x => FULL[fold(x)]).filter(Boolean);
    const base = () => pick.methode === "achat" ? pick.scores : Object.fromEntries(ABIL.map(k => [k, pick.serie[k] ?? 8]));
    const final = () => {
      const b = { ...base() };
      if (pick.bonus.mode === "1-1-1") for (const k of bgAbil()) b[k] += 1;
      else { if (pick.bonus.plus2) b[pick.bonus.plus2] += 2; if (pick.bonus.plus1) b[pick.bonus.plus1] += 1; }
      return b;
    };
    const spent = () => ABIL.reduce((n, k) => n + (data.point_buy.cost[pick.scores[k]] ?? 99), 0);
    const bgSkills = () => (pick.historique?.competences || []).map(toSkill).filter(Boolean);
    const isSkillChoice = c => /^competence/.test(c.id || "");
    const speciesSkillChoice = () => (sp().choix || []).find(isSkillChoice);
    const speciesSkillOptions = () => { const c = speciesSkillChoice(); return !c ? [] : Array.isArray(c.options) ? c.options.map(toSkill).filter(Boolean) : SKILLS; };
    const tools = () => [...new Set(Object.values(C).flatMap(c => (c.niveau1?.choix || []).filter(x => /outil|instrument/.test(x.id) && Array.isArray(x.options)).flatMap(x => x.options)))];
    const speciesChoices = () => (sp().choix || []).filter(c => !isSkillChoice(c) && c.id !== "don_origine");
    const speciesOptions = c => Array.isArray(c.options) ? c.options.map(o => Array.isArray(o) ? o[0] : o) : c.options === "outils" ? tools() : [];
    const originFeat = () => String(pick.historique?.don || "");
    const styleList = () => ((options.dons || []).find(g => fold(g.groupe) === "style de combat")?.noms || []).filter(featOk);          // the table's Fighting Styles (a free table: the SRD's)
    const styleLevel = () => Number(Object.entries(classLevels[pick.classe?.nom] || {}).find(([, r]) => (r.capacites || []).some(x => /^style de combat/.test(fold(x))))?.[0]) || 0;
    function placeWishes() {          // the style and the skills said in words, put into the steps' own choices when the class allows them
      const v = pick.voulu, c = levelChoices().find(x => x.id === "style_de_combat");
      if (v.style && c && !(pick.choix.style_de_combat || []).length && optionsOf(c).includes(v.style)) pick.choix.style_de_combat = [v.style];
    }
    function wishSkills() {
      const have = given(), list = classSkillList();
      pick.competences = pick.voulu.competences.filter(x => list.includes(x) && !have.includes(x)).slice(0, classSkillCount());
    }
    const skilledFeats = () => [originFeat(), pick.especeChoix.don_origine].filter(f => /^doue/.test(fold(f || ""))).length;          // « Doué »: three skills
    const given = () => [...new Set([...bgSkills(), ...(sp().competences_fixes || []).map(toSkill).filter(Boolean)])];
    const classSkillCount = () => cls().competences?.nombre || 0;
    const classSkillList = () => { const l = cls().competences?.liste; return !l || l === "toutes" ? SKILLS : l.map(toSkill).filter(Boolean); };
    const skillNeed = () => classSkillCount() + (speciesSkillChoice() ? (speciesSkillChoice().nombre || 1) : 0) + 3 * skilledFeats();
    const levelChoices = () => (cls().niveau1?.choix || []).filter(c => c && c.id);
    const magicInitiate = () => [originFeat(), pick.especeChoix.don_origine].map(f => /initie a la magie(?: \((.+)\))?/.exec(fold(f || ""))).filter(Boolean)
      .map(m => options.classes.find(c => fold(c.nom) === (m[1] || ""))?.nom || pick.donChoix.liste_initie || "Magicien");
    const castingCounts = () => ({ mineurs: (cls().niveau1?.sorts_mineurs || 0) + (pick.choix.ordre_divin?.[0] === "Thaumaturge" || pick.choix.ordre_primitif?.[0] === "Mage" ? 1 : 0), prepares: cls().niveau1?.sorts_prepares || 0 });
    const spellbook = () => levelChoices().some(c => c.id === "grimoire");          // the wizard prepares among the six spells of the spellbook
    const spellList = (klass, level) => grimoire.filter(s => s.niveau === level && (s.classes || []).includes(klass));

    function primary() { return cls().caracteristique_principale || []; }
    /* « Choose for me »: what a sensible player of this class would take, step by step */
    function choose(s) {
      if (s === 0 && !pick.espece) pick.espece = species.find(x => x.nom === t("page.index.humain")) || species[0];
      if (s === 0) for (const c of speciesChoices()) if (!pick.especeChoix[c.id] && speciesOptions(c).length) pick.especeChoix[c.id] = c.conseil?.[0] || speciesOptions(c)[0];
      if (s === 1 && !pick.classe) pick.classe = classes.find(c => c.nom === "Guerrier") || classes[0];
      if (s === 2 && !pick.historique) pick.historique = advisedBackgrounds()[0] || backgrounds[0];
      if (s === 3) autoAbilities();
      if (s === 4) autoSkills();
      if (s === 5) placeWishes();
      if (s === 5) for (const c of levelChoices()) if (!(pick.choix[c.id] || []).length) {
        const opts = optionsOf(c), first = (c.conseil || []).filter(o => opts.includes(o));
        pick.choix[c.id] = [...first, ...opts.filter(o => !first.includes(o))].slice(0, c.nombre || 1);
      }
      if (s === 5) { const c = sp().choix?.find(x => x.id === "don_origine"); if (c && !pick.especeChoix.don_origine) pick.especeChoix.don_origine = c.conseil?.[0] || "Doué"; }
      if (s === 6) { pick.equipClasse = pick.equipClasse || Object.keys(cls().equipement || { A: 1 })[0]; pick.equipHisto = pick.equipHisto || "A"; }
      if (s === 7) autoSpells();
      if (s === 8 && !pick.nom.trim()) pick.nom = randomName();
    }
    function advisedBackgrounds() { const p = primary(); return backgrounds.filter(b => p.some(k => (b.caracteristiques || []).some(x => FULL[fold(x)] === k))); }
    function autoAbilities() {
      const order = [...primary(), "CON", "DEX", "SAG", "FOR", "CHA", "INT"].filter((k, i, a) => a.indexOf(k) === i);
      pick.methode = "serie";
      order.forEach((k, i) => { pick.serie[k] = data.standard_array[i]; });
      const bg = bgAbil(), best = order.filter(k => bg.includes(k));
      pick.bonus = { mode: "2-1", plus2: best[0] || bg[0], plus1: best[1] || bg.find(k => k !== (best[0] || bg[0])) };
    }
    function autoSkills() {
      const have = given(), want = [...pick.voulu.competences, ...(quick.classes[pick.classe?.nom]?.competences || []).map(toSkill).filter(Boolean)];
      const pool = [...want, ...classSkillList()].filter((s, i, a) => a.indexOf(s) === i && !have.includes(s) && classSkillList().includes(s));
      pick.competences = pool.slice(0, classSkillCount());
      const extra = skillNeed() - classSkillCount(), rest = [...speciesSkillOptions(), ...SKILLS].filter(s => !have.includes(s) && !pick.competences.includes(s));
      pick.competences.push(...rest.filter((s, i, a) => a.indexOf(s) === i).slice(0, extra));
    }
    function autoSpells() {
      const n = castingCounts(), k = pick.classe?.nom, q = quick.classes[k]?.sorts || [];
      const cant = spellList(k, 0), lvl1 = spellList(k, 1);
      pick.mineurs = [...cant.filter(s => q.includes(s.nom)), ...cant].filter((s, i, a) => a.indexOf(s) === i).slice(0, n.mineurs).map(s => s.nom);
      const pool = spellbook() ? lvl1.filter(s => (pick.choix.grimoire || []).includes(s.nom)) : lvl1;
      pick.sorts = [...pool.filter(s => q.includes(s.nom)), ...pool].filter((s, i, a) => a.indexOf(s) === i).slice(0, n.prepares).map(s => s.nom);
      for (const list of magicInitiate()) {
        pick.donChoix.mi_mineurs = (pick.donChoix.mi_mineurs || []).length ? pick.donChoix.mi_mineurs : spellList(list, 0).slice(0, 2).map(s => s.nom);
        pick.donChoix.mi_sort = pick.donChoix.mi_sort || spellList(list, 1)[0]?.nom;
      }
    }
    function optionsOf(c) {
      if (Array.isArray(c.options)) return c.options.map(o => Array.isArray(o) ? o[0] : o).filter(o => c.id !== "style_de_combat" || featOk(o));
      if (c.options === "armes") {          // the weapons the class is trained with: martial too, or only finesse and light ones (rogue)
        const a = fold(cls().armes || ""), martial = /guerre/.test(a), some = /finesse|legere/.test(a);
        return catalog.filter(i => i.genre === "arme" && (/courante/.test(fold(i.cat || "")) || (martial && (!some || /finesse|legere/.test(fold(i.proprietes || "")))))).map(i => i.nom);
      }
      if (c.options === "competences_maitrisees") return [...given(), ...pick.competences];
      if (c.options === "langues") return [...(data.langues?.standard || []), ...(data.langues?.rares || [])].filter(l => l !== "Commun");
      if (c.options === "sorts_niveau1") return spellList(pick.classe?.nom, 1).map(x => x.nom);
      const group = (options.options_classe || []).find(g => fold(g.groupe).startsWith(fold(c.nom || "")));
      return group ? group.options.map(([n]) => n) : [];
    }

    const ready = () => [
      !!pick.espece && !sp().a_verifier && speciesChoices().filter(c => speciesOptions(c).length).every(c => pick.especeChoix[c.id]),
      !!pick.classe,
      !!pick.historique && (!pick.historique.custom || customDone()),
      (pick.methode === "achat" ? spent() <= data.point_buy.budget : ABIL.every(k => pick.serie[k] != null))
        && (pick.bonus.mode === "1-1-1" || (pick.bonus.plus2 && pick.bonus.plus1 && pick.bonus.plus2 !== pick.bonus.plus1))
        && ABIL.every(k => final()[k] <= data.max_level1),
      pick.competences.length === skillNeed() && pick.competences.filter(s => classSkillList().includes(s)).length >= classSkillCount(),
      levelChoices().every(c => (pick.choix[c.id] || []).length === (c.nombre || 1)) && (!sp().choix?.some(c => c.id === "don_origine") || !!pick.especeChoix.don_origine),
      !!pick.equipClasse || !Object.keys(cls().equipement || {}).length,
      pick.mineurs.length === castingCounts().mineurs && pick.sorts.length === castingCounts().prepares
        && magicInitiate().every(() => (pick.donChoix.mi_mineurs || []).length === 2 && !!pick.donChoix.mi_sort),
      !!pick.nom.trim() && !characters.some(c => fold(c.nom) === fold(pick.nom.trim())),
    ];

    const guide = s => el("p", { className: "pf2-guide small", textContent: t("create.guide." + STEPS[s]) });
    function body() {
      const s = pick.step;
      if (s === 0) {
        const choices = speciesChoices().filter(c => speciesOptions(c).length);
        return [guide(s), ...choices.map(c => el("div", { className: "pf2-boosts" }, el("b", { textContent: c.nom + t("pf2.colon") }),
          ...speciesOptions(c).map(name => chip(name, pick.especeChoix[c.id] === name, () => { pick.especeChoix[c.id] = name; draw(); }, false, c.details?.[name] || "")))),
          ...species.filter(x => !S[x.nom]?.a_verifier).map(x => { const o = og.especes?.[x.nom] || {}; return card(rn(x.nom), [o.resume, o.taille && `${o.taille}, ${o.vitesse || ""}`].filter(Boolean).join(" "), pick.espece === x,
            () => { pick.espece = x; pick.especeChoix = {}; pick.competences = []; draw(); }); })];
      }
      if (s === 1) return [guide(s), ...classes.map(c => {
        const d = C[c.nom], l1 = (classLevels[c.nom]?.[1]?.capacites || []).join(", ");
        return card(rn(c.nom), t("create.class_line", { die: c.de_vie, saves: c.sauvegardes.join(", "), main: (d.caracteristique_principale || []).join(" ou "), features: l1 }), pick.classe === c,
          () => { pick.classe = c; pick.choix = {}; pick.competences = []; pick.mineurs = []; pick.sorts = []; pick.equipClasse = null; draw(); });
      })];
      if (s === 2) {
        const tip = advisedBackgrounds();
        const own = card(t("create.own_background"), t("create.own_background_line"), !!pick.historique?.custom,
          () => { pick.historique = pick.perso; pick.bonus = { mode: "2-1", plus2: null, plus1: null }; pick.competences = []; pick.donChoix = {}; draw(); });
        return [guide(s), own, ...(pick.historique?.custom ? customForm() : []), ...backgrounds.map(b => card(rn(b.nom), t("create.background_line", { abilities: (b.caracteristiques || []).join(", "), feat: b.don || "", skills: (b.competences || []).join(", "), tool: b.outil || "", text: b.resume || "" }),
          pick.historique === b, () => { pick.historique = b; pick.bonus = { mode: "2-1", plus2: null, plus1: null }; pick.competences = []; pick.donChoix = {}; draw(); }, badge(tip.includes(b))))];
      }
      if (s === 3) return [guide(s), ...abilitiesStep()];
      if (s === 4) {
        const have = given(), list = classSkillList(), mine = pick.competences, need = skillNeed();
        const classPicked = mine.filter(x => list.includes(x)).length;
        return [guide(s), el("p", { className: "small", textContent: t("create.skills_given", { list: have.join(", ") || "—" }) }),
          el("p", { className: "small", textContent: t("create.skills_need", { n: need, klass: classSkillCount(), cls: rn(pick.classe?.nom || "") }) }),
          el("div", { className: "pf2-skills-pick" }, ...SKILLS.filter(x => !have.includes(x)).map(x => {
            const fromClass = list.includes(x), other = need - classSkillCount(), on = mine.includes(x);
            const allowed = on || (mine.length < need && (fromClass ? true : mine.length - Math.min(classPicked, classSkillCount()) < other) && (fromClass || other > 0) && (fromClass || speciesSkillOptions().includes(x) || skilledFeats() > 0));
            return chip(x + (fromClass ? "" : " ·"), on, () => { pick.competences = on ? mine.filter(y => y !== x) : [...mine, x]; draw(); }, !allowed, fromClass ? t("create.from_class") : t("create.from_other"));
          })),
          el("p", { className: "muted small", textContent: t("create.skills_count", { have: mine.length, need }) })];
      }
      if (s === 5) {
        placeWishes();
        const out = [guide(s)];
        for (const c of levelChoices()) {
          const opts = optionsOf(c), chosen = pick.choix[c.id] || [];
          out.push(el("p", { className: "small" }, el("b", { textContent: `${c.nom} (${chosen.length}/${c.nombre || 1})` })),
            el("div", { className: "pf2-skills-pick" }, ...opts.map(o => chip(o, chosen.includes(o), () => {
              pick.choix[c.id] = chosen.includes(o) ? chosen.filter(x => x !== o) : (c.nombre || 1) === 1 ? [o] : [...chosen, o]; draw();
            }, chosen.length >= (c.nombre || 1)))));
        }
        if (sp().choix?.some(c => c.id === "don_origine")) {
          const feats = sp().choix.find(c => c.id === "don_origine").options.filter(featOk);
          out.push(el("p", { className: "small" }, el("b", { textContent: t("create.species_origin_feat") })),
            el("div", { className: "pf2-skills-pick" }, ...feats.map(f => chip(f, pick.especeChoix.don_origine === f, () => { pick.especeChoix.don_origine = f; pick.competences = []; draw(); }))));
        }
        if (out.length === 1) out.push(el("p", { className: "small", textContent: t("create.no_choice") }));
        return out;
      }
      if (s === 6) {
        const eq = cls().equipement || {}, line = o => [...(o.objets || []), o.po ? `${o.po} po` : ""].filter(Boolean).join(", ");
        return [guide(s), el("p", { className: "small" }, el("b", { textContent: t("create.class_kit", { cls: rn(pick.classe?.nom || "") }) })),
          ...Object.entries(eq).map(([k, o]) => card(t("create.option", { k }), line(o), pick.equipClasse === k, () => { pick.equipClasse = k; draw(); })),
          el("p", { className: "small" }, el("b", { textContent: t("create.background_kit", { bg: rn(pick.historique?.nom || "") }) })),
          ...(pick.historique?.custom ? [el("p", { className: "small", textContent: t("create.own_gear") })] : [card(t("create.option", { k: "A" }), String(pick.historique?.equipement || "").replace(/^Au choix\s*:\s*/i, "").split(/ ; ou /)[0] || "", pick.equipHisto === "A", () => { pick.equipHisto = "A"; draw(); }),
          card(t("create.option", { k: "B" }), t("create.fifty_gold"), pick.equipHisto === "B", () => { pick.equipHisto = "B"; draw(); })])];
      }
      if (s === 7) {
        const n = castingCounts(), k = pick.classe?.nom, out = [guide(s)];
        const list = (arr, level, max, key) => el("div", { className: "pf2-skills-pick" }, ...spellList(k, level).map(x => chip(x.nom, arr.includes(x.nom), () => {
          pick[key] = arr.includes(x.nom) ? arr.filter(y => y !== x.nom) : [...arr, x.nom]; draw(); }, arr.length >= max, x.effet || x.detail || "")));
        if (n.mineurs) out.push(el("b", { textContent: t("create.cantrips", { have: pick.mineurs.length, n: n.mineurs }) }), list(pick.mineurs, 0, n.mineurs, "mineurs"));
        if (n.prepares && spellbook()) {
          const book = pick.choix.grimoire || [];
          out.push(el("b", { textContent: t("create.prepared_from_book", { have: pick.sorts.length, n: n.prepares }) }),
            el("div", { className: "pf2-skills-pick" }, ...book.map(nm => chip(nm, pick.sorts.includes(nm), () => { pick.sorts = pick.sorts.includes(nm) ? pick.sorts.filter(y => y !== nm) : [...pick.sorts, nm]; draw(); }, pick.sorts.length >= n.prepares))));
        } else if (n.prepares) out.push(el("b", { textContent: t("create.prepared", { have: pick.sorts.length, n: n.prepares }) }), list(pick.sorts, 1, n.prepares, "sorts"));
        for (const l of magicInitiate()) {
          const mi = pick.donChoix.mi_mineurs || [];
          out.push(el("b", { textContent: t("create.initiate", { list: rn(l) }) }),
            el("div", { className: "pf2-skills-pick" }, ...spellList(l, 0).map(x => chip(x.nom, mi.includes(x.nom), () => { pick.donChoix.mi_mineurs = mi.includes(x.nom) ? mi.filter(y => y !== x.nom) : [...mi, x.nom]; draw(); }, mi.length >= 2))),
            el("div", { className: "pf2-skills-pick" }, ...spellList(l, 1).map(x => chip(x.nom, pick.donChoix.mi_sort === x.nom, () => { pick.donChoix.mi_sort = x.nom; draw(); }))));
        }
        if (out.length === 1) out.push(el("p", { className: "small", textContent: t("create.no_spells") }));
        return out;
      }
      const input = el("input", { value: pick.nom, maxLength: 40, placeholder: t("pf2.character_name") });
      input.oninput = () => { pick.nom = input.value; foot(); };
      const f = final();
      return [guide(s), input, el("p", { className: "small", textContent: t("create.summary", { species: rn(pick.espece?.nom || ""), klass: rn(pick.classe?.nom || ""), bg: rn(pick.historique?.nom || ""),
        abilities: ABIL.map(k => `${k} ${f[k]}`).join(", "), skills: [...given(), ...pick.competences].join(", ") }) })];
    }
    function customForm() {
      const b = pick.perso, out = [];
      const say = el("textarea", { rows: 2, maxLength: 600, value: b.texte, placeholder: t("create.own_story_placeholder") });
      say.oninput = () => { b.texte = say.value; };
      const ask = el("button", { type: "button", className: "primary", textContent: t("create.own_propose") });
      const note = el("small", { className: "muted" });
      ask.onclick = async () => {
        if (!b.texte.trim()) return say.focus();
        ask.disabled = true; note.textContent = t("create.own_thinking");
        const r = await fetch("/api/historique-perso", { method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ texte: b.texte, classe: pick.classe?.nom || "", listes: { dons: originFeats(), outils: tools(), styles: styleList() } }) }).catch(() => null);
        const got = r && r.ok ? await r.json() : null;
        if (!got) { ask.disabled = false; note.textContent = t("create.own_failed"); return; }
        Object.assign(b, { nom: got.nom || b.nom, resume: got.resume || b.resume, caracteristiques: (got.caracteristiques || []).map(k => ABIL_NAME[k]).filter(Boolean),
          don: got.don || b.don, competences: got.competences?.length ? got.competences : b.competences, outil: got.outil || b.outil });
        pick.voulu = { style: got.style_de_combat || "", competences: got.competences_classe || [], autres: got.autres || [] };          // every other choice he said (DND-pu6)
        pick.bonus = { mode: "2-1", plus2: null, plus1: null };
        placeWishes();
        draw();
      };
      const name = el("input", { value: b.nom, maxLength: 40, placeholder: t("create.own_name") }); name.oninput = () => { b.nom = name.value; foot(); };
      const sum = el("input", { value: b.resume, maxLength: 200, placeholder: t("create.own_summary") }); sum.oninput = () => { b.resume = sum.value; };
      const pickN = (label, list, arr, n, show = x => x) => [el("p", { className: "small" }, el("b", { textContent: `${label} (${arr.length}/${n})` })),
        el("div", { className: "pf2-skills-pick" }, ...list.map(x => chip(show(x), arr.includes(x), () => { const i = arr.indexOf(x); if (i >= 0) arr.splice(i, 1); else if (n === 1) arr.splice(0, arr.length, x); else arr.push(x); pick.bonus = { mode: "2-1", plus2: null, plus1: null }; pick.competences = []; draw(); }, n > 1 && arr.length >= n)))];
      const one = (label, list, key) => [el("p", { className: "small" }, el("b", { textContent: label })),
        el("div", { className: "pf2-skills-pick" }, ...list.map(x => chip(x, b[key] === x, () => { b[key] = x; pick.competences = []; draw(); })))];
      const v = pick.voulu, kept = [v.style, ...v.competences, ...v.autres].filter(Boolean);
      out.push(el("div", { className: "create-own" }, el("p", { className: "small", textContent: t("create.own_help") }), say, el("div", { className: "row" }, ask, note), name, sum,
        ...(kept.length ? [el("p", { className: "small own-wishes", textContent: t("create.own_wish_kept", { list: kept.join(", ") }) })] : []),
        ...pickN(t("create.own_abilities"), Object.values(ABIL_NAME), b.caracteristiques, 3),
        ...one(t("create.own_feat"), originFeats(), "don"),
        ...pickN(t("create.own_skills"), SKILLS, b.competences, 2),
        ...one(t("create.own_tool"), tools(), "outil"),
        el("p", { className: "muted small", textContent: t("create.own_gear") })));
      return out;
    }
    function abilitiesStep() {
      const pb = data.point_buy, b = base(), f = final(), bg = bgAbil();
      const method = el("div", { className: "pf2-boosts" }, el("b", { textContent: t("create.method") }),
        chip(t("create.point_buy"), pick.methode === "achat", () => { pick.methode = "achat"; draw(); }),
        chip(t("create.standard_array"), pick.methode === "serie", () => { pick.methode = "serie"; draw(); }));
      const rows = ABIL.map(k => {
        let control;
        if (pick.methode === "achat") {
          const minus = chip("−", false, () => { pick.scores[k] -= 1; draw(); }, pick.scores[k] <= pb.min);
          const plus = chip("+", false, () => { pick.scores[k] += 1; draw(); }, pick.scores[k] >= pb.max || spent() - pb.cost[pick.scores[k]] + pb.cost[pick.scores[k] + 1] > pb.budget);
          control = el("span", { className: "create-pb" }, minus, el("b", { textContent: String(pick.scores[k]) }), plus);
        } else {
          const sel = el("select", {}, el("option", { value: "", textContent: "—" }), ...data.standard_array.map((v, i) => {
            const used = ABIL.some(o => o !== k && pick.serie[o] === v && data.standard_array.filter(x => x === v).length <= ABIL.filter(z => z !== k && pick.serie[z] === v).length);
            return el("option", { value: String(v), textContent: String(v), selected: pick.serie[k] === v, disabled: used });
          }));
          sel.onchange = () => { const v = sel.value ? Number(sel.value) : null; for (const o of ABIL) if (o !== k && pick.serie[o] === v) pick.serie[o] = null; pick.serie[k] = v; draw(); };
          control = sel;
        }
        const main = primary().includes(k) ? " ★" : "";
        return el("div", { className: "create-ab" }, el("span", { textContent: ABIL_NAME[k] + main }), control,
          el("small", { className: "muted", textContent: f[k] !== b[k] ? `+${f[k] - b[k]}` : "" }), el("b", { textContent: `${f[k]} (${signed(mod(f[k]))})` }));
      });
      const bonus = el("div", { className: "pf2-boosts" }, el("b", { textContent: t("create.background_bonus", { bg: rn(pick.historique?.nom || "") }) }),
        chip("+2 / +1", pick.bonus.mode === "2-1", () => { pick.bonus.mode = "2-1"; draw(); }), chip("+1 / +1 / +1", pick.bonus.mode === "1-1-1", () => { pick.bonus.mode = "1-1-1"; draw(); }));
      const which = pick.bonus.mode === "2-1" ? [el("div", { className: "pf2-boosts" }, el("b", { textContent: "+2" }), ...bg.map(k => chip(ABIL_NAME[k], pick.bonus.plus2 === k, () => { pick.bonus.plus2 = k; if (pick.bonus.plus1 === k) pick.bonus.plus1 = null; draw(); }))),
        el("div", { className: "pf2-boosts" }, el("b", { textContent: "+1" }), ...bg.map(k => chip(ABIL_NAME[k], pick.bonus.plus1 === k, () => { pick.bonus.plus1 = k; draw(); }, pick.bonus.plus2 === k)))] : [];
      return [method, ...(pick.methode === "achat" ? [el("p", { className: "small", textContent: t("create.points_left", { n: pb.budget - spent(), budget: pb.budget }) })] : []),
        el("div", { className: "create-abs" }, ...rows), bonus, ...which,
        el("p", { className: "muted small", textContent: t("create.ability_rule", { max: data.max_level1 }) })];
    }

    /* the sheet, through the editor's own code: the same numbers as everywhere else */
    function build() {
      const k = pick.classe.nom, q = quick.classes[k] || {}, fm = $("#sheet-form"), f = final();
      const kind = fold(k).replace(/[^a-z]/g, ""), taken = characters.map(c => c.portrait), mine = portraits.filter(p => fold(p).includes(kind.slice(0, 6)));
      const face = mine.find(p => !taken.includes(p)) || mine[0] || portraits.find(p => !taken.includes(p)) || portraits[0];
      fillSheet({ nom: pick.nom.trim(), niveau: 1, classe: k, espece: pick.espece.nom, historique: pick.historique.nom, portrait: face, ca: 10, pv_max: 10, vitesse: sp().vitesse || 9, maitrise: 2 });
      for (const a of ABIL) fm.elements["car_" + a].value = f[a];
      updateMods();
      const expert = new Set(pick.choix.expertise || []);
      const skills = new Set([...given(), ...pick.competences]);
      for (const b of $$("#skills button")) b.dataset.level = expert.has(b.dataset.skill) ? 2 : skills.has(b.dataset.skill) ? 1 : 0;
      applyClass();
      const feats = [originFeat().replace(/ \(.+\)$/, ""), pick.especeChoix.don_origine, ...(pick.choix.style_de_combat || [])].filter(Boolean);
      for (const n of feats) { $("#feat-pick").value = n; addFeat(); }
      const box = fm.elements.capacites, NLc = String.fromCharCode(10), lines = [];
      const traits = og.especes?.[pick.espece.nom]?.traits || [];
      lines.push(...traits.map(([n, e]) => `${n} (${rn(pick.espece.nom)}) : ${e}`));
      for (const [id, v] of Object.entries(pick.especeChoix)) if (id !== "don_origine" && v) lines.push(`${(sp().choix || []).find(c => c.id === id)?.nom || id} : ${v}`);
      for (const c of levelChoices()) if (c.id !== "style_de_combat" && c.id !== "expertise" && (pick.choix[c.id] || []).length) lines.push(`${c.nom} : ${pick.choix[c.id].join(", ")}`);
      const later = pick.voulu.style && !(pick.choix.style_de_combat || []).includes(pick.voulu.style) && styleLevel() > 1 && styleList().includes(pick.voulu.style);
      if (later) lines.push(`Style de combat (choix dit pour le niveau ${styleLevel()}) : ${pick.voulu.style}`);          // sheet data, in French as the rest; the level-up offers it first
      if (spellbook() && pick.sorts.length) lines.push(t("create.sheet_prepared", { list: pick.sorts.join(", ") }));
      if (pick.historique.custom) lines.push(t("create.sheet_own_background", { bg: pick.historique.nom, text: pick.historique.resume || "", abilities: pick.historique.caracteristiques.join(", "), feat: pick.historique.don, skills: pick.historique.competences.join(", ") }));
      lines.push(t("create.sheet_background", { bg: pick.historique.nom, how: pick.bonus.mode === "1-1-1" ? bgAbil().map(a => `+1 ${ABIL_NAME[a]}`).join(", ") : `+2 ${ABIL_NAME[pick.bonus.plus2]}, +1 ${ABIL_NAME[pick.bonus.plus1]}`, tool: pick.historique.outil || "" }));
      box.value = [box.value, ...lines].filter(Boolean).join(NLc);
      const kit = (cls().equipement || {})[pick.equipClasse] || {};
      for (const n of kit.objets || []) { const it = catalog.find(i => i.nom === n); if (it) addItem(it); }
      let gold = kit.po || 0;
      if (pick.equipHisto === "B" || pick.historique.custom) gold += 50;
      else {
        const m = /(\d+)\s*po/.exec(String(pick.historique.equipement || "").split(/ ; ou /)[0]);
        gold += m ? Number(m[1]) : 0;
        for (const part of String(pick.historique.equipement || "").replace(/^Au choix\s*:\s*\(A\)\s*/i, "").split(/ ; ou /)[0].split(/,\s*/)) {
          const it = catalog.find(i => fold(i.nom) === fold(part.replace(/\s*\(.*\)$/, "").trim()));
          if (it) addItem(it);
        }
      }
      for (const n of [...new Set([...pick.mineurs, ...(spellbook() ? pick.choix.grimoire || [] : []), ...pick.sorts, ...(pick.donChoix.mi_mineurs || []), pick.donChoix.mi_sort].filter(Boolean))]) { const sp1 = grimoire.find(x => x.nom === n); if (sp1) addSpell(sp1); }
      applyClass();
      armorHint();
      if (!$("#ac-hint").hidden) fm.elements.ca.value = $("#ac-hint").dataset.ca;
      armorHint();
      calc(); applyCalc();
      fm.elements.po.value = gold;
      fm.elements.train_de_vie.value = t("page.index.modeste_1_po_par_jour");
      const said = [...pick.voulu.competences.filter(x => !skills.has(x)), ...pick.voulu.autres];          // said aloud and not placed by a step: kept in the notes
      if (said.length) fm.elements.notes.value = [fm.elements.notes.value, t("create.sheet_wishes", { list: said.join(" ; ") })].filter(Boolean).join(NLc);
    }

    const d = document.getElementById("dnd-create") || document.body.appendChild(el("dialog", { id: "dnd-create", className: "pf2-create" }));
    const nav = el("footer", { className: "pf2-nav" }), main = el("div", { className: "pf2-body" }), title = el("h3", {});
    function foot() {
      const ok = ready(), s = pick.step, last = s === STEPS.length - 1;
      const back = el("button", { type: "button", textContent: t("pf2.back"), disabled: s === 0 }); back.onclick = () => { pick.step -= 1; draw(); };
      const next = el("button", { type: "button", className: "primary", textContent: last ? t("pf2.create_character") : t("pf2.next"), disabled: !ok[s] });
      next.onclick = () => {
        if (!last) { pick.step += 1; if (pick.step === 3 && pick.methode === "achat" && ABIL.every(a => pick.scores[a] === 8)) autoAbilities(); if (pick.step === 4 && !pick.competences.length && pick.voulu.competences.length) wishSkills(); return draw(); }
        build();
        d.close();
        $("#sheet-form").requestSubmit();          // saved at once, as the quick character was: the newcomer can sit down and play
      };
      const close = el("button", { type: "button", textContent: t("pf2.cancel") }); close.onclick = () => d.close();
      const mine = el("button", { type: "button", className: "pf2-choose", textContent: t("pf2.choose_for_me") }); mine.onclick = () => { choose(s); draw(); };
      const rest = el("button", { type: "button", className: "pf2-rest", textContent: t("pf2.rest_for_me"), hidden: last });
      rest.onclick = () => { for (let i = s; i < STEPS.length; i++) choose(i); pick.step = STEPS.length - 1; draw(); };
      nav.replaceChildren(close, back, el("small", { textContent: `${s + 1} / ${STEPS.length}` }), mine, rest, next);
    }
    function draw() { title.textContent = t("create.title", { step: t("create.step." + STEPS[pick.step]) }); main.replaceChildren(...body()); foot(); }
    d.replaceChildren(el("header", {}, title), main, nav);
    draw();
    d.showModal();
    return { pick, choose, ready, final, spent, draw, build };
  }
  return { open };
})();
window.dndCreate = dndCreate;
