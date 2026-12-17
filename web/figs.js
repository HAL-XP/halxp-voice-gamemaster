/* Figurines on the map (a setting of this screen, off unless asked). The painted map stays the world; a 3D layer drawn at the same
   angle as the painting stands a figurine on every token's square. The flat tokens keep doing their job underneath (taps, names,
   hit points, effects): only their round picture is hidden. A creature without a figurine stands as its own picture on a base.
   No skeleton: a figurine hops when it moves, lunges when it strikes, recoils when it is hit, lies down when it falls. */
let THREE, GLTFLoader;          // loaded only on a screen that asks for figurines

// How high the figurines are seen from follows the way the map is painted (DND-l2n0, Alex 17 Dec 2026): a map painted straight from above
// ("prise": "dessus") shows them from 60°, a map painted at an angle (the village quay) from 42°, as before. ?pitch=50 in the address forces one angle (tests).
const KEY = "dnd-figs", FORCED = Number(new URLSearchParams(location.search).get("pitch")) || 0, PITCHES = { dessus: 60, oblique: 42 };
const pitchFor = prise => FORCED ? Math.min(85, Math.max(20, FORCED)) : PITCHES[prise] || 42;
let PITCH = 0, S = 0, C = 0;          // the angle in degrees, its sine and cosine: S and C lay the ground and the figurines' height on the painting
const setPitch = deg => { PITCH = deg; S = Math.sin(deg * Math.PI / 180); C = Math.cos(deg * Math.PI / 180); };
setPitch(pitchFor(""));
/* A player's character stands as tall as its species, whatever portrait was picked for it (a gnome with a human's portrait stays small).
   Small folk are drawn taller than the rules say, as on a real table: at their true metre they are lost next to the others. */
const SPECIES = { humain: 1.75, elfe: 1.75, "demi-elfe": 1.72, nain: 1.45, halfelin: 1.25, gnome: 1.25, drakeide: 1.95, orc: 1.9, "demi-orc": 1.85, tieffelin: 1.75, aasimar: 1.78, goliath: 2.25 };
const plain = t => String(t || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
function tall(name, spec) {
  let sheet = null;
  try { sheet = characters.find(c => c.nom === name); } catch { /* a page without the table's sheets */ }
  return (sheet && SPECIES[plain(sheet.espece)]) || spec.h || 1.7;
}
const BASE = { friend: 0x4b9a7f, foe: 0xc2553a, neutral: 0xb9a36a };
const wanted = () => new URLSearchParams(location.search).has("figs") || (() => { try { return localStorage.getItem(KEY) === "1"; } catch { return false; } })();

/* The light a figurine holds up in the dark (the server says who carries what: token.dataset.light, "torche" or "lanterne"): a torch, a
   stick with a burning head, or a lantern hanging from the hand; a flame that breathes (steady when the screen asks for less
   motion), a warm halo round it and a small warm light on the figurine itself. The map's light is centred on that flame (flameAt). */
let FLAME = null;
function flameTex(glow) {                      // a soft teardrop of fire, or a round warm halo, drawn once
  const c = document.createElement("canvas"); c.width = 64; c.height = glow ? 64 : 96;
  const g = c.getContext("2d");
  if (glow) {
    const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, "rgba(255, 214, 140, 1)"); gr.addColorStop(.25, "rgba(255, 160, 60, .55)"); gr.addColorStop(1, "rgba(255, 120, 30, 0)");
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  } else {
    const drop = (w, top, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(32, top); g.bezierCurveTo(32 + w * .55, 40, 32 + w, 62, 32 + w * .62, 78);
      g.arc(32, 72, w * .67, .3, Math.PI - .3); g.bezierCurveTo(32 - w, 62, 32 - w * .55, 40, 32, top); g.fill(); };
    g.filter = "blur(2px)";
    drop(26, 4, "rgba(214, 70, 20, .85)"); drop(19, 18, "rgba(255, 150, 40, .95)"); drop(11, 38, "rgba(255, 236, 170, 1)");
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function makeLight(kind) {
  FLAME = FLAME || { fire: flameTex(false), glow: flameTex(true) };
  const hold = new THREE.Group(), add = (geo, mat, x, y, z) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; hold.add(m); return m; };
  const sprite = (map, sx, sy, opacity) => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending })); sp.scale.set(sx, sy, 1); sp.renderOrder = 3; return sp; };
  const flame = new THREE.Group();
  let fire;
  if (kind === "lanterne") {          // a lantern hangs from the hand: handle, cap, a glass that glows, its base
    const iron = new THREE.MeshStandardMaterial({ color: 0x3a3226, roughness: .5, metalness: .4 });
    add(new THREE.TorusGeometry(.055, .009, 6, 16, Math.PI), iron, 0, .2, 0);
    add(new THREE.ConeGeometry(.075, .06, 8), iron, 0, .15, 0);
    const glass = add(new THREE.CylinderGeometry(.058, .062, .13, 8), new THREE.MeshStandardMaterial({ color: 0xffd48a, emissive: 0xffa23c, emissiveIntensity: 1.6, roughness: .3, transparent: true, opacity: .92 }), 0, .055, 0);
    glass.castShadow = false;
    add(new THREE.CylinderGeometry(.07, .07, .025, 8), iron, 0, -.022, 0);
    fire = sprite(FLAME.fire, .07, .1, 1); fire.position.y = .01; flame.add(fire);
    flame.position.set(0, .055, 0);
    hold.userData.calm = true;
  } else {                             // a torch: a stick of wood, its head wrapped in pitch-soaked cloth, burning
    add(new THREE.CylinderGeometry(.022, .028, .44, 8), new THREE.MeshStandardMaterial({ color: 0x6b4423, roughness: .9 }), 0, .1, 0);
    add(new THREE.CylinderGeometry(.045, .034, .09, 10), new THREE.MeshStandardMaterial({ color: 0x2a1c12, roughness: 1, emissive: 0x7a2a08, emissiveIntensity: .8 }), 0, .34, 0);
    fire = sprite(FLAME.fire, .28, .42, 1); fire.position.y = .16; flame.add(fire);
    flame.position.set(0, .37, 0);
  }
  const glow = sprite(FLAME.glow, kind === "lanterne" ? .6 : .95, kind === "lanterne" ? .6 : .95, .6);
  glow.position.y = kind === "lanterne" ? 0 : .08; flame.add(glow);
  hold.add(flame);
  const lamp = new THREE.PointLight(0xffa04a, kind === "lanterne" ? 2.2 : 2.6, 3.2, 1.6);
  lamp.position.y = .1; flame.add(lamp);
  Object.assign(hold.userData, { kind, flame, fire, glow, lamp, fireY: fire.scale.y, fireX: fire.scale.x });
  return hold;
}
const LIGHTS_MAX = 4;          // a phone keeps its breath: no more than four figurines light themselves up (the others still hold their flame)
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

const figs = {
  on: false, ready: false, list: new Map(), index: {}, models: new Map(), cols: 0, rows: 0,

  async start() {
    if (this.ready) return;
    this.ready = true;
    THREE = await import("three");
    ({ GLTFLoader } = await import("/static/vendor/GLTFLoader.js"));
    try { this.index = await (await fetch("/static/art/fig/index.json")).json(); } catch { this.index = {}; }
    const canvas = this.canvas = document.createElement("canvas");
    canvas.id = "figs";
    document.querySelector("#tokens").before(canvas);
    this.renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, stencil: true });
    this.renderer.shadowMap.enabled = true; this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.scene = new THREE.Scene();
    this.camera = new THREE.OrthographicCamera(0, 1, 0, -1, -100, 100);
    this.camera.matrixAutoUpdate = false;
    this.scene.add(this.hemi = new THREE.HemisphereLight(0xe6f0ff, 0x35454b, 2.3));
    const sun = this.sun = new THREE.DirectionalLight(0xffe2b0, 2.4);
    sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
    this.scene.add(sun, sun.target);
    this.floor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.ShadowMaterial({ opacity: 0.42 }));
    this.floor.rotation.x = -Math.PI / 2; this.floor.receiveShadow = true; this.scene.add(this.floor);
    this.loader = new GLTFLoader(); this.textures = new THREE.TextureLoader();
    this.hook();
    this.renderer.setAnimationLoop(now => this.frame(now));
  },

  pitch() { return PITCH; },          // the angle the figurines are seen from now, in degrees

  set(on) {
    this.on = on;
    document.body.classList.toggle("figs", on);
    if (on) this.start();
    else if (this.renderer) { for (const name of [...this.list.keys()]) this.drop(name); this.renderer.clear(); }
  },

  /* The camera looks down at the angle of the painting: a point of the ground above square (x, y) shows on that square of the picture. */
  fit(cols, rows) {
    const box = this.canvas.getBoundingClientRect(), ratio = Math.min(2, devicePixelRatio || 1);
    const moving = window.camera && camera.z !== camera.settled && this.canvas.width;          // the shared screen's camera on its way: the size is set when it stops
    if (!moving && (this.canvas.width !== Math.round(box.width * ratio) || this.canvas.height !== Math.round(box.height * ratio))) {
      this.renderer.setPixelRatio(ratio); this.renderer.setSize(box.width, box.height, false);
    }
    if (cols === this.cols && rows === this.rows) return;
    this.cols = cols; this.rows = rows;
    this.camera.projectionMatrix.set(2 / cols, 0, 0, -1,   0, 2 * C / rows, -2 * S / rows, 1,   0, -S / 60, -C / 60, 0,   0, 0, 0, 1);
    this.camera.projectionMatrixInverse.copy(this.camera.projectionMatrix).invert();
    this.sun.position.set(cols / 2 - 14, 16, rows / S / 2 - 6); this.sun.target.position.set(cols / 2, 0, rows / S / 2);
    const r = Math.max(cols, rows / S) * 0.8;
    Object.assign(this.sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 0.1, far: 90 });
    this.sun.shadow.camera.updateProjectionMatrix();
  },

  async model(file) {
    if (!this.models.has(file)) this.models.set(file, this.loader.loadAsync("/static/art/fig/" + file).then(g => g.scene));
    return (await this.models.get(file)).clone(true);
  },

  /* One figurine: a base in the colour of its side, and on it the painted model, or the creature's own picture standing upright. */
  add(name, token) {
    const group = new THREE.Group(), body = new THREE.Group();
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.48, 0.07, 40), new THREE.MeshStandardMaterial({ roughness: 0.6 }));
    base.position.y = 0.035; base.castShadow = true; base.receiveShadow = true;
    // the one this screen aims at: a lit ring on the ground and a lit outline around the figurine, nothing drawn over it
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.56, 0.035, 10, 56), new THREE.MeshBasicMaterial({ color: 0xf2b544 }));
    ring.rotation.x = Math.PI / 2; ring.position.y = 0.09; ring.visible = false;
    group.add(base, body, ring);
    const fig = { name, group, body, base, ring, hull: null, img: null, turn: 0, at: null, walked: 0, fall: 0, acts: [], dead: false };
    this.list.set(name, fig);
    this.scene.add(group);
    this.dress(fig, token);
    return fig;
  },
  async dress(fig, token) {
    const img = token.querySelector("img").getAttribute("src").split("/static/art/").pop();
    if (fig.img === img) return;
    fig.img = img;
    const spec = this.index[img];
    let shape;
    if (spec) {
      try {
        const model = await this.model(spec.file);
        const size = new THREE.Box3().setFromObject(model).getSize(new THREE.Vector3());
        model.scale.setScalar(tall(fig.name, spec) / size.y);
        fig.h = tall(fig.name, spec);
        const box = new THREE.Box3().setFromObject(model), mid = box.getCenter(new THREE.Vector3());
        model.position.set(-mid.x, -box.min.y + 0.07, -mid.z);
        model.traverse(o => { if (o.isMesh) { o.castShadow = true; o.material = o.material.clone(); o.material.metalness = 0; o.material.roughness = 0.8;
          o.renderOrder = 1; Object.assign(o.material, { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.AlwaysStencilFunc, stencilZPass: THREE.ReplaceStencilOp }); } });          // every figurine marks where its body is drawn
        fig.turn = spec.turn || 0; fig.faces = true;
        const hull = model.clone(true), wide = 0.035 / model.scale.x;          // the same shape, a little fatter, seen from inside: it shows as an outline
        const edge = new THREE.MeshBasicMaterial({ color: 0xf2b544, side: THREE.BackSide });
        Object.assign(edge, { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.NotEqualStencilFunc });          // drawn after the bodies and only where no body is: a line round the silhouette, nothing inside it
        edge.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>\n  transformed += normalize(normal) * ${wide.toFixed(5)};`); };
        edge.customProgramCacheKey = () => "hull" + wide.toFixed(5);          // one program per width, not one for all
        hull.traverse(o => { if (o.isMesh) { if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); o.material = edge; o.castShadow = false; o.renderOrder = 2; } });
        hull.visible = false;
        shape = new THREE.Group(); shape.add(model, hull);
        fig.hull = hull;
      } catch { /* the file is missing: the picture stands in */ }
    }
    if (!shape) {                       // a round picture standing on its edge, like a card pawn
      fig.hull = null;
      const tex = this.textures.load("/static/art/" + img); tex.colorSpace = THREE.SRGBColorSpace;
      shape = new THREE.Group();
      const card = new THREE.Mesh(new THREE.CircleGeometry(0.46, 48), new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }));
      const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.49, 0.49, 0.05, 48), new THREE.MeshStandardMaterial({ color: 0x1b2a30, roughness: 0.5 }));
      rim.rotation.x = Math.PI / 2; rim.castShadow = true; card.position.z = 0.03;
      shape.add(rim, card); shape.position.y = 0.56; shape.rotation.x = -0.2;          // leaning back a little, towards the players' eyes
      fig.turn = 0; fig.faces = false;
    }
    if (fig.img !== img) return;         // the picture changed again while this one loaded
    fig.body.clear(); fig.body.add(shape);
    fig.faint = fig.guise = undefined;    // the new shape takes what the creature carries (invisible, turned to stone...) at the next frame
  },
  /* Which figurine is under this point of the screen: the whole figure counts, not only its base, and of two that overlap the one in
     front wins (the nearest along the camera's ray). Its name, or null. */
  pick(cx, cy) {
    if (!this.on || !this.renderer || !this.list.size || !this.cols) return null;
    const box = this.canvas.getBoundingClientRect();
    if (!box.width || cx < box.left || cx > box.right || cy < box.top || cy > box.bottom) return null;
    const nx = (cx - box.left) / box.width * 2 - 1, ny = 1 - (cy - box.top) / box.height * 2;
    const a = new THREE.Vector3(nx, ny, -1).applyMatrix4(this.camera.projectionMatrixInverse);
    const b = new THREE.Vector3(nx, ny, 1).applyMatrix4(this.camera.projectionMatrixInverse);
    this.ray ||= new THREE.Raycaster();
    this.ray.set(a, b.sub(a).normalize());
    const meshes = [], owner = new Map();
    for (const [name, fig] of this.list) {
      if (!fig.group.visible) continue;
      fig.group.traverseVisible(o => { if (o.isMesh && o !== fig.ring && o.material?.side !== THREE.BackSide) { meshes.push(o); owner.set(o, name); } });
    }
    const hit = this.ray.intersectObjects(meshes, false)[0];
    return hit ? owner.get(hit.object) : null;
  },
  drop(name) {
    const fig = this.list.get(name);
    if (fig) { this.scene.remove(fig.group); this.list.delete(name); }
  },

  /* Short moves with no skeleton, queued per figurine. */
  act(name, seconds, step) { const fig = this.list.get(name); if (fig) fig.acts.push({ t0: performance.now(), d: seconds * 1000, step }); },
  look(name, at) {                          // the one who strikes turns to the one it strikes, and stays that way
    const a = this.list.get(name), b = this.list.get(at);
    if (a?.faces && a.at && b?.at) a.heading = Math.atan2(b.at[0] - a.at[0], (b.at[1] - a.at[1]) / S);
  },
  lunge(name, at) {
    const a = this.list.get(name), b = this.list.get(at);
    if (!a || !b || a === b || !a.at || !b.at) return;
    const dx = b.at[0] - a.at[0], dy = b.at[1] - a.at[1], n = Math.hypot(dx, dy) || 1;
    if (n > 2.5) return;                 // an arrow or a spell: nobody runs across the map
    if (a.faces) a.heading = Math.atan2(dx, dy / S);
    this.act(name, 0.5, t => {
      const k = t < 0.3 ? -0.25 * (t / 0.3) : t < 0.5 ? -0.25 + 1.25 * ((t - 0.3) / 0.2) : 1 - (t - 0.5) / 0.5;
      a.push = [dx / n * 0.5 * Math.max(0, k), dy / n * 0.5 * Math.max(0, k)];
      a.lean = a.faces ? 0.3 * k : 0;
    });
  },
  recoil(name, from) {
    const b = this.list.get(name), a = this.list.get(from);
    if (!b || !b.at) return;
    let dx = 0, dy = 0.4;
    if (a && a !== b && a.at) { dx = b.at[0] - a.at[0]; dy = b.at[1] - a.at[1]; }
    const n = Math.hypot(dx, dy) || 1;
    this.act(name, 0.4, t => { const k = Math.sin(Math.PI * t) * 0.2; b.push = [dx / n * k, dy / n * k]; b.shake = Math.sin(Math.PI * 3 * t) * 0.12 * (1 - t); });
  },

  /* The table's own effects drive the figurines: a strike makes the one whose turn it is lunge, a wound makes its victim recoil. */
  hook() {
    const strike = board.strike.bind(board), float = board.float.bind(board);
    board.strike = name => {
      strike(name);
      if (!this.on) return;
      const hit = board.els.has(name) ? name : board.named(name), by = state.combat?.tour;
      if (hit && by && by !== hit) { this.look(by, hit); this.lunge(by, hit); setTimeout(() => this.recoil(hit, by), 260); }
    };
    board.float = (name, text, kind) => {
      float(name, text, kind);
      if (this.on && kind === "hurt") this.recoil(name, state.combat?.tour);
    };
  },

  frame(now) {
    if (!this.on || !this.scene) return;
    const map = state.carte, box = document.querySelector("#board");
    if (!map || box.hidden) { this.flames.clear(); if (this.list.size) { for (const n of [...this.list.keys()]) this.drop(n); this.renderer.clear(); } return; }
    if (pitchFor(map.prise) !== PITCH) { setPitch(pitchFor(map.prise)); this.cols = this.rows = null; }          // another kind of map: the camera is laid again
    this.fit(map.cols, map.rows);
    const b = box.getBoundingClientRect(), dt = Math.min(0.1, (now - (this.last || now)) / 1000);
    this.last = now;
    for (const name of [...this.list.keys()]) if (!board.els.has(name)) this.drop(name);
    let lit = 0;
    this.v = this.v || new THREE.Vector3();
    if (this.dark !== !!map.sombre) {          // a dark place: the figurines are lit mostly by the flames they hold, not by the day
      this.dark = !!map.sombre;
      this.hemi.intensity = this.dark ? 1.25 : 2.3; this.sun.intensity = this.dark ? 1 : 2.4;
    }
    const arrived = map.lieu !== this.place, look = map.regard || [0, 1];          // a new place: everybody is put down facing into it
    this.place = map.lieu;
    for (const [name, token] of board.els) {
      const fig = this.list.get(name) || this.add(name, token);
      this.dress(fig, token);
      const r = token.getBoundingClientRect();
      const x = (r.left + r.width / 2 - b.left) / b.width * map.cols, y = (r.top + r.height / 2 - b.top) / b.height * map.rows;      // follows the token's own slide
      const side = token.classList.contains("foe") ? "foe" : token.classList.contains("neutral") ? "neutral" : "friend";
      fig.base.material.color.setHex(BASE[side]);
      fig.base.material.emissive.setHex(token.classList.contains("turn") ? 0x6b5a1e : token.classList.contains("target") ? 0x6b2a1e : 0x000000);
      const leap = fig.at ? Math.hypot(x - fig.at[0], y - fig.at[1]) > 1.2 : true;          // put down somewhere, not walked there: says nothing of where it looks
      if (fig.at && !leap && !arrived) {
        const dx = x - fig.at[0], dy = y - fig.at[1], step = Math.hypot(dx, dy);
        if (step > 0.002) { fig.walked += step; if (fig.faces) fig.heading = Math.atan2(dx, dy / S); fig.still = 0; } else fig.still = (fig.still || 0) + dt;
        if (fig.still > 0.15) fig.walked = 0;
      } else fig.walked = 0;
      if (arrived || fig.heading === undefined) {          // where it looks when it is put down: the players' side into the place, the others at the players
        let seen = null, near = 1e9;
        if (side !== "friend") for (const o of this.list.values()) if (o !== fig && o.at && o.side === "friend") { const far = Math.hypot(o.at[0] - x, o.at[1] - y); if (far < near) { near = far; seen = o; } }
        fig.heading = seen ? Math.atan2(seen.at[0] - x, (seen.at[1] - y) / S) : Math.atan2(look[0], look[1] / S);
        if (arrived) fig.yaw = fig.heading;
      }
      fig.at = [x, y]; fig.side = side;
      fig.push = [0, 0]; fig.lean = 0; fig.shake = 0;
      fig.acts = fig.acts.filter(a => { const t = Math.min(1, (now - a.t0) / a.d); a.step(t); return t < 1; });
      const dead = token.classList.contains("dead"), down = dead || token.classList.contains("down") || token.classList.contains("prone");
      if (dead) fig.base.material.color.setHex(0x2a3036);          // a body has no side any more: its base goes dark
      fig.fall += ((down ? 1 : 0) - fig.fall) * Math.min(1, dt * 5);
      const hop = token.classList.contains("leaping") ? token._lift || 0 : fig.walked ? Math.abs(Math.sin(Math.PI * fig.walked)) * 0.15 : 0;          // a jump: the arc's height, in squares
      fig.group.position.set(x + fig.push[0], hop, (y + fig.push[1]) / S);
      const squash = token._squash || 0;          // landing from a jump
      fig.body.scale.set(1 + squash * 0.14, 1 - squash * 0.22, 1 + squash * 0.14);
      if (fig.heading !== undefined) {                     // it turns, it does not snap
        const gap = Math.atan2(Math.sin(fig.heading - (fig.yaw ?? fig.heading)), Math.cos(fig.heading - (fig.yaw ?? fig.heading)));
        fig.yaw = (fig.yaw ?? fig.heading) + gap * Math.min(1, dt * 9);
      }
      fig.body.rotation.set(fig.lean + fig.fall * Math.PI / 2 * 0.96, (fig.yaw ?? 0) + (fig.faces ? fig.turn : 0), fig.shake);      // it falls towards the players, over its base: lying in full view, never under it
      fig.body.position.y = fig.fall * 0.2;
      fig.body.position.z = -fig.fall * (fig.h || 1) * 0.42;          // lying, it stays on its own square
      const aimed = token.classList.contains("target");
      fig.ring.visible = aimed;
      if (aimed) fig.ring.scale.setScalar(1 + 0.05 * Math.sin(now / 220));
      if (fig.hull) fig.hull.visible = aimed || token.matches(":hover, :focus-visible");          // under the pointer, the figurine itself is outlined, as a thing on the map is
      fig.group.visible = !token.classList.contains("gone");
      const faint = token.classList.contains("faint") ? 0.32 : 1;          // invisible: one sees through it, it casts no shadow
      if (fig.faint !== faint) { fig.faint = faint; fig.group.traverse(o => { if (o.isMesh && o.material && o !== fig.ring && o.material.side !== THREE.BackSide) { o.material.transparent = faint < 1; o.material.opacity = faint; o.material.depthWrite = faint === 1; o.material.needsUpdate = true; if (o !== fig.base) o.castShadow = faint === 1; } }); }
      const guise = dead ? "dead" : token.classList.contains("stone") ? "stone" : token.classList.contains("spent") ? "spent" : token.classList.contains("blind") ? "blind" : "";
      if (fig.guise !== guise) {          // turned to stone: grey all over; exhausted or blinded: dulled
        fig.guise = guise;
        fig.body.traverse(o => {
          if (!o.isMesh || !o.material || !o.material.color || o.material.side === THREE.BackSide) return;
          if (!o.userData.c0) o.userData.c0 = { color: o.material.color.clone(), map: o.material.map, rough: o.material.roughness };
          const was = o.userData.c0;
          o.material.color.copy(was.color); o.material.map = was.map; if (was.rough !== undefined) o.material.roughness = was.rough;
          if (guise === "stone") { o.material.map = null; o.material.color.setHex(0x8d8a83); if (was.rough !== undefined) o.material.roughness = 1; }
          else if (guise === "dead") o.material.color.multiplyScalar(0.62);          // drained of colour (see below), cold
          else if (guise === "spent") o.material.color.multiplyScalar(0.62);
          else if (guise === "blind") o.material.color.multiplyScalar(0.8);
          const grey = guise === "dead" ? 0.85 : 0;          // a body loses its colours for good: the painted texture itself is greyed in the shader
          o.material.onBeforeCompile = grey ? sh => { sh.fragmentShader = sh.fragmentShader.replace("#include <dithering_fragment>",
            `#include <dithering_fragment>\n  float lum = dot(gl_FragColor.rgb, vec3(0.299, 0.587, 0.114)); gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(lum * 0.92, lum * 0.97, lum * 1.05), ${grey.toFixed(2)});`); } : () => {};
          o.material.customProgramCacheKey = () => "grey" + grey;
          o.material.needsUpdate = true;
        });
      }
      const kind = token.classList.contains("gone") ? "" : token.dataset.light || "";
      this.hold(fig, kind, now, !!kind && lit++ < LIGHTS_MAX);
    }
    this.renderer.render(this.scene, this.camera);
    this.flames.clear();
    let moved = false;
    for (const [name, fig] of this.list) if (fig.held && fig.group.visible) {
      fig.held.userData.flame.getWorldPosition(this.v);
      const at = [this.v.x, this.v.z * S - this.v.y * C];          // where the flame shows on the painting, in squares from its corner
      const was = fig.flameAt;
      if (!was || Math.abs(was[0] - at[0]) + Math.abs(was[1] - at[1]) > .03) moved = true;
      fig.flameAt = at;
      this.flames.set(name, at);
    }
    if (moved && calm() && map.sombre) board.light();          // with less motion the light does not run by itself: it follows the flame once
  },
  flames: new Map(),
  /* Where the flame a figurine holds shows on the map, in squares from the map's corner, or null. */
  flameAt(name) { return this.on ? this.flames.get(name) || null : null; },
  hold(fig, kind, now, glowing) {
    if ((fig.held?.userData.kind || "") !== kind) {
      if (fig.held) { fig.group.remove(fig.held.userData.pivot); fig.held.traverse(o => { if (o.material) o.material.dispose(); }); fig.held = null; fig.flameAt = null; }
      if (kind) {
        // held out at its side, on the side the table sees (front right), whichever way it looks: the flame is never hidden behind it
        const h = fig.held = makeLight(kind), pivot = new THREE.Group();
        pivot.add(h); fig.group.add(pivot); h.userData.pivot = pivot;
        h.scale.setScalar(kind === "lanterne" ? 1.45 : 1.55);
      }
    }
    const h = fig.held;
    if (!h) return;
    const u = h.userData, tall = fig.h || 1.1, card = !fig.faces;          // the model may come after the light: its place in hand is set again each frame
    const up = 1 - fig.fall * .8;          // a fallen bearer: the light lies on the ground beside it, still burning
    if (u.kind === "lanterne") h.position.set(card ? .52 : .36, (card ? .34 : tall * .32) * up, card ? .22 : .26);
    else h.position.set(card ? .5 : .36, (card ? .4 : tall * .36) * up, card ? .22 : .26);
    if (u.kind !== "lanterne") { h.rotation.z = -.3 - fig.fall * 1.1; h.rotation.x = .15; }
    const s = now / 1000, still = calm(), soft = u.calm ? .35 : 1, ph = fig.name.length * 1.7;
    const k = still ? 1 : 1 + soft * (.1 * Math.sin(s * 9.1 + ph) + .07 * Math.sin(s * 15.7 + ph * 2) + .05 * Math.sin(s * 3.3 + ph));
    u.fire.scale.set(u.fireX * Math.sqrt(2 - k), u.fireY * k, 1);
    u.fire.material.rotation = still ? 0 : soft * .12 * Math.sin(s * 5.3 + ph);
    u.glow.material.opacity = .6 * k;
    u.lamp.visible = glowing;
    u.lamp.intensity = (u.kind === "lanterne" ? 2.2 : 2.6) * k;
    if (u.kind === "lanterne") h.rotation.z = !still && fig.walked ? .25 * Math.sin(fig.walked * Math.PI) : h.rotation.z * .9;          // a lantern swings as it walks
  },
};

const box = document.querySelector("#figs-on");
if (box) {
  box.checked = wanted();
  box.onchange = () => { try { localStorage.setItem(KEY, box.checked ? "1" : "0"); } catch { /* not kept */ } figs.set(box.checked); };
}
if (wanted()) figs.set(true);
else {                      // on every table the figurines are on unless this screen said no (automated browsers keep the flat tokens unless they ask)
  let said = null;
  try { said = localStorage.getItem(KEY); } catch { /* no memory on this screen */ }
  if (said === null && !navigator.webdriver) { if (box) box.checked = true; figs.set(true); }
}
window.figs = figs;
