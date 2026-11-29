/* A player's dice, thrown by hand over the map. The dice wait in the middle of the map; the player grabs them, drags and lets go
   (a plain tap throws them too), they roll and bounce inside the map, stop, tip onto the face that looks at the sky, then fly to
   the pile of results. They are real dice: every face has its number, and the number thrown is the one that ends on top, decided
   by the hand and the bounces. A die can never stay on an edge or lean on a wall: when it stops it always tips onto its nearest
   face. The other screens replay the same throw from its starting point, its speed and its seed, and are given the numbers.
   Units: the map is 1 wide and H high, x to the right, y down. */
let THREE;

const KEY = "dnd-dice3d", H = 2 / 3, R = 0.03, STEP = 1 / 120;          // R: half the size of a die, in map widths
const off = () => {              // a choice of this screen; automated browsers keep the plain dice unless the address asks for these
  if (navigator.webdriver && !new URLSearchParams(location.search).has("dice3d")) return true;
  try { return localStorage.getItem(KEY) === "0"; } catch { return false; }
};
const still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const rng = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

/* The sound of dice rolling, on every screen that has sound, each time anybody throws: even when this screen does not show that throw
   (its own dice are waiting for a hand, other dice are still rolling). Played through one audio context woken by the first touch of
   the page and the sound decoded once: phones refuse a new sound element started without a touch, so the rattle went missing there. */
const rattle = {
  ctx: null, buf: null, loading: null,
  wake() {
    try {
      this.ctx ||= new (window.AudioContext || window.webkitAudioContext)();
      if (this.ctx.state === "suspended") this.ctx.resume().catch(() => {});
      this.loading ||= fetch("/audio/sfx/des.mp3").then(r => r.arrayBuffer()).then(b => new Promise((ok, ko) => this.ctx.decodeAudioData(b, ok, ko)))
        .then(b => { this.buf = b; }).catch(() => { this.loading = null; });
    } catch { /* no audio context: the plain sound element is used */ }
  },
  play() {
    if (typeof audio === "undefined" || audio.silent) return;
    if (this.ctx && this.buf && this.ctx.state === "running") {
      const src = this.ctx.createBufferSource(), gain = this.ctx.createGain();
      gain.gain.value = audio.vol?.sfx ?? 1; src.buffer = this.buf; src.connect(gain).connect(this.ctx.destination); src.start();
      return;
    }
    audio.cue("sfx", "des");
  },
};
addEventListener("pointerdown", () => rattle.wake(), { passive: true });
addEventListener("keydown", () => rattle.wake(), { passive: true });

const dice3d = {
  ready: false, loading: null, busy: false, kinds: {}, last: {},

  can() { return !this.busy && this.able(); },
  able() { return !off() && !still() && this.ready && !document.body.classList.contains("projector") && !!document.querySelector("#board:not([hidden])") && document.querySelector("#board").clientWidth > 200; },
  warm() {
    if (this.loading || off() || still()) return this.loading;
    return this.loading = import("three").then(m => { THREE = m; this.build(); this.ready = true; }).catch(() => { this.loading = null; });
  },

  build() {
    const canvas = this.canvas = document.createElement("canvas");
    canvas.id = "dice3d"; canvas.hidden = true;
    this.hint = Object.assign(document.createElement("div"), { id: "dice-hint", hidden: true });
    document.body.append(canvas, this.hint);          // over everything on the screen (talk bar, history, menus), laid exactly over the map: see place()
    this.renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
    this.scene = new THREE.Scene();
    this.camera = new THREE.OrthographicCamera(0, 1, 0, -H, -10, 10);
    this.camera.position.z = 5;
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0x30424a, 1.5));
    const sun = new THREE.DirectionalLight(0xfff0d0, 2.6); sun.position.set(-0.6, 0.9, 1.6); this.scene.add(sun);
    const rim = new THREE.DirectionalLight(0x9fd8ff, 0.9); rim.position.set(0.8, -0.6, 0.7); this.scene.add(rim);
    const blob = document.createElement("canvas"); blob.width = blob.height = 64;
    const g = blob.getContext("2d"), grad = g.createRadialGradient(32, 32, 2, 32, 32, 31);
    grad.addColorStop(0, "rgba(0,0,0,.6)"); grad.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = grad; g.fillRect(0, 0, 64, 64);
    this.shadowMap = new THREE.CanvasTexture(blob);
    this.v = new THREE.Vector3(); this.turn = new THREE.Quaternion();
  },

  /* ---- shapes ---- */
  shape(d) {
    if (d === 4) return new THREE.TetrahedronGeometry(1.15);
    if (d === 6) return new THREE.BoxGeometry(1.25, 1.25, 1.25).toNonIndexed();
    if (d === 8) return new THREE.OctahedronGeometry(1.1);
    if (d === 12) return new THREE.DodecahedronGeometry(1.05);
    if (d === 20) return new THREE.IcosahedronGeometry(1.1);
    // d10 and d100: ten kites around an axis
    const a = 1.1, rad = 1.02, h = a * (1 - Math.cos(Math.PI / 5)) / (1 + Math.cos(Math.PI / 5)), ring = [], pts = [];
    for (let i = 0; i < 10; i++) ring.push([rad * Math.cos(i * Math.PI / 5), rad * Math.sin(i * Math.PI / 5), i % 2 ? -h : h]);
    const top = [0, 0, a], bottom = [0, 0, -a], tri = (p, q, r) => pts.push(...p, ...q, ...r);
    for (let i = 0; i < 5; i++) {
      const r0 = ring[2 * i], r1 = ring[(2 * i + 1) % 10], r2 = ring[(2 * i + 2) % 10], r3 = ring[(2 * i + 3) % 10];
      tri(top, r0, r1); tri(top, r1, r2); tri(bottom, r2, r1); tri(bottom, r3, r2);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    geo.computeVertexNormals();
    return geo;
  },
  faces(geo) {          // flat faces of a solid: normal, centre, a direction that is "up" for its number, room for it
    const p = geo.attributes.position, out = [], v = i => new THREE.Vector3().fromBufferAttribute(p, i);
    for (let i = 0; i < p.count; i += 3) {
      const a = v(i), b = v(i + 1), c = v(i + 2), n = b.clone().sub(a).cross(c.clone().sub(a)).normalize();
      let f = out.find(x => x.n.dot(n) > 0.999);
      if (!f) out.push(f = { n, pts: [] });
      for (const q of [a, b, c]) if (!f.pts.some(o => o.distanceTo(q) < 1e-4)) f.pts.push(q);
    }
    for (const f of out) {
      f.c = f.pts.reduce((s, q) => s.add(q), new THREE.Vector3()).divideScalar(f.pts.length);
      const far = f.pts.reduce((best, q) => q.distanceTo(f.c) > best.distanceTo(f.c) ? q : best, f.pts[0]);
      f.up = far.clone().sub(f.c).normalize();
      f.room = far.distanceTo(f.c) * (f.pts.length === 3 ? 0.56 : f.pts.length === 5 ? 0.78 : 0.62);
    }
    return out;
  },
  label(text, colour) {
    const c = document.createElement("canvas"); c.width = c.height = 96;
    const g = c.getContext("2d");
    g.font = `800 ${text.length > 2 ? 40 : text.length > 1 ? 52 : 64}px "Sofia Sans Condensed", "Arial Narrow", sans-serif`;
    g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = colour;
    g.fillText(text, 48, 52);
    if (text === "6" || text === "9") g.fillRect(34, 84, 28, 5);
    const t = new THREE.CanvasTexture(c); t.anisotropy = 4;
    return t;
  },
  kind(d) {             // geometry, faces and materials of one sort of die, made once
    if (this.kinds[d]) return this.kinds[d];
    const geo = this.shape(d), faces = this.faces(geo);
    const body = new THREE.MeshStandardMaterial({ color: 0x1f6a57, roughness: 0.32, metalness: 0.15, flatShading: true, transparent: true });
    const edges = new THREE.LineBasicMaterial({ color: 0xbff3de, transparent: true, opacity: 0.55 });
    return this.kinds[d] = { geo, faces, nums: this.layout(faces), body, edges, lines: new THREE.EdgesGeometry(geo, 12), plane: new THREE.PlaneGeometry(2, 2) };
  },
  layout(faces) {       // the numbers of a real die: two opposite faces add up to one more than the number of faces
    const n = faces.length, out = new Array(n).fill(0);
    let low = 1;
    for (let i = 0; i < n; i++) {
      if (out[i]) continue;
      const j = faces.findIndex((f, k) => k !== i && !out[k] && f.n.dot(faces[i].n) < -0.999);
      if (j < 0) { out[i] = low++; continue; }          // the d4 has no opposite faces
      const flip = low % 2 === 0;                          // small and large numbers mixed all around
      out[flip ? j : i] = low; out[flip ? i : j] = n + 1 - low; low++;
    }
    return out;
  },
  die(d) {              // one real die: each face has its own number. A d100 is thrown as two ten-sided dice, d = 100 being the one of the tens
    const sides = [4, 6, 8, 12, 20].includes(d) ? d : 10, k = this.kind(sides), group = new THREE.Group(), mats = [];
    const body = k.body.clone(), edge = k.edges.clone();
    if (d === 100) body.color.set(0x7a4a1c);
    group.add(new THREE.Mesh(k.geo, body), new THREE.LineSegments(k.lines, edge));
    mats.push(body, edge);
    k.faces.forEach((f, i) => {
      const n = k.nums[i], text = d === 100 ? (n % 10 ? n % 10 + "0" : "00") : String(n);
      const m = new THREE.MeshBasicMaterial({ map: this.label(text, "#efe8d8"), transparent: true, depthWrite: false });
      const tag = new THREE.Mesh(k.plane, m), right = f.up.clone().cross(f.n).normalize();
      tag.matrixAutoUpdate = false;
      tag.matrix.makeBasis(right.multiplyScalar(f.room), f.up.clone().multiplyScalar(f.room), f.n).setPosition(f.c.clone().addScaledVector(f.n, 0.012));
      group.add(tag); mats.push(m);
    });
    const shadow = new THREE.Mesh(k.plane, new THREE.MeshBasicMaterial({ map: this.shadowMap, transparent: true, depthWrite: false }));
    return { group, mats, shadow, faces: k.faces, nums: k.nums, d, q: group.quaternion };
  },
  anyway(rand = Math.random) {          // an orientation taken evenly among all of them
    const u = rand(), a = rand() * Math.PI * 2, b = rand() * Math.PI * 2;
    return new THREE.Quaternion(Math.sqrt(1 - u) * Math.sin(a), Math.sqrt(1 - u) * Math.cos(a), Math.sqrt(u) * Math.sin(b), Math.sqrt(u) * Math.cos(b));
  },
  top(die) {            // the face that looks at the sky
    let best = 0, high = -2;
    die.faces.forEach((f, i) => { const z = this.v.copy(f.n).applyQuaternion(die.q).z; if (z > high) { high = z; best = i; } });
    return best;
  },
  /* What the dice asked for become on the table (at most ten solids), and what they say once read. */
  solids(dice) {
    const out = [];
    for (const [i, x] of dice.entries()) {
      const d = [4, 6, 8, 10, 12, 20, 100].includes(+x.d) ? +x.d : 0;
      if (!d || out.length + (d === 100 ? 2 : 1) > 10) continue;
      out.push({ d, of: i });
      if (d === 100) out.push({ d: 10, of: i });
    }
    return out;
  },
  read(dice, solids, shown) {          // the value of each die asked for; one that had no room on the table is drawn the plain way
    return dice.map((x, i) => {
      const mine = solids.map((s, k) => [s, shown[k]]).filter(([s]) => s.of === i);
      if (!mine.length) return 1 + Math.floor(Math.random() * x.d);
      if (mine.length === 2) return (mine[0][1] % 10) * 10 + mine[1][1] % 10 || 100;
      return mine[0][1];
    });
  },

  /* ---- one throw ---- */
  place() {          // the dice are drawn above the whole screen, but in the map's own frame: the canvas follows the map wherever it is
    const r = document.querySelector("#board").getBoundingClientRect(), cv = this.canvas.style, hint = this.hint.style;
    if (cv.left !== r.left + "px" || cv.top !== r.top + "px" || cv.width !== r.width + "px" || cv.height !== r.height + "px")
      Object.assign(cv, { left: r.left + "px", top: r.top + "px", width: r.width + "px", height: r.height + "px" });
    Object.assign(hint, { left: r.left + r.width / 2 + "px", top: r.top + r.height * 0.62 + "px" });
  },
  fit() {
    this.place();
    const b = document.querySelector("#board"), w = b.clientWidth, h = b.clientHeight;
    this.renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    this.renderer.setSize(w, h, false);
  },
  stage(solids) {
    this.fit();
    this.set = solids.slice(0, 10).map((x, i, all) => {
      const die = this.die(x.d), n = all.length, col = i % 5, row = Math.floor(i / 5), inRow = Math.min(5, n - row * 5);
      die.home = [(col - (inRow - 1) / 2) * R * 2.7, (row - (Math.ceil(n / 5) - 1) / 2) * R * 2.7];
      die.pos = [0.5 + die.home[0], H / 2 + die.home[1]]; die.vel = [0, 0]; die.z = 0.5; die.vz = 0; die.scale = 1; die.alpha = 1;
      die.q.copy(this.anyway());
      this.scene.add(die.shadow, die.group);
      return die;
    });
    this.canvas.hidden = false;
  },
  clear() {
    for (const die of this.set || []) {
      this.scene.remove(die.group, die.shadow);
      for (const m of die.mats) { m.map?.dispose(); m.dispose(); }
      die.shadow.material.dispose();
    }
    this.set = null;
    this.renderer.setAnimationLoop(null);
    this.renderer.render(this.scene, this.camera);
    this.canvas.hidden = true; this.canvas.classList.remove("grab"); this.hint.hidden = true;
    this.busy = false;
  },
  draw() {
    this.place();
    for (const die of this.set) {
      const lift = 1 + die.z * 0.55, s = R * die.scale * lift;
      die.group.position.set(die.pos[0], -die.pos[1], 1);
      die.group.scale.setScalar(s);
      die.shadow.position.set(die.pos[0] + R * (0.25 + die.z * 0.9), -die.pos[1] - R * (0.3 + die.z * 0.9), 0);
      die.shadow.scale.setScalar(R * die.scale * (1.5 + die.z * 0.5));
      die.shadow.material.opacity = die.alpha * (0.85 - Math.min(0.5, die.z * 0.5));
      for (const m of die.mats) m.opacity = die.alpha * (m.isLineBasicMaterial ? 0.55 : 1);
    }
    this.renderer.render(this.scene, this.camera);
  },
  spin(die, wx, wy, wz, dt) {
    const w = Math.hypot(wx, wy, wz);
    if (w < 1e-6) return;
    die.q.premultiply(this.turn.setFromAxisAngle(this.v.set(wx / w, wy / w, wz / w), w * dt));
  },

  /* The throw itself, the same sums whether it is drawn or only played ahead: where each die goes, how it turns, when it stops.
     A die's path does not depend on the way it is turned, and the way it is turned at the start is taken evenly among all of them:
     so every face has the same chance to end on top, whatever the hand does. */
  launch(set, from, vel, rand) {
    set.forEach(die => {
      const a = rand() * Math.PI * 2, spread = 0.12 + rand() * 0.3;
      die.pos = [Math.max(R, Math.min(1 - R, from[0] + die.home[0])), Math.max(R, Math.min(H - R, from[1] + die.home[1]))];
      die.vel = [vel[0] * (0.82 + rand() * 0.36) + Math.cos(a) * spread, vel[1] * (0.82 + rand() * 0.36) + Math.sin(a) * spread];
      die.vz = 1.2 + rand() * 0.8; die.twist = (rand() - 0.5) * 9; die.stopped = false; die.settle = -1; die.z = 0.5;
    });
  },
  advance(set, clock) {
    for (const die of set) {
      if (die.stopped) continue;
      const drag = Math.exp(-1.55 * STEP);
      die.vel[0] *= drag; die.vel[1] *= drag;
      die.pos[0] += die.vel[0] * STEP; die.pos[1] += die.vel[1] * STEP;
      if (die.pos[0] < R) { die.pos[0] = R; die.vel[0] = Math.abs(die.vel[0]) * 0.62; die.twist *= -0.7; }
      if (die.pos[0] > 1 - R) { die.pos[0] = 1 - R; die.vel[0] = -Math.abs(die.vel[0]) * 0.62; die.twist *= -0.7; }
      if (die.pos[1] < R) { die.pos[1] = R; die.vel[1] = Math.abs(die.vel[1]) * 0.62; die.twist *= -0.7; }
      if (die.pos[1] > H - R) { die.pos[1] = H - R; die.vel[1] = -Math.abs(die.vel[1]) * 0.62; die.twist *= -0.7; }
      die.vz -= 9 * STEP; die.z += die.vz * STEP;
      if (die.z < 0) { die.z = 0; die.vz = Math.abs(die.vz) > 0.5 ? -die.vz * 0.45 : 0; }
      die.twist *= Math.exp(-1.2 * STEP);
      this.spin(die, die.vel[1] / R, die.vel[0] / R, die.twist, STEP);          // it rolls the way it goes
      if (Math.hypot(die.vel[0], die.vel[1]) < 0.1 && clock > 0.45) { die.vel = [0, 0]; die.stopped = true; }
    }
    for (let i = 0; i < set.length; i++) for (let j = i + 1; j < set.length; j++) {          // dice push each other apart
      const a = set[i], b = set[j], dx = b.pos[0] - a.pos[0], dy = b.pos[1] - a.pos[1], d = Math.hypot(dx, dy) || 1e-4, gap = R * 2.1 - d;
      if (gap <= 0) continue;
      const nx = dx / d, ny = dy / d;
      a.pos[0] -= nx * gap / 2; a.pos[1] -= ny * gap / 2; b.pos[0] += nx * gap / 2; b.pos[1] += ny * gap / 2;
      const rel = (b.vel[0] - a.vel[0]) * nx + (b.vel[1] - a.vel[1]) * ny;
      if (rel < 0) { a.vel[0] += nx * rel * 0.8; a.vel[1] += ny * rel * 0.8; b.vel[0] -= nx * rel * 0.8; b.vel[1] -= ny * rel * 0.8; }
    }
  },
  foresee(set, from, vel, seed) {          // the throw played ahead without drawing it: how each die will be turned when it stops
    const sim = set.map(die => ({ home: die.home, faces: die.faces, nums: die.nums, q: die.q.clone() }));
    this.launch(sim, from, vel, rng(seed));
    for (let clock = STEP; clock < 9 && !sim.every(die => die.stopped); clock += STEP) this.advance(sim, clock);
    return sim;
  },
  fair(d, n) {          // n throws of one die played ahead: how often each number came out (for the tests)
    const k = this.kind([4, 6, 8, 12, 20].includes(d) ? d : 10), counts = new Array(k.faces.length).fill(0);
    for (let i = 0; i < n; i++) {
      const a = Math.random() * Math.PI * 2, sp = 0.9 + Math.random() * 2.7;
      const sim = this.foresee([{ home: [0, 0], faces: k.faces, nums: k.nums, q: this.anyway() }], [R + Math.random() * (1 - 2 * R), R + Math.random() * (H - 2 * R)], [Math.cos(a) * sp, Math.sin(a) * sp], Math.floor(Math.random() * 2 ** 31));
      counts[k.nums[this.top(sim[0])] - 1]++;
    }
    return counts;
  },

  /* Several rolls asked one after the other (two characters of one screen roll initiative): each gets its own throw, in turn,
     and each waits for its player's hand. Resolves with what each die asked for shows. */
  line: Promise.resolve(),
  ask(dice, who, label) {
    if (!this.able() || !dice?.length) return Promise.reject(new Error("no dice"));
    const idle = () => new Promise(done => { const t = setInterval(() => { if (!this.busy) { clearInterval(t); done(); } }, 80); });      // somebody else's dice may be rolling here
    const run = this.line.then(idle).then(() => this.offer(dice, who, label));
    this.line = run.catch(() => {});
    return run;
  },
  /* The dice wait in the middle of the map until the player throws them. Resolves once they have flown to the pile of results. */
  offer(dice, who, label) {
    const solids = this.solids(dice || []);
    if (!this.can() || !solids.length) return Promise.reject(new Error("no dice"));
    this.busy = true;
    window.diceOffer?.(who);          // the table marks whose dice these are
    return new Promise(done => {
      this.stage(solids);
      const cv = this.canvas, rect = () => cv.getBoundingClientRect();
      const at = ev => { const b = rect(); return [(ev.clientX - b.left) / b.width, (ev.clientY - b.top) / b.width]; };
      let held = null, trail = [], centre = [0.5, H / 2], t0 = performance.now(), gone = false;
      this.hint.replaceChildren(...(label ? [Object.assign(document.createElement("b"), { textContent: label })] : []), "Glisse et lâche pour lancer, ou touche les dés"); this.hint.hidden = false;
      cv.classList.add("grab");
      const place = () => this.set.forEach(die => { die.pos = [Math.max(R, Math.min(1 - R, centre[0] + die.home[0])), Math.max(R, Math.min(H - R, centre[1] + die.home[1]))]; });
      const go = (from, vel) => {
        if (gone) return;
        gone = true;
        cv.onpointerdown = cv.onpointermove = cv.onpointerup = cv.onpointercancel = null;
        cv.classList.remove("grab"); this.hint.hidden = true;
        window.diceThrown?.(who);
        const seed = Math.floor(Math.random() * 2 ** 31);
        const ends = this.foresee(this.set, from, vel, seed).map(die => this.top(die)), shown = ends.map((face, i) => this.set[i].nums[face]);          // the hand has spoken: this is what the dice will show
        this.set.forEach((die, i) => { die.land = ends[i]; });
        if (typeof send === "function") send({ type: "throw", who, dice: solids.map((x, i) => ({ d: x.d, v: shown[i] })), from: [from[0], from[1] / H], vel, seed });
        this.roll(from, vel, seed).then(() => done(this.read(dice, solids, shown)));
      };
      const lazy = () => {          // a plain tap: the hand is drawn, never twice the same throw
        const a = Math.random() * Math.PI * 2, sp = 1.2 + Math.random() * 2.3, k = (Math.random() - 0.5) * 0.14, l = (Math.random() - 0.5) * 0.14;
        go([Math.max(R, Math.min(1 - R, centre[0] + k)), Math.max(R, Math.min(H - R, centre[1] + l))], [Math.cos(a) * sp, Math.sin(a) * sp]);
      };
      cv.onpointerdown = ev => { held = at(ev); trail = [[performance.now(), ...held]]; cv.setPointerCapture(ev.pointerId); centre = held; place(); };
      cv.onpointermove = ev => { if (!held) return; const p = at(ev); trail.push([performance.now(), ...p]); if (trail.length > 12) trail.shift(); centre = p; place(); };
      cv.onpointerup = cv.onpointercancel = () => {
        if (!held) return;
        const now = performance.now(), last = trail[trail.length - 1], past = trail.find(s => now - s[0] < 110) || trail[0], dt = Math.max(0.016, (last[0] - past[0]) / 1000);
        let vx = (last[1] - past[1]) / dt, vy = (last[2] - past[2]) / dt;
        const sp = Math.hypot(vx, vy), walked = Math.hypot(last[1] - trail[0][1], last[2] - trail[0][2]);
        held = null;
        if (sp < 0.25 || (walked < 0.012 && trail.length < 4)) return lazy();          // a tap, or dice put down gently: a plain throw
        const k = Math.max(0.9, Math.min(3.6, sp)) / sp;
        go([Math.max(R, Math.min(1 - R, centre[0])), Math.max(R, Math.min(H - R, centre[1]))], [vx * k, vy * k]);
      };
      this.renderer.setAnimationLoop(now => {        // waiting: the dice float and turn slowly
        if (gone) return;
        const t = (now - t0) / 1000;
        this.set.forEach((die, i) => { die.z = 0.5 + Math.sin(t * 2.2 + i) * 0.08; this.spin(die, 0.5, 0.8, 0.3, 1 / 60); });
        this.draw();
      });
    });
  },
  /* Somebody else's throw, replayed here: the same path, and each die turned at the start so that its own tumbling brings up the
     number it showed over there (two screens never compute to the last decimal alike, so the number is not left to this one). */
  replay(m, late) {
    if (!Array.isArray(m.dice) || !m.dice.length) return;
    const tell = more => { if (typeof send === "function") send({ type: "seen", who: m.who, sent: m.dice.map(x => x.v), ...more }); };      // what this screen showed, kept in the table's log
    if (!this.able()) { if (!late) rattle.play(); return tell({ skipped: "no dice in relief on this screen" }); }
    if (this.busy) {
      if (this.canvas.classList.contains("grab")) { rattle.play(); return tell({ skipped: "this screen's own dice are waiting for the hand" }); }
      if (late) { rattle.play(); return tell({ skipped: "other dice still rolling" }); }
      const t0 = Date.now(), wait = setInterval(() => {          // dice are rolling here: this throw is shown right after them, if they are quick
        if (this.busy && Date.now() - t0 < 5000) return;
        clearInterval(wait);
        this.replay(m, true);
      }, 80);
      return;
    }
    this.busy = true;
    this.last[m.who] = Date.now();
    this.stage(m.dice);
    const from = [m.from[0], m.from[1] * H], ends = this.foresee(this.set, from, m.vel, m.seed), Z = new THREE.Vector3(0, 0, 1);
    this.set.forEach((die, i) => {
      const face = die.nums.indexOf(m.dice[i].v);
      if (face < 0) return;
      const lean = Math.random() * Math.PI * 2, flat = new THREE.Quaternion().setFromAxisAngle(Z, Math.random() * Math.PI * 2).multiply(new THREE.Quaternion().setFromUnitVectors(die.faces[face].n, Z));
      const end = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(Math.cos(lean), Math.sin(lean), 0), Math.random() * 0.18).multiply(flat);          // not quite flat: it still tips onto its face at the end
      const turned = ends[i].q.clone().multiply(die.q.clone().invert());                       // all the tumbling of this throw, as one turn
      die.q.copy(turned.invert().multiply(end));
      die.land = face;
    });
    this.roll(from, m.vel, m.seed).then(() => tell({ faces: (this.rest || []).map(r => r.v) }));
  },
  seen(who) { return Date.now() - (this.last[who] || 0) < 6000; },          // this screen has just watched that player's dice roll

  roll(from, vel, seed) {
    const set = this.set, Z = new THREE.Vector3(0, 0, 1);
    rattle.play();
    this.launch(set, from, vel, rng(seed));
    return new Promise(done => {
      let clock = 0, lag = 0, then = performance.now(), rested = -1, flown = -1;
      const step = () => {
        clock += STEP;
        this.advance(set, clock);
        for (const die of set) {
          if (!die.stopped) continue;
          if (die.settle < 0) {                      // it has stopped: the face that looks at the sky is its number, and it tips flat onto it
            const face = die.land ?? this.top(die);
            die.face = face; die.settle = 0; die.tipFrom = die.q.clone();
            die.tipTo = new THREE.Quaternion().setFromUnitVectors(die.faces[face].n.clone().applyQuaternion(die.q), Z).multiply(die.q);
          }
          die.settle = Math.min(1, die.settle + STEP / 0.3);
          die.q.slerpQuaternions(die.tipFrom, die.tipTo, 1 - (1 - die.settle) ** 3);
          die.z = Math.max(0, die.z - STEP * 3);
        }
        if (rested < 0 && set.every(die => die.settle >= 1)) { rested = clock; this.rest = set.map(die => ({ v: die.nums[die.face], x: die.pos[0], y: die.pos[1], up: die.faces[die.face].n.clone().applyQuaternion(die.q).z })); }
        if (rested >= 0 && flown < 0 && clock - rested > 0.75) {          // read, then off to the pile of results
          flown = clock;
          const b = this.canvas.getBoundingClientRect(), r = document.querySelector("#roll").getBoundingClientRect(), shown = r.width > 0;
          const to = shown ? [(r.left + r.width / 2 - b.left) / b.width, (r.top + 40 - b.top) / b.width] : [0.94, 0.08];
          set.forEach(die => { die.flyFrom = [...die.pos]; die.flyTo = [Math.max(0, Math.min(1, to[0])), Math.max(0, Math.min(H, to[1]))]; });
        }
        if (flown >= 0) {
          const k = Math.min(1, (clock - flown) / 0.42), e = k * k * (3 - 2 * k);
          set.forEach(die => { die.pos = [die.flyFrom[0] + (die.flyTo[0] - die.flyFrom[0]) * e, die.flyFrom[1] + (die.flyTo[1] - die.flyFrom[1]) * e]; die.scale = 1 - 0.65 * e; die.alpha = 1 - e * e; });
          if (k >= 1) return true;
        }
        return clock > 9;                               // never stuck
      };
      this.renderer.setAnimationLoop(now => {
        lag += Math.min(0.1, (now - then) / 1000); then = now;
        let over = false;
        while (lag >= STEP && !over) { over = step(); lag -= STEP; }
        if (over) { this.clear(); return done(); }
        this.draw();
      });
    });
  },
};

window.dice3d = dice3d;
dice3d.rattle = rattle;          // its sound, reachable for the tests
const box = document.querySelector("#dice3d-on");
if (box) {
  box.checked = !off();
  box.onchange = () => { try { localStorage.setItem(KEY, box.checked ? "1" : "0"); } catch { /* private window */ } if (box.checked) dice3d.warm(); };
}
setTimeout(() => dice3d.warm(), 1200);
