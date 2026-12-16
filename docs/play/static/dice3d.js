/* A player's dice, thrown by hand over the map. The dice wait in the middle of the map; the player grabs them, drags and lets go
   (a plain tap throws them too), they roll and bounce inside the map, stop, tip onto the face that looks at the sky, then fly to
   the pile of results. They are real dice: every face has its number, and the number thrown is the one that ends on top, decided
   by the hand and the bounces. A die can never stay on an edge or lean on a wall: when it stops it always tips onto its nearest
   face. The other screens replay the same throw from its starting point, its speed and its seed, and are given the numbers.
   Units: the map is 1 wide and H high, x to the right, y down. */
let THREE;

const KEY = "dnd-dice3d", H = 2 / 3, R = 0.03, STEP = 1 / 120;          // R: half the size of a die, in map widths
// drawn bigger on a small map (a phone: dice of 20 px were hard to read, Alex 3 Dec 2026); the throw itself, shared by every screen
// through its seed, keeps R: only the picture grows
const look = () => { const w = document.querySelector("#board")?.clientWidth || 1000; return w < 700 ? Math.min(1.7, 700 / w * 0.95) : 1; };
const off = () => {              // a choice of this screen; automated browsers keep the plain dice unless the address asks for these
  if (navigator.webdriver && !new URLSearchParams(location.search).has("dice3d")) return true;
  try { return localStorage.getItem(KEY) === "0"; } catch { return false; }
};
const still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const rng = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

/* The sound of the dice, on every screen that has sound, each time anybody throws. Everything goes through one audio context woken
   by the first touch of the page: phones refuse a sound started without a touch.
   - Dice in relief are heard as they move: each time a die hits the table, a wall of the map or another die, a short knock is made
     on the spot (a burst of noise through a band-pass filter and a tiny ringing body), at the moment of the contact, as loud as the
     contact is hard, on the side of the board where it happens; a soft scrape follows the dice that roll or slide on the table.
     Each die has its own voice (a d4 a light click, a d20 a fuller knock), and no two knocks are alike.
   - A screen that shows no dice in relief plays the recorded rattle, a little different each time.
   No file per knock: a few noise buffers are made once per audio context and read at random places. */
const VOICES = 8;                     // knocks heard at once, at most
const BODY = {                        // band: centre of the click; tone: the die's own ring; decay: how quickly the click dies; level: how loud next to the others
  4:   { band: 4300, q: 2.4, tone: 3500, ring: 0.016, decay: 0.012, level: 0.5,  thump: 0.08 },
  6:   { band: 3100, q: 2.0, tone: 2150, ring: 0.026, decay: 0.017, level: 0.72, thump: 0.22 },
  8:   { band: 3500, q: 2.3, tone: 2650, ring: 0.022, decay: 0.015, level: 0.64, thump: 0.16 },
  10:  { band: 2700, q: 2.0, tone: 1750, ring: 0.03,  decay: 0.02,  level: 0.78, thump: 0.28 },
  12:  { band: 2200, q: 1.8, tone: 1350, ring: 0.038, decay: 0.024, level: 0.88, thump: 0.38 },
  20:  { band: 1750, q: 1.6, tone: 980,  ring: 0.05,  decay: 0.03,  level: 1,    thump: 0.5 },
  100: { band: 1950, q: 1.7, tone: 1180, ring: 0.044, decay: 0.027, level: 0.9,  thump: 0.42 },
};
const HIT = {                         // what is hit: below `min` it is only a die resting, `ref` is a hard knock
  floor: { min: 0.5,  ref: 3.6, weight: 1,    pitch: 1 },
  wall:  { min: 0.15, ref: 6,   weight: 0.72, pitch: 0.82 },          // the dice fly fast across the map but hit its frame on the slant
  die:   { min: 0.2,  ref: 6,   weight: 0.66, pitch: 1.28 },
};
/* Recorded knocks (audio/sfx/des/, AudioTracks, Stable Audio Open): one blow per file, numbered from the softest to the hardest.
   With them a knock is a real die on a real table; until they are loaded (or if they fail), the knock is made from noise as before. */
/* The owner's choice (30 Nov 2026): the knocks that follow the physics are switched off until a better set is found; every throw plays
   the plain recorded rattle again. true brings the knocks and the rolling sound back. */
const PHYSICAL_SOUND = false;
const PACK = { bois: 12, dede: 8, bord: 6, d4: 6, roule: 2 };
const RATE = { 4: 1.25, 6: 1, 8: 1.06, 10: 0.96, 12: 0.9, 20: 0.8, 100: 0.86 };          // a bigger die sounds a little lower
const rattle = {
  ctx: null, buf: null, loading: null, log: [], voices: [], scrape: null, pack: null, packing: null,
  wake() {
    try {
      this.ctx ||= new (window.AudioContext || window.webkitAudioContext)();
      if (this.ctx.state === "suspended") this.ctx.resume().catch(() => {});
      this.loading ||= fetch("./audio/sfx/des.mp3").then(r => r.arrayBuffer()).then(b => new Promise((ok, ko) => this.ctx.decodeAudioData(b, ok, ko)))
        .then(b => { this.buf = b; }).catch(() => { this.loading = null; });
      this.chain(this.ctx);
      if (PHYSICAL_SOUND) this.packing ||= this.loadPack(this.ctx);
    } catch { /* no audio context: the plain sound element is used */ }
  },
  loadPack(ctx) {
    const get = name => fetch(`./audio/sfx/des/${name}.ogg`).then(r => { if (!r.ok) throw new Error(name); return r.arrayBuffer(); })
      .then(b => new Promise((ok, ko) => ctx.decodeAudioData(b, ok, ko)));
    const jobs = Object.entries(PACK).map(([kind, n]) => Promise.all(Array.from({ length: n }, (_, i) => get(`${kind}_${i + 1}`))).then(list => [kind, list]));
    return Promise.all(jobs).then(all => { this.pack = Object.fromEntries(all); this.note({ pack: true }); })
      .catch(() => { this.packing = null; this.note({ pack: false }); });
  },
  /* A recorded knock: the take of that surface whose strength matches the blow, a little higher or lower each time. */
  sample(ctx, t, d, what, speed, x, other, into, gain, hard) {
    const kind = what === "die" ? "dede" : what === "wall" ? "bord" : +d === 4 ? "d4" : "bois", list = this.pack[kind];
    const pick = Math.max(0, Math.min(list.length - 1, Math.round(hard * (list.length - 1) + (Math.random() * 2 - 1))));
    const src = ctx.createBufferSource(), vg = ctx.createGain(), rnd = (a, z) => a + Math.random() * (z - a);
    src.buffer = list[pick];
    src.playbackRate.value = (RATE[d] || 1) * (other ? ((RATE[other] || 1) + (RATE[d] || 1)) / 2 / (RATE[d] || 1) : 1) * rnd(0.95, 1.05);
    vg.gain.value = Math.min(1.4, gain * 1.6 * rnd(0.9, 1.1));
    src.connect(vg).connect(this.pan(ctx, x, into || this.chain(ctx).bus));
    src.start(t);
    const dur = src.buffer.duration / src.playbackRate.value;
    const cut = at => { vg.gain.setValueAtTime(vg.gain.value, at); vg.gain.linearRampToValueAtTime(0, at + 0.004); try { src.stop(at + 0.005); } catch { /* over */ } };
    return { gain, dur, cut, take: `${kind}_${pick + 1}` };
  },
  on() { return typeof audio !== "undefined" && !audio.silent && this.ctx?.state === "running"; },
  note(e) { this.log.push(e); if (this.log.length > 600) this.log.splice(0, 200); },          // what was played, for the tests
  /* Per audio context, made once: the noise and the way out (a gentle limiter, then the effects volume). */
  chain(ctx) {
    if (ctx._dice) return ctx._dice;
    const sr = ctx.sampleRate, noise = [];
    for (let k = 0; k < 3; k++) {          // three seconds of noise in all, read at random places: never the same burst twice
      const b = ctx.createBuffer(1, sr, sr), d = b.getChannelData(0);
      let brown = 0;
      for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; brown = k === 2 ? (brown + 0.02 * w) / 1.02 : 0; d[i] = k === 2 ? brown * 3.5 : w; }
      noise.push(b);
    }
    const limit = ctx.createDynamicsCompressor(), master = ctx.createGain();
    limit.threshold.value = -10; limit.knee.value = 6; limit.ratio.value = 8; limit.attack.value = 0.001; limit.release.value = 0.12;
    limit.connect(master).connect(ctx.destination);
    return ctx._dice = { noise, bus: limit, master };
  },
  level(ctx) {          // the effects volume of this screen, read at each sound: the slider is heard at once
    const v = typeof audio === "undefined" ? 1 : audio.vol?.sfx ?? 1, m = this.chain(ctx).master.gain;
    if (Math.abs(m.value - v) > 1e-3) m.setTargetAtTime(v, ctx.currentTime, 0.02);
    return v;
  },
  pan(ctx, x, into) {          // left to right on the board
    if (!ctx.createStereoPanner) return into;
    const p = ctx.createStereoPanner();
    p.pan.value = Math.max(-0.85, Math.min(0.85, (x - 0.5) * 1.6));
    p.connect(into);
    return p;
  },
  /* One knock, at the time t of the audio context: the die d hits `what` (floor, wall, die; `other` the die it hits) at `speed`.
     Returns its loudness, or 0 when it is too soft to be worth a voice. */
  loudness(d, what, speed) {
    const h = HIT[what], hard = Math.max(0, Math.min(1, (speed - h.min) / (h.ref - h.min))), gain = (BODY[d] || BODY[6]).level * h.weight * hard ** 1.7;
    return gain < 0.004 ? 0 : gain;
  },
  knock(ctx, t, d, what, speed, x, other, into) {
    const h = HIT[what], b = BODY[d] || BODY[6], o = other && (BODY[other] || BODY[6]), gain = this.loudness(d, what, speed);
    if (!gain) return { gain: 0 };
    const hard = Math.max(0, Math.min(1, (speed - h.min) / (h.ref - h.min))), srcs = [];
    if (this.pack && this.pack.bois) return this.sample(ctx, t, d, what, speed, x, other, into, gain, hard);
    const { noise } = this.chain(ctx), rnd = (a, z) => a + Math.random() * (z - a), vg = ctx.createGain(), out = vg;
    vg.connect(this.pan(ctx, x, into || this.chain(ctx).bus));
    const pitch = h.pitch * rnd(0.9, 1.1) * (1 + 0.08 * hard), dur = Math.max(b.decay / 2.2, b.ring / 2.5) * 1.25 * 7 + 0.012;          // until it is 60 dB down
    const env = ctx.createGain();          // the click: noise through the die's band, a sharp attack and a quick fall
    env.gain.setValueAtTime(0, t); env.gain.linearRampToValueAtTime(gain * 0.9, t + 0.0012); env.gain.setTargetAtTime(0, t + 0.0012, b.decay * rnd(0.8, 1.25) / 2.2);
    const src = ctx.createBufferSource(), band = ctx.createBiquadFilter();
    src.buffer = noise[Math.random() < 0.5 ? 0 : 1];
    band.type = "bandpass"; band.frequency.value = (o ? (b.band + o.band) / 2 : b.band) * pitch; band.Q.value = b.q * rnd(0.8, 1.3);
    src.connect(band).connect(env).connect(out);
    src.start(t, Math.random() * 0.9, dur); srcs.push(src);
    const ring = (body, g) => {            // the die's own body rings for a moment, a little lower as it dies
      const osc = ctx.createOscillator(), og = ctx.createGain(), f = body.tone * pitch * rnd(0.94, 1.06);
      osc.type = Math.random() < 0.5 ? "sine" : "triangle";
      osc.frequency.setValueAtTime(f, t); osc.frequency.exponentialRampToValueAtTime(f * rnd(0.86, 0.95), t + dur);
      og.gain.setValueAtTime(0, t); og.gain.linearRampToValueAtTime(g, t + 0.002); og.gain.setTargetAtTime(0, t + 0.002, body.ring * rnd(0.8, 1.2) / 2.5);
      osc.connect(og).connect(out); osc.start(t); osc.stop(t + dur); srcs.push(osc);
    };
    ring(b, gain * 0.32);
    if (o) ring(o, gain * 0.26);           // two dice knock together: both are heard
    if (what !== "die" && b.thump > 0) {   // the table (or the frame of the map) takes the blow: a low, short thud, more for a big die
      const th = ctx.createBufferSource(), low = ctx.createBiquadFilter(), tg = ctx.createGain();
      th.buffer = noise[2]; low.type = "lowpass"; low.frequency.value = rnd(260, 420) * (what === "wall" ? 1.3 : 1); low.Q.value = 0.9;
      tg.gain.setValueAtTime(0, t); tg.gain.linearRampToValueAtTime(gain * b.thump * 1.6, t + 0.003); tg.gain.setTargetAtTime(0, t + 0.003, Math.min(0.018, dur / 7));
      th.connect(low).connect(tg).connect(out); th.start(t, Math.random() * 0.9, dur); srcs.push(th);
    }
    const cut = at => {          // its voice is taken by a harder knock: it fades out in 4 ms
      vg.gain.setValueAtTime(1, at); vg.gain.linearRampToValueAtTime(0, at + 0.004);
      for (const n of srcs) try { n.stop(at + 0.005); } catch { /* already over */ }
    };
    return { gain, dur, cut };
  },
  /* The knocks of one frame of a throw in relief. `hits` came out of the physics steps of this frame, each with the clock of its step:
     each is heard at once, keeping the spacing between them, never more than a frame late. */
  hits(hits, from) {
    if (!hits.length || !this.on()) return;
    const ctx = this.ctx, now = ctx.currentTime;
    this.level(ctx);
    for (const h of hits) {
      const t = now + Math.max(0, Math.min(1 / 60, h.at - from - STEP));
      this.voices = this.voices.filter(v => v.end > t);
      const gain = this.loudness(h.d, h.what, h.speed);
      const e = { t, now, at: h.at, perf: performance.now(), id: h.id, d: h.d, what: h.what, other: h.other || 0, speed: Math.round(h.speed * 1000) / 1000, x: h.x, gain };
      this.note(e);
      if (!gain) continue;
      if (this.voices.length >= VOICES) {          // all voices taken: the softest one gives way to a harder knock, or this one is not heard
        const soft = this.voices.reduce((p, q) => q.gain < p.gain ? q : p);
        if (soft.gain >= gain) { e.dropped = true; continue; }
        soft.cut(t); soft.end = soft.e.end = t; soft.e.stolen = true;
        this.voices.splice(this.voices.indexOf(soft), 1);
      }
      const k = this.knock(ctx, t, h.d, h.what, h.speed, h.x, h.other);
      e.end = t + k.dur;
      if (k.take) e.take = k.take;
      this.voices.push({ end: e.end, gain, cut: k.cut, e });
      e.voices = this.voices.length;
    }
  },
  /* The dice that roll or slide on the table: a quiet scrape that follows how fast they go, and dies when they stop. */
  roll(set, over) {
    const ctx = this.ctx;
    if (!this.scrape) {
      if (over || !this.on()) return;
      const src = ctx.createBufferSource(), hp = ctx.createBiquadFilter(), band = ctx.createBiquadFilter(), g = ctx.createGain();
      const rec = this.pack?.roule;
      src.buffer = rec ? rec[Math.floor(Math.random() * rec.length)] : this.chain(ctx).noise[0]; src.loop = true;
      hp.type = "highpass"; hp.frequency.value = rec ? 120 : 500; band.type = rec ? "peaking" : "bandpass"; band.frequency.value = 1500; band.Q.value = 0.7; g.gain.value = 0;
      const pan = ctx.createStereoPanner ? ctx.createStereoPanner() : null, bus = this.chain(ctx).bus;
      if (pan) pan.connect(bus);
      src.connect(hp).connect(band).connect(g).connect(pan || bus);
      src.start(ctx.currentTime, Math.random());
      this.scrape = { src, band, g, pan, rec: !!rec };
    }
    const s = this.scrape, now = ctx.currentTime;
    let sum = 0, at = 0;
    if (!over && this.on()) for (const die of set) {
      if (die.stopped || die.z > 0.002) continue;
      const v = Math.hypot(die.vel[0], die.vel[1]), w = (BODY[die.d] || BODY[6]).level * Math.min(1, v / 2.5) ** 1.3;
      sum += w; at += w * die.pos[0];
    }
    const target = over ? 0 : Math.min(s.rec ? 0.5 : 0.16, (s.rec ? 0.3 : 0.085) * sum);          // a recorded roll is quieter by itself than raw noise
    s.g.gain.setTargetAtTime(target, now, target < s.last ? 0.07 : 0.03);
    if (s.rec) s.src.playbackRate.setTargetAtTime(0.85 + 0.35 * Math.min(1, sum), now, 0.05);
    else s.band.frequency.setTargetAtTime(900 + 1600 * Math.min(1, sum), now, 0.05);
    if (s.pan && sum > 0) s.pan.pan.setTargetAtTime(Math.max(-0.8, Math.min(0.8, (at / sum - 0.5) * 1.5)), now, 0.05);
    if (target !== s.last) this.note({ scrape: Math.round(target * 1e4) / 1e4, now, perf: performance.now(), moving: set.filter(d => !d.stopped).length });
    s.last = target;
    if (this.on()) this.level(ctx);
    if (over) { s.src.stop(now + 0.6); this.scrape = null; this.ended = s; }
  },
  /* The recorded rattle, for the screens without dice in relief: a little faster or slower, brighter or darker, louder or softer,
     on one side or the other, and a few knocks of the dice thrown scattered over it. */
  play(dice) {
    if (typeof audio === "undefined" || audio.silent) return;
    if (this.ctx && this.buf && this.ctx.state === "running") {
      const ctx = this.ctx, now = ctx.currentTime, rnd = (a, z) => a + Math.random() * (z - a), v = this.level(ctx);
      const src = ctx.createBufferSource(), eq = ctx.createBiquadFilter(), gain = ctx.createGain();
      const rate = rnd(0.92, 1.08), tilt = rnd(-4, 4), loud = rnd(0.82, 1);
      src.buffer = this.buf; src.playbackRate.value = rate;
      eq.type = "peaking"; eq.frequency.value = rnd(900, 3200); eq.Q.value = 0.8; eq.gain.value = tilt;
      gain.gain.value = loud;
      src.connect(eq).connect(gain).connect(this.pan(ctx, rnd(0.3, 0.7), this.chain(ctx).master));          // the limiter is for the knocks: the recording goes straight out
      src.start(now);
      const kinds = (dice || []).map(x => +x.d).filter(d => BODY[d]), extra = PHYSICAL_SOUND && kinds.length ? 2 + Math.floor(Math.random() * 3) : 0;
      for (let i = 0; i < extra; i++) this.knock(ctx, now + rnd(0.05, 0.9) / rate, kinds[i % kinds.length], Math.random() < 0.5 ? "floor" : "die", rnd(0.9, 1.8), rnd(0.3, 0.7));
      this.note({ rattle: true, rate: Math.round(rate * 1000) / 1000, tilt: Math.round(tilt * 10) / 10, loud: Math.round(loud * 100) / 100, extra, vol: v, now });
      return;
    }
    this.note({ rattle: true, element: true });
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
    const b = document.querySelector("#board");
    let r = b.getBoundingClientRect();
    const cv = this.canvas.style, hint = this.hint.style;
    if (document.body.classList.contains("zoomed") || document.body.classList.contains("cam-zoom")) {          // a phone zoomed on the map, or the cinematic zoom (web/camera.js): the board goes past the screen; the dice stay on the part one sees (Alex, 3 and 14 Dec 2026: « les dés sortent de l'écran »)
      const s = document.querySelector("#stage").getBoundingClientRect(), k = Math.min(s.width / b.clientWidth, s.height / b.clientHeight);
      const w = b.clientWidth * k, h = b.clientHeight * k;
      r = { left: s.left + (s.width - w) / 2, top: s.top + (s.height - h) / 2, width: w, height: h };
    }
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
      const lift = 1 + die.z * 0.55, s = R * die.scale * lift * look();
      die.group.position.set(die.pos[0], -die.pos[1], 1);
      die.group.scale.setScalar(s);
      die.shadow.position.set(die.pos[0] + R * (0.25 + die.z * 0.9), -die.pos[1] - R * (0.3 + die.z * 0.9), 0);
      die.shadow.scale.setScalar(R * die.scale * (1.5 + die.z * 0.5) * look());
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
  advance(set, clock, hit) {          // hit(die, what, speed, other): a contact, for the sound
    for (const die of set) {
      if (die.stopped) continue;
      const drag = Math.exp(-1.55 * STEP);
      die.vel[0] *= drag; die.vel[1] *= drag;
      die.pos[0] += die.vel[0] * STEP; die.pos[1] += die.vel[1] * STEP;
      if (die.pos[0] < R) { hit?.(die, "wall", Math.abs(die.vel[0])); die.pos[0] = R; die.vel[0] = Math.abs(die.vel[0]) * 0.62; die.twist *= -0.7; }
      if (die.pos[0] > 1 - R) { hit?.(die, "wall", Math.abs(die.vel[0])); die.pos[0] = 1 - R; die.vel[0] = -Math.abs(die.vel[0]) * 0.62; die.twist *= -0.7; }
      if (die.pos[1] < R) { hit?.(die, "wall", Math.abs(die.vel[1])); die.pos[1] = R; die.vel[1] = Math.abs(die.vel[1]) * 0.62; die.twist *= -0.7; }
      if (die.pos[1] > H - R) { hit?.(die, "wall", Math.abs(die.vel[1])); die.pos[1] = H - R; die.vel[1] = -Math.abs(die.vel[1]) * 0.62; die.twist *= -0.7; }
      die.vz -= 9 * STEP; die.z += die.vz * STEP;
      if (die.z < 0) { hit?.(die, "floor", Math.abs(die.vz)); die.z = 0; die.vz = Math.abs(die.vz) > 0.5 ? -die.vz * 0.45 : 0; }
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
      if (rel < 0) { hit?.(a, "die", -rel, b); a.vel[0] += nx * rel * 0.8; a.vel[1] += ny * rel * 0.8; b.vel[0] -= nx * rel * 0.8; b.vel[1] -= ny * rel * 0.8; }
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
  /* The promise has cancel(): a set still in line, or still waiting for the hand, leaves without a word (rejected with an error whose
     .cancelled is true); once thrown it can no longer be taken back (cancel() then returns false). A request the GM asked again, or
     one the server dropped, must not leave a second set to pop up by itself after the first throw (14 Dec 2026, three musket shots). */
  ask(dice, who, label) {
    if (!this.able() || !dice?.length) return Object.assign(Promise.reject(new Error("no dice")), { cancel: () => false });
    const idle = () => new Promise(done => { const t = setInterval(() => { if (!this.busy) { clearInterval(t); done(); } }, 80); });      // somebody else's dice may be rolling here
    const hold = { cancelled: false, thrown: false, abort: null };
    const run = this.line.then(idle).then(() => hold.cancelled ? Promise.reject(Object.assign(new Error("cancelled"), { cancelled: true })) : this.offer(dice, who, label, hold));
    this.line = run.catch(() => {});
    run.cancel = () => {
      if (hold.thrown || hold.cancelled) return false;
      hold.cancelled = true;
      hold.abort?.();
      return true;
    };
    return run;
  },
  /* The dice wait in the middle of the map until the player throws them. Resolves once they have flown to the pile of results. */
  offer(dice, who, label, hold = {}) {
    const solids = this.solids(dice || []);
    if (!this.can() || !solids.length) return Promise.reject(new Error("no dice"));
    this.busy = true;
    window.diceOffer?.(who);          // the table marks whose dice these are
    return new Promise((done, fail) => {
      this.stage(solids);
      const cv = this.canvas, rect = () => cv.getBoundingClientRect();
      const at = ev => { const b = rect(); return [(ev.clientX - b.left) / b.width, (ev.clientY - b.top) / b.width]; };
      let held = null, trail = [], centre = [0.5, H / 2], t0 = performance.now(), gone = false;
      this.hint.replaceChildren(...(label ? [Object.assign(document.createElement("b"), { textContent: label })] : []), t("dice.hint_text")); this.hint.hidden = false;
      cv.classList.add("grab");
      const place = () => this.set.forEach(die => { die.pos = [Math.max(R, Math.min(1 - R, centre[0] + die.home[0])), Math.max(R, Math.min(H - R, centre[1] + die.home[1]))]; });
      const go = (from, vel) => {
        if (gone) return;
        gone = true; hold.thrown = true;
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
      hold.abort = () => {          // taken back before the hand threw them: the dice leave the map, nothing is sent
        if (gone) return;
        gone = true;
        cv.onpointerdown = cv.onpointermove = cv.onpointerup = cv.onpointercancel = null;
        this.clear();
        window.diceThrown?.(who);
        fail(Object.assign(new Error("cancelled"), { cancelled: true }));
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
    if (!this.able()) { if (!late) rattle.play(m.dice); return tell({ skipped: "no dice in relief on this screen" }); }
    if (this.busy) {
      if (this.canvas.classList.contains("grab")) return this.after(m);          // this screen's own dice wait for the hand: that throw is replayed right after them (DND-efo)
      if (late) { rattle.play(m.dice); return tell({ skipped: "other dice still rolling" }); }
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
  /* Somebody else's throws that came while this screen's own dice waited for the hand: kept in order, each replayed as soon as the
     table here is free (after the own throw has rolled), instead of being skipped (14 Dec 2026: twice that evening, 12 times on 3 Dec). */
  later: [],
  after(m) {
    this.later.push({ m, at: Date.now() });
    if (this.laterTimer) return;
    this.laterTimer = setInterval(() => {
      if (this.busy) return;
      const next = this.later.shift();
      if (!this.later.length) { clearInterval(this.laterTimer); this.laterTimer = null; }
      if (!next) return;
      if (Date.now() - next.at > 120000) {          // waited too long (the dice here were never thrown): only the sound and the log
        rattle.play(next.m.dice);
        if (typeof send === "function") send({ type: "seen", who: next.m.who, sent: next.m.dice.map(x => x.v), skipped: "waited too long behind this screen's own dice" });
        return;
      }
      this.replay(next.m);
    }, 120);
  },
  seen(who) { return Date.now() - (this.last[who] || 0) < 6000; },          // this screen has just watched that player's dice roll

  roll(from, vel, seed) {
    const set = this.set, Z = new THREE.Vector3(0, 0, 1), loud = PHYSICAL_SOUND && rattle.on();
    if (!loud) rattle.play(set);          // the plain recorded rattle (and on a screen whose audio context is not awake yet)
    this.launch(set, from, vel, rng(seed));
    return new Promise(done => {
      let clock = 0, lag = 0, then = performance.now(), rested = -1, flown = -1;
      const hits = [], pairs = new Map();
      const hit = (die, what, speed, other) => {          // a contact of this step, heard at the end of the frame
        if (what === "die") {                              // two dice pressed together touch at every step: one knock, then quiet for a moment
          const key = Math.min(die.id, other.id) * 16 + Math.max(die.id, other.id);
          if (speed < HIT.die.min || clock - (pairs.get(key) ?? -1) < 0.08) return;
          pairs.set(key, clock);
        }
        else if (speed < HIT[what].min) return;          // a die resting on the table, not a knock
        hits.push({ at: clock, id: die.id, d: die.d, what, speed, x: die.pos[0], other: other?.d });
      };
      set.forEach((die, i) => { die.id = i; });
      const step = () => {
        clock += STEP;
        this.advance(set, clock, loud ? hit : null);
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
        const from = clock;
        while (lag >= STEP && !over) { over = step(); lag -= STEP; }
        if (loud) { rattle.hits(hits, from); hits.length = 0; rattle.roll(set, over || rested >= 0); }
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
