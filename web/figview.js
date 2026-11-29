/* The figurine of a portrait, shown on the character sheet: the same painted model that stands on the map, turning slowly on a base. */
let THREE, GLTFLoader, renderer, scene, camera, holder, shown = null, raf = 0;

async function ready(canvas) {
  if (renderer) return;
  THREE = await import("three");
  ({ GLTFLoader } = await import("/static/vendor/GLTFLoader.js"));
  renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(28, 1, 0.1, 50);
  camera.position.set(0, 1.25, 5.2); camera.lookAt(0, 0.95, 0);
  scene.add(new THREE.HemisphereLight(0xeaf2ff, 0x4a5a60, 3.2));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.4); sun.position.set(-2, 4, 3); scene.add(sun);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.66, 0.07, 40), new THREE.MeshStandardMaterial({ color: 0x1b3038, roughness: 0.6 }));
  base.position.y = -0.035; scene.add(base);
  holder = new THREE.Group(); scene.add(holder);
}

const figView = {
  index: null,
  async entry(portrait, fresh) {
    if (!this.index || fresh) { try { this.index = await (await fetch("/static/art/fig/index.json", { cache: "no-store" })).json(); } catch { this.index = {}; } }
    return this.index[portrait] || null;
  },
  /* Shows the figurine of this portrait in the box (hidden when the portrait has none). `fresh` reads the list of figurines again. */
  async show(portrait, fresh = false) {
    const box = document.querySelector("#fig-view"), canvas = box?.querySelector("canvas");
    if (!box) return;
    const e = portrait ? await this.entry(portrait, fresh) : null;
    box.hidden = !e;
    box.dataset.file = e ? e.file : "";
    if (!e) { shown = null; cancelAnimationFrame(raf); return; }
    if (shown === e.file) return;
    shown = e.file;
    try {
      await ready(canvas);
      const gltf = await new GLTFLoader().loadAsync("/static/art/fig/" + e.file);
      if (shown !== e.file) return;
      const model = gltf.scene, size = new THREE.Box3().setFromObject(model), dim = size.getSize(new THREE.Vector3()), mid = size.getCenter(new THREE.Vector3());
      model.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.metalness = 0; o.material.roughness = 0.8; } });          // painted, not metal: as on the map
      const k = 1.9 / (dim.y || 1);
      model.scale.setScalar(k);
      model.position.set(-mid.x * k, -size.min.y * k, -mid.z * k);
      holder.clear(); holder.add(model); holder.rotation.y = e.turn || 0;
      box.dataset.ready = e.file;
      const fit = () => { const w = canvas.clientWidth || 180, h = canvas.clientHeight || 240; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); };
      cancelAnimationFrame(raf);
      let then = performance.now();
      const loop = now => {
        raf = requestAnimationFrame(loop);
        if (box.hidden || !canvas.offsetParent) return;          // nothing drawn while the sheet is closed
        fit(); holder.rotation.y += Math.min(0.05, (now - then) / 1000) * 0.6; then = now;
        renderer.render(scene, camera);
      };
      raf = requestAnimationFrame(loop);
    } catch { box.hidden = true; shown = null; }
  },
};
window.figView = figView;
window.dispatchEvent(new Event("figview"));
