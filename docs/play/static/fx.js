/* Effects on the map: a small particle engine drawn on its own canvas over the board (#fx), in map squares.
   Everything a blow or a spell does is seen: fire filling a spell's area, an arrow with its streak and its impact, a bolt of magic in
   the colour of its damage, a blade's arc, a healer's light. The look is picked from the words of the roll or of the spell, so a
   spell nobody listed still gets the right kind of effect. Nothing here changes the game: it only draws. */
(() => {
  const THEMES = {
    fire: ["#fff3c4", "#ff9a2e", "#d8401a"], cold: ["#ffffff", "#a8e8ff", "#4aa3de"], lightning: ["#ffffff", "#cfe4ff", "#6c9cff"],
    thunder: ["#ffffff", "#dbe6f2", "#8ea2b8"], acid: ["#f3ffb4", "#a5e65a", "#3f9a32"], poison: ["#e8ffc0", "#86d260", "#3a7c3a"],
    radiant: ["#ffffff", "#ffe494", "#f2b544"], necrotic: ["#ead6ff", "#9a5cff", "#3c1c72"], force: ["#ffffff", "#cdb0ff", "#7c5cff"],
    psychic: ["#ffe6f7", "#ff86d4", "#a23a9a"], blades: ["#ffffff", "#dfe8ef", "#8fa3b2"], chill: ["#ffffff", "#a6dcff", "#3f74d6"], heal: ["#f4fff2", "#8ff0b4", "#3fb87a"], arcane: ["#ffffff", "#a9c8ff", "#4f7fe0"],
  };
  const WORDS = [          // first match wins: names of spells first, then the words of damage
    ["blades", /nuee de dagues|barriere de lames|lames tourbillonn|griffe lacerante|gouging claw|blade barrier|mur d'epines|wall of thorns/],
    ["heal", /soin|guerison|restauration|benediction|assistance|heroisme|mot de guerison|bouclier de la foi|second souffle|insuffler la vitalite|apaiser|stabilisation|\bheal\b|soothe|infuse vitality|bless\b|guidance|stabiliz|heroism|vie partagee|lien spirituel|share life|spirit link/],
    ["fire", /mains brulantes|boule de feu|trait de feu|sphere de feu|rayon ardent|feu|flamme(?! sacree)|brulant|ardent|incendi|embrase|allumage|ignition|breathe fire|fireball|\bfire\b|flame|burning|scorch|blazing bolt/],
    ["cold", /rayon de givre|cone de froid|tempete de glace|givre|froid|glace|gel\b|engelure|frostbite|frost|\bcold\b|\bice\b|freez|tenebres glaciales|poussee hydraulique|chilling darkness|hydraulic push/],
    ["thunder", /vague tonnante|fracassement|coup de tonnerre|tonnerre|tonnant|onde de choc|bourrasque|sonore|sonic|thunder|shatter|gust of wind|pluie de gravats|noise blast|pummeling rubble/],
    ["lightning", /eclair(?! guide)|foudre|poigne electrique|electri|lightning|shock/],
    ["acid", /aspersion acide|fleche acide|acide|caustique|caustic|\bacid/],
    ["poison", /bouffee de poison|nuage|poison|empoisonn|venin|verole|\bpox\b|toxic|venom|piqure d'araignee|spider sting/],
    ["radiant", /flamme sacree|rayon guide|eclair guide|chatiment|lumiere|radiant|sacre|divin|aube|fouet de vitalite|vitality lash|vitalit|\blight\b|holy|divine lance|crise de foi|crisis of faith/],
    ["chill", /contact glacial/],
    ["necrotic", /malefice|fletrissement|necrotique|ombre|vampirique|mort|neant|mise a mal|vrilles sinistres|affaiblissement|\bvoid\b|\bharm\b|grim tendrils|enfeeble|necrotic|shadow|vampiric|vendetta du sang|blood vendetta/],
    ["psychic", /moquerie|murmures dissonants|psychique|esprit|terreur|charme|sommeil|hebeter|injonction|couleurs vertigineuses|mental|\bdaze|\bfear\b|\bcharm|command|dizzying colors|psychic|sleep|hebetement/],
    ["force", /decharge occulte|projectile magique|force|arme spirituelle|bouclier|projectile telekinetique|armure mystique|telekinetic projectile|mystic armor|shield|eldritch blast|magic missile|spiritual armament/],
  ];
  const AURAS = [          // a state that lasts, from its French name: what the creature carries for as long as it lasts
    ["fire", /en feu|enflamm|brul|embras/], ["poison", /empoisonn|poison|malade|nausee/], ["cold", /gele|glace|givr|transi/],
    ["blind", /aveugl/], ["deaf", /assourdi|sourd\b/], ["tired", /epuis|fatigu|extenu/], ["stone", /petrifi|change en pierre/],
    ["bind", /entrav|agripp|empoign|immobilis|ligot|enchevetr|englue/],
    ["stun", /etourdi|sonne|hebete|neutralis/], ["shock", /paralys/], ["fear", /effray|terrifi|terreur/],
    ["charm", /charm|envoute|fascin/], ["holy", /beni|benediction|bouclier de la foi|aide|inspir|sanctuaire|protege/], ["curse", /malefice|maudit|marque|fletri/],
    ["sleep", /endormi|inconscient|sommeil/], ["focus", /concentration/],
  ];
  const plain = t => String(t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const rnd = (a, b) => a + Math.random() * (b - a);
  function star(g, x, y, r, rot, fill, edge) {      // a four-pointed star
    g.save(); g.translate(x, y); g.rotate(rot); g.beginPath();
    for (let i = 0; i < 8; i++) { const rr = i % 2 ? r * 0.38 : r, an = i * Math.PI / 4; g[i ? "lineTo" : "moveTo"](Math.cos(an) * rr, Math.sin(an) * rr); }
    g.closePath(); g.fillStyle = fill; g.fill(); g.strokeStyle = edge; g.lineWidth = Math.max(1, r * 0.12); g.stroke(); g.restore();
  }
  const SHAPES = {          // particles that are a thing one names: drawn plainly, with an edge, so they read on any map
    heart(g, r, col) { g.beginPath(); g.moveTo(0, r * 0.9); g.bezierCurveTo(-r * 1.5, -r * 0.2, -r * 0.7, -r * 1.25, 0, -r * 0.45); g.bezierCurveTo(r * 0.7, -r * 1.25, r * 1.5, -r * 0.2, 0, r * 0.9); g.closePath();
      g.fillStyle = col; g.fill(); g.strokeStyle = "rgba(90, 10, 50, .7)"; g.lineWidth = Math.max(1, r * 0.16); g.stroke();
      g.fillStyle = "rgba(255,255,255,.75)"; g.beginPath(); g.arc(-r * 0.42, -r * 0.42, r * 0.2, 0, 6.2832); g.fill(); },
    bubble(g, r, col) { g.beginPath(); g.arc(0, 0, r, 0, 6.2832); g.fillStyle = "rgba(120, 220, 90, .22)"; g.fill(); g.strokeStyle = col; g.lineWidth = Math.max(1, r * 0.22); g.stroke();
      g.strokeStyle = "rgba(255,255,255,.85)"; g.lineWidth = Math.max(1, r * 0.16); g.beginPath(); g.arc(0, 0, r * 0.6, -2.4, -1.5); g.stroke(); },
    zed(g, r, col) { g.font = `800 ${Math.max(8, r * 3.2)}px Georgia, serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = Math.max(2, r * 0.5); g.strokeStyle = "rgba(10, 20, 45, .85)"; g.strokeText("Z", 0, 0); g.fillStyle = col; g.fillText("Z", 0, 0); },
    plus(g, r, col) { g.beginPath(); for (const [x, y, w, h] of [[-r, -r * 0.32, r * 2, r * 0.64], [-r * 0.32, -r, r * 0.64, r * 2]]) g.rect(x, y, w, h);
      g.strokeStyle = "rgba(10, 60, 35, .8)"; g.lineWidth = Math.max(1.5, r * 0.36); g.stroke(); g.fillStyle = col; g.fill(); },
    drop(g, r, col) { g.beginPath(); g.moveTo(0, -r * 1.5); g.bezierCurveTo(r * 1.1, -r * 0.1, r * 0.9, r, 0, r); g.bezierCurveTo(-r * 0.9, r, -r * 1.1, -r * 0.1, 0, -r * 1.5); g.closePath();
      g.fillStyle = col; g.fill(); g.strokeStyle = "rgba(20, 50, 80, .7)"; g.lineWidth = Math.max(1, r * 0.2); g.stroke(); },
  };
  /* The weapons as realistic pictures (tools/gen_weapons.py: web/art/fx/<kind>.png, laid horizontal, handle or nock on the left, and
     weapons.json with each one's size and the height its shaft runs at). Each is drawn over the span its drawn shape had, the hand at 0
     (a hand weapon) or the point at 0 (a missile); until a picture has loaded, or without one, the drawn shape stands in. */
  const WEAPON_SPAN = { sword: [-0.24, 0.98], dagger: [-0.2, 0.54], axe: [-0.16, 0.92], hammer: [-0.16, 0.94], mace: [-0.16, 0.96], spear: [-0.6, 1.04],
    staff: [-0.5, 0.92], arrow: [-1.08, 0.02], bolt: [-0.74, 0.02], javelin: [-1.44, 0.02] };
  const weaponArt = { meta: null, img: {}, asked: false };
  function weaponPicture(g, s, kind) {
    if (!weaponArt.asked) {
      weaponArt.asked = true;
      fetch("./static/art/fx/weapons.json").then(r => (r.ok ? r.json() : null)).then(meta => {
        if (!meta) return;
        for (const k of Object.keys(meta)) { const im = new Image(); im.src = "./static/art/fx/" + k + ".png"; weaponArt.img[k] = im; }
        weaponArt.meta = meta;
      }).catch(() => { /* no pictures: the drawn shapes */ });
    }
    const meta = weaponArt.meta?.[kind], im = weaponArt.img[kind], span = WEAPON_SPAN[kind];
    if (!meta || !span || !im || !im.complete || !im.naturalWidth) return false;
    const w = (span[1] - span[0]) * s, h = w * meta.h / meta.w;
    g.drawImage(im, span[0] * s, -meta.shaft * h, w, h);
    return true;
  }
  const sprites = new Map();
  function sprite(color) {                      // a soft round light of one colour
    if (!sprites.has(color)) {
      const c = document.createElement("canvas"); c.width = c.height = 64;
      const g = c.getContext("2d"), grad = g.createRadialGradient(32, 32, 0, 32, 32, 32);
      grad.addColorStop(0, color); grad.addColorStop(0.35, color + "aa"); grad.addColorStop(1, color + "00");
      g.fillStyle = grad; g.fillRect(0, 0, 64, 64);
      sprites.set(color, c);
    }
    return sprites.get(color);
  }

  const fx = {
    parts: [], items: [], log: [], cv: null, g: null, raf: 0, last: 0, s: 1,
    theme(text) { const t = plain(text); return (WORDS.find(([, re]) => re.test(t)) || ["arcane"])[0]; },
    map() { try { return state.carte || null; } catch { return null; } },
    still() { return matchMedia("(prefers-reduced-motion: reduce)").matches; },
    ready() {
      const map = this.map(), board = document.querySelector("#board");
      if (!map || !board || board.hidden || this.still()) return false;
      if (!this.cv) { this.cv = document.querySelector("#fx"); if (!this.cv) return false; this.g = this.cv.getContext("2d"); }
      const r = board.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1), w = Math.round(r.width * dpr), h = Math.round(r.height * dpr);
      if (w < 10) return false;
      if (this.cv.width !== w || this.cv.height !== h) { this.cv.width = w; this.cv.height = h; }
      this.s = w / map.cols;
      return true;
    },
    /* When what was just let loose strikes (a missile in flight, a blade being swung): the wound it causes waits for it (web/app.js earlyHits). */
    lands(seconds) { this.landsAt = Math.max(this.landsAt || 0, performance.now() + seconds * 1000); },
    note(kind, theme) {
      this.log.push({ kind, theme, at: performance.now() }); if (this.log.length > 60) this.log.shift();
      if (kind === "struck" || kind === "heal" || kind === "shield") return;
      this.recent = theme === "weapon" ? null : { theme, at: performance.now() };          // the magic last let loose: whoever is wounded next wears it for a moment
    },
    /* ---- the one who took it: the spell's own matter clings to the creature for a second or two, so the table sees who was hit ---- */
    struck(at, name) {
      if (!this.ready()) return false;
      const [a, b, c] = THEMES[name] || THEMES.arcane, x = at[0], y = at[1];
      if (performance.now() - (this.landsAt || -1e9) > 1500) { this.flash(at, b, 1.2, 0.25); this.ring(at, b, 0.75, 0.4, 0.08); }          // right after its missile's own burst, no second burst: only the matter that clings
      this.add({ d: 1.6, tick: k => {
        const heat = k < 0.65 ? 1 : (1 - k) / 0.35;
        if (name === "fire") {
          for (let i = 0; i < 3; i++) if (Math.random() < heat) this.emit({ x: x + rnd(-0.32, 0.32), y: y + rnd(-0.1, 0.42), vx: rnd(-0.25, 0.25), vy: rnd(-2.6, -1.2), max: rnd(0.3, 0.55), size: rnd(0.18, 0.32), grow: -0.35, c0: b, c1: c, alpha: 0.6 });
          if (Math.random() < heat * 0.6) this.emit({ x: x + rnd(-0.25, 0.25), y: y + rnd(0, 0.35), vy: rnd(-1.9, -1), max: 0.3, size: rnd(0.1, 0.17), grow: -0.25, c0: a, c1: b, alpha: 0.75 });
          if (Math.random() < 0.3) this.emit({ type: "spark", x: x + rnd(-0.3, 0.3), y: y + rnd(-0.3, 0.3), vx: rnd(-0.8, 0.8), vy: rnd(-3, -1.4), max: rnd(0.5, 0.9), size: 0.035, drag: 0.6, c0: a, c1: b });
          if (k > 0.4 && Math.random() < 0.3) this.emit({ type: "smoke", x: x + rnd(-0.25, 0.25), y: y - 0.3, vx: rnd(-0.2, 0.2), vy: rnd(-1.1, -0.5), max: rnd(0.8, 1.3), size: rnd(0.25, 0.4), grow: 0.35, c0: "#241e1a", alpha: 0.4 });
        } else if (name === "cold") {
          if (Math.random() < heat * 0.7) { const an = rnd(0, 6.28); this.emit({ type: "shard", x: x + Math.cos(an) * 0.35, y: y + Math.sin(an) * 0.35, vx: Math.cos(an) * 0.5, vy: Math.sin(an) * 0.5, max: rnd(0.4, 0.7), size: rnd(0.08, 0.15), drag: 3, rot: an, vr: rnd(-5, 5), c0: a, c1: b }); }
          if (Math.random() < heat * 0.6) this.emit({ x: x + rnd(-0.4, 0.4), y: y + rnd(-0.4, 0.4), vy: rnd(-0.2, 0.2), max: rnd(0.6, 1), size: rnd(0.25, 0.4), grow: 0.2, c0: b, c1: c, alpha: 0.4 });
        } else if (name === "lightning") {
          if (Math.random() < heat * 0.9) for (let i = 0; i < 2; i++) this.emit({ type: "spark", x: x + rnd(-0.35, 0.35), y: y + rnd(-0.4, 0.4), vx: rnd(-3, 3), vy: rnd(-3, 3), max: 0.2, size: 0.045, c0: a, c1: b });
          if (Math.random() < heat * 0.12) this.bolt([x + rnd(-0.5, 0.5), y - 0.9], [x + rnd(-0.2, 0.2), y + 0.3], "lightning", 0.14);
        } else if (name === "poison" || name === "acid") {
          if (Math.random() < heat * 0.7) this.emit({ type: "smoke", x: x + rnd(-0.35, 0.35), y: y + rnd(-0.2, 0.4), vx: rnd(-0.3, 0.3), vy: rnd(-0.6, -0.1), max: rnd(0.7, 1.2), size: rnd(0.25, 0.4), grow: 0.25, c0: c, alpha: 0.55 });
          if (Math.random() < heat * 0.5) this.emit({ x: x + rnd(-0.3, 0.3), y: y + rnd(0, 0.4), vy: rnd(-1, -0.4), max: rnd(0.4, 0.8), size: rnd(0.05, 0.1), c0: a, c1: b });
        } else {
          if (Math.random() < heat * 0.9) this.emit({ x: x + rnd(-0.35, 0.35), y: y + rnd(-0.2, 0.42), vx: rnd(-0.3, 0.3), vy: rnd(-1.7, -0.5), max: rnd(0.4, 0.8), size: rnd(0.12, 0.26), grow: -0.2, c0: b, c1: c, alpha: 0.75 });
          if (Math.random() < heat * 0.35) this.emit({ type: "spark", x: x + rnd(-0.3, 0.3), y: y + rnd(-0.3, 0.3), vx: rnd(-2, 2), vy: rnd(-2, 2), max: 0.3, size: 0.04, drag: 2, c0: a, c1: b });
        }
      } });
      this.note("struck", name);
      return true;
    },
    alive() { return this.parts.length + this.items.length; },
    carried: [],
    aura(text) { const t = plain(text); return (AURAS.find(([, re]) => re.test(t)) || [null])[0]; },
    carry(list) { this.carried = list || []; this.go(); },
    puff(at) {                                    // a light put out: a wisp of smoke and two last sparks where the flame was
      if (!at || !this.ready()) return;
      for (let i = 0; i < 5; i++) this.emit({ type: "smoke", x: at[0] + rnd(-0.05, 0.05), y: at[1] - i * 0.03, vx: rnd(-0.12, 0.12), vy: rnd(-0.7, -0.35), max: rnd(1, 1.6), size: rnd(0.08, 0.14), grow: 0.22, c0: "#5a5550", alpha: 0.55 });
      for (let i = 0; i < 2; i++) this.emit({ type: "spark", x: at[0], y: at[1], vx: rnd(-0.5, 0.5), vy: rnd(-1.2, -0.6), max: 0.5, size: 0.025, drag: 0.6, c0: "#fff3c4", c1: "#ff9a2e" });
    },          // also when the list empties: one more frame wipes what the states drew          // [{at: [x, y], kind}], set again whenever the map is drawn
    breathe(c, dt, now) {                        // a little of its state, every frame, around the creature
      if (c.where) c.at = c.where() || c.at;          // a carried flame goes where its bearer goes
      const figs = document.body.classList.contains("figs"), [x, y] = c.at, some = rate => Math.random() < rate * dt;
      if (c.kind === "torch" || c.kind === "embers") {          // a flame sends up an ember now and then, and a little smoke
        const [a, b] = THEMES.fire, wide = c.kind === "embers" ? 0.16 : 0.05;
        if (some(c.kind === "embers" ? 2.2 : 1.4)) this.emit({ type: "spark", x: x + rnd(-wide, wide), y: y - 0.04, vx: rnd(-0.35, 0.35), vy: rnd(-1.5, -0.7), max: rnd(0.7, 1.3), size: rnd(0.022, 0.034), drag: 0.4, c0: a, c1: b });
        if (some(1.2)) this.emit({ x: x + rnd(-wide, wide), y: y - 0.06, vx: rnd(-0.12, 0.12), vy: rnd(-0.9, -0.5), max: rnd(0.4, 0.7), size: rnd(0.035, 0.06), c0: a, c1: b, alpha: 0.8 });
        if (c.kind === "embers" && some(0.7)) this.emit({ type: "smoke", x: x + rnd(-0.1, 0.1), y: y - 0.25, vx: rnd(-0.1, 0.1), vy: rnd(-0.6, -0.35), max: rnd(1, 1.5), size: 0.16, grow: 0.25, c0: "#241e1a", alpha: 0.22 });
        return;
      }
      const head = y - (figs ? 0.78 : 0.42), mid = y - (figs ? 0.36 : 0), feet = y + (figs ? 0.06 : 0.34);          // a figurine stands on its square; a flat token fills it
      if (c.kind === "fire") {
        const [a, b, d] = THEMES.fire;
        if (some(34)) this.emit({ x: x + rnd(-0.38, 0.38), y: y + rnd(-0.2, 0.4), vx: rnd(-0.15, 0.15), vy: rnd(-2.2, -1), max: rnd(0.35, 0.6), size: rnd(0.22, 0.38), grow: -0.3, c0: b, c1: d, alpha: 0.6 });
        if (some(12)) this.emit({ x: x + rnd(-0.25, 0.25), y: y + rnd(0, 0.3), vy: rnd(-1.5, -0.8), max: 0.32, size: rnd(0.12, 0.2), c0: a, c1: b, alpha: 0.7 });
        if (some(3)) this.emit({ type: "spark", x: x + rnd(-0.3, 0.3), y: y, vx: rnd(-0.4, 0.4), vy: rnd(-2.4, -1.2), max: rnd(0.5, 0.9), size: 0.03, drag: 0.6, c0: a, c1: b });
        if (some(2)) this.emit({ type: "smoke", x: x + rnd(-0.2, 0.2), y: y - 0.4, vx: rnd(-0.15, 0.15), vy: rnd(-0.9, -0.5), max: rnd(0.8, 1.2), size: 0.2, grow: 0.3, c0: "#241e1a", alpha: 0.3 });
      } else if (c.kind === "poison") {
        const [a, b, d] = THEMES.poison;
        if (some(7)) this.emit({ type: "bubble", x: x + rnd(-0.32, 0.32), y: mid + rnd(0, 0.4), vy: rnd(-0.75, -0.4), max: rnd(0.9, 1.4), size: rnd(0.04, 0.085), sway: rnd(0, 6.28), c0: "#b7f28a" });
        if (some(9)) this.emit({ x: x + rnd(-0.4, 0.4), y: mid + rnd(-0.1, 0.45), vx: rnd(-0.1, 0.1), vy: rnd(-1, -0.4), max: rnd(0.6, 1), size: rnd(0.07, 0.12), c0: a, c1: b });
        if (some(7)) this.emit({ type: "smoke", x: x + rnd(-0.35, 0.35), y: y + rnd(-0.2, 0.3), vx: rnd(-0.15, 0.15), vy: rnd(-0.4, -0.1), max: rnd(0.9, 1.4), size: rnd(0.28, 0.4), grow: 0.15, c0: b, alpha: 0.4 });
      } else if (c.kind === "cold") {
        const [a, b] = THEMES.cold;
        if (some(14)) this.emit({ type: "shard", x: x + rnd(-0.45, 0.45), y: y + rnd(-0.5, 0.2), vy: rnd(0.2, 0.6), max: rnd(0.6, 1), size: rnd(0.07, 0.12), rot: rnd(0, 6), vr: rnd(-3, 3), c0: a, c1: b });
        if (some(2)) this.emit({ x: x + rnd(-0.3, 0.3), y: y + rnd(0, 0.35), vy: rnd(-0.2, 0), max: 1, size: rnd(0.25, 0.35), c0: b, alpha: 0.22 });
      } else if (c.kind === "stun") {              // the stars are drawn in halo(); a faint dizzy glint now and then
        if (some(3)) this.emit({ x: x + rnd(-0.3, 0.3), y: head - 0.16 + rnd(-0.08, 0.08), max: 0.35, size: 0.07, c0: "#fff3c4", c1: "#f2b544", alpha: 0.8 });
      } else if (c.kind === "deaf" || c.kind === "bind") {      // drawn in halo()
      } else if (c.kind === "blind") {             // smoke leaking from under the blindfold (drawn in halo())
        if (some(16)) this.emit({ type: "smoke", x: x + rnd(-0.26, 0.26), y: head + rnd(-0.08, 0.08), vx: rnd(-0.22, 0.22), vy: rnd(-0.25, -0.03), max: rnd(0.7, 1.1), size: rnd(0.12, 0.2), grow: 0.14, c0: "#020304", alpha: 0.8 });          // a dark cloud hanging round the head
      } else if (c.kind === "tired") {             // drops of sweat falling from the brow
        if (some(5)) this.emit({ type: "drop", x: x + rnd(-0.24, 0.24), y: head + rnd(-0.02, 0.08), vx: rnd(-0.1, 0.1), vy: 0.25, grav: 2.4, max: rnd(0.55, 0.8), size: rnd(0.045, 0.065), c0: "#bfe3ff" });
        if (some(2.5)) this.emit({ type: "smoke", x: x + rnd(-0.3, 0.3), y: mid + rnd(0, 0.3), vy: -0.12, max: 1.3, size: rnd(0.25, 0.35), c0: "#3a4650", alpha: 0.28 });
      } else if (c.kind === "stone") {             // grit falling from the stone now and then
        if (some(4)) this.emit({ type: "shard", x: x + rnd(-0.3, 0.3), y: mid + rnd(-0.4, 0.1), vy: rnd(0.3, 0.7), grav: 1.6, max: rnd(0.5, 0.8), size: rnd(0.04, 0.075), rot: rnd(0, 6), vr: rnd(-2, 2), c0: "#c9c4b8", c1: "#77736a" });
      } else if (c.kind === "shock") {             // paralysed: small arcs crawl over it (drawn in halo()), a spark now and then
        const [a, b] = THEMES.lightning;
        if (some(9)) this.emit({ type: "spark", x: x + rnd(-0.38, 0.38), y: mid + rnd(-0.45, 0.4), vx: rnd(-2.5, 2.5), vy: rnd(-2.5, 2.5), max: 0.16, size: 0.05, c0: a, c1: b });
      } else if (c.kind === "fear") {              // cold dread rising off it
        const [, b, d] = THEMES.necrotic;
        if (some(7)) this.emit({ type: "smoke", x: x + rnd(-0.38, 0.38), y: mid + rnd(-0.1, 0.4), vx: rnd(-0.15, 0.15), vy: rnd(-0.6, -0.2), max: rnd(0.8, 1.3), size: rnd(0.22, 0.34), grow: 0.15, c0: "#1a1028", alpha: 0.45 });
        if (some(5)) this.emit({ type: "drop", x: x + rnd(-0.26, 0.26), y: head, vy: 0.2, grav: 2, max: 0.6, size: 0.04, c0: "#d9c8ff" });
        if (some(3)) this.emit({ x: x + rnd(-0.4, 0.4), y: mid + rnd(-0.3, 0.3), max: 0.5, size: rnd(0.08, 0.13), c0: b, c1: d, alpha: 0.7 });
      } else if (c.kind === "curse") {             // dark motes drawn in towards it
        const [, b, d] = THEMES.necrotic;
        if (some(12)) { const an = rnd(0, 6.28); this.emit({ x: x + Math.cos(an) * 0.6, y: mid + Math.sin(an) * 0.6, vx: -Math.cos(an) * 1, vy: -Math.sin(an) * 1, max: 0.55, size: rnd(0.09, 0.15), c0: b, c1: d }); }
        if (some(4)) this.emit({ type: "smoke", x: x + rnd(-0.3, 0.3), y: mid + rnd(0, 0.4), vy: rnd(-0.5, -0.2), max: 1.1, size: rnd(0.22, 0.32), grow: 0.12, c0: "#160c22", alpha: 0.45 });
      } else if (c.kind === "charm") {             // little hearts rising
        if (some(3.2)) this.emit({ type: "heart", x: x + rnd(-0.28, 0.28), y: head + rnd(-0.05, 0.2), vy: rnd(-0.55, -0.35), max: rnd(1.1, 1.5), size: rnd(0.075, 0.105), sway: rnd(0, 6.28), c0: "#ff7fc4" });
        if (some(6)) this.emit({ x: x + rnd(-0.35, 0.35), y: mid + rnd(-0.3, 0.3), vy: rnd(-0.5, -0.2), max: rnd(0.7, 1.1), size: rnd(0.06, 0.1), c0: "#ffe6f7", c1: "#ff86d4", alpha: 0.8 });
      } else if (c.kind === "sleep") {             // Z, z, z drifting up from the head
        if (some(1.5)) this.emit({ type: "zed", x: x + 0.12, y: head - 0.02, vx: 0.16, vy: -0.34, max: 1.9, size: 0.07, grow: 0.05, sway: rnd(0, 6.28), c0: "#dfe9ff" });
        if (some(4)) this.emit({ x: x + rnd(-0.35, 0.35), y: mid + rnd(-0.2, 0.35), vy: rnd(-0.3, -0.1), max: rnd(0.9, 1.4), size: rnd(0.07, 0.11), c0: "#ffffff", c1: "#a9c8ff", alpha: 0.6 });
      } else if (c.kind === "holy") {              // motes of light rising under a halo (drawn in halo())
        const [a, b] = THEMES.radiant;
        if (some(8)) this.emit({ x: x + rnd(-0.34, 0.34), y: mid + rnd(-0.1, 0.4), vx: rnd(-0.06, 0.06), vy: rnd(-0.8, -0.35), max: rnd(0.8, 1.3), size: rnd(0.06, 0.11), c0: a, c1: b });
      } else if (c.kind === "focus") {             // a few motes lifting off the ring on the ground (drawn in halo())
        const [a, b] = THEMES.arcane;
        if (some(5)) { const an = rnd(0, 6.28); this.emit({ x: x + Math.cos(an) * 0.46, y: feet + Math.sin(an) * 0.17, vy: rnd(-0.5, -0.2), max: rnd(0.6, 1), size: rnd(0.05, 0.085), c0: a, c1: b, alpha: 0.85 }); }
      }
    },

    /* What a state draws around its creature every frame, as plain shapes the eye reads at once: stars turning over a stunned head,
       a blindfold, ropes, a halo, a ring on the ground. Drawn over the particles; `front` false is what passes behind the creature. */
    halo(g, s, c, now) {
      if (c.kind === "torch" || c.kind === "embers") return;          // the flame itself is drawn by the board and the figurine
      const figs = document.body.classList.contains("figs"), [x, y] = c.at, head = y - (figs ? 0.78 : 0.42), mid = y - (figs ? 0.36 : 0), feet = y + (figs ? 0.06 : 0.34), t = now / 1000;
      const ell = (cx, cy, rx, ry, a0, a1) => { g.beginPath(); g.ellipse(cx * s, cy * s, rx * s, ry * s, 0, a0, a1); g.stroke(); };
      g.lineCap = "round"; g.lineJoin = "round"; g.setLineDash([]);
      if (c.kind === "stun") {                     // three stars turning on a tilted ring over the head
        g.globalAlpha = 0.35; g.strokeStyle = "#fff3c4"; g.lineWidth = Math.max(1, 0.015 * s); ell(x, head - 0.16, 0.3, 0.085, 0, 6.2832);
        for (let i = 0; i < 3; i++) {
          const an = t * 3.1 + i * 2.094, sx = x + Math.cos(an) * 0.3, sy = head - 0.16 + Math.sin(an) * 0.085, big = 0.085 + 0.02 * Math.sin(an);
          g.globalAlpha = 0.55 + 0.45 * (Math.sin(an) > 0 ? 1 : 0.4);
          const r = big * 2.2 * s; g.drawImage(sprite("#ffd65c"), sx * s - r, sy * s - r, r * 2, r * 2);
          star(g, sx * s, sy * s, big * s, an * 1.5, "#fff8d6", "#b9791a");
        }
      } else if (c.kind === "blind") {             // a blindfold across the eyes, its knot trailing
        g.globalAlpha = 0.97; g.fillStyle = "#d9d2bf"; g.strokeStyle = "#1b1712"; g.lineWidth = Math.max(1.5, 0.022 * s);
        const w = 0.21, h = 0.06, by = head + 0.02;
        g.beginPath(); g.moveTo((x - w) * s, (by - h) * s); g.quadraticCurveTo(x * s, (by - h * 1.5) * s, (x + w) * s, (by - h) * s); g.lineTo((x + w) * s, (by + h) * s); g.quadraticCurveTo(x * s, (by + h * 0.5) * s, (x - w) * s, (by + h) * s); g.closePath(); g.fill(); g.stroke();
        g.strokeStyle = "#1b1712"; g.lineWidth = Math.max(3, 0.06 * s);
        for (const k of [0, 1]) { g.beginPath(); g.moveTo((x + w) * s, by * s); g.quadraticCurveTo((x + w + 0.1) * s, (by + 0.03 + k * 0.05) * s, (x + w + 0.13 + 0.02 * Math.sin(t * 3 + k)) * s, (by + 0.13 + k * 0.05) * s); g.stroke(); }
        g.strokeStyle = "#d9d2bf"; g.lineWidth = Math.max(1.5, 0.035 * s);
        for (const k of [0, 1]) { g.beginPath(); g.moveTo((x + w) * s, by * s); g.quadraticCurveTo((x + w + 0.1) * s, (by + 0.03 + k * 0.05) * s, (x + w + 0.13 + 0.02 * Math.sin(t * 3 + k)) * s, (by + 0.13 + k * 0.05) * s); g.stroke(); }
      } else if (c.kind === "deaf") {              // waves of sound that stop short of the ears, struck through
        for (const side of [-1, 1]) {
          const ex = x + side * 0.24, ey = head + 0.02;
          for (let i = 0; i < 3; i++) {
            const k = (t * 0.9 + i / 3) % 1, r = 0.34 - k * 0.22;
            g.globalAlpha = 0.75 * Math.sin(Math.PI * k); g.strokeStyle = "#cfd9e2"; g.lineWidth = Math.max(1, 0.028 * s);
            g.beginPath(); g.arc((ex + side * 0.02) * s, ey * s, r * s, side > 0 ? -0.8 : Math.PI - 0.8, side > 0 ? 0.8 : Math.PI + 0.8); g.stroke();
          }
          g.globalAlpha = 0.95; g.strokeStyle = "#ff6a50"; g.lineWidth = Math.max(1.5, 0.035 * s);
          g.beginPath(); g.moveTo((ex + side * 0.05) * s, (ey - 0.1) * s); g.lineTo((ex + side * 0.19) * s, (ey + 0.1) * s); g.stroke();
        }
      } else if (c.kind === "bind") {              // two turns of rope pulled tight around the body
        for (const [dy, ph] of [[-0.13, 0], [0.09, 1.3]]) {
          const squeeze = 1 + 0.035 * Math.sin(t * 5 + ph), rx = 0.31 * squeeze, ry = 0.095;
          g.setLineDash([0.07 * s, 0.035 * s]); g.lineDashOffset = -t * 0.12 * s;
          g.globalAlpha = 0.3; g.strokeStyle = "#6b4520"; g.lineWidth = Math.max(2, 0.06 * s); ell(x, mid + dy, rx, ry, Math.PI, 6.2832);          // the far side
          g.globalAlpha = 1; g.strokeStyle = "#5a3a1a"; g.lineWidth = Math.max(3, 0.075 * s); ell(x, mid + dy, rx, ry, 0, Math.PI);
          g.strokeStyle = "#e3bf7c"; g.lineWidth = Math.max(2, 0.05 * s); ell(x, mid + dy, rx, ry, 0, Math.PI);
          g.setLineDash([]);
        }
      } else if (c.kind === "shock") {             // paralysed: arcs that crawl over the body and jump
        const seed = Math.floor(t * 9);
        const rand = n => { const v = Math.sin(seed * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v); };
        for (let i = 0; i < 4; i++) {
          let px = x + (rand(i) - 0.5) * 0.5, py = mid + 0.08 + (rand(i + 9) - 0.5) * 0.6;
          g.beginPath(); g.moveTo(px * s, py * s);
          for (let j = 0; j < 4; j++) { px += (rand(i * 7 + j) - 0.5) * 0.3; py += (rand(i * 5 + j + 3) - 0.5) * 0.3; g.lineTo(px * s, py * s); }
          g.globalAlpha = 0.5; g.strokeStyle = "#6c9cff"; g.lineWidth = Math.max(2, 0.05 * s); g.stroke();
          g.globalAlpha = 1; g.strokeStyle = "#ffffff"; g.lineWidth = Math.max(1, 0.018 * s); g.stroke();
        }
      } else if (c.kind === "fear") {              // it shakes: short strokes trembling on both sides
        for (const side of [-1, 1]) for (let i = 0; i < 3; i++) {
          const bx = x + side * (0.36 + 0.03 * Math.sin(t * 38 + i * 2)), by = mid - 0.22 + i * 0.2;
          g.globalAlpha = 0.85; g.strokeStyle = "#e3d2ff"; g.lineWidth = Math.max(1.5, 0.028 * s);
          g.beginPath(); g.moveTo(bx * s, by * s); g.lineTo((bx + side * 0.05) * s, (by + 0.05) * s); g.lineTo(bx * s, (by + 0.1) * s); g.stroke();
        }
      } else if (c.kind === "holy") {              // a halo over the head
        const hy = head - 0.17 + 0.012 * Math.sin(t * 2.2), r = 0.42 * s;
        g.globalAlpha = 0.3; g.drawImage(sprite("#ffe494"), x * s - r, hy * s - r * 0.5, r * 2, r);
        g.globalAlpha = 0.95; g.strokeStyle = "#fff3c4"; g.lineWidth = Math.max(1.5, 0.035 * s); ell(x, hy, 0.19, 0.055, 0, 6.2832);
        g.globalAlpha = 0.5; g.strokeStyle = "#f2b544"; g.lineWidth = Math.max(1, 0.07 * s); ell(x, hy, 0.19, 0.055, 0, 6.2832);
      } else if (c.kind === "focus" || c.kind === "curse") {      // a ring of signs turning on the ground
        const curse = c.kind === "curse", col = curse ? "#b98cff" : "#a9c8ff", dir = curse ? -1 : 1, rx = 0.5, ry = 0.185;
        g.globalAlpha = 0.85; g.strokeStyle = col; g.lineWidth = Math.max(1.5, 0.025 * s); g.setLineDash([0.16 * s, 0.07 * s]); g.lineDashOffset = -dir * t * 0.35 * s; ell(x, feet, rx, ry, 0, 6.2832); g.setLineDash([]);
        g.globalAlpha = 0.3; g.lineWidth = Math.max(2, 0.07 * s); ell(x, feet, rx, ry, 0, 6.2832);
        for (let i = 0; i < 4; i++) { const an = dir * t * 1.1 + i * 1.5708, px = x + Math.cos(an) * rx, py = feet + Math.sin(an) * ry, r = 0.1 * s; g.globalAlpha = 0.9; g.drawImage(sprite(curse ? "#9a5cff" : "#ffffff"), px * s - r, py * s - r, r * 2, r * 2); }
      }
      g.setLineDash([]);
    },
    go() { if (!this.raf) { this.last = performance.now(); this.raf = requestAnimationFrame(t => this.frame(t)); } },

    /* One speck: glow (a soft light), spark (a streak along its way), smoke (drawn dark, not added), shard (a sliver of ice). */
    emit(p) { this.parts.push({ type: "glow", vx: 0, vy: 0, life: 0, max: 0.5, size: 0.2, grow: 0, drag: 0, grav: 0, alpha: 1, ...p }); this.go(); },
    add(item) { this.items.push({ t: 0, d: 0.3, wait: 0, ...item }); this.go(); },

    frame(now) {
      this.raf = 0;
      const dt = Math.max(0, Math.min(0.05, (now - this.last) / 1000));          // the first frame's stamp can be a hair before the moment it was asked for: time never runs backwards
      this.last = now;
      if (!this.ready()) { this.parts = []; this.items = []; if (!this.map()) this.carried = []; else if (this.carried.length) setTimeout(() => this.go(), 500); return; }
      const g = this.g, s = this.s;
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.clearRect(0, 0, this.cv.width, this.cv.height);
      for (const it of this.items) {
        if (it.wait > 0) { it.wait -= dt; continue; }
        it.t += dt;
        if (it.tick) it.tick(Math.min(1, it.t / it.d), dt);
      }
      for (const c of this.carried) this.breathe(c, dt, now);
      for (const p of this.parts) {
        p.life += dt;
        p.vx -= p.vx * p.drag * dt; p.vy -= p.vy * p.drag * dt; p.vy += p.grav * dt;
        p.x += p.vx * dt; p.y += p.vy * dt; p.size += p.grow * dt;
        if (p.rot !== undefined) p.rot += (p.vr || 0) * dt;
      }
      this.parts = this.parts.filter(p => p.life < p.max && p.size > 0.005);
      g.globalCompositeOperation = "source-over";
      for (const p of this.parts) if (p.type === "smoke") {
        const k = p.life / p.max, r = p.size * s;
        g.globalAlpha = p.alpha * (k < 0.2 ? k / 0.2 : 1 - (k - 0.2) / 0.8);
        g.drawImage(sprite(p.c0), p.x * s - r, p.y * s - r, r * 2, r * 2);
      }
      g.globalCompositeOperation = "lighter";
      for (const p of this.parts) {
        if (p.type === "smoke" || SHAPES[p.type]) continue;
        const k = p.life / p.max, color = k < 0.45 || !p.c1 ? p.c0 : p.c1;
        g.globalAlpha = Math.max(0, p.alpha * (k < 0.1 ? k / 0.1 : 1 - (k - 0.1) / 0.9));
        if (p.type === "glow") { const r = p.size * s; g.drawImage(sprite(color), p.x * s - r, p.y * s - r, r * 2, r * 2); }
        else if (p.type === "spark") {
          const v = Math.hypot(p.vx, p.vy) || 1, len = Math.min(0.5, v * 0.05) + p.size;
          g.strokeStyle = color; g.lineWidth = Math.max(1, p.size * s * 0.5); g.lineCap = "round";
          g.beginPath(); g.moveTo(p.x * s, p.y * s); g.lineTo((p.x - p.vx / v * len) * s, (p.y - p.vy / v * len) * s); g.stroke();
        } else if (p.type === "shard") {
          g.save(); g.translate(p.x * s, p.y * s); g.rotate(p.rot || 0); g.fillStyle = color;
          g.beginPath(); g.moveTo(0, -p.size * s); g.lineTo(p.size * s * 0.35, p.size * s * 0.6); g.lineTo(-p.size * s * 0.35, p.size * s * 0.6); g.closePath(); g.fill(); g.restore();
        }
      }
      g.globalCompositeOperation = "source-over";
      for (const p of this.parts) if (SHAPES[p.type]) {          // hearts, bubbles, drops, Z: plain, swaying a little as they go
        const k = p.life / p.max, sway = p.sway === undefined ? 0 : Math.sin(p.life * 4 + p.sway) * 0.05;
        g.globalAlpha = Math.max(0, k < 0.12 ? k / 0.12 : k > 0.7 ? (1 - k) / 0.3 : 1);
        g.save(); g.translate((p.x + sway) * s, p.y * s); if (p.type === "zed") g.rotate(-0.2 + sway * 2); SHAPES[p.type](g, p.size * s, p.c0); g.restore();
      }
      for (const c of this.carried) { g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; this.halo(g, s, c, now); }
      for (const it of this.items) if (it.wait <= 0 && it.draw) { g.globalAlpha = 1; g.globalCompositeOperation = it.plain ? "source-over" : "lighter"; it.draw(g, Math.min(1, it.t / it.d), s); }
      for (const it of this.items) if (it.wait <= 0 && it.t >= it.d && it.done) { const done = it.done; it.done = null; done(); }
      this.items = this.items.filter(it => it.wait > 0 || it.t < it.d);
      g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
      if (this.alive() || this.carried.length) this.go(); else g.clearRect(0, 0, this.cv.width, this.cv.height);
    },

    /* ---- a small weapon, drawn along x from the hand that holds it (at 0,0) ---- */
    arm(g, s, kind) {
      if (kind !== "fist" && weaponPicture(g, s, WEAPON_SPAN[kind] ? kind : "staff")) return;
      const steel = "#e4ebf0", edge = "#7f909c", wood = "#7a5530", gold = "#c9a36a";
      const bar = (x0, x1, w, col) => { g.strokeStyle = col; g.lineWidth = Math.max(1.5, w * s); g.lineCap = "round"; g.beginPath(); g.moveTo(x0 * s, 0); g.lineTo(x1 * s, 0); g.stroke(); };
      const shape = (pts, col) => { g.fillStyle = col; g.strokeStyle = edge; g.lineWidth = Math.max(1, 0.018 * s); g.lineJoin = "round"; g.beginPath(); pts.forEach((q, i) => g[i ? "lineTo" : "moveTo"](q[0] * s, q[1] * s)); g.closePath(); g.fill(); g.stroke(); };
      if (kind === "sword" || kind === "dagger") {
        const L = kind === "sword" ? 0.95 : 0.5, w = kind === "sword" ? 0.06 : 0.05;
        shape([[0.1, -w], [L - 0.14, -w * 0.85], [L, 0], [L - 0.14, w * 0.85], [0.1, w]], steel);
        g.strokeStyle = "#ffffff"; g.globalAlpha *= 0.8; g.lineWidth = Math.max(1, 0.012 * s); g.beginPath(); g.moveTo(0.14 * s, 0); g.lineTo((L - 0.14) * s, 0); g.stroke(); g.globalAlpha /= 0.8;
        bar(-0.16, 0.08, 0.05, wood);
        g.strokeStyle = gold; g.lineWidth = Math.max(2, 0.05 * s); g.beginPath(); g.moveTo(0.09 * s, -(kind === "sword" ? 0.16 : 0.1) * s); g.lineTo(0.09 * s, (kind === "sword" ? 0.16 : 0.1) * s); g.stroke();
        g.fillStyle = gold; g.beginPath(); g.arc(-0.18 * s, 0, 0.04 * s, 0, 6.2832); g.fill();
      } else if (kind === "fist") {
        g.save(); g.scale(1.3, 1.3); g.lineJoin = "round"; g.lineCap = "round";          // just a fist, seen from its side: the back of the hand, four fingers folded in front, the thumb across them
        g.strokeStyle = "#ffffff"; g.lineWidth = Math.max(1, 0.022 * s); const al = g.globalAlpha; g.globalAlpha = al * 0.45; for (const [y, l] of [[-0.13, 0.3], [0, 0.42], [0.13, 0.3]]) { g.beginPath(); g.moveTo(-0.08 * s, y * s); g.lineTo((-0.08 - l) * s, y * s); g.stroke(); } g.globalAlpha = al;      // the speed of it
        const skin = g.createLinearGradient(0, -0.22 * s, 0, 0.22 * s); skin.addColorStop(0, "#f6d6b0"); skin.addColorStop(0.6, "#e2ad80"); skin.addColorStop(1, "#b97c52");
        g.fillStyle = skin; g.strokeStyle = "#4a2c18"; g.lineWidth = Math.max(1.2, 0.02 * s);
        for (const y of [-0.155, -0.052, 0.052, 0.155]) { g.beginPath(); g.roundRect(0.2 * s, (y - 0.05) * s, 0.27 * s, 0.1 * s, 0.045 * s); g.fill(); g.stroke(); }          // the fingers
        g.beginPath(); g.roundRect(-0.04 * s, -0.215 * s, 0.33 * s, 0.43 * s, [0.12 * s, 0.05 * s, 0.05 * s, 0.12 * s]); g.fill(); g.stroke();          // the back of the hand
        g.beginPath(); g.ellipse(0.2 * s, 0.165 * s, 0.155 * s, 0.062 * s, -0.22, 0, 6.2832); g.fill(); g.stroke();          // the thumb
        g.strokeStyle = "#ffffff"; g.globalAlpha = al * 0.7; g.lineWidth = Math.max(1, 0.014 * s); for (const y of [-0.155, -0.052, 0.052]) { g.beginPath(); g.moveTo(0.37 * s, (y - 0.028) * s); g.lineTo(0.44 * s, (y - 0.028) * s); g.stroke(); }          // light on the knuckles
        g.strokeStyle = "#8a5a3a"; g.globalAlpha = al * 0.6; g.beginPath(); g.moveTo(0.02 * s, -0.12 * s); g.quadraticCurveTo(0.1 * s, -0.06 * s, 0.03 * s, 0.02 * s); g.stroke();
        g.globalAlpha = al; g.restore();
      } else if (kind === "axe") {
        bar(-0.15, 0.8, 0.05, wood);
        shape([[0.6, 0.02], [0.57, 0.12], [0.42, 0.27], [0.53, 0.35], [0.66, 0.38], [0.79, 0.35], [0.9, 0.27], [0.75, 0.12], [0.72, 0.02]], steel);          // a bearded blade, its edge a curve
      } else if (kind === "hammer") {
        bar(-0.15, 0.74, 0.055, wood);
        shape([[0.66, -0.2], [0.92, -0.2], [0.92, 0.2], [0.66, 0.2]], "#b9c2c9");
        g.fillStyle = "#ffffff"; g.globalAlpha *= 0.5; g.fillRect(0.69 * s, -0.17 * s, 0.05 * s, 0.34 * s); g.globalAlpha /= 0.5;
      } else if (kind === "mace") {
        bar(-0.15, 0.66, 0.055, wood);
        const spikes = []; for (let i = 0; i < 16; i++) { const an = i * 0.3927, r = i % 2 ? 0.12 : 0.2; spikes.push([0.76 + Math.cos(an) * r, Math.sin(an) * r]); }
        shape(spikes, "#b9c2c9");
      } else if (kind === "spear") {
        bar(-0.55, 0.72, 0.045, wood);
        shape([[0.7, -0.07], [1.0, 0], [0.7, 0.07]], steel);
      } else { bar(-0.45, 0.85, 0.06, wood); g.fillStyle = gold; g.beginPath(); g.arc(0.87 * s, 0, 0.05 * s, 0, 6.2832); g.fill(); }      // a staff
    },
    swing(arm, from, to, d = 0.8) {          // the weapon itself: wound back, swung through the one it hits, then gone
      const ang = Math.atan2(to[1] - from[1], to[0] - from[0]), ux = Math.cos(ang), uy = Math.sin(ang), back = 0.3, cut = 0.56;
      const side = ux < 0 ? -1 : 1;          // it always comes down from above
      this.add({ d, plain: true, draw: (g, k, s) => {
        const q = k < back ? 0 : Math.min(1, (k - back) / (cut - back)), e = q * q * (3 - 2 * q), fade = k < 0.12 ? k / 0.12 : k > 0.72 ? (1 - k) / 0.28 : 1;
        let hx = to[0] - ux * 0.8, hy = to[1] - uy * 0.8, turn = ang;
        if (arm === "spear" || arm === "dagger" || arm === "fist") { const push = k < back ? -0.3 * (k / back) : -0.3 + 0.75 * e; hx += ux * push; hy += uy * push; }
        else turn = ang + side * (-1.2 - 0.35 * Math.min(1, k / back) + 2.05 * e);
        g.save(); g.translate(hx * s, hy * s); g.rotate(turn); if (side < 0) g.scale(1, -1); g.globalAlpha = fade;
        this.arm(g, s, arm); g.restore();
      } });
      return d * (back + (cut - back) * 0.7);          // seconds until it meets its target
    },

    /* ---- building blocks ---- */
    flash(at, color, size = 1.2, d = 0.22) {
      this.add({ d, draw: (g, k, s) => { const r = size * (0.6 + 0.6 * k) * s; g.globalAlpha = 1 - k; g.drawImage(sprite(color), at[0] * s - r, at[1] * s - r, r * 2, r * 2); } });
    },
    ring(at, color, to = 1, d = 0.35, width = 0.1, from = 0.1) {
      this.add({ d, draw: (g, k, s) => { const e = 1 - (1 - k) * (1 - k); g.globalAlpha = 1 - k; g.strokeStyle = color; g.lineWidth = Math.max(1, width * s * (1 - k * 0.6)); g.beginPath(); g.arc(at[0] * s, at[1] * s, (from + (to - from) * e) * s, 0, Math.PI * 2); g.stroke(); } });
    },
    sparks(at, colors, n = 14, speed = 4, life = 0.45, cone = null) {
      for (let i = 0; i < n; i++) {
        const a = cone ? cone[0] + rnd(-cone[1], cone[1]) : rnd(0, Math.PI * 2), v = speed * rnd(0.35, 1);
        this.emit({ type: "spark", x: at[0], y: at[1], vx: Math.cos(a) * v, vy: Math.sin(a) * v, max: life * rnd(0.6, 1.2), size: rnd(0.03, 0.07), drag: 3.5, c0: colors[0], c1: colors[1] });
      }
    },
    burst(at, name, power = 1) {
      const [a, b, c] = THEMES[name] || THEMES.arcane;
      this.flash(at, a, 1.0 * power, 0.22); this.flash(at, b, 1.7 * power, 0.4);
      this.ring(at, a, 0.75 * power, 0.3, 0.12); this.add({ wait: 0.07, d: 0.01, done: () => this.ring(at, b, 1.15 * power, 0.5, 0.07) });
      this.sparks(at, [a, b], Math.round(20 * power), 5.5 * power, 0.55);
      for (let i = 0; i < 10 * power; i++) this.emit({ x: at[0] + rnd(-0.15, 0.15), y: at[1] + rnd(-0.15, 0.15), vx: rnd(-1.1, 1.1), vy: rnd(-1.3, 0.6), max: rnd(0.35, 0.7), size: rnd(0.2, 0.42), grow: -0.3, drag: 2, c0: b, c1: c, alpha: 0.8 });
      for (let i = 0; i < 6 * power; i++) this.emit({ x: at[0] + rnd(-0.35, 0.35), y: at[1] + rnd(-0.2, 0.3), vx: rnd(-0.15, 0.15), vy: rnd(-0.7, -0.25), max: rnd(0.8, 1.3), size: rnd(0.05, 0.09), c0: a, c1: b, alpha: 0.9 });      // what lingers a moment
      const mark = name === "cold" ? "#dff6ff" : name === "radiant" || name === "heal" ? "#fff0b8" : "#050505", al = mark === "#050505" ? 0.42 : 0.3;      // what it leaves on the ground for a breath
      this.add({ d: 1.3, plain: mark === "#050505", draw: (g, k, s) => { const r = 0.62 * power * s; g.globalAlpha = al * (1 - k) * (k < 0.08 ? k / 0.08 : 1); g.save(); g.translate(at[0] * s, (at[1] + 0.2) * s); g.scale(1, 0.42); g.drawImage(sprite(mark), -r, -r, r * 2, r * 2); g.restore(); } });
      if (name === "fire") for (let i = 0; i < 6; i++) this.emit({ type: "smoke", x: at[0] + rnd(-0.2, 0.2), y: at[1], vx: rnd(-0.3, 0.3), vy: rnd(-0.9, -0.4), max: rnd(0.7, 1.2), size: rnd(0.25, 0.4), grow: 0.4, c0: "#2a2420", alpha: 0.45 });
      if (name === "cold") for (let i = 0; i < 11; i++) { const an = rnd(0, 6.28), v = rnd(1.5, 4); this.emit({ type: "shard", x: at[0], y: at[1], vx: Math.cos(an) * v, vy: Math.sin(an) * v, max: rnd(0.4, 0.7), size: rnd(0.09, 0.16), drag: 3, rot: an, vr: rnd(-8, 8), c0: a, c1: b }); }
      if (name === "necrotic" || name === "psychic") for (let i = 0; i < 5; i++) this.emit({ type: "smoke", x: at[0] + rnd(-0.25, 0.25), y: at[1] + rnd(-0.1, 0.2), vx: rnd(-0.4, 0.4), vy: rnd(-0.6, -0.1), max: rnd(0.7, 1.1), size: rnd(0.22, 0.34), grow: 0.3, c0: "#160c22", alpha: 0.5 });
    },
    charge(at, name, d = 0.24, power = 1) {      // magic gathering in the caster's hand before it leaves
      const [a, b] = THEMES[name] || THEMES.arcane;
      this.add({ d, tick: () => { for (let i = 0; i < 2; i++) { const an = rnd(0, 6.28), far = rnd(0.45, 0.75) * power, life = Math.min(d, 0.4); this.emit({ x: at[0] + Math.cos(an) * far, y: at[1] + Math.sin(an) * far, vx: -Math.cos(an) * far / life * 0.9, vy: -Math.sin(an) * far / life * 0.9, max: life, size: rnd(0.07, 0.12), c0: a, c1: b }); } },
        draw: (g, k, s) => { const r = (0.16 + 0.34 * k) * power * s;
          if (d >= 0.6) {          // a long casting: a circle of its colour turns on the ground, closing in as the magic gathers
            const y = (at[1] + (document.body.classList.contains("figs") ? 0.62 : 0.1)) * s, fade = Math.min(1, k / 0.15) * (k > 0.85 ? (1 - k) / 0.15 : 1), R = (0.95 - 0.25 * k) * power * s;
            g.save(); g.translate(at[0] * s, y); g.scale(1, 0.42); g.lineCap = "round";
            g.globalAlpha = 0.55 * fade; g.strokeStyle = b; g.lineWidth = Math.max(1, 0.03 * s); g.beginPath(); g.arc(0, 0, R, 0, 6.2832); g.stroke();
            g.globalAlpha = 0.95 * fade; g.strokeStyle = a; g.lineWidth = Math.max(1.5, 0.055 * s);
            for (let i = 0; i < 6; i++) { const t0 = k * 5 + i * 1.0472; g.beginPath(); g.arc(0, 0, R * 0.8, t0, t0 + 0.55); g.stroke(); }
            g.globalAlpha = 0.5 * fade; for (let i = 0; i < 3; i++) { const t0 = -k * 7 + i * 2.0944; g.beginPath(); g.arc(0, 0, R * 0.55, t0, t0 + 1.1); g.stroke(); }
            g.restore();
          }
          g.globalAlpha = 0.35 + 0.65 * k; g.drawImage(sprite(b), at[0] * s - r, at[1] * s - r, r * 2, r * 2); g.drawImage(sprite(a), at[0] * s - r * 0.45, at[1] * s - r * 0.45, r * 0.9, r * 0.9); } });
    },

    /* ---- something that flies from one to another ---- */
    fly(from, to, ms, bend, step, done) {
      const dx = to[0] - from[0], dy = to[1] - from[1], far = Math.hypot(dx, dy) || 1, ux = dx / far, uy = dy / far, at = [from[0], from[1]];
      this.add({ d: ms / 1000, tick: (k, dt) => { const side = Math.sin(Math.PI * k) * bend; at[0] = from[0] + dx * k - uy * side; at[1] = from[1] + dy * k + ux * side; step && step(at, k, dt); },
        draw: (g, k, s) => this._flying && this._flying(g, s, at, Math.atan2(dy + Math.cos(Math.PI * k) * bend * ux * 2, dx - Math.cos(Math.PI * k) * bend * uy * 2), k), done });
      return at;
    },
    arrow(from, to, kind = "arrow", arm = "dagger") {            // arrow, bolt (crossbow), javelin, or a thrown blade that spins: nocked and drawn back, then let fly
      { const gap = Math.hypot(to[0] - from[0], to[1] - from[1]) || 1, out = Math.min(gap * 0.4, kind === "blade" ? 0.5 : kind === "javelin" ? 0.7 : 1.3); from = [from[0] + (to[0] - from[0]) / gap * out, from[1] + (to[1] - from[1]) / gap * out]; }      // held out in front of the one who shoots, not behind
      const far = Math.hypot(to[0] - from[0], to[1] - from[1]), ms = Math.max(300, Math.min(850, far * (kind === "bolt" ? 55 : 72)));
      const len = kind === "bolt" ? 0.7 : kind === "javelin" ? 1.4 : kind === "blade" ? 0.55 : 1.05, dx = to[0] - from[0], dy = to[1] - from[1], ang = Math.atan2(dy, dx), at = [from[0], from[1]];
      const ux = dx / (far || 1), uy = dy / (far || 1), pull = kind === "blade" ? 1.2 : 1.36, draw = pull * 1000 / (pull * 1000 + ms);          // the share of the time spent drawing back
      let spin = 0;
      this.lands(pull + ms / 1000);
      this.add({ d: pull + ms / 1000, tick: (k, dt) => {
          if (k < draw) { const q = k / draw, back = 0.32 * (1 - (1 - q) * (1 - q)), shake = q > 0.6 ? rnd(-0.012, 0.012) : 0; at[0] = from[0] - ux * back - uy * shake; at[1] = from[1] - uy * back + ux * shake; return; }      // held back, trembling
          const e = (k - draw) / (1 - draw); at[0] = from[0] + dx * e; at[1] = from[1] + dy * e - Math.sin(Math.PI * e) * Math.min(0.5, far * 0.05); spin += dt * 26;
          if (Math.random() < 0.5) this.emit({ x: at[0], y: at[1], max: 0.18, size: 0.07, c0: "#efe8d8", alpha: 0.35 }); },
        plain: true,
        draw: (g, k, s) => {
          const q = Math.min(1, k / draw), backd = 0.32 * (1 - (1 - q) * (1 - q)), e = k < draw ? 0 : (k - draw) / (1 - draw);
          if (kind === "arrow" && e < 0.3) {          // the bow: it bends as the string comes back, springs straight when it lets go, then fades
            const bend = k < draw ? backd : 0, tipx = -0.74 - bend * 0.35, nock = k < draw ? -len - backd : tipx;
            g.save(); g.translate(from[0] * s, from[1] * s); g.rotate(ang); g.globalAlpha = k < draw ? Math.min(1, q / 0.15) : 1 - e / 0.3; g.lineCap = "round"; g.lineJoin = "round";
            g.strokeStyle = "#f1e8d2"; g.lineWidth = Math.max(1, 0.016 * s); g.beginPath(); g.moveTo(tipx * s, -0.62 * s); g.lineTo(nock * s, 0); g.lineTo(tipx * s, 0.62 * s); g.stroke();
            for (const [col, w] of [["#3d2814", 0.075], ["#8a5a2c", 0.05]]) { g.strokeStyle = col; g.lineWidth = Math.max(2, w * s); g.beginPath(); g.moveTo(tipx * s, -0.62 * s); g.quadraticCurveTo((-0.2 + bend * 0.25) * s, 0, tipx * s, 0.62 * s); g.stroke(); }
            g.strokeStyle = "#c9a36a"; g.lineWidth = Math.max(2, 0.06 * s); g.beginPath(); g.moveTo((-0.47 - bend * 0.06) * s, -0.09 * s); g.lineTo((-0.47 - bend * 0.06) * s, 0.09 * s); g.stroke();      // the grip
            g.restore();
          }
          g.save(); g.translate(at[0] * s, at[1] * s); g.lineCap = "round"; g.lineJoin = "round";
          if (kind === "blade") { const side = ux < 0 ? -1 : 1, cock = -1.9 * (1 - (1 - q) * (1 - q)); g.rotate(ang + side * (cock + spin)); if (side < 0) g.scale(1, -1); g.globalAlpha = 1; g.translate(-0.3 * s, 0); this.arm(g, s, arm); g.restore(); return; }      // raised behind the shoulder, edge towards the target, then it turns over and over as it flies
          g.rotate(ang);
          if (k >= draw) { const grad = g.createLinearGradient(-len * s * 2.4, 0, -len * s, 0); grad.addColorStop(0, "#fff6dc00"); grad.addColorStop(1, "#fff6dc88"); g.strokeStyle = grad; g.lineWidth = Math.max(1.5, 0.05 * s); g.beginPath(); g.moveTo(-len * s * 2.4, 0); g.lineTo(-len * s, 0); g.stroke(); }          // the streak behind it
          g.globalAlpha = 1;
          if (weaponPicture(g, s, kind)) { g.restore(); return; }
          const thick = kind === "javelin" ? 0.06 : 0.034, head = kind === "javelin" ? 1.5 : kind === "bolt" ? 0.85 : 1;
          g.strokeStyle = "#4a3018"; g.lineWidth = Math.max(2, (thick + 0.022) * s); g.beginPath(); g.moveTo(-len * s, 0); g.lineTo(-0.12 * s, 0); g.stroke();          // the shaft: dark edge, wood, a light along it
          g.strokeStyle = "#a9793f"; g.lineWidth = Math.max(1.2, thick * s); g.beginPath(); g.moveTo(-len * s, 0); g.lineTo(-0.12 * s, 0); g.stroke();
          g.strokeStyle = "#e6c58e"; g.lineWidth = Math.max(0.8, 0.01 * s); g.beginPath(); g.moveTo(-len * s, -thick * 0.25 * s); g.lineTo(-0.14 * s, -thick * 0.25 * s); g.stroke();
          g.fillStyle = "#e3eaef"; g.strokeStyle = "#5f6f7a"; g.lineWidth = Math.max(1, 0.014 * s);          // the head: a steel broadhead with its ridge
          g.beginPath(); g.moveTo(0, 0); g.lineTo(-0.2 * head * s, -0.075 * head * s); g.lineTo(-0.13 * head * s, 0); g.lineTo(-0.2 * head * s, 0.075 * head * s); g.closePath(); g.fill(); g.stroke();
          g.strokeStyle = "#ffffff"; g.lineWidth = Math.max(0.8, 0.01 * s); g.beginPath(); g.moveTo(-0.02 * s, 0); g.lineTo(-0.13 * head * s, 0); g.stroke();
          if (kind === "arrow" || kind === "bolt") {          // the feathers: two vanes swept back, barbs drawn on them, and the nock
            const f = kind === "bolt" ? 0.7 : 1;
            for (const o of [-1, 1]) {
              g.fillStyle = o < 0 ? "#b5392a" : "#d9d2bd"; g.strokeStyle = "#5a1c14"; g.lineWidth = Math.max(0.8, 0.008 * s);
              g.beginPath(); g.moveTo((-len + 0.3 * f) * s, o * 0.012 * s); g.lineTo((-len + 0.2 * f) * s, o * 0.085 * f * s); g.lineTo((-len - 0.04) * s, o * 0.095 * f * s); g.lineTo((-len + 0.03) * s, o * 0.012 * s); g.closePath(); g.fill(); g.stroke();
              g.globalAlpha = 0.4; for (let i = 1; i < 5; i++) { const x = -len + 0.03 + i * 0.05 * f; g.beginPath(); g.moveTo(x * s, o * 0.015 * s); g.lineTo((x - 0.05 * f) * s, o * 0.085 * f * s); g.stroke(); } g.globalAlpha = 1;
            }
            g.fillStyle = "#f1e8d2"; g.fillRect((-len - 0.035) * s, -0.02 * s, 0.045 * s, 0.04 * s);
          }
          g.restore();
        },
        done: () => { this.flash(to, "#fff6dc", 0.5, 0.14); this.ring(to, "#f3ead2", 0.45, 0.25, 0.05); this.sparks(to, ["#fff6dc", "#c9a36a"], 9, 3.2, 0.3, [ang + Math.PI, 1.1]);
          for (let i = 0; i < 4; i++) this.emit({ type: "smoke", x: to[0], y: to[1], vx: rnd(-0.5, 0.5), vy: rnd(-0.6, 0), max: 0.5, size: 0.14, grow: 0.5, c0: "#8a7a62", alpha: 0.4 }); } });
      this.note(kind, "weapon");
    },
    orb(from, to, name, { bend = 0, power = 1, delay = 0, pace = 95, lead = 0.96 } = {}) {       // a bolt of magic: gathered, then a bright head drawing a tail of its own colour, a burst where it lands
      const [a, b, c] = THEMES[name] || THEMES.arcane, far = Math.hypot(to[0] - from[0], to[1] - from[1]), ms = Math.max(pace > 80 ? 380 : 220, Math.min(pace > 80 ? 1150 : 640, far * pace));
      const dx = to[0] - from[0], dy = to[1] - from[1], ux = dx / (far || 1), uy = dy / (far || 1), at = [from[0], from[1]], tail = [];
      if (lead) this.add({ wait: delay, d: 0.01, done: () => this.charge(from, name, lead, power) });
      this.lands(delay + lead + ms / 1000);
      this.add({ wait: delay + lead, d: ms / 1000,
        tick: k => { const e = k < 0.25 ? k * k * 2 : 0.125 + (k - 0.25) * 1.1667, side = Math.sin(Math.PI * e) * bend;          // it leaves slowly, then flies
          at[0] = from[0] + dx * e - uy * side; at[1] = from[1] + dy * e + ux * side;
          tail.push([at[0], at[1]]); if (tail.length > 16) tail.shift();
          for (let i = 0; i < 2; i++) this.emit({ x: at[0] + rnd(-0.06, 0.06), y: at[1] + rnd(-0.06, 0.06), vx: -ux * rnd(0.2, 1.2) + rnd(-0.4, 0.4), vy: -uy * rnd(0.2, 1.2) + rnd(-0.4, 0.4), max: rnd(0.3, 0.6), size: rnd(0.14, 0.26) * power, grow: -0.4, c0: b, c1: c, alpha: 0.7 });
          if (Math.random() < 0.6) this.emit({ type: "spark", x: at[0], y: at[1], vx: rnd(-2, 2), vy: rnd(-2, 2), max: 0.3, size: 0.04, drag: 3, c0: a, c1: b });
          if (name === "fire" && Math.random() < 0.4) this.emit({ type: "smoke", x: at[0], y: at[1], vx: rnd(-0.2, 0.2), vy: rnd(-0.6, -0.2), max: 0.7, size: 0.16, grow: 0.4, c0: "#2a2420", alpha: 0.35 });
          if (name === "cold" && Math.random() < 0.5) this.emit({ type: "shard", x: at[0], y: at[1], vx: rnd(-1, 1), vy: rnd(-1, 1), max: 0.4, size: 0.08, rot: rnd(0, 6), vr: rnd(-9, 9), c0: a, c1: b }); },
        draw: (g, k, s) => {
          g.lineCap = "round"; g.lineJoin = "round";
          for (const [col, wide, al] of [[c, 0.34, 0.45], [b, 0.2, 0.8], [a, 0.075, 1]]) for (let i = 1; i < tail.length; i++) {          // the tail: thick and bright at the head, a thread at its end
            const w = i / tail.length; g.globalAlpha = al * w; g.strokeStyle = col; g.lineWidth = Math.max(1, wide * power * w * s);
            g.beginPath(); g.moveTo(tail[i - 1][0] * s, tail[i - 1][1] * s); g.lineTo(tail[i][0] * s, tail[i][1] * s); g.stroke();
          }
          const beat = 1 + 0.14 * Math.sin(k * 46), r1 = 0.5 * power * beat * s, r0 = 0.22 * power * s;
          g.globalAlpha = 1; g.drawImage(sprite(b), at[0] * s - r1, at[1] * s - r1, r1 * 2, r1 * 2); g.drawImage(sprite(a), at[0] * s - r0, at[1] * s - r0, r0 * 2, r0 * 2);
        },
        done: () => this.burst(to, name, power) });
    },
    beam(from, to, name) {                       // a ray: gathered, shot out to its target, held there crackling, then let go (ray of frost, eldritch blast)
      const [a, b, c] = THEMES[name] || THEMES.arcane, dx = to[0] - from[0], dy = to[1] - from[1], far = Math.hypot(dx, dy) || 1, nx = -dy / far, ny = dx / far;
      const lead = 0.96, d = 1.05, out = 0.2, hold = 0.66;          // seconds before it leaves; then shares of d: reaching the target, held, fading
      let hit = false;
      this.charge(from, name, lead, 1);
      this.add({ wait: lead, d,
        tick: k => {
          const reach = Math.min(1, k / out);
          if (reach >= 1 && !hit) { hit = true; this.burst(to, name, 1.15); }
          if (k < hold) for (let i = 0; i < 3; i++) { const q = Math.random() * reach; this.emit({ x: from[0] + dx * q + rnd(-0.1, 0.1), y: from[1] + dy * q + rnd(-0.1, 0.1), vx: nx * rnd(-0.9, 0.9), vy: ny * rnd(-0.9, 0.9), max: 0.4, size: rnd(0.1, 0.2), grow: -0.3, c0: b, c1: c }); }
          if (hit && k < hold && Math.random() < 0.7) this.emit({ type: "spark", x: to[0], y: to[1], vx: rnd(-4, 4), vy: rnd(-4, 4), max: 0.3, size: 0.05, drag: 3, c0: a, c1: b });
        },
        draw: (g, k, s) => {
          const reach = Math.min(1, k / out), fade = k < hold ? 1 : (1 - k) / (1 - hold), tip = [from[0] + dx * reach, from[1] + dy * reach], wob = 1 + Math.sin(k * 70) * 0.14;
          g.lineCap = "round"; g.lineJoin = "round";
          for (const [col, w, al] of [[c, 0.46, 0.38], [b, 0.21, 0.85], [a, 0.075, 1]]) { g.globalAlpha = al * fade; g.strokeStyle = col; g.lineWidth = Math.max(1, w * wob * fade * s); g.beginPath(); g.moveTo(from[0] * s, from[1] * s); g.lineTo(tip[0] * s, tip[1] * s); g.stroke(); }
          for (const turn of [0, Math.PI]) {      // two threads winding round the ray, running towards the target
            g.globalAlpha = 0.75 * fade; g.strokeStyle = b; g.lineWidth = Math.max(1, 0.035 * s); g.beginPath();
            const n = Math.max(8, Math.round(far * reach * 7));
            for (let i = 0; i <= n; i++) { const q = i / n * reach, off = Math.sin(q * far * 3.4 - k * 24 + turn) * 0.15 * Math.sin(Math.PI * Math.min(1, q / reach || 0)); g[i ? "lineTo" : "moveTo"]((from[0] + dx * q + nx * off) * s, (from[1] + dy * q + ny * off) * s); }
            g.stroke();
          }
          const r = (reach < 1 ? 0.42 : 0.3 + 0.08 * Math.sin(k * 50)) * s; g.globalAlpha = fade; g.drawImage(sprite(a), tip[0] * s - r, tip[1] * s - r, r * 2, r * 2);
          const r0 = 0.34 * s; g.globalAlpha = fade * 0.9; g.drawImage(sprite(b), from[0] * s - r0, from[1] * s - r0, r0 * 2, r0 * 2);
        } });
    },
    bolt(from, to, name = "lightning", d = 1.25) {      // lightning: a forked, broken path that jumps about and strikes again and again before it dies
      const [a, b] = THEMES[name] || THEMES.lightning, dx = to[0] - from[0], dy = to[1] - from[1], far = Math.hypot(dx, dy) || 1;
      const path = (p, q, rough, depth) => {          // broken in the middle, again and again: the way lightning finds its road
        if (!depth) return [p, q];
        const m = [(p[0] + q[0]) / 2 + rnd(-rough, rough), (p[1] + q[1]) / 2 + rnd(-rough, rough)];
        return [...path(p, m, rough * 0.55, depth - 1).slice(0, -1), ...path(m, q, rough * 0.55, depth - 1)];
      };
      let main = [], forks = [], until = -1;
      const jag = () => {
        main = path(from, to, Math.min(0.9, far * 0.16), 5);
        forks = [0, 1, 2, 3].map(() => { const i = Math.floor(rnd(4, main.length - 6)), p = main[Math.max(0, i)], an = Math.atan2(dy, dx) + rnd(-0.9, 0.9), len = rnd(0.6, 1.6) * Math.min(1.4, far / 5); return path(p, [p[0] + Math.cos(an) * len, p[1] + Math.sin(an) * len], len * 0.2, 3); });
      };
      const line = (g, pts, s) => { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0] * s, p[1] * s) : g.moveTo(p[0] * s, p[1] * s)); g.stroke(); };
      const strikes = d > 0.6 ? [0, 0.3, 0.55] : [0], lead = d > 0.6 ? 0.8 : 0;          // when it strikes: each strike is bright, then dims; a cast one gathers first
      if (lead) { this.charge(from, name, lead, 1); this.add({ d: lead, tick: () => { if (Math.random() < 0.5) { const an = rnd(0, 6.28); this.emit({ type: "spark", x: from[0], y: from[1], vx: Math.cos(an) * 3, vy: Math.sin(an) * 3, max: 0.2, size: 0.04, drag: 3, c0: a, c1: b }); } } }); }
      this.add({ wait: lead, d, tick: k => { if (k > until) { jag(); until = k + 0.075 / d; if (Math.random() < 0.7) this.emit({ type: "spark", x: to[0], y: to[1], vx: rnd(-5, 5), vy: rnd(-5, 5), max: 0.3, size: 0.05, drag: 3, c0: a, c1: b }); } },
        draw: (g, k, s) => {
          const since = Math.min(...strikes.filter(t => k >= t).map(t => k - t)), pulse = Math.max(0.28, 1 - since * (d > 0.6 ? 5 : 1.4)), fade = (k < 0.8 ? 1 : (1 - k) / 0.2) * pulse;
          g.lineJoin = "round"; g.lineCap = "round";
          for (const [col, w, al] of [[b, 0.55, 0.16], [b, 0.26, 0.42], [a, 0.1, 0.9], ["#ffffff", 0.04, 1]]) {
            g.globalAlpha = al * fade; g.strokeStyle = col; g.lineWidth = Math.max(1, w * s); line(g, main, s);
            g.lineWidth = Math.max(1, w * 0.45 * s); g.globalAlpha = al * fade * 0.75; for (const f of forks) line(g, f, s);
          }
          const r = (0.5 + 0.5 * pulse) * s; g.globalAlpha = fade; g.drawImage(sprite(a), to[0] * s - r, to[1] * s - r, r * 2, r * 2);
        } });
      for (const t of strikes) this.add({ wait: lead + t * d, d: 0.01, done: () => { this.flash(to, a, t ? 1.1 : 1.5, 0.22); this.sparks(to, [a, b], t ? 10 : 18, 6, 0.4); this.ring(to, t ? a : b, t ? 1.0 : 0.85, 0.36, 0.07); } });
      this.add({ wait: lead, d: 1.6, plain: true, draw: (g, k, s) => { const r = 0.6 * s; g.globalAlpha = 0.4 * (1 - k); g.save(); g.translate(to[0] * s, (to[1] + 0.2) * s); g.scale(1, 0.42); g.drawImage(sprite("#050505"), -r, -r, r * 2, r * 2); g.restore(); } });
    },
    spray(from, to, name) {                      // breathed or thrown out as a cloud: it leaves the hand and billows to its target (poison spray, acid splash)
      const [a, b, c] = THEMES[name] || THEMES.poison, dx = to[0] - from[0], dy = to[1] - from[1], far = Math.hypot(dx, dy) || 1, ang = Math.atan2(dy, dx), speed = far / 0.55;
      this.charge(from, name, 0.8, 0.8);
      this.add({ wait: 0.8, d: 0.75, tick: k => {
        for (let i = 0; i < 3; i++) { const an = ang + rnd(-0.26, 0.26), v = speed * rnd(0.7, 1.1);
          this.emit({ type: "smoke", x: from[0] + rnd(-0.08, 0.08), y: from[1] + rnd(-0.08, 0.08), vx: Math.cos(an) * v, vy: Math.sin(an) * v, drag: 1.5, max: rnd(0.6, 0.9), size: rnd(0.12, 0.2), grow: 0.55, c0: c, alpha: 0.6 }); }
        for (let i = 0; i < 2; i++) { const an = ang + rnd(-0.3, 0.3), v = speed * rnd(0.8, 1.3); this.emit({ x: from[0], y: from[1], vx: Math.cos(an) * v, vy: Math.sin(an) * v, drag: 1.4, max: rnd(0.5, 0.8), size: rnd(0.06, 0.11), c0: a, c1: b }); }
        if (Math.random() < 0.5) { const an = ang + rnd(-0.3, 0.3), v = speed * rnd(0.8, 1.2); this.emit({ type: "bubble", x: from[0], y: from[1], vx: Math.cos(an) * v, vy: Math.sin(an) * v, drag: 1.5, max: rnd(0.6, 0.9), size: rnd(0.04, 0.07), c0: name === "acid" ? "#e6ff8a" : "#b7f28a" }); }
      } });
      this.add({ wait: 0.8 + 0.5, d: 0.9, tick: k => {          // the cloud hangs on its target a moment
        if (Math.random() < 0.8 * (1 - k)) this.emit({ type: "smoke", x: to[0] + rnd(-0.4, 0.4), y: to[1] + rnd(-0.4, 0.4), vx: rnd(-0.3, 0.3), vy: rnd(-0.5, -0.1), max: rnd(0.8, 1.3), size: rnd(0.28, 0.42), grow: 0.25, c0: c, alpha: 0.55 });
        if (Math.random() < 0.4) this.emit({ type: "bubble", x: to[0] + rnd(-0.35, 0.35), y: to[1] + rnd(-0.1, 0.4), vy: rnd(-0.7, -0.3), max: rnd(0.7, 1.1), size: rnd(0.04, 0.08), sway: rnd(0, 6.28), c0: name === "acid" ? "#e6ff8a" : "#b7f28a" });
      } });
      this.add({ wait: 1.3, d: 0.01, done: () => { this.ring(to, b, 0.8, 0.5, 0.06); this.flash(to, b, 1.0, 0.35); } });
    },
    pillar(to, name = "radiant", from = null) {               // sacred flame: white fire that comes down from above and burns pale on its target
      const [a, b, c] = THEMES[name] || THEMES.radiant, top = to[1] - 5;
      if (from) this.charge(from, name, 1.3, 0.9);
      this.add({ wait: 0.2, d: 1.1, draw: (g, k, s) => {          // the shaft of light that announces it
        const grad = g.createLinearGradient(0, top * s, 0, to[1] * s); grad.addColorStop(0, "#ffffff00"); grad.addColorStop(1, "#ffffff");
        g.globalAlpha = 0.5 * k; g.fillStyle = grad; const w = 0.1 + 0.25 * k; g.fillRect((to[0] - w) * s, top * s, w * 2 * s, (to[1] - top + 0.2) * s); } });
      this.add({ wait: 1.2, d: 1.25,
        tick: k => {
          const heat = k < 0.65 ? 1 : (1 - k) / 0.35;
          if (k < 0.3) for (let i = 0; i < 3; i++) this.emit({ x: to[0] + rnd(-0.22, 0.22), y: top + (to[1] - top) * rnd(0, 1) * Math.min(1, k / 0.2), vy: rnd(7, 11), max: 0.3, size: rnd(0.16, 0.3), grow: -0.3, c0: "#ffffff", c1: b, alpha: 0.9 });      // fire falling
          for (let i = 0; i < 3; i++) if (Math.random() < heat) this.emit({ x: to[0] + rnd(-0.34, 0.34), y: to[1] + rnd(-0.1, 0.4), vx: rnd(-0.25, 0.25), vy: rnd(-2.8, -1.2), max: rnd(0.35, 0.6), size: rnd(0.2, 0.36), grow: -0.35, c0: "#ffffff", c1: b, alpha: 0.75 });      // pale flames on the one it burns
          if (Math.random() < heat * 0.7) this.emit({ x: to[0] + rnd(-0.25, 0.25), y: to[1] + rnd(0, 0.3), vy: rnd(-1.7, -0.9), max: 0.35, size: rnd(0.12, 0.2), c0: "#ffffff", c1: "#fff3c4", alpha: 0.9 });
          if (Math.random() < 0.5) this.emit({ type: "spark", x: to[0] + rnd(-0.3, 0.3), y: to[1] + rnd(-0.3, 0.3), vx: rnd(-0.8, 0.8), vy: rnd(-3.4, -1.6), max: rnd(0.5, 0.9), size: 0.035, drag: 0.6, c0: "#ffffff", c1: b });
        },
        draw: (g, k, s) => {
          const fade = k < 0.12 ? k / 0.12 : k < 0.6 ? 1 : (1 - k) / 0.4, grad = g.createLinearGradient(0, top * s, 0, to[1] * s); grad.addColorStop(0, "#ffffff00"); grad.addColorStop(0.7, b + "66"); grad.addColorStop(1, "#ffffff");
          g.globalAlpha = fade * 0.75; g.fillStyle = grad; const w = 0.3 * (1 + 0.1 * Math.sin(k * 50)); g.fillRect((to[0] - w) * s, top * s, w * 2 * s, (to[1] - top + 0.25) * s);
          const r = 0.95 * s; g.globalAlpha = fade * 0.8; g.drawImage(sprite("#fff6dc"), to[0] * s - r, to[1] * s - r, r * 2, r * 2);
        } });
      this.add({ wait: 1.2, d: 0.01, done: () => { this.flash(to, "#ffffff", 1.5, 0.3); this.ring(to, b, 1.0, 0.5, 0.08); this.sparks(to, ["#ffffff", b], 16, 4.5, 0.5); } });
    },

    /* ---- blows at arm's length ---- */
    melee(kind, from, to, arm = null) {
      this.note(kind, "weapon");
      if (arm) { const wait = this.swing(arm, from, to, arm === "fist" ? 1.6 : 0.8); this.lands(wait); this.add({ wait, d: 0.01, done: () => this.blow(kind, from, to) }); }
      else this.blow(kind, from, to);
    },
    blow(kind, from, to) {
      const ang = Math.atan2(to[1] - from[1], to[0] - from[0]);
      if (kind === "punch") {          // a fist: a dry knock, stars thrown out
        this.flash(to, "#fff6dc", 1.3, 0.2); this.ring(to, "#efe8d8", 0.95, 0.34, 0.16); this.ring(to, "#e0c27a", 0.6, 0.26, 0.08); this.sparks(to, ["#ffffff", "#e0c27a"], 18, 5.5, 0.4, [ang, 1.3]);
        for (let i = 0; i < 5; i++) { const an = ang + rnd(-1.2, 1.2), v = rnd(1.5, 3); this.emit({ type: "star", x: to[0], y: to[1], vx: Math.cos(an) * v, vy: Math.sin(an) * v - 0.6, max: rnd(0.5, 0.8), size: rnd(0.07, 0.11), drag: 2.2, rot: an, vr: rnd(-6, 6), c0: "#ffe9a8" }); }
        for (let i = 0; i < 4; i++) this.emit({ type: "smoke", x: to[0], y: to[1] + 0.15, vx: rnd(-0.8, 0.8), vy: rnd(-0.5, 0.1), max: 0.6, size: 0.16, grow: 0.5, c0: "#8a7a62", alpha: 0.4 });
      } else if (kind === "bite") {          // jaws: two rows of teeth with long fangs, wide open, that snap shut on the one who is bitten
        const d = 1.0, shut = 0.42;
        this.add({ d, plain: true, draw: (g, k, s) => {
          const q = Math.min(1, k / shut), gap = 0.14 + 0.5 * (1 - q * q * q), fade = k < 0.1 ? k / 0.1 : k > 0.7 ? (1 - k) / 0.3 : 1, shake = k > shut && k < shut + 0.15 ? Math.sin(k * 160) * 0.025 : 0;
          g.save(); g.translate((to[0] + shake) * s, to[1] * s); g.scale(1.25, 1.25); g.globalAlpha = fade; g.lineJoin = "round";
          for (const up of [1, -1]) {          // upper jaw (teeth pointing down), then lower jaw
            const y0 = -up * (gap + 0.02), teeth = up > 0 ? [[-0.36, 0.11], [-0.22, 0.4], [-0.1, 0.13], [0, 0.11], [0.1, 0.13], [0.22, 0.4], [0.36, 0.11]] : [[-0.3, 0.12], [-0.17, 0.24], [-0.06, 0.1], [0.06, 0.1], [0.17, 0.24], [0.3, 0.12]];
            g.fillStyle = "#8a1a14"; g.strokeStyle = "#3d0806"; g.lineWidth = Math.max(1, 0.015 * s); g.beginPath(); g.ellipse(0, (y0 - up * 0.02) * s, 0.46 * s, 0.085 * s, 0, up > 0 ? Math.PI : 0, up > 0 ? 6.2832 : Math.PI); g.closePath(); g.fill(); g.stroke();          // the gum
            for (const [x, len] of teeth) { const w = len > 0.2 ? 0.065 : 0.05;
              g.fillStyle = "#fffaf0"; g.strokeStyle = "#8f8672"; g.lineWidth = Math.max(0.8, 0.012 * s);
              g.beginPath(); g.moveTo((x - w) * s, (y0 - up * 0.02) * s); g.quadraticCurveTo((x - w * 0.5) * s, (y0 + up * len * 0.6) * s, x * s, (y0 + up * len) * s); g.quadraticCurveTo((x + w * 0.5) * s, (y0 + up * len * 0.6) * s, (x + w) * s, (y0 - up * 0.02) * s); g.closePath(); g.fill(); g.stroke(); }
          }
          g.restore();
        } });
        this.add({ wait: d * shut, d: 0.01, done: () => { this.flash(to, "#ff6a50", 1.0, 0.2); this.ring(to, "#b3261a", 0.8, 0.3, 0.08); this.sparks(to, ["#ff6a50", "#b3261a"], 16, 4.6, 0.4);
          for (let i = 0; i < 7; i++) this.emit({ type: "drop", x: to[0] + rnd(-0.25, 0.25), y: to[1] + rnd(-0.1, 0.1), vx: rnd(-0.8, 0.8), vy: rnd(-1.6, -0.3), max: rnd(0.5, 0.8), size: rnd(0.05, 0.08), c0: "#c22a1c" }); } });
      } else if (kind === "claw") {          // three talons rake across the one who is hit and leave three deep gashes that stay a moment
        const side = Math.cos(ang) < 0 ? -1 : 1, r = Math.PI / 2 - side * 0.75, rx = Math.cos(r), ry = Math.sin(r), nx = -ry, ny = rx, d = 1.0, rake = 0.32;
        this.add({ d, plain: true, draw: (g, k, s) => {
          const q = Math.min(1, k / rake), e = q * q * (3 - 2 * q), fade = k < 0.6 ? 1 : (1 - k) / 0.4;
          g.lineJoin = "round"; g.lineCap = "round";
          for (const i of [-1, 0, 1]) {
            const half = i ? 0.5 : 0.62, ox = to[0] + nx * i * 0.22, oy = to[1] + ny * i * 0.22, x0 = ox - rx * half, y0 = oy - ry * half, x1 = x0 + rx * half * 2 * e, y1 = y0 + ry * half * 2 * e, mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
            for (const [col, w] of [["#5c0c08", 0.1], ["#c22a1c", 0.07], ["#ff9a80", 0.03]]) {          // a wound: dark lips, red flesh, a pale line down its middle
              g.globalAlpha = fade; g.fillStyle = col; g.beginPath(); g.moveTo(x0 * s, y0 * s); g.quadraticCurveTo((mx + nx * w) * s, (my + ny * w) * s, x1 * s, y1 * s); g.quadraticCurveTo((mx - nx * w) * s, (my - ny * w) * s, x0 * s, y0 * s); g.fill(); }
            if (k < rake + 0.12) {          // the talon itself, hooked, at the head of its gash
              g.globalAlpha = k < rake ? 1 : 1 - (k - rake) / 0.12; g.fillStyle = "#f6efdc"; g.strokeStyle = "#4a3a2a"; g.lineWidth = Math.max(1, 0.016 * s);
              g.beginPath(); g.moveTo(x1 * s, y1 * s); g.quadraticCurveTo((x1 - rx * 0.05 + nx * 0.1) * s, (y1 - ry * 0.05 - 0.2) * s, (x1 - rx * 0.2) * s, (y1 - ry * 0.2 - 0.36) * s);
              g.quadraticCurveTo((x1 - rx * 0.16 - nx * 0.06) * s, (y1 - ry * 0.16 - 0.16) * s, x1 * s, y1 * s); g.closePath(); g.fill(); g.stroke();
            }
          }
        } });
        this.add({ wait: d * rake * 0.6, d: 0.01, done: () => { this.flash(to, "#ff6a50", 1.0, 0.2); this.ring(to, "#b3261a", 0.8, 0.3, 0.07); this.sparks(to, ["#ff6a50", "#b3261a"], 16, 4.8, 0.4, [r, 0.7]);
          for (let i = 0; i < 8; i++) this.emit({ type: "drop", x: to[0] + rnd(-0.3, 0.3), y: to[1] + rnd(-0.2, 0.2), vx: rx * rnd(0.3, 1.6) + rnd(-0.4, 0.4), vy: ry * rnd(0.3, 1.6) - rnd(0.2, 0.9), grav: 2.5, max: rnd(0.5, 0.85), size: rnd(0.045, 0.075), c0: "#c22a1c" }); } });
      } else if (kind === "pierce") {          // a thrust: a point of light, a spurt along the line of the blow
        this.flash(to, "#ffffff", 0.8, 0.16); this.ring(to, "#cfe0ff", 0.5, 0.26, 0.06); this.sparks(to, ["#ffffff", "#ff6a50"], 14, 5.5, 0.35, [ang, 0.35]); this.sparks(to, ["#ffffff", "#cfe0ff"], 6, 3, 0.3, [ang + Math.PI, 0.8]);
        this.add({ d: 0.22, draw: (g, k, s) => { g.globalAlpha = 1 - k; g.strokeStyle = "#ffffff"; g.lineCap = "round"; g.lineWidth = Math.max(1.5, 0.07 * (1 - k) * s); g.beginPath(); g.moveTo((to[0] - Math.cos(ang) * 0.5) * s, (to[1] - Math.sin(ang) * 0.5) * s); g.lineTo((to[0] + Math.cos(ang) * (0.2 + 0.5 * k)) * s, (to[1] + Math.sin(ang) * (0.2 + 0.5 * k)) * s); g.stroke(); } });
      } else if (kind === "blunt") {
        this.flash(to, "#ffffff", 1.9, 0.16); this.flash(to, "#fff6dc", 1.5, 0.34);          // a heavy blow: a white burst, a shock that runs over the ground, cracks, stones and dust
        this.ring(to, "#ffffff", 1.25, 0.4, 0.2); this.ring(to, "#efe8d8", 0.85, 0.32, 0.14); this.add({ wait: 0.08, d: 0.01, done: () => this.ring(to, "#e0c27a", 1.7, 0.6, 0.07) });
        this.sparks(to, ["#ffffff", "#e0c27a"], 22, 6.5, 0.45, [ang, 1.3]); this.sparks(to, ["#fff6dc", "#c9a36a"], 12, 4, 0.5);
        for (let i = 0; i < 9; i++) { const an = rnd(0, 6.28), v = rnd(1.5, 3.6); this.emit({ type: "shard", x: to[0], y: to[1] + 0.1, vx: Math.cos(an) * v, vy: Math.sin(an) * v * 0.6 - 1.2, max: rnd(0.4, 0.75), size: rnd(0.05, 0.1), drag: 2.2, rot: an, vr: rnd(-12, 12), c0: "#b9ad98", c1: "#6f6656" }); }
        for (let i = 0; i < 10; i++) this.emit({ type: "smoke", x: to[0] + rnd(-0.2, 0.2), y: to[1] + 0.15, vx: rnd(-1.6, 1.6), vy: rnd(-0.6, 0.15), max: rnd(0.6, 1), size: rnd(0.16, 0.26), grow: 0.6, drag: 2, c0: "#8a7a62", alpha: 0.45 });
        const cracks = [0, 1, 2, 3, 4, 5, 6].map(i => { const an = i * 0.9 + rnd(-0.3, 0.3), len = rnd(0.45, 0.95), pts = [[0, 0]]; for (let j = 1; j <= 4; j++) pts.push([Math.cos(an) * len * j / 4 + rnd(-0.06, 0.06), Math.sin(an) * len * j / 4 + rnd(-0.06, 0.06)]); return pts; });
        this.add({ d: 1.4, plain: true, draw: (g, k, s) => { g.save(); g.translate(to[0] * s, (to[1] + 0.2) * s); g.scale(1, 0.5); g.globalAlpha = 0.6 * (1 - k * k); g.strokeStyle = "#17120c"; g.lineCap = "round"; g.lineJoin = "round";
          const grown = Math.min(1, k / 0.08); for (const c of cracks) { g.lineWidth = Math.max(1, 0.035 * s); g.beginPath(); c.forEach((q, i) => g[i ? "lineTo" : "moveTo"](q[0] * grown * s, q[1] * grown * s)); g.stroke(); } g.restore(); } });
      } else {
        const marks = kind === "claw" ? [-0.2, 0, 0.2] : kind === "bite" ? [-0.16, 0.16] : [0], color = kind === "slash" ? "#ffffff" : "#ff6a50", edge = kind === "slash" ? "#cfe0ff" : "#b3261a";
        marks.forEach((off, i) => this.add({ wait: i * 0.04, d: 0.28,
          draw: (g, k, s) => {                    // a crescent that sweeps across the one who is hit
            const sweep = 1.9, a0 = ang - Math.PI / 2 - sweep / 2 + sweep * Math.max(0, k * 1.3 - 0.3), a1 = ang - Math.PI / 2 - sweep / 2 + sweep * Math.min(1, k * 1.3);
            const flip = kind === "bite" && i ? Math.PI : 0, cx = (to[0] - Math.cos(ang) * 0.25 + Math.cos(ang + Math.PI / 2) * off) * s, cy = (to[1] - Math.sin(ang) * 0.25 + Math.sin(ang + Math.PI / 2) * off) * s;
            g.lineCap = "round";
            for (const [col, w, al] of [[edge, 0.34, 0.55], [color, 0.13, 1]]) { g.globalAlpha = al * (1 - k * k); g.strokeStyle = col; g.lineWidth = Math.max(2, w * s); g.beginPath(); g.arc(cx, cy, 0.8 * s, a0 + flip, a1 + flip); g.stroke(); }
          } }));
        this.sparks(to, [color, edge], kind === "slash" ? 12 : 14, 4.6, 0.38, [ang + Math.PI / 2, 1.1]);
        this.flash(to, color, 0.9, 0.18); this.ring(to, edge, 0.75, 0.3, 0.07);
      }
    },
    heal(at, from = null) {                      // cast, then a soft light that stays on the one who is mended, plus signs and motes rising
      if (from) { this.note("heal", "heal"); this.charge(from, "heal", 0.9, 0.9); this.add({ wait: 0.9, d: 0.01, done: () => this.heal(at) }); return; }
      const [a, b] = THEMES.heal;
      this.flash(at, b, 1.2, 0.7); this.ring([at[0], at[1] + 0.3], b, 0.65, 0.7, 0.06); this.add({ wait: 0.5, d: 0.01, done: () => this.ring([at[0], at[1] + 0.3], a, 0.8, 0.8, 0.04) });
      this.add({ d: 1.95, tick: k => {
          if (Math.random() < 0.55 * (1 - k * 0.5)) this.emit({ x: at[0] + rnd(-0.4, 0.4), y: at[1] + rnd(0, 0.45), vy: rnd(-1.4, -0.6), vx: rnd(-0.12, 0.12), max: rnd(0.7, 1.2), size: rnd(0.07, 0.15), c0: a, c1: b });
          if (Math.random() < 0.16) this.emit({ type: "plus", x: at[0] + rnd(-0.36, 0.36), y: at[1] + rnd(-0.1, 0.4), vy: rnd(-0.75, -0.45), max: rnd(0.9, 1.3), size: rnd(0.06, 0.095), sway: rnd(0, 6.28), c0: "#9df5bd" }); },
        draw: (g, k, s) => { const fade = k < 0.26 ? k / 0.26 : 1 - (k - 0.26) / 0.74, r = 0.8 * s; g.globalAlpha = fade * 0.45; g.drawImage(sprite(b), at[0] * s - r, at[1] * s - r, r * 2, r * 2); } });
      this.note("heal", "heal");
    },
    shield(at, name = "force", from = null) {    // cast, then a dome that rises around the one it guards, holds a moment with light running over it, then fades
      if (from) { this.note("shield", name); this.charge(from, name, 0.8, 0.9); this.add({ wait: 0.8, d: 0.01, done: () => this.shield(at, name) }); return; }
      const [a, b] = THEMES[name] || THEMES.force, d = 1.97;
      this.add({ d, tick: k => { if (k < 0.75 && Math.random() < 0.5) { const an = rnd(Math.PI, Math.PI * 2); this.emit({ x: at[0] + Math.cos(an) * 0.66, y: at[1] + Math.sin(an) * 0.78, vy: rnd(-0.3, -0.05), max: rnd(0.4, 0.7), size: rnd(0.05, 0.09), c0: a, c1: b }); } },
        draw: (g, k, s) => {
          const up = Math.min(1, k / 0.275), fade = k < 0.76 ? 1 : (1 - k) / 0.24, rx = 0.66 * (0.6 + 0.4 * up), ry = 0.8 * up;
          g.globalAlpha = fade * 0.3; const r = 0.95 * up * s; g.drawImage(sprite(b), at[0] * s - r, at[1] * s - r, r * 2, r * 2);
          g.lineCap = "round";
          for (let i = 0; i < 3; i++) { g.globalAlpha = fade * (0.95 - i * 0.28); g.strokeStyle = i ? b : a; g.lineWidth = Math.max(1, (0.06 - i * 0.012) * s); g.beginPath(); g.ellipse(at[0] * s, at[1] * s, (rx + i * 0.07) * s, (ry + i * 0.07) * s, 0, 0, Math.PI * 2); g.stroke(); }
          for (let i = 0; i < 3; i++) {          // ribs of the dome
            g.globalAlpha = fade * 0.4; g.strokeStyle = b; g.lineWidth = Math.max(1, 0.02 * s); g.beginPath(); g.ellipse(at[0] * s, at[1] * s, rx * (0.25 + i * 0.3) * s, ry * s, 0, 0, Math.PI * 2); g.stroke();
          }
          const sweep = ((k * 2.2) % 1) * Math.PI * 2;          // a glint running round the edge
          g.globalAlpha = fade; const gx = at[0] + Math.cos(sweep) * rx, gy = at[1] + Math.sin(sweep) * ry, gr = 0.2 * s; g.drawImage(sprite(a), gx * s - gr, gy * s - gr, gr * 2, gr * 2);
        } });
      this.flash(at, a, 1.1, 0.3); this.sparks(at, [a, b], 12, 2.5, 0.5);
      this.note("shield", name);
    },

    /* ---- a spell's whole area: every square of it, starting at the caster's side ---- */
    area(cells, name, origin, caster = null) {
      if (!cells?.length || !this.ready()) return false;
      const [a, b, c] = THEMES[name] || THEMES.arcane, mid = cells.reduce((m, q) => [m[0] + (q[0] + 0.5) / cells.length, m[1] + (q[1] + 0.5) / cells.length], [0, 0]);
      const o = origin || mid, far = q => Math.hypot(q[0] + 0.5 - o[0], q[1] + 0.5 - o[1]), reach = Math.max(...cells.map(far)) || 1;
      const lead = 1.0;          // cast by the caster, and gathered where it starts, before it spreads
      if (origin) this.charge(o, name, lead, 1.3);
      else { if (caster) this.charge(caster, name, lead, 1); this.add({ wait: lead * 0.45, d: 0.01, done: () => this.charge(o, name, lead * 0.55, 1.3) }); }
      this.add({ wait: lead, d: 0.01, done: () => this.flash(o, a, name === "fire" ? 0.9 : 1.4, 0.3) });
      if (name === "thunder") {                  // waves of sound: fronts that leave the caster one after the other and sweep the whole area
        const aim = Math.atan2(mid[1] - o[1], mid[0] - o[0]), around = Math.hypot(mid[0] - o[0], mid[1] - o[1]) < 0.6, half = around ? Math.PI : Math.min(1.5, Math.atan2(reach * 0.75, Math.max(0.5, reach * 0.6)) + 0.5);
        for (let i = 0; i < 5; i++) this.add({ wait: lead + i * 0.13, d: 0.85, draw: (g, k, s) => {
          const e = 1 - (1 - k) * (1 - k), r = (0.25 + (reach + 0.7) * e) * s; g.lineCap = "round";
          for (const [col, w, al] of [[b, 0.42, 0.28], [a, 0.16, 0.85]]) { g.globalAlpha = al * (1 - k) * (i ? 0.85 : 1); g.strokeStyle = col; g.lineWidth = Math.max(2, w * (1 - k * 0.5) * s); g.beginPath(); g.arc(o[0] * s, o[1] * s, r, aim - half, aim + half); g.stroke(); }
        } });
      }
      for (const q of cells) {
        const cx = q[0] + 0.5, cy = q[1] + 0.5, wait = lead + far(q) * (name === "thunder" ? 0.03 : 0.06), out = Math.atan2(cy - o[1], cx - o[0]);
        if (name === "fire") {
          this.add({ wait, d: 0.95, tick: k => {
            const heat = k < 0.7 ? 1 : (1 - k) / 0.3;
            for (let i = 0; i < 2; i++) if (Math.random() < heat * 0.8) this.emit({ x: cx + rnd(-0.5, 0.5), y: cy + rnd(0, 0.5), vx: Math.cos(out) * rnd(0, 1.2) + rnd(-0.3, 0.3), vy: rnd(-3, -1.3), max: rnd(0.3, 0.55), size: rnd(0.2, 0.36), grow: -0.35, c0: b, c1: c, alpha: 0.42 });
            if (Math.random() < heat * 0.5) this.emit({ x: cx + rnd(-0.45, 0.45), y: cy + rnd(0.1, 0.5), vx: rnd(-0.2, 0.2), vy: rnd(-1.2, -0.5), max: rnd(0.4, 0.7), size: rnd(0.28, 0.42), grow: -0.3, c0: c, c1: "#7a1a0c", alpha: 0.4 });
            if (Math.random() < heat * 0.3) this.emit({ x: cx + rnd(-0.4, 0.4), y: cy + rnd(0.1, 0.45), vy: rnd(-1.8, -0.9), max: 0.3, size: rnd(0.1, 0.18), grow: -0.25, c0: a, c1: b, alpha: 0.55 });
            if (Math.random() < 0.25) this.emit({ type: "spark", x: cx + rnd(-0.4, 0.4), y: cy + rnd(-0.2, 0.4), vx: rnd(-0.8, 0.8), vy: rnd(-3.2, -1.4), max: rnd(0.6, 1.1), size: 0.035, drag: 0.6, c0: a, c1: b });
            if (k > 0.45 && Math.random() < 0.3) this.emit({ type: "smoke", x: cx + rnd(-0.4, 0.4), y: cy, vx: rnd(-0.2, 0.2), vy: rnd(-1.1, -0.5), max: rnd(0.9, 1.5), size: rnd(0.3, 0.45), grow: 0.35, c0: "#241e1a", alpha: 0.4 });
          } });
        } else if (name === "cold") {
          this.add({ wait, d: 0.5, tick: k => {
            if (Math.random() < 0.8 * (1 - k)) this.emit({ type: "shard", x: cx + rnd(-0.4, 0.4), y: cy + rnd(-0.4, 0.4), vx: Math.cos(out) * rnd(1, 3.5), vy: Math.sin(out) * rnd(1, 3.5), max: rnd(0.35, 0.7), size: rnd(0.08, 0.17), drag: 3, rot: out + Math.PI / 2, vr: rnd(-6, 6), c0: a, c1: b });
            if (Math.random() < 0.9) this.emit({ x: cx + rnd(-0.5, 0.5), y: cy + rnd(-0.5, 0.5), vx: rnd(-0.3, 0.3), vy: rnd(-0.3, 0.1), max: rnd(0.6, 1.1), size: rnd(0.3, 0.5), grow: 0.2, c0: b, c1: c, alpha: 0.4 });
          }, done: () => { for (let i = 0; i < 3; i++) this.emit({ x: cx + rnd(-0.45, 0.45), y: cy + rnd(-0.45, 0.45), vy: rnd(0.05, 0.3), max: rnd(0.8, 1.6), size: rnd(0.04, 0.08), c0: a, c1: b }); } });
        } else if (name === "thunder") {
          this.add({ wait: lead + (wait - lead) * 3, d: 0.25, done: () => { for (let i = 0; i < 3; i++) this.emit({ type: "smoke", x: cx + rnd(-0.4, 0.4), y: cy + rnd(-0.3, 0.4), vx: Math.cos(out) * rnd(0.6, 1.8), vy: Math.sin(out) * rnd(0.6, 1.8) - 0.3, max: rnd(0.6, 1), size: rnd(0.18, 0.3), grow: 0.5, c0: "#9aa7b2", alpha: 0.4 });
            this.ring([cx, cy], b, 0.42, 0.45, 0.04); } });          // dust lifted where each front passes, and a small ring: no strokes
        } else if (name === "lightning") {
          if (Math.random() < 0.45 || cells.length < 5) this.add({ wait: lead + rnd(0, 1.5), d: 0.02, done: () => this.bolt([cx + rnd(-1.2, 1.2), cy - rnd(4.5, 6)], [cx, cy], "lightning", 0.5) });
          this.add({ wait, d: 1.9, tick: () => { if (Math.random() < 0.4) this.emit({ type: "spark", x: cx + rnd(-0.5, 0.5), y: cy + rnd(-0.5, 0.5), vx: rnd(-2.5, 2.5), vy: rnd(-2.5, 2.5), max: 0.22, size: 0.04, c0: a, c1: b }); } });
        } else if (name === "poison" || name === "acid") {
          this.add({ wait, d: 1.1, tick: k => {
            if (Math.random() < 0.6 * (1 - k * 0.6)) this.emit({ type: "smoke", x: cx + rnd(-0.5, 0.5), y: cy + rnd(-0.4, 0.5), vx: rnd(-0.35, 0.35), vy: rnd(-0.35, 0.1), max: rnd(0.9, 1.6), size: rnd(0.3, 0.5), grow: 0.25, c0: c, alpha: 0.5 });
            if (Math.random() < 0.35) this.emit({ x: cx + rnd(-0.45, 0.45), y: cy + rnd(0, 0.45), vy: rnd(-1, -0.4), max: rnd(0.4, 0.8), size: rnd(0.05, 0.1), c0: a, c1: b });
            if (name === "acid" && Math.random() < 0.25) this.emit({ type: "spark", x: cx + rnd(-0.4, 0.4), y: cy - 0.3, vx: rnd(-0.6, 0.6), vy: rnd(1, 2.4), max: 0.3, size: 0.05, c0: a, c1: b });
          } });
        } else if (name === "radiant" || name === "heal") {
          this.add({ wait, d: 1.7, tick: () => { if (Math.random() < 0.5) this.emit({ x: cx + rnd(-0.45, 0.45), y: cy + rnd(-0.2, 0.45), vy: rnd(-1.8, -0.7), max: rnd(0.5, 0.9), size: rnd(0.05, 0.11), c0: a, c1: b }); },
            draw: (g, k, s) => { const fade = k < 0.2 ? k / 0.2 : 1 - (k - 0.2) / 0.8, sway = Math.sin(k * 9 + cx * 1.7 + cy) * 0.08, sp = sprite(b);          // soft light, no edges: a pool on the ground and a shaft falling into it, each melting into its neighbours
              g.globalAlpha = fade * 0.3; g.drawImage(sp, (cx - 1.05) * s, (cy - 0.55) * s, 2.1 * s, 1.3 * s);
              g.globalAlpha = fade * 0.2; g.drawImage(sp, (cx - 0.55 + sway) * s, (cy - 3.4) * s, 1.1 * s, 4.2 * s); } });
        } else if (name === "blades") {          // a whirl of daggers in every square: they spin round its middle, flash as they turn, strike sparks off each other
          const spin = rnd(0, 6.28), turn = Math.random() < 0.5 ? -1 : 1, rings = [[6, 0.5, 1, 1], [4, 0.24, -1.4, 0.8]];          // two rings turning opposite ways: [daggers, radius, speed, size]
          this.add({ wait, d: 2.6, tick: k => {
              if (Math.random() < 0.35 * (1 - k * 0.5)) this.emit({ type: "spark", x: cx + rnd(-0.35, 0.35), y: cy + rnd(-0.35, 0.35), vx: rnd(-2.2, 2.2), vy: rnd(-2.2, 2.2), max: rnd(0.15, 0.3), size: 0.035, drag: 2, c0: a, c1: b }); },
            draw: (g, k, s) => {
              const grow = Math.min(1, k / 0.18), fade = k < 0.8 ? 1 : (1 - k) / 0.2;
              g.globalAlpha = fade * 0.22; const halo = 0.95 * s; g.drawImage(sprite(c), cx * s - halo, cy * s - halo, halo * 2, halo * 2);
              for (const [n, radius, speed, size] of rings) for (let i = 0; i < n; i++) {
                const dir = turn * Math.sign(speed), an = spin + turn * speed * k * 14 + i * 6.2832 / n, r = Math.max(0.02, radius * grow + Math.sin(k * 23 + i * 1.7) * 0.05);
                const x = cx + Math.cos(an) * r, y = cy + Math.sin(an) * r * 0.85;
                g.save(); g.globalAlpha = fade * 0.35; g.translate(cx * s, cy * s); g.strokeStyle = b; g.lineWidth = Math.max(1, 0.06 * size * s); g.lineCap = "round";          // the blur of its path
                g.beginPath(); g.ellipse(0, 0, r * s, r * 0.85 * s, 0, an - dir * 1.0, an, dir < 0); g.stroke(); g.restore();
                g.save(); g.globalAlpha = fade; g.translate(x * s, y * s); g.rotate(an + dir * Math.PI / 2 + Math.sin(k * 31 + i) * 0.35); g.scale(size, size); g.translate(-0.17 * s, 0); this.arm(g, s, "dagger"); g.restore();
                if (Math.sin(k * 40 + i * 2.3) > 0.9) { g.globalAlpha = fade; const gl = 0.22 * s; g.drawImage(sprite(a), x * s - gl, y * s - gl, gl * 2, gl * 2); }          // a glint as the blade turns to the light
              }
            } });
        } else if (name === "necrotic") {
          this.add({ wait: lead + (reach - far(q)) * 0.05, d: 1.9, tick: k => {
            if (Math.random() < 0.7 * (1 - k)) this.emit({ x: cx + rnd(-0.5, 0.5), y: cy + rnd(-0.5, 0.5), vx: (mid[0] - cx) * rnd(0.6, 1.6), vy: (mid[1] - cy) * rnd(0.6, 1.6) - 0.3, max: rnd(0.5, 0.9), size: rnd(0.18, 0.34), grow: -0.2, c0: b, c1: c, alpha: 0.8 });
            if (Math.random() < 0.35) this.emit({ type: "smoke", x: cx + rnd(-0.4, 0.4), y: cy + rnd(-0.3, 0.4), vx: rnd(-0.2, 0.2), vy: rnd(-0.6, -0.2), max: rnd(0.8, 1.3), size: rnd(0.25, 0.4), grow: 0.2, c0: "#1a1028", alpha: 0.5 });
          } });
        } else {
          this.add({ wait, d: 0.7, tick: k => { if (Math.random() < 0.7 * (1 - k)) this.emit({ x: cx + rnd(-0.5, 0.5), y: cy + rnd(-0.3, 0.5), vx: rnd(-0.4, 0.4), vy: rnd(-1.6, -0.4), max: rnd(0.4, 0.8), size: rnd(0.12, 0.28), grow: -0.2, c0: b, c1: c });
              if (Math.random() < 0.2) this.emit({ type: "spark", x: cx + rnd(-0.4, 0.4), y: cy + rnd(-0.4, 0.4), vx: rnd(-2, 2), vy: rnd(-2, 2), max: 0.3, size: 0.04, drag: 2, c0: a, c1: b }); },
            done: () => this.ring([cx, cy], b, 0.5, 0.3, 0.04) });
        }
      }
      this.note("area", name);
      return true;
    },

    /* ---- from the words of a roll or of a spell, between two places on the map ---- */
    play(text, from, to) {
      if (!to || !this.ready()) return null;
      const lift = document.body.classList.contains("figs") ? 0.4 : 0;          // a figurine stands on its square: what is thrown leaves its hands and strikes the body, not the base
      to = [to[0], to[1] - lift]; if (from) from = [from[0], from[1] - lift];
      const t = plain(text), name = this.theme(t), far = from ? Math.hypot(to[0] - from[0], to[1] - from[1]) : 0;
      const spell = /je lance| lance |\bsort\b|rayon|decharge|trait de|projectile|flamme sacree|eclair|malefice|contact glacial|moquerie|poigne|aspersion|bouffee|chatiment/.test(t);
      if (name === "heal") { this.heal(to, from || to); return "heal"; }
      if (/bouclier(?! de la foi)|armure de mage|sanctuaire|protection/.test(t) && spell) { this.shield(to, "force", from || to); return "shield"; }
      if (!from || far < 0.01) { if (spell) { this.charge(to, name, 0.8, 0.9); this.add({ wait: 0.8, d: 0.01, done: () => this.burst(to, name) }); this.note("burst", name); return "bolt"; } return null; }
      if (/arbalete|carreau/.test(t)) { this.arrow(from, to, "bolt"); return "arrow"; }
      if (/\barc\b|fleche|fronde|flechette|sarbacane/.test(t)) { this.arrow(from, to, "arrow"); return "arrow"; }
      if (/javeline|javelot|trident/.test(t) && far > 1.6) { this.arrow(from, to, "javelin"); return "arrow"; }
      if (/dague|hachette|marteau leger|dard/.test(t) && far > 1.6 && !spell) { this.arrow(from, to, "blade", /hachette/.test(t) ? "axe" : /marteau/.test(t) ? "hammer" : "dagger"); return "arrow"; }
      if (spell) {
        if (name === "lightning") { this.bolt(from, to); this.note("lightning", name); return "lightning"; }
        if (/rayon|decharge occulte|contact glacial|fletrissement/.test(t)) { this.beam(from, to, name); this.note("beam", name); return "bolt"; }
        if (/projectile magique/.test(t)) { [-0.7, 0, 0.7].forEach((bend, i) => this.orb(from, to, name, { bend, power: 0.7, delay: 0.8 + i * 0.13, pace: 60, lead: 0 })); this.charge(from, name, 0.8, 0.8); this.note("darts", name); return "bolt"; }
        if (/flamme sacree/.test(t)) { this.pillar(to, name, from); this.note("column", name); return "bolt"; }
        if (/bouffee de poison|aspersion|souffle/.test(t)) { this.spray(from, to, name); this.note("spray", name); return "bolt"; }
        if (far <= 1.6 && /poigne|contact|chatiment|toucher/.test(t)) { this.charge(from, name, 0.8, 0.8); this.add({ wait: 0.8, d: 0.01, done: () => this.burst(to, name, 1.1) }); this.note("touch", name); return "bolt"; }
        this.orb(from, to, name); this.note("orb", name); return "bolt";
      }
      if (far <= 2.2) {                           // a blow at arm's length
        const kind = /morsure|croc/.test(t) ? "bite" : /griffe|serre|queue|tentacule/.test(t) ? "claw" : /masse|marteau|gourdin|baton|fleau|massue|morgenstern|mains nues|poing|coup de|ecrase/.test(t) ? "blunt" : "slash";
        const arm = /mains nues|poing|coup de pied/.test(t) ? "fist" : /morsure|croc|griffe|serre|queue|tentacule/.test(t) ? null : /dague|poignard|couteau/.test(t) ? "dagger" : /hache|hallebarde|coutille/.test(t) ? "axe" : /marteau|maillet/.test(t) ? "hammer" : /masse|morgenstern|fleau|gourdin|massue/.test(t) ? "mace" : /baton/.test(t) ? "staff" : /\blance\b|pique|trident|javeline|javelot/.test(t) ? "spear" : /epee|cimeterre|rapiere|sabre|glaive|lame/.test(t) ? "sword" : null;
        this.melee(arm === "fist" ? "punch" : arm === "dagger" || arm === "spear" ? "pierce" : kind, from, to, arm);
        if (/feu|froid|foudre|radiant|necrotique|acide|poison|sacre|chatiment/.test(t)) this.burst(to, name, 0.7);
        return kind;
      }
      return null;
    },
  };
  window.fx = fx;
})();
