/* The shared screen's camera (DND-n50, Alex 30 Nov 2026, chosen 12 Dec 2026): in a fight the map moves in on the creature whose turn
   it is and the nearest one it faces, eases back to the whole place when the fight ends or the place changes, and the screen shakes on
   a natural 20 or a natural 1. Never on a phone (its own zoom, web/phone.js), never while somebody aims or jumps, never while the turn
   is one of this screen's characters (its player needs the whole map to move), never while a hand is on the map, and a box in
   Settings turns it off. The map's own code reads the board's place on screen (getBoundingClientRect), so the board is moved and
   scaled with a CSS transform and nothing else changes, as on a phone. */
const camera = {
  KEY: "dnd-camera",
  MAX: 1.8,                 // closest: the two creatures and some ground around them
  MARGIN: 3,                // squares kept around what is framed
  z: 1, x: 0, y: 0, held: 0, settled: 1,

  init() {
    const box = $("#camera-on");
    let kept = null;
    try { kept = localStorage.getItem(this.KEY); } catch { /* storage blocked */ }
    this.on = kept === null ? true : kept === "1";
    if (box) {
      box.checked = this.on;
      box.onchange = () => { this.on = box.checked; try { localStorage.setItem(this.KEY, this.on ? "1" : "0"); } catch { /* not kept */ } this.follow(); };
    }
    const b = $("#board");
    b.addEventListener("pointerdown", () => {          // a hand on the map: the camera waits, then looks again
      this.held = Date.now();
      clearTimeout(this.again); this.again = setTimeout(() => this.follow(), 4100);
    });
    b.addEventListener("transitionend", e => {
      if (e.target !== b || e.propertyName !== "transform") return;
      this.settled = this.z;
      if (this.z === 1) document.body.classList.remove("cam-zoom");          // back to the whole place: nothing to clip any more
    });
    new MutationObserver(() => { if (this.blocked()) this.wide(); }).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  },

  phone() { return document.body.classList.contains("phone-ui"); },
  blocked() { const c = document.body.classList; return c.contains("aiming") || c.contains("leaping") || c.contains("dragging"); },
  able() { return this.on && !this.phone() && !$("#board").hidden && !this.blocked() && Date.now() - this.held > 4000; },

  /* What to look at now: in a fight, the creature whose turn it is (not one of this screen's) and the nearest creature of the other side. */
  follow() {
    if (this.phone()) return;
    if (!this.able() || !state.started || !state.combat || !state.carte) return this.wide();
    const turn = state.combat.tour, pions = state.carte.pions || [];
    if (!turn || device.mine().some(c => fold(c.nom) === fold(turn))) return this.wide();
    const me = pions.find(p => fold(p.nom) === fold(turn));
    if (!me) return this.wide();
    const foe = p => !p.pj && !p.neutre, mine = foe(me), alive = p => !p.mort && !((state.pv || {})[p.nom]?.pv <= 0);
    let near = null, far = 1e9;
    for (const p of pions) if (p !== me && alive(p) && foe(p) !== mine) { const d = Math.hypot(p.x - me.x, p.y - me.y); if (d < far) { far = d; near = p; } }
    this.frame(near && far < 14 ? [me, near] : [me]);
  },

  /* Squares to fit on screen, with a margin; the zoom never shows past an edge of the map. */
  frame(spots) {
    const c = state.carte, b = $("#board");
    const xs = spots.map(p => p.x + .5), ys = spots.map(p => p.y + .5);
    const w = Math.max(...xs) - Math.min(...xs) + 2 * this.MARGIN, h = Math.max(...ys) - Math.min(...ys) + 2 * this.MARGIN;
    const z = Math.max(1, Math.min(this.MAX, c.cols / w, c.rows / h));
    const cx = (Math.max(...xs) + Math.min(...xs)) / 2, cy = (Math.max(...ys) + Math.min(...ys)) / 2;
    const W = b.clientWidth, H = b.clientHeight;
    const room = [(z - 1) * W / 2, (z - 1) * H / 2];
    const x = Math.max(-room[0], Math.min(room[0], -(cx / c.cols - .5) * W * z)), y = Math.max(-room[1], Math.min(room[1], -(cy / c.rows - .5) * H * z));
    this.set(z, x, y);
  },

  wide() { if (!this.phone() && (this.z !== 1 || this.x || this.y)) this.set(1, 0, 0); },

  set(z, x, y) {
    if (Math.abs(z - this.z) < .02 && Math.abs(x - this.x) < 2 && Math.abs(y - this.y) < 2) return;
    this.z = z; this.x = x; this.y = y;
    const b = $("#board");
    b.classList.add("cam");
    if (z > 1) document.body.classList.add("cam-zoom");          // the board grows past the map's area: the stage clips it
    b.style.transform = z === 1 ? "" : `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) scale(${z.toFixed(3)})`;
    b.style.setProperty("--unzoom", String(1 / z));
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) { this.settled = z; if (z === 1) document.body.classList.remove("cam-zoom"); }
  },

  /* A natural 20 shakes the screen hard, a natural 1 a little; not with reduced motion, not on a phone. */
  shake(nat) {
    if (!this.on || this.phone() || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const s = $("#stage");
    s.classList.remove("cam-shake", "cam-shake-soft"); void s.offsetWidth;
    s.classList.add(nat === "nat20" ? "cam-shake" : "cam-shake-soft");
    setTimeout(() => s.classList.remove("cam-shake", "cam-shake-soft"), 700);
  },
};
window.camera = camera;
camera.init();
